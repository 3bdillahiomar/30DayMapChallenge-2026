"""#30DayMapChallenge 2026 | Day 18: NULL | The sea floor nobody has measured (world version): count GEBCO_2026's whole Type Identifier grid by source type, tell the sea from the cells outside the ocean (the bed under the Antarctic ice sheet, lakes and basins), and project it with an equal-area ocean map. No network.   python -I prepare_world.py

Reads (SHA-256 and size asserted)
  downloads/gebco_2026_tid/gebco_2026_tid.nc       the whole Type Identifier (TID) grid: 86,400 x 43,200 cells of 15 arc seconds (about 460 m), one signed byte each, rows from 90 S to 90 N, columns from 180 W to 180 E (classic netCDF, read in place with numpy; the header is parsed here)
  downloads/natural_earth/ocean/ne_10m_ocean.zip   the world ocean with its marginal seas as one polygon (the Caspian Sea is not in it); downloads/natural_earth/land/ne_10m_land.zip (land, a check only)
What the TID codes mean (from the grid's own attribute list, downloads/gebco_2026_tid_das/): 0 land; 10 single-beam echo-sounder; 11 multibeam echo-sounder; 12 seismic; 13 isolated sounding; 14 sounding from an electronic chart; 15 lidar; 16 optical; 17 a combination of these direct methods;
40 predicted from satellite gravity; 41 computer interpolation; 42 and 43 contours from charts; 44 constrained by soundings within a compiled grid (interpolated between them, guided by gravity); 45 to 48 other indirect methods; 70 to 72 pre-generated grid, unknown, steering points.
Here a cell is MEASURED if its code is 10 to 17 (the direct methods). Everything else that is sea is NULL for this map: its depth in GEBCO's grid is predicted or interpolated, not measured. Seven classes: 0 land, 1 single-beam, 2 multibeam, 3 other direct (12 to 17), 4 code 44, 5 code 40, 6 other indirect.
Steps:
  1. the cells are counted in blocks of 12 x 12 cells (0.05 degree) for each class, and by latitude row and code (all cells, and the cells of blocks that touch the Natural Earth ocean polygon); a block "touches the ocean" if the polygon touches it (gdal_rasterize -at at 0.05 degree).
     The Caspian Sea is inside the polygon (the polygon is the complement of the land) but is a lake: a box around it (36 to 48 N, 46 to 55.5 E) is taken out of the mask. Cells that GEBCO does not code as land (any code but 0) but that lie in blocks the mask does not cover are counted apart and not drawn as sea:
     the bed under the Antarctic ice sheet (south of 60 S; the floating ice shelves are inside the polygon), the Caspian box, and other lakes and basins below sea level (the Great Lakes, Lake Baikal, the Qattara Depression, the Dead Sea, Lake Eyre, ...). Their areas are counted exactly in the strip loop.
  2. exact cell areas on a sphere of 6,371 km: R^2 x (2 pi / 86,400) x (sin(lat2) - sin(lat1)); shares are area-weighted (the shares by cell count are written too).
  3. the five block layers (single-beam, multibeam, other direct, code 44, sea in the ocean) are projected from the 0.05 degree grid to the ocean-interrupted Goode homolosine (PROJ igh_o, equal-area on a sphere of radius 6,378.137 km) with gdalwarp -r average at 5,859 m per pixel, with exact transformation of every pixel (-et 0) and a sampled
     source window (SAMPLE_GRID=YES, SAMPLE_STEPS=100): with the default approximation gdalwarp left holes in the Arabian Sea and elsewhere. The inverse of igh_o also extrapolates beyond the edge of some lobes (in the south, 90 to 100 E), so a pixel belongs to the map only if its centre comes back to itself after the inverse and the forward projection (gdaltransform).
Writes data/blocks.npz, data/rows_by_code.npz, data/warped.npz, data/world_by_code.csv, data/latitude_bands.csv, data/world_log.json.
Tools: gdal_rasterize, gdal_translate, gdalwarp, gdaltransform from the GDAL command-line tools on PATH; numpy.
"""
import csv, hashlib, json, math, shutil, struct, subprocess, tempfile, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
NC = DL / 'gebco_2026_tid' / 'gebco_2026_tid.nc'
OCEAN, LAND = DL / 'natural_earth' / 'ocean' / 'ne_10m_ocean.zip', DL / 'natural_earth' / 'land' / 'ne_10m_land.zip'
NC_SIZE = 3733523740
SHA = {OCEAN: 'db626fcd5d50b096b156c78a2cc95011b39f32a61b4e47d147e3f7a77b8b2719', LAND: 'e547d749445eaa0964aba76738090ec88f5e63c4585122170f98c67a7ea922dc'}
NC_SHA = '1a7f083ca2e7520720247aa3c5afa37a6407cb011bacb8c4cfebc4abdd9af9a4'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sha_big(p, block=1 << 24):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        while True:
            b = fh.read(block)
            if not b: break
            h.update(b)
    return h.hexdigest()
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
TOOL = {t: shutil.which(t, path=PATH) for t in ('gdal_rasterize', 'gdal_translate', 'gdalwarp', 'gdaltransform')}; assert all(TOOL.values()), TOOL
ENV = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}
R_KM = 6371.0
NY, NX, BLK = 43200, 86400, 12                                                  # cells, and cells per block side (0.05 degree)
BY, BX = NY // BLK, NX // BLK                                                   # 3600 x 7200 blocks
STRIP = 240                                                                     # rows per strip (1 degree)
IGH = '+proj=igh_o +lon_0=0 +x_0=0 +y_0=0 +ellps=WGS84 +units=m +no_defs'
OUT_W = 6840                                                                    # width of the projected raster in pixels


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, env=ENV, **kw); assert r.returncode == 0, (cmd[:3], r.stderr[-500:]); return r.stdout


