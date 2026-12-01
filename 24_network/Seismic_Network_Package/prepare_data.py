"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers around Somalia: merge the station lists into sites, place them in countries, measure the gaps. No network.   python -I prepare_data.py

Reads (SHA-256 asserted)
  downloads/irisdmc, geofon, eposfr, raspishake /stations.txt   FDSN station lists (level=station, format=text) of EarthScope (IRIS DMC), GEOFON (GFZ), EPOS-France (RESIF) and Raspberry Shake, for 30 to 62 E, 5 S to 24 N (made by fetch_stations.py)
  downloads/federator/fedcatalog_request.txt                    the FDSN federator's list of the data centres that hold stations in the box, and one request line for each station
  downloads/isc_registry/result.html                            the International Seismological Centre's registry for 2 S to 12.5 N, 40.5 to 52 E (a check, not drawn)
  downloads/natural_earth/                                      1:10m countries and land boundary lines, 1:50m land, 1:10m populated places (copies of the files of Days 7, 12 and 22)
A station list gives one line for each epoch of a station (network, station, position, start and end time; an empty end time means the epoch is open). Here:
  - network SY (synthetic stations that duplicate real ones) is left out;
  - the epochs of one station code that lie within 0.05 degrees of each other make one SITE (a station code that moved farther makes two sites);
  - the years a site listened are the union of its epochs (an end time later than the day of the download, or none, runs to that day); a site is "listed as operating" if one of its epochs is open on that day;
  - each site gets the country of the Natural Earth polygon that holds it (Somalia = the polygons SOM and SOL together); a site in no polygon gets the nearest country within 60 km, else "sea";
  - the positions of Raspberry Shake stations (citizen devices, network AM) are rounded to 0.1 degree and their site names are not kept.
Distances are great-circle distances on a sphere of 6,371 km. For every point of a 0.1 degree grid inside Somalia the distance to the nearest site (ever listed, and listed as operating) is computed; the summaries are weighted by the cosine of the latitude.
Projection of the map: equirectangular, true scale at 9.5 N: x = R cos(9.5 N) (lon - 46 E), y = R lat, in metres (written out in make_map.py).
Writes data/sites.csv, data/countries.csv, data/seismic_log.json, data/geometry.npz (land, boundary lines, the outline of Somalia (SOM and SOL together) and the sites, projected).
Tools: ogr2ogr from the GDAL command-line tools on PATH; numpy; matplotlib (point-in-polygon only).
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile
from datetime import datetime
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
CENTRES = {'irisdmc': 'EarthScope (IRIS DMC)', 'geofon': 'GEOFON (GFZ)', 'eposfr': 'EPOS-France (RESIF)', 'raspishake': 'Raspberry Shake'}
ST = {c: DL / c / 'stations.txt' for c in CENTRES}
FED, ISC = DL / 'federator' / 'fedcatalog_request.txt', DL / 'isc_registry' / 'result.html'
NEC, NEB, NEL, NEP = (DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip', DL / 'natural_earth' / 'boundary_lines' / 'ne_10m_admin_0_boundary_lines_land.zip',
                      DL / 'natural_earth' / 'land' / 'ne_50m_land.geojson', DL / 'natural_earth' / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip')
SHA = {ST['irisdmc']: '08aa821bb6049a910ddc58274fdda2d141feea4b151d23600e87e190930a4fec', ST['geofon']: 'f9ee85de8a6848886b0af65af54ef1672bfbd8fcaaaccd95acf2b04f2a8cd555', ST['eposfr']: '916f397dbdbccd90bbd5cdd222e10e71b2b1164ff3d48184fdd171635af0f740', ST['raspishake']: 'a039807dc32710cc6f4386884e4ccdb7d2276755541c5621e8bb919d352c335b', FED: 'db00a41b76ef99fa44282ec71110db0580fb24453d011784efbef2582b865f61', ISC: 'a1feb027f5849f9f3565b1606ff1b60169b2621140137f9a70ddcdafdc12c453',
       NEC: 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6', NEB: '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe', NEL: 'e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b', NEP: '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'}
W, S, E, N = 30.0, -5.0, 62.0, 24.0                                          # the box that was asked for, and the frame of the map
R, LON0, LAT0 = 6371.0, 46.0, 9.5
MERGE_DEG, SEA_KM, GRID = 0.05, 60.0, 0.1
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHA.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR, 'ogr2ogr (GDAL command-line tools) is needed'
AS_OF = datetime.strptime((DL / 'federator' / 'request.txt').read_text(encoding='utf-8').splitlines()[1], '%Y-%m-%dT%H:%M:%SZ')      # the time of the federator request: "today" for open epochs


def ogr_csv(src, out, *extra):
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(out), str(src), *extra], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}); assert r.returncode == 0, r.stderr[:400]


