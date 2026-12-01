"""Day 18 (NULL) | Where the sea floor has been measured: GEBCO's own record of what its world sea-floor map rests on, put on the grid of the Day 15 depth map.

Run after fetch_tid.py:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted)
  downloads/gebco_2026_tid/box/gebco_2026_tid_37E_62E_5.5S_17.5N.dods   a box of the GEBCO_2026 Type Identifier (TID) Grid (GEBCO Bathymetric Compilation Group 2026): one code for every
      cell of 15 arc-seconds (about 460 m) saying what kind of source the depth in the GEBCO_2026 grid comes from, with the latitude of every row and the longitude of every column.
  downloads/gebco_2026_tid/das/gebco_2026_tid.das   the file's own description; its comment lists what every code means and is read here, so the legend uses GEBCO's own definitions.
  ../../15_inside_out/Sea_Floor_Package/data/grid.npz   the map frame (the same 500 m equal-area grid, so the two maps can be laid over each other) and Natural Earth's land and sea as it was
      burned on that grid on Day 15, used only to check the inland basins described below.
  ../../15_inside_out/Sea_Floor_Package/downloads/natural_earth/geography_marine_polys/ne_10m_geography_marine_polys.zip   Natural Earth marine areas 5.1.0: only to check where the sea names are put.
Tools: gdalwarp, gdaltransform, ogrinfo from the GDAL command-line tools (GDAL 3.13.1 was used), numpy. No network.

Method
  codes    the box is read as it came: 5520 x 6000 one-byte codes, rows from south to north. Only codes that the description defines may occur.
  grid     every 500 m cell of the Day 15 grid (Lambert azimuthal equal-area, centred 49.5 E, 6 N) takes the code of the GEBCO cell under its centre (nearest neighbour, nothing averaged).
  classes  land = code 0 (GEBCO's own land, so the coast is GEBCO's, not Natural Earth's);
           measured = GEBCO's "direct" codes 10 to 17 (echo-sounders, seismic, isolated and chart soundings, lidar, optical sensors);
           between soundings = code 44, "constrained by bathymetric sounding(s) within a gridded data set where interpolation between sounding points is guided by satellite-derived gravity data";
           NULL = code 40, "predicted based on satellite-derived gravity data": no measurement; the depth is an estimate guided by satellite gravity.
           Any other code in the box stops the script, so the legend cannot be silently wrong.
  inland   GEBCO gives a code to every cell below sea level, so dry land that lies below sea level (the Danakil Depression, Lake Assal) is coded like sea. A group of such cells is turned back into
           land when two things hold: it is not joined to the open sea (the largest body of non-land cells; diagonal neighbours count as joined), and at least 90% of its cells are land in
           Natural Earth. Either test alone would not do: a lagoon can be cut off from the sea by one cell, and Natural Earth's coast is generalised. The groups are listed in the log.
  names    three sea names are placed at points typed by hand, chosen where few survey tracks lie under the text; each point is checked to lie inside the Natural Earth marine area of that name.
Writes data/measured.npz (the code of every cell, the frame, the sea names) and data/prepare_log.json (areas by code and class, the inland groups, the names).
"""
import hashlib, json, re, shutil, struct, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads' / 'gebco_2026_tid', ROOT / 'data'
DATA.mkdir(exist_ok=True)
BOX = (DL / 'box' / 'gebco_2026_tid_37E_62E_5.5S_17.5N.dods', '8ee7a74cf9c7c6a51be5fdaa4329eec0ad7b72d9b501caf76d4f3ab1f6019e85')
DAS = (DL / 'das' / 'gebco_2026_tid.das', '5cc433f1e5a0c2ecfe080b1bcbb0af53a554fa547be6181588db6d9e00e06153')
DAY15 = (ROOT.parents[1] / '15_inside_out' / 'Sea_Floor_Package' / 'data' / 'grid.npz', '18ebdac198ae3b54ab09873e788699db81db67ace4e03c5c45a61bcce8e3f9d3')
MARINE = (ROOT.parents[1] / '15_inside_out' / 'Sea_Floor_Package' / 'downloads' / 'natural_earth' / 'geography_marine_polys' / 'ne_10m_geography_marine_polys.zip',
          'a2d3395904c41e718e02c3ec5bc988712164c524c236fad32d95d282ca303b2a')
