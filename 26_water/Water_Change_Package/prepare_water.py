"""#30DayMapChallenge 2026 | Day 26: Water | Where open water was seen more or less often, 1984 to 2021. Step 2: count the JRC change tiles in blocks of 0.01 degree, mask the sea, project to the frame.   ../../.venv/bin/python -I prepare_water.py   (no network)

Reads (SHA-256 asserted)
  downloads/gsw_change/change_<lon>_<lat>v1_4_2021.tif   JRC Global Surface Water v1.4 (2021 edition), layer "Water occurrence change intensity": 20 tiles of 40,000 x 40,000 pixels of 0.00025 degree, one byte each (made by fetch_gsw.py)
  downloads/natural_earth/land/ne_10m_land.zip, lakes/ne_10m_lakes.zip   Natural Earth 10m land and lakes (copies of the files of Days 18, 12, 24 and 18)
What the byte means (the colour table of the tiles, the Earth Engine catalogue page of JRC/GSW1_4 and the Sentinel Hub readme agree): 0 to 200 = the change in how often water was present, 100 = no change, below 100 = water seen LESS often in 2000-2021 than in 1984-1999 (0 = a loss of 100 percentage points), above 100 = MORE often (200 = a gain of 100 points); the value is the average of the differences of the month-by-month occurrences of homologous months of the two epochs. 253 = not water, 254 = no value (no homologous months), 255 = no data. Nothing else may occur (asserted).
Frame: 28 to 62 E, 5 S to 24 N, as on Days 19, 20 and 25, in a Lambert azimuthal equal-area projection centred on 45 E, 9.5 N (+proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m), the true box as the frame.
Steps
  1. each tile is cut to the frame (gdal_translate -srcwin, ENVI) and counted in blocks of 40 x 40 pixels (0.01 degree, about 1.1 km): pixels with no change (100), gain (101 to 200) and loss (0 to 99), the sum of the gain points and of the loss points, not water (253), no value (254, 255). Counts are integers, so the result does not depend on the order of work.
  2. exact block areas on the WGS 84 ellipsoid (authalic latitude); a block of 1,600 pixels has the area of its latitude band divided by 1,600 per pixel.
  3. sea mask: a block is land if Natural Earth's land or lakes touch it (gdal_rasterize -at); the sea is all "no change" in the JRC layer and is not part of the picture. Then every block within 3 blocks (about 3 km) of a block whose centre is neither land nor lake is left out too ("inland"): the shore strip is mostly tide, surf and moving sand bars (a 4 degree N coast strip of 265 blocks showed as 185 km2 of 'loss').
  4. the share layers (gain share = gain points / 100 / 1,600, loss share, no-change-water share) of land blocks are projected to the frame with gdalwarp -r average to a 1,000 m grid. Equal area, so Sum(share x 1 km2) must equal Sum(share x block area) (validate_water.py checks it).
  5. numbers for the README and the post: area of water seen more / less often (occurrence-weighted: Sum(points / 100 x area)), unchanged water, places where nothing could be computed, and the largest patches (8-neighbour groups of blocks whose gain or loss share is 0.2 or more) with their centres.
Writes data/blocks.npz, data/map_layers.npz (gain, loss, stable, alpha, frame, extent, label anchors), data/patches.csv, data/water_log.json.
Tools: gdal_translate, gdal_rasterize, gdalwarp, gdaltransform, ogr2ogr from the GDAL command-line tools on PATH; numpy.
"""
import csv, hashlib, json, math, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
GSW = DL / 'gsw_change'
LAND, LAKES = DL / 'natural_earth' / 'land' / 'ne_10m_land.zip', DL / 'natural_earth' / 'lakes' / 'ne_10m_lakes.zip'
SHA_NE = {LAND: 'e547d749445eaa0964aba76738090ec88f5e63c4585122170f98c67a7ea922dc', LAKES: '0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a'}
W, E, S, N = 28.0, 62.0, -5.0, 24.0
PIXDEG, K = 0.00025, 40                      # pixel and block (40 x 40 pixels = 0.01 degree)
BDEG = PIXDEG * K
FW, FH = int(round((E - W) / BDEG)), int(round((N - S) / BDEG))
LL, PROJ = '+proj=longlat +datum=WGS84 +no_defs', '+proj=laea +lat_0=9.5 +lon_0=45 +datum=WGS84 +units=m'
PX_M = 1000.0
COAST_BLOCKS = 3                             # blocks of 0.01 degree left out along the shore
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
TOOL = {t: shutil.which(t, path=PATH) for t in ('gdal_translate', 'gdal_rasterize', 'gdalwarp', 'gdaltransform', 'ogr2ogr')}
ENV = {'PATH': PATH, 'GDAL_PAM_ENABLED': 'NO'}
KEYS = ('stable', 'gain', 'loss', 'notwater', 'unknown', 'other', 'wgain', 'wloss', 'gain50', 'loss50')

