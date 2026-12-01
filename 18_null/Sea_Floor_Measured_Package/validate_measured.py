"""Day 18 (NULL), where the sea floor has been measured: check the grid of codes and the numbers by other routes.

Run after prepare_data.py and fetch_tid_check.py:   python -I validate_measured.py

 1. placement   six blocks of 11 x 11 codes were fetched through the server's plain-text route, which returns every value with the latitude of its row and the longitude of its column
                (fetch_tid.py: three blocks, two of them uniform; fetch_tid_check.py: three blocks on real edges). Each must be the same codes in the same places as the box that the map is made
                from, and the latitudes and longitudes must be the cell centres that the box's layout implies. For the three edge blocks, a block read one cell off would differ in most of its values.
 2. cells       600 random cells of the map's grid (150 land, 150 measured, 100 between soundings, 200 no measurement). Each cell centre is turned into a longitude and latitude, the GEBCO cell
                that holds it is found by dividing by 15 arc-seconds, and its code is read from the box. It must be the stored code, except in an inland basin that prepare_data.py turned back into
                land (the box says 40 there) and within 0.002 of a cell of the box's edge (where two ways of rounding can differ).
 3. shares      the shares of the sea by class again, by a different route: 400,000 cells drawn at random from the box itself, each weighted by the real area of a 15 arc-second cell at its
                latitude (which shrinks with the cosine of the latitude), kept where their centre falls in the map's frame. Must agree with the shares counted on the equal-area grid to within 0.5
                percentage points (the sampling error is about 0.1).
 4. coast       GEBCO's land against Natural Earth's land (the Day 15 grid, an independent source), with the GEBCO grid moved by up to four cells each way: the two must differ least within one
                cell of no move (Natural Earth's coast is generalised, so the best fit can sit half a kilometre off), and clearly more when moved by four cells.
 5. inland      the cells turned back into land must be closed off (none of them may touch a cell that is still sea), and the box must give them code 40, "predicted from satellite gravity",
                nearly everywhere: at least 99.5% of them. The few that carry another code are counted and reported, since a measured cell turned into land is a measurement left out.
Writes data/validation_log.json and stops if a check fails. Needs numpy and the GDAL command-line tools. No network.
"""
import hashlib, json, re, shutil, struct, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads' / 'gebco_2026_tid', ROOT / 'data'
BOX = (DL / 'box' / 'gebco_2026_tid_37E_62E_5.5S_17.5N.dods', '8ee7a74cf9c7c6a51be5fdaa4329eec0ad7b72d9b501caf76d4f3ab1f6019e85')
SAMPLES = {'ascii_check/off_berbera': '3d0b2121cb706dbcb7cd0d95c66b43565b4536b894a777807d16418db237691d', 'ascii_check/open_ocean': '21ac58a10dd5aa7d315e38ffc4a1756163692a0c8ec66eb44c6eb721c35c0886',
           'ascii_check/west_gulf_of_aden': 'b42bc09eb1362717e57ed2722260984dd11a411a4265665c54115224665f036f', 'ascii_check_edges/mixed': '9ae3ea2f95ca785915a00aad59547772f7c3a295a8eba90b7d9da305f9380efa',
           'ascii_check_edges/coast': '02930c0398d7c6a48f1ced840c6616fa5d85f2af60b393688275b95c9e705d9d', 'ascii_check_edges/track': '64b86cb0c73df38a24ff797a408df394dd4f1d294e9b73091f369795c062f12f'}
DAY15_GRID = ROOT.parents[1] / '15_inside_out' / 'Sea_Floor_Package' / 'data' / 'grid.npz'
PROJ = '+proj=laea +lat_0=6 +lon_0=49.5 +datum=WGS84 +units=m'
LL = '+proj=longlat +datum=WGS84'
NR, NC, I0, J0, N240 = 5520, 6000, 20280, 52080, 240                                                # box size; first row (from 90 S) and first column (from 180 W) of the box; cells per degree
MEASURED, BETWEEN, NULL = (10, 11, 12, 13, 14, 15, 16, 17), (44,), (40,)
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(BOX[0]) == BOX[1]
for k, h in SAMPLES.items():
    assert sha(DL / f'{k}.txt') == h, k


def transform(src, dst, x, y):
    p = subprocess.run([shutil.which('gdaltransform', path=env['PATH']), '-s_srs', src, '-t_srs', dst], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in zip(x, y)), capture_output=True, text=True, env=env)
    assert p.returncode == 0, p.stderr[:400]
    a = np.array([[float(t) for t in l.split()[:2]] for l in p.stdout.strip().splitlines()]); assert len(a) == len(x)
    return a[:, 0], a[:, 1]


raw = BOX[0].read_bytes(); k = raw.index(b'\nData:\n') + 7
n1, n2 = struct.unpack('>II', raw[k:k + 8]); assert n1 == n2 == NR * NC
box = np.frombuffer(raw, np.uint8, count=n1, offset=k + 8).reshape(NR, NC)                          # row 0 = the southern edge

