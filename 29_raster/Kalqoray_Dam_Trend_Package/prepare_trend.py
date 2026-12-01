"""#30DayMapChallenge 2026 | Day 29: Raster | The Kalqoray dam, month by month. Step 1: choose the 20 pictures, cut the squares, find the water, count how often each pixel was water.   ../../.venv/bin/python -I prepare_trend.py   (no network; numpy and the GDAL command-line tools)

Reads, IN PLACE and read only, the Sentinel-2 windows that the Kalqoray film package fetched (../../27_new_tool/Kalqoray_Dam_Package/downloads/s2/: B03 green, B08 near infrared, SCL scene classification, TCI true colour; SHA-256 asserted against its files.csv)
and that package's series data/water_timeseries.csv (every scene: date, cloud over the dam, water area; "used" = clear over the dam and not suspect: 187 scenes).
Each window is 800 x 800 pixels of 10 m (E 387,400-395,400, N 1,076,800-1,084,800, EPSG:32638). This map uses a square of 200 x 200 pixels (2 x 2 km) of it: columns 306-505, rows 300-499, whose corner is at E 390,460, N 1,081,800.
  THE 20 PICTURES: for each month from April 2025 to November 2026, among the used scenes of the month, the one with the smallest share of cloud, cloud shadow and thin cirrus (scene classes 3, 8, 9, 10) over the whole 2 x 2 km square, ties broken by the date nearest to the 15th, then by the scene name.
  THE WATER: the rule of the film package: near-infrared reflectance below 0.15 and NDWI = (green - near infrared) / (green + near infrared) above -0.05, inside the zone of 1.5 x 1.5 km (square columns 330-479, rows 330-479 of the window) round the reservoir; its area is the number of pixels x 100 m2.
  HOW OFTEN: for the 117 used scenes from 13 May 2025 (the first clear picture with water) to 27 November 2026, the number of scenes in which each pixel of the zone was water, out of the scenes that have a value at that pixel (three pictures have 3 or 4 single pixels with no value in the square: for those pixels the share is counted over the other pictures).
Writes data/panels.npz (the 20 squares of true colour, the 20 water masks, the counts of water and of pictures with a value), data/picks.csv (the QA table of the 20 pictures), data/trend_log.json."""
import csv, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'; DATA.mkdir(exist_ok=True); K = ROOT.parent.parent / '27_new_tool' / 'Kalqoray_Dam_Package'; S2 = K / 'downloads' / 's2'
ENV = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}; GTR = shutil.which('gdal_translate', path=ENV['PATH']); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
X0, Y0, N = 306, 300, 200; ZX, ZY, ZN = 330, 330, 150; ZXC, ZYC = ZX - X0, ZY - Y0; NDWI_T, NIR_MAX = -0.05, 1500; MONTHS = [f'{y}-{m:02d}' for y, m in [(2025, k) for k in range(4, 13)] + [(2026, k) for k in range(1, 12)]]
files = {r['file']: r['sha256'] for r in csv.DictReader(open(S2 / 'files.csv', newline='', encoding='utf-8'))}
def rd(name, dtype, win, bands=1):                                                        # win = x, y, w, h of the window of 800 x 800 (or of 400 x 400 for the scene classification)
    assert sha(S2 / name) == files[name], name
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 'a.bin'; r = subprocess.run([GTR, '-q', '-of', 'ENVI', '-co', 'INTERLEAVE=BSQ', '-srcwin', *map(str, win), str(S2 / name), str(b)], capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:200]
        a = np.fromfile(b, dtype=dtype); assert a.size == bands * win[2] * win[3], (name, a.size); return a.reshape(win[3], win[2]) if bands == 1 else a.reshape(bands, win[3], win[2])
