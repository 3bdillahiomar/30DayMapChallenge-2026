"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers of East Africa: check the table by other routes. Needs the network (the data centres' station services) and local GDAL and PROJ tools.   python -I validate_stations.py

Run after prepare_data.py. Each check uses a method that prepare_data.py does not use, or the same method on other input.
 1. federator   the federator's request lines (a separate listing of the stations of each data centre in the box) and the five station lists name the same station codes: every code the federator lists for a centre is in that centre's list, and every code in a list is in the federator's
                list of some centre (the federator leaves out a duplicate that two centres hold). Synthetic network SY is part of both.
 2. reread      40 sites, drawn at random (fixed seed), and the sites of the IPGP list, are asked for again from every data centre that lists them, by network and station code; the epochs returned (position, start, end) must equal the epochs saved.
 3. country     the Natural Earth unit of every site is found again with ray casting instead of matplotlib's point-in-polygon: no site in two polygons; every site in a polygon has the unit of data/sites.csv; a site in no polygon has the unit that the nearest polygon vertex (60 km at most) or "sea"
                gives; the number of sites in each of the eleven units is the same by both methods; Somaliland, Somalia and South Sudan hold none.
 4. projection  PROJ's own eqc (gdaltransform, same sphere, true scale at 3 N) equals the projection written out in prepare_data.py and make_map.py at 3,000 places and at every site, within 1 m; the sites in data/geometry.npz sit where data/sites.csv puts them.
 5. distances   the five nearest sites of Hargeisa and of Mogadishu, ever listed and listed as operating, are measured again as WGS 84 geodesics (invgeod): the difference from the great-circle distance on the sphere must be below 0.6 per cent.
 6. units       the distance from a point of each of the eleven units to its nearest site is computed again on a grid shifted by half a cell and at half the cell size, from sites rebuilt from the station lists (check 7): for every unit the median and the share farther than 300 km from
                any site (ever listed and listed as operating) must stay within 5 km and 2 percentage points (3 km and 4 points in Rwanda, Burundi and Djibouti, which hold 200 grid points or fewer).
 7. rebuild     the sites are rebuilt from the five station lists with another routine (connected epochs, sweep line for the years): same site codes, positions (rounded as published for Raspberry Shake), years listened (0.00002 year, the rounding of the table), listed-as-operating flags;
                the totals, the numbers by unit, and the station-years of the eleven units equal the log's.
 8. isc         the registry tables of the two boxes are read again with a second method (every row with a network code, a station code, a latitude and a longitude) and none of their stations is inside Somalia, Somaliland or South Sudan.
 9. border      the distance from every station line of the five lists (every epoch, at the position the data centre lists) to the boundary of each unit with no site: the sites within 5 km are the ones in the log, and the next one is farther than 15 km.
10. frame       the eleven units lie wholly inside the box that was asked for; Natural Earth has a line between Somaliland and Somalia, and it is in the geometry file with its own class.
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
CENTRES = ['irisdmc', 'geofon', 'eposfr', 'ipgp', 'raspishake']
UNITS = list(L['units'])                                                      # the eleven Natural Earth codes
ZERO = list(L['units_with_no_site'])
AS_OF = datetime.strptime((DL / 'federator' / 'request.txt').read_text(encoding='utf-8').splitlines()[1], '%Y-%m-%dT%H:%M:%SZ')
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
assert set(fed) == set(CENTRES), (sorted(fed), CENTRES)
listed = {c: {tuple(x.strip() for x in l.split('|')[:2]) for l in lists[c]} for c in CENTRES}
missing_from_list = {c: sorted(fed[c] - listed[c])[:10] for c in CENTRES}; union_f = set().union(*fed.values()); union_l = set().union(*listed.values())
only_in_list = sorted(union_l - union_f)[:10]
log['1_federator'] = {'done': True, 'federator_codes': {c: len(fed[c]) for c in CENTRES}, 'list_codes': {c: len(listed[c]) for c in CENTRES}, 'in_federator_not_in_the_centres_list': {c: len(set(fed[c]) - listed[c]) for c in CENTRES}, 'examples': missing_from_list,
                      'in_the_lists_not_in_the_federator': len(union_l - union_f), 'examples_in_lists_only': only_in_list, 'equal': bool(all(not (fed[c] - listed[c]) for c in CENTRES) and not (union_l - union_f))}

