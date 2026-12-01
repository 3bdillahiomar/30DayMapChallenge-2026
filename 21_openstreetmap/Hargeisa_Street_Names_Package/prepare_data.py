"""Day 21 (OpenStreetMap) | How many of Hargeisa's streets have a name in OpenStreetMap: tidy the downloaded streets. No network (the GDAL tool gdaltransform projects the points).   python -I prepare_data.py

Reads downloads/overpass/highways.json (the ways as received), highways.request.json, count_after.json and downloads/ohsome/*.json (made by fetch_osm.py).
Checks: every element is a way with a highway tag, a unique id and a geometry of at least two points; the number of ways equals the number counted by the server right after the download (and the number
with a name tag equals that count).
Rules (all stated in the README)
  street       an OpenStreetMap way tagged highway=* with a node in the box 43.95 to 44.17 E, 9.45 to 9.66 N. A long street is usually several ways: a "segment" below means one way.
  has a name   the way carries a `name` tag that is not empty (the tag OpenStreetMap uses for a name, and the one the Overpass and ohsome counts use). A language tag such as name:en without a `name` tag does not
               count: two ways are like that (both English, listed in data/streets_log.json); counting them would make the named ways 275 and not 273. noname=yes would mean "no name on the ground" (none exist).
  main road    highway = motorway, trunk, primary, secondary or tertiary (and their _link ways); streets = residential, living_street, unclassified; other = service, track, path, construction and the rest.
  length       the length of the part of each way that lies inside the box (each segment of the line is clipped to the box), measured on a Lambert azimuthal equal-area projection centred on Hargeisa (44.06 E, 9.56 N),
               where distances are true at the centre and the scale error is below 0.01 per cent across the box.
Writes data/ways.csv (one row a way), data/ways.npz (the lines in projected metres, for the map) and data/streets_log.json.
"""
import collections, csv, json, math, shutil, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
OP, OH, DATA = ROOT / 'downloads' / 'overpass', ROOT / 'downloads' / 'ohsome', ROOT / 'data'
W, S, E, N = 43.95, 9.45, 44.17, 9.66
PROJ = '+proj=laea +lat_0=9.56 +lon_0=44.06 +datum=WGS84 +units=m'
LL = '+proj=longlat +datum=WGS84'
MAIN = {'motorway', 'motorway_link', 'trunk', 'trunk_link', 'primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link'}
STREET = {'residential', 'living_street', 'unclassified'}
group = lambda h: 'main road' if h in MAIN else 'street' if h in STREET else 'other'
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
assert shutil.which('gdaltransform', path=env['PATH'])

raw = json.loads((OP / 'highways.json').read_text(encoding='utf-8')); req = json.loads((OP / 'highways.request.json').read_text(encoding='utf-8')); after = json.loads((OP / 'count_after.json').read_text(encoding='utf-8'))
els = raw['elements']
assert len(els) == req['ways'] == after['highway_ways']['ways'] and raw['osm3s']['timestamp_osm_base'] == req['database_time'], (len(els), req['ways'], after)
ids = [e['id'] for e in els]; assert len(set(ids)) == len(ids) and all(e['type'] == 'way' and 'highway' in e['tags'] and len(e.get('geometry', [])) >= 2 for e in els)
els.sort(key=lambda e: e['id'])
pts = [(p['lon'], p['lat']) for e in els for p in e['geometry']]
out = subprocess.run(['gdaltransform', '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{lo!r} {la!r}\n' for lo, la in pts), capture_output=True, text=True, env=env); assert out.returncode == 0, out.stderr[:300]
xy = np.array([[float(v) for v in l.split()[:2]] for l in out.stdout.strip().splitlines()]); assert len(xy) == len(pts)
off = np.concatenate([[0], np.cumsum([len(e['geometry']) for e in els])]).astype(np.int64)
lonlat = np.array(pts)


def clip_fraction(a, b):
    """Part of the segment a-b (lon, lat) inside the box, as the parameters (t0, t1) of Liang-Barsky, or None."""
    t0, t1 = 0.0, 1.0; dx, dy = b[0] - a[0], b[1] - a[1]
    for p, q in ((-dx, a[0] - W), (dx, E - a[0]), (-dy, a[1] - S), (dy, N - a[1])):
        if p == 0:
            if q < 0: return None
        else:
            t = q / p
            if p < 0: t0 = max(t0, t)
            else: t1 = min(t1, t)
            if t0 > t1: return None
    return t0, t1