def parse_wkt(wkt):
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

# ---- countries (Natural Earth 1:10m): only those that meet the box
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    ogr_csv(f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', td / 'c.csv', '-select', 'ADM0_A3,ADMIN', '-spat', str(W - 3), str(S - 3), str(E + 3), str(N + 3), '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEB}/ne_10m_admin_0_boundary_lines_land.shp', td / 'b.csv', '-select', 'ADM0_A3_L,ADM0_A3_R', '-spat', str(W - 3), str(S - 3), str(E + 3), str(N + 3), '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(NEL, td / 'l.csv', '-lco', 'GEOMETRY=AS_WKT')
    ogr_csv(f'/vsizip/{NEP}/ne_10m_populated_places_simple.shp', td / 'p.csv', '-select', 'name,adm0_a3,latitude,longitude')
    crows = list(csv.DictReader(open(td / 'c.csv', newline='', encoding='utf-8'))); brows = list(csv.DictReader(open(td / 'b.csv', newline='', encoding='utf-8')))
    lrows = list(csv.reader(open(td / 'l.csv', newline='', encoding='utf-8')))[1:]; prows = list(csv.DictReader(open(td / 'p.csv', newline='', encoding='utf-8')))
ctry = {}                                                                     # code -> (name, list of outer rings); Somaliland is merged into Somalia
for r in crows:
    code = 'SOM' if r['ADM0_A3'] == 'SOL' else r['ADM0_A3']
    ctry.setdefault(code, (r['ADMIN'] if r['ADM0_A3'] != 'SOL' else 'Somalia', []))[1].extend(poly[0] for poly in parse_wkt(r['WKT']))
assert 'SOM' in ctry and any(r['ADM0_A3'] == 'SOL' for r in crows)
pts = np.array([[s['lon'], s['lat']] for s in sites]); code_of = np.full(n_sites, '', dtype=object)
for code, (name, rings) in ctry.items():
    m = np.zeros(n_sites, bool)
    for ring in rings:
        if len(ring) >= 4 and (ring[:, 0].max() >= W - 1) and (ring[:, 0].min() <= E + 1) and (ring[:, 1].max() >= S - 1) and (ring[:, 1].min() <= N + 1): m |= MPath(ring).contains_points(pts)
    assert not (m & (code_of != '')).any(), ('a site lies in two countries', code)
    code_of[m] = code
for i in np.nonzero(code_of == '')[0]:
    best = (1e9, 'sea')
    for code, (name, rings) in ctry.items():
        for ring in rings:
            d = float(hav(sites[i]['lat'], sites[i]['lon'], ring[:, 1], ring[:, 0]).min())
            if d < best[0]: best = (d, code)
    code_of[i] = best[1] if best[0] <= SEA_KM else 'sea'; sites[i]['nearest_country_km'] = round(best[0], 1)
for s, c in zip(sites, code_of): s['country'] = c
names = {c: v[0] for c, v in ctry.items()}; names['sea'] = 'sea'