def gt(inverse, a, b):
    """gdaltransform of many points (lon, lat) <-> (x, y) of igh_o; NaN where the transformation fails."""
    out = run([TOOL['gdaltransform']] + (['-i'] if inverse else []) + ['-s_srs', 'EPSG:4326', '-t_srs', IGH], input=''.join(f'{p!r} {q!r}\n' for p, q in zip(a.tolist(), b.tolist()))).splitlines(); assert len(out) == len(a), (len(out), len(a))
    res = np.full((len(a), 2), np.nan)
    for i, l in enumerate(out):
        if not l.startswith('transformation'): v = l.split(); res[i] = (float(v[0]), float(v[1]))
    return res


def parse_header(path):
    """The header of a classic netCDF file (CDF-1): dimensions, variables with type, size and the byte where their data begin."""
    b = open(path, 'rb').read(20000); assert b[:4] == b'CDF\x01'
    pos = [4]
    def u32():
        v = struct.unpack('>I', b[pos[0]:pos[0] + 4])[0]; pos[0] += 4; return v
    def name():
        n = u32(); s = b[pos[0]:pos[0] + n].decode('utf-8', 'replace'); pos[0] += (n + 3) & ~3; return s
    sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 4, 6: 8}
    def attrs():
        tag, n = u32(), u32()
        for _ in range(n if tag else 0):
            name(); t = u32(); cnt = u32(); pos[0] += (cnt * sizes[t] + 3) & ~3
    u32(); dims = []                                                              # numrecs
    tag, n = u32(), u32()
    for _ in range(n): dims.append((name(), u32()))
    attrs(); tag, n = u32(), u32(); out = {}
    for _ in range(n):
        nm = name(); nd = u32(); ids = [u32() for _ in range(nd)]; attrs(); t = u32(); vsize = u32(); begin = u32(); out[nm] = {'dims': [dims[i][0] for i in ids], 'type': t, 'vsize': vsize, 'begin': begin}
    return dict(dims), out


