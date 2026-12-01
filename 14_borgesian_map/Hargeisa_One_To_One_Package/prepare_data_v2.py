"""Day 14 (Borgesian map) | Hargeisa down to one to one: the same footprints re-centred on a corner of a topologically clean building (used from still version 4 and video version 3 on).

Run from anywhere:   python -I prepare_data_v2.py

Why a second spot. prepare_data.py took the outline nearest the middle of all buildings, whatever its state. That outline overlaps its neighbour (the model that traced the footprints drew the
two across each other), which shows as crossing lines at 1:100. This script keeps the same idea (the middle of the city, chosen by a rule and not by eye) but only accepts an outline that is clean:
  1. a plain rectangle: four corners, every angle between 85 and 95 degrees, every side at least 5 m, area 40 to 400 m2;
  2. confidence of at least 0.80 in the source;
  3. clear of every other outline by at least 1 m (so it neither crosses, touches nor contains another footprint);
  4. its surroundings are clean too: of the outlines that reach into the 1:100 view around its corner (8.9 m square), no two cross, touch or come within 0.2 m of each other;
  5. of all outlines that pass 1 to 4, the one whose centre is nearest the middle (median easting and northing of all outline centres).
The corner used is its corner nearest the middle. Input, units and the meaning of the outputs are those of prepare_data.py (same file, SHA-256 asserted; EPSG:32638; corners rounded to 10 cm).

Writes data/footprints_clean.npz and data/prepare_log_clean.json (same layout as footprints.npz and prepare_log.json, plus the selection record). prepare_data.py and its outputs are not touched.
"""
import gzip, hashlib, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parents[1] / '03_polygons' / 'Hargeisa_Buildings_Package' / 'data' / 'hargeisa_buildings.geojson.gz'
SHA = '46df0e487e8481c5d9d5dd95827b2d3467684245d186eb58f38856e1fb2a2359'
DATA = ROOT / 'data'
CLEAR, MIN_SIDE, MIN_CONF, AREA = 1.0, 5.0, 0.80, (40.0, 400.0)
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SHA, 'the footprint file is not the one this package was built from'
with gzip.open(SRC, 'rt', encoding='utf-8') as fh:
    raw = json.load(fh)
assert raw['crs']['properties']['name'] == 'urn:ogc:def:crs:EPSG::32638' and raw.get('xy_coordinate_resolution') == 0.1
feats = raw['features']
rings, owner = [], []
for i, f in enumerate(feats):
    parts = [f['geometry']['coordinates']] if f['geometry']['type'] == 'Polygon' else f['geometry']['coordinates']
    for part in parts:
        rings.append(np.asarray(part[0], dtype=np.float64)); owner.append(i)
owner = np.array(owner)
cent = np.array([r[:-1].mean(axis=0) for r in rings])
mid = np.median(cent, axis=0)
abb = np.array([[r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()] for r in rings])
conf = np.array([feats[i]['properties']['confidence'] for i in owner]); area_src = np.array([feats[i]['properties']['area_in_me'] for i in owner])


def angles_sides_area(r):
    p = r[:-1]; n = len(p); ang, side = [], []
    for j in range(n):
        a, b = p[(j - 1) % n] - p[j], p[(j + 1) % n] - p[j]
        ang.append(math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b) / (np.hypot(*a) * np.hypot(*b))))))))
        side.append(float(np.hypot(*b)))
    return ang, side, abs(0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])))


def seg_dist(p1, p2, q1, q2):
    """Shortest distance between two segments; 0 if they cross or touch."""
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = orient(q1, q2, p1), orient(q1, q2, p2), orient(p1, p2, q1), orient(p1, p2, q2)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and d1 != 0 and d2 != 0 and d3 != 0 and d4 != 0:
        return 0.0
    def pt_seg(p, a, b):
        ab = b - a; t = 0.0 if not ab.any() else max(0.0, min(1.0, float(np.dot(p - a, ab) / np.dot(ab, ab))))
        return float(np.hypot(*(p - (a + t * ab))))
    return min(pt_seg(p1, q1, q2), pt_seg(p2, q1, q2), pt_seg(q1, p1, p2), pt_seg(q2, p1, p2))


