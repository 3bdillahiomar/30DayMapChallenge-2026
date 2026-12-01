"""Day 14, Hargeisa down to one to one: check the clean building chosen by prepare_data_v2.py with a different method. Writes data/validation_log_clean.json.

Run from anywhere:   python -I validate_spot_v2.py

prepare_data_v2.py measures gaps between outlines edge against edge. Here the chosen outline is turned into points 2 cm apart and every other outline within 15 m likewise; then
  1. shape     the four corner angles are measured again from the directions of the sides (atan2), and the sides from the points;
  2. clear     the smallest distance between a point of the chosen outline and a point of any other outline must be at least 1 m (less 2 cm for the spacing), and no point of either may lie
               inside the other (even-odd test);
  3. view      the outlines that reach into the 1:100, 1:10 and 1:1 views are counted by clipping every edge to the view rectangle, and compared with the numbers drawn;
  4. file      the building's index, corner and the 10 cm rounding of its coordinates are read again from the raw file.
"""
import gzip, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parents[1] / '03_polygons' / 'Hargeisa_Buildings_Package' / 'data' / 'hargeisa_buildings.geojson.gz'
log = json.loads((ROOT / 'data' / 'prepare_log_clean.json').read_text(encoding='utf-8'))
with gzip.open(SRC, 'rt', encoding='utf-8') as fh:
    feats = json.load(fh)['features']
rings = []
for f in feats:
    g = f['geometry']
    for part in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
        rings.append(np.asarray(part[0], dtype=np.float64))
K = log['building']['outline_index']; R = rings[K]; C = np.array(log['corner']['utm_e_n'])
assert np.allclose(R[log['corner']['corner_number']], C) and np.allclose(R * 10, np.round(R * 10))
def dense(r, step=0.02):
    out = []
    for a, b in zip(r[:-1], r[1:]):
        n = max(1, int(math.ceil(float(np.hypot(*(b - a))) / step)))
        out.append(a + (b - a) * (np.arange(n)[:, None] / n))
    return np.concatenate(out)
def inside(pts, r):
    x, y = pts[:, 0], pts[:, 1]; c = np.zeros(len(pts), bool)
    for (x1, y1), (x2, y2) in zip(r[:-1], r[1:]):
        if y1 != y2:
            c ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return c
d = [R[i + 1] - R[i] for i in range(4)]
turn = [abs((math.degrees(math.atan2(d[(i + 1) % 4][1], d[(i + 1) % 4][0]) - math.atan2(d[i][1], d[i][0])) + 180) % 360 - 180) for i in range(4)]
P = dense(R)
cen = np.array([r[:-1].mean(axis=0) for r in rings])
near = [i for i in np.flatnonzero(np.hypot(*(cen - R[:-1].mean(axis=0)).T) < 40) if i != K]
best, overlap = float('inf'), 0
for i in near:
    Q = dense(rings[i])
    if np.abs(Q - R[:-1].mean(axis=0)).max() > 40:
        continue
    dm = np.sqrt(((P[:, None, :] - Q[None, :, :]) ** 2).sum(axis=2)).min()
    best = min(best, float(dm)); overlap += int(inside(P, rings[i]).sum()) + int(inside(Q, R).sum())
def reaches(r, hw, hh):
    pts = r - C
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        t0, t1, dx, dy, ok = 0.0, 1.0, x1 - x0, y1 - y0, True
        for p_, q_ in ((-dx, x0 + hw), (dx, hw - x0), (-dy, y0 + hh), (dy, hh - y0)):
            if p_ == 0:
                if q_ < 0: ok = False; break
            else:
                t = q_ / p_
                if p_ < 0:
                    if t > t1: ok = False; break
                    t0 = max(t0, t)
                else:
                    if t < t0: ok = False; break
                    t1 = min(t1, t)
        if ok:
            return True
    return bool(inside(np.array([[0.0, 0.0]]) + C, r)[0])
IN = 0.0254
views = {'1:100': (3.5 * IN * 100 / 2,) * 2, '1:10': (3.5 * IN * 10 / 2,) * 2, '1:1': (11.1 * IN / 2, 2.3 * IN / 2)}
exact = {k: sum(1 for i in [K] + near if reaches(rings[i], *v)) for k, v in views.items()}
out = {'corner_turns_deg': [round(t, 1) for t in turn], 'sides_m': [round(float(np.hypot(*v)), 1) for v in d], 'other_outlines_within_40_m': len(near),
       'smallest_distance_to_another_outline_m_by_points_2_cm_apart': round(best, 2), 'points_of_one_outline_inside_another': overlap,
       'outlines_reaching_into_the_view_exact_test': exact, 'outlines_drawn': {k: log['panels'][k]['footprints_touching_the_panel'] for k in exact}}
assert all(85 <= t <= 95 for t in turn) and best >= 0.98 and overlap == 0 and exact == out['outlines_drawn'], out
(ROOT / 'data' / 'validation_log_clean.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out, indent=1))
