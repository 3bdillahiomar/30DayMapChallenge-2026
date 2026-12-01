"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers of East Africa: merge the station lists into sites, place them in Natural Earth's units, measure the gaps. No network.   python -I prepare_data.py

Reads (SHA-256 asserted)
  downloads/<centre>/stations.txt     FDSN station lists (level=station, format=text) of EarthScope (IRIS DMC), GEOFON (GFZ), EPOS-France (RESIF), IPGP and Raspberry Shake, for 23 to 52 E, 12.5 S to 18.8 N (made by fetch_stations.py)
  downloads/federator/                the FDSN federator's list of the data centres that hold stations in the box, and one request line for each station
  downloads/isc_registry_*/result.html   the International Seismological Centre's registry for a box that holds Somalia and Somaliland, and for a box that holds South Sudan (checks, not drawn)
  downloads/natural_earth/            1:10m countries, land boundary lines, lakes and populated places (copies of files that earlier days of the series used)
East Africa here is the eleven units that the Day 12 map used, as Natural Earth has them: Eritrea, Djibouti, Ethiopia, Somaliland, Somalia, South Sudan, Kenya, Uganda, Rwanda, Burundi and Tanzania (Natural Earth ADM0_A3 ERI, DJI, ETH, SOL, SOM, SDS, KEN, UGA, RWA, BDI, TZA).
Somaliland is its own unit, as in Natural Earth; its line with Somalia is drawn like any other boundary line, in the class Natural Earth gives it.
A station list gives one line for each epoch of a station (network, station, position, start and end time; an empty end time means the epoch is open). Here:
  - network SY (synthetic stations that duplicate real ones) is left out;
  - the epochs of one station code that lie within 0.05 degrees of each other make one SITE (a station code that moved farther makes two sites);
  - the years a site listened are the union of its epochs (an end time later than the day of the download, or none, runs to that day); a site is "listed as operating" if one of its epochs is open on that day;
  - each site gets the code of the Natural Earth polygon that holds it; a site in no polygon gets the nearest polygon within 60 km, else "sea";
  - the positions of Raspberry Shake stations (citizen devices, network AM) are rounded to 0.1 degree and their site names are not kept.
