"""#30DayMapChallenge 2026 | Day 26: Water | Independent checks of the numbers behind "Where the water changed".   ../../.venv/bin/python -I validate_water.py   (network for checks 1 and 2)

Each check uses a route that prepare_water.py did not use. Writes data/validation_log.json (passed, checks_done, every result); make_map.py refuses to run unless it says passed.
  1  files: the 20 tiles on disk equal tiles.csv (SHA-256) and the server still reports the same size and Last-Modified.
  2  blocks counted again: 60 blocks (30 with water, 30 at random) are cut as 40 x 40 windows from the local tiles and counted with np.bincount, 12 of them also straight from the live server (/vsicurl); every count must equal blocks.npz.
  3  whole tiles by another tool: gdalinfo -hist on the tiles change_40E_10N and change_50E_10N (wholly inside the frame) against the sums of their blocks, class by class and in change points.
  4  areas: the sum of the block areas against the area of the frame polygon in the Lambert azimuthal equal-area projection (equal-area on the ellipsoid; shoelace on the densified frame).
  5  projection: the water areas of the projected 1 km layers against the block layers (equal area, so they must agree).
  6  sea mask: 4,000 random blocks by ray casting through Natural Earth's land and lakes (not gdal_rasterize) against land_centre; and points in the sea and in six lakes.
  7  places: where the picture should show a gain (new reservoirs and lakes) or a lasting lake, from the places and years that are published; the data are tested, not assumed.
  8  ranges: every share between 0 and 1, the classes of every block add up to 1,600 pixels, the threshold counts are parts of the gain and loss counts.
"""
import csv, hashlib, json, math, re, shutil, subprocess, tempfile, urllib.request
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
GSW = DL / 'gsw_change'; LAND, LAKES = DL / 'natural_earth' / 'land' / 'ne_10m_land.zip', DL / 'natural_earth' / 'lakes' / 'ne_10m_lakes.zip'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'; ENV = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO', 'GDAL_HTTP_USERAGENT': 'personal-map-project-script/1.0', 'GDAL_HTTP_TIMEOUT': '60', 'GDAL_HTTP_MAX_RETRY': '3', 'GDAL_HTTP_RETRY_DELAY': '2'}      # a slow server must not hang the check (it did once, at 0 per cent CPU)
TOOL = {t: shutil.which(t, path=PATH) for t in ('gdal_translate', 'gdalinfo', 'ogr2ogr', 'gdaltransform')}
W, E, S, N = 28.0, 62.0, -5.0, 24.0; BD = 0.01; K = 40; FW, FH = 3400, 2900
LL, PROJ = '+proj=longlat +datum=WGS84 +no_defs', '+proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m'
UA = 'personal-map-project-script/1.0'
rng = np.random.default_rng(26)
res = {}
run = lambda cmd: subprocess.run([str(c) for c in cmd], capture_output=True, text=True, env=ENV, timeout=300)
Bz = np.load(DATA / 'blocks.npz'); B = {k: Bz[k] for k in Bz.files}
L = json.loads((DATA / 'water_log.json').read_text(encoding='utf-8'))


def classes_from_counts(h):
    """h = np.bincount(values, minlength=256) -> the block keys of prepare_water.py, computed another way (cumulative sums, no look-up tables)"""
    v = np.arange(256)
    return {'stable': int(h[100]), 'gain': int(h[101:201].sum()), 'loss': int(h[0:100].sum()), 'notwater': int(h[253]), 'unknown': int(h[254] + h[255]), 'other': int(h[201:253].sum()),
            'wgain': int((h[101:201] * (v[101:201] - 100)).sum()), 'wloss': int((h[0:100] * (100 - v[0:100])).sum()), 'gain50': int(h[150:201].sum()), 'loss50': int(h[0:51].sum())}


# ---- 1: files
tiles = {r['name']: r for r in csv.DictReader(open(GSW / 'tiles.csv', newline='', encoding='utf-8'))}; assert len(tiles) == 20
bad = []
for n, r in tiles.items():
    p = GSW / n
    if hashlib.sha256(p.read_bytes()).hexdigest() != r['sha256']: bad.append(('sha', n))
    with urllib.request.urlopen(urllib.request.Request(r['url'], headers={'User-Agent': UA}, method='HEAD'), timeout=60) as resp:
        if int(resp.headers['Content-Length']) != int(r['bytes']) or resp.headers.get('Last-Modified', '') != r['last_modified']: bad.append(('server', n))
