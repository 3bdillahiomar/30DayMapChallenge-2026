"""Day 12, The power in the wind: check the 500 m grid against the Atlas's own 0.0025 degree raster.

Run from anywhere:   python -I validate_wind.py
Takes 5,000 random land cells (fixed seed) of the 500 m equal-area grid made by prepare_data.py, converts each cell centre back to longitude and latitude, reads the NATIVE Atlas raster
(downloads/global_wind_atlas/SOM_power-density_100m.tif) at that point, and compares it with the grid value (an average of the native cells in the 500 m cell). Reports the median and 90th percentile of
the relative difference, the share of the sample at or above 300 W/m2 by each source (the grid value is what the map uses), and finds the row-to-row jump at the Equator in the native raster.
Writes data/validation_log.json.
"""
import json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
z = np.load(ROOT / 'data' / 'grid.npz'); log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
pd, land = z['pd'], z['land']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = pd.shape
ok = land & np.isfinite(pd)
rng = np.random.default_rng(20261112)
ii = np.nonzero(ok.ravel())[0]
pick = rng.choice(ii, 5000, replace=False)
r, c = np.divmod(pick, NX)
xm, ym = X0 + (c + 0.5) * CELL, Y1 - (r + 0.5) * CELL
inp = '\n'.join(f'{a} {b}' for a, b in zip(xm, ym)) + '\n'
res = subprocess.run([shutil.which('gdaltransform', path=env['PATH']), '-s_srs', log['projection'], '-t_srs', '+proj=longlat +datum=WGS84'], input=inp, capture_output=True, text=True, env=env)
assert res.returncode == 0, res.stderr[:300]
ll = np.array([[float(v) for v in line.split()[:2]] for line in res.stdout.strip().splitlines()])
with tempfile.TemporaryDirectory() as td:
    out = Path(td) / 'pd.bin'
    subprocess.run([shutil.which('gdal_translate', path=env['PATH']), '-q', '-of', 'ENVI', '-ot', 'Float32', str(ROOT / 'downloads' / 'global_wind_atlas' / 'SOM_power-density_100m.tif'), str(out)], check=True, env=env)
    nat = np.fromfile(out, '<f4').reshape(6668, 5399)
col = np.floor((ll[:, 0] - 40.96875) / 0.0025).astype(int); row = np.floor((13.54625 - ll[:, 1]) / 0.0025).astype(int)
nv = nat[row, col]; gv = pd[r, c]
good = np.isfinite(nv)
rel = np.abs(gv[good] - nv[good]) / nv[good]
rowmeans = np.array([np.nanmean(nat[k, 11:411]) if np.isfinite(nat[k, 11:411]).sum() > 50 else np.nan for k in range(5338, 5499)])
jump = np.abs(np.diff(rowmeans)); j = int(np.nanargmax(jump))
out_ = {'sample': 5000, 'native_value_available': int(good.sum()), 'relative_difference_median': round(float(np.median(rel)), 4), 'relative_difference_p90': round(float(np.percentile(rel, 90)), 4),
        'share_at_or_above_300_pct_grid_value': round(100 * float((gv[good] >= 300).mean()), 2), 'share_at_or_above_300_pct_native_value': round(100 * float((nv[good] >= 300).mean()), 2),
        'share_at_or_above_300_pct_map_all_land': log['share_of_land_above_w_m2_pct']['300'],
        'equator_seam': {'lat_above': round(13.54625 - (5338 + j + 0.5) * 0.0025, 4), 'lat_below': round(13.54625 - (5338 + j + 1.5) * 0.0025, 4),
                         'row_mean_above_w_m2': round(float(rowmeans[j]), 1), 'row_mean_below_w_m2': round(float(rowmeans[j + 1]), 1), 'median_row_step_w_m2': round(float(np.nanmedian(jump)), 2)}}
(ROOT / 'data' / 'validation_log.json').write_text(json.dumps(out_, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out_, indent=1))
