"""#30DayMapChallenge 2026 | Day 30: Pen and paper | A sea chart of the Gulf of Aden. Step 2: independent checks of what prepare_chart.py made.   ../../.venv/bin/python -I validate_chart.py   (no network; numpy, matplotlib and the GDAL/PROJ command-line tools)
Six checks; make_chart.py refuses to run unless all six passed (data/validation_log.json) on the very data it reads.
 1. Files: the two Natural Earth zips equal the copies in the packages they came from (SHA-256); the shapefiles hold the expected numbers of features; the lettering font is present.
 2. Land: the cut land is rasterised by a second route (gdal_rasterize of the ORIGINAL shapefile at 0.01 degrees against point-in-polygon on the cut GeoJSON); the land pixels agree to 0.3 %.
 3. Towns: the distance of every town to the coast is recomputed from a densified coast (a point every 0.5 km, haversine); the 20 drawn towns are those within 12 km (none lies within 1 km of the limit), none is named like a country, 5 are red (more than 200,000 people).
 4. Projection: the Mercator positions equal PROJ's (gdaltransform, sphere of 6,378,137 m) to a millimetre, and the scale bar (100 km at 11 degrees north) equals the geodesic length of a degree of longitude (invgeod) to 0.5 %.
 5. Roses and rhumb lines: both roses and every sea name sit on the sea (two point-in-polygon methods); each of the 16 straight lines of each rose has the compass bearing it should (invgeod over 40 km, within 0.3 degrees).
 6. Wobble: the pen wobble stays within 2 km on the ground (2.6 times its amplitude, tested on 2,000 random seeds) and is smooth (the displacement changes by less than 0.45 px per px of line).
Writes data/validation_log.json."""
import csv, datetime as dt, hashlib, json, math, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath
sys.path.insert(0, str(Path(__file__).resolve().parent)); import chart_lib as L
ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'; DL = ROOT / 'downloads' / 'natural_earth'; S = ROOT.parent.parent
ENV = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}; T = lambda n: shutil.which(n, path=ENV['PATH']); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
LOG = {}; ok = lambda i, name, **kw: (LOG.__setitem__(str(i), {'name': name, **kw}), print(f'check {i} passed: {name}  {json.dumps(kw)[:240]}'))
PL = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8')); places = list(csv.DictReader(open(DATA / 'places_frame.csv', newline='', encoding='utf-8')))
land = json.loads((DATA / 'land_frame.geojson').read_text(encoding='utf-8'))['features']; rings = []
for f in land:
    g = f['geometry']
    for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']): rings.append(np.array(poly[0], float))
paths = [MPath(r) for r in rings]; coast = np.vstack(rings)
def run(cmd, inp=None): r = subprocess.run(cmd, input=inp, capture_output=True, text=True, env=ENV); assert r.returncode == 0, (cmd[0], r.stderr[:200]); return r.stdout

# ---- 1. files
for n, d in PL['sources'].items(): assert sha(DL / n) == sha(S / d['source_package_copy']) == d['sha256'], n
HAND = Path('/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf'); assert HAND.exists()
with tempfile.TemporaryDirectory() as td:
    for n in PL['sources']: zipfile.ZipFile(DL / n).extractall(Path(td) / n[:-4])
    nland = int(run([T('ogrinfo'), '-so', '-al', str(Path(td) / 'ne_10m_land' / 'ne_10m_land.shp')]).split('Feature Count:')[1].split()[0]); npl = int(run([T('ogrinfo'), '-so', '-al', str(Path(td) / 'ne_10m_populated_places_simple' / 'ne_10m_populated_places_simple.shp')]).split('Feature Count:')[1].split()[0])
    assert nland == 11 and npl == 7342, (nland, npl)
    # ---- 2. land by a second route
    x0, y0, x1, y1 = L.CLIP; step = 0.01; nx, ny = round((x1 - x0) / step), round((y1 - y0) / step); out = Path(td) / 'r.bin'
    run([T('gdal_rasterize'), '-q', '-burn', '1', '-ot', 'Byte', '-of', 'ENVI', '-init', '0', '-te', str(x0), str(y0), str(x1), str(y1), '-ts', str(nx), str(ny), str(Path(td) / 'ne_10m_land' / 'ne_10m_land.shp'), str(out)])
    a = np.fromfile(out, dtype='u1').reshape(ny, nx).astype(bool)
