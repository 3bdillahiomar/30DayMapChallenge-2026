"""#30DayMapChallenge 2026 | Day 18: NULL | The sea floor nobody has measured (world version): check the tables by other routes. Needs the network (CEDA) and local GDAL and PROJ tools.   python -I validate_world.py

Run after prepare_world.py. Each check uses a method that prepare_world.py does not use, or other input.
 1. file        the local copy of the 3.7 GB grid equals the server's: the size equals the server's Content-Length and 40 pieces of 64 KB (the header and 39 random places, seed 18) asked for again by range request are byte-identical.
 2. placement   48 windows of 6 x 6 cells (16 on measured cells, 16 on sea cells that are not measured, 16 at random, seed 18) asked for again from CEDA's OPeNDAP service (a different route and format) have the same codes as the local file at the same row and column, and the latitudes and
                longitudes the service gives are those of the cell centres, -90 + (i + 0.5)/240 and -180 + (j + 0.5)/240.
 3. codes       every code in the grid is one the grid's own attribute list gives (flag_values) and describes in its comment; code 127 (the fill value) does not occur.
 4. blocks      600 blocks (300 random, 300 with measured cells) are counted again from the raw grid, class by class, with another routine; and the cell counts of 12 whole strips of 240 rows equal the row table's, code by code.
 5. areas       the area of a cell in 60 rows is integrated numerically (Simpson, 200 steps) and equals the exact formula within 1e-9; the sphere adds up to 4 pi R^2; the sea floor (cells in the ocean) is within 3 per cent of the ocean's area (361 million km2) and the land (code 0) plus the non-land cells outside the ocean
                is within 3 per cent of the land's area (149 million km2): the CIA World Factbook gives 148.94 million km2 of land and 361.13 million km2 of water for the Earth; the same shares are counted again with the zones of the WGS 84 ellipsoid, the area of a cell integrated numerically (Simpson, 20 steps, all 43,200 rows) from a^2 (1 - e^2) cos(lat) / (1 - e^2 sin^2(lat))^2,
                and equal the log's ellipsoid_check within 1e-9 (the closed form in prepare_world.py agrees with the integral within 1e-9 of the largest cell in every row; the difference of two values of q loses about 11 digits to cancellation, so 1e-11 is the floor, and a slip in the formula such as a factor 2 would show as 0.5), and the measured share differs from the sphere's by less than 0.01 points.
 6. ocean       the Natural Earth ocean polygon is read with ray casting (not GDAL): every one of 3,000 random points inside the polygon lies in a block the mask marks as ocean (except the Caspian Sea, which is in the polygon but is taken out of the mask: a box 36 to 48 N, 46 to 55.5 E); every point the mask marks as ocean
                that is outside the polygon lies within 0.1 degree of it; six lakes and depressions (Caspian Sea, Lake Superior, Lake Baikal, Dead Sea, Qattara Depression, Lake Eyre) and three points on the Antarctic ice sheet (West Antarctic ice sheet, Dome A, Vostok) have a sea code in the grid and lie outside the mask,
                three ice shelves (Ross, Ronne, Amery) and 8 points of the open ocean are inside it; the three parts of the sea-coded area outside the mask (south of 60 S, the Caspian box, the rest) are added up again from the 0.05 degree blocks and equal the log's within 1e-4; the part south of 60 S is between 11 and 13.5 million km2
                (the grounded Antarctic ice sheet is about 12 million km2) and the rest (other lakes and basins) is under 1 per cent of the sea-coded area.
 7. projection  PROJ's igh_o is equal-area on a sphere whose radius is the ellipsoid's semi-major axis (6,378.137 km: PROJ's Goode homolosine is spherical and ignores the flattening). (a) the areal scale factor measured by small steps (gdaltransform) against that sphere's area element is 1 within 0.003 at 300 random places;
                (b) the area of the map's domain (pixels with alpha) is within 0.2 per cent of the sphere's; (c) 200,000 fresh random pixel centres of the whole raster: a centre that comes back to itself after the inverse and the forward projection is inside the projection's domain, and the stored alpha must say the same, except for pixels on the
                edge of a lobe (under 0.15 per cent of the pixels: the perimeter of the lobes is about 25,000 pixels of 20 million; every such pixel must have both inside and outside pixels within 2 pixels of it): no holes and no strays; (d) the sea area of the projected raster in every 10 degree band of latitude that holds more than 1 million km2 of sea is within 1 per cent of the blocks' (on that sphere), and the total within 0.3 per cent;
                (e) for 3,000 random sea blocks the projected raster, read at the pixel that gdaltransform gives for the block centre, agrees on "more sea than land" for at least 96 per cent (the rest are coastal pixels).
 8. shares      the shares are summed again with math.fsum and the log's shares are the same within 1e-9; the five latitude bands that hold the most sea add up to the log's totals; the classes add up to 100 per cent.
Writes data/validation_log.json; stops if a check fails.
"""
import csv, json, math, random, re, shutil, subprocess, tempfile, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT, OGR = (shutil.which(t, path=PATH) for t in ('gdaltransform', 'ogr2ogr')); assert GT and OGR
NC = DL / 'gebco_2026_tid' / 'gebco_2026_tid.nc'
URL = 'https://dap.ceda.ac.uk/thredds/fileServer/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc'
DAP = 'https://dap.ceda.ac.uk/thredds/dodsC/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc.ascii'
L = json.loads((DATA / 'world_log.json').read_text(encoding='utf-8')); NY, NX, BLK = 43200, 86400, 12; BY, BX = NY // BLK, NX // BLK
BEGIN = L['nc_file']['header']['tid']['begin']; mm = np.memmap(NC, dtype=np.int8, mode='r', offset=BEGIN, shape=(NY, NX))
B = np.load(DATA / 'blocks.npz'); RC = np.load(DATA / 'rows_by_code.npz'); W = np.load(DATA / 'warped.npz'); R_KM = L['sphere_radius_km']
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
IGH = L['projection']['proj']