v = np.arange(256)
LUT_GAINW = np.where((v > 100) & (v <= 200), v - 100, 0).astype(np.int16)
LUT_LOSSW = np.where(v < 100, 100 - v, 0).astype(np.int16)
LUT_FLAG = np.zeros(256, np.uint8)
LUT_FLAG[v == 100] = 1; LUT_FLAG[(v > 100) & (v <= 200)] = 2; LUT_FLAG[v < 100] = 4; LUT_FLAG[v == 253] = 8; LUT_FLAG[(v == 254) | (v == 255)] = 16; LUT_FLAG[(v > 200) & (v < 253)] = 32; LUT_FLAG[(v >= 150) & (v <= 200)] |= 64; LUT_FLAG[v <= 50] |= 128


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 24), b''):
            h.update(b)
    return h.hexdigest()


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, env=ENV, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:400]); return r


def tile_windows():
    """(name, upper-left lon, upper-left lat, xoff, yoff, width, height, block column of the cut-out in the frame, block row)"""
    out = []
    for c in (20, 30, 40, 50, 60):
        for r in (30, 20, 10, 0):
            lo0, lo1 = max(c, W), min(c + 10, E); la1, la0 = min(r, N), max(r - 10, S)       # frame part of the tile: lon lo0..lo1, lat la0..la1
            if lo1 <= lo0 or la1 <= la0: continue
            x0, x1 = round((lo0 - c) / PIXDEG), round((lo1 - c) / PIXDEG); y0, y1 = round((r - la1) / PIXDEG), round((r - la0) / PIXDEG)
            assert all(a % K == 0 for a in (x0, x1, y0, y1)), (c, r)
            out.append((f'change_{c}E_{r}Nv1_4_2021.tif', c, r, x0, y0, x1 - x0, y1 - y0, round((lo0 - W) / BDEG), round((N - la1) / BDEG)))
    return out


def count_tile(args):
    name, c, r, x0, y0, w, h = args
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / 't.bin'
        run([TOOL['gdal_translate'], '-q', '-of', 'ENVI', '-srcwin', x0, y0, w, h, GSW / name, b])
        a = np.fromfile(b, dtype=np.uint8); assert a.size == w * h, (name, a.size, w * h); a = a.reshape(h, w)
        nbr, nbc = h // K, w // K; res = {k: np.zeros((nbr, nbc), np.int32) for k in KEYS}
        step = 20                                                                                # block rows per pass
        for i in range(0, nbr, step):
            j = min(i + step, nbr); sub = a[i * K:j * K]; n = j - i
            fl = LUT_FLAG[sub].reshape(n, K, nbc, K)
            for key, bit in (('stable', 1), ('gain', 2), ('loss', 4), ('notwater', 8), ('unknown', 16), ('other', 32), ('gain50', 64), ('loss50', 128)):
                res[key][i:j] = ((fl & bit) != 0).sum(axis=(1, 3), dtype=np.int32)
            res['wgain'][i:j] = LUT_GAINW[sub].reshape(n, K, nbc, K).sum(axis=(1, 3), dtype=np.int32)
            res['wloss'][i:j] = LUT_LOSSW[sub].reshape(n, K, nbc, K).sum(axis=(1, 3), dtype=np.int32)
    return name, res