# ---------------------------------------------------------------- 1. placement against the plain-text route
def parse(text):
    tid = np.array([[int(v) for v in l.split(',')[1:]] for l in re.findall(r'^\[\d+\],[^\n]+', text, flags=re.M)])
    lat = np.array([float(v) for v in re.search(r'^tid\.lat\[11\]\n([^\n]+)', text, flags=re.M)[1].split(',')]); lon = np.array([float(v) for v in re.search(r'^tid\.lon\[11\]\n([^\n]+)', text, flags=re.M)[1].split(',')])
    assert tid.shape == (11, 11) and len(lat) == len(lon) == 11
    return tid, lat, lon
blocks = {}
for name in SAMPLES:
    tid, lat, lon = parse((DL / f'{name}.txt').read_text(encoding='utf-8'))
    i = int(round((lat[0] + 90) * N240 - 0.5)); j = int(round((lon[0] + 180) * N240 - 0.5))
    assert np.allclose(lat, -90 + (i + np.arange(11) + 0.5) / N240, atol=1e-9) and np.allclose(lon, -180 + (j + np.arange(11) + 0.5) / N240, atol=1e-9), f'{name}: the latitudes and longitudes are not cell centres'
    r, c = i - I0, j - J0
    mine = box[r:r + 11, c:c + 11].astype(int)
    off = {d: int((box[r + di:r + di + 11, c + dj:c + dj + 11].astype(int) != tid).sum()) for d, (di, dj) in {'one cell north': (1, 0), 'one cell south': (-1, 0), 'one cell east': (0, 1), 'one cell west': (0, -1)}.items()}
    blocks[name] = {'lat_range': [round(float(lat[0]), 5), round(float(lat[-1]), 5)], 'lon_range': [round(float(lon[0]), 5), round(float(lon[-1]), 5)], 'values': 121, 'values_that_differ': int((mine != tid).sum()),
                    'values_that_would_differ_if_the_box_were_read_one_cell': off, 'codes': {int(a): int(b) for a, b in zip(*np.unique(tid, return_counts=True))}}
edge = [b for n, b in blocks.items() if 'edges' in n]
ok1 = all(b['values_that_differ'] == 0 for b in blocks.values()) and all(min(b['values_that_would_differ_if_the_box_were_read_one_cell'].values()) >= 30 for b in edge)

# ---------------------------------------------------------------- the map's grid
z = np.load(DATA / 'measured.npz'); code, inland = z['code'], z['inland']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = code.shape
log15 = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))

# ---------------------------------------------------------------- 2. cells, by a second route
rng = np.random.default_rng(18)
groups = {'land': (code == 0) & ~inland, 'measured': np.isin(code, MEASURED), 'between soundings': np.isin(code, BETWEEN), 'no measurement': np.isin(code, NULL)}
rr, cc, gname = [], [], []
for g, n in (('land', 150), ('measured', 150), ('between soundings', 100), ('no measurement', 200)):
    r, c = np.nonzero(groups[g]); pick = rng.choice(len(r), n, replace=False); rr += list(r[pick]); cc += list(c[pick]); gname += [g] * n
rr, cc = np.array(rr), np.array(cc)
lon, lat = transform(PROJ, LL, X0 + (cc + 0.5) * CELL, Y1 - (rr + 0.5) * CELL)
fj, fi = (lon + 180) * N240, (lat + 90) * N240; j, i = np.floor(fj).astype(int), np.floor(fi).astype(int)
assert i.min() >= I0 and i.max() < I0 + NR and j.min() >= J0 and j.max() < J0 + NC
mine = box[i - I0, j - J0].astype(int); stored = code[rr, cc].astype(int)
near_edge = (np.minimum(fj - j, 1 - (fj - j)) < 0.002) | (np.minimum(fi - i, 1 - (fi - i)) < 0.002)
diff = np.flatnonzero(mine != stored)
inland_ok = [d for d in diff if inland[rr[d], cc[d]] and mine[d] == 40 and stored[d] == 0]
edge_ok = [d for d in diff if near_edge[d] and d not in inland_ok]
bad = [d for d in diff if d not in inland_ok and d not in edge_ok]
ok2 = len(bad) == 0 and len(edge_ok) <= 3                                                           # a few cells exactly on a cell edge can round either way; more than that is not rounding
cells = {'cells_tested': int(len(rr)), 'by_group': {g: gname.count(g) for g in groups}, 'same_code': int(len(rr) - len(diff)), 'different': int(len(diff)), 'different_because_of_an_inland_basin': len(inland_ok),
         'different_at_a_cell_edge': len(edge_ok), 'different_for_no_known_reason': len(bad), 'passed': ok2}

