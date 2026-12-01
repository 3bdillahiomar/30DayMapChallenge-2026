"""#30DayMapChallenge 2026 | Day 28: Feeling | Where people said they felt an earthquake. Step 2: add the reports up by square of 10 km and project them. No network.   ../../.venv/bin/python -I prepare_felt.py

Reads (SHA-256 asserted)
  downloads/usgs_dyfi/events.csv, events/<id>.geojson   the USGS "Did You Feel It?" reports of every event in the list, added up by the USGS in squares of 10 km (fetch_dyfi.py)
  downloads/usgs_dyfi/city.csv, city/<id>.txt, geo_txt/<id>.txt   the city tables of every event, and the square table of an event with no GeoJSON (fetch_dyfi_city.py)
  inputs/base.npz                                        the map base of Day 20 (Natural Earth 1:10m land, coast, lakes, boundary lines, eight places and four sea names, projected; a copy of ../../20_hexagons/Quake_Hexagons_Package/data/base.npz)
Frame and projection: those of Day 20 (28 to 62 E, 5 S to 24 N; Lambert azimuthal equal-area centred on 45 E, 9.5 N, +proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m).
A USGS square is a 10 km cell of the UTM grid, named like "UTM:(37P 046 099 10000)"; each event file gives, for every square with an answer, the number of answers (nresp) and the community intensity (cdi, Modified Mercalli scale, one decimal).
Here, for every square whose centre (the mean of its four corners) lies in the frame:
  reports = the sum of nresp over all events;  events = the number of events with an answer there;  strongest = the largest cdi of any event there (with that event's id, date and magnitude);  first and last year.
An intensity is given a class by rounding to the whole number, as the scale is read: I not felt, II-III weak, IV light, V moderate, VI strong, VII or more very strong.
Events with no 10 km GeoJSON (14 of 690): one has the same squares as a text table (cdi_geo.txt) and is read from it; 13 events of 2011-2012 have only the city table (cdi_zip.txt): each of their rows (a city, its point, the number of answers, the intensity) is put in the 10 km UTM square
that holds the city's point (the square's name is computed here; if no other event has that square, the dot is drawn at the city's point). The squares that hold such answers are flagged in cells.csv.
The city tables of ALL events (every answer, also those the USGS could not place to an address) are added up by city point in data/cities.csv; the totals near the eight named places are taken from them, because they are complete.
Also: for every event, how many of its answers lie in the frame, the farthest square in the frame with an answer (dist, km, the USGS's own distance from the source), and the totals for the eight places of the base map (answers within 30 km of the place's point).
Writes data/cells.csv, data/events_in_frame.csv, data/felt.npz (projected centres, reports, strongest, events), data/felt_log.json.
Tools: gdaltransform (GDAL command-line tools) for the projection; numpy; matplotlib (point in polygon for the frame).
"""
import csv, hashlib, io, json, math, re, shutil, subprocess
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA, IN = ROOT / 'downloads' / 'usgs_dyfi', ROOT / 'data', ROOT / 'inputs'
BASE_SHA = '1bac781d682a9f22dc5f41c2e438cfdf9cba1954d80039d0220c941f9b9a72e0'
W, E, S, N = 28.0, 62.0, -5.0, 24.0
LL, PROJ = '+proj=longlat +datum=WGS84 +no_defs', '+proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m'
GT = shutil.which('gdaltransform', path='/opt/homebrew/bin:/usr/bin:/bin'); assert GT
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(IN / 'base.npz') == BASE_SHA, 'inputs/base.npz is not the Day 20 file'
def project(pts):
    r = subprocess.run([GT, '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts), capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}); assert r.returncode == 0, r.stderr[:300]
    out = np.array([[float(t) for t in l.split()[:2]] for l in r.stdout.strip().splitlines()]); assert len(out) == len(pts) and len(set(map(tuple, out.round(2)))) > 1; return out
def klass(cdi): r = int(math.floor(cdi + 0.5)); return 'I' if r <= 1 else 'II-III' if r <= 3 else 'IV' if r == 4 else 'V' if r == 5 else 'VI' if r == 6 else 'VII+'

def read_table(path):
    """rows of a USGS cdi_*.txt table: (location or square, cdi, answers, distance km, latitude, longitude); the first six columns are the same in the old and the new layout"""
    out = []
    for row in csv.reader(io.StringIO(Path(path).read_bytes().decode('utf-8', 'replace'))):
        if not row or row[0].startswith('#') or len(row) < 6: continue
        out.append((row[0].strip(), float(row[1]), int(row[2]), float(row[3]), float(row[4]), float(row[5])))
    return out
BANDS = 'CDEFGHJKLMNPQRSTUVWX'
def utm_square(points):
    """the name of the 10 km UTM square of each (lon, lat), written as the USGS writes it: UTM:(37P 047 099 10000) = zone 37, band P, easting 470-480 km, northing 990-1000 km"""
    names = [None] * len(points); by_zone = defaultdict(list)
    for i, (lo, la) in enumerate(points): by_zone[(int(math.floor((lo + 180) / 6)) + 1, la < 0)].append(i)
    for (zone, south), idx in by_zone.items():
        r = subprocess.run([GT, '-s_srs', LL, '-t_srs', f'+proj=utm +zone={zone} +datum=WGS84 +units=m' + (' +south' if south else '')], input=''.join(f'{float(points[i][0])!r} {float(points[i][1])!r}\n' for i in idx), capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}); assert r.returncode == 0, r.stderr[:200]
        for i, l in zip(idx, r.stdout.strip().splitlines()):
            e_, n_ = [float(v) for v in l.split()[:2]]; band = BANDS[int(math.floor((points[i][1] + 80) / 8))]; names[i] = f'UTM:({zone}{band} {int(e_ // 10000):03d} {int(n_ // 10000):03d} 10000)'
    return names

events = list(csv.DictReader(open(DL / 'events.csv', newline='', encoding='utf-8'))); listed = len(events)
city_rows = {r['id']: r for r in csv.DictReader(open(DL / 'city.csv', newline='', encoding='utf-8'))}; assert set(city_rows) == {e['id'] for e in events}
cells = {}; per_event = []; no_file = [e['id'] for e in events if not e['file_sha256']]; answers_all = 0; squares_all = 0
cities = {}; city_answers_all = 0; city_only_events = []; table_events = []; no_data = []
for e in events:
    cr = city_rows[e['id']]; kind = 'squares (GeoJSON)'; items = []                                  # items: (square name, lon, lat, answers, cdi, distance, placed at a city point?)
    crows = []
    if cr['city_sha256']:
        cp = DL / 'city' / f"{e['id']}.txt"; assert sha(cp) == cr['city_sha256'], cp; crows = read_table(cp)
    if e['file_sha256']:
        p = DL / 'events' / f"{e['id']}.geojson"; assert sha(p) == e['file_sha256'], p; g = json.loads(p.read_bytes())
        for f in g['features']:
            pr = f['properties']; ring = f['geometry']['coordinates'][0]; name = pr['name'].split('<br>')[0].strip()
            items.append((name, sum(c[0] for c in ring[:4]) / 4, sum(c[1] for c in ring[:4]) / 4, int(pr['nresp']), float(pr['cdi']), float(pr.get('dist') or 0), False))
    elif cr['geo_txt_sha256']:
        gp = DL / 'geo_txt' / f"{e['id']}.txt"; assert sha(gp) == cr['geo_txt_sha256'], gp; kind = 'squares (text table)'; table_events.append(e['id'])
        for (name, cdi, nresp, dist, la, lo) in read_table(gp): items.append((name, lo, la, nresp, cdi, dist, False))
    elif crows:
        kind = 'city table only'; city_only_events.append(e['id']); sq = utm_square([(lo, la) for (_, _, _, _, la, lo) in crows])
        for (loc, cdi, nresp, dist, la, lo), name in zip(crows, sq): items.append((name, lo, la, nresp, cdi, dist, True))
    else:
        no_data.append(e['id']); continue
    n_in = 0; far = 0.0; n_ev = 0
    for (name, lon, lat, nresp, cdi, dist, at_city) in items:
        m = re.match(r'UTM:\((\d+[A-Z]) (\d+) (\d+) (\d+)\)', name); assert m and m.group(4) == '10000', name
        answers_all += nresp; squares_all += 1; n_ev += nresp
        if not (W <= lon <= E and S <= lat <= N): continue
        n_in += nresp; far = max(far, dist)
        c = cells.setdefault(name, dict(name=name, lon=lon, lat=lat, reports=0, events=0, strongest=-1.0, strongest_event='', years=set(), city_answers=0, at_city=at_city))
        if c['at_city'] and not at_city: c['lon'], c['lat'], c['at_city'] = lon, lat, False                 # a real square centre replaces a city point
        c['reports'] += nresp; c['events'] += 1; c['years'].add(int(e['time_utc'][:4])); c['city_answers'] += nresp if at_city else 0
        if cdi > c['strongest']: c['strongest'] = cdi; c['strongest_event'] = e['id']
    c_in = 0
    for (loc, cdi, nresp, dist, la, lo) in crows:
        city_answers_all += nresp
        if W <= lo <= E and S <= la <= N:
            c_in += nresp; k = (round(la, 4), round(lo, 4)); cc = cities.setdefault(k, dict(lat=la, lon=lo, label=loc, answers=0, events=0, strongest=-1.0, years=set())); cc['answers'] += nresp; cc['events'] += 1; cc['strongest'] = max(cc['strongest'], cdi); cc['years'].add(int(e['time_utc'][:4]))
    per_event.append(dict(id=e['id'], time_utc=e['time_utc'], magnitude=e['magnitude'], longitude=e['longitude'], latitude=e['latitude'], place=e['place'], felt_in_the_list=e['felt'], source_of_squares=kind, answers_in_squares=n_ev, answers_in_frame=n_in, city_table_answers_in_frame=c_in, farthest_square_in_frame_km=far))
names = sorted(cells); C = [cells[n] for n in names]
xy = project([(c['lon'], c['lat']) for c in C]); Z = np.load(IN / 'base.npz'); frame = Z['frame_xy'].astype(float); inside = MPath(frame).contains_points(xy); assert inside.all(), int((~inside).sum())
ev_by_id = {e['id']: e for e in events}
DATA.mkdir(exist_ok=True)
with open(DATA / 'cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['square', 'centre_longitude', 'centre_latitude', 'reports', 'events', 'strongest_cdi', 'class', 'strongest_event', 'strongest_event_date', 'strongest_event_magnitude', 'first_year', 'last_year', 'answers_from_city_tables', 'drawn_at_a_city_point'])
    for c in C: se = ev_by_id[c['strongest_event']]; w.writerow([c['name'], f"{c['lon']:.5f}", f"{c['lat']:.5f}", c['reports'], c['events'], c['strongest'], klass(c['strongest']), c['strongest_event'], se['time_utc'][:10], se['magnitude'], min(c['years']), max(c['years']), c['city_answers'], int(c['at_city'])])
ev_in = [r for r in per_event if r['answers_in_frame'] > 0]
with open(DATA / 'events_in_frame.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(per_event[0]), lineterminator='\n'); w.writeheader(); w.writerows(sorted(ev_in, key=lambda r: -r['answers_in_frame']))
exy = project([(float(r['longitude']), float(r['latitude'])) for r in ev_in]); e_in_frame = MPath(frame).contains_points(exy)
np.savez_compressed(DATA / 'felt.npz', x=xy[:, 0], y=xy[:, 1], reports=np.array([c['reports'] for c in C]), events=np.array([c['events'] for c in C]), strongest=np.array([c['strongest'] for c in C]), event_xy=exy, event_in_frame=e_in_frame, event_mag=np.array([float(r['magnitude']) for r in ev_in]), event_answers=np.array([r['answers_in_frame'] for r in ev_in]))
# ---- the city tables added up by city point (complete: every answer of every event)
CK = sorted(cities); cxy = project([(cities[k]['lon'], cities[k]['lat']) for k in CK])
with open(DATA / 'cities.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['usgs_location', 'latitude', 'longitude', 'answers', 'events', 'strongest_cdi', 'first_year', 'last_year'])
    for k in sorted(CK, key=lambda k: -cities[k]['answers']): c = cities[k]; w.writerow([c['label'], c['lat'], c['lon'], c['answers'], c['events'], c['strongest'], min(c['years']), max(c['years'])])
city_places = {}
for nm, pxy in zip(Z['place_names'], Z['place_xy']):
    d = np.hypot(cxy[:, 0] - pxy[0], cxy[:, 1] - pxy[1]) / 1000; m = d <= 30
    city_places[str(nm)] = {'city_points': int(m.sum()), 'answers': int(sum(cities[CK[i]]['answers'] for i in np.nonzero(m)[0])), 'events': int(max((cities[CK[i]]['events'] for i in np.nonzero(m)[0]), default=0)), 'strongest_cdi': (max(cities[CK[i]]['strongest'] for i in np.nonzero(m)[0]) if m.any() else None),
                            'years': sorted(set().union(*[cities[CK[i]]['years'] for i in np.nonzero(m)[0]])) if m.any() else []}
# ---- the eight places of the base map: answers within 30 km of the point (in the projection; it is distance-true to a few parts in a thousand over 30 km here)
places = {}
for nm, pxy in zip(Z['place_names'], Z['place_xy']):
    d = np.hypot(xy[:, 0] - pxy[0], xy[:, 1] - pxy[1]) / 1000; m = d <= 30
    places[str(nm)] = {'squares': int(m.sum()), 'reports': int(sum(C[i]['reports'] for i in np.nonzero(m)[0])), 'strongest_cdi': (max(C[i]['strongest'] for i in np.nonzero(m)[0]) if m.any() else None), 'nearest_square_with_a_report_km': round(float(d.min()), 1)}
rep = np.array([c['reports'] for c in C]); order = np.sort(rep)[::-1]; k_half = int(np.searchsorted(np.cumsum(order), rep.sum() / 2) + 1)
cl = Counter(klass(c['strongest']) for c in C); top_ev = sorted(ev_in, key=lambda r: -r['answers_in_frame'])[:10]; far_ev = sorted(ev_in, key=lambda r: -r['farthest_square_in_frame_km'])[:5]
years = sorted({int(r['time_utc'][:4]) for r in ev_in}); by_year = Counter(int(r['time_utc'][:4]) for r in ev_in); ans_year = defaultdict(int)
for r in ev_in: ans_year[int(r['time_utc'][:4])] += r['answers_in_frame']
log = {'frame_lon_lat': [W, S, E, N], 'projection': PROJ, 'list': {'events': listed, 'request': (DL / 'request.txt').read_text(encoding='utf-8').splitlines(), 'first_event': events[0]['time_utc'], 'last_event': events[-1]['time_utc'], 'events_without_a_10km_file': no_file},
       'all_events': {'answers_in_squares': answers_all, 'squares_with_answers_counted_by_event': squares_all, 'felt_in_the_list_sum': int(sum(int(e['felt'] or 0) for e in events))},
       'frame': {'squares_with_a_report': len(C), 'reports': int(rep.sum()), 'events_with_a_report_in_the_frame': len(ev_in), 'of_them_with_the_epicentre_in_the_frame': int(e_in_frame.sum()), 'squares_by_strongest_class': dict(cl), 'squares_with_one_report': int((rep == 1).sum()), 'squares_with_10_or_more': int((rep >= 10).sum()),
                 'most_reports_in_one_square': {'square': C[int(rep.argmax())]['name'], 'reports': int(rep.max()), 'lon_lat': [round(C[int(rep.argmax())]['lon'], 3), round(C[int(rep.argmax())]['lat'], 3)]}, 'squares_that_hold_half_of_the_reports': k_half,
                 'strongest': max(({'cdi': c['strongest'], 'square': c['name'], 'event': c['strongest_event'], 'lon_lat': [round(c['lon'], 3), round(c['lat'], 3)]} for c in C), key=lambda d: d['cdi']), 'first_year': years[0], 'last_year': years[-1],
                 'events_by_year': dict(sorted(by_year.items())), 'reports_by_year': dict(sorted(ans_year.items()))},
       'top_events_by_reports_in_frame': [{k: r[k] for k in ('id', 'time_utc', 'magnitude', 'place', 'answers_in_frame', 'farthest_square_in_frame_km')} for r in top_ev], 'farthest_felt_in_frame': [{k: r[k] for k in ('id', 'time_utc', 'magnitude', 'place', 'answers_in_frame', 'farthest_square_in_frame_km')} for r in far_ev],
       'places_30km': places, 'places_30km_from_the_city_tables': city_places,
       'sources_of_squares': {'events_with_a_10km_geojson': listed - len(no_file), 'events_read_from_the_square_text_table': table_events, 'events_with_a_city_table_only': city_only_events, 'events_with_no_table_at_all': no_data,
                              'squares_in_frame_with_city_table_answers': int(sum(1 for c in C if c['city_answers'] > 0)), 'answers_in_frame_from_city_tables_only_events': int(sum(c['city_answers'] for c in C)), 'squares_drawn_at_a_city_point': int(sum(1 for c in C if c['at_city']))},
       'city_tables': {'answers_all_events': city_answers_all, 'answers_in_frame': int(sum(c['answers'] for c in cities.values())), 'city_points_in_frame': len(cities)}}
(DATA / 'felt_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8'); print(json.dumps(log, indent=1, ensure_ascii=False))