def authalic_sin(phi_deg):
    """sin of the authalic latitude on WGS 84 (area-true): q(phi) / q(pole)"""
    a_, f = 6378137.0, 1 / 298.257223563; e2 = f * (2 - f); e = math.sqrt(e2)
    phi = np.radians(np.asarray(phi_deg, float)); s = np.sin(phi)
    q = (1 - e2) * (s / (1 - e2 * s * s) - (1 / (2 * e)) * np.log((1 - e * s) / (1 + e * s)))
    qp = (1 - e2) * (1 / (1 - e2) - (1 / (2 * e)) * math.log((1 - e) / (1 + e)))
    return q / qp, a_, e2, qp


def band_area_m2(lat_top, lat_bot, dlon_deg):
    """area on the WGS 84 ellipsoid of a lat-lon band between two latitudes and dlon_deg wide (m2)"""
    st, a_, e2, qp = authalic_sin(lat_top); sb, *_ = authalic_sin(lat_bot)
    Rq2 = a_ * a_ * qp / 2                                                                      # R_q^2 = a^2 q_p / 2
    return Rq2 * np.radians(dlon_deg) * (st - sb)


def project(pts):
    r = subprocess.run([TOOL['gdaltransform'], '-s_srs', LL, '-t_srs', PROJ], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in pts), capture_output=True, text=True, env=ENV); assert r.returncode == 0, r.stderr[:300]
    out = r.stdout.strip().splitlines(); assert len(out) == len(pts)
    xy = np.array([[float(t) for t in l.split()[:2]] for l in out]); assert len(set(map(tuple, xy.round(3)))) > 1; return xy


def parse_wkt(wkt):
    parts = re.findall(r'\(\((?:[^()]|\)\s*,\s*\()*\)\)', wkt) if wkt.startswith('MULTI') else [wkt[wkt.index('('):]]
    return [[np.array([[float(v) for v in pt.split()[:2]] for pt in ring.split(',')], dtype=np.float64) for ring in re.findall(r'\(([^()]+)\)', pw)] for pw in parts]


def densify(ring, step=0.05):
    out = [ring[:1]]
    for p, q in zip(ring[:-1], ring[1:]):
        n = max(1, int(math.ceil(max(abs(q[0] - p[0]), abs(q[1] - p[1])) / step)))
        out.append(p + (q - p) * (np.arange(1, n + 1) / n)[:, None])
    return np.vstack(out)


def label_groups(mask):
    """8-neighbour groups of True blocks (small union-find on the candidate blocks); returns list of arrays of flat indices"""
    idx = np.flatnonzero(mask.ravel()); pos = {int(i): k for k, i in enumerate(idx)}; parent = list(range(len(idx)))
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for i in idx:
        r, c = divmod(int(i), FW)
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < FH and 0 <= cc < FW:
                j = rr * FW + cc
                if j in pos:
                    a, b = find(pos[int(i)]), find(pos[j])
                    if a != b: parent[a] = b
    groups = {}
    for k, i in enumerate(idx): groups.setdefault(find(k), []).append(int(i))
    return [np.array(g) for g in groups.values()]