xs = x0 + step * (np.arange(nx) + 0.5); ys = y1 - step * (np.arange(ny) + 0.5); gx, gy = np.meshgrid(xs, ys); pts = np.column_stack([gx.ravel(), gy.ravel()]); b = np.zeros(len(pts), bool)
for p in paths: b |= p.contains_points(pts)
b = b.reshape(ny, nx); diff = int((a != b).sum()); assert a.sum() > 100000 and diff / a.sum() < 0.003, (int(a.sum()), diff)
ok(1, 'files', natural_earth_zips_equal_their_sources=2, land_features=nland, populated_places=npl, font='Bradley Hand Bold.ttf'); ok(2, 'land by a second route', land_pixels_001deg=int(a.sum()), pixels_that_differ=diff, share_that_differs_pct=round(100 * diff / a.sum(), 4))

# ---- 3. towns
def densify_ll(P, step_km=0.5):
    out = [P[0]]
    for p, q in zip(P[:-1], P[1:]):
        d = 6371.0088 * math.hypot(math.radians(q[0] - p[0]) * math.cos(math.radians((p[1] + q[1]) / 2)), math.radians(q[1] - p[1])); k = max(1, int(d / step_km))
        for i in range(1, k + 1): out.append(p + (q - p) * i / k)
    return np.array(out)
dense = np.vstack([densify_ll(r) for r in rings])
def hav(lon, lat, P): p1, p2 = math.radians(lat), np.radians(P[:, 1]); a_ = np.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * np.cos(p2) * np.sin(np.radians(P[:, 0] - lon) / 2) ** 2; return 6371.0088 * 2 * np.arcsin(np.sqrt(a_.min()))
COUNTRIES = {'Yemen', 'Oman', 'Somalia', 'Somaliland', 'Djibouti', 'Eritrea', 'Ethiopia', 'Saudi Arabia', 'Sudan', 'Kenya'}; drawn = []; worst = 0.0; margin = 99.0
for r in places:
    lon, lat = float(r['lon']), float(r['lat']); inframe = L.LON0 <= lon <= L.LON1 and L.LAT0 <= lat <= L.LAT1; d = hav(lon, lat, dense); worst = max(worst, abs(d - float(r['distance_to_coast_km'])) if inframe and min(d, float(r['distance_to_coast_km'])) < 40 else 0.0); margin = min(margin, abs(d - 12.0)) if inframe else margin
    want = inframe and d <= 12.0 and r['name'] not in COUNTRIES; assert want == (r['drawn'] == '1'), (r['name'], d)
    if want: drawn.append(r)
assert len(drawn) == PL['places_drawn'] == 20 and margin > 1.0 and worst < 2.5, (len(drawn), margin, worst)
red = [r['name'] for r in drawn if int(r['pop_max']) >= 200000]; assert sorted(red) == ['Aden', 'Al Hudaydah', 'Al Mukalla', 'Berbera', 'Salalah'] and all(r['name'].isascii() for r in drawn) and not any(r['name'] in COUNTRIES for r in drawn)
ok(3, 'towns recomputed from a densified coast', drawn=len(drawn), red=red, largest_difference_in_distance_km=round(worst, 2), closest_to_the_12_km_limit_km=round(margin, 2), left_out_named_like_a_country=[r['name'] for r in places if r['note']])

# ---- 4. projection
tests = [(L.LON0, L.LAT0), (L.LON1, L.LAT1), (L.LON0, L.LAT1), (L.LON1, L.LAT0), (45.02, 10.44), (45.8, 11.7), (52.6, 7.6), (49.2, 12.75)]
o = run([T('gdaltransform'), '-s_srs', 'EPSG:4326', '-t_srs', f'+proj=merc +R={L.R} +lon_0=0 +x_0=0 +y_0=0 +units=m +no_defs'], '\n'.join(f'{repr(float(lo))} {repr(float(la))}' for lo, la in tests) + '\n').split('\n'); pr = np.array([[float(v) for v in ln.split()[:2]] for ln in o if ln.strip()])
if abs(pr[0, 0]) < 1e5 and abs(pr[0, 1] - 4.0 * 111000) < 1e6 and False: pass
assert len(pr) == 8 and len({round(v) for v in pr[:, 0]}) > 5; mine = np.array([[L.R * math.radians(lo), L.R * float(L.merc(la))] for lo, la in tests]); d1 = float(np.abs(pr - mine).max()); assert d1 < 1e-3, d1
px = np.array([[float(v) for v in L.to_px(lo, la)] for lo, la in tests]); back = np.array([[L.CX0 + L.SX * (x / L.R - math.radians(L.LON0)), L.CY0 + L.SX * (float(L.MY1) - y / L.R)] for x, y in pr]); d2 = float(np.abs(px - back).max()); assert d2 < 1e-6 and abs(px[0, 0] - L.CX0) < 1e-9 and abs(px[1, 0] - (L.CX0 + L.CW)) < 1e-9 and abs(px[1, 1] - L.CY0) < 1e-9 and abs(px[0, 1] - (L.CY0 + L.CH)) < 1e-6
g = float(run([T('invgeod'), '+ellps=WGS84', '-f', '%.4f'], '11 45 11 46\n').split()[2]) / 1000; mine_km = L.km_per_px(11.0) * (L.SX * math.radians(1)); assert abs(mine_km - g) / g < 0.005, (mine_km, g)
ok(4, 'projection and scale', largest_difference_to_PROJ_m=round(d1, 6), chart_corners_at_the_frame='exact', degree_of_longitude_at_11N_km={'chart': round(mine_km, 3), 'invgeod': round(g, 3)}, hundred_km_in_px=round(100 / L.km_per_px(11.0), 2))

