"""Day 15 (Inside out) | The film that moves in on the Gulf of Aden: the close-up frame, and a finer sea-floor grid cut into the same seven bands for it.

Run after prepare_data.py and fetch_etopo.py:   python -I prepare_zoom.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only)
  data/grid.npz     the 500 m grid of Natural Earth depth bands made by prepare_data.py (0 = land, 1..7 = bands)
  downloads/etopo2022/gulf_of_aden_30s/ETOPO_2022_v1_30s_surface_40.5E_53.5E_6.5N_17.5N.tif   (SHA-256 asserted) fetched by fetch_etopo.py: ETOPO 2022 (NOAA National Centers for
      Environmental Information), the 30 arc-second "surface" grid, heights in metres relative to the EGM2008 geoid, the box 40.5 to 53.5 E, 6.5 to 17.5 N. About 0.9 km between values.
      Like the Natural Earth bands it is a sea-floor model (soundings where ships have been, estimates from satellite elsewhere), not a survey.
  downloads/natural_earth/geography_marine_polys/ne_10m_geography_marine_polys.zip   (SHA-256 asserted) only for the extent of the Natural Earth area named "Gulf of Aden"
Tools: gdalwarp, ogr2ogr, gdaltransform from the GDAL command-line tools (GDAL 3.13.1 was used), numpy. No network.

Method
  frame   the close-up is 1,050 km wide (the Natural Earth Gulf of Aden area is 954 km wide) in the proportions of the film's map window (1080 x 1014 px). East-west it is centred on that
          area (to the nearest kilometre). North-south it cannot be: the grid ends 184 km north of the area, so the frame's top edge is set 2.25 km inside the top edge of the grid.
  grid    the ETOPO heights are resampled (bilinear) onto the same 500 m cells as the Natural Earth bands, in a box 60 km larger than the frame to the west, east and south.
  bands   the land stays what it is on the still: a cell that is land in the Natural Earth grid stays blank whatever ETOPO says (so land below sea level, such as the Lake Assal
          depression, is not drawn as sea). In the sea cells the ETOPO depth (minus the height) is cut into the same seven bands. A sea cell where ETOPO has land (height 0 or above:
          the two coastlines differ a little) gets the shallowest band.
Writes data/zoom.npz (the band of every cell in the box, the box, the frame) and data/zoom_log.json (areas, and how far the two sources agree).
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
ETOPO = (ROOT / 'downloads' / 'etopo2022' / 'gulf_of_aden_30s' / 'ETOPO_2022_v1_30s_surface_40.5E_53.5E_6.5N_17.5N.tif', '80826aef2c8c67881e4199176e58a7d11bffb10675296d90cab2a19553e41a5f')
MARINE = (ROOT / 'downloads' / 'natural_earth' / 'geography_marine_polys' / 'ne_10m_geography_marine_polys.zip', 'a2d3395904c41e718e02c3ec5bc988712164c524c236fad32d95d282ca303b2a')
ETOPO_BOX = (40.5, 6.5, 53.5, 17.5)                                                                  # lon/lat box that was asked for
PROJ = '+proj=laea +lat_0=6 +lon_0=49.5 +datum=WGS84 +units=m'
LL = '+proj=longlat +datum=WGS84'
W_VIEW = 1050000.0                                                                                  # metres across in the close-up
ASPECT = 1080 / 1014                                                                                # the film's map window, width over height
MARGIN = 60000.0                                                                                    # the finer grid reaches this far beyond the frame (west, east, south)
EDGES = [200.0, 1000.0, 2000.0, 3000.0, 4000.0, 5000.0]                                            # band limits, metres of depth
LABELS = ['0 to 200', '200 to 1,000', '1,000 to 2,000', '2,000 to 3,000', '3,000 to 4,000', '4,000 to 5,000', '5,000 and deeper']
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in (ETOPO, MARINE):
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
csv.field_size_limit(10 ** 9)


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def to_lonlat(pts):
    out = run([tool('gdaltransform'), '-s_srs', PROJ, '-t_srs', LL], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts)).stdout.strip().splitlines()
    a = np.array([[float(t) for t in l.split()[:2]] for l in out]); assert len(a) == len(pts)
    return a


z = np.load(DATA / 'grid.npz')
dc = z['depth_class']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = dc.shape

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    # the Natural Earth area called Gulf of Aden, in the map projection
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'g.csv'), f'/vsizip/{MARINE[0]}/ne_10m_geography_marine_polys.shp', '-where', "name = 'Gulf of Aden'", '-t_srs', PROJ, '-select', 'name', '-lco', 'GEOMETRY=AS_WKT'])
    rows = list(csv.reader(open(td / 'g.csv', newline='', encoding='utf-8')))[1:]
    assert len(rows) == 1 and rows[0][1] == 'Gulf of Aden', [r[1:] for r in rows]
    g = np.array([[float(v) for v in p.split()[:2]] for part in re.findall(r'\(([^()]+)\)', rows[0][0]) for p in part.split(',')])
    GX0, GX1, GY0, GY1 = float(g[:, 0].min()), float(g[:, 0].max()), float(g[:, 1].min()), float(g[:, 1].max())
    # the close-up frame
    H_VIEW = W_VIEW / ASPECT
    cx = round((GX0 + GX1) / 2 / 1000.0) * 1000.0
    top = Y1 - 2250.0
    cy = top - H_VIEW / 2
    VX0, VX1, VY0, VY1 = cx - W_VIEW / 2, cx + W_VIEW / 2, cy - H_VIEW / 2, cy + H_VIEW / 2
    assert VX0 < GX0 - 40000 and VX1 > GX1 + 40000 and VY0 < GY0 - 40000 and VY1 > GY1 + 40000, 'the Gulf of Aden area does not sit inside the frame with 40 km to spare'
    assert X0 <= VX0 and VX1 <= X1 and Y0 <= VY0 and VY1 <= Y1
    # the box of grid cells that gets the finer data
    c0, c1 = int(np.floor((VX0 - MARGIN - X0) / CELL)), int(np.ceil((VX1 + MARGIN - X0) / CELL))
    r0, r1 = 0, int(np.ceil((Y1 - (VY0 - MARGIN)) / CELL))
    assert 0 <= c0 < c1 <= NX and r1 <= NY
    BX0, BX1, BY0, BY1 = X0 + c0 * CELL, X0 + c1 * CELL, Y1 - r1 * CELL, Y1 - r0 * CELL
    edge = [(x, y) for x in np.linspace(BX0, BX1, 25) for y in (BY0, BY1)] + [(x, y) for y in np.linspace(BY0, BY1, 25) for x in (BX0, BX1)]
    ll = to_lonlat(edge)
    assert ll[:, 0].min() > ETOPO_BOX[0] + 0.05 and ll[:, 0].max() < ETOPO_BOX[2] - 0.05 and ll[:, 1].min() > ETOPO_BOX[1] + 0.05 and ll[:, 1].max() < ETOPO_BOX[3] - 0.05, 'the ETOPO piece does not cover the box'
    run([tool('gdalwarp'), '-q', '-t_srs', PROJ, '-te', str(BX0), str(BY0), str(BX1), str(BY1), '-tr', str(CELL), str(CELL), '-r', 'bilinear', '-et', '0', '-srcnodata', 'None', '-dstnodata', 'None',
         '-ot', 'Float32', '-of', 'ENVI', str(ETOPO[0]), str(td / 'e.bin')])
    hgt = np.fromfile(td / 'e.bin', '<f4').reshape(r1 - r0, c1 - c0).copy()                         # heights in metres, row 0 = north

assert np.isfinite(hgt).all() and -7000 < hgt.min() and hgt.max() < 4500, (float(hgt.min()), float(hgt.max()))
ne = dc[r0:r1, c0:c1]
sea = ne > 0
depth = -hgt
fine = np.where(sea, np.digitize(depth, EDGES) + 1, 0).astype(np.uint8)                              # 0 = land (as on the still), 1..7 = the bands, from ETOPO
assert fine.shape == ne.shape and int(fine.max()) <= 7

# numbers for the frame only
xs = BX0 + (np.arange(c1 - c0) + 0.5) * CELL; ys = BY1 - (np.arange(r1 - r0) + 0.5) * CELL
inview = ((ys >= VY0) & (ys < VY1))[:, None] & ((xs >= VX0) & (xs < VX1))[None, :]
km2 = CELL * CELL / 1e6
s = sea & inview
n_sea = int(s.sum())
conf = np.zeros((7, 7), np.int64)
np.add.at(conf, (ne[s].astype(int) - 1, fine[s].astype(int) - 1), 1)                                 # rows: Natural Earth band, columns: ETOPO band
same = int(np.trace(conf)); within1 = int(sum(conf[i, j] for i in range(7) for j in range(7) if abs(i - j) <= 1))
k = int(np.argmax(np.where(s, depth, -1e9))); kr, kc = divmod(k, s.shape[1])
deep_ll = to_lonlat([(xs[kc], ys[kr])])[0]
frame_ll = to_lonlat([(VX0, VY0), (VX1, VY0), (VX0, VY1), (VX1, VY1), (cx, cy)])
log = {
    'inputs_sha256': {ETOPO[0].name: ETOPO[1], MARINE[0].name: MARINE[1]},
    'natural_earth_gulf_of_aden_area_m': {'x': [round(GX0, 1), round(GX1, 1)], 'y': [round(GY0, 1), round(GY1, 1)], 'width_km': round((GX1 - GX0) / 1000, 1), 'height_km': round((GY1 - GY0) / 1000, 1)},
    'frame_m': {'x': [VX0, VX1], 'y': [round(VY0, 2), VY1], 'centre': [cx, round(cy, 2)], 'width_km': W_VIEW / 1000, 'height_km': round(H_VIEW / 1000, 2)},
    'frame_corners_and_centre_lon_lat': [[round(float(a), 2), round(float(b), 2)] for a, b in frame_ll],
    'box_cells': {'columns': [c0, c1], 'rows': [r0, r1], 'x_m': [BX0, BX1], 'y_m': [BY0, BY1], 'size': [c1 - c0, r1 - r0], 'lon_range': [round(float(ll[:, 0].min()), 2), round(float(ll[:, 0].max()), 2)],
                  'lat_range': [round(float(ll[:, 1].min()), 2), round(float(ll[:, 1].max()), 2)]},
    'etopo_heights_in_the_box_m': {'lowest': round(float(hgt.min()), 1), 'highest': round(float(hgt.max()), 1)},
    'in_the_frame': {
        'sea_km2': round(n_sea * km2, 1), 'land_km2': round(float((~sea & inview).sum()) * km2, 1),
        'sea_cells_where_etopo_has_land_km2': round(float((s & (hgt >= 0)).sum()) * km2, 1),
        'land_cells_where_etopo_is_below_sea_level_km2': round(float((~sea & inview & (hgt < 0)).sum()) * km2, 1),
        'deepest_etopo_m': round(float(depth[kr, kc]), 1), 'deepest_at_lon_lat': [round(float(deep_ll[0]), 3), round(float(deep_ll[1]), 3)],
        'share_of_sea_by_band_pct': {LABELS[i]: {'natural_earth': round(100 * float(conf[i].sum()) / n_sea, 2), 'etopo_2022': round(100 * float(conf[:, i].sum()) / n_sea, 2)} for i in range(7)},
        'same_band_in_both_pct': round(100 * same / n_sea, 2), 'same_or_neighbouring_band_pct': round(100 * within1 / n_sea, 2),
        'cells_by_natural_earth_band_rows_and_etopo_band_columns': conf.tolist()},
}
np.savez_compressed(DATA / 'zoom.npz', fine_class=fine, box=np.array([c0, c1, r0, r1]), extent=np.array([BX0, BX1, BY0, BY1]), view=np.array([cx, cy, W_VIEW, H_VIEW]))
(DATA / 'zoom_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