# 2. 40 sites and the IPGP sites, asked for again from every data centre that lists them
rng = random.Random(24); sample = rng.sample(sites, 40); ids = {s['id'] for s in sample}
sample += [s for s in sites if 'ipgp' in s['data_centres'].split(';') and s['id'] not in ids]
diffs, answered, asked = [], 0, 0
for s in sample:
    for c in s['data_centres'].split(';'):
        base = services[c]
        q = urllib.parse.urlencode({'network': s['network'], 'station': s['station'], 'level': 'station', 'format': 'text', 'nodata': '404', 'minlatitude': S, 'maxlatitude': N, 'minlongitude': W, 'maxlongitude': E})
        t = get(base.rstrip('/') + '/query?' + q); time.sleep(0.4); asked += 1
        new = sorted('|'.join(x.strip() for x in l.split('|')) for l in t.splitlines() if l.strip() and not l.startswith('#'))
        old = sorted('|'.join(x.strip() for x in l.split('|')) for l in lists[c] if l.split('|')[0].strip() == s['network'] and l.split('|')[1].strip() == s['station'])
        answered += 1 if new else 0
        if new != old: diffs.append({'site': s['id'], 'centre': c, 'saved': old[:3], 'now': new[:3]})
log['2_reread'] = {'done': True, 'sites': len(sample), 'questions_asked': asked, 'answered': answered, 'seed': 24, 'ipgp_sites_included': sum('ipgp' in s['data_centres'] for s in sample), 'differences': diffs, 'equal': bool(not diffs and answered == asked)}

# 3. units by ray casting
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(td / 'c.csv'), f'/vsizip/{DL / "natural_earth" / "countries" / "ne_10m_admin_0_countries.zip"}/ne_10m_admin_0_countries.shp', '-select', 'ADM0_A3,ADMIN', '-spat', str(W - 3), str(S - 3), str(E + 3), str(N + 3), '-lco', 'GEOMETRY=AS_WKT'],
                       capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0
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
def hav(la1, lo1, la2, lo2):
    p1, p2, dl = np.radians(la1), np.radians(la2), np.radians(np.asarray(lo2) - lo1); a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))
def dens(a, step=0.005):
    out = [a[:1]]
    for u, v_ in zip(a[:-1], a[1:]):
        k = int(math.ceil(max(abs(v_[0] - u[0]), abs(v_[1] - u[1])) / step))
        if k > 1: out.append(u + (v_ - u) * (np.arange(1, k) / k)[:, None])
        out.append(v_[None, :])
    return np.concatenate(out)

rings = {}; ne_name = {}                                                      # code -> outer rings (all polygons)
for r_ in crow:
    ne_name[r_['ADM0_A3']] = r_['ADMIN']
    for poly in wkt_polys(r_['WKT']):
        if poly[:, 0].max() < W - 1 or poly[:, 0].min() > E + 1 or poly[:, 1].max() < S - 1 or poly[:, 1].min() > N + 1: continue
        rings.setdefault(r_['ADM0_A3'], []).append(poly)
assert all(u in rings for u in UNITS)
px = np.array([float(s['longitude']) for s in sites]); py = np.array([float(s['latitude']) for s in sites])
# the table holds Raspberry Shake positions rounded to 0.1 degree; the unit was found from the position the centre lists. A site within 0.1 degree of a boundary could differ, so the raw position is used here
raw_pos = {}
for c in CENTRES:
    for l in lists[c]:
        p_ = [x.strip() for x in l.split('|')]
        if p_[0] != 'SY': raw_pos.setdefault((p_[0], p_[1]), []).append((float(p_[2]), float(p_[3])))
