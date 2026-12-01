"""#30DayMapChallenge 2026 | Day 28: Feeling | How hot the ground gets in East Africa. Step 3: checks. Network (about 65 small requests, no login).   ../../.venv/bin/python -I validate_lst.py

Six checks; make_map.py refuses to run unless all six passed (data/validation_log.json).
 1. Files. Every downloaded file has the SHA-256 of its list; the colour map and the layer description, fetched again, are byte-identical; the service's own list of layers (WMTS capabilities) names this layer with months up to at least December 2025,
    on the "2km" grid, with the colour map that was used.
 2. The pictures are the stored pictures. For every month, five of the twenty map tiles of the service that cover the frame (chosen with a fixed seed) are fetched from the TILE service and compared pixel for pixel with the picture that fetch_lst.py
    got from the MAP service: they must be identical (so nothing was resampled or recoloured on the way).
 3. Colours to temperatures, a second routine. Every colour in the twelve pictures is one of the colour map's; the steps are 0.6 K; a table lookup written apart from prepare_lst.py gives the same temperatures; no pixel sits in an open end step.
 4. A second NASA product. The same months of layer MODIS_Aqua_L3_Land_Surface_Temp_Monthly_CMG_Day_TES (product MYD21C3: same instrument and satellite, another method) are decoded and the hottest month is taken by the same rule.
    PASS means the two show the same PATTERN (correlation 0.9 or more for the hottest-month map and for every month). The LEVEL differs and is reported, not passed: how many degrees the second product reads higher (the map's note says so).
 5. The pictures sit where the land is. Natural Earth's land, drawn onto the picture grid: at least 98 % of the land pixels more than three pixels inside the coast have a value and at most 1 % of the sea pixels more than three pixels off the
    coast have one. Position: the product has values over lakes, and by day lakes are cooler than their shores. Of the 49 shifts of the picture by up to three pixels each way, the one that makes Natural Earth's lakes coolest against their shores
    must be within one pixel of no shift (a picture pixel is about 2 km, a data cell about 5.6 km). (The coast is no use for this: the product's cells reach past the coastline, mostly on the long east-facing coasts.)
    The lake pixels left out of the numbers by prepare_lst.py against the lakes drawn here by another routine (Pillow, which also colours the outline): they may differ on shoreline pixels; away from a shoreline pixel at most 0.5 % of the lake pixels may differ.
 6. The numbers again, by another route (lakes left out): exact areas of the pixels on the sphere (not the cosine of the middle latitude), percentiles from a count per temperature step; the shares, the hottest and coolest pixel, the months and the seven places.
"""
import csv, hashlib, io, json, math, random, re, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
DL, DATA, IN = ROOT / 'downloads', ROOT / 'data', ROOT / 'inputs'; LST, TES = DL / 'gibs_lst', DL / 'gibs_tes'
UA = 'personal-map-script/1.0'; sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); shab = lambda b: hashlib.sha256(b).hexdigest()
def get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r: return r.read()
        except Exception as e: print('  retry', k + 1, repr(e)[:80], flush=True); time.sleep(5 * 2 ** k)
    raise SystemExit('gave up on ' + url)
G = json.loads((LST / 'grid.json').read_text(encoding='utf-8')); RES = G['degrees_per_pixel']; BW, BS, BE, BN = G['box_west_south_east_north']; WID, HEI = G['width'], G['height']; C0, R0 = G['first_column'], G['first_row']; LAYER = G['layer']
L = json.loads((DATA / 'lst_log.json').read_text(encoding='utf-8')); Z = np.load(DATA / 'lst.npz'); M, HOT, WHEN, CNT = Z['months'], Z['hottest'], Z['month'], Z['count']
log = {'checks_done': 0, 'passed': False, 'checks': {}}
def done(n, name, **kw): log['checks'][str(n)] = {'name': name, **kw}; log['checks_done'] = n; print(f'check {n} passed: {name}', json.dumps(kw)[:420], flush=True)