def main():
    t0 = time.time(); log = {'frame_lon_lat': [W, S, E, N], 'blocks': [FW, FH], 'block_deg': BDEG}
    req = (GSW / 'request.txt').read_text(encoding='utf-8').splitlines()
    log['source'] = {'dataset': 'JRC Global Surface Water v1.4 (2021 edition), layer water occurrence change intensity', 'url_pattern': req[0].replace('GET ', ''), 'fetched_utc': req[1], 'record': 'Landsat 5, 7 and 8, 16 March 1984 to 31 December 2021, 30 m',
                     'epochs': '1984-1999 against 2000-2021', 'citation': 'Pekel, J.-F., Cottam, A., Gorelick, N., Belward, A. S. (2016) High-resolution mapping of global surface water and its long-term changes. Nature 540, 418-422, doi:10.1038/nature20584', 'credit': 'Source: EC JRC/Google',
                     'terms': 'Produced under the Copernicus Programme, free of charge, without restriction of use (Earth Engine catalogue page of JRC/GSW1_4, read 2026-11-21; the Copernicus Regulation itself was not opened)'}
    for p, h in SHA_NE.items(): assert sha_file(p) == h, f'{p.name} is not the file this package was built from'
    tiles = {r['name']: r for r in csv.DictReader(open(GSW / 'tiles.csv', newline='', encoding='utf-8'))}; assert len(tiles) == 20
    for n, r in tiles.items(): assert (GSW / n).stat().st_size == int(r['bytes']) and sha_file(GSW / n) == r['sha256'], n
    log['tiles'] = {n: {'bytes': int(r['bytes']), 'sha256': r['sha256'], 'last_modified': r['last_modified']} for n, r in tiles.items()}
    wins = tile_windows(); print(len(wins), 'tiles cut to the frame; blocks', FW, 'x', FH, flush=True)
    B = {k: np.zeros((FH, FW), np.int32) for k in KEYS}; covered = np.zeros((FH, FW), bool)
    with ProcessPoolExecutor(max_workers=6) as ex:
        futs = [(w, ex.submit(count_tile, w[:7])) for w in wins]
        for w, f in futs:
            name, res = f.result(); bc, br = w[7], w[8]; nr, nc = res['stable'].shape
            assert not covered[br:br + nr, bc:bc + nc].any(); covered[br:br + nr, bc:bc + nc] = True
            for k in KEYS: B[k][br:br + nr, bc:bc + nc] = res[k]
            print(f'  {name} counted ({time.time() - t0:.0f} s)', flush=True)
    assert covered.all(), 'blocks of the frame not covered by a tile'
    tot = sum(B[k] for k in ('stable', 'gain', 'loss', 'notwater', 'unknown', 'other')); assert (tot == K * K).all() and B['other'].sum() == 0, 'every pixel must be in exactly one class and no other byte value may occur'
    # ---- areas
    lat_top = N - np.arange(FH) * BDEG; lat_bot = lat_top - BDEG
    block_m2 = band_area_m2(lat_top, lat_bot, BDEG)                                                # per block, by row
    # ---- the sea mask
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); land_touch = np.zeros((FH, FW), bool); land_centre = np.zeros((FH, FW), bool)
        for src, layer in ((LAND, 'ne_10m_land'), (LAKES, 'ne_10m_lakes')):
            for tag, extra in (('t', ['-at']), ('c', [])):
                out = td / f'{layer}_{tag}.bin'
                run([TOOL['gdal_rasterize'], '-q', '-burn', 1, '-ot', 'Byte', '-of', 'ENVI', '-init', 0, '-te', W, S, E, N, '-ts', FW, FH, *extra, '-l', layer, f'/vsizip/{src}', out])
                m = np.fromfile(out, dtype=np.uint8).reshape(FH, FW).astype(bool)
                if tag == 't': land_touch |= m
                else: land_centre |= m
    # inland water only: leave out every block within 3 blocks (about 3 km) of a block whose centre is neither land nor lake. The shore strip is mostly tide, surf and moving sand bars, and it is not the subject of this map.
    sea_centre = ~land_centre; pad = np.pad(sea_centre, COAST_BLOCKS, constant_values=False); near_sea = np.zeros_like(sea_centre)
    for dr in range(2 * COAST_BLOCKS + 1):
        for dc in range(2 * COAST_BLOCKS + 1): near_sea |= pad[dr:dr + FH, dc:dc + FW]
    inland = land_touch & ~near_sea
    log['land_blocks_touch'], log['land_blocks_centre'], log['inland_blocks'], log['coast_strip_blocks_left_out'] = int(land_touch.sum()), int(land_centre.sum()), int(inland.sum()), int((land_touch & near_sea).sum()); log['coast_strip_width_blocks'] = COAST_BLOCKS
    # ---- totals (land blocks, those the land or a lake touches)
    px_m2 = (block_m2 / (K * K))[:, None]                                                         # area of one pixel in each block row
    def km2(counts, mask=None):
        a = counts.astype(np.float64) * px_m2 / 1e6
        return float(a[mask].sum() if mask is not None else a.sum())
    gain_km2 = km2(B['wgain'] / 100.0, inland); loss_km2 = km2(B['wloss'] / 100.0, inland)
    log['totals'] = {'frame_area_km2': float(block_m2.sum() * FW / 1e6), 'inland_block_area_km2': float((block_m2[:, None] * inland).sum() / 1e6),
                     'gain_weighted_km2': gain_km2, 'loss_weighted_km2': loss_km2, 'net_weighted_km2': gain_km2 - loss_km2,
                     'no_change_water_km2': km2(B['stable'], inland), 'gain_pixels_km2': km2(B['gain'], inland), 'loss_pixels_km2': km2(B['loss'], inland),
                     'not_water_km2': km2(B['notwater'], inland), 'no_value_254_255_km2': km2(B['unknown'], inland),
                     'ever_water_km2': km2(B['stable'] + B['gain'] + B['loss'], inland), 'gain_50_points_or_more_km2': km2(B['gain50'], inland), 'loss_50_points_or_more_km2': km2(B['loss50'], inland)}
    unk = B['unknown'][inland]; log['totals']['blocks_with_no_value_pixels'] = int((unk > 0).sum())
    # ---- projection of the share layers
    sh = {'gain': B['wgain'] / 100.0 / (K * K), 'loss': B['wloss'] / 100.0 / (K * K), 'stable': B['stable'] / float(K * K)}
    sh = {k: np.where(inland, a, 0).astype(np.float32) for k, a in sh.items()}
    edge = [(x, S) for x in np.arange(W, E, 0.1)] + [(E, y) for y in np.arange(S, N, 0.1)] + [(x, N) for x in np.arange(E, W, -0.1)] + [(W, y) for y in np.arange(N, S, -0.1)]
    frame = project(edge); xmin, xmax, ymin, ymax = [float(t) for t in (frame[:, 0].min(), frame[:, 0].max(), frame[:, 1].min(), frame[:, 1].max())]
    x0, y0 = math.floor(xmin / PX_M) * PX_M, math.floor(ymin / PX_M) * PX_M; MW_, MH_ = int(math.ceil((xmax - x0) / PX_M)), int(math.ceil((ymax - y0) / PX_M)); x1, y1 = x0 + MW_ * PX_M, y0 + MH_ * PX_M
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); names = ['gain', 'loss', 'stable']
        (td / 'in.bin').write_bytes(b''.join(sh[k].astype('<f4').tobytes() for k in names))
        (td / 'in.hdr').write_text(f'ENVI\nsamples = {FW}\nlines = {FH}\nbands = 3\nheader offset = 0\nfile type = ENVI Standard\ndata type = 4\ninterleave = bsq\nbyte order = 0\n', encoding='utf-8')
        run([TOOL['gdal_translate'], '-q', '-of', 'GTiff', '-a_srs', 'EPSG:4326', '-a_ullr', W, N, E, S, td / 'in.bin', td / 'in.tif'])
        run([TOOL['gdalwarp'], '-q', '-overwrite', '-s_srs', 'EPSG:4326', '-t_srs', PROJ, '-te', x0, y0, x1, y1, '-tr', PX_M, PX_M, '-r', 'average', '-ot', 'Float32', '-dstalpha', '-et', '0', '-wo', 'SAMPLE_GRID=YES', '-wo', 'SAMPLE_STEPS=100', '-of', 'ENVI', td / 'in.tif', td / 'out.bin'])
        wp = np.fromfile(td / 'out.bin', dtype=np.float32).reshape(4, MH_, MW_)
    assert float(wp[3].max()) == 255.0, 'GDAL writes the alpha band of a Float32 warp as 0 or 255'
    alpha = wp[3] / 255.0; layers = {k: wp[i] for i, k in enumerate(names)}
    log['map'] = {'pixel_m': PX_M, 'size': [MW_, MH_], 'extent_m': [x0, x1, y0, y1], 'alpha_mean': float(alpha.mean())}
    for k in names:                                                                               # divide by alpha at the frame edge, where the average covers part of a pixel
        a = np.where(alpha > 0.5, layers[k] / np.maximum(alpha, 1e-6), 0).astype(np.float32); layers[k] = np.clip(a, 0, 1).astype(np.float32)
    # ---- label anchors on the map (sea names only)
    anchors = {'Red Sea': (38.9, 19.8), 'Gulf of Aden': (48.0, 12.6), 'Arabian Sea': (57.0, 15.8), 'Persian Gulf': (53.7, 24.0)}
    anc_xy = project(list(anchors.values()))
    # ---- Natural Earth land, cut to the frame plus a margin, edges densified to 0.05 degree, projected (the coast and the land colour; nothing else of it is drawn)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); run([TOOL['ogr2ogr'], '-q', '-f', 'CSV', td / 'land.csv', f'/vsizip/{LAND}/ne_10m_land.shp', '-clipsrc', W - 1.5, S - 1.5, E + 1.5, N + 1.5, '-lco', 'GEOMETRY=AS_WKT'])
        csv.field_size_limit(10 ** 9); lrows = list(csv.DictReader(open(td / 'land.csv', newline='', encoding='utf-8')))
    rings = []
    for r in lrows:
        for poly in parse_wkt(r['WKT']):
            for ring in poly: rings.append(densify(ring))
    allpts = np.vstack(rings); allxy = project([tuple(q) for q in allpts]); off = np.cumsum([0] + [len(r) for r in rings])
    log['land'] = {'features': len(lrows), 'rings': len(rings), 'vertices': int(off[-1])}
    # ---- patches of the largest gain and loss
    patches = []
    cx = lambda c: W + (c + 0.5) * BDEG; cy = lambda r: N - (r + 0.5) * BDEG
    for kind, share in (('gain', sh['gain']), ('loss', sh['loss'])):
        for g in label_groups((share >= 0.2) & inland):
            r, c = np.divmod(g, FW); w_ = share.ravel()[g] * block_m2[r]; area = float(w_.sum() / 1e6)
            if area < 5: continue
            patches.append((kind, area, float((cx(c) * w_).sum() / w_.sum()), float((cy(r) * w_).sum() / w_.sum()), len(g)))
    patches.sort(key=lambda t: (t[0], -t[1]))
    with open(DATA / 'patches.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n'); w.writerow(['kind', 'weighted_area_km2', 'centre_lon', 'centre_lat', 'blocks'])
        for p in patches: w.writerow([p[0], f'{p[1]:.1f}', f'{p[2]:.3f}', f'{p[3]:.3f}', p[4]])
    log['patches'] = {'gain_patches_5km2_or_more': sum(1 for p in patches if p[0] == 'gain'), 'loss_patches_5km2_or_more': sum(1 for p in patches if p[0] == 'loss')}
    np.savez_compressed(DATA / 'blocks.npz', **{k: B[k] for k in KEYS}, land_touch=land_touch, inland=inland, land_centre=land_centre, block_m2=block_m2, frame_box=np.array([W, S, E, N]))
    np.savez_compressed(DATA / 'map_layers.npz', gain=layers['gain'], loss=layers['loss'], stable=layers['stable'], alpha=alpha.astype(np.float32), frame_xy=frame, extent=np.array([x0, x1, y0, y1]), pixel_m=np.array(PX_M), anchor_names=np.array(list(anchors)), anchor_xy=anc_xy, land_xy=allxy, land_off=off)
    print(f'{time.time() - t0:.0f} s', flush=True)
    (DATA / 'water_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps(log, indent=1))


if __name__ == '__main__':
    main()