def get(url, headers=None, tries=5, timeout=150):
    wait = 4; h = {'User-Agent': 'personal-map-script/1.0'}; h.update(headers or {})
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r: return r.read(), r.headers
        except Exception as e:
            time.sleep(wait); wait *= 2; err = f'{type(e).__name__} {getattr(e, "code", "")}'
    raise SystemExit('could not read ' + url + ' ' + err)


# 1. the file against the server
rng = random.Random(18)
with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'personal-map-script/1.0'}, method='HEAD'), timeout=60) as r: remote = int(r.headers['Content-Length'])
offs = [0] + [rng.randrange(0, remote - 65536) for _ in range(39)]; diffs = 0
with open(NC, 'rb') as fh:
    for o in offs:
        body, _ = get(URL, {'Range': f'bytes={o}-{o + 65535}'}); fh.seek(o); diffs += int(body != fh.read(65536)); time.sleep(0.2)
log['1_file'] = {'done': True, 'local_bytes': NC.stat().st_size, 'server_bytes': remote, 'pieces_asked_again': len(offs), 'pieces_that_differ': diffs, 'equal': bool(NC.stat().st_size == remote and diffs == 0)}

# 2. placement against OPeNDAP
meas = np.argwhere((B['single'] + B['multi'] + B['other_direct']) > 20); nullb = np.argwhere((B['c40'] > 100) & B['ocean_mask']); wins = []
for br, bc in meas[rng.sample(range(len(meas)), 16)]: wins.append((int(br) * BLK + rng.randrange(0, BLK - 6), int(bc) * BLK + rng.randrange(0, BLK - 6)))
for br, bc in nullb[rng.sample(range(len(nullb)), 16)]: wins.append((int(br) * BLK + rng.randrange(0, BLK - 6), int(bc) * BLK + rng.randrange(0, BLK - 6)))
for _ in range(16): wins.append((rng.randrange(0, NY - 6), rng.randrange(0, NX - 6)))
bad_codes, bad_geo, n_cells, n_distinct = 0, 0.0, 0, set()
for i0, j0 in wins:
    body, _ = get(f'{DAP}?tid%5B{i0}:1:{i0 + 5}%5D%5B{j0}:1:{j0 + 5}%5D'); txt = body.decode('utf-8', 'replace')
    rows_ = re.findall(r'^\[(\d+)\],\s*([-\d, ]+)$', txt, flags=re.M); vals = np.array([[int(v) for v in r_[1].split(',')] for r_ in rows_]); assert vals.shape == (6, 6), (vals.shape, i0, j0)
    lat_ = [float(v) for v in re.search(r'tid\.lat\[6\]\n([^\n]+)', txt).group(1).split(',')]; lon_ = [float(v) for v in re.search(r'tid\.lon\[6\]\n([^\n]+)', txt).group(1).split(',')]
    local = np.asarray(mm[i0:i0 + 6, j0:j0 + 6]); bad_codes += int((vals != local).sum()); n_cells += 36; n_distinct |= set(int(v) for v in vals.ravel())
    bad_geo = max(bad_geo, max(abs(a - (-90 + (i0 + k + 0.5) / 240)) for k, a in enumerate(lat_)), max(abs(a - (-180 + (j0 + k + 0.5) / 240)) for k, a in enumerate(lon_))); time.sleep(0.2)
