"""Day 12, Facebook zoom on the Gulf of Aden coast: check the 250 m grid against the Atlas's own 0.0025 degree raster.

Run from anywhere:   python -I validate_zoom_coast.py
Takes 4,000 random land cells (fixed seed) of the 250 m grid made by prepare_zoom_coast.py, converts each cell centre back to longitude and latitude, reads the NATIVE Atlas raster
(downloads/global_wind_atlas/SOM_power-density_100m.tif) at that point, and compares it with the grid value (bilinear resampling of the native cells). Reports the median and 90th percentile of the
relative difference and the share of the sample in the same map class by both sources. Also compares the 10 km town medians of this grid with the national 500 m grid (data/grid.npz).
Writes data/zoom_coast_validation_log.json.
"""
import json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
BREAKS = [100, 200, 300, 400, 600, 800]
z = np.load(ROOT / 'data' / 'zoom_coast.npz'); log = json.loads((ROOT / 'data' / 'zoom_coast_log.json').read_text(encoding='utf-8'))
pd, land = z['pd'], z['land']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = pd.shape
ok = land & np.isfinite(pd)
rng = np.random.default_rng(20261112)
pick = rng.choice(np.nonzero(ok.ravel())[0], 4000, replace=False)
r, c = np.divmod(pick, NX)
xm, ym = X0 + (c + 0.5) * CELL, Y1 - (r + 0.5) * CELL
res = subprocess.run([shutil.which('gdaltransform', path=env['PATH']), '-s_srs', log['projection'], '-t_srs', '+proj=longlat +datum=WGS84'],
                     input='\n'.join(f'{a} {b}' for a, b in zip(xm, ym)) + '\n', capture_output=True, text=True, env=env)
assert res.returncode == 0, res.stderr[:300]
ll = np.array([[float(v) for v in line.split()[:2]] for line in res.stdout.strip().splitlines()])
with tempfile.TemporaryDirectory() as td:
    out = Path(td) / 'pd.bin'
    subprocess.run([shutil.which('gdal_translate', path=env['PATH']), '-q', '-of', 'ENVI', '-ot', 'Float32', str(ROOT / 'downloads' / 'global_wind_atlas' / 'SOM_power-density_100m.tif'), str(out)], check=True, env=env)
    nat = np.fromfile(out, '<f4').reshape(6668, 5399)
col = np.floor((ll[:, 0] - 40.96875) / 0.0025).astype(int); row = np.floor((13.54625 - ll[:, 1]) / 0.0025).astype(int)
nv, gv = nat[row, col], pd[r, c]
good = np.isfinite(nv)
rel = np.abs(gv[good] - nv[good]) / nv[good]
same_class = float((np.digitize(gv[good], BREAKS) == np.digitize(nv[good], BREAKS)).mean())
zn = np.load(ROOT / 'data' / 'grid.npz'); nat500 = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
fx0, fx1, fy0, fy1, fcell = (float(v) for v in zn['frame']); p500 = zn['pd']; l500 = zn['land']
cmp_ = {}
for name, (x, y) in zip((str(t) for t in z['towns']), z['towns_xy']):
    xs = fx0 + (np.arange(p500.shape[1]) + 0.5) * fcell; ys = fy1 - (np.arange(p500.shape[0]) + 0.5) * fcell
    j0, j1 = np.searchsorted(xs, x - 10500), np.searchsorted(xs, x + 10500); i1, i0 = np.searchsorted(-ys, -(y + 10500)), np.searchsorted(-ys, -(y - 10500))
    sub = p500[i1:i0, j0:j1]; m = (l500 & np.isfinite(p500))[i1:i0, j0:j1] & (np.hypot(xs[j0:j1][None, :] - x, ys[i1:i0][:, None] - y) <= 10000)
    cmp_[name] = {'median_250m_grid': log['towns'][name]['median_w_m2'], 'median_national_500m_grid': round(float(np.median(sub[m])), 0)}
out_ = {'sample': 4000, 'native_value_available': int(good.sum()), 'relative_difference_median': round(float(np.median(rel)), 4), 'relative_difference_p90': round(float(np.percentile(rel, 90)), 4),
        'share_in_same_class_pct': round(100 * same_class, 1), 'town_medians_within_10_km_w_m2': cmp_}
(ROOT / 'data' / 'zoom_coast_validation_log.json').write_text(json.dumps(out_, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out_, indent=1))