# ---------------------------------------------------------------- 1. files
files = {r['file']: r for r in csv.DictReader(open(LST / 'files.csv', newline='', encoding='utf-8'))}; tfiles = {r['file']: r for r in csv.DictReader(open(TES / 'files.csv', newline='', encoding='utf-8'))}
for n, r in files.items(): assert sha(LST / n) == r['sha256'] and (LST / n).stat().st_size == int(r['bytes']), n
for n, r in tfiles.items(): assert sha(TES / n) == r['sha256'], n
assert len(files) == 14 and len(tfiles) == 13
again = {n: shab(get(files[n]['source'])) == files[n]['sha256'] for n in ('colormap.xml', 'layer.json')}; assert all(again.values()), again
caps = get('https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/WMTSCapabilities.xml').decode('utf-8')
def layer_block(name):
    i = caps.find(f'<ows:Identifier>{name}</ows:Identifier>'); assert i > 0, name; return caps[caps.rfind('<Layer>', 0, i):caps.find('</Layer>', i)]
info = {}
for name in (LAYER, 'MODIS_Aqua_L3_Land_Surface_Temp_Monthly_CMG_Day_TES'):
    b = layer_block(name); rng = re.findall(r'<Value>([^<]*)</Value>', b); first, last = rng[0].split('/')[0], rng[-1].split('/')[1]; assert first <= '2025-01-01' and last >= '2025-12-01', rng
    assert re.findall(r'<TileMatrixSet>([^<]*)</TileMatrixSet>', b) == ['2km'] and 'colormaps/v1.3/MODIS_Land_Surface_Temp.xml' in b and '<Format>image/png</Format>' in b; info[name] = {'months': rng, 'title': re.search(r"<ows:Title[^>]*>([^<]*)<", b).group(1)}
tm = caps[caps.find('<ows:Identifier>2km</ows:Identifier>'):]; tm5 = re.search(r'<TileMatrix><ows:Identifier>5</ows:Identifier><ScaleDenominator>([\d.]+)</ScaleDenominator><TopLeftCorner>-180 90</TopLeftCorner><TileWidth>512</TileWidth><TileHeight>512</TileHeight><MatrixWidth>40</MatrixWidth><MatrixHeight>20</MatrixHeight>', tm[:3000]); assert tm5
assert abs(360 / (40 * 512) - RES) < 1e-12                                        # level 5 of the "2km" grid: 40 x 20 tiles of 512 pixels, 0.017578125 degrees a pixel
done(1, 'files, colour map, layer list', files=len(files) + len(tfiles), fetched_again_identical=again, layers=info)