log['2_placement'] = {'done': True, 'windows': len(wins), 'cells_compared': n_cells, 'cells_that_differ': bad_codes, 'codes_seen_in_the_windows': sorted(n_distinct), 'max_position_difference_degrees': bad_geo, 'equal': bool(bad_codes == 0 and bad_geo < 1e-9 and len(n_distinct) >= 6)}

# 3. codes against the file's own list
das = (DL / 'gebco_2026_tid_das' / 'gebco_2026_tid.das').read_text(encoding='utf-8', errors='replace')
flag = [int(v) for v in re.search(r'flag_values\s+([-\d, ]+);', das).group(1).split(',')]
comment = re.search(r'String comment "(.*?)";', das, flags=re.S).group(1).replace('\\n', '\n'); listed = {int(m.group(1)) for m in re.finditer(r'^\s*(\d+)\b', comment, flags=re.M)}
present = [int(c) for c in RC['codes']]
log['3_codes'] = {'done': True, 'codes_present': present, 'flag_values_of_the_file': flag, 'codes_in_the_comment': sorted(listed), 'present_not_in_flag_values': sorted(set(present) - set(flag)), 'present_not_in_the_comment': sorted(set(present) - listed), 'cells_with_code_127': int(RC['rows_all'][:, present.index(127)].sum()) if 127 in present else 0,
                  'equal': bool(set(present) <= set(flag) and set(present) <= listed and 127 not in present)}

# 4. blocks counted again, and strips
CODES = {1: (10,), 2: (11,), 3: tuple(range(12, 18)), 4: (44,), 5: (40,), 6: (41, 42, 43, 45, 46, 47, 48, 70, 71, 72), 0: (0,)}; KEYS = {1: 'single', 2: 'multi', 3: 'other_direct', 4: 'c44', 5: 'c40', 6: 'other_indirect', 0: 'land'}
pick = [(rng.randrange(BY), rng.randrange(BX)) for _ in range(300)]; mb = np.argwhere((B['single'] + B['multi'] + B['other_direct']) > 0); pick += [tuple(int(x) for x in mb[k]) for k in rng.sample(range(len(mb)), 300)]; bad_b = 0
for br, bc in pick:
    cell = np.asarray(mm[br * BLK:(br + 1) * BLK, bc * BLK:(bc + 1) * BLK]).ravel().tolist(); cnt = {}
    for v in cell: cnt[v] = cnt.get(v, 0) + 1
    for k, cs in CODES.items(): bad_b += int(sum(cnt.get(c, 0) for c in cs) != int(B[KEYS[k]][br, bc]))