NAMES = {'Gulf of Aden': (50.5, 14.3), 'Arabian Sea': (58.0, 9.2), 'INDIAN OCEAN': (51.9, -0.7)}   # Natural Earth name -> a point typed by hand (lon, lat) where the name goes
PROJ = '+proj=laea +lat_0=6 +lon_0=49.5 +datum=WGS84 +units=m'
LL = '+proj=longlat +datum=WGS84'
NR, NC, STEP = 5520, 6000, 1.0 / 240
MEASURED, BETWEEN, NULL = (10, 11, 12, 13, 14, 15, 16, 17), (44,), (40,)
PIERS = (44.969, 10.4255)                                                                            # the Berbera point of the Day 7 map, lon, lat
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in (BOX, DAS, DAY15, MARINE):
    assert sha(p) == h, f'{p.name} is not the file this package was built from'


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def components(mask):
    """8-connected components of a boolean grid, found as runs along the rows joined by a union-find. Returns the runs (row, first cell, last cell + 1) and the component each run belongs to."""
    pad = np.zeros((mask.shape[0], mask.shape[1] + 2), np.int8); pad[:, 1:-1] = mask
    d = np.diff(pad, axis=1)
    rs, cs = np.nonzero(d == 1); re_, ce = np.nonzero(d == -1)
    assert (rs == re_).all()
    row, start, end = rs, cs, ce
    first = np.searchsorted(row, np.arange(mask.shape[0] + 1)); parent = list(range(len(row)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for r in range(mask.shape[0] - 1):
        a0, a1, b0, b1 = first[r], first[r + 1], first[r + 1], first[r + 2]
        if a1 == a0 or b1 == b0:
            continue
        sa, ea, sb, eb = start[a0:a1], end[a0:a1], start[b0:b1], end[b0:b1]
        lo = np.searchsorted(ea, sb, side='left'); hi = np.searchsorted(sa, eb, side='right')            # the runs of this row that touch each run of the next, diagonally too
        for j in np.flatnonzero(hi > lo):
            rb = find(b0 + int(j))
            for i in range(lo[j], hi[j]):
                ra = find(a0 + int(i))
                if ra != rb:
                    parent[ra] = rb
    return row, start, end, np.array([find(i) for i in range(len(row))])


# ---------------------------------------------------------------- the codes and what GEBCO says they mean
das = DAS[0].read_text(encoding='utf-8')
comment = re.search(r'String comment "(.*?)";\n', das, flags=re.S)[1].replace('\\\\n', '\n').replace('\\n', '\n')
meaning = {int(m[1]): m[2].strip() for m in re.finditer(r'^(\d+)\s*-?\s*(.+)$', comment, flags=re.M)}
flags = [int(v) for v in re.search(r'Int32 flag_values ([^;]+);', das)[1].split(',')]
assert set(flags) == set(meaning), (sorted(set(flags) ^ set(meaning)))
assert meaning[0].startswith('Land') and meaning[40].startswith('Predicted based on satellite-derived gravity') and 'constrained by bathymetric sounding' in meaning[44] and meaning[11].startswith('Multibeam')
licence = re.search(r'String license "(.*?)";', das)[1]

# ---------------------------------------------------------------- the box, as it came
raw = BOX[0].read_bytes()
k = raw.index(b'\nData:\n') + 7
assert b'Byte tid[lat = 5520][lon = 6000]' in raw[:k]
n1, n2 = struct.unpack('>II', raw[k:k + 8]); assert n1 == n2 == NR * NC
tid = np.frombuffer(raw, np.uint8, count=n1, offset=k + 8).reshape(NR, NC)
p = k + 8 + n1 + (-n1 % 4)
a, b = struct.unpack('>II', raw[p:p + 8]); assert a == b == NR; lat = np.frombuffer(raw, '>f8', count=NR, offset=p + 8).astype(float); p += 8 + 8 * NR
a, b = struct.unpack('>II', raw[p:p + 8]); assert a == b == NC; lon = np.frombuffer(raw, '>f8', count=NC, offset=p + 8).astype(float); p += 8 + 8 * NC
assert p == len(raw) and np.allclose(np.diff(lat), STEP) and np.allclose(np.diff(lon), STEP) and lat[0] < lat[-1], 'the box is not laid out as expected'
present = sorted(int(v) for v in np.unique(tid))
assert set(present) <= set(meaning), 'a code without a definition'
assert set(present) <= {0, *MEASURED, *BETWEEN, *NULL}, f'codes {sorted(set(present) - {0, *MEASURED, *BETWEEN, *NULL})} occur: the classes of this script do not cover them'

z = np.load(DAY15[0])
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = z['depth_class'].shape
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    tid[::-1].tofile(td / 'tid.bin')                                                                # north at the top
    ulx, uly = float(lon[0]) - STEP / 2, float(lat[-1]) + STEP / 2
    (td / 'tid.hdr').write_text(f'ENVI\nsamples = {NC}\nlines = {NR}\nbands = 1\nheader offset = 0\nfile type = ENVI Standard\ndata type = 1\ninterleave = bsq\nbyte order = 0\n'
                                f'map info = {{Geographic Lat/Lon, 1, 1, {ulx!r}, {uly!r}, {STEP!r}, {STEP!r}, WGS-84}}\n')
    corners = run([tool('gdaltransform'), '-s_srs', PROJ, '-t_srs', LL], input=''.join(f'{x!r} {y!r}\n' for x in np.linspace(X0, X1, 9) for y in (Y0, Y1)) + ''.join(f'{x!r} {y!r}\n' for y in np.linspace(Y0, Y1, 9) for x in (X0, X1))).stdout.split('\n')
    cll = np.array([[float(v) for v in l.split()[:2]] for l in corners if l.strip()])
    assert cll[:, 0].min() > lon[0] + 0.2 and cll[:, 0].max() < lon[-1] - 0.2 and cll[:, 1].min() > lat[0] + 0.2 and cll[:, 1].max() < lat[-1] - 0.2, 'the box does not cover the map frame'
    run([tool('gdalwarp'), '-q', '-s_srs', 'EPSG:4326', '-t_srs', PROJ, '-te', repr(X0), repr(Y0), repr(X1), repr(Y1), '-tr', repr(CELL), repr(CELL), '-r', 'near', '-et', '0', '-ot', 'Byte', '-of', 'ENVI',
         str(td / 'tid.bin'), str(td / 'grid.bin')])
    code = np.fromfile(td / 'grid.bin', np.uint8).reshape(NY, NX).copy()                            # row 0 = north
    px, py = (float(v) for v in run([tool('gdaltransform'), '-s_srs', LL, '-t_srs', PROJ], input=f'{PIERS[0]} {PIERS[1]}\n').stdout.split()[:2])
assert set(int(v) for v in np.unique(code)) <= set(present)

# ---------------------------------------------------------------- dry land below sea level that GEBCO codes like sea
ne_land = z['depth_class'] == 0                                                                    # Natural Earth's land on this grid (Day 15)
row_, start_, end_, root_ = components(code != 0)
size_ = np.bincount(root_, weights=(end_ - start_).astype(float), minlength=len(root_)); roots_ = np.flatnonzero(size_ > 0); order_ = roots_[np.argsort(-size_[roots_])]
inland = np.zeros(code.shape, bool); dropped, kept_apart = [], []
for k in order_[1:]:                                                                               # every group except the open sea
    m = root_ == k; rr = np.repeat(row_[m], end_[m] - start_[m]); cc = np.concatenate([np.arange(a, b) for a, b in zip(start_[m], end_[m])])
    share = float(ne_land[rr, cc].mean()); mx, my = X0 + (float(cc.mean()) + 0.5) * CELL, Y1 - (float(rr.mean()) + 0.5) * CELL
    rec = {'cells': int(len(rr)), 'km2': round(len(rr) * CELL * CELL / 1e6, 1), 'natural_earth_land_share_pct': round(100 * share, 1), 'x_m': round(mx, 1), 'y_m': round(my, 1),
           'codes': {int(c): int(n) for c, n in zip(*np.unique(code[rr, cc], return_counts=True))}}
    if share >= 0.9:
        inland[rr, cc] = True; dropped.append(rec)
    else:
        kept_apart.append(rec)
ll_ = run([tool('gdaltransform'), '-s_srs', PROJ, '-t_srs', LL], input=''.join(f"{r['x_m']!r} {r['y_m']!r}\n" for r in dropped + kept_apart)).stdout.split('\n')
for r, l in zip(dropped + kept_apart, [l for l in ll_ if l.strip()]):
    r['lon_lat_of_the_middle'] = [round(float(v), 2) for v in l.split()[:2]]
inland_log = {'rule': 'not joined to the open sea (8-connected) and at least 90% of its cells are land in Natural Earth', 'open_sea_km2_before': round(float(size_[order_[0]]) * CELL * CELL / 1e6, 1),
              'reclassified_as_land': {'groups': len(dropped), 'km2': round(float(inland.sum()) * CELL * CELL / 1e6, 1), 'largest': sorted(dropped, key=lambda r: -r['km2'])[:8]},
              'kept_as_sea_though_not_joined': {'groups': len(kept_apart), 'km2': round(sum(r['km2'] for r in kept_apart), 1), 'largest': sorted(kept_apart, key=lambda r: -r['km2'])[:4]}}
code[inland] = 0

# ---------------------------------------------------------------- names of the sea: each typed point must lie inside the Natural Earth marine area of that name
pts = {}
for name, (nlon, nlat) in NAMES.items():                                                           # (not lon, lat: those are the box's coordinate arrays)
    out = run([tool('ogrinfo'), '-ro', '-so', '-al', f'/vsizip/{MARINE[0]}/ne_10m_geography_marine_polys.shp', '-where', f"name = '{name}'", '-spat', repr(nlon - 1e-6), repr(nlat - 1e-6), repr(nlon + 1e-6), repr(nlat + 1e-6)]).stdout
    assert int(re.search(r'Feature Count: (\d+)', out)[1]) == 1, f'the point typed for {name} is not inside the Natural Earth area of that name'
    x, y = (float(v) for v in run([tool('gdaltransform'), '-s_srs', LL, '-t_srs', PROJ], input=f'{nlon} {nlat}\n').stdout.split()[:2])
    assert X0 < x < X1 and Y0 < y < Y1 and code[int((Y1 - y) // CELL), int((x - X0) // CELL)] != 0, f'{name}: the point is outside the frame or over land'
    pts[name] = (x, y)

km2 = CELL * CELL / 1e6
sea = code != 0; n_sea = int(sea.sum())
by_code = {str(c): {'meaning': meaning[c], 'km2': round(float((code == c).sum()) * km2, 1), 'share_of_sea_pct': round(100 * float((code == c).sum()) / n_sea, 3) if c else None} for c in present}
cls = {'measured (codes 10 to 17)': np.isin(code, MEASURED), 'between soundings, in a compiled grid (code 44)': np.isin(code, BETWEEN), 'NULL: no measurement; estimated from satellite gravity (code 40)': np.isin(code, NULL)}
xs = X0 + (np.arange(NX) + 0.5) * CELL; ys = Y1 - (np.arange(NY) + 0.5) * CELL
near = (np.hypot(xs[None, :] - px, ys[:, None] - py) <= 50000.0) & sea
day15_land = z['depth_class'] == 0
log = {'inputs_sha256': {BOX[0].name: BOX[1], DAS[0].name: DAS[1], '15_inside_out/Sea_Floor_Package/data/grid.npz': DAY15[1], MARINE[0].name: MARINE[1]},
       'source': {'title': re.search(r'String title "(.*?)";', das)[1], 'date_created': re.search(r'String date_created "(.*?)";', das)[1], 'licence_as_written_in_the_file': licence,
                  'box_rows_from_90S': [20280, 25799], 'box_columns_from_180W': [52080, 58079], 'lat_range_of_cell_centres': [round(float(lat[0]), 6), round(float(lat[-1]), 6)],
                  'lon_range_of_cell_centres': [round(float(lon[0]), 6), round(float(lon[-1]), 6)], 'cell_degrees': STEP},
       'codes_defined_by_gebco': {str(c): meaning[c] for c in sorted(meaning)}, 'codes_in_the_box': present,
       'projection': PROJ, 'grid': {'x_m': [X0, X1], 'y_m': [Y0, Y1], 'cell_m': CELL, 'size': [NX, NY]},
       'window_km2': round(NX * NY * km2, 1), 'sea_km2': round(n_sea * km2, 1), 'land_km2': round(float((~sea).sum()) * km2, 1),
       'by_code': by_code, 'by_class': {k: {'km2': round(float(v.sum()) * km2, 1), 'share_of_sea_pct': round(100 * float(v.sum()) / n_sea, 2)} for k, v in cls.items()},
       'within_50_km_of_the_berbera_piers': {'sea_km2': round(float(near.sum()) * km2, 1), **{k: round(100 * float((v & near).sum()) / float(near.sum()), 2) for k, v in zip(('measured_pct', 'between_soundings_pct', 'null_pct'), cls.values())}},
       'land_against_day_15': {'km2_land_here_and_sea_on_day_15': round(float((~sea & ~day15_land).sum()) * km2, 1), 'km2_sea_here_and_land_on_day_15': round(float((sea & day15_land).sum()) * km2, 1)},
       'inland_depressions': inland_log,
       'names': {n: {'typed_lon_lat': list(NAMES[n]), 'x_m': round(x, 1), 'y_m': round(y, 1), 'inside_the_natural_earth_area_of_that_name': True} for n, (x, y) in pts.items()}}
np.savez_compressed(DATA / 'measured.npz', code=code, inland=inland, frame=np.array([X0, X1, Y0, Y1, CELL]), name_text=np.array(list(pts)), name_xy=np.array([pts[n] for n in pts], dtype=np.float64))
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('window_km2', 'sea_km2', 'land_km2', 'by_class', 'within_50_km_of_the_berbera_piers', 'land_against_day_15', 'inland_depressions', 'names')}, indent=1))