# ---------------------------------------------------------------- 2. the map service's pictures against the tile service's tiles
rows_t = range(R0 // 512, (R0 + HEI - 1) // 512 + 1); cols_t = range(C0 // 512, (C0 + WID - 1) // 512 + 1); tiles = [(r, c) for r in rows_t for c in cols_t]; assert len(tiles) == 20, len(tiles)
rnd = random.Random(28); cmp = []; CHK = DL / 'gibs_tiles_check'; CHK.mkdir(exist_ok=True)
for m in range(1, 13):
    pic = np.asarray(Image.open(LST / f'lst_2025-{m:02d}.png').convert('RGBA'))
    for (tr, tc) in rnd.sample(tiles, 5):
        p = CHK / f'tile_2025-{m:02d}_{tr}_{tc}.png'
        if not p.exists(): p.write_bytes(get(f'https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/{LAYER}/default/2025-{m:02d}-01/2km/5/{tr}/{tc}.png')); time.sleep(0.4)
        t = np.asarray(Image.open(p).convert('RGBA')); assert t.shape == (512, 512, 4), t.shape
        ra, rb = max(tr * 512, R0), min(tr * 512 + 512, R0 + HEI); ca, cb = max(tc * 512, C0), min(tc * 512 + 512, C0 + WID)
        a = pic[ra - R0:rb - R0, ca - C0:cb - C0]; b = t[ra - tr * 512:rb - tr * 512, ca - tc * 512:cb - tc * 512]
        vis = (a[..., 3] != 0) | (b[..., 3] != 0); same = (a[..., 3] == b[..., 3]) & ((a[..., :3] == b[..., :3]).all(axis=2) | (a[..., 3] == 0)); nbad = int((~same).sum())
        cmp.append({'month': m, 'tile': [tr, tc], 'pixels': int(a.shape[0] * a.shape[1]), 'with_a_value': int(vis.sum()), 'different': nbad})
assert sum(c['different'] for c in cmp) == 0, [c for c in cmp if c['different']][:5]
assert sum(c['with_a_value'] for c in cmp) > 2_000_000
done(2, 'map-service pictures equal the tile service', tiles_compared=len(cmp), pixels=sum(c['pixels'] for c in cmp), pixels_with_a_value=sum(c['with_a_value'] for c in cmp), different=0)

# ---------------------------------------------------------------- 3. colours to temperatures, second routine (a table of 2^24 colours)
x = (LST / 'colormap.xml').read_text(encoding='utf-8'); ent = re.findall(r'<ColorMapEntry rgb="(\d+),(\d+),(\d+)" transparent="(\w+)" sourceValue="[^"]*"(?: value="\[([\d.]+),([\d.]+)\)")?(?: nodata="true")? ref="(\d+)"/>', x)
assert len(ent) == 253 and x.count('<ColorMapEntry') == 253
tab = np.full(1 << 24, np.nan, np.float32); known = np.zeros(1 << 24, bool); openend = np.zeros(1 << 24, bool); edges = []
for r_, g_, b_, tr_, lo, hi, ref in ent:
    k = (int(r_) << 16) | (int(g_) << 8) | int(b_); assert not known[k], 'a colour stands for two steps'; known[k] = True
    if tr_ == 'true': continue
    if int(ref) in (1, 252): openend[k] = True; continue
    tab[k] = (float(lo) + float(hi)) / 2 - 273.15; edges.append((float(lo), float(hi)))
edges.sort(); assert len(edges) == 250 and abs(edges[0][0] - 200.0) < 1e-6 and abs(edges[-1][1] - 350.0) < 1e-6 and all(abs(h - l - 0.6) < 1e-6 for l, h in edges) and all(abs(a[1] - b[0]) < 1e-6 for a, b in zip(edges, edges[1:]))
def decode(p):
    a = np.asarray(Image.open(p).convert('RGBA')); assert a.shape == (HEI, WID, 4); k = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]; vis = a[..., 3] != 0
    assert set(np.unique(a[..., 3]).tolist()) <= {0, 255} and known[k[vis]].all(), p.name; t = tab[k].copy(); t[~vis] = np.nan; return t, int(openend[k[vis]].sum()), int(np.unique(k[vis]).size)
M2 = []; n_open = 0; ncol = []
for m in range(1, 13): t, no, nc = decode(LST / f'lst_2025-{m:02d}.png'); M2.append(t); n_open += no; ncol.append(nc)
M2 = np.stack(M2); assert n_open == 0 and np.array_equal(np.isfinite(M2), np.isfinite(M)) and float(np.nanmax(np.abs(M2 - M))) < 1e-3
done(3, 'colours decoded by a second routine', steps=250, step_K=0.6, colours_used_per_month=[min(ncol), max(ncol)], pixels_in_open_end_steps=0, largest_difference_from_prepare=float(np.nanmax(np.abs(M2 - M))))

# ---------------------------------------------------------------- 4. the second product (MYD21C3, the "TES" method): same pattern? how far apart?
T = []
for m in range(1, 13): t, no, nc = decode(TES / f'tes_2025-{m:02d}.png'); T.append(t)
T = np.stack(T); lat = BN - (np.arange(HEI) + 0.5) * RES; lon = BW + (np.arange(WID) + 0.5) * RES; W_, S_, E_, N_ = G['frame']; inframe = ((lat >= S_) & (lat <= N_))[:, None] & ((lon >= W_) & (lon <= E_))[None, :]
wcos = np.cos(np.radians(lat))[:, None] * np.ones((1, WID))
def wcorr(a, b, w): ma, mb = np.average(a, weights=w), np.average(b, weights=w); return float(np.average((a - ma) * (b - mb), weights=w) / math.sqrt(np.average((a - ma) ** 2, weights=w) * np.average((b - mb) ** 2, weights=w)))
def wmed(v, w): o = np.argsort(v); cw = np.cumsum(w[o]); return float(v[o][np.searchsorted(cw, 0.5 * cw[-1])])
monthly = []
for m in range(12):
    ok = inframe & np.isfinite(T[m]) & np.isfinite(M[m]); d = (T[m] - M[m])[ok]; w = wcos[ok]; monthly.append({'month': m + 1, 'pixels': int(ok.sum()), 'correlation': round(wcorr(T[m][ok], M[m][ok], w), 3), 'median_difference_c': round(wmed(d, w), 1), 'mean_difference_c': round(float(np.average(d, weights=w)), 2)})
