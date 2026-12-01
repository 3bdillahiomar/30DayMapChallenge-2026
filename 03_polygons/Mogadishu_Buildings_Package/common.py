"""Shared definitions for the Day 3 Mogadishu package (building footprints).

Holds the map frame, the size classes, the footprint loader and the rules that pick the three inset squares, so that
find_insets.py, fetch_esri_imagery.py and make_map.py cannot drift apart. Needs only numpy.
"""
import gzip, json
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'

DAY, PROMPT, CITY = '03', 'POLYGONS', 'MOGADISHU'      # official 2026 list: Day 3 = Polygons
CRS_EPSG = 32638                                       # WGS 84 / UTM zone 38N
N_EXPECTED = 536960                                    # feature count of the supplied shapefile

# ---------------------------------------------------------------- frame (UTM 38N, metres)
# The same 32.5 km wide frame as the Day 4 Mogadishu map (easting 523,000 to 555,500), so the two maps pair up, with the map
# window centred on N 227,850 as in Day 4. Page 6:7 portrait = 3600 x 4200 px at 300 dpi, as Days 1 to 4.
W = 32500.0
H = W * 7 / 6
TOP, BOT = 0.115, 0.135                                # title band and legend band, as fractions of the page height
CX = 539250.0
CY = 227470.8                                          # puts the middle of the map window (not of the page) at N 227,850
XLIM = (CX - W / 2, CX + W / 2)
YLIM = (CY - H / 2, CY + H / 2)
VIEW = (XLIM[0], XLIM[1], YLIM[0] + H * BOT, YLIM[1] - H * TOP)   # xmin, xmax, ymin, ymax of the map window between the bands

# footprint size classes (m2, from the source field area_in_meters): label, lower bound, colour
CLASSES = [
    ('Under 25 m²',      0,   '#3A6B83'),
    ('25–50 m²',        25,   '#4C93A6'),
    ('50–100 m²',       50,   '#5FBDB6'),
    ('100–200 m²',     100,   '#9BE0CB'),
    ('200–500 m²',     200,   '#F4B860'),
    ('500 m² and over', 500,  '#F0836B'),
]
LOWER = [c[1] for c in CLASSES]

# ---------------------------------------------------------------- inset squares
INSET_M = 1000.0                                       # every inset is a 1 km square
CELL = 250.0                                           # grid used to find the densest squares
# name, second label line, rule text, mask on the south-west corner (GX, GY) of every candidate square
SQUARE_RULES = [
    ('Densest', 'in the whole city', 'densest square overall',
     lambda GX, GY: np.ones(GX.shape, bool)),
    ('North', 'densest square', 'densest square wholly north of N 232,000',
     lambda GX, GY: GY >= 232000.0),
    ('East', 'densest square', 'densest square wholly east of E 544,000',
     lambda GX, GY: GX >= 544000.0),
]


def signed2(r):
    """Twice the signed area of a closed ring; positive = counter-clockwise."""
    return np.dot(r[:-1, 0], r[1:, 1]) - np.dot(r[1:, 0], r[:-1, 1])