# ---- 5. roses, sea names, rhumb lines
def land_at(lon, lat): p = (float(L.to_px(lon, lat)[0]), float(L.to_px(lon, lat)[1])); q = (lon, lat); a_ = any(MPath(np.column_stack(L.to_px(*r.T))).contains_point(p) for r in rings); b_ = any(pp.contains_point(q) for pp in paths); assert a_ == b_, (lon, lat); return a_
for lon, lat, rad in L.ROSES:
    for ang in np.linspace(0, 2 * np.pi, 16, endpoint=False): assert not land_at(lon + rad * math.cos(ang), lat + rad * math.sin(ang) * 0.9), ('rose touches land', lon, lat)
    assert not land_at(lon, lat)
SEAS = [(49.2, 12.75), (53.0, 10.6), (41.75, 16.0)]; assert not any(land_at(*s) for s in SEAS)
worst_b = 0.0
for lon, lat, rad in L.ROSES:
    c = np.array([float(v) for v in L.to_px(lon, lat)]); inv = lambda x, y: (L.LON0 + math.degrees((x - L.CX0) / L.SX), math.degrees(2 * math.atan(math.exp(L.MY1 - (y - L.CY0) / L.SX)) - math.pi / 2))
    for k in range(16):
        th = math.radians(k * 22.5); d = np.array([math.sin(th), -math.cos(th)]); p2 = c + d * 40 / L.km_per_px(lat); lo2, la2 = inv(*p2)
        az = float(run([T('invgeod'), '+ellps=WGS84', '-f', '%.5f'], f'{lat} {lon} {la2} {lo2}\n').split()[0]) % 360; worst_b = max(worst_b, abs(((az - k * 22.5 + 180) % 360) - 180))
assert worst_b < 0.3, worst_b
ok(5, 'roses and sea names on the sea; rhumb lines have their bearings', roses=len(L.ROSES), lines=32, largest_bearing_error_deg=round(worst_b, 3))

# ---- 6. wobble
line = np.column_stack([np.linspace(0, 3000, 1001), np.full(1001, 500.0)]); mx = 0.0; jump = 0.0
for sd in range(2000):
    q = L.wobble(line, sd) - line; mx = max(mx, float(np.hypot(*q.T).max())); jump = max(jump, float(np.hypot(*np.diff(q, axis=0).T).max()))
bound = 2.6 * L.WOBBLE_AMP; km_max = bound * L.km_per_px(4.0); assert mx <= bound + 1e-9 and km_max < 2.0 and jump / 3.0 < 0.45, (mx, bound, jump)
ok(6, 'pen wobble bounded and smooth', amplitude_px=L.WOBBLE_AMP, largest_in_2000_seeds_px=round(mx, 3), bound_px=round(bound, 3), bound_km_at_4N=round(km_max, 3), largest_change_of_the_displacement_per_px_of_line=round(jump / 3.0, 3))

out = {'checks_done': len(LOG), 'passed': len(LOG) == 6, 'checks': LOG, 'data_sha256': {n: sha(DATA / n) for n in ('land_frame.geojson', 'places_frame.csv', 'prepare_log.json')}, 'validated_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
(DATA / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print('ALL', len(LOG), 'CHECKS PASSED' if out['passed'] else 'NOT PASSED')