# ---- the files
assert NC.stat().st_size == NC_SIZE, NC.stat().st_size
nc_sha = sha_big(NC)
assert nc_sha == NC_SHA, 'the TID file is not the one this package was built from'
for p, h in SHA.items(): assert sha(p) == h, p.name
dims, var = parse_header(NC)
assert dims == {'lon': NX, 'lat': NY} and var['tid']['type'] == 1 and var['tid']['dims'] == ['lat', 'lon'] and var['tid']['vsize'] == NY * NX and var['lat']['type'] == 6, (dims, var)
lat = np.fromfile(NC, dtype='>f8', count=NY, offset=var['lat']['begin']); lon = np.fromfile(NC, dtype='>f8', count=NX, offset=var['lon']['begin'])
assert abs(lat[0] - (-90 + 0.5 / 240)) < 1e-9 and abs(lat[-1] - (90 - 0.5 / 240)) < 1e-9 and abs(lon[0] - (-180 + 0.5 / 240)) < 1e-9 and abs(lon[-1] - (180 - 0.5 / 240)) < 1e-9 and np.all(np.diff(lat) > 0), 'rows must run from 90 S to 90 N'
mm = np.memmap(NC, dtype=np.int8, mode='r', offset=var['tid']['begin'], shape=(NY, NX))

# ---- the ocean mask at 0.05 degree (blocks), north up from the rasterizer, then turned to south up like the grid
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    for name, src, layer in (('ocean', OCEAN, 'ne_10m_ocean'), ('land', LAND, 'ne_10m_land')):
        run([TOOL['gdal_rasterize'], '-q', '-burn', '1', '-at', '-ot', 'Byte', '-init', '0', '-te', '-180', '-90', '180', '90', '-ts', BX, BY, '-l', layer, '-of', 'GTiff', f'/vsizip/{src}', td / f'{name}.tif'])
        run([TOOL['gdal_translate'], '-q', '-of', 'ENVI', td / f'{name}.tif', td / f'{name}.bin'])
    ocean_mask = np.fromfile(td / 'ocean.bin', dtype=np.uint8).reshape(BY, BX)[::-1].astype(bool); land_touch = np.fromfile(td / 'land.bin', dtype=np.uint8).reshape(BY, BX)[::-1].astype(bool)
CASPIAN = (36.0, 48.0, 46.0, 55.5)                                              # south, north, west, east: the Caspian Sea is inside Natural Earth's ocean polygon (the polygon is the complement of the land) but it is a lake; its blocks are taken out of the mask
ocean_mask[int((CASPIAN[0] + 90) / 0.05):int((CASPIAN[1] + 90) / 0.05), int((CASPIAN[2] + 180) / 0.05):int((CASPIAN[3] + 180) / 0.05)] = False