def load_footprints():
    """Read data/mogadishu_buildings.geojson.gz and return the rings and per-footprint attributes.

    outer / holes: lists of (n, 2) arrays; outer_feat / hole_feat: the footprint each ring belongs to.
    cx, cy: centre of the bounding box of each footprint's first outer ring (the point used for counting and for 'in view').
    """
    with gzip.open(DATA / 'mogadishu_buildings.geojson.gz', 'rt', encoding='utf-8') as fh:
        gj = json.load(fh)
    assert str(CRS_EPSG) in json.dumps(gj['crs']), gj.get('crs')
    feats = gj['features']
    n = len(feats)
    assert n == N_EXPECTED, f'expected {N_EXPECTED} footprints, found {n}'
    outer, outer_feat, holes, hole_feat = [], [], [], []
    area_geom, area_src, conf = np.zeros(n), np.empty(n), np.empty(n)
    cx, cy = np.zeros(n), np.zeros(n)
    codes, n_multi = [], 0
    for i, f in enumerate(feats):
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        n_multi += g['type'] == 'MultiPolygon'
        a = 0.0
        for p, rings in enumerate(polys):
            for k, r in enumerate(rings):
                r = np.asarray(r, float)[:, :2]
                assert np.allclose(r[0], r[-1]), 'unclosed ring'
                s = abs(signed2(r)) / 2
                if k == 0:
                    outer.append(r); outer_feat.append(i); a += s
                    if p == 0:
                        cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
                else:
                    holes.append(r); hole_feat.append(i); a -= s
        area_geom[i] = a
        pr = f['properties']
        area_src[i], conf[i] = pr['area_in_me'], pr['confidence']
        codes.append(pr['full_plus_'])
    del gj, feats
    assert (area_geom > 0).all(), 'zero or negative footprint area'
    assert not (np.isnan(area_src).any() or np.isnan(conf).any())
    return SimpleNamespace(n=n, outer=outer, outer_feat=np.asarray(outer_feat), holes=holes, hole_feat=np.asarray(hole_feat),
                           area_geom=area_geom, area_src=area_src, conf=conf, cx=cx, cy=cy, codes=codes, n_multi=n_multi)


def repeated_codes(fp):
    """(plus codes that occur more than once, of those the pairs whose first outer rings are identical to 0.05 m).

    Duplicates are only reported, never removed. Assumes every repeated code occurs exactly twice (asserted)."""
    where = defaultdict(list)
    for i, code in enumerate(fp.codes):
        where[code].append(i)
    reps = {k: v for k, v in where.items() if len(v) > 1}
    assert all(len(v) == 2 for v in reps.values()), 'a plus code occurs more than twice'
    first = {}
    for j, i in enumerate(fp.outer_feat):
        first.setdefault(int(i), j)
    same = 0
    for a, b in reps.values():
        ra, rb = fp.outer[first[a]], fp.outer[first[b]]
        same += ra.shape == rb.shape and bool(np.allclose(ra, rb, atol=0.05))
    return len(reps), same


def in_view_mask(cx, cy):
    return (cx > VIEW[0]) & (cx < VIEW[1]) & (cy > VIEW[2]) & (cy < VIEW[3])


def find_squares(cx, cy, in_view):
    """The densest 1 km square for each rule in SQUARE_RULES, on a 250 m grid of footprint centres (in-view footprints only).

    Returns a list of dicts with name, label2, rule, x, y (south-west corner) and n (footprints whose centre is inside)."""
    ex = np.arange(np.floor(cx[in_view].min() / CELL) * CELL, cx[in_view].max() + CELL, CELL)
    ey = np.arange(np.floor(cy[in_view].min() / CELL) * CELL, cy[in_view].max() + CELL, CELL)
    Hh, _, _ = np.histogram2d(cx[in_view], cy[in_view], bins=[ex, ey])
    m = int(INSET_M / CELL)
    S = np.zeros((Hh.shape[0] - m + 1, Hh.shape[1] - m + 1))
    for di in range(m):
        for dj in range(m):
            S += Hh[di:di + S.shape[0], dj:dj + S.shape[1]]
    GX, GY = np.meshgrid(ex[:S.shape[0]], ey[:S.shape[1]], indexing='ij')       # south-west corner of each candidate square
    out = []
    for name, label2, rule, mask in SQUARE_RULES:
        Sm = np.where(mask(GX, GY), S, -1)
        i, j = np.unravel_index(np.argmax(Sm), S.shape)
        x, y, n = float(GX[i, j]), float(GY[i, j]), int(S[i, j])
        inside = in_view & (cx >= x) & (cx < x + INSET_M) & (cy >= y) & (cy < y + INSET_M)
        assert int(inside.sum()) == n, (name, int(inside.sum()), n)
        assert VIEW[0] < x and x + INSET_M < VIEW[1] and VIEW[2] < y and y + INSET_M < VIEW[3]
        out.append(dict(name=name, label2=label2, rule=rule, x=x, y=y, n=n))
    return out