assert not bad, bad
res['1_files'] = {'tiles': 20, 'sha256_equal': 20, 'server_size_and_date_equal': 20}; print('1 ok', res['1_files'], flush=True)

# ---- 2: blocks counted again with np.bincount; every one from the local tile, and 12 of them also straight from the live server (the server was very slow on 2026-11-22: a window that times out is skipped and the number that were read is written down; at least 6 must agree)
water_blocks = np.flatnonzero(((B['stable'] + B['gain'] + B['loss']) > 0).ravel()); all_blocks = np.arange(FW * FH)
w30, r30 = rng.choice(water_blocks, 30, replace=False), rng.choice(all_blocks, 30, replace=False); pick = np.concatenate([w30, r30]); live_set = set(map(int, np.concatenate([w30[:6], r30[:6]])))
def window_counts(src, flat):
    r, c = divmod(int(flat), FW); lon0, lat1 = W + c * BD, N - r * BD                                  # upper-left corner of the block
    tc, tr = int(math.floor(lon0 / 10 + 1e-9) * 10), int(math.ceil(lat1 / 10 - 1e-9) * 10)            # the tile that holds the block: upper-left corner on a 10-degree line
    name = f'change_{tc}E_{tr}Nv1_4_2021.tif'; assert name in tiles, (name, lon0, lat1)
    xoff = round((lon0 - tc) / 0.00025); yoff = round((tr - lat1) / 0.00025)
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / 'w.bin'
        try: p = run([TOOL['gdal_translate'], '-q', '-of', 'ENVI', '-srcwin', xoff, yoff, K, K, src(name), out])
        except subprocess.TimeoutExpired: return None
        if p.returncode != 0: return None
        a = np.fromfile(out, dtype=np.uint8); assert a.size == K * K
    return classes_from_counts(np.bincount(a, minlength=256))
mism = []; n_local = 0; n_live = 0; n_live_skipped = 0
for flat in pick:
    r, c = divmod(int(flat), FW)
    for kind, src in (('local', lambda n: str(GSW / n)), ('live', lambda n: '/vsicurl/' + tiles[n]['url'])):
        if kind == 'live' and int(flat) not in live_set: continue
        got = window_counts(src, flat)
        if got is None:
            assert kind == 'live', 'a local window failed'; n_live_skipped += 1; continue
        if kind == 'local': n_local += 1
        else: n_live += 1
        for k, v in got.items():
            if v != int(B[k][r, c]): mism.append((kind, int(flat), k, v, int(B[k][r, c])))
assert not mism, mism[:5]; assert n_local == 60 and n_live >= 6, (n_local, n_live)
res['2_blocks_recounted'] = {'blocks_from_the_local_tiles': n_local, 'blocks_also_from_the_live_server': n_live, 'live_windows_skipped_after_a_timeout': n_live_skipped, 'with_water': 30, 'random': 30, 'mismatching_counts': 0}; print('2 ok', res['2_blocks_recounted'], flush=True)

# ---- 3: whole tiles with gdalinfo -hist
tot3 = {}
for name, (c0, r0) in (('change_40E_10Nv1_4_2021.tif', (1200, 1400)), ('change_50E_10Nv1_4_2021.tif', (1600 + 0, 1400))):
    c0 = round((int(name.split('_')[1][:-1]) - W) / BD)
    p = run([TOOL['gdalinfo'], '-hist', '-mm', GSW / name]); assert p.returncode == 0, p.stderr[:300]
    m = re.search(r'256 buckets from -0\.5 to 255\.5:\s*\n([\d\s]+)\n', p.stdout); assert m, p.stdout[-500:]
    h = np.array([int(t) for t in m.group(1).split()], dtype=np.int64); assert len(h) == 256 and h.sum() == 40000 * 40000, h.sum()
    want = classes_from_counts(h); sl = (slice(r0, r0 + 1000), slice(c0, c0 + 1000))
    for k, v in want.items():
        assert int(B[k][sl].sum()) == v, (name, k, int(B[k][sl].sum()), v)
    tot3[name] = {k: want[k] for k in ('stable', 'gain', 'loss', 'wgain', 'wloss')}
res['3_tiles_gdalinfo_hist'] = {'tiles': tot3, 'all_ten_sums_equal': True}; print('3 ok', flush=True)