Distances are great-circle distances on a sphere of 6,371 km. For every point of a 0.1 degree grid inside a unit the distance to the nearest site (ever listed, and listed as operating) is computed; the summaries are weighted by the cosine of the latitude.
For every unit with no site, the three sites nearest to its boundary are listed (the boundary cut into steps of 0.01 degrees). The registry tables are read and the stations inside the units are counted.
Projection of the map: equirectangular, true scale at 3 N: x = R cos(3 N) (lon - 37.5 E), y = R lat, in metres (written out in make_map.py).
Writes data/sites.csv, data/countries.csv, data/seismic_log.json, data/geometry.npz (land = the countries in the frame, their coast outline, lakes, boundary lines with their Natural Earth class and pair of units, the eleven units and the sites, projected).
Tools: ogr2ogr from the GDAL command-line tools on PATH; numpy; matplotlib (point-in-polygon only).
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile
from datetime import datetime
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
CENTRES = {'irisdmc': 'EarthScope (IRIS DMC)', 'geofon': 'GEOFON (GFZ)', 'eposfr': 'EPOS-France (RESIF)', 'ipgp': 'IPGP', 'raspishake': 'Raspberry Shake'}
ST = {c: DL / c / 'stations.txt' for c in CENTRES}
FED = DL / 'federator' / 'fedcatalog_request.txt'
ISC = {'somalia_and_somaliland': (DL / 'isc_registry_somalia_and_somaliland' / 'result.html', ['SOM', 'SOL']), 'south_sudan': (DL / 'isc_registry_south_sudan' / 'result.html', ['SDS'])}
NEC, NEB, NEP, NEK = (DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip', DL / 'natural_earth' / 'boundary_lines' / 'ne_10m_admin_0_boundary_lines_land.zip',
                      DL / 'natural_earth' / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip', DL / 'natural_earth' / 'lakes' / 'ne_10m_lakes.zip')
SHA = {ST['irisdmc']: '4a910a808970eb6b3aff85b337cabde4a9547a83019ce448071d4c78296d2cf3', ST['geofon']: '006731416d76f5270754d76310d65dff9324d7ad63a21e989090c2676806f71a', ST['eposfr']: '72c3bac2cd673ce764135f8f725200388d24424b6bfd5f2ad98f9f0a0520c722', ST['ipgp']: 'f68504454556e02d1af69efcc5632ab4b43cf00fdc0eebdae6d5179254bc08f6', ST['raspishake']: '89e1391cf83ca022823fbeca447699a3aeb83e8972d121b807f6b061087b12cd', FED: '238648e062fcbba9beef975ca2f14912242265109c69ee330b911f3ec11390d6', ISC['somalia_and_somaliland'][0]: 'a1feb027f5849f9f3565b1606ff1b60169b2621140137f9a70ddcdafdc12c453', ISC['south_sudan'][0]: 'e908a04f172cc1f3e4eacc7b091e0cfcf5f66c0480066bfd0e21fc6a67151af6',
       NEC: 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6', NEB: '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe',
       NEP: '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251', NEK: '0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a'}
UNITS = [('ERI', 'Eritrea'), ('DJI', 'Djibouti'), ('ETH', 'Ethiopia'), ('SOL', 'Somaliland'), ('SOM', 'Somalia'), ('SDS', 'South Sudan'), ('KEN', 'Kenya'), ('UGA', 'Uganda'), ('RWA', 'Rwanda'), ('BDI', 'Burundi'), ('TZA', 'Tanzania')]
UNIT_CODES = [u[0] for u in UNITS]; UNIT_NAME = dict(UNITS)
W, S, E, N = 23.0, -12.5, 52.0, 18.8                                          # the box that was asked for, and the frame of the map
R, LON0, LAT0 = 6371.0, 37.5, 3.0
MERGE_DEG, SEA_KM, GRID, BSTEP = 0.05, 60.0, 0.1, 0.01
KNOWN_CLASS = 'International boundary (verify)'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR, 'ogr2ogr (GDAL command-line tools) is needed'
AS_OF = datetime.strptime((DL / 'federator' / 'request.txt').read_text(encoding='utf-8').splitlines()[1], '%Y-%m-%dT%H:%M:%SZ')      # the time of the federator request: "today" for open epochs


def ogr_csv(src, out, *extra):
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(out), str(src), *extra], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}); assert r.returncode == 0, r.stderr[:400]


def parse_wkt(wkt):
    """[[ring or line, ...] per polygon or line part] as arrays of lon, lat."""
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')], dtype=np.float64) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]


def hav(la1, lo1, la2, lo2):
    p1, p2, dl = np.radians(la1), np.radians(la2), np.radians(np.asarray(lo2) - lo1)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))


def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))


def densify(a, step=0.25):
    out = [a[:1]]
    for u, v in zip(a[:-1], a[1:]):
        n = int(math.ceil(max(abs(v[0] - u[0]), abs(v[1] - u[1])) / step))
        if n > 1: out.append(u + (v - u) * (np.arange(1, n) / n)[:, None])
        out.append(v[None, :])
    return np.concatenate(out)


def t_of(s): return datetime.fromisoformat(s.strip()[:19]) if s.strip() else None


def touches(a, m=0.0): return bool(a[:, 0].max() >= W - m and a[:, 0].min() <= E + m and a[:, 1].max() >= S - m and a[:, 1].min() <= N + m)


# ---- station lines
lines, skipped_sy = [], 0
for c, path in ST.items():
    for l in path.read_text(encoding='utf-8').splitlines():
        if l.startswith('#') or not l.strip(): continue
        p = [x.strip() for x in l.split('|')]; assert len(p) == 8, l
        if p[0] == 'SY': skipped_sy += 1; continue
        t0, t1 = t_of(p[6]), t_of(p[7]); assert t0 is not None
        lines.append({'centre': c, 'net': p[0], 'sta': p[1], 'lat': float(p[2]), 'lon': float(p[3]), 'site_name': p[5], 't0': t0, 't1': t1})
assert all(W <= r['lon'] <= E and S <= r['lat'] <= N for r in lines)