# ---- places, distances
pl = lambda name, a3: next((float(p['latitude']), float(p['longitude'])) for p in prows if p['name'] == name and p['adm0_a3'] == a3)
HG, MG = pl('Hargeisa', 'SOL'), pl('Mogadishu', 'SOM')
lat_all = np.array([s['lat'] for s in sites]); lon_all = np.array([s['lon'] for s in sites]); open_all = np.array([s['open'] for s in sites]); yrs = np.array([s['years'] for s in sites])
def nearest(place, mask=None, k=1):
    d = hav(place[0], place[1], lat_all, lon_all); idx = [i for i in np.argsort(d) if (mask is None or mask[i])][:k]
    return [{'id': sites[i]['id'], 'country': sites[i]['country'], 'km': round(float(d[i]), 1), 'first_start': sites[i]['first_start'].strftime('%Y-%m-%d'), 'last_end': sites[i]['last_end'].strftime('%Y-%m-%d') if sites[i]['last_end'] else 'open', 'years': round(sites[i]['years'], 2), 'centres': sites[i]['centres']} for i in idx]
near = {'Hargeisa': {'any': nearest(HG, None, 8), 'open': nearest(HG, open_all, 5), 'ran_a_year_or_more': nearest(HG, yrs >= 1, 5)}, 'Mogadishu': {'any': nearest(MG, None, 5), 'open': nearest(MG, open_all, 5)}}

# ---- Somalia: a grid of points, the distance to the nearest site
som_rings = ctry['SOM'][1]; gx, gy = np.meshgrid(np.arange(40.9, 51.6, GRID) + GRID / 2, np.arange(-1.8, 12.1, GRID) + GRID / 2); gp = np.column_stack([gx.ravel(), gy.ravel()]); ins = np.zeros(len(gp), bool)
for ring in som_rings:
    if len(ring) >= 4: ins |= MPath(ring).contains_points(gp)
gp = gp[ins]; w = np.cos(np.radians(gp[:, 1]))
def dist_to(mask):
    return np.array([float(hav(la, lo, lat_all[mask], lon_all[mask]).min()) for lo, la in gp])
d_any, d_open = dist_to(np.ones(n_sites, bool)), dist_to(open_all)
wq = lambda d, q: float(np.sort(d)[np.searchsorted(np.cumsum(w[np.argsort(d)]) / w.sum(), q)])
som = {'grid_degrees': GRID, 'grid_points': int(len(gp)), 'area_weighted_by': 'cos(latitude)',
       'any': {'min_km': round(float(d_any.min()), 1), 'median_km': round(wq(d_any, 0.5), 1), 'p90_km': round(wq(d_any, 0.9), 1), 'max_km': round(float(d_any.max()), 1), 'share_over_200_km_pct': round(100 * float(w[d_any > 200].sum() / w.sum()), 1), 'share_over_300_km_pct': round(100 * float(w[d_any > 300].sum() / w.sum()), 1), 'share_over_500_km_pct': round(100 * float(w[d_any > 500].sum() / w.sum()), 1)},
       'open': {'min_km': round(float(d_open.min()), 1), 'median_km': round(wq(d_open, 0.5), 1), 'p90_km': round(wq(d_open, 0.9), 1), 'max_km': round(float(d_open.max()), 1), 'share_over_300_km_pct': round(100 * float(w[d_open > 300].sum() / w.sum()), 1), 'share_over_500_km_pct': round(100 * float(w[d_open > 500].sum() / w.sum()), 1)}}

# ---- by country
by = {}
for s in sites:
    b = by.setdefault(s['country'], {'sites': 0, 'sites_1yr_or_more': 0, 'sites_under_1yr': 0, 'station_years': 0.0, 'open_now': 0, 'first_year': 9999})
    b['sites'] += 1; b['station_years'] += s['years']; b['open_now'] += int(s['open']); b['first_year'] = min(b['first_year'], s['first_start'].year)
    b['sites_1yr_or_more' if s['years'] >= 1 else 'sites_under_1yr'] += 1