ctry_ray = np.full(len(sites), '', dtype=object); n_hits = np.zeros(len(sites), int); rpx = px.copy(); rpy = py.copy()
for i, s in enumerate(sites):                                                  # the raw position of the first epoch of the site, as prepare_data.py used it
    cand = raw_pos[(s['network'], s['station'])]; la0, lo0 = float(s['latitude']), float(s['longitude'])
    if s['network'] == 'AM': la0, lo0 = min(cand, key=lambda t: abs(t[0] - la0) + abs(t[1] - lo0))      # the nearest listed position to the rounded one
    rpx[i], rpy[i] = lo0, la0
for code, polys in rings.items():
    for poly in polys:
        m = ray(poly, rpx, rpy); n_hits += m; ctry_ray[m & (ctry_ray == '')] = code
tab = np.array([s['country'] for s in sites], dtype=object)
unplaced = np.nonzero(ctry_ray == '')[0]; unplaced_ok = 0; unplaced_rows = []
for i in unplaced:
    best = (1e9, 'sea')
    for code, polys in rings.items():
        for poly in polys:
            if poly[:, 0].max() < rpx[i] - 2 or poly[:, 0].min() > rpx[i] + 2 or poly[:, 1].max() < rpy[i] - 2 or poly[:, 1].min() > rpy[i] + 2: continue
            bd = dens(poly); d = float(hav(rpy[i], rpx[i], bd[:, 1], bd[:, 0]).min())
            if d < best[0]: best = (d, code)
    want = best[1] if best[0] <= 60.0 else 'sea'; unplaced_ok += int(want == tab[i]); unplaced_rows.append([sites[i]['id'], tab[i], want, round(best[0], 1)])
dif = int(((ctry_ray != tab) & (ctry_ray != '')).sum())
cnt_ray = {u: int((ctry_ray == u).sum()) for u in UNITS}; cnt_tab = {u: int((tab == u).sum()) for u in UNITS}; cnt_unplaced_to_unit = {u: int(sum(1 for i in unplaced if tab[i] == u)) for u in UNITS}
log['3_country'] = {'done': True, 'sites_in_two_polygons': int((n_hits > 1).sum()), 'sites_in_a_polygon_whose_unit_differs_from_the_table': dif, 'sites_in_no_polygon': int(len(unplaced)), 'sites_in_no_polygon_with_the_same_assignment_by_the_second_method': unplaced_ok, 'sites_in_no_polygon_rows': unplaced_rows,
                    'sites_in_each_unit_by_ray_casting': cnt_ray, 'sites_in_each_unit_in_the_table': cnt_tab, 'sites_in_no_polygon_assigned_to_a_unit': {u: n for u, n in cnt_unplaced_to_unit.items() if n}, 'sites_in_the_units_with_no_site_by_ray_casting': {u: cnt_ray[u] for u in ZERO},
                    'equal': bool(not (n_hits > 1).any() and dif == 0 and unplaced_ok == len(unplaced) and all(cnt_ray[u] + cnt_unplaced_to_unit[u] == cnt_tab[u] for u in UNITS) and all(cnt_ray[u] == 0 and cnt_tab[u] == 0 for u in ZERO) and sorted(ZERO) == sorted(u for u in UNITS if cnt_tab[u] == 0))}

# 4. the projection by PROJ
def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))
g = np.random.default_rng(24); lon = np.concatenate([g.uniform(W, E, 3000), px]); lat = np.concatenate([g.uniform(S, N, 3000), py])
src, dst = f'+proj=longlat +R={R * 1000} +no_defs', f'+proj=eqc +lat_ts={LAT0} +lat_0=0 +lon_0={LON0} +x_0=0 +y_0=0 +R={R * 1000} +units=m +no_defs'
r = subprocess.run([GT, '-s_srs', src, '-t_srs', dst], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in zip(lon, lat)), capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]   # float(): repr of a numpy float is 'np.float64(...)'
v = np.array([[float(q) for q in l.split()[:2]] for l in r.stdout.strip().splitlines()]); assert len(v) == len(lon) and len(np.unique(v[:, 0])) > 1500, 'gdaltransform did not answer for every place'
x, y = proj(lon, lat); d = np.hypot(x - v[:, 0], y - v[:, 1])
z = np.load(DATA / 'geometry.npz'); gx_, gy_ = proj(px, py); dg = float(np.hypot(z['site_x'] - gx_, z['site_y'] - gy_).max())
log['4_projection'] = {'done': True, 'points': int(len(lon)), 'max_difference_m': round(float(d.max()), 6), 'sites_in_geometry_file_max_difference_from_sites_csv_m': round(dg, 3), 'equal': bool(d.max() < 1.0 and dg < 1.0 and len(z['site_x']) == len(sites))}