# ---- sites: one station code, epochs within MERGE_DEG of each other
groups = {}
for r in lines: groups.setdefault((r['net'], r['sta']), []).append(r)
sites = []
for (net, sta), rs in sorted(groups.items()):
    clusters = []
    for r in sorted(rs, key=lambda x: x['t0']):
        for cl in clusters:
            if any(abs(r['lat'] - q['lat']) <= MERGE_DEG and abs(r['lon'] - q['lon']) <= MERGE_DEG for q in cl): cl.append(r); break
        else: clusters.append([r])
    for k, cl in enumerate(clusters):
        iv = sorted((q['t0'], min(q['t1'], AS_OF) if q['t1'] else AS_OF) for q in cl if q['t0'] <= AS_OF); iv = [(a, b) for a, b in iv if b >= a]
        merged = []
        for a, b in iv:
            if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
            else: merged.append([a, b])
        years = sum((b - a).total_seconds() for a, b in merged) / (365.25 * 86400)
        is_open = any((q['t1'] is None or q['t1'] > AS_OF) and q['t0'] <= AS_OF for q in cl)
        first = cl[0]
        sites.append({'id': f'{net}.{sta}' + (f'#{k + 1}' if len(clusters) > 1 else ''), 'net': net, 'sta': sta, 'lat': first['lat'], 'lon': first['lon'], 'first_start': min(q['t0'] for q in cl), 'last_end': None if is_open else max((q['t1'] or q['t0']) for q in cl),
                      'open': is_open, 'years': years, 'epochs': len(cl), 'centres': sorted({q['centre'] for q in cl}), 'site_name': '' if net == 'AM' else first['site_name']})
n_sites = len(sites)

