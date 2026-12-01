"""Day 11, Mogadishu road hum: check the raster bands against exact distances.

Run from anywhere:   python -I validate_bands.py
Takes 5,000 random building centres inside the frame (fixed seed), measures each one's exact distance to the nearest main-road line segment (point to segment, in EPSG:32638 metres, from the road lines
saved in data/grid.npz) and compares the band that distance gives (within 25 m, 25 to 50, 50 to 100, 100 to 200, beyond 200) with the band read from the 5 m raster. Writes data/validation_log.json.
The raster measures to the centres of the 5 m cells the road crosses, so a building near a band limit can fall on the other side by a few metres; the check reports how many and by how much.
"""
import gzip, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
z = np.load(ROOT / 'data' / 'grid.npz')
band, main_xy = z['band'], z['main_xy']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame'])
FOOT = ROOT.parents[1] / '03_polygons' / 'Mogadishu_Buildings_Package' / 'data' / 'mogadishu_buildings.geojson.gz'
with gzip.open(FOOT, 'rt', encoding='utf-8') as fh:
    gj = json.load(fh)
cx = np.zeros(len(gj['features'])); cy = np.zeros(len(gj['features']))
for i, f in enumerate(gj['features']):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
del gj
ins = np.nonzero((cx >= X0) & (cx < X1) & (cy >= Y0) & (cy < Y1))[0]
rng = np.random.default_rng(20261111)
pick = rng.choice(ins, 5000, replace=False)
px, py = cx[pick], cy[pick]
# segments from the NaN-separated line array
a = main_xy[:-1]; b = main_xy[1:]
ok = ~(np.isnan(a).any(1) | np.isnan(b).any(1))
a, b = a[ok], b[ok]
d = np.full(len(px), np.inf)
ab = b - a; L2 = (ab ** 2).sum(1)
for s in range(0, len(px), 250):
    qx, qy = px[s:s + 250, None], py[s:s + 250, None]
    t = np.clip(((qx - a[:, 0]) * ab[:, 0] + (qy - a[:, 1]) * ab[:, 1]) / np.where(L2 > 0, L2, 1), 0, 1)
    dd = np.hypot(qx - (a[:, 0] + t * ab[:, 0]), qy - (a[:, 1] + t * ab[:, 1]))
    d[s:s + 250] = dd.min(1)
LIM = [25.0, 50.0, 100.0, 200.0]
exact = np.where(d <= 25, 1, np.where(d <= 50, 2, np.where(d <= 100, 3, np.where(d <= 200, 4, 0))))
col = ((px - X0) // CELL).astype(int); row = ((Y1 - py) // CELL).astype(int)
rast = band[row, col]
diff = exact != rast
near = np.array([min(abs(x - l) for l in LIM) for x in d])
res = {'sample': 5000, 'bands_agree': int((~diff).sum()), 'bands_differ': int(diff.sum()), 'agree_pct': round(100 * float((~diff).mean()), 2),
       'max_distance_to_nearest_limit_m_of_those_that_differ': round(float(near[diff].max()), 2) if diff.any() else None,
       'exact_within_m_pct': {str(int(l)): round(100 * float((d <= l).mean()), 2) for l in LIM}}
(ROOT / 'data' / 'validation_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8')
print(json.dumps(res, indent=1))