# 5. distances as WGS 84 geodesics
by_id = {s['id']: s for s in sites}; rows, worst = [], 0.0
for place, key in (('hargeisa', 'Hargeisa'), ('mogadishu', 'Mogadishu')):
    la0, lo0 = L[place]['lat'], L[place]['lon']
    for kind in ('any', 'open'):
        for n_ in L['nearest'][key][kind]:
            s = by_id[n_['id']]; out = subprocess.run([IG, '+ellps=WGS84', '-f', '%.7f'], input=f"{la0!r} {lo0!r} {s['latitude']} {s['longitude']}\n", capture_output=True, text=True, env={'PATH': PATH}).stdout.split()
            ell = float(out[2]) / 1000; sph = float(hav(la0, lo0, float(s['latitude']), float(s['longitude']))); dd = 100 * (ell - sph) / sph; worst = max(worst, abs(dd)); rows.append([key, kind, n_['id'], round(sph, 1), round(ell, 1), round(dd, 3)])
log['5_distances'] = {'done': True, 'places': ['Hargeisa', 'Mogadishu'], 'rows': rows, 'max_abs_difference_pct': round(worst, 3), 'equal': bool(worst < 0.6)}
# note: prepare_data.py measures from the positions the data centres list; sites.csv and the map hold Raspberry Shake positions rounded to 0.1 degree. Here two methods (sphere, WGS 84) are compared on the same positions (those of sites.csv)

# 7. the sites rebuilt from the lists with another routine (before check 6, which uses them)
epochs = {}
for c in CENTRES:
    for l in lists[c]:
        p_ = [x.strip() for x in l.split('|')]
        if p_[0] == 'SY': continue
        t0 = datetime.fromisoformat(p_[6][:19]); t1 = datetime.fromisoformat(p_[7][:19]) if p_[7] else None
        epochs.setdefault((p_[0], p_[1]), []).append((t0, t1, float(p_[2]), float(p_[3]), c))
reb = {}
for (net, sta), eps in epochs.items():
    eps.sort(key=lambda e: e[0]); parent = list(range(len(eps)))
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for a in range(len(eps)):
        for b in range(a + 1, len(eps)):
            if abs(eps[a][2] - eps[b][2]) <= 0.05 and abs(eps[a][3] - eps[b][3]) <= 0.05: parent[find(b)] = find(a)
    comps = {}
    for a in range(len(eps)): comps.setdefault(find(a), []).append(a)
    comps = sorted(comps.values(), key=lambda m: min(eps[a][0] for a in m))
    for k, m in enumerate(comps):
        ev = []
        for a in m:                                                            # sweep line over the start and end of each epoch
            t0, t1 = eps[a][0], eps[a][1]
            if t0 > AS_OF: continue
            end = min(t1, AS_OF) if t1 else AS_OF
            if end >= t0: ev.append((t0, 1)); ev.append((end, -1))
        ev.sort(key=lambda e: (e[0], -e[1])); depth, last, secs = 0, None, 0.0
        for t, dlt in ev:
            if depth > 0: secs += (t - last).total_seconds()
            depth += dlt; last = t
        first = eps[min(m, key=lambda a: eps[a][0])]
        opn = any((eps[a][1] is None or eps[a][1] > AS_OF) and eps[a][0] <= AS_OF for a in m)
        reb[f'{net}.{sta}' + (f'#{k + 1}' if len(comps) > 1 else '')] = {'lat': first[2], 'lon': first[3], 'years': secs / (365.25 * 86400), 'open': opn, 'net': net}