# ---- Natural Earth: countries (the units and their neighbours), boundary lines with their class, lakes, places
with tempfile.TemporaryDirectory() as td:
    td = Path(td); box = [str(W - 3), str(S - 3), str(E + 3), str(N + 3)]
    ogr_csv(f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', td / 'c.csv', '-select', 'ADM0_A3,ADMIN', '-spat', *box, '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEB}/ne_10m_admin_0_boundary_lines_land.shp', td / 'b.csv', '-select', 'ADM0_A3_L,ADM0_A3_R,FEATURECLA', '-spat', *box, '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEK}/ne_10m_lakes.shp', td / 'k.csv', '-select', 'name', '-spat', *box, '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEP}/ne_10m_populated_places_simple.shp', td / 'p.csv', '-select', 'name,adm0_a3,latitude,longitude')
    # the coast: the outline of all countries joined together (as the Day 12 map did), so that land, tint and coast are the same Natural Earth shapes
    r = subprocess.run([OGR, '-q', '-f', 'GPKG', str(td / 'c.gpkg'), f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', '-clipsrc', *box, '-select', 'ADM0_A3', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}); assert r.returncode == 0, r.stderr[:400]
    ogr_csv(td / 'c.gpkg', td / 'coast.csv', '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-lco', 'GEOMETRY=AS_WKT')
    crows = list(csv.DictReader(open(td / 'c.csv', newline='', encoding='utf-8'))); brows = list(csv.DictReader(open(td / 'b.csv', newline='', encoding='utf-8'))); krows = list(csv.DictReader(open(td / 'k.csv', newline='', encoding='utf-8')))
    prows = list(csv.DictReader(open(td / 'p.csv', newline='', encoding='utf-8'))); coast_rows = list(csv.DictReader(open(td / 'coast.csv', newline='', encoding='utf-8'))); assert len(coast_rows) == 1, len(coast_rows)
ctry = {}                                                                     # ADM0_A3 -> (name, list of outer rings)
for r in crows: ctry.setdefault(r['ADM0_A3'], (r['ADMIN'], []))[1].extend(poly[0] for poly in parse_wkt(r['WKT']))
assert all(u in ctry for u in UNIT_CODES), [u for u in UNIT_CODES if u not in ctry]
pts = np.array([[s['lon'], s['lat']] for s in sites]); code_of = np.full(n_sites, '', dtype=object); in_two = 0
for code in UNIT_CODES + [c for c in ctry if c not in UNIT_CODES]:
    m = np.zeros(n_sites, bool)
    for ring in ctry[code][1]:
        if len(ring) >= 4 and touches(ring, 1): m |= MPath(ring).contains_points(pts)
    in_two += int((m & (code_of != '')).sum()); code_of[m & (code_of == '')] = code                                # the units come first, so a site in a unit and in a neighbour's polygon stays in the unit
for i in np.nonzero(code_of == '')[0]:
    best = (1e9, 'sea')
    for code, (name, rings) in ctry.items():
        for ring in rings:
            d = float(hav(sites[i]['lat'], sites[i]['lon'], ring[:, 1], ring[:, 0]).min())
            if d < best[0]: best = (d, code)
    code_of[i] = best[1] if best[0] <= SEA_KM else 'sea'; sites[i]['nearest_country_km'] = round(best[0], 1)
for s, c in zip(sites, code_of): s['country'] = c
names = {c: v[0] for c, v in ctry.items()}; names.update(UNIT_NAME); names['sea'] = 'sea'

# ---- places, distances
pl = lambda name, a3: next((float(p['latitude']), float(p['longitude'])) for p in prows if p['name'] == name and p['adm0_a3'] == a3)
HG, MG = pl('Hargeisa', 'SOL'), pl('Mogadishu', 'SOM')
lat_all = np.array([s['lat'] for s in sites]); lon_all = np.array([s['lon'] for s in sites]); open_all = np.array([s['open'] for s in sites]); yrs = np.array([s['years'] for s in sites])
def nearest(place, mask=None, k=1):
    d = hav(place[0], place[1], lat_all, lon_all); idx = [i for i in np.argsort(d) if (mask is None or mask[i])][:k]
    return [{'id': sites[i]['id'], 'country': sites[i]['country'], 'km': round(float(d[i]), 1), 'first_start': sites[i]['first_start'].strftime('%Y-%m-%d'), 'last_end': sites[i]['last_end'].strftime('%Y-%m-%d') if sites[i]['last_end'] else 'open', 'years': round(sites[i]['years'], 2), 'centres': sites[i]['centres']} for i in idx]
near = {'Hargeisa': {'any': nearest(HG, None, 8), 'open': nearest(HG, open_all, 5)}, 'Mogadishu': {'any': nearest(MG, None, 5), 'open': nearest(MG, open_all, 5)}}

# ---- each unit: a grid of points inside it, the distance to the nearest site
def unit_points(code):
    rings = [r for r in ctry[code][1] if len(r) >= 4]; a = np.concatenate(rings)
    gx, gy = np.meshgrid(np.arange(math.floor(a[:, 0].min() * 10) / 10, a[:, 0].max(), GRID) + GRID / 2, np.arange(math.floor(a[:, 1].min() * 10) / 10, a[:, 1].max(), GRID) + GRID / 2)
    gp = np.column_stack([gx.ravel(), gy.ravel()]); ins = np.zeros(len(gp), bool)
    for ring in rings: ins |= MPath(ring).contains_points(gp)
    return gp[ins]
def dist_to(gp, mask): return np.array([float(hav(la, lo, lat_all[mask], lon_all[mask]).min()) for lo, la in gp])
def wq(d, w, q):
    o = np.argsort(d); return float(d[o][np.searchsorted(np.cumsum(w[o]) / w.sum(), q)])
def dstats(d, w):
    return {'min_km': round(float(d.min()), 1), 'median_km': round(wq(d, w, 0.5), 1), 'p90_km': round(wq(d, w, 0.9), 1), 'max_km': round(float(d.max()), 1), 'share_over_100_km_pct': round(100 * float(w[d > 100].sum() / w.sum()), 1),
            'share_over_200_km_pct': round(100 * float(w[d > 200].sum() / w.sum()), 1), 'share_over_300_km_pct': round(100 * float(w[d > 300].sum() / w.sum()), 1), 'share_over_500_km_pct': round(100 * float(w[d > 500].sum() / w.sum()), 1)}
unit_stats, allp, alld_any, alld_open = {}, [], [], []
for code in UNIT_CODES:
    gp = unit_points(code); w = np.cos(np.radians(gp[:, 1])); da, do = dist_to(gp, np.ones(n_sites, bool)), dist_to(gp, open_all)
    unit_stats[code] = {'grid_points': int(len(gp)), 'any': dstats(da, w), 'open': dstats(do, w)}; allp.append(gp); alld_any.append(da); alld_open.append(do)
gpa = np.concatenate(allp); wa = np.cos(np.radians(gpa[:, 1])); east_africa = {'grid_points': int(len(gpa)), 'any': dstats(np.concatenate(alld_any), wa), 'open': dstats(np.concatenate(alld_open), wa)}

# ---- the units with no site: the sites nearest to their boundary
by = {}
for s in sites:
    b = by.setdefault(s['country'], {'sites': 0, 'sites_1yr_or_more': 0, 'sites_under_1yr': 0, 'station_years': 0.0, 'open_now': 0, 'first_year': 9999})
    b['sites'] += 1; b['station_years'] += s['years']; b['open_now'] += int(s['open']); b['first_year'] = min(b['first_year'], s['first_start'].year)
    b['sites_1yr_or_more' if s['years'] >= 1 else 'sites_under_1yr'] += 1
for b in by.values(): b['station_years'] = round(b['station_years'], 2)
zero_units = [c for c in UNIT_CODES if c not in by]
border = {}
for code in zero_units:
    bnd = np.concatenate([densify(r, BSTEP) for r in ctry[code][1] if len(r) >= 4]); d = np.array([float(hav(sites[i]['lat'], sites[i]['lon'], bnd[:, 1], bnd[:, 0]).min()) for i in range(n_sites)]); o = np.argsort(d)[:4]
    border[code] = [{'site': sites[i]['id'], 'km_from_the_boundary': round(float(d[i]), 2), 'country': sites[i]['country'], 'centres': sites[i]['centres'], 'years': round(sites[i]['years'], 2)} for i in o]

# ---- tables
DATA.mkdir(exist_ok=True)
other = [c for c in by if c not in UNIT_CODES and c != 'sea']
with open(DATA / 'countries.csv', 'w', newline='', encoding='utf-8') as fh:
    wr = csv.writer(fh, lineterminator='\n'); wr.writerow(['code', 'unit', 'sites', 'sites_listened_1_year_or_more', 'sites_under_1_year', 'station_years', 'listed_as_operating', 'first_year', 'median_km_to_nearest_site_ever_listed', 'median_km_to_nearest_site_listed_as_operating', 'share_of_area_over_300_km_from_a_site_listed_as_operating_pct'])
    for code in sorted(UNIT_CODES, key=lambda c: -by.get(c, {}).get('station_years', 0.0)):
        b = by.get(code, {'sites': 0, 'sites_1yr_or_more': 0, 'sites_under_1yr': 0, 'station_years': 0.0, 'open_now': 0, 'first_year': ''}); u = unit_stats[code]
        wr.writerow([code, UNIT_NAME[code], b['sites'], b['sites_1yr_or_more'], b['sites_under_1yr'], b['station_years'], b['open_now'], b['first_year'] if b['sites'] else '', u['any']['median_km'], u['open']['median_km'], u['open']['share_over_300_km_pct']])
    o_ = {k: sum(by[c][k] for c in other) for k in ('sites', 'sites_1yr_or_more', 'sites_under_1yr', 'open_now')}; o_['station_years'] = round(sum(by[c]['station_years'] for c in other), 2)
    wr.writerow(['(other)', 'other countries in the frame', o_['sites'], o_['sites_1yr_or_more'], o_['sites_under_1yr'], o_['station_years'], o_['open_now'], '', '', '', ''])
    if 'sea' in by: wr.writerow(['sea', 'at sea', by['sea']['sites'], by['sea']['sites_1yr_or_more'], by['sea']['sites_under_1yr'], by['sea']['station_years'], by['sea']['open_now'], '', '', '', ''])
def drawn(s): return (round(s['lat'], 1), round(s['lon'], 1)) if s['net'] == 'AM' else (round(s['lat'], 4), round(s['lon'], 4))
with open(DATA / 'sites.csv', 'w', newline='', encoding='utf-8') as fh:
    wr = csv.writer(fh, lineterminator='\n'); wr.writerow(['id', 'network', 'station', 'latitude', 'longitude', 'position_rounded_to_0.1_degree', 'country', 'first_start', 'last_end', 'listed_as_operating', 'years_listened', 'epochs', 'data_centres', 'site_name'])
    for s in sites:
        la, lo = drawn(s); wr.writerow([s['id'], s['net'], s['sta'], la, lo, 'yes' if s['net'] == 'AM' else 'no', s['country'], s['first_start'].strftime('%Y-%m-%d'), s['last_end'].strftime('%Y-%m-%d') if s['last_end'] else '', 'yes' if s['open'] else 'no', round(s['years'], 5), s['epochs'], ';'.join(s['centres']), s['site_name']])
dl = np.array([drawn(s) for s in sites]); sx, sy = proj(dl[:, 1], dl[:, 0])

# ---- geometry, projected: land (the countries in the frame), coast (their outline), lakes, boundary lines with their class and pair of units, the eleven units
def pack(arrs): return (np.concatenate(arrs), np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64))
def projd(a): d = densify(a); x, y = proj(d[:, 0], d[:, 1]); return np.column_stack([x, y]).astype(np.float32)
for code in UNIT_CODES:                                                         # every one of the eleven units lies wholly inside the box that was asked for, so no unit is counted from part of its area
    a = np.concatenate([r_ for r_ in ctry[code][1] if len(r_) >= 4]); assert W <= a[:, 0].min() and a[:, 0].max() <= E and S <= a[:, 1].min() and a[:, 1].max() <= N, code
land_xy = [projd(ring) for code in ctry for ring in ctry[code][1] if len(ring) >= 4 and touches(ring, 1)]
coast_xy = [projd(ln) for part in parse_wkt(coast_rows[0]['geom']) for ln in part if len(ln) >= 2 and touches(ln, 1)]
lake_xy, lake_hole = [], []
for r in krows:
    for poly in parse_wkt(r['WKT']):
        for k, ring in enumerate(poly):
            if len(ring) >= 4 and touches(ring, 2): lake_xy.append(projd(ring)); lake_hole.append(k > 0)
line_xy, line_cls, line_pair, cls_count = [], [], [], {}
for r in brows:
    c = 0 if r['FEATURECLA'] == KNOWN_CLASS else 1; cls_count[r['FEATURECLA']] = cls_count.get(r['FEATURECLA'], 0) + 1
    for part in parse_wkt(r['WKT']):
        for ln in part:
            if len(ln) >= 2 and touches(ln, 2): line_xy.append(projd(ln)); line_cls.append(c); line_pair.append(f"{r['ADM0_A3_L']}|{r['ADM0_A3_R']}|{r['FEATURECLA']}")
unit_xy, unit_code = [], []
for code in UNIT_CODES:
    for ring in ctry[code][1]:
        if len(ring) >= 4: unit_xy.append(projd(ring)); unit_code.append(code)
lxy, loff = pack(land_xy); cxy, coff = pack(coast_xy); kxy, koff = pack(lake_xy); bxy, boff = pack(line_xy); uxy, uoff = pack(unit_xy)
np.savez_compressed(DATA / 'geometry.npz', land_xy=lxy, land_off=loff, coast_xy=cxy, coast_off=coff, lake_xy=kxy, lake_off=koff, lake_hole=np.array(lake_hole, bool), line_xy=bxy, line_off=boff, line_class=np.array(line_cls, np.int8), line_pair=np.array(line_pair),
                    unit_xy=uxy, unit_off=uoff, unit_code=np.array(unit_code), site_x=sx, site_y=sy, site_years=yrs, site_open=open_all, site_country=np.array([s['country'] for s in sites]))

# ---- the ISC registry tables, as a check
def isc_rows(path):
    out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', path.read_text(encoding='utf-8', errors='replace'), flags=re.S):
        cells = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S)]
        if len(cells) >= 10 and cells[0] and cells[0] != 'Net' and re.match(r'^-?\d', cells[2]): out.append({'net': cells[0], 'sta': cells[1], 'lat': float(cells[2]), 'lon': float(cells[3])})
    return out