for b in by.values(): b['station_years'] = round(b['station_years'], 1)
DATA.mkdir(exist_ok=True)
with open(DATA / 'countries.csv', 'w', newline='', encoding='utf-8') as fh:
    wr = csv.writer(fh, lineterminator='\n'); wr.writerow(['country_code', 'country', 'sites', 'sites_listened_1_year_or_more', 'sites_under_1_year', 'station_years', 'listed_as_operating', 'first_year'])
    for code, b in sorted(by.items(), key=lambda kv: -kv[1]['station_years']): wr.writerow([code, names[code], b['sites'], b['sites_1yr_or_more'], b['sites_under_1yr'], b['station_years'], b['open_now'], b['first_year']])
    for code in ('SOM',):
        if code not in by: wr.writerow([code, names[code], 0, 0, 0, 0.0, 0, ''])

# ---- sites table and projected points
def drawn(s): return (round(s['lat'], 1), round(s['lon'], 1)) if s['net'] == 'AM' else (round(s['lat'], 4), round(s['lon'], 4))
with open(DATA / 'sites.csv', 'w', newline='', encoding='utf-8') as fh:
    wr = csv.writer(fh, lineterminator='\n'); wr.writerow(['id', 'network', 'station', 'latitude', 'longitude', 'position_rounded_to_0.1_degree', 'country', 'first_start', 'last_end', 'listed_as_operating', 'years_listened', 'epochs', 'data_centres', 'site_name'])
    for s in sites:
        la, lo = drawn(s); wr.writerow([s['id'], s['net'], s['sta'], la, lo, 'yes' if s['net'] == 'AM' else 'no', s['country'], s['first_start'].strftime('%Y-%m-%d'), s['last_end'].strftime('%Y-%m-%d') if s['last_end'] else '', 'yes' if s['open'] else 'no', round(s['years'], 3), s['epochs'], ';'.join(s['centres']), s['site_name']])
dl = np.array([drawn(s) for s in sites]); sx, sy = proj(dl[:, 1], dl[:, 0])

# ---- land and boundary lines, projected (the line between Somalia and Somaliland is not drawn)
land_xy = []
for row in lrows:
    for poly in parse_wkt(row[0]):
        ring = poly[0]
        if len(ring) >= 4 and ring[:, 0].max() >= W - 4 and ring[:, 0].min() <= E + 4 and ring[:, 1].max() >= S - 4 and ring[:, 1].min() <= N + 4:
            d = densify(ring); x, y = proj(d[:, 0], d[:, 1]); land_xy.append(np.column_stack([x, y]).astype(np.float32))
lines_xy, skipped = [], 0
for r in brows:
    if {r['ADM0_A3_L'], r['ADM0_A3_R']} == {'SOM', 'SOL'}: skipped += 1; continue
    for poly in parse_wkt(r['WKT']):
        d = densify(poly[0]); x, y = proj(d[:, 0], d[:, 1]); lines_xy.append(np.column_stack([x, y]).astype(np.float32))
assert skipped >= 1
pack = lambda arrs: (np.concatenate(arrs), np.concatenate([[0], np.cumsum([len(a) for a in arrs])]).astype(np.int64))
lxy, loff = pack(land_xy); bxy, boff = pack(lines_xy)
som_xy = []
for ring in som_rings:
    if len(ring) >= 4: d = densify(ring); x, y = proj(d[:, 0], d[:, 1]); som_xy.append(np.column_stack([x, y]).astype(np.float32))
xyS, offS = pack(som_xy)
np.savez_compressed(DATA / 'geometry.npz', land_xy=lxy, land_off=loff, line_xy=bxy, line_off=boff, somalia_xy=xyS, somalia_off=offS, site_x=sx, site_y=sy, site_years=yrs, site_open=open_all, site_country=np.array([s['country'] for s in sites]),
                    place_hg=np.array(proj(HG[1], HG[0])), place_mg=np.array(proj(MG[1], MG[0])))