tab_ids = {s['id'] for s in sites}; same_ids = set(reb) == tab_ids
dy = max((abs(reb[s['id']]['years'] - float(s['years_listened'])) for s in sites if s['id'] in reb), default=9); flag_diff = sum(1 for s in sites if s['id'] in reb and reb[s['id']]['open'] != (s['listed_as_operating'] == 'yes'))
def pub(r_): return (round(r_['lat'], 1), round(r_['lon'], 1)) if r_['net'] == 'AM' else (round(r_['lat'], 4), round(r_['lon'], 4))
pos_diff = sum(1 for s in sites if s['id'] in reb and pub(reb[s['id']]) != (float(s['latitude']), float(s['longitude'])))
yrs = np.array([float(s['years_listened']) for s in sites]); opn = np.array([s['listed_as_operating'] == 'yes' for s in sites]); bc = {}
for s in sites: bc[s['country']] = bc.get(s['country'], 0) + 1
in_units = np.array([s['country'] in UNITS for s in sites])
cty = {r_['code']: r_ for r_ in csv.DictReader(open(DATA / 'countries.csv', newline='', encoding='utf-8'))}
by_unit_ok = all(int(cty[u]['sites']) == bc.get(u, 0) and abs(float(cty[u]['station_years']) - sum(float(s['years_listened']) for s in sites if s['country'] == u)) < 0.06 and int(cty[u]['listed_as_operating']) == sum(1 for s in sites if s['country'] == u and s['listed_as_operating'] == 'yes') for u in UNITS)
log['7_rebuild'] = {'done': True, 'sites_rebuilt': len(reb), 'sites_in_the_table': len(sites), 'same_site_codes': bool(same_ids), 'max_difference_in_years_listened': round(float(dy), 5), 'operating_flags_that_differ': int(flag_diff), 'published_positions_that_differ': int(pos_diff),
                    'sites': len(sites), 'station_years': round(float(yrs.sum()), 1), 'listed_as_operating': int(opn.sum()), 'sites_under_1_year': int((yrs < 1).sum()), 'sites_in_the_eleven_units': int(in_units.sum()), 'station_years_in_the_eleven_units': round(float(yrs[in_units].sum()), 1),
                    'operating_in_the_eleven_units': int((opn & in_units).sum()), 'sites_under_1_year_in_the_eleven_units': int(((yrs < 1) & in_units).sum()), 'by_country': bc,
                    'equal': bool(same_ids and dy < 0.00002 and flag_diff == 0 and pos_diff == 0 and len(sites) == L['sites'] and abs(float(yrs.sum()) - L['station_years_total']) < 0.06 and int(opn.sum()) == L['sites_listed_as_operating'] and int((yrs < 1).sum()) == L['sites_under_1_year'] and bc == L['sites_by_country']
                                  and int(in_units.sum()) == L['sites_in_the_eleven_units'] and abs(float(yrs[in_units].sum()) - L['station_years_in_the_eleven_units']) < 0.06 and int((opn & in_units).sum()) == L['operating_in_the_eleven_units']
                                  and int(((yrs < 1) & in_units).sum()) == L['sites_under_1_year_in_the_eleven_units'] and by_unit_ok)}

# 6. each unit's distances on other grids, from the rebuilt sites (raw positions)
rla = np.array([reb[i]['lat'] for i in sorted(reb)]); rlo = np.array([reb[i]['lon'] for i in sorted(reb)]); rop = np.array([reb[i]['open'] for i in sorted(reb)])
def unit_stats(code, step, shift):
    polys = rings[code]; a = np.concatenate(polys)
    gx, gy = np.meshgrid(np.arange(math.floor(a[:, 0].min()) + shift, a[:, 0].max(), step) + step / 2, np.arange(math.floor(a[:, 1].min()) + shift, a[:, 1].max(), step) + step / 2); gp = np.column_stack([gx.ravel(), gy.ravel()]); ins = np.zeros(len(gp), bool)
    for poly in polys: ins |= ray(poly, gp[:, 0], gp[:, 1])
    gp = gp[ins]; w = np.cos(np.radians(gp[:, 1])); out = {'grid_points': int(len(gp))}
    for name, m in (('any', np.ones(len(rla), bool)), ('open', rop)):
        dist = np.array([float(hav(la_, lo_, rla[m], rlo[m]).min()) for lo_, la_ in gp]); o = np.argsort(dist); cw = np.cumsum(w[o]) / w.sum()
        out[name] = {'median_km': float(dist[o][np.searchsorted(cw, 0.5)]), 'share_over_300_km_pct': 100 * float(w[dist > 300].sum() / w.sum())}
    return out