# ---- classes
KNOWN = [0] + list(range(10, 18)) + list(range(40, 49)) + [70, 71, 72]
LUT = np.full(256, 255, np.uint8); LUT[0] = 0; LUT[10] = 1; LUT[11] = 2; LUT[12:18] = 3; LUT[44] = 4; LUT[40] = 5
for c in (41, 42, 43, 45, 46, 47, 48, 70, 71, 72): LUT[c] = 6
CLASS = ['land', 'single-beam', 'multibeam', 'other direct (12 to 17)', 'between soundings (44)', 'predicted from gravity (40)', 'other indirect (41 to 43, 45 to 48, 70 to 72)']
blocks = np.zeros((7, BY, BX), np.uint8); rows_all = np.zeros((NY, 256), np.uint32); rows_ocean = np.zeros((NY, 256), np.uint32); t0 = time.time()
out_rows = np.zeros((NY, 4), np.int64)                                          # per row: sea-coded cells outside the mask, the same inside the Caspian box, measured (10 to 17) outside the mask, the same inside the box
CJ0, CJ1 = int(round((CASPIAN[2] + 180) * 240)), int(round((CASPIAN[3] + 180) * 240)); CR0, CR1 = int(round((CASPIAN[0] + 90) * 240)), int(round((CASPIAN[1] + 90) * 240))
for s in range(NY // STRIP):
    strip = np.asarray(mm[s * STRIP:(s + 1) * STRIP]).view(np.uint8); cls = LUT[strip]; assert not (cls == 255).any(), 'a code that the grid does not list'
    b0 = s * (STRIP // BLK)
    for k in range(1, 7): blocks[k, b0:b0 + STRIP // BLK] = (cls == k).reshape(STRIP // BLK, BLK, BX, BLK).sum(axis=(1, 3))
    ri = np.arange(STRIP, dtype=np.int32)[:, None] * 256
    rows_all[s * STRIP:(s + 1) * STRIP] = np.bincount((ri + strip.astype(np.int32)).ravel(), minlength=STRIP * 256).reshape(STRIP, 256)
    omc = np.repeat(np.repeat(ocean_mask[b0:b0 + STRIP // BLK], BLK, axis=0), BLK, axis=1); so = np.where(omc, strip, 255).astype(np.uint8)
    rows_ocean[s * STRIP:(s + 1) * STRIP] = np.bincount((ri + so.astype(np.int32)).ravel(), minlength=STRIP * 256).reshape(STRIP, 256)
    sea_out = (strip != 0) & ~omc; meas_out = sea_out & (strip >= 10) & (strip <= 17); rs = slice(s * STRIP, (s + 1) * STRIP)
    out_rows[rs, 0] = sea_out.sum(axis=1); out_rows[rs, 2] = meas_out.sum(axis=1); out_rows[rs, 1] = sea_out[:, CJ0:CJ1].sum(axis=1) * ((np.arange(rs.start, rs.stop) >= CR0) & (np.arange(rs.start, rs.stop) < CR1)); out_rows[rs, 3] = meas_out[:, CJ0:CJ1].sum(axis=1) * ((np.arange(rs.start, rs.stop) >= CR0) & (np.arange(rs.start, rs.stop) < CR1))
    if s % 30 == 0: print(f'strip {s}/{NY // STRIP}, {time.time() - t0:.0f} s', flush=True)
assert rows_all[:, 255].sum() == 0 and rows_ocean[:, 255].sum() == rows_all.sum() - rows_ocean[:, :255].sum()
blocks[0] = BLK * BLK - blocks[1:].sum(axis=0)                                  # land cells in each block
present = [c for c in range(256) if rows_all[:, c].sum() > 0]; assert set(present) <= set(KNOWN), sorted(set(present) - set(KNOWN))
sea_ocean = np.where(ocean_mask, blocks[1:].sum(axis=0), 0).astype(np.uint8)    # sea cells in blocks that touch the ocean
np.savez_compressed(DATA / 'blocks.npz', single=blocks[1], multi=blocks[2], other_direct=blocks[3], c44=blocks[4], c40=blocks[5], other_indirect=blocks[6], land=blocks[0], sea_ocean=sea_ocean, ocean_mask=ocean_mask, land_touch=land_touch)
np.savez_compressed(DATA / 'rows_by_code.npz', codes=np.array(present), rows_all=rows_all[:, present], rows_ocean=rows_ocean[:, present])

# ---- areas (km2 of one cell in each row, exact on the sphere), totals, shares
lat_edges = np.radians(-90 + np.arange(NY + 1) / 240.0); cell_km2 = R_KM ** 2 * (2 * math.pi / NX) * (np.sin(lat_edges[1:]) - np.sin(lat_edges[:-1])); total_area = float(cell_km2.sum() * NX)
assert abs(total_area / (4 * math.pi * R_KM ** 2) - 1) < 1e-12
ra, ro = rows_all[:, present].astype(np.float64), rows_ocean[:, present].astype(np.float64); pc = {c: i for i, c in enumerate(present)}
area_all = (ra * cell_km2[:, None]).sum(axis=0); area_ocean = (ro * cell_km2[:, None]).sum(axis=0); n_all, n_ocean = ra.sum(axis=0), ro.sum(axis=0)
sea_codes = [c for c in present if c != 0]; direct = [c for c in sea_codes if 10 <= c <= 17]
sea_area_all = float(sum(area_all[pc[c]] for c in sea_codes)); sea_area = float(sum(area_ocean[pc[c]] for c in sea_codes)); meas_area = float(sum(area_ocean[pc[c]] for c in direct)); outside_area = sea_area_all - sea_area
meas_outside = float(sum(area_all[pc[c]] for c in direct)) - meas_area
A_ROWS = 7200                                                                    # rows south of 60 S (the Antarctic ice sheet and the sea around it)
so_all, so_cas, mo_all, mo_cas = (float((out_rows[:, k] * cell_km2).sum()) for k in range(4)); so_ant, mo_ant = float((out_rows[:A_ROWS, 0] * cell_km2[:A_ROWS]).sum()), float((out_rows[:A_ROWS, 2] * cell_km2[:A_ROWS]).sum())
assert abs(so_all / outside_area - 1) < 1e-12 and abs(mo_all / meas_outside - 1) < 1e-9, (so_all, outside_area, mo_all, meas_outside)    # the same area counted by another route
sea_n = float(sum(n_ocean[pc[c]] for c in sea_codes)); meas_n = float(sum(n_ocean[pc[c]] for c in direct))
# the same shares with the zones of the WGS 84 ellipsoid (exact, by authalic latitude), as a check on the sphere of 6,371 km
A_W, F_W = 6378.137, 1 / 298.257223563; E2 = F_W * (2 - F_W); E_ = math.sqrt(E2)
def q_(phi): s_ = np.sin(phi); return (1 - E2) * (s_ / (1 - E2 * s_ * s_) - (1 / (2 * E_)) * np.log((1 - E_ * s_) / (1 + E_ * s_)))
q_e = q_(lat_edges); q_p = float(q_(np.array([math.pi / 2]))[0]); A_ELL = 2 * math.pi * A_W ** 2 * (1 + (1 - E2) / E_ * math.atanh(E_)); R_AUTH = math.sqrt(A_ELL / (4 * math.pi))
cell_ell = 2 * math.pi * R_AUTH ** 2 * (q_e[1:] - q_e[:-1]) / q_p / NX; assert abs(cell_ell.sum() * NX / A_ELL - 1) < 1e-9
sea_ell = float((ro[:, [pc[c] for c in sea_codes]].sum(axis=1) * cell_ell).sum()); meas_ell = float((ro[:, [pc[c] for c in direct]].sum(axis=1) * cell_ell).sum())
with open(DATA / 'world_by_code.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['code', 'class', 'cells_in_ocean_blocks', 'area_km2_in_ocean_blocks', 'share_of_sea_floor_pct_by_area', 'cells_all', 'area_km2_all'])
    names = {0: 'land', 10: 'single-beam', 11: 'multibeam', 12: 'seismic', 13: 'isolated sounding', 14: 'sounding from an electronic chart', 15: 'lidar', 16: 'optical', 17: 'combination of direct methods', 40: 'predicted from satellite gravity', 41: 'computer interpolation',
             42: 'contours from charts', 43: 'contours from electronic charts', 44: 'constrained by soundings within a compiled grid', 45: 'other indirect 45', 46: 'other indirect 46', 47: 'other indirect 47', 48: 'other indirect 48', 70: 'pre-generated grid', 71: 'unknown', 72: 'steering points'}
    for c in present: w.writerow([c, names[c], int(n_ocean[pc[c]]), round(float(area_ocean[pc[c]]), 1), '' if c == 0 else round(100 * float(area_ocean[pc[c]]) / sea_area, 4), int(n_all[pc[c]]), round(float(area_all[pc[c]]), 1)])
bands = []                                                                       # 5 degree latitude bands of the sea floor in the ocean
for lo in range(-90, 90, 5):
    r0, r1 = (lo + 90) * 240, (lo + 95) * 240; a_sea = float((ro[r0:r1][:, [pc[c] for c in sea_codes]].sum(axis=1) * cell_km2[r0:r1]).sum()); a_m = float((ro[r0:r1][:, [pc[c] for c in direct]].sum(axis=1) * cell_km2[r0:r1]).sum())
    bands.append((lo, lo + 5, a_sea, a_m, 100 * a_m / a_sea if a_sea > 0 else None))
with open(DATA / 'latitude_bands.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['south', 'north', 'sea_floor_km2', 'measured_km2', 'measured_pct']); [w.writerow([a, b, round(c, 1), round(d, 1), '' if e is None else round(e, 3)]) for a, b, c, d, e in bands]

# ---- the projection: five block layers to the ocean-interrupted Goode homolosine
pts = np.array([(x, y) for y in np.arange(-90, 90.01, 0.25) for x in (-180, 180)] + [(x, y) for x in np.arange(-180, 180.01, 0.25) for y in (-90, 90)] + [(x, y) for x in np.arange(-180, 180.01, 0.5) for y in np.arange(-90, 90.01, 0.5)])
out = run([TOOL['gdaltransform'], '-s_srs', 'EPSG:4326', '-t_srs', IGH], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts)).strip().splitlines()
xy = np.array([[float(v) for v in l.split()[:2]] for l in out]); assert len(xy) == len(pts)
XMIN, XMAX, YMIN, YMAX = float(xy[:, 0].min()), float(xy[:, 0].max()), float(xy[:, 1].min()), float(xy[:, 1].max())
PX = (XMAX - XMIN) / OUT_W; OUT_H = int(math.ceil((YMAX - YMIN) / PX)); YMAX_E = YMIN + OUT_H * PX
layers = [blocks[1], blocks[2], blocks[3], blocks[4], sea_ocean]; LAYERS = ['single', 'multi', 'other_direct', 'c44', 'sea_ocean']
with tempfile.TemporaryDirectory() as td:
    td = Path(td); (td / 'in.bin').write_bytes(b''.join(np.ascontiguousarray(l[::-1]).tobytes() for l in layers))
    (td / 'in.hdr').write_text(f'ENVI\nsamples = {BX}\nlines = {BY}\nbands = {len(layers)}\nheader offset = 0\nfile type = ENVI Standard\ndata type = 1\ninterleave = bsq\nbyte order = 0\n', encoding='utf-8')
    run([TOOL['gdal_translate'], '-q', '-of', 'GTiff', '-a_srs', 'EPSG:4326', '-a_ullr', '-180', '90', '180', '-90', td / 'in.bin', td / 'in.tif'])
    run([TOOL['gdalwarp'], '-q', '-overwrite', '-s_srs', 'EPSG:4326', '-t_srs', IGH, '-te', repr(XMIN), repr(YMIN), repr(XMAX), repr(YMAX_E), '-ts', OUT_W, OUT_H, '-r', 'average', '-ot', 'Float32', '-dstalpha', '-et', '0', '-wo', 'SAMPLE_GRID=YES', '-wo', 'SAMPLE_STEPS=100', '-of', 'ENVI', td / 'in.tif', td / 'out.bin'])
    wp = np.fromfile(td / 'out.bin', dtype=np.float32).reshape(len(layers) + 1, OUT_H, OUT_W)
alpha_warp = wp[len(layers)] > 0
dom = np.zeros((OUT_H, OUT_W), bool); t1 = time.time()                           # the projection's own domain: the inverse of igh_o extrapolates a little beyond the edge of some lobes (in the south, 90 to 100 E), so a pixel there gets a place on the sphere that the forward projection puts elsewhere;
for r0 in range(0, OUT_H, 100):                                                  # a pixel belongs to the domain only if its centre comes back to itself after the inverse and the forward projection
    R_, C_ = np.meshgrid(np.arange(r0, min(r0 + 100, OUT_H)), np.arange(OUT_W), indexing='ij'); sel = alpha_warp[R_, C_]; R_, C_ = R_[sel], C_[sel]
    x_ = XMIN + (C_ + 0.5) * PX; y_ = YMAX_E - (R_ + 0.5) * PX; ll = gt(True, x_, y_); good = np.isfinite(ll[:, 0]); back = gt(False, ll[good, 0], ll[good, 1])
    d_ = np.full(len(x_), np.inf); d_[good] = np.hypot(back[:, 0] - x_[good], back[:, 1] - y_[good]); dom[R_[d_ < 0.5 * PX], C_[d_ < 0.5 * PX]] = True
print(f'domain test: {int(alpha_warp.sum()):,} pixels with a warp, {int(dom.sum()):,} in the domain, {int((alpha_warp & ~dom).sum()):,} removed ({time.time() - t1:.0f} s)', flush=True)
alpha = dom.astype(np.uint8); warped = {k: np.where(dom, np.round(wp[i] * 100), 0).astype(np.uint16) for i, k in enumerate(LAYERS)}
OCEAN_LABELS = (('NORTH PACIFIC', -152, 32), ('SOUTH PACIFIC', -125, -30), ('NORTH ATLANTIC', -42, 33), ('SOUTH ATLANTIC', -18, -26), ('INDIAN OCEAN', 70, -24), ('SOUTHERN OCEAN', 40, -63))        # where the names of the oceans are written (lon, lat)
lab = run([TOOL['gdaltransform'], '-s_srs', 'EPSG:4326', '-t_srs', IGH], input=''.join(f'{float(a)!r} {float(b)!r}\n' for _, a, b in OCEAN_LABELS)).strip().splitlines(); label_xy = np.array([[float(v) for v in l.split()[:2]] for l in lab])
np.savez_compressed(DATA / 'warped.npz', **warped, alpha=alpha, extent=np.array([XMIN, XMAX, YMIN, YMAX_E, PX]), label_names=np.array([n for n, _, _ in OCEAN_LABELS]), label_xy=label_xy)
px_km2 = (PX / 1000.0) ** 2; warped_sea_area = float((warped['sea_ocean'].astype(np.float64) / 100.0).sum() / (BLK * BLK) * px_km2)                  # the layer is a count of sea cells per 144; a pixel is px_km2 of the (equal-area) map

# ---- the log
log = {'nc_file': {'bytes': NC_SIZE, 'sha256': nc_sha, 'header': var, 'dims': dims}, 'ocean_mask': {'blocks': int(ocean_mask.sum()), 'land_touch_blocks': int(land_touch.sum())},
       'sphere_radius_km': R_KM, 'total_area_km2': total_area, 'cells_total': NY * NX, 'codes_present': present, 'classes': CLASS,
       'sea_floor_cells_in_ocean': sea_n, 'sea_floor_area_km2': sea_area, 'measured_area_km2': meas_area, 'measured_share_pct_by_area': 100 * meas_area / sea_area, 'measured_share_pct_by_cells': 100 * meas_n / sea_n,
       'null_area_km2': sea_area - meas_area, 'null_share_pct_by_area': 100 * (1 - meas_area / sea_area),
       'share_of_sea_floor_pct_by_area': {CLASS[k]: 100 * float(sum(area_ocean[pc[c]] for c in sea_codes if int(LUT[c]) == k)) / sea_area for k in range(1, 7)},
       'ellipsoid_check': {'ellipsoid_area_km2': A_ELL, 'authalic_radius_km': R_AUTH, 'sea_floor_area_km2': sea_ell, 'measured_area_km2': meas_ell, 'measured_share_pct_by_area': 100 * meas_ell / sea_ell, 'difference_from_the_sphere_in_share_points': 100 * meas_ell / sea_ell - 100 * meas_area / sea_area},
       'outside_the_ocean': {'sea_coded_area_km2': outside_area, 'share_of_all_sea_coded_area_pct': 100 * outside_area / sea_area_all, 'measured_area_km2': meas_outside,
                             'south_of_60S_km2': so_ant, 'caspian_box_km2': so_cas, 'other_lakes_and_basins_km2': so_all - so_ant - so_cas, 'other_share_of_all_sea_coded_area_pct': 100 * (so_all - so_ant - so_cas) / sea_area_all,
                             'measured_south_of_60S_km2': mo_ant, 'measured_caspian_box_km2': mo_cas, 'measured_other_km2': mo_all - mo_ant - mo_cas},
       'measured_area_by_type_km2': {names[c]: float(area_ocean[pc[c]]) for c in direct}, 'projection': {'proj': IGH, 'extent_m': [XMIN, XMAX, YMIN, YMAX_E], 'pixel_m': PX, 'size': [OUT_W, OUT_H], 'resampling': 'average', 'warped_sea_area_km2': warped_sea_area, 'domain_pixels': int(dom.sum()), 'removed_by_the_domain_test_pixels': int((alpha_warp & ~dom).sum()), 'domain_area_km2': float(dom.sum() * px_km2), 'sphere_radius_of_igh_o_km': 6378.137},
       'latitude_bands_extremes': {'most_measured': max((b for b in bands if b[4] is not None), key=lambda b: b[4])[:2] + (max(b[4] for b in bands if b[4] is not None),), 'least_measured': min((b for b in bands if b[4] is not None and b[2] > 1e6), key=lambda b: b[4])[:2] + (min(b[4] for b in bands if b[4] is not None and b[2] > 1e6),)}}
(DATA / 'world_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('sea_floor_area_km2', 'measured_area_km2', 'measured_share_pct_by_area', 'measured_share_pct_by_cells', 'null_share_pct_by_area', 'share_of_sea_floor_pct_by_area', 'outside_the_ocean', 'latitude_bands_extremes')}, indent=1, default=str))
print('projection', log['projection'])