# ---- the ISC registry, as a check
isc_rows = []
for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', ISC.read_text(encoding='utf-8', errors='replace'), flags=re.S):
    cells = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S)]
    if len(cells) >= 10 and cells[0] and cells[0] != 'Net' and re.match(r'^-?\d', cells[2]): isc_rows.append({'net': cells[0], 'sta': cells[1], 'lat': float(cells[2]), 'lon': float(cells[3])})
ipts = np.array([[r['lon'], r['lat']] for r in isc_rows]); in_som = np.zeros(len(isc_rows), bool)
for ring in som_rings:
    if len(ring) >= 4: in_som |= MPath(ring).contains_points(ipts)
isc = {'rows': len(isc_rows), 'distinct_codes': len({(r['net'], r['sta']) for r in isc_rows}), 'inside_somalia': int(in_som.sum()), 'lon_range': [float(ipts[:, 0].min()), float(ipts[:, 0].max())], 'lat_range': [float(ipts[:, 1].min()), float(ipts[:, 1].max())],
       'rectangle': [-2, 12.5, 40.5, 52], 'nearest_to_somalia_km': round(float(min(hav(r['lat'], r['lon'], gp[:, 1], gp[:, 0]).min() for r in isc_rows)), 1)}

# ---- a few totals
total_years = float(yrs.sum())
log = {'as_of_utc': AS_OF.strftime('%Y-%m-%dT%H:%M:%SZ'), 'box_lon_lat': [W, S, E, N], 'lines_read': {c: sum(1 for r in lines if r['centre'] == c) for c in CENTRES}, 'synthetic_lines_left_out': skipped_sy, 'sites': n_sites, 'sites_by_country': {c: by[c]['sites'] for c in by}, 'by_country': by,
       'somalia': {'sites': by.get('SOM', {}).get('sites', 0), 'names': names['SOM'], 'polygons': 'Natural Earth SOM and SOL together'}, 'sites_listed_as_operating': int(open_all.sum()), 'operating_by_country': {c: by[c]['open_now'] for c in by if by[c]['open_now']},
       'station_years_total': round(total_years, 1), 'sites_under_1_year': int((yrs < 1).sum()), 'share_sites_under_1_year_pct': round(100 * float((yrs < 1).mean()), 1), 'sites_under_1_week': int((yrs < 7 / 365.25).sum()),
       'network_9B': {'sites': int(sum(1 for s in sites if s['net'] == '9B')), 'median_days': round(float(np.median([s['years'] * 365.25 for s in sites if s['net'] == '9B'])), 2), 'countries': sorted({s['country'] for s in sites if s['net'] == '9B'})},
       'raspberry_shake': {'sites': int(sum(1 for s in sites if s['net'] == 'AM')), 'listed_as_operating': int(sum(1 for s in sites if s['net'] == 'AM' and s['open']))}, 'sites_at_sea': int((code_of == 'sea').sum()), 'sites_moved_to_nearest_country': int(sum(1 for s in sites if 'nearest_country_km' in s and s['country'] != 'sea')),
       'hargeisa': {'lat': HG[0], 'lon': HG[1]}, 'mogadishu': {'lat': MG[0], 'lon': MG[1]}, 'nearest': near, 'somalia_distance_to_nearest_site': som, 'isc_registry_check': isc, 'merge_deg': MERGE_DEG, 'projection': {'name': 'equirectangular, true scale at 9.5 N', 'radius_km': R, 'lon0': LON0, 'lat0': LAT0},
       'land_rings': len(land_xy), 'boundary_lines': len(lines_xy), 'somalia_somaliland_lines_not_drawn': skipped, 'country_names': {c: names[c] for c in by}}
(DATA / 'seismic_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('by_country', 'country_names')}, indent=1, default=str)[:6500])
print(open(DATA / 'countries.csv', encoding='utf-8').read())