th = np.isfinite(T); tc = th.sum(axis=0); THOT = np.where(tc >= 9, np.where(th, T, -999.0).max(axis=0), np.nan); TWHEN = np.where(th, T, -999.0).argmax(axis=0) + 1
ok = inframe & np.isfinite(THOT) & np.isfinite(HOT); d = (THOT - HOT)[ok]; w = wcos[ok]; o = np.argsort(d); cw = np.cumsum(w[o]); q = lambda f: float(d[o][np.searchsorted(cw, f * cw[-1])])
second = {'layer': 'MODIS_Aqua_L3_Land_Surface_Temp_Monthly_CMG_Day_TES', 'product': 'MYD21C3 V061', 'pixels_compared': int(ok.sum()), 'pixels_only_in_the_map_layer': int((inframe & np.isfinite(HOT) & ~np.isfinite(THOT)).sum()), 'pixels_only_in_the_second': int((inframe & ~np.isfinite(HOT) & np.isfinite(THOT)).sum()),
          'correlation_hottest_month': round(wcorr(THOT[ok], HOT[ok], w), 3), 'second_minus_map_c': {'median': round(q(0.5), 1), 'mean': round(float(np.average(d, weights=w)), 2), 'p05': round(q(0.05), 1), 'p25': round(q(0.25), 1), 'p75': round(q(0.75), 1), 'p95': round(q(0.95), 1)},
          'share_where_the_second_is_higher_pct': round(100 * float(w[d > 0].sum() / w.sum()), 1), 'same_hottest_month_pct': round(100 * float(w[(TWHEN == WHEN)[ok]].sum() / w.sum()), 1),
          'median_hottest_month_c': {'map_layer': round(wmed(HOT[ok], w), 1), 'second': round(wmed(THOT[ok], w), 1)}, 'highest_c': {'map_layer': round(float(HOT[ok].max()), 1), 'second': round(float(THOT[ok].max()), 1)}, 'by_month': monthly}
pl = {}
for nm, (la, lo) in {'Hargeisa': (9.560022, 44.06531), 'Berbera': (10.43555, 45.016415)}.items(): r_, c_ = int((BN - la) / RES), int((lo - BW) / RES); pl[nm] = {'map_layer_c': round(float(HOT[r_, c_]), 1), 'second_c': round(float(THOT[r_, c_]), 1)}
second['places'] = pl
assert second['correlation_hottest_month'] >= 0.9 and min(x_['correlation'] for x_ in monthly) >= 0.9, (second['correlation_hottest_month'], [x_['correlation'] for x_ in monthly])
done(4, 'a second NASA product shows the same pattern; the level differs and is reported', **second)

# ---------------------------------------------------------------- 5. the pictures sit where the land and the lakes are
z = np.load(IN / 'geometry.npz'); assert sha(IN / 'geometry.npz').startswith('4e1f98362d5d7436')
R, LON0, LAT0 = 6371.0, 37.5, 3.0; kx = R * 1000 * math.cos(math.radians(LAT0))
def to_px(xy): lo = LON0 + np.degrees(xy[:, 0].astype(float) / kx); la = np.degrees(xy[:, 1].astype(float) / (R * 1000)); return np.column_stack([(lo - BW) / RES - 0.5, (BN - la) / RES - 0.5])      # Pillow's drawing coordinates count pixel centres
landim = Image.new('L', (WID, HEI), 0); dr = ImageDraw.Draw(landim)
for i_ in range(len(z['land_off']) - 1): dr.polygon([tuple(p_) for p_ in to_px(z['land_xy'][z['land_off'][i_]:z['land_off'][i_ + 1]])], fill=255)
lakeim = Image.new('L', (WID, HEI), 0); dr = ImageDraw.Draw(lakeim)
for want_hole in (False, True):
    for i_ in range(len(z['lake_off']) - 1):
        if bool(z['lake_hole'][i_]) == want_hole: dr.polygon([tuple(p_) for p_ in to_px(z['lake_xy'][z['lake_off'][i_]:z['lake_off'][i_ + 1]])], fill=0 if want_hole else 255)