# ---- 4: areas, the frame polygon in the equal-area projection
def project(pts):
    p = subprocess.run([TOOL['gdaltransform'], '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts), capture_output=True, text=True, env=ENV); assert p.returncode == 0, p.stderr[:200]
    xy = np.array([[float(t) for t in l.split()[:2]] for l in p.stdout.strip().splitlines()[:len(pts)]]); assert len(xy) == len(pts) and len(set(map(tuple, xy.round(3)))) > 1; return xy
edge = [(x, S) for x in np.arange(W, E, 0.01)] + [(E, y) for y in np.arange(S, N, 0.01)] + [(x, N) for x in np.arange(E, W, -0.01)] + [(W, y) for y in np.arange(N, S, -0.01)]
xy = project(edge); x, y = xy[:, 0], xy[:, 1]; poly_km2 = abs(0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))) / 1e6
blocks_km2 = float(Bz['block_m2'].sum() * FW / 1e6); rel = abs(poly_km2 - blocks_km2) / poly_km2
assert rel < 2e-4, (poly_km2, blocks_km2, rel)
res['4_area'] = {'frame_area_km2_from_blocks': round(blocks_km2, 1), 'frame_area_km2_laea_polygon': round(poly_km2, 1), 'relative_difference': rel}; print('4 ok', res['4_area'], flush=True)

# ---- 5: projection conserves the water areas
Mz = np.load(DATA / 'map_layers.npz'); px = float(Mz['pixel_m']); land = Bz['inland']; bm2 = Bz['block_m2'][:, None]
out5 = {}
for k, key in (('gain', 'wgain'), ('loss', 'wloss')):
    a_blocks = float((B[key] / 100.0 / (K * K) * bm2 * land).sum() / 1e6); a_map = float(Mz[k].sum() * px * px / 1e6); out5[k] = {'blocks_km2': round(a_blocks, 1), 'map_km2': round(a_map, 1), 'ratio': round(a_map / a_blocks, 5)}
    assert abs(a_map / a_blocks - 1) < 0.004, (k, out5[k])
a_blocks = float((B['stable'] / float(K * K) * bm2 * land).sum() / 1e6); a_map = float(Mz['stable'].sum() * px * px / 1e6); out5['stable'] = {'blocks_km2': round(a_blocks, 1), 'map_km2': round(a_map, 1), 'ratio': round(a_map / a_blocks, 5)}; assert abs(a_map / a_blocks - 1) < 0.004, out5['stable']
res['5_projection'] = out5; print('5 ok', out5, flush=True)

# ---- 6: sea mask by ray casting
csv.field_size_limit(10 ** 9)
def rings_of(src, layer):
    with tempfile.TemporaryDirectory() as td:
        p = run([TOOL['ogr2ogr'], '-q', '-f', 'CSV', Path(td) / 'o.csv', f'/vsizip/{src}/{layer}.shp', '-clipsrc', W - 1, S - 1, E + 1, N + 1, '-lco', 'GEOMETRY=AS_WKT']); assert p.returncode == 0, p.stderr[:300]
        rows = list(csv.DictReader(open(Path(td) / 'o.csv', newline='', encoding='utf-8')))
    out = []
    for r in rows:
        wkt = r['WKT']; parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
        for pw in parts: out.append([np.array([[float(t) for t in pt.split()[:2]] for pt in ring.split(',')]) for ring in re.findall(r'\(([^()]+)\)', pw)])
    return out
def inside(polys, pts):
    m = np.zeros(len(pts), bool)
    for rings in polys:
        par = np.zeros(len(pts), int)
        for ring in rings: par += MPath(ring).contains_points(pts).astype(int)
        m |= (par % 2 == 1)
    return m
polys = rings_of(LAND, 'ne_10m_land') + rings_of(LAKES, 'ne_10m_lakes')
sel = rng.choice(FW * FH, 4000, replace=False); rr, cc = np.divmod(sel, FW); pts = np.column_stack([W + (cc + 0.5) * BD, N - (rr + 0.5) * BD])
ray = inside(polys, pts); ras = Bz['land_centre'][rr, cc]; agree = float((ray == ras).mean())
assert agree >= 0.9995 and ray.sum() > 500, (agree, int(ray.sum()))
def blk(lon, lat): return int((N - lat) / BD), int((lon - W) / BD)
lakes_pts = {'Lake Victoria': (-1.0, 33.0), 'Lake Turkana': (3.45, 36.05), 'Lake Tana': (12.0, 37.3), 'Lake Nasser': (22.5, 32.2), 'Lake Abaya': (6.3, 37.85), 'Lake Albert': (1.7, 30.0)}
for n_, (la, lo) in lakes_pts.items():
    r, c = blk(lo, la); near = Bz['land_touch'][r - 3:r + 4, c - 3:c + 4]; assert near.any(), n_
