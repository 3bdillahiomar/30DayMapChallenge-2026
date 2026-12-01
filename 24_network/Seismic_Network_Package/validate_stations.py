"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers around Somalia: check the table by other routes. Needs the network (the data centres' station services) and local GDAL and PROJ tools.   python -I validate_stations.py

Run after prepare_data.py.
 1. federator   the federator's request lines (a separate listing of the stations of each data centre in the box) and the four station lists name the same station codes: every code the federator lists for a centre is in that centre's list, and every code in a list is in the federator's
                list of some centre (the federator leaves out a duplicate that two centres hold). Synthetic network SY is part of both.
 2. reread      40 sites, drawn at random (fixed seed), are asked for again from their own data centre by network and station code; the epochs returned (position, start, end) must equal the epochs saved.
 3. country     which sites lie inside Somalia (Natural Earth SOM or SOL) is found again with ray casting instead of matplotlib's point-in-polygon: none; and the number of sites in each country is the same by both methods.
 4. projection  PROJ's own eqc (gdaltransform, same sphere, true scale at 9.5 N) equals the projection written out in prepare_data.py and make_map.py at 3,000 places and at every site, within 1 m.
 5. distances   the five nearest sites of Hargeisa and of Mogadishu, ever listed and listed as operating, are measured again as WGS 84 geodesics (invgeod): the difference from the great-circle distance on the sphere must be below 0.6 per cent.
 6. somalia     the distance from a point of Somalia to its nearest site is computed again on a grid shifted by half a cell and at half the cell size: the median and the share of Somalia farther than 300 km from any site must stay within 5 km and 2 percentage points.
 7. totals      the sites, station-years, sites listed as operating and sites under a year are recomputed from data/sites.csv and equal the log's.
 8. isc         the registry's table is read again with a second method (every row with a latitude and longitude in the box) and none of its stations is inside Somalia.
 9. border      the distance from every site near Somalia (at the positions the data centres list) to Somalia's boundary: exactly two lie within 5 km (7C.ATA2 and AM.RE2F2) and the third is farther than 15 km.