land = np.asarray(landim) > 0; lake2 = np.asarray(lakeim) > 0; inner = (np.asarray(landim.filter(ImageFilter.MinFilter(7))) > 0) & inframe; sea = ~(np.asarray(landim.filter(ImageFilter.MaxFilter(7))) > 0) & inframe; val = np.isfinite(HOT); anyval = CNT > 0
land_with = 100 * float(val[inner].mean()); sea_with = 100 * float(anyval[sea].mean())
LAKE = Z['lake']; lake_px = int(LAKE.sum()); lake_diff = int((LAKE != lake2).sum())                # prepare's lake pixels (centre in the polygon, exact) against the lakes drawn here by Pillow (which also colours the outline)
Lim = Image.fromarray((LAKE * 255).astype(np.uint8)); shore = (np.asarray(Lim.filter(ImageFilter.MaxFilter(3))) > 0) & ~(np.asarray(Lim.filter(ImageFilter.MinFilter(3))) > 0); lake_diff_off_shore = int(((LAKE != lake2) & ~shore).sum())     # differences that are not on a shoreline pixel
nm_ = np.isfinite(M).sum(axis=0); ann = np.where(nm_ > 0, np.nansum(M, axis=0) / np.maximum(nm_, 1), np.nan)                                                                    # the mean of the year: lakes are cooler than their shores by day
ring = (np.asarray(lakeim.filter(ImageFilter.MaxFilter(13))) > 0) & ~lake2 & np.isfinite(ann); lk = lake2 & np.isfinite(ann); contrast = {}
for dy in range(-3, 4):
    for dx in range(-3, 4): a_ = np.roll(np.roll(ann, -dy, axis=0), -dx, axis=1); contrast[(dy, dx)] = float(np.nanmean(a_[lk]) - np.nanmean(a_[ring]))                         # the picture moved by (dy, dx) pixels under the lakes
best = min(contrast, key=contrast.get)
assert land_with >= 98.0 and sea_with <= 1.0 and abs(best[0]) <= 1 and abs(best[1]) <= 1 and lake_diff_off_shore <= 0.005 * lake_px, (land_with, sea_with, best, lake_diff, lake_diff_off_shore, lake_px)
done(5, 'the pictures sit on the land and the lakes of Natural Earth (to within one picture pixel, about 2 km)', inner_land_pixels=int(inner.sum()), inner_land_with_a_value_pct=round(land_with, 3), sea_pixels_more_than_3_pixels_off_the_coast=int(sea.sum()),
     of_them_with_a_value=int((anyval & sea).sum()), of_them_with_a_value_pct=round(sea_with, 3), pixels_with_a_value_outside_natural_earth_land=int((anyval & ~land & inframe).sum()), land_pixels_without_a_value=int((land & ~anyval & inframe).sum()),
     lake_pixels=lake_px, lake_pixels_that_differ_between_the_two_routines=lake_diff, of_them_not_on_a_shoreline_pixel=lake_diff_off_shore, lakes_cooler_than_their_shores_by_c={'unshifted': round(-contrast[(0, 0)], 3), 'best': round(-contrast[best], 3)}, best_shift_rows_columns=list(best))