sea_pts = {'Red Sea': (20.0, 38.8), 'Gulf of Aden': (12.5, 48.0), 'Arabian Sea': (14.0, 57.0), 'off Mombasa': (-4.0, 41.0)}
for n_, (la, lo) in sea_pts.items():
    r, c = blk(lo, la); assert not Bz['land_touch'][r, c], n_
# the inland rule, again by ray casting: a block is inland when it is touched by land (checked above only for the centre) and none of the 7 x 7 block centres around it lies in the sea
sel2 = rng.choice(np.flatnonzero(Bz['land_centre'].ravel()), 600, replace=False); bad_inland = 0
for flat in sel2:
    r, c = divmod(int(flat), FW)
    if r < 4 or c < 4 or r > FH - 5 or c > FW - 5: continue
    gx, gy = np.meshgrid(W + (np.arange(c - 3, c + 4) + 0.5) * BD, N - (np.arange(r - 3, r + 4) + 0.5) * BD); allland = bool(inside(polys, np.column_stack([gx.ravel(), gy.ravel()])).all())
    if allland != bool(Bz['inland'][r, c]): bad_inland += 1
assert bad_inland <= 3, bad_inland
for n_, (la, lo) in lakes_pts.items():
    r, c = blk(lo, la); assert Bz['inland'][r, c], n_
res['6b_inland_rule'] = {'land_blocks_tested': 600, 'disagreements_with_ray_casting': bad_inland}
res['6_sea_mask'] = {'random_blocks': 4000, 'land_by_ray_casting': int(ray.sum()), 'agree_with_gdal_rasterize': round(agree, 5), 'lakes_inside_mask': list(lakes_pts), 'sea_points_outside_mask': list(sea_pts)}; print('6 ok', res['6_sea_mask'], flush=True)

# ---- 7: places
def window(la, lo, rad):
    r, c = blk(lo, la); n = int(round(rad / BD)); sl = (slice(r - n, r + n + 1), slice(c - n, c + n + 1)); return sl
def sh(key, sl): return (B[key][sl] / (K * K))
chk7 = {}
for name, (la, lo, rad, what) in {'a reservoir on the Blue Nile, first filled 2020-2021': (11.22, 35.09, 0.15, 'gain'), 'a reservoir on the Nile filled 2008-2009': (18.67, 32.05, 0.45, 'gain'),
                                    'a reservoir on the Blue Nile, raised in 2013': (11.8, 34.4, 0.3, 'gain'), 'lakes in a desert depression, filled from 1998': (22.8, 31.0, 0.45, 'gain'),
                                    'the largest lake of the region': (-1.0, 33.0, 0.25, 'stable'), 'a big lake in the rift, always there': (3.45, 36.05, 0.3, 'stable')}.items():
    sl = window(la, lo, rad)
    if what == 'gain': v = float(sh('gain', sl).max()); assert v >= 0.9, (name, v); chk7[name] = {'max_gain_share_of_a_1km_block': round(v, 3)}
    else: v = float(sh('stable', sl).max()); assert v >= 0.9, (name, v); chk7[name] = {'max_unchanged_water_share': round(v, 3)}
sl = window(9.40, 42.0, 0.08); chk7['a lake that has dried up (information only, not asserted)'] = {'max_loss_share': round(float(sh('loss', sl).max()), 3), 'max_gain_share': round(float(sh('gain', sl).max()), 3), 'max_unchanged_share': round(float(sh('stable', sl).max()), 3)}
res['7_places'] = chk7; print('7 ok', chk7, flush=True)

# ---- 8: ranges
tot = sum(B[k] for k in ('stable', 'gain', 'loss', 'notwater', 'unknown', 'other')); assert (tot == K * K).all() and B['other'].sum() == 0
assert (B['gain50'] <= B['gain']).all() and (B['loss50'] <= B['loss']).all() and (B['wgain'] <= 100 * B['gain']).all() and (B['wloss'] <= 100 * B['loss']).all() and (B['wgain'] >= B['gain']).all() and (B['wloss'] >= B['loss']).all()
for k in ('gain', 'loss', 'stable', 'alpha'): a = Mz[k]; assert float(a.min()) >= -1e-6 and float(a.max()) <= 1 + 1e-6, (k, float(a.min()), float(a.max()))
res['8_ranges'] = {'blocks': FW * FH, 'classes_add_up_to_1600_everywhere': True, 'layer_values_between_0_and_1': True}; print('8 ok', flush=True)

out = {'passed': True, 'checks_done': 8, 'results': res}
(DATA / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print('passed 8 of 8')