def inside(pt, r):
    x, y = pt; c = False
    for (x1, y1), (x2, y2) in zip(r[:-1], r[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def gap(a, b):
    """Shortest distance between two outlines; 0 if they cross, touch, or one lies inside the other."""
    if inside(a[0], b) or inside(b[0], a):
        return 0.0
    return min(seg_dist(a[i], a[i + 1], b[j], b[j + 1]) for i in range(len(a) - 1) for j in range(len(b) - 1))


order = np.argsort(np.hypot(*(cent - mid).T), kind='stable')
reject = {'not a plain rectangle': 0, 'confidence under 0.80': 0, 'within 1 m of another outline': 0, 'neighbours in the 1:100 view cross or touch': 0}
HALF_100 = 3.5 * 0.0254 * 100 / 2                                                                   # half the width of the 1:100 view, metres
chosen = None
for k in order:
    r = rings[int(k)]
    ok_shape = False
    if len(r) == 5:
        ang, side, ar = angles_sides_area(r)
        ok_shape = all(85.0 <= a <= 95.0 for a in ang) and min(side) >= MIN_SIDE and AREA[0] <= ar <= AREA[1]
    if not ok_shape:
        reject['not a plain rectangle'] += 1; continue
    if conf[k] < MIN_CONF:
        reject['confidence under 0.80'] += 1; continue
    near = np.flatnonzero((abb[:, 0] < abb[k, 2] + CLEAR) & (abb[:, 2] > abb[k, 0] - CLEAR) & (abb[:, 1] < abb[k, 3] + CLEAR) & (abb[:, 3] > abb[k, 1] - CLEAR))
    g = min((gap(r, rings[int(i)]) for i in near if i != k), default=float('inf'))
    if g < CLEAR:
        reject['within 1 m of another outline'] += 1; continue
    cj = r[int(np.argmin(np.hypot(*(r[:-1] - mid).T)))]                                               # the corner that would be used
    inview = [int(i) for i in np.flatnonzero((abb[:, 0] < cj[0] + HALF_100) & (abb[:, 2] > cj[0] - HALF_100) & (abb[:, 1] < cj[1] + HALF_100) & (abb[:, 3] > cj[1] - HALF_100))]
    if any(gap(rings[a], rings[b]) < 0.2 for ii, a in enumerate(inview) for b in inview[ii + 1:]):
        reject['neighbours in the 1:100 view cross or touch'] += 1; continue
    chosen = (int(k), ang, side, ar); break
assert chosen is not None
k, ang_k, side_k, area_k = chosen
ring = rings[k]; n = 4
j = int(np.argmin(np.hypot(*(ring[:-1] - mid).T)))
C = ring[j].copy()
# the nearest other outline to the chosen one, searched 30 m around it
near = np.flatnonzero((abb[:, 0] < abb[k, 2] + 30) & (abb[:, 2] > abb[k, 0] - 30) & (abb[:, 1] < abb[k, 3] + 30) & (abb[:, 3] > abb[k, 1] - 30))
gaps = sorted(gap(ring, rings[int(i)]) for i in near if i != k)
off = np.concatenate([[0], np.cumsum([len(r) for r in rings])]).astype(np.int64)
xy = (np.concatenate(rings) - C).astype(np.float32)
bb = abb - np.concatenate([C, C])
def seen(hw, hh):
    return int(((bb[:, 0] < hw) & (bb[:, 2] > -hw) & (bb[:, 1] < hh) & (bb[:, 3] > -hh)).sum())
S_IN, STRIP_W_IN, STRIP_H_IN = 3.5, 11.1, 2.3
panels = {f'1:{sc:,}': {'ground_width_m': round(S_IN * 0.0254 * sc, 4), 'footprints_touching_the_panel': seen(S_IN * 0.0254 * sc / 2, S_IN * 0.0254 * sc / 2)} for sc in (1000000, 100000, 10000, 1000, 100, 10)}
panels['1:1'] = {'ground_width_m': round(STRIP_W_IN * 0.0254, 4), 'ground_height_m': round(STRIP_H_IN * 0.0254, 4), 'footprints_touching_the_panel': seen(STRIP_W_IN * 0.0254 / 2, STRIP_H_IN * 0.0254 / 2)}
old = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
log = {'input_sha256': {SRC.name: SHA}, 'crs': 'EPSG:32638 (UTM zone 38N, metres)', 'xy_coordinate_resolution_m': 0.1, 'footprints': len(feats), 'outlines': len(rings),
       'rule': {'rectangle': 'four corners, angles 85 to 95 degrees, sides of 5 m or more, area 40 to 400 m2', 'confidence_at_least': MIN_CONF, 'clear_of_other_outlines_m': CLEAR, 'outlines_in_the_1_to_100_view_apart_by_at_least_m': 0.2, 'then': 'nearest to the middle of all outline centres'},
       'selection': {'outlines_looked_at_before_one_passed': int(sum(reject.values()) + 1), 'rejected': reject},
       'middle_of_buildings_utm': [round(float(v), 1) for v in mid],
       'building': {'outline_index': k, 'feature_index': int(owner[k]), 'plus_code': feats[int(owner[k])]['properties']['full_plus_'], 'area_m2': round(float(area_src[k]), 1), 'area_from_outline_m2': round(area_k, 1),
                    'confidence': round(float(conf[k]), 4), 'corners': n, 'angles_deg': [round(a, 1) for a in ang_k], 'sides_m': [round(s, 1) for s in side_k], 'centre_to_middle_m': round(float(np.hypot(*(cent[k] - mid))), 1),
                    'gap_to_the_nearest_other_outlines_m': [round(g, 2) for g in gaps[:3]], 'outline_from_the_corner_m': [[round(float(v), 1) for v in p] for p in (ring - C)]},
       'corner': {'utm_e_n': [round(float(v), 1) for v in C], 'corner_number': j, 'angle_between_its_two_sides_deg': round(ang_k[j], 1)},
       'shift_from_the_first_spot_m': [round(float(C[0] - old['corner']['utm_e_n'][0]), 1), round(float(C[1] - old['corner']['utm_e_n'][1]), 1)],
       'panels': panels}
area = area_src.astype(np.float32)
np.savez_compressed(DATA / 'footprints_clean.npz', xy=xy, off=off, building=np.array([k]), corner=np.array([j]), area=area, conf=conf.astype(np.float32), bbox=bb.astype(np.float32))
(DATA / 'prepare_log_clean.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({kk: log[kk] for kk in ('selection', 'building', 'corner', 'shift_from_the_first_spot_m', 'panels')}, indent=1))
