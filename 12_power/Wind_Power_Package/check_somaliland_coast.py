"""Day 12 (Power): modelled wind power density (W/m2, 500 m grid from prepare_data.py) within 10 and 25 km of four Somaliland coastal towns, with inland and other coastal towns for comparison. Backs the Facebook draft. Town positions are approximate (typed from general knowledge). Run: python -I check_somaliland_coast.py"""
import subprocess, shutil, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent
z = np.load(ROOT / 'data' / 'grid.npz'); pd, land = z['pd'], z['land']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = pd.shape
PROJ = '+proj=laea +lat_0=6 +lon_0=47 +datum=WGS84 +units=m'
# approximate positions typed from general knowledge, checked only for this rough comparison
T = {'Zeila': (43.4753, 11.3558), 'Lughaya': (43.9333, 10.6833), 'Bulhar': (44.4833, 10.3833), 'Berbera': (45.0131, 10.4395),
     'Hargeisa (inland, for comparison)': (44.0606, 9.5656), 'Bosaso (Puntland coast)': (49.1816, 11.2842), 'Mogadishu': (45.3419, 2.0392), 'Kismayo': (42.5489, -0.3603)}
inp = '\n'.join(f'{a} {b}' for a, b in T.values()) + '\n'
r = subprocess.run([shutil.which('gdaltransform', path='/opt/homebrew/bin'), '-s_srs', '+proj=longlat +datum=WGS84', '-t_srs', PROJ], input=inp, capture_output=True, text=True)
xy = np.array([[float(v) for v in l.split()[:2]] for l in r.stdout.strip().splitlines()])
ok = land & np.isfinite(pd)
cx = X0 + (np.arange(NX) + 0.5) * CELL; cy = Y1 - (np.arange(NY) + 0.5) * CELL
print('land median (all land):', round(float(np.median(pd[ok])), 0))
for rad in (10000, 25000):
    print(f'--- land cells within {rad/1000:.0f} km of the point')
    for (name, _), (x, y) in zip(T.items(), xy):
        j0, j1 = np.searchsorted(cx, x - rad), np.searchsorted(cx, x + rad)
        i1, i0 = np.searchsorted(-cy, -(y + rad)), np.searchsorted(-cy, -(y - rad))
        sub = pd[i1:i0, j0:j1]; m = ok[i1:i0, j0:j1] & (((cx[j0:j1][None, :] - x) ** 2 + (cy[i1:i0][:, None] - y) ** 2) <= rad ** 2)
        v = sub[m]
        print(f'{name:36s} n={v.size:5d} median={np.median(v):6.0f} p10={np.percentile(v,10):6.0f} p90={np.percentile(v,90):6.0f} share>=300={100*(v>=300).mean():5.1f}% share>=600={100*(v>=600).mean():5.1f}%')