rows6, ok6, worst6 = {}, True, {'median_km': 0.0, 'share_pp': 0.0}
for u in UNITS:
    base = L['distance_to_nearest_site_by_unit'][u]; small = base['grid_points'] <= 250; tm, ts = (3.0, 4.0) if small else (5.0, 2.0)
    alt = unit_stats(u, 0.05, 0.0); alt2 = unit_stats(u, 0.1, 0.05); rows6[u] = {'grid_points_log': base['grid_points'], 'grid_points_0.05': alt['grid_points'], 'tolerance_km_and_points': [tm, ts]}
    for k in ('any', 'open'):
        lg = {'median_km': base[k]['median_km'], 'share_over_300_km_pct': base[k]['share_over_300_km_pct']}
        for nm, a_ in (('grid_0.05', alt), ('grid_0.1_shifted', alt2)):
            dm = abs(a_[k]['median_km'] - lg['median_km']); dsh = abs(a_[k]['share_over_300_km_pct'] - lg['share_over_300_km_pct']); worst6['median_km'] = max(worst6['median_km'], dm); worst6['share_pp'] = max(worst6['share_pp'], dsh)
            ok6 &= bool(dm < tm and dsh < ts); rows6[u][f'{k}_{nm}'] = {'median_km': round(a_[k]['median_km'], 1), 'share_over_300_km_pct': round(a_[k]['share_over_300_km_pct'], 1), 'difference_median_km': round(dm, 1), 'difference_share_points': round(dsh, 1)}
        rows6[u][f'{k}_log'] = {a: round(b, 1) for a, b in lg.items()}
log['6_units'] = {'done': True, 'largest_difference_in_a_median_km': round(worst6['median_km'], 2), 'largest_difference_in_a_share_points': round(worst6['share_pp'], 2), 'units': rows6, 'equal': bool(ok6)}

# 8. the ISC tables with a second method
num = r'-?\d+\.\d+'; isc_log = {}; ok8 = True
for name, (units_) in (('somalia_and_somaliland', ['SOM', 'SOL']), ('south_sudan', ['SDS'])):
    html = (DL / f'isc_registry_{name}' / 'result.html').read_text(encoding='utf-8', errors='replace')
    pairs = re.findall(r'<td[^>]*>\s*([A-Z0-9]{1,2})\s*</td>\s*<td[^>]*>\s*([^<\s]+)\s*</td>\s*<td[^>]*>\s*(' + num + r')\s*</td>\s*<td[^>]*>\s*(' + num + r')\s*</td>', html)
    ipx = np.array([float(p[3]) for p in pairs]); ipy = np.array([float(p[2]) for p in pairs]); ins = np.zeros(len(pairs), bool)
    for u in units_:
        for poly in rings[u]: ins |= ray(poly, ipx, ipy)
    isc_log[name] = {'rows_by_the_second_method': len(pairs), 'rows_in_the_log': L['isc_registry_check'][name]['rows'], 'inside_the_units': int(ins.sum()), 'units': units_}; ok8 &= bool(len(pairs) == L['isc_registry_check'][name]['rows'] and ins.sum() == 0)
log['8_isc'] = {'done': True, 'boxes': isc_log, 'equal': bool(ok8)}

