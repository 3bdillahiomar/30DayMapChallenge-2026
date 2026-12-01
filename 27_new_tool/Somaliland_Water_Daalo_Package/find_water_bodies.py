"""#30DayMapChallenge 2026 | Day 27 (extra films for two areas of Somaliland) | Step 2: find the water bodies of Somaliland in the JRC occurrence layer.   ../../.venv/bin/python -I find_water_bodies.py   (no network; numpy and the GDAL command-line tools)

Reads downloads/jrc_gsw/occurrence_40E_10Nv1_4_2021.tif and ..._40E_20N...tif (SHA-256 asserted against files.csv): the window 42.4 to 49.3 E, 8.0 to 11.6 N (27,600 x 14,400 pixels of 0.00025 degree, about 28 m).
A pixel is WATER if its occurrence is 10 per cent or more (water seen in a tenth or more of the observations of 1984-2021: Somaliland's waters are small and seasonal, so 25 per cent found almost nothing) and PERMANENT if 50 per cent or more. Water pixels are joined to bodies when they touch (8 neighbours).
For every body of at least 0.01 km2 (13 pixels): area (km2, from the pixel size at the body's latitude), the permanent area, mean occurrence, centre, box, and whether the centre lies in Natural Earth's unit "Somaliland" (the unit is used to choose bodies, not drawn).
Also written: data/water_overview_0p01deg.npy, a picture of the water share at 0.01 degree for looking at.
Writes data/water_bodies.csv (every body of at least 0.05 km2, largest first) and data/water_bodies_log.json."""
import csv, hashlib, json, math, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath
ROOT = Path(__file__).resolve().parent; DL, DATA = ROOT / 'downloads' / 'jrc_gsw', ROOT / 'data'; DATA.mkdir(exist_ok=True)
PATH = '/opt/homebrew/bin:/usr/bin:/bin'; ENV = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}; GTR = shutil.which('gdal_translate', path=PATH)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); files = {r['file']: r for r in csv.DictReader(open(DL / 'files.csv', newline='', encoding='utf-8'))}
for n, r in files.items(): assert sha(DL / n) == r['sha256'], n
PX = 0.00025; W0, W1, S0, N1 = 42.4, 49.3, 8.0, 11.6; c0 = round((W0 - 40) / PX); ncol = round((W1 - W0) / PX); nrow_a = round((11.6 - 10.0) / PX); nrow_b = round((10.0 - 8.0) / PX); assert (ncol, nrow_a, nrow_b) == (27600, 6400, 8000)
def read(name, r0, nr):
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; r = subprocess.run([GTR, '-q', '-of', 'ENVI', '-srcwin', str(c0), str(r0), str(ncol), str(nr), str(DL / name), str(b)], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
        a = np.fromfile(b, dtype=np.uint8); assert a.size == ncol * nr; return a.reshape(nr, ncol)
occ = np.vstack([read('occurrence_40E_20Nv1_4_2021.tif', 0, nrow_a), read('occurrence_40E_10Nv1_4_2021.tif', 0, nrow_b)]); NR = occ.shape[0]; assert NR == 14400
lat = lambda r: 11.6 - (r + 0.5) * PX; lon = lambda c: W0 + (c + 0.5) * PX
valid = occ <= 100; WT, PT, MIN_KM2 = 10, 50, 0.01                                                                          # thresholds, per cent; smallest body listed, km2 (13 pixels)
water = valid & (occ >= WT); perm = valid & (occ >= PT); print('pixels with data', int(valid.sum()), f'| water (>= {WT} %)', int(water.sum()), f'| permanent (>= {PT} %)', int(perm.sum()), '| any water ever (>= 1 %)', int(((occ >= 1) & valid).sum()), flush=True)
# ---- bodies: connected components (8 neighbours) of the water pixels, numpy only (label propagation with pointer jumping)
rr, cc = np.nonzero(water); key = rr.astype(np.int64) * ncol + cc; order = np.argsort(key); rr, cc, key = rr[order], cc[order], key[order]; n = key.size
def neigh(dr, dc):
    k2 = (rr + dr).astype(np.int64) * ncol + (cc + dc); ok = (rr + dr >= 0) & (rr + dr < NR) & (cc + dc >= 0) & (cc + dc < ncol); idx = np.searchsorted(key, k2); idx[idx >= n] = n - 1; hit = ok & (key[idx] == k2); return np.nonzero(hit)[0], idx[hit]
ea, eb = [], []
for dr, dc in ((0, 1), (1, -1), (1, 0), (1, 1)): a, b = neigh(dr, dc); ea.append(a); eb.append(b)
ea, eb = np.concatenate(ea), np.concatenate(eb); lab = np.arange(n); it = 0
while True:
    it += 1; m = np.minimum(lab[ea], lab[eb]); new = lab.copy(); np.minimum.at(new, ea, m); np.minimum.at(new, eb, m)
    for _ in range(3): new = new[new]
    if np.array_equal(new, lab): break
    lab = new
print('label propagation:', it, 'rounds;', int(np.unique(lab).size), 'bodies', flush=True)
uniq, inv = np.unique(lab, return_inverse=True); K = uniq.size; cnt = np.bincount(inv, minlength=K)
la = lat(rr); w_px = np.cos(np.radians(la)) * (PX * 111.195) * (PX * 111.195)                                                        # km2 of each pixel
area = np.bincount(inv, weights=w_px, minlength=K); pm = perm[rr, cc]; area_p = np.bincount(inv, weights=w_px * pm, minlength=K); occm = np.bincount(inv, weights=occ[rr, cc].astype(float), minlength=K) / cnt
clat = np.bincount(inv, weights=la, minlength=K) / cnt; clon = np.bincount(inv, weights=lon(cc), minlength=K) / cnt
rmin = np.full(K, 10 ** 9); rmax = np.full(K, -1); cmin = np.full(K, 10 ** 9); cmax = np.full(K, -1); np.minimum.at(rmin, inv, rr); np.maximum.at(rmax, inv, rr); np.minimum.at(cmin, inv, cc); np.maximum.at(cmax, inv, cc)
# ---- Natural Earth's unit "Somaliland" from the Day 24 geometry (equirectangular, lon0 37.5, true scale at 3 N, R 6371 km)
z = np.load(ROOT.parent.parent / '24_network' / 'Seismic_Network_East_Africa_Package' / 'data' / 'geometry.npz'); assert hashlib.sha256((ROOT.parent.parent / '24_network' / 'Seismic_Network_East_Africa_Package' / 'data' / 'geometry.npz').read_bytes()).hexdigest().startswith('4e1f98362d5d7436')
codes = [str(c) for c in z['unit_code']]; print('unit codes in the geometry:', codes)
R_ = 6371.0; kx = R_ * 1000 * math.cos(math.radians(3.0)); off = z['unit_off']; xy = z['unit_xy'].astype(float)
def unit_polygon(code):
    i = codes.index(code); p = xy[off[i]:off[i + 1]]; return np.column_stack([37.5 + np.degrees(p[:, 0] / kx), np.degrees(p[:, 1] / (R_ * 1000))])
SOL = MPath(unit_polygon('SOL')); inside = SOL.contains_points(np.column_stack([clon, clat]))
keep = np.nonzero(area >= MIN_KM2)[0]; order = keep[np.argsort(-area[keep])]; DACAR = (44.527, 9.857)
rows = []
for j, k in enumerate(order, 1):
    d = math.hypot((clon[k] - DACAR[0]) * 111.195 * math.cos(math.radians(DACAR[1])), (clat[k] - DACAR[1]) * 111.195)
    rows.append([j, round(clat[k], 5), round(clon[k], 5), round(area[k], 3), round(area_p[k], 3), round(occm[k], 1), int(cnt[k]), round(11.6 - (rmax[k] + 1) * PX, 5), round(W0 + cmin[k] * PX, 5), round(11.6 - rmin[k] * PX, 5), round(W0 + (cmax[k] + 1) * PX, 5), int(inside[k]), round(d, 1)])
with open(DATA / 'water_bodies.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['rank', 'lat', 'lon', f'area_km2_occurrence_{WT}_or_more', f'area_km2_occurrence_{PT}_or_more', 'mean_occurrence_pct', 'pixels', 'south', 'west', 'north', 'east', 'centre_in_natural_earth_somaliland', 'km_from_dacar_budhuq_point']); w.writerows(rows)
blk = occ[:NR // 40 * 40, :ncol // 40 * 40].reshape(NR // 40, 40, ncol // 40, 40); np.save(DATA / 'water_overview_0p01deg.npy', (water[:NR // 40 * 40, :ncol // 40 * 40].reshape(NR // 40, 40, ncol // 40, 40).mean(axis=(1, 3)) * 255).astype(np.uint8))
log = {'window_lon_lat': [W0, S0, W1, N1], 'pixel_deg': PX, 'water_threshold_pct': WT, 'permanent_threshold_pct': PT, 'smallest_body_km2': MIN_KM2, 'pixels_with_any_water_ever': int(((occ >= 1) & valid).sum()), 'area_km2_with_any_water_ever': round(float((((occ >= 1) & valid).sum()) * 0.00078), 1), 'water_pixels': int(water.sum()), 'permanent_pixels': int(perm.sum()), 'bodies_total': int(K), 'bodies_listed': int(keep.size), 'bodies_in_somaliland_unit': int(inside[keep].sum()), 'dacar_budhuq_point_lon_lat': DACAR, 'tiles': {n: r['sha256'] for n, r in files.items()}}
(DATA / 'water_bodies_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps(log, indent=1)[:600])
print('\nlargest bodies whose centre is in the Natural Earth Somaliland unit:'); print('rank   lat      lon     km2(>=10%)  km2(>=50%)  occ%  km from the Dacar Budhuq point')
for r in [r for r in rows if r[11]][:16]: print('%4d %7.3f %8.3f %9.2f %11.2f %6.0f %8.0f' % (r[0], r[1], r[2], r[3], r[4], r[5], r[12]))