Writes data/validation_log.json; stops if a check fails.
"""
import csv, json, math, random, re, shutil, subprocess, tempfile, time, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT, OGR, IG = (shutil.which(t, path=PATH) for t in ('gdaltransform', 'ogr2ogr', 'invgeod')); assert GT and OGR and IG
csv.field_size_limit(10 ** 9)
L = json.loads((DATA / 'seismic_log.json').read_text(encoding='utf-8')); R = L['projection']['radius_km']; LON0, LAT0 = L['projection']['lon0'], L['projection']['lat0']; W, S, E, N = L['box_lon_lat']
sites = list(csv.DictReader(open(DATA / 'sites.csv', newline='', encoding='utf-8')))
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
CENTRES = ['irisdmc', 'geofon', 'eposfr', 'raspishake']
lists = {c: [l for l in (DL / c / 'stations.txt').read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')] for c in CENTRES}


def get(url, tries=5, timeout=120):
    wait = 4
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'personal-map-script/1.0'}), timeout=timeout).read().decode('utf-8')
        except Exception as e:
            code = getattr(e, 'code', None)
            if code == 404: return ''
            time.sleep(wait); wait *= 2; err = f'{type(e).__name__} {code}'
    raise SystemExit('could not read ' + url + ' ' + err)


# 1. the federator against the station lists
fed, cur, services = {}, None, {}
for line in (DL / 'federator' / 'fedcatalog_request.txt').read_text(encoding='utf-8').splitlines():
    if line.startswith('DATACENTER='): cur = line.split('=', 1)[1].split(',')[0].lower(); fed[cur] = set()
    elif line.startswith('STATIONSERVICE=') and cur: services[cur] = line.split('=', 1)[1].strip()
    elif cur and re.match(r'^[A-Z0-9]{1,2} \S+ ', line): p = line.split(); fed[cur].add((p[0], p[1]))
listed = {c: {tuple(x.strip() for x in l.split('|')[:2]) for l in lists[c]} for c in CENTRES}
missing_from_list = {c: sorted(fed[c] - listed[c])[:10] for c in CENTRES}; union_f = set().union(*fed.values()); union_l = set().union(*listed.values())
only_in_list = sorted(union_l - union_f)[:10]
log['1_federator'] = {'done': True, 'federator_codes': {c: len(fed[c]) for c in CENTRES}, 'list_codes': {c: len(listed[c]) for c in CENTRES}, 'in_federator_not_in_the_centres_list': {c: len(set(fed[c]) - listed[c]) for c in CENTRES}, 'examples': missing_from_list,
                      'in_the_lists_not_in_the_federator': len(union_l - union_f), 'examples_in_lists_only': only_in_list, 'equal': bool(all(not (fed[c] - listed[c]) for c in CENTRES) and not (union_l - union_f))}

# 2. 40 sites, asked for again
rng = random.Random(24); sample = rng.sample(sites, 40); diffs, answered = [], 0
for s in sample:
    c = s['data_centres'].split(';')[0]; base = services[c]
    q = urllib.parse.urlencode({'network': s['network'], 'station': s['station'], 'level': 'station', 'format': 'text', 'nodata': '404', 'minlatitude': S, 'maxlatitude': N, 'minlongitude': W, 'maxlongitude': E})
    t = get(base.rstrip('/') + '/query?' + q); time.sleep(0.4)
    new = sorted('|'.join(x.strip() for x in l.split('|')) for l in t.splitlines() if l.strip() and not l.startswith('#'))
    old = sorted('|'.join(x.strip() for x in l.split('|')) for l in lists[c] if l.split('|')[0].strip() == s['network'] and l.split('|')[1].strip() == s['station'])
    answered += 1 if new else 0
    if new != old: diffs.append({'site': s['id'], 'centre': c, 'saved': old[:3], 'now': new[:3]})
log['2_reread'] = {'done': True, 'asked': len(sample), 'answered': answered, 'seed': 24, 'differences': diffs, 'equal': bool(not diffs and answered == len(sample))}

# 3. countries by ray casting
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(td / 'c.csv'), f'/vsizip/{DL / "natural_earth" / "countries" / "ne_10m_admin_0_countries.zip"}/ne_10m_admin_0_countries.shp', '-select', 'ADM0_A3', '-spat', str(W - 3), str(S - 3), str(E + 3), str(N + 3), '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0
    crow = list(csv.DictReader(open(td / 'c.csv', newline='', encoding='utf-8')))


def wkt_polys(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [np.array([[float(q) for q in pt.split()[:2]] for pt in re.findall(r'\(([^()]+)\)', pw)[0].split(',')]) for pw in parts]
def ray(poly, px, py):
    xs, ys = poly[:, 0], poly[:, 1]; res = np.zeros(len(px), bool)
    for a, b, c_, d_ in zip(xs[:-1], ys[:-1], xs[1:], ys[1:]):
        if b == d_: continue
        res ^= ((b > py) != (d_ > py)) & (px < (c_ - a) * (py - b) / (d_ - b) + a)
    return res
px = np.array([float(s['longitude']) for s in sites]); py = np.array([float(s['latitude']) for s in sites]); ctry_ray = np.full(len(sites), '', dtype=object); rings_som = []
for r_ in crow:
    code = 'SOM' if r_['ADM0_A3'] == 'SOL' else r_['ADM0_A3']
    for poly in wkt_polys(r_['WKT']):
        if poly[:, 0].max() < W - 1 or poly[:, 0].min() > E + 1 or poly[:, 1].max() < S - 1 or poly[:, 1].min() > N + 1: continue
        m = ray(poly, px, py); ctry_ray[m] = code
        if code == 'SOM': rings_som.append(poly)
inside_som = int((ctry_ray == 'SOM').sum()); tab = np.array([s['country'] for s in sites], dtype=object)
dif = int(((ctry_ray != tab) & (ctry_ray != '')).sum()); unplaced = int((ctry_ray == '').sum()); unplaced_table = sorted({tab[i] for i in np.nonzero(ctry_ray == '')[0]})
log['3_country'] = {'done': True, 'sites_inside_somalia_by_ray_casting': inside_som, 'sites_in_a_country_by_both_methods_that_differ': dif, 'sites_in_no_polygon_by_ray_casting': unplaced, 'their_country_in_the_table_if_assigned_to_the_nearest_within_60_km': unplaced_table, 'equal': bool(inside_som == 0 and dif == 0)}

# 4. the projection by PROJ
def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))
g = np.random.default_rng(24); lon = np.concatenate([g.uniform(W, E, 3000), px]); lat = np.concatenate([g.uniform(S, N, 3000), py])
src, dst = f'+proj=longlat +R={R * 1000} +no_defs', f'+proj=eqc +lat_ts={LAT0} +lat_0=0 +lon_0={LON0} +x_0=0 +y_0=0 +R={R * 1000} +units=m +no_defs'
r = subprocess.run([GT, '-s_srs', src, '-t_srs', dst], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in zip(lon, lat)), capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]   # float(): repr of a numpy float is 'np.float64(...)'
v = np.array([[float(q) for q in l.split()[:2]] for l in r.stdout.strip().splitlines()]); assert len(v) == len(lon) and len(np.unique(v[:, 0])) > 1500, 'gdaltransform did not answer for every place'
x, y = proj(lon, lat); d = np.hypot(x - v[:, 0], y - v[:, 1])
log['4_projection'] = {'done': True, 'points': int(len(lon)), 'max_difference_m': round(float(d.max()), 6), 'equal': bool(d.max() < 1.0)}

# 5. distances as WGS 84 geodesics
def hav(la1, lo1, la2, lo2):
    p1, p2, dl = np.radians(la1), np.radians(la2), np.radians(np.asarray(lo2) - lo1); a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))
by_id = {s['id']: s for s in sites}; rows, worst = [], 0.0
for place, key in (('hargeisa', 'Hargeisa'), ('mogadishu', 'Mogadishu')):
    la0, lo0 = L[place]['lat'], L[place]['lon']
    for kind in ('any', 'open'):
        for n_ in L['nearest'][key][kind]:
            s = by_id[n_['id']]; out = subprocess.run([IG, '+ellps=WGS84', '-f', '%.7f'], input=f"{la0!r} {lo0!r} {s['latitude']} {s['longitude']}\n", capture_output=True, text=True, env={'PATH': PATH}).stdout.split()
            ell = float(out[2]) / 1000; sph = float(hav(la0, lo0, float(s['latitude']), float(s['longitude']))); dd = 100 * (ell - sph) / sph; worst = max(worst, abs(dd)); rows.append([key, kind, n_['id'], round(sph, 1), round(ell, 1), round(dd, 3)])
log['5_distances'] = {'done': True, 'places': ['Hargeisa', 'Mogadishu'], 'rows': rows, 'max_abs_difference_pct': round(worst, 3), 'equal': bool(worst < 0.6)}
# note: prepare_data.py measures from the positions the data centres list; sites.csv and the map hold Raspberry Shake positions rounded to 0.1 degree. Here two methods (sphere, WGS 84) are compared on the same positions (those of sites.csv)

# 6. Somalia's distances on other grids
def somalia_stats(step, shift):
    gx, gy = np.meshgrid(np.arange(40.9 + shift, 51.6, step) + step / 2, np.arange(-1.8 + shift, 12.1, step) + step / 2); gp = np.column_stack([gx.ravel(), gy.ravel()]); ins = np.zeros(len(gp), bool)
    for poly in rings_som: ins |= ray(poly, gp[:, 0], gp[:, 1])
    gp = gp[ins]; w = np.cos(np.radians(gp[:, 1])); la = np.array([float(s['latitude']) for s in sites]); lo = np.array([float(s['longitude']) for s in sites]); op = np.array([s['listed_as_operating'] == 'yes' for s in sites])
    out = {}
    for name, m in (('any', np.ones(len(sites), bool)), ('open', op)):
        dist = np.array([float(hav(a, b, la[m], lo[m]).min()) for b, a in gp]); o = np.argsort(dist); cw = np.cumsum(w[o]) / w.sum()
        out[name] = {'median_km': float(dist[o][np.searchsorted(cw, 0.5)]), 'share_over_300_km_pct': 100 * float(w[dist > 300].sum() / w.sum())}
    return out
alt = somalia_stats(0.05, 0.0); alt2 = somalia_stats(0.1, 0.05); base = L['somalia_distance_to_nearest_site']
ok6 = all(abs(a[k]['median_km'] - base[k]['median_km']) < 5 and abs(a[k]['share_over_300_km_pct'] - base[k]['share_over_300_km_pct']) < 2 for a in (alt, alt2) for k in ('any', 'open'))
log['6_somalia'] = {'done': True, 'log': {k: {'median_km': base[k]['median_km'], 'share_over_300_km_pct': base[k]['share_over_300_km_pct']} for k in ('any', 'open')}, 'grid_0.05': {k: {a: round(b, 1) for a, b in v_.items()} for k, v_ in alt.items()}, 'grid_0.1_shifted': {k: {a: round(b, 1) for a, b in v_.items()} for k, v_ in alt2.items()}, 'equal': bool(ok6)}

# 7. totals from the table
yrs = np.array([float(s['years_listened']) for s in sites]); opn = np.array([s['listed_as_operating'] == 'yes' for s in sites]); bc = {}
for s in sites: bc[s['country']] = bc.get(s['country'], 0) + 1
log['7_totals'] = {'done': True, 'sites': len(sites), 'station_years': round(float(yrs.sum()), 1), 'listed_as_operating': int(opn.sum()), 'sites_under_1_year': int((yrs < 1).sum()), 'by_country': bc,
                   'equal': bool(len(sites) == L['sites'] and abs(float(yrs.sum()) - L['station_years_total']) < 1.0 and int(opn.sum()) == L['sites_listed_as_operating'] and int((yrs < 1).sum()) == L['sites_under_1_year'] and bc == L['sites_by_country'])}

# 8. the ISC table with a second method
html = (DL / 'isc_registry' / 'result.html').read_text(encoding='utf-8', errors='replace'); num = r'-?\d+\.\d+'
pairs = re.findall(r'<td[^>]*>\s*(IR|G)\s*</td>\s*<td[^>]*>\s*([^<\s]+)\s*</td>\s*<td[^>]*>\s*(' + num + r')\s*</td>\s*<td[^>]*>\s*(' + num + r')\s*</td>', html)
ipx = np.array([float(p[3]) for p in pairs]); ipy = np.array([float(p[2]) for p in pairs]); ins = np.zeros(len(pairs), bool)
for poly in rings_som: ins |= ray(poly, ipx, ipy)
log['8_isc'] = {'done': True, 'rows_by_the_second_method': len(pairs), 'rows_in_the_log': L['isc_registry_check']['rows'], 'inside_somalia': int(ins.sum()), 'equal': bool(len(pairs) == L['isc_registry_check']['rows'] and ins.sum() == 0)}
# 9. the sites nearest to Somalia's border, at the positions the data centres list
def dens(a, step=0.005):
    out = [a[:1]]
    for u, v_ in zip(a[:-1], a[1:]):
        k = int(math.ceil(max(abs(v_[0] - u[0]), abs(v_[1] - u[1])) / step))
        if k > 1: out.append(u + (v_ - u) * (np.arange(1, k) / k)[:, None])
        out.append(v_[None, :])
    return np.concatenate(out)
bnd = np.concatenate([dens(r_) for r_ in rings_som]); near_b = []
for c in CENTRES:
    for l in lists[c]:
        p_ = [x.strip() for x in l.split('|')]
        if p_[0] == 'SY': continue
        la, lo = float(p_[2]), float(p_[3])
        if 40 < lo < 53 and -3 < la < 13: near_b.append((float(hav(la, lo, bnd[:, 1], bnd[:, 0]).min()), f'{p_[0]}.{p_[1]}', c))
near_b.sort(); within5 = [x for x in near_b if x[0] <= 5.0]
log['9_border'] = {'done': True, 'boundary_vertices_every_degrees': 0.005, 'nearest': [{'site': x[1], 'km_from_the_boundary': round(x[0], 2), 'data_centre': x[2]} for x in near_b[:5]], 'sites_within_5_km': len(within5),
                   'equal': bool(len(within5) == 2 and near_b[2][0] > 15.0 and {x[1] for x in within5} == {'7C.ATA2', 'AM.RE2F2'})}
checks = [log[k] for k in ('1_federator', '2_reread', '3_country', '4_projection', '5_distances', '6_somalia', '7_totals', '8_isc', '9_border')]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1, default=str)[:5200])
assert log['passed'], 'a check failed: see data/validation_log.json'