# ---------------------------------------------------------------- 3. shares, from cells drawn from the box and weighted by their real area
N = 400000
si, sj = rng.integers(0, NR, N), rng.integers(0, NC, N)
slon, slat = -180 + (J0 + sj + 0.5) / N240, -90 + (I0 + si + 0.5) / N240
sx, sy = transform(LL, PROJ, slon, slat)
col, rw = np.floor((sx - X0) / CELL).astype(int), np.floor((Y1 - sy) / CELL).astype(int)
inside = (col >= 0) & (col < NX) & (rw >= 0) & (rw < NY)
col, rw, si, sj, slat = col[inside], rw[inside], si[inside], sj[inside], slat[inside]
nat = box[si, sj].astype(int); w = np.cos(np.radians(slat))
sea = (nat != 0) & ~inland[rw, col]
cls = {'measured': np.isin(nat, MEASURED), 'between soundings': np.isin(nat, BETWEEN), 'no measurement': np.isin(nat, NULL)}
shares, se = {}, {}
for g, m in cls.items():
    p = float((w * (m & sea)).sum() / (w * sea).sum()); shares[g] = round(100 * p, 3); se[g] = round(100 * float(np.sqrt(p * (1 - p) / sea.sum())), 3)
grid_shares = dict(zip(shares, [log15['by_class'][k]['share_of_sea_pct'] for k in log15['by_class']]))
gaps = {g: round(shares[g] - grid_shares[g], 3) for g in shares}
ok3 = all(abs(v) <= 0.5 for v in gaps.values())
share = {'cells_drawn_from_the_box': N, 'inside_the_map_frame': int(inside.sum()), 'of_which_sea': int(sea.sum()), 'share_of_the_sea_pct_from_the_box_area_weighted': shares, 'sampling_error_pct': se,
         'share_of_the_sea_pct_counted_on_the_equal_area_grid': grid_shares, 'difference_pct_points': gaps, 'passed': ok3}

# ---------------------------------------------------------------- 4. the coast against Natural Earth, with the grid moved about
d15land = np.load(DAY15_GRID)['depth_class'] == 0; g_land = code == 0
mis = {}
for dy in range(-4, 5):
    for dx in range(-4, 5):
        a = g_land[max(dy, 0):NY + min(dy, 0), max(dx, 0):NX + min(dx, 0)]; b = d15land[max(-dy, 0):NY + min(-dy, 0), max(-dx, 0):NX + min(-dx, 0)]
        mis[(dx, dy)] = float((a != b).mean()) * 100
best = min(mis, key=mis.get); ok4 = abs(best[0]) <= 1 and abs(best[1]) <= 1 and mis[(0, 0)] <= 1.1 * mis[best] and min(mis[(4, 0)], mis[(-4, 0)], mis[(0, 4)], mis[(0, -4)]) >= 1.4 * mis[(0, 0)]
coast = {'pct_of_cells_where_land_and_sea_differ_with_no_move': round(mis[(0, 0)], 4), 'best_move_in_cells': {'east': best[0], 'south': best[1]}, 'pct_at_the_best_move': round(mis[best], 4), 'pct_by_east_west_move': {str(d): round(mis[(d, 0)], 4) for d in range(-4, 5)},
         'pct_by_north_south_move': {str(d): round(mis[(0, d)], 4) for d in range(-4, 5)}, 'passed': ok4}

# ---------------------------------------------------------------- 5. the inland basins are closed off
dil = inland.copy()
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        a = np.zeros_like(inland); a[max(dy, 0):NY + min(dy, 0), max(dx, 0):NX + min(dx, 0)] = inland[max(-dy, 0):NY + min(-dy, 0), max(-dx, 0):NX + min(-dx, 0)]; dil |= a
leak = int((dil & (code != 0) & ~inland).sum()); ok5 = leak == 0
ir, ic = np.nonzero(inland)
ilon, ilat = transform(PROJ, LL, X0 + (ic + 0.5) * CELL, Y1 - (ir + 0.5) * CELL)
icodes = box[np.floor((ilat + 90) * N240).astype(int) - I0, np.floor((ilon + 180) * N240).astype(int) - J0].astype(int)
n40 = int((icodes == 40).sum()); other = {int(a): int(b) for a, b in zip(*np.unique(icodes[icodes != 40], return_counts=True))}
ok5 = ok5 and n40 >= 0.995 * len(icodes) and set(other) <= {10, 11, 12, 13, 14, 15, 16, 17, 44}
closed = {'cells_turned_back_into_land': int(inland.sum()), 'km2': round(float(inland.sum()) * CELL * CELL / 1e6, 1), 'cells_of_sea_touching_them': leak, 'cells_with_code_40_in_the_box': n40, 'cells_with_another_code_in_the_box': other,
          'km2_of_those_other_cells': round(sum(other.values()) * CELL * CELL / 1e6, 1), 'passed': bool(ok5)}

out = {'1_placement_against_the_plain_text_route': {'blocks': blocks, 'passed': bool(ok1)}, '2_cells_by_a_second_route': cells, '3_shares_by_area_weighted_cells_from_the_box': share, '4_coast_against_natural_earth': coast, '5_inland_basins_closed_off': closed}
(DATA / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out, indent=1))
assert ok1, 'the box and the plain-text samples differ, or the edge blocks cannot tell a misplacement'
assert ok2, 'cells of the map hold codes that the box does not give them'
assert ok3, 'the shares counted by area-weighted sampling do not match the equal-area grid'
assert ok4, 'GEBCO land fits Natural Earth land best when moved: check the placement'
assert ok5, 'an inland basin touches the sea'