def cloud_share(scene, region): x, y, w, h = region; s = rd(f'{scene}_SCL.tif', 'u1', (x // 2, y // 2, w // 2, h // 2)); return float(np.isin(s, (3, 8, 9, 10)).mean())
ts = {r['scene']: r for r in csv.DictReader(open(K / 'data' / 'water_timeseries.csv', newline='', encoding='utf-8'))}; used = [r for r in ts.values() if r['use'] == '1']
# ---- the 20 pictures
picks = []
for mo in MONTHS:
    cand = []
    for r in used:
        if r['date'][:7] != mo: continue
        cand.append((round(cloud_share(r['scene'], (X0, Y0, N, N)), 6), abs(int(r['date'][8:10]) - 15), r['scene'], r))
    assert cand, mo; cand.sort(key=lambda c: c[:3]); picks.append(cand[0] + (len(cand),))
# ---- the squares, the water, the counts
def water_of(scene, win):
    g = rd(f'{scene}_B03.tif', '<u2', win).astype(np.float64); n = rd(f'{scene}_B08.tif', '<u2', win).astype(np.float64); valid = (g > 0) & (n > 0); return valid & ((g - n) / np.maximum(g + n, 1) > NDWI_T) & (n < NIR_MAX), valid
zone = np.zeros((N, N), bool); zone[ZYC:ZYC + ZN, ZXC:ZXC + ZN] = True
tci = np.zeros((20, N, N, 3), np.uint8); wat = np.zeros((20, N, N), bool); rows = []
for k, (cc, dd, scene, r, nm) in enumerate(picks):
    t = rd(f'{scene}_TCI.tif', 'u1', (X0, Y0, N, N), bands=3); tci[k] = np.transpose(t, (1, 2, 0)); w, valid = water_of(scene, (X0, Y0, N, N)); wat[k] = w & zone; assert valid.all(), scene
    assert int(wat[k].sum()) == int(r['water_px_zone']), (scene, int(wat[k].sum()), r['water_px_zone'])                          # the square gives the series' own number
    rows.append({'panel': k + 1, 'month': MONTHS[k], 'scene': scene, 'date': r['date'], 'time_utc': r['time_utc'], 'platform': r['platform'], 'used_scenes_that_month': nm, 'cloud_share_in_the_2km_square': cc, 'cloud_share_in_the_zone': r['zone_cloud_share'], 'water_px_zone': int(wat[k].sum()), 'water_km2_zone': round(float(wat[k].sum()) * 100 / 1e6, 4)})
fr = sorted((r for r in used if r['date'] >= '2025-05-13'), key=lambda r: r['date']); counts = np.zeros((N, N), np.uint16); vcount = np.zeros((N, N), np.uint16); nodata = []
for r in fr:
    w, valid = water_of(r['scene'], (X0, Y0, N, N)); counts += (w & zone).astype(np.uint16); vcount += valid.astype(np.uint16)
    if not valid.all(): nodata.append({'scene': r['scene'], 'date': r['date'], 'pixels_without_value_in_the_square': int((~valid).sum())})
nfr = len(fr); assert vcount.min() >= nfr - 3 and counts.max() <= vcount.max() <= nfr; c, v = counts.astype(np.int64), vcount.astype(np.int64); px = 100 / 1e6      # whole numbers: share >= 0.95 is 20 c >= 19 v; share >= 0.5 is 2 c >= v
log = {'crop': {'columns': [X0, X0 + N - 1], 'rows': [Y0, Y0 + N - 1], 'corner_E_N_epsg32638': [387400 + X0 * 10, 1084800 - Y0 * 10], 'size_m': N * 10}, 'zone_px': [ZX, ZY, ZN], 'rule': {'nir_below_x10000': NIR_MAX, 'ndwi_above': NDWI_T}, 'months': MONTHS, 'pictures_since_first_water': {'count': nfr, 'first': fr[0]['date'], 'last': fr[-1]['date']},
       'pictures_with_pixels_without_value': nodata, 'frequency': {'pixels_ever_water': int((c > 0).sum()), 'km2_ever_water': round(float((c > 0).sum()) * px, 4), 'pixels_always_water': int(((c == v) & (c > 0)).sum()), 'km2_always_water': round(float(((c == v) & (c > 0)).sum()) * px, 4), 'km2_at_least_95_pct': round(float((20 * c >= 19 * v).sum()) * px, 4), 'km2_at_least_50_pct': round(float((2 * c >= v).sum()) * px, 4),
                     'km2_between_1_and_94_pct': round(float(((c > 0) & (20 * c < 19 * v)).sum()) * px, 4), 'max_share': round(float((c / v).max()), 4)}, 'pictures': rows}
np.savez_compressed(DATA / 'panels.npz', tci=tci, water=wat, counts=counts, valid_counts=vcount, n_pictures=np.array(nfr), crop=np.array([X0, Y0, N]), zone=np.array([ZXC, ZYC, ZN]))
with open(DATA / 'picks.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(rows)
(DATA / 'trend_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps({k: log[k] for k in ('crop', 'pictures_since_first_water', 'pictures_with_pixels_without_value', 'frequency')}, indent=1))
for r in rows: print('%2d %s %s %-9s used %d  cloud in the square %.3f  water %.4f km2' % (r['panel'], r['month'], r['date'], r['platform'][-2:], r['used_scenes_that_month'], r['cloud_share_in_the_2km_square'], r['water_km2_zone']))