# ---------------------------------------------------------------- 6. the numbers by another route
RE = 6371.0088; edge = np.radians(BN - np.arange(HEI + 1) * RES); area_row = RE ** 2 * math.radians(RES) * (np.sin(edge[:-1]) - np.sin(edge[1:])); A = area_row[:, None] * np.ones((1, WID))        # exact area of every pixel on the sphere, km2
ok = inframe & np.isfinite(HOT) & (CNT >= 9) & ~LAKE; v = HOT[ok].astype(np.float64); a = A[ok]; tot = a.sum()
assert int((inframe & np.isfinite(HOT) & LAKE).sum()) == L['frame']['lake_pixels_left_out']
steps = np.round((v + 273.15 - 200.3) / 0.6).astype(int); assert np.abs((200.3 + 0.6 * steps - 273.15) - v).max() < 1e-3; hist = np.bincount(steps, weights=a, minlength=251); cum = np.cumsum(hist) / tot
pct = lambda f: round(200.3 + 0.6 * int(np.searchsorted(cum, f)) - 273.15, 3)                # the middle of the step, unrounded (prepare rounds a 32-bit value to one decimal, so the two may differ by 0.05)
mine = {'median': pct(0.5), 'p05': pct(0.05), 'p25': pct(0.25), 'p75': pct(0.75), 'p95': pct(0.95), 'min': round(float(v.min()), 1), 'max': round(float(v.max()), 1)}; theirs = L['hottest_month_c']
for k_ in mine: assert abs(mine[k_] - theirs[k_]) < 0.06, (k_, mine[k_], theirs[k_])               # a step is 0.6: one step off would show
shares = {f'{t}_or_more': round(100 * float(a[v >= t].sum() / tot), 2) for t in (30, 40, 45, 50, 55, 60)}
for k_, s in shares.items(): assert abs(s - theirs['share_of_land_pct'][k_]) < 0.06, (k_, s, theirs['share_of_land_pct'][k_])
which = {str(k_): round(100 * float(A[ok & (WHEN == k_)].sum() / tot), 2) for k_ in range(1, 13)}
for k_, s in which.items(): assert abs(s - L['hottest_month_which'][k_]) < 0.06, (k_, s)
assert abs(tot / L['frame']['land_area_km2_kept'] - 1) < 0.002 and int(ok.sum()) == L['frame']['pixels_kept_9_months_or_more'], (tot, L['frame'])
i = int(np.argmax(np.where(ok, HOT, -np.inf))); r_, c_ = divmod(i, WID); hp = L['hottest_pixel']; assert abs(lat[r_] - hp['lat']) < 1e-3 and abs(lon[c_] - hp['lon']) < 1e-3 and abs(float(HOT[r_, c_]) - hp['c']) < 0.06 and int(WHEN[r_, c_]) == hp['month']
i = int(np.argmin(np.where(ok, HOT, np.inf))); r_, c_ = divmod(i, WID); cp = L['coolest_pixel']; assert abs(lat[r_] - cp['lat']) < 1e-3 and abs(lon[c_] - cp['lon']) < 1e-3 and abs(float(HOT[r_, c_]) - cp['c']) < 0.06
PLACES = {'Hargeisa': (9.560022, 44.06531), 'Berbera': (10.43555, 45.016415), 'Addis Ababa': (9.035256, 38.698059), 'Nairobi': (-1.283347, 36.816657), 'Mogadishu': (2.068627, 45.364732), 'Djibouti': (11.595014, 43.148002), 'Kampala': (0.316659, 32.583324)}
pchk = {}
for nm, (la, lo) in PLACES.items():
    r_, c_ = int(np.argmin(np.abs(lat - la))), int(np.argmin(np.abs(lon - lo))); col = M2[:, r_, c_]; hv = float(np.nanmax(col)); hm = int(np.nanargmax(col)) + 1; p = L['places'][nm]
    assert abs(hv - p['hottest_month_c']) < 0.06 and hm == p['month'] and abs(float(np.nanmin(col)) - p['coolest_month_c']) < 0.06 and int(np.isfinite(col).sum()) == p['months_with_a_value'], (nm, hv, hm, p); pchk[nm] = [round(hv, 1), hm]
done(6, 'numbers recounted', land_area_km2=round(float(tot), 0), percentiles=mine, shares=shares, hottest_month_which=which, places=pchk)
log['passed'] = True
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print('ALL 6 CHECKS PASSED')
