"""Shared definitions for the Day 3 Hargeisa vs Mogadishu package, used by the imagery scripts and make_map_v3.py.

Holds the page layout, the two panel frames (identical to v1 and v2), the size classes, the footprint loader and the
densest-square search. v1 and v2 (make_map.py, make_map_v2.py) keep their own copies of these definitions and are not changed.
Needs only numpy.
"""
import gzip, json
from pathlib import Path
from types import SimpleNamespace
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
CRS_EPSG = 32638
DAY, PROMPT = '03', 'POLYGONS'
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F')   # Day 3 v4 'neutral'
CLASSES = [('Under 25 m²', 0, '#3A6B83'), ('25–50 m²', 25, '#4C93A6'), ('50–100 m²', 50, '#5FBDB6'),
           ('100–200 m²', 100, '#9BE0CB'), ('200–500 m²', 200, '#F4B860'), ('500 m² and over', 500, '#F0836B')]
LOWER = [c[1] for c in CLASSES]
INSET_M, CELL = 1000.0, 250.0

# ---------------------------------------------------------------- page layout (inches on a 12 x 14 in page)
PW, PH = 12.0, 14.0
TOP, BOT = 0.115, 0.135                      # title band and legend band, as fractions of the page height (as Days 1 to 4)
M_PER_IN = 4000.0                            # ONE scale for both cities: 1 inch of page = 4 km
MAP_X, MAP_W, ROW_H = 0.30, 8.12, 5.10       # each map panel is 8.12 x 5.10 in = 32,480 x 20,400 m
COL_X, COL_W = 8.62, 3.08                    # right column: name and densest square
ROW_TOP = (PH * (1 - TOP) - 0.075, PH * (1 - TOP) - 0.075 - ROW_H - 0.15)      # top edge of row 1 and row 2

CITIES = [
    dict(name='Hargeisa', key='hargeisa', file='hargeisa_buildings.geojson.gz', n=190035, km2_expected=16.217,
         airport='hargeisa_airport.geojson', centre=(396000.0, 1055750.0), sq_expected=(397250.0, 1057500.0, 4942),
         inset_from='../Hargeisa_Buildings_Package', inset_file='esri_world_imagery_inset_centre.jpg',
         inset_role='Centre inset (1 km square)'),
    dict(name='Mogadishu', key='mogadishu', file='mogadishu_buildings.geojson.gz', n=536960, km2_expected=39.561,
         airport='mogadishu_airport.geojson', centre=(539200.0, 227850.0), sq_expected=(531500.0, 225750.0, 9008),
         inset_from='../Mogadishu_Buildings_Package', inset_file='esri_world_imagery_inset_densest.jpg',
         inset_role='Densest inset (1 km square)'),
]
for k, ct in enumerate(CITIES):
    ct['row_top'] = ROW_TOP[k]
    w, h = MAP_W * M_PER_IN, ROW_H * M_PER_IN
    ct['xlim'] = (ct['centre'][0] - w / 2, ct['centre'][0] + w / 2)
    ct['ylim'] = (ct['centre'][1] - h / 2, ct['centre'][1] + h / 2)


def signed2(r):
    return np.dot(r[:-1, 0], r[1:, 1]) - np.dot(r[1:, 0], r[:-1, 1])


def load(path, n_expected):
    """Outer rings, courtyard rings and per-footprint attributes. cx, cy = bounding-box centre of the first outer ring."""
    with gzip.open(path, 'rt', encoding='utf-8') as fh:
        gj = json.load(fh)
    assert str(CRS_EPSG) in json.dumps(gj['crs']), gj.get('crs')
    feats = gj['features']
    n = len(feats)
    assert n == n_expected, f'{path.name}: expected {n_expected} footprints, found {n}'
    outer, outer_feat, holes, hole_feat = [], [], [], []
    area_geom, area_src = np.zeros(n), np.empty(n)
    cx, cy = np.zeros(n), np.zeros(n)
    for i, f in enumerate(feats):
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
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
        area_src[i] = f['properties']['area_in_me']
    del gj, feats
    assert (area_geom > 0).all() and not np.isnan(area_src).any()
    ratio = float(np.median(area_geom / area_src))
    assert 0.98 < ratio < 1.02, ratio                   # the source area field agrees with the geometry
    return SimpleNamespace(n=n, outer=outer, outer_feat=np.asarray(outer_feat), holes=holes, hole_feat=np.asarray(hole_feat),
                           area=area_src, cx=cx, cy=cy, ratio=ratio,
                           bb=np.array([[r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()] for r in outer]))


def densest_square(cx, cy):
    """The densest 1 km square on a 250 m grid of footprint centres (all footprints of the city)."""
    ex = np.arange(np.floor(cx.min() / CELL) * CELL, cx.max() + CELL, CELL)
    ey = np.arange(np.floor(cy.min() / CELL) * CELL, cy.max() + CELL, CELL)
    Hh, _, _ = np.histogram2d(cx, cy, bins=[ex, ey])
    m = int(INSET_M / CELL)
    S = np.zeros((Hh.shape[0] - m + 1, Hh.shape[1] - m + 1))
    for di in range(m):
        for dj in range(m):
            S += Hh[di:di + S.shape[0], dj:dj + S.shape[1]]
    i, j = np.unravel_index(np.argmax(S), S.shape)
    x, y, n = float(ex[i]), float(ey[j]), int(S[i, j])
    assert int(((cx >= x) & (cx < x + INSET_M) & (cy >= y) & (cy < y + INSET_M)).sum()) == n
    return x, y, n