# 9. the stations nearest to the boundary of each unit with no site, from every station line
lines_ = [(float(l.split('|')[2]), float(l.split('|')[3]), f"{l.split('|')[0].strip()}.{l.split('|')[1].strip()}", c) for c in CENTRES for l in lists[c] if l.split('|')[0].strip() != 'SY']
la_all = np.array([a[0] for a in lines_]); lo_all = np.array([a[1] for a in lines_]); b9 = {}; ok9 = True
for u in ZERO:
    bnd = np.concatenate([dens(r_) for r_ in rings[u]]); near_b = {}
    for la, lo, code, c in lines_:
        if not (min(bnd[:, 0]) - 1 < lo < max(bnd[:, 0]) + 1 and min(bnd[:, 1]) - 1 < la < max(bnd[:, 1]) + 1): continue
        d_ = float(hav(la, lo, bnd[:, 1], bnd[:, 0]).min()); near_b[code] = min(near_b.get(code, 1e9), d_)
    order = sorted(near_b.items(), key=lambda kv: kv[1]); within5 = [k for k, v_ in order if v_ <= 5.0]
    lg = L['nearest_sites_to_the_boundary_of_units_with_no_site'][u]; lg_within = sorted(x['site'].split('#')[0] for x in lg if x['km_from_the_boundary'] <= 5.0)
    agree = sorted(within5) == lg_within and order[len(within5)][1] > 15.0 and all(abs(near_b[x['site'].split('#')[0]] - x['km_from_the_boundary']) < 0.2 for x in lg[:len(within5) + 1] if x['site'].split('#')[0] in near_b)
    b9[u] = {'sites_within_5_km': [[k, round(near_b[k], 2)] for k in within5], 'next_nearest': [[k, round(v_, 2)] for k, v_ in order[len(within5):len(within5) + 2]], 'in_the_log_within_5_km': lg_within, 'equal': bool(agree)}; ok9 &= bool(agree)
log['9_border'] = {'done': True, 'boundary_vertices_every_degrees': 0.005, 'units': b9, 'equal': bool(ok9)}

# 10. the frame, and the line between Somaliland and Somalia
a_ = {u: np.concatenate(rings[u]) for u in UNITS}; inside_box = all(W <= a_[u][:, 0].min() and a_[u][:, 0].max() <= E and S <= a_[u][:, 1].min() and a_[u][:, 1].max() <= N for u in UNITS)
pairs_ = z['line_pair'].tolist(); sol_som = [p for p in pairs_ if p.startswith(('SOL|SOM', 'SOM|SOL'))]
log['10_frame'] = {'done': True, 'units_found_in_natural_earth': {u: ne_name[u] for u in UNITS}, 'extent_lon_lat_of_the_eleven_units': [round(min(a_[u][:, 0].min() for u in UNITS), 2), round(min(a_[u][:, 1].min() for u in UNITS), 2), round(max(a_[u][:, 0].max() for u in UNITS), 2), round(max(a_[u][:, 1].max() for u in UNITS), 2)],
                   'box': [W, S, E, N], 'lines_between_somaliland_and_somalia_in_the_geometry_file': sol_som, 'equal': bool(inside_box and len(sol_som) == 1 and 'Disputed' in sol_som[0] and ne_name['SOL'] == 'Somaliland' and ne_name['SOM'] == 'Somalia' and len(UNITS) == 11)}

checks = [log[k] for k in ('1_federator', '2_reread', '3_country', '4_projection', '5_distances', '6_units', '7_rebuild', '8_isc', '9_border', '10_frame')]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k]['equal'] for k in ('1_federator', '2_reread', '3_country', '4_projection', '5_distances', '6_units', '7_rebuild', '8_isc', '9_border', '10_frame')}, indent=1))
for k in ('1_federator', '2_reread', '3_country', '4_projection', '7_rebuild', '9_border', '10_frame'): print(k, json.dumps({a: b for a, b in log[k].items() if a not in ('examples', 'sites_in_no_polygon_rows', 'by_country')}, default=str)[:1500])
print('6_units largest difference from the log on another grid (km in a median, points in a share):', {k: round(v_, 2) for k, v_ in worst6.items()})
assert log['passed'], 'a check failed: see data/validation_log.json'