isc = {}
for name, (path, units) in ISC.items():
    rows = isc_rows(path); ipts = np.array([[r['lon'], r['lat']] for r in rows]); inside = {}
    for u in units:
        m = np.zeros(len(rows), bool)
        for ring in ctry[u][1]:
            if len(ring) >= 4: m |= MPath(ring).contains_points(ipts)
        inside[u] = int(m.sum())
    gp = np.concatenate([unit_points(u) for u in units])
    isc[name] = {'rows': len(rows), 'distinct_codes': len({(r['net'], r['sta']) for r in rows}), 'inside': inside, 'lon_range': [float(ipts[:, 0].min()), float(ipts[:, 0].max())], 'lat_range': [float(ipts[:, 1].min()), float(ipts[:, 1].max())],
                 'nearest_to_the_units_km': round(float(min(hav(r['lat'], r['lon'], gp[:, 1], gp[:, 0]).min() for r in rows)), 1)}

# ---- a few totals
in_units = [s for s in sites if s['country'] in UNIT_CODES]
log = {'as_of_utc': AS_OF.strftime('%Y-%m-%dT%H:%M:%SZ'), 'box_lon_lat': [W, S, E, N], 'lines_read': {c: sum(1 for r in lines if r['centre'] == c) for c in CENTRES}, 'synthetic_lines_left_out': skipped_sy, 'sites': n_sites, 'sites_by_country': {c: by[c]['sites'] for c in by}, 'by_country': by,
       'units': {c: UNIT_NAME[c] for c in UNIT_CODES}, 'sites_in_the_eleven_units': len(in_units), 'station_years_in_the_eleven_units': round(sum(s['years'] for s in in_units), 1), 'units_with_no_site': zero_units, 'sites_listed_as_operating': int(open_all.sum()),
       'operating_by_country': {c: by[c]['open_now'] for c in by if by[c]['open_now']}, 'operating_in_the_eleven_units': int(sum(1 for s in in_units if s['open'])), 'station_years_total': round(float(yrs.sum()), 1), 'sites_under_1_year': int((yrs < 1).sum()), 'share_sites_under_1_year_pct': round(100 * float((yrs < 1).mean()), 1),
       'sites_under_1_week': int((yrs < 7 / 365.25).sum()), 'network_9B': {'sites': int(sum(1 for s in sites if s['net'] == '9B')), 'median_days': round(float(np.median([s['years'] * 365.25 for s in sites if s['net'] == '9B'])), 2), 'countries': sorted({s['country'] for s in sites if s['net'] == '9B'})},
       'raspberry_shake': {'sites': int(sum(1 for s in sites if s['net'] == 'AM')), 'listed_as_operating': int(sum(1 for s in sites if s['net'] == 'AM' and s['open']))}, 'sites_at_sea': int((code_of == 'sea').sum()), 'sites_moved_to_nearest_country': int(sum(1 for s in sites if 'nearest_country_km' in s and s['country'] != 'sea')),
       'sites_under_1_year_in_the_eleven_units': int(sum(1 for s in in_units if s['years'] < 1)), 'share_sites_under_1_year_in_the_eleven_units_pct': round(100 * sum(1 for s in in_units if s['years'] < 1) / len(in_units), 1), 'sites_in_the_frame_outside_the_eleven_units': n_sites - len(in_units),
       'operating_outside_the_eleven_units': int(open_all.sum()) - int(sum(1 for s in in_units if s['open'])), 'network_9B_share_of_the_eleven_units_sites_pct': round(100 * sum(1 for s in in_units if s['net'] == '9B') / len(in_units), 1),
       'sites_in_two_polygons_counted_once': in_two, 'hargeisa': {'lat': HG[0], 'lon': HG[1]}, 'mogadishu': {'lat': MG[0], 'lon': MG[1]}, 'nearest': near, 'distance_to_nearest_site_by_unit': unit_stats, 'distance_to_nearest_site_east_africa': east_africa, 'grid_degrees': GRID, 'area_weighted_by': 'cos(latitude)',
       'nearest_sites_to_the_boundary_of_units_with_no_site': border, 'isc_registry_check': isc, 'merge_deg': MERGE_DEG, 'projection': {'name': 'equirectangular, true scale at 3 N', 'radius_km': R, 'lon0': LON0, 'lat0': LAT0}, 'land_rings': len(land_xy), 'coast_lines': len(coast_xy), 'lakes': len(lake_xy), 'boundary_lines': len(line_xy), 'lines_between_somaliland_and_somalia': sum(1 for p in line_pair if p.startswith(('SOL|SOM', 'SOM|SOL'))),
       'boundary_line_classes_in_the_box': cls_count, 'boundary_lines_not_plain_international': int(sum(line_cls)), 'country_names': {c: names[c] for c in by}}
(DATA / 'seismic_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('by_country', 'country_names', 'distance_to_nearest_site_by_unit', 'nearest', 'isc_registry_check')}, indent=1, default=str)[:5500])
print(open(DATA / 'countries.csv', encoding='utf-8').read())