rows = []
for i, e in enumerate(els):
    a, b = off[i], off[i + 1]; P = xy[a:b]; L = lonlat[a:b]
    seg = np.hypot(*(P[1:] - P[:-1]).T); total = float(seg.sum()); inside = 0.0
    for j in range(len(seg)):
        c = clip_fraction(L[j], L[j + 1])
        if c: inside += seg[j] * (c[1] - c[0])
    t = e['tags']; mid = L[len(L) // 2]
    rows.append({'id': e['id'], 'highway': t['highway'], 'group': group(t['highway']), 'name': t.get('name', '').strip(), 'name_so': t.get('name:so', ''), 'name_en': t.get('name:en', ''), 'name_ar': t.get('name:ar', ''),
                 'ref': t.get('ref', ''), 'length_in_box_m': round(inside, 1), 'length_m': round(total, 1), 'points': int(b - a), 'mid_lon': round(float(mid[0]), 6), 'mid_lat': round(float(mid[1]), 6)})
with open(DATA / 'ways.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
frame = []
for x, y in [(lo, S) for lo in np.arange(W, E, 0.002)] + [(E, la) for la in np.arange(S, N, 0.002)] + [(lo, N) for lo in np.arange(E, W, -0.002)] + [(W, la) for la in np.arange(N, S, -0.002)]: frame.append((float(x), float(y)))
fo = subprocess.run(['gdaltransform', '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{lo!r} {la!r}\n' for lo, la in frame), capture_output=True, text=True, env=env).stdout.strip().splitlines()
frame_xy = np.array([[float(v) for v in l.split()[:2]] for l in fo])
np.savez_compressed(DATA / 'ways.npz', xy=xy, off=off, way_id=np.array(ids if False else [e['id'] for e in els], np.int64), frame_xy=frame_xy)

# ---------------------------------------------------------------- the numbers
named = lambda r: r['name'] != ''
only_language = [{'id': r['id'], 'highway': r['highway'], 'name_so': r['name_so'], 'name_en': r['name_en'], 'name_ar': r['name_ar']} for r in rows if r['name'] == '' and (r['name_so'] or r['name_en'] or r['name_ar'])]
assert len(only_language) == 2 and all(o['name_en'] and not o['name_so'] and not o['name_ar'] for o in only_language), only_language
assert sum(named(r) for r in rows) == after['highway_ways_with_name']['ways'], (sum(named(r) for r in rows), after['highway_ways_with_name'])
G = ('main road', 'street', 'other')
by = {g: {'ways': sum(r['group'] == g for r in rows), 'named_ways': sum(r['group'] == g and named(r) for r in rows), 'length_km': round(sum(r['length_in_box_m'] for r in rows if r['group'] == g) / 1000, 1),
          'named_length_km': round(sum(r['length_in_box_m'] for r in rows if r['group'] == g and named(r)) / 1000, 1)} for g in G}
cls = {h: {'ways': c, 'named_ways': sum(r['highway'] == h and named(r) for r in rows)} for h, c in collections.Counter(r['highway'] for r in rows).most_common()}
tot_len = sum(r['length_in_box_m'] for r in rows); named_len = sum(r['length_in_box_m'] for r in rows if named(r))
nm = collections.defaultdict(lambda: [0, 0.0])
for r in rows:
    if named(r): nm[r['name']][0] += 1; nm[r['name']][1] += r['length_in_box_m']
hist = lambda f: [(int(x['timestamp'][:4]), int(x['value'])) for x in json.loads((OH / f).read_text(encoding='utf-8'))['response']['result']]
log = {'database_time': req['database_time'], 'fetched': req['fetched'], 'box': [W, S, E, N], 'projection': PROJ, 'ways': len(rows), 'ways_with_a_name': sum(named(r) for r in rows), 'share_named_by_ways_pct': round(100 * sum(named(r) for r in rows) / len(rows), 2),
       'ways_with_only_a_language_name_tag_not_counted_as_named': only_language, 'ways_with_positive_length_in_box': int(sum(r['length_in_box_m'] > 0 for r in rows)), 'length_in_box_km': round(tot_len / 1000, 1), 'named_length_km': round(named_len / 1000, 1), 'share_named_by_length_pct': round(100 * named_len / tot_len, 2),
       'by_group': by, 'by_highway': cls, 'distinct_names': len(nm), 'names_on_more_than_one_way': sum(v[0] > 1 for v in nm.values()),
       'longest_names': [{'name': k, 'ways': v[0], 'length_km': round(v[1] / 1000, 2)} for k, v in sorted(nm.items(), key=lambda kv: -kv[1][1])[:20]],
       'name_tags': {'name': sum(named(r) for r in rows), 'name:so': sum(r['name_so'] != '' for r in rows), 'name:en': sum(r['name_en'] != '' for r in rows), 'name:ar': sum(r['name_ar'] != '' for r in rows), 'ref': sum(r['ref'] != '' for r in rows), 'noname=yes': sum(e['tags'].get('noname') == 'yes' for e in els)},
       'history_by_year_on_1_january': {'highway_ways': hist('history_highway_ways.json'), 'highway_ways_with_name': hist('history_highway_ways_with_name.json')},
       'last_day_2026_07_27': {'highway_ways': hist('last_day_highway_ways.json')[0][1], 'highway_ways_with_name': hist('last_day_highway_ways_with_name.json')[0][1]},
       'unnamed_main_roads': {'ways': by['main road']['ways'] - by['main road']['named_ways'], 'length_km': round(by['main road']['length_km'] - by['main road']['named_length_km'], 1)}}
(DATA / 'streets_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('by_highway', 'longest_names', 'history_by_year_on_1_january')}, indent=1, ensure_ascii=False)); print('longest names:', [(x['name'], x['ways'], x['length_km']) for x in log['longest_names'][:8]])