bad_s = 0; present_l = list(present)
for s in rng.sample(range(NY // 240), 12):
    strip = np.asarray(mm[s * 240:(s + 1) * 240]).view(np.uint8)
    for ci, c in enumerate(present_l): bad_s += int(np.count_nonzero(strip == c) != int(RC['rows_all'][s * 240:(s + 1) * 240, ci].sum()))
log['4_blocks'] = {'done': True, 'blocks_checked': len(pick), 'class_counts_that_differ': bad_b, 'strips_checked': 12, 'code_counts_that_differ': bad_s, 'equal': bool(bad_b == 0 and bad_s == 0)}

# 5. areas
def simpson_area(i):                                                                  # one cell of row i: R^2 dlon integral of cos(lat) dlat, Simpson with 200 steps
    a, b = math.radians(-90 + i / 240), math.radians(-90 + (i + 1) / 240); n = 200; h = (b - a) / n
    s = math.cos(a) + math.cos(b) + sum((4 if k % 2 else 2) * math.cos(a + k * h) for k in range(1, n)); return R_KM ** 2 * (2 * math.pi / NX) * s * h / 3
rows_ = sorted(rng.sample(range(NY), 60)); lat_edges = np.radians(-90 + np.arange(NY + 1) / 240.0); exact = R_KM ** 2 * (2 * math.pi / NX) * (np.sin(lat_edges[1:]) - np.sin(lat_edges[:-1]))
worst = max(abs(simpson_area(i) / exact[i] - 1) for i in rows_); total = float(exact.sum() * NX); ra = RC['rows_all'].astype(np.float64); area0 = float((ra[:, present.index(0)] * exact).sum()); area_sea_all = float(sum((ra[:, k] * exact).sum() for k, c in enumerate(present) if c != 0))
log['5_areas'] = {'done': True, 'max_relative_difference_of_a_cell_area': worst, 'sphere_area_over_4piR2': total / (4 * math.pi * R_KM ** 2), 'land_area_km2': area0, 'sea_coded_area_km2': area_sea_all, 'land_plus_sea_over_sphere': (area0 + area_sea_all) / total,
                  'ocean_area_km2': L['sea_floor_area_km2'], 'land_plus_non_land_outside_the_ocean_km2': area0 + L['outside_the_ocean']['sea_coded_area_km2'], 'reference_ocean_km2': 361.13e6, 'reference_land_km2': 148.94e6,
                  'equal': bool(worst < 1e-9 and abs(total / (4 * math.pi * R_KM ** 2) - 1) < 1e-12 and abs(L['sea_floor_area_km2'] / 361.13e6 - 1) < 0.03 and abs((area0 + L['outside_the_ocean']['sea_coded_area_km2']) / 148.94e6 - 1) < 0.03 and abs((area0 + area_sea_all) / total - 1) < 1e-12)}

# 5b. the same shares on the WGS 84 ellipsoid with another route for the cell areas: numerical integration of the area element (vectorised Simpson, 20 steps) over all rows, against the closed form (authalic latitude) of prepare_world.py
A_W, F_W = 6378.137, 1 / 298.257223563; E2_ = F_W * (2 - F_W); E_ = math.sqrt(E2_); n_s = 20; h_ = math.radians(1 / 240.0) / n_s; lat0 = np.radians(-90 + np.arange(NY) / 240.0)
def elem_(phi): return A_W ** 2 * (1 - E2_) * np.cos(phi) / (1 - E2_ * np.sin(phi) ** 2) ** 2                          # km2 per radian of latitude and radian of longitude
simp = elem_(lat0) + elem_(lat0 + n_s * h_) + sum((4 if k % 2 else 2) * elem_(lat0 + k * h_) for k in range(1, n_s)); cell_int = (2 * math.pi / NX) * simp * h_ / 3                    # km2 of one cell of each row
def q_val(phi): s_ = np.sin(phi); return (1 - E2_) * (s_ / (1 - E2_ * s_ * s_) - (1 / (2 * E_)) * np.log((1 - E_ * s_) / (1 + E_ * s_)))
Oe = L['ellipsoid_check']; qe_ = q_val(np.radians(-90 + np.arange(NY + 1) / 240.0)); qp_ = float(q_val(np.array([math.pi / 2]))[0]); cell_closed = 2 * math.pi * Oe['authalic_radius_km'] ** 2 * np.diff(qe_) / qp_ / NX
rel_row = float(np.max(np.abs(cell_int - cell_closed)) / cell_closed.max())                                                                           # relative to the largest cell: the rows at the poles lose digits in a difference of q
ro_ = RC['rows_ocean'].astype(np.float64); sea_i = [k for k, c in enumerate(present) if c != 0]; dir_i = [k for k, c in enumerate(present) if 10 <= c <= 17]
sea_e = math.fsum((ro_[:, sea_i].sum(axis=1) * cell_int).tolist()); mea_e = math.fsum((ro_[:, dir_i].sum(axis=1) * cell_int).tolist())
log['5_areas']['ellipsoid'] = {'largest_difference_between_integral_and_closed_form_over_the_largest_cell': rel_row, 'ellipsoid_area_km2_from_the_integral': float(cell_int.sum() * NX), 'sea_floor_area_km2': sea_e, 'measured_share_pct': 100 * mea_e / sea_e, 'in_the_log_pct': Oe['measured_share_pct_by_area'],
                               'difference_from_the_sphere_in_share_points': 100 * mea_e / sea_e - L['measured_share_pct_by_area']}
log['5_areas']['equal'] = bool(log['5_areas']['equal'] and rel_row < 1e-9 and abs(cell_int.sum() * NX / Oe['ellipsoid_area_km2'] - 1) < 1e-9 and abs(100 * mea_e / sea_e - Oe['measured_share_pct_by_area']) < 1e-9 and abs(sea_e / Oe['sea_floor_area_km2'] - 1) < 1e-9 and abs(100 * mea_e / sea_e - L['measured_share_pct_by_area']) < 0.01)

# 6. the ocean mask against the polygon read with ray casting
with tempfile.TemporaryDirectory() as td:
    r = subprocess.run([OGR, '-q', '-f', 'CSV', str(Path(td) / 'o.csv'), f"/vsizip/{DL / 'natural_earth' / 'ocean' / 'ne_10m_ocean.zip'}/ne_10m_ocean.shp", '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]
    csv.field_size_limit(10 ** 9); wkt = list(csv.DictReader(open(Path(td) / 'o.csv', newline='', encoding='utf-8')))[0]['WKT']
polys = [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')]) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt)]
def inside(px, py):
    res = np.zeros(len(px), bool)
    for poly in polys:
        for ring in poly:                                                                # outer ring and holes alike: even-odd rule
            xs, ys = ring[:, 0], ring[:, 1]; m = np.zeros(len(px), bool)
            for a, b, c_, d_ in zip(xs[:-1], ys[:-1], xs[1:], ys[1:]):
                if b == d_: continue
                lo, hi = (b, d_) if b < d_ else (d_, b); sel = (py >= lo) & (py < hi)
                if sel.any(): m[sel] ^= px[sel] < (c_ - a) * (py[sel] - b) / (d_ - b) + a
            res ^= m
    return res
gr = np.random.default_rng(18); pxs = gr.uniform(-180, 180, 3000); pys = np.degrees(np.arcsin(gr.uniform(-1, 1, 3000))); ins = inside(pxs, pys); om = B['ocean_mask']
bi = np.clip(((pys + 90) / 0.05).astype(int), 0, BY - 1); bj = np.clip(((pxs + 180) / 0.05).astype(int), 0, BX - 1); mask_at = om[bi, bj]
casp = (pys > 36.0) & (pys < 48.0) & (pxs > 46.0) & (pxs < 55.5)                                  # the Caspian Sea is in the polygon but taken out of the mask (a lake): tested apart
inside_not_masked = int((ins & ~mask_at & ~casp).sum())
extra = np.nonzero(mask_at & ~ins & ~casp)[0]                                            # masked blocks whose point is outside the polygon must lie within 0.1 degree of it: 81 points of a small square round each, tested in one batch
sq = np.array([(dx, dy) for dx in np.linspace(-0.1, 0.1, 9) for dy in np.linspace(-0.1, 0.1, 9)])
ring_x = (pxs[extra][:, None] + sq[None, :, 0]).ravel(); ring_y = np.clip(pys[extra][:, None] + sq[None, :, 1], -90, 90).ravel(); near = int(inside(ring_x, ring_y).reshape(len(extra), -1).any(axis=1).sum()) if len(extra) else 0
def at_(la, lo): i, j = int((la + 90) * 240), int((lo + 180) * 240); return {'grid_code_there': int(mm[i, j]), 'in_ocean_mask': bool(om[int((la + 90) / 0.05), int((lo + 180) / 0.05)])}
basins = {'Caspian Sea': (41.5, 50.5), 'Lake Superior': (47.5, -87.5), 'Lake Baikal': (53.5, 108.0), 'Dead Sea': (31.5, 35.5), 'Qattara Depression': (29.8, 27.5), 'Lake Eyre': (-28.5, 137.3)}; bs = {nm: at_(*pt) for nm, pt in basins.items()}
ice = {'West Antarctic ice sheet': (-80.0, -100.0), 'Dome A': (-80.4, 77.4), 'Vostok': (-78.5, 106.8)}; ice_ = {nm: at_(*pt) for nm, pt in ice.items()}
shelves = {'Ross Ice Shelf': (-81.0, -175.0), 'Ronne Ice Shelf': (-78.0, -60.0), 'Amery Ice Shelf': (-72.0, 70.0)}; shelf_ = {nm: at_(*pt) for nm, pt in shelves.items()}
open_pts = [(0, -150), (-30, -15), (30, 160), (0, 80), (-60, 0), (60, -30), (-10, 100), (20, -40)]; open_in = [bool(om[int((la + 90) / 0.05), int((lo + 180) / 0.05)]) for la, lo in open_pts]
O = L['outside_the_ocean']; eb = np.radians(-90 + np.arange(BY + 1) * 0.05); cell_b = R_KM ** 2 * (2 * math.pi / BX) * (np.sin(eb[1:]) - np.sin(eb[:-1])) / (BLK * BLK)     # km2 of a cell, averaged over the 12 rows of a block row
seab = B['single'].astype(np.int64) + B['multi'] + B['other_direct'] + B['c44'] + B['c40'] + B['other_indirect']; outb = (seab * (~om)) * cell_b[:, None]
p_ant, p_cas, p_all = float(outb[:600].sum()), float(outb[2520:2760, 4520:4710].sum()), float(outb.sum()); p_oth = p_all - p_ant - p_cas                                      # block rows 0 to 599 are south of 60 S; rows 2520 to 2759 and columns 4520 to 4709 are the Caspian box
parts_ok = all(abs(x / y - 1) < 1e-4 for x, y in ((p_ant, O['south_of_60S_km2']), (p_cas, O['caspian_box_km2']), (p_all, O['sea_coded_area_km2']), (p_oth, O['other_lakes_and_basins_km2'])))
log['6_ocean'] = {'done': True, 'random_points': 3000, 'points_inside_the_polygon': int(ins.sum()), 'inside_but_not_in_the_mask': inside_not_masked, 'masked_but_outside_the_polygon': int(len(extra)), 'of_them_within_0.1_degree_of_it': near, 'lakes_and_depressions': bs, 'antarctic_ice_sheet_points': ice_, 'ice_shelf_points': shelf_, 'open_ocean_points_in_the_mask': int(sum(open_in)),
                  'outside_the_ocean_km2_from_blocks': {'south_of_60S': p_ant, 'caspian_box': p_cas, 'other_lakes_and_basins': p_oth, 'all': p_all}, 'outside_the_ocean_km2_in_the_log': {k: O[k] for k in ('south_of_60S_km2', 'caspian_box_km2', 'other_lakes_and_basins_km2', 'sea_coded_area_km2')},
                  'outside_share_of_sea_coded_area_pct': O['share_of_all_sea_coded_area_pct'], 'other_share_of_sea_coded_area_pct': O['other_share_of_all_sea_coded_area_pct'],
                  'equal': bool(inside_not_masked == 0 and near == len(extra) and all(v['in_ocean_mask'] is False and v['grid_code_there'] != 0 for v in list(bs.values()) + list(ice_.values())) and all(v['in_ocean_mask'] is True and v['grid_code_there'] != 0 for v in shelf_.values())
                                and sum(open_in) == len(open_pts) and parts_ok and 11e6 < O['south_of_60S_km2'] < 13.5e6 and O['other_share_of_all_sea_coded_area_pct'] < 1.0)}

# 7. the projection
ex = np.array(W['extent']); XMIN, XMAX, YMIN, YMAX, PX = (float(v) for v in ex); OH, OW = W['alpha'].shape; alpha = W['alpha'].astype(bool); A_E = 6378137.0       # igh_o is spherical in PROJ: the radius is the semi-major axis
def gt_(args, a, b):                                                                  # gdaltransform of many points; NaN where it fails
    r = subprocess.run([GT] + args + ['-s_srs', 'EPSG:4326', '-t_srs', IGH], input=''.join(f'{float(p_)!r} {float(q_)!r}\n' for p_, q_ in zip(a, b)), capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]
    out = r.stdout.splitlines(); assert len(out) == len(a); res = np.full((len(a), 2), np.nan)
    for i_, l_ in enumerate(out):
        if not l_.startswith('transformation'): v_ = l_.split(); res[i_] = (float(v_[0]), float(v_[1]))
    return res
fwd = lambda a, b: gt_([], a, b); inv = lambda a, b: gt_(['-i'], a, b)
# (a) the areal scale
rp = np.random.default_rng(19); lons = rp.uniform(-175, 175, 300); lats = np.degrees(np.arcsin(rp.uniform(-0.98, 0.98, 300))); eps = 1e-3
p0, pe, pn = fwd(lons, lats), fwd(lons + eps, lats), fwd(lons, lats + eps); dxe, dxn = (pe - p0), (pn - p0); elem = A_E ** 2 * np.cos(np.radians(lats + eps / 2)) * math.radians(eps) ** 2        # the area element of a sphere of radius a
scale = np.abs(dxe[:, 0] * dxn[:, 1] - dxe[:, 1] * dxn[:, 0]) / elem; ok_scale = np.abs(scale - 1) < 0.003
# (b) the domain
px_km2 = (PX / 1000.0) ** 2; dom_area = float(alpha.sum() * px_km2); sphere_a = 4 * math.pi * (A_E / 1000.0) ** 2
# (c) holes and strays: fresh random pixel centres
rq = np.random.default_rng(20); n_pix = 200000; rr_, cc_ = rq.integers(0, OH, n_pix), rq.integers(0, OW, n_pix); xq = XMIN + (cc_ + 0.5) * PX; yq = YMAX - (rr_ + 0.5) * PX
ll = inv(xq, yq); good = np.isfinite(ll[:, 0]); back = fwd(ll[good, 0], ll[good, 1]); dq = np.full(n_pix, np.inf); dq[good] = np.hypot(back[:, 0] - xq[good], back[:, 1] - yq[good]); in_dom = dq < 0.5 * PX
bad_px = np.nonzero(in_dom != alpha[rr_, cc_])[0]; holes, strays = int((in_dom & ~alpha[rr_, cc_]).sum()), int((~in_dom & alpha[rr_, cc_]).sum())
def on_edge(r_, c_, k_=2): w_ = alpha[max(r_ - k_, 0):r_ + k_ + 1, max(c_ - k_, 0):c_ + k_ + 1]; return bool(w_.any() and not w_.all())
not_on_edge = int(sum(not on_edge(int(rr_[i_]), int(cc_[i_])) for i_ in bad_px))
# (d) the sea area by band of latitude
lat_s = np.arange(-90, 90.0001, 0.05); ys = fwd(np.zeros(len(lat_s)), lat_s)[:, 1]; assert np.all(np.diff(ys) > 0)                          # y depends on the latitude only
eb_ = np.radians(lat_s); per_col = A_E ** 2 / 1e6 * (2 * math.pi / BX) * (np.sin(eb_[1:]) - np.sin(eb_[:-1])); sea_src_row = B['sea_ocean'].astype(np.float64).sum(axis=1) / (BLK * BLK) * per_col
sea_dst_row = (W['sea_ocean'].astype(np.float64) / 100.0 / (BLK * BLK) * px_km2 * alpha).sum(axis=1); latc = np.interp(YMAX - (np.arange(OH) + 0.5) * PX, ys, lat_s); bands_ = []
for lo_ in range(-90, 90, 10):
    s_ = float(sea_src_row[int((lo_ + 90) / 0.05):int((lo_ + 100) / 0.05)].sum()); d_ = float(sea_dst_row[(latc >= lo_) & (latc < lo_ + 10)].sum()); bands_.append({'south': lo_, 'blocks_km2': s_, 'projected_km2': d_, 'ratio': d_ / s_ if s_ > 0 else None})
area_src = float(sea_src_row.sum()); area_proj = float(sea_dst_row.sum()); big = [b_ for b_ in bands_ if b_['blocks_km2'] > 1e6]
# (e) 3,000 random sea blocks against their pixels
sea_blocks = np.argwhere(B['sea_ocean'] > 0); idx = rp.choice(len(sea_blocks), 3000, replace=False); sb = sea_blocks[idx]; blat = -90 + (sb[:, 0] + 0.5) * 0.05; blon = -180 + (sb[:, 1] + 0.5) * 0.05; pp = fwd(blon, blat)
col = np.floor((pp[:, 0] - XMIN) / PX).astype(int); row = np.floor((YMAX - pp[:, 1]) / PX).astype(int); okp = (col >= 0) & (col < OW) & (row >= 0) & (row < OH)
sea_proj = W['sea_ocean'][np.clip(row, 0, OH - 1), np.clip(col, 0, OW - 1)] / 100.0; agree = float((((sea_proj > 72) == (B['sea_ocean'][sb[:, 0], sb[:, 1]] > 72)) & okp).sum()) / len(sb)                 # more sea than land (72 of 144 cells) in the block and in the projected pixel
log['7_projection'] = {'done': True, 'reference_sphere_radius_km': A_E / 1000.0, 'places_for_the_scale': 300, 'largest_areal_scale_deviation': float(np.abs(scale - 1).max()), 'share_of_places_within_0.003': float(ok_scale.mean()),
                       'domain_area_km2': dom_area, 'sphere_area_km2': sphere_a, 'domain_over_sphere': dom_area / sphere_a, 'random_pixels': n_pix, 'pixels_in_the_domain': int(in_dom.sum()), 'holes_in_alpha': holes, 'strays_in_alpha': strays, 'hole_and_stray_share_pct': 100 * (holes + strays) / n_pix, 'holes_and_strays_not_on_an_edge': not_on_edge,
                       'sea_area_blocks_km2': area_src, 'sea_area_projected_km2': area_proj, 'relative_difference': area_proj / area_src - 1, 'bands_of_10_degrees': bands_, 'largest_band_difference': max(abs(b_['ratio'] - 1) for b_ in big), 'sea_blocks_checked': 3000, 'agreement_more_sea_than_land_pct': 100 * agree,
                       'equal': bool(ok_scale.mean() > 0.97 and abs(dom_area / sphere_a - 1) < 0.002 and 100 * (holes + strays) / n_pix < 0.15 and not_on_edge == 0 and all(abs(b_['ratio'] - 1) < 0.01 for b_ in big) and abs(area_proj / area_src - 1) < 0.003 and agree >= 0.96)}

# 8. shares summed again
ro = RC['rows_ocean'].astype(np.float64); exact_l = exact.tolist(); sea_cols = [k for k, c in enumerate(present) if c != 0]; dir_cols = [k for k, c in enumerate(present) if 10 <= c <= 17]
sea = math.fsum(ro[i, k] * exact_l[i] for k in sea_cols for i in np.nonzero(ro[:, k])[0]); mea = math.fsum(ro[i, k] * exact_l[i] for k in dir_cols for i in np.nonzero(ro[:, k])[0])
cls_sum = sum(L['share_of_sea_floor_pct_by_area'].values())
log['8_shares'] = {'done': True, 'sea_floor_area_km2': sea, 'measured_area_km2': mea, 'measured_share_pct': 100 * mea / sea, 'in_the_log_pct': L['measured_share_pct_by_area'], 'classes_add_up_to_pct': cls_sum,
                   'equal': bool(abs(100 * mea / sea - L['measured_share_pct_by_area']) < 1e-9 and abs(sea / L['sea_floor_area_km2'] - 1) < 1e-12 and abs(cls_sum - 100) < 1e-9)}
checks = [log[k] for k in ('1_file', '2_placement', '3_codes', '4_blocks', '5_areas', '6_ocean', '7_projection', '8_shares')]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k]['equal'] for k in ('1_file', '2_placement', '3_codes', '4_blocks', '5_areas', '6_ocean', '7_projection', '8_shares')}, indent=1))
for k in ('1_file', '2_placement', '3_codes', '4_blocks', '5_areas', '6_ocean', '7_projection', '8_shares'): print(k, json.dumps({a: b for a, b in log[k].items() if a != 'done'}, default=str)[:1000])
assert log['passed'], 'a check failed: see data/validation_log.json'
