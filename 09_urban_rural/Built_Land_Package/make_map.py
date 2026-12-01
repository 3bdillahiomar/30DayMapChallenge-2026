"""#30DayMapChallenge 2026 | Day 9: Urban-rural | The built land. Version 1.

Where is the country's built-up surface: inside its 39 GHSL urban centres, or spread across everything else? Every 100 m cell of the GHS-BUILT-S R2023A 2025 raster is
counted once: inside an urban centre (amber) or elsewhere (teal). The land is tinted by distance from the edge of the nearest centre (5, 20 and 50 km).
Brightness shows how much of each ~600 m block is built; it is stretched (square root) so thin settlement shows, so it is not linear.

Reads data/ (made by prepare_data.py): grid_100m.npz, urban_centres_mollweide.geojson, prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Built_Land_Day09_UrbanRural_v1.png, Built_Land_By_Distance.csv, Built_Land_Urban_Centres.csv and Built_Land_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Built_Land_Day09_UrbanRural_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '09', 'URBAN-RURAL'
FB = 6                                                              # 100 m cells per display block (600 m, about one pixel at 300 dpi); the same at every dpi so that the 300 and 600 dpi versions look alike
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F', amber='#F4B860', coral='#F0836B')   # Day 3 v4 'neutral'
LAND = {0: '#2B2E2F', 4: '#323B3D', 3: '#3A484B', 2: '#455B5D', 1: '#455B5D'}                                                              # land tint by distance band
OUT_LO, OUT_HI = np.array([0x3A, 0x8C, 0x8A]) / 255, np.array([0xCF, 0xFF, 0xF0]) / 255                                                   # built-up outside the centres: teal
IN_LO, IN_HI = np.array([0xF4, 0xB8, 0x60]) / 255, np.array([0xFF, 0xF1, 0xD6]) / 255                                                      # built-up inside a centre: amber to cream
REF_OUT, REF_IN, GAMMA = 0.02, 0.40, 0.5                                                                                                   # built share of a block that gives full brightness; stretch
BAND_LABEL = {1: 'Inside an urban centre', 2: 'Within 5 km of one', 3: '5 to 20 km away', 4: '20 to 50 km away', 0: 'Over 50 km away'}
KM_PER_IN = 176.0

# ---------------------------------------------------------------- data and numbers
g = np.load(DATA / 'grid_100m.npz')
built, cls, ucid = g['built'], g['cls'], g['ucid']
x0, y_top, cell = float(g['x0']), float(g['y_top']), float(g['cell'])
H, W = built.shape
valid = built != 65535
b = np.where(valid, built, 0).astype(np.uint32)
fc = json.loads((DATA / 'urban_centres_mollweide.geojson').read_text(encoding='utf-8'))
log = json.loads((DATA / 'prepare_log.json').read_text())
feats = fc['features']; NUC = len(feats)
assert NUC == 39 and (H, W) == (log['grid']['rows'], log['grid']['cols'])
CELL_KM2, CELL_M2 = (cell / 1000) ** 2, cell * cell

land_cells = int(valid.sum()); land_km2 = land_cells * CELL_KM2
built_m2 = int(b.sum(dtype=np.uint64)); built_km2 = built_m2 / 1e6
rows = []
for k in (1, 2, 3, 4, 0):
    m = valid & (cls == k)
    n, s = int(m.sum()), int(b[m].sum(dtype=np.uint64))
    rows.append(dict(code=k, band=BAND_LABEL[k], land_km2=n * CELL_KM2, land_pct=100 * n / land_cells, built_km2=s / 1e6, built_pct=100 * s / built_m2, built_pct_of_band_land=100 * s / (n * CELL_M2)))
assert abs(sum(r['land_km2'] for r in rows) - land_km2) < 1e-6 and abs(sum(r['built_pct'] for r in rows) - 100) < 1e-9
inside, outside_pct = rows[0], 100 - rows[0]['built_pct']
per_uc_built = np.bincount(ucid.ravel(), weights=b.ravel(), minlength=NUC + 1)
per_uc_cells = np.bincount(ucid[valid], minlength=NUC + 1)
assert abs(per_uc_built[1:].sum() - inside['built_km2'] * 1e6) < 1e-3 and int(per_uc_cells[1:].sum()) == int((valid & (cls == 1)).sum())
ucs = []
for f in feats:
    p, k = f['properties'], f['properties']['uc_id']
    ucs.append(dict(uc_id=k, name=p['gc_ucn_mai'], layer_area_km2=p['gc_uca_km2'], grid_area_km2=per_uc_cells[k] * CELL_KM2, built_km2=per_uc_built[k] / 1e6,
                    built_pct_of_centre=100 * per_uc_built[k] / max(1, per_uc_cells[k] * CELL_M2), built_pct_of_all=100 * per_uc_built[k] / built_m2, population_ghsl=p['gc_pop_tot'],
                    geom=f['geometry']))
top = sorted(ucs, key=lambda u: -u['built_km2'])[:8]
top8_pct = sum(u['built_pct_of_all'] for u in top)
print(f"land {land_km2:,.0f} km2; built {built_km2:.1f} km2; inside the {NUC} centres {inside['built_km2']:.1f} km2 = {inside['built_pct']:.1f}% of the built land on {inside['land_pct']:.2f}% of the land")
for r in rows:
    print(f"  {r['band']:24s} land {r['land_pct']:6.2f}%  built {r['built_pct']:5.1f}%  ({r['built_km2']:6.1f} km2)  built share of its land {r['built_pct_of_band_land']:.2f}%")
print('  top 8:', [(u['name'], round(u['built_pct_of_all'], 1)) for u in top], f'= {top8_pct:.1f}%')

# ---------------------------------------------------------------- display blocks
def agg(a):                                                          # sum fb x fb cells (the grid is padded with zeros to a multiple of fb)
    ph, pw = (-a.shape[0]) % FB, (-a.shape[1]) % FB
    a = np.pad(a, ((0, ph), (0, pw)))
    return a.reshape(a.shape[0] // FB, FB, a.shape[1] // FB, FB).sum((1, 3), dtype=np.uint32)

s_all = agg(b)
s_in = agg(np.where(cls == 1, b, 0).astype(np.uint32))
nval = agg(valid.astype(np.uint8))
cls_c = np.pad(cls, ((0, (-H) % FB), (0, (-W) % FB)))[FB // 2::FB, FB // 2::FB]
NR, NC = s_all.shape
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
rgb = np.zeros((NR, NC, 3))
for k, col in LAND.items():
    rgb[cls_c == k] = hexrgb(col)
a_land = np.clip(nval / (FB * FB) * 2.0, 0, 1)
share = s_all / (FB * FB * CELL_M2)
is_in = s_in * 2 >= s_all
t = np.where(is_in, np.clip(share / REF_IN, 0, 1), np.clip(share / REF_OUT, 0, 1)) ** GAMMA
t = np.where(s_all > 0, t, 0.0)[..., None]
lo = np.where(is_in[..., None], IN_LO, OUT_LO); hi = np.where(is_in[..., None], IN_HI, OUT_HI)
col = lo + (hi - lo) * t
amt = np.where(s_all > 0, 0.45 + 0.55 * t[..., 0], 0.0)[..., None]                                   # even the thinnest settlement is visible
rgb = rgb * (1 - amt) + col * amt
img = np.dstack([rgb, a_land])
del s_all, s_in, nval, share

# ---------------------------------------------------------------- frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.19
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
M_PER_IN = KM_PER_IN * 1000
x_left, x_right = x0, x0 + W * cell
y_bot_d, y_top_d = y_top - H * cell, y_top
MAP_LEFT_IN = 0.35
XLIM0 = x_left - MAP_LEFT_IN * M_PER_IN
XLIM = (XLIM0, XLIM0 + PW * M_PER_IN)
span = (WIN_T - WIN_B) * M_PER_IN
pad = (span - (y_top_d - y_bot_d)) / 2
assert pad > 0, 'the country must fit the window'
YLIM = (y_bot_d - pad, y_top_d + pad)

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
axm = fig.add_axes([0, WIN_B / PH, 1, (WIN_T - WIN_B) / PH], facecolor=PAL['bg'])
axm.imshow(img, extent=(x_left, x_left + NC * FB * cell, y_top_d - NR * FB * cell, y_top_d), origin='upper', interpolation='antialiased', zorder=1)
axm.set_xlim(*XLIM); axm.set_ylim(*YLIM); axm.set_aspect('equal'); axm.set_axis_off()
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
# rings: one per urban centre, drawn larger than the centre so that it can be seen
tt = np.linspace(0, 2 * np.pi, 90)
cent = {}
for u in ucs:
    ring = np.array(u['geom']['coordinates'][0] if u['geom']['type'] == 'Polygon' else u['geom']['coordinates'][0][0])
    c = ring.mean(0); r = math.sqrt(u['layer_area_km2'] / math.pi) * 1000 + 7000
    u['c'], u['r'] = c, r
    axm.plot(c[0] + r * np.cos(tt), c[1] + r * np.sin(tt), color=PAL['amber'], lw=0.9, alpha=0.9, zorder=4)
# names for the eight with the most built land; first free spot among right / left / above / below
x_m = lambda xin: XLIM[0] + xin * M_PER_IN
inch = lambda m: m / M_PER_IN
placed = []
rects_ring = [(u['c'][0] - u['r'], u['c'][1] - u['r'], u['c'][0] + u['r'], u['c'][1] + u['r']) for u in ucs]
hit = lambda a, b_: not (a[2] <= b_[0] or b_[2] <= a[0] or a[3] <= b_[1] or b_[3] <= a[1])
FS = 9.2
for u in top:
    w_m = len(u['name']) * 0.60 * FS / 72 * M_PER_IN; h_m = 1.25 * FS / 72 * M_PER_IN
    c, r = u['c'], u['r']; gap = 0.05 * M_PER_IN
    cands = [('left', c[0] + r + gap, c[1] - h_m / 2, 'left'), ('left', c[0] - r - gap - w_m, c[1] - h_m / 2, 'right'),
             ('up', c[0] - w_m / 2, c[1] + r + gap, 'center'), ('down', c[0] - w_m / 2, c[1] - r - gap - h_m, 'center'),
             ('left', c[0] + r + gap, c[1] + r * 0.6, 'left'), ('left', c[0] - r - gap - w_m, c[1] - r * 1.6 - h_m, 'right')]
    pick = None
    for _, lx, ly, ha in cands:
        rect = (lx, ly, lx + w_m, ly + h_m)
        ok = not any(hit(rect, q) for q in placed) and not any(hit(rect, q) for i_, q in enumerate(rects_ring) if ucs[i_]['uc_id'] != u['uc_id'])
        ok = ok and XLIM[0] < rect[0] and rect[2] < XLIM[1] - 0.2 * M_PER_IN
        if ok:
            pick = (rect, ha); break
    assert pick is not None, f"no free spot for the label of {u['name']}"
    rect, ha = pick; placed.append(rect)
    axm.text(rect[0] if ha == 'left' else rect[2] if ha == 'right' else (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2, u['name'], color='white', fontsize=FS, fontweight='bold',
             ha=ha, va='center', zorder=6, path_effects=HALO)
# scale bar and north arrow
sbx, sby = XLIM[0] + 2.2 * M_PER_IN, YLIM[0] + 0.25 * M_PER_IN
axm.plot([sbx, sbx + 200000], [sby, sby], color='white', lw=2.2, solid_capstyle='butt', zorder=7, path_effects=[pe.Stroke(linewidth=4.4, foreground=PAL['band']), pe.Normal()])
for xx in (sbx, sbx + 200000):
    axm.plot([xx, xx], [sby - 5000, sby + 5000], color='white', lw=1.2, zorder=7)
axm.text(sbx + 100000, sby + 9000, '200 km', color='white', ha='center', va='bottom', fontsize=9, zorder=7, path_effects=HALO)
nx_ = XLIM[0] + 0.55 * M_PER_IN
axm.annotate('', xy=(nx_, YLIM[1] - 0.15 * M_PER_IN), xytext=(nx_, YLIM[1] - 0.65 * M_PER_IN), zorder=7,
             arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=14, path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['band']), pe.Normal()]))
axm.text(nx_, YLIM[1] - 0.72 * M_PER_IN, 'N', ha='center', va='top', fontsize=10, color='white', zorder=7, path_effects=HALO)

# ---------------------------------------------------------------- the page layer (panels, bands, text), drawn above the map
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1); page.set_zorder(5)
TA = page.transAxes
px = lambda xin: xin / PW
py = lambda yin: yin / PH
def panel(x, y, w, h):
    page.add_patch(Rectangle((px(x), py(y)), w / PW, h / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9, alpha=0.97, zorder=8))
def txt(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', 'white'); kw.setdefault('zorder', 9)
    page.text(px(x), py(y), s, transform=TA, **kw)
def bar(x, y, w, h, colour):
    if w > 0:
        page.add_patch(Rectangle((px(x), py(y)), w / PW, h / PH, transform=TA, fc=colour, ec='none', zorder=9))

COLX = 6.55; COLW = PW - 0.3 - COLX
# 1. the big number
B1Y, B1H = WIN_T - 2.25, 2.25
panel(COLX, B1Y, COLW, B1H - 0.05)
txt(COLX + 0.2, B1Y + B1H - 0.95, f"{inside['built_pct']:.0f}%", fontsize=56, fontweight='bold', color=PAL['amber'], va='center')
for k_, s_ in enumerate(('of the built-up area is', f'inside {NUC} urban centres,', f"which cover {inside['land_pct']:.1f}% of the land")):
    txt(COLX + 2.3, B1Y + B1H - 0.52 - 0.34 * k_, s_, fontsize=11.6)
txt(COLX + 0.2, B1Y + 0.42, f"The other {outside_pct:.0f}% is spread across everything else, and {rows[4]['built_pct']:.0f}% of the", fontsize=9.4, color=PAL['muted'])
txt(COLX + 0.2, B1Y + 0.20, 'built-up area is more than 50 km from any urban centre.', fontsize=9.4, color=PAL['muted'])

# 2. by distance
B2H = 4.15; B2Y = B1Y - 0.2 - B2H
panel(COLX, B2Y, COLW, B2H)
txt(COLX + 0.2, B2Y + B2H - 0.24, 'BUILT-UP AREA AND LAND, BY DISTANCE FROM AN URBAN CENTRE', fontsize=8.0, fontweight='bold', color=PAL['teal'])
bar(COLX + 0.2, B2Y + B2H - 0.58, 0.14, 0.14, PAL['teal']); txt(COLX + 0.42, B2Y + B2H - 0.51, 'share of all built-up area', fontsize=8.4, color=PAL['muted'])
bar(COLX + 2.55, B2Y + B2H - 0.58, 0.14, 0.14, '#6F777C'); txt(COLX + 2.77, B2Y + B2H - 0.51, 'share of all land', fontsize=8.4, color=PAL['muted'])
LBLW, BARX, BARMAX_IN, MAXV = 1.62, COLX + 0.2 + 1.62, 2.55, 70.0
ROWH = 0.64
for i, r in enumerate(rows):
    yc = B2Y + B2H - 0.95 - ROWH * i
    txt(COLX + 0.2, yc, r['band'], fontsize=9.2)
    for j, (v, colr) in enumerate(((r['built_pct'], PAL['amber'] if r['code'] == 1 else PAL['teal']), (r['land_pct'], '#6F777C'))):
        yb = yc + 0.04 if j == 0 else yc - 0.22
        w_ = BARMAX_IN * v / MAXV
        bar(BARX, yb, w_, 0.18, colr)
        txt(BARX + w_ + 0.06, yb + 0.09, f'{v:.1f}%' if v < 10 else f'{v:.0f}%', fontsize=8.8, color='white' if j == 0 else PAL['muted'])
txt(COLX + 0.2, B2Y + 0.22, f"Built-up share of the land: {inside['built_pct_of_band_land']:.0f}% inside a centre, {rows[4]['built_pct_of_band_land']:.2f}% over 50 km away.", fontsize=8.2, color=PAL['muted'])

# 3. the eight with the most built-up area
B3H = 2.45; B3Y = B2Y - 0.2 - B3H
assert B3Y > WIN_B - 0.05, (B3Y, WIN_B)
panel(COLX, B3Y, COLW, B3H)
txt(COLX + 0.2, B3Y + B3H - 0.24, 'THE EIGHT CENTRES WITH THE MOST BUILT-UP AREA', fontsize=8.0, fontweight='bold', color=PAL['teal'])
for i, u in enumerate(top):
    yc = B3Y + B3H - 0.58 - 0.215 * i
    txt(COLX + 0.2, yc, u['name'], fontsize=9.0)
    w_ = 2.6 * u['built_pct_of_all'] / top[0]['built_pct_of_all']
    bar(COLX + 1.55, yc - 0.075, w_, 0.15, PAL['amber'])
    txt(COLX + 1.55 + w_ + 0.06, yc, f"{u['built_pct_of_all']:.1f}% of all", fontsize=8.6, color=PAL['muted'])
txt(COLX + 0.2, B3Y + 0.17, f'Together {top8_pct:.0f}% of all built-up area; the other {NUC - 8} centres hold {inside["built_pct"] - top8_pct:.0f}%.', fontsize=8.2, color=PAL['muted'])
page_box_bottom = B3Y

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.020, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.057, 'T H E   B U I L T   L A N D', transform=TA, ha='center', va='center', fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.087, 'Half of it sits in 39 urban centres. The rest is spread thin.', transform=TA, ha='center', va='center', fontsize=14.5, color=PAL['muted'], zorder=13)

# legend + notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.045, BOT - 0.015, 'EVERY 100 m CELL OF BUILT-UP AREA, COUNTED ONCE  ·  BRIGHTNESS = HOW MUCH OF THE BLOCK IS BUILT (STRETCHED)', transform=TA, ha='left', va='center', fontsize=8.6,
          fontweight='bold', color=PAL['teal'], zorder=13)
SW, SH = 0.016, 0.016 * 12 / 14
items = ((0.045, IN_LO, 'Built-up area inside an urban centre', 'amber to cream (brighter = more built)', 'sq'), (0.34, OUT_LO, 'Built-up area everywhere else', 'teal to white (brighter = more built)', 'sq'),
         (0.60, hexrgb(LAND[2]), 'Land within 5, 20, 50 km', 'paler = nearer a centre', 'sq'), (0.84, None, 'Urban centre', 'ring drawn larger', 'ring'))
for x0_, colr, name, sub, kind in items:
    yy = BOT - 0.0535
    if kind == 'sq':
        page.add_patch(Rectangle((x0_, yy - SH / 2), SW, SH, transform=TA, fc=colr, ec='none', zorder=13))
        if name.startswith('Land'):
            for dx_, k_ in ((0.0195, 3), (0.039, 4)):
                page.add_patch(Rectangle((x0_ + dx_, yy - SH / 2), SW, SH, transform=TA, fc=hexrgb(LAND[k_]), ec='none', zorder=13))
        tx = x0_ + SW + 0.008 + (0.0390 if name.startswith('Land') else 0)
    else:
        page.add_patch(matplotlib.patches.Ellipse((x0_ + SW / 2, yy), SW, SH, transform=TA, fc='none', ec=PAL['amber'], lw=1.2, zorder=13))
        tx = x0_ + SW + 0.008
    page.text(tx, yy + 0.0045, name, transform=TA, ha='left', va='center', fontsize=9.2, color='white', zorder=13)
    page.text(tx, yy - 0.0085, sub, transform=TA, ha='left', va='center', fontsize=7.8, color=PAL['muted'], zorder=13)
notes = (
    "Built-up surface: GHS-BUILT-S R2023A, 2025 epoch, 100 m (European Commission JRC). The 2025 layer is modelled, not a count of buildings on the ground, and it covers buildings only, not roads.",
    f"Urban centres: the {NUC} GHSL 2025 centres in the country (dense clusters holding at least 50,000 people). 'Everywhere else' is whatever lies outside them: smaller towns, villages, scattered buildings.",
    "Distances are from the edge of a centre on an equidistant projection (error under 0.5%); areas are counted on the raster's equal-area grid (ESRI:54009). Names are as written in the GHSL layer.",
    "Not checked: the layer against the ground or a second source, the centres' boundaries, and the data licence. Brightness is not to scale, so compare the numbers, not the glow.",
)
for txt_, yy in zip(notes, (0.0555, 0.0405, 0.0255, 0.0105)):
    page.text(0.045, yy, txt_, transform=TA, ha='left', va='center', fontsize=7.4, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Built_Land_By_Distance.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['band', 'land_km2', 'land_share_pct', 'built_km2', 'built_share_pct', 'built_pct_of_band_land'])
    for r in rows:
        w.writerow([r['band'], round(r['land_km2']), f"{r['land_pct']:.2f}", f"{r['built_km2']:.1f}", f"{r['built_pct']:.1f}", f"{r['built_pct_of_band_land']:.3f}"])
    w.writerow(['All land', round(land_km2), '100.00', f'{built_km2:.1f}', '100.0', f'{100 * built_m2 / (land_cells * CELL_M2):.3f}'])
with open(OUTPUT / 'Built_Land_Urban_Centres.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['uc_id', 'name_in_ghsl_layer', 'layer_area_km2', 'grid_area_km2', 'built_km2', 'built_pct_of_centre', 'built_pct_of_all_built', 'population_ghsl_estimate'])
    for u in sorted(ucs, key=lambda u: -u['built_km2']):
        w.writerow([u['uc_id'], u['name'], f"{u['layer_area_km2']:.0f}", f"{u['grid_area_km2']:.1f}", f"{u['built_km2']:.2f}", f"{u['built_pct_of_centre']:.1f}", f"{u['built_pct_of_all']:.2f}", f"{u['population_ghsl']:.0f}"])
(OUTPUT / 'Built_Land_Key_numbers.json').write_text(json.dumps(dict(
    dpi=DPI, png=OUT.name, display_block_m=int(FB * cell), land_km2=round(land_km2, 1), built_km2=round(built_km2, 2), centres=NUC,
    built_inside_centres_pct=round(inside['built_pct'], 2), built_outside_centres_pct=round(outside_pct, 2), land_inside_centres_pct=round(inside['land_pct'], 3),
    land_inside_centres_km2=round(inside['land_km2'], 1), built_pct_by_band={r['band']: round(r['built_pct'], 2) for r in rows}, land_pct_by_band={r['band']: round(r['land_pct'], 2) for r in rows},
    top8=[(u['name'], round(u['built_km2'], 2), round(u['built_pct_of_all'], 2)) for u in top], top8_pct=round(top8_pct, 2),
    km_per_inch=KM_PER_IN, frame_e_m=[round(v) for v in XLIM], frame_n_m=[round(v) for v in YLIM]), indent=2, ensure_ascii=False), encoding='utf-8')
