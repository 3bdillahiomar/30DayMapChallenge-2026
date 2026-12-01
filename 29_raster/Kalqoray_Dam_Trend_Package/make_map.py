"""#30DayMapChallenge 2026 | Day 29: Raster | The Kalqoray dam, month by month. Version 1.

One large picture and twenty small ones, all of the same 2 x 2 km square round the dam, drawn as the 10 m pixels of the Sentinel-2 satellite pictures (every pixel a square, no smoothing):
  - 20 small pictures, one for each month from April 2025 to November 2026, in true colour, with the water of that day outlined in red (the line runs along pixel edges); number, date and water area on each;
  - 1 large picture: how often each pixel was water in the 117 clear pictures from 13 May 2025 to 27 November 2026 (pale = seldom, deep = always), on the dry basin of April 2025 in grey;
  - a key, and a chart of the water area of every clear picture with the 20 pictures marked by their numbers.
No country or area is named.
Reads data/ (prepare_trend.py, validate_trend.py): panels.npz, trend_log.json, validation_log.json, and ../../27_new_tool/Kalqoray_Dam_Package/data/water_timeseries.csv (the series, for the chart). No downloads. Needs only numpy and matplotlib.
Writes outputs/Kalqoray_Dam_Trend_Day29_Raster_v1.png and Kalqoray_Dam_Trend_Key_numbers.json.
Optional MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px; 1200 gives 14400 x 16800 px, about 1 GB of memory while drawing). MAP_PREVIEW=1 with MAP_PREVIEW_OUT draws a draft before the checks have run (never used for the packaged files)."""
import csv, datetime as dt, hashlib, json, os, re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent; DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'; OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'; assert DPI in (100, 300, 600, 1200), DPI
OUT = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUTPUT / f"Kalqoray_Dam_Trend_Day29_Raster_v1{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', ochre='#C68A0C', terra='#C05436', red='#C8102E')
if not PREVIEW:
    V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 7
    assert all(hashlib.sha256((DATA / n).read_bytes()).hexdigest() == h for n, h in V['data_sha256'].items()), 'the data changed after the checks: run validate_trend.py again'
Z = np.load(DATA / 'panels.npz'); TCI, WAT, COUNTS, VC, NFR = Z['tci'], Z['water'], Z['counts'], Z['valid_counts'], int(Z['n_pictures']); LOG = json.loads((DATA / 'trend_log.json').read_text(encoding='utf-8')); PICKS = LOG['pictures']; assert TCI.shape == (20, 200, 200, 3) and len(PICKS) == 20
SER = [r for r in csv.DictReader(open(ROOT.parent.parent / '27_new_tool' / 'Kalqoray_Dam_Package' / 'data' / 'water_timeseries.csv', newline='', encoding='utf-8')) if r['use'] == '1' and r['date'] >= '2025-04-01']
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']; fdate = lambda d: f'{int(d[8:10])} {MON[int(d[5:7]) - 1]} {d[:4]}'

# ---------------------------------------------------------------- page geometry, in pixels of a 300 dpi page of 3600 x 4200 (every position is a whole number of pixels at 300 and at 600 dpi)
PWPX, PHPX = 3600, 4200; C, G = 600, 36; LM, GT = 228, 400; STRIP = 80; GW = 5 * C + 4 * G                      # small picture, gap, left margin, grid top, label strip, grid width (3,144)
fig = plt.figure(figsize=(12, 14), dpi=DPI, facecolor=PAL['bg']); plt.rcParams['font.family'] = 'DejaVu Sans'
def axes_px(x, y, w, h): return fig.add_axes([x / PWPX, 1 - (y + h) / PHPX, w / PWPX, h / PHPX])
def cell(r, c): return LM + c * (C + G), GT + r * (C + G)
texts = []                                                                                             # every text of the page with its owner axes, for the layout checks
def T(ax, x, y, s, **kw):
    kw.setdefault('color', PAL['ink']); kw.setdefault('va', 'center'); t = ax.text(x, y, s, **kw); texts.append((t, ax)); return t
cream = np.array([251, 248, 241], float)

# ---------------------------------------------------------------- title band
ft = fig.add_axes([0, 0, 1, 1]); ft.set_axis_off(); ft.set_xlim(0, PWPX); ft.set_ylim(PHPX, 0)
T(ft, PWPX / 2, 95, '#30DAYMAPCHALLENGE 2026  ·  DAY 29  ·  RASTER', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
T(ft, PWPX / 2, 195, chr(0x200A).join('THE KALQORAY DAM, MONTH BY MONTH'), ha='center', fontsize=21, fontweight='bold')
T(ft, PWPX / 2, 292, 'The same 2 km square seen by Sentinel-2, one clear picture a month, April 2025 to November 2026', ha='center', fontsize=10.5, color=PAL['muted'])

# ---------------------------------------------------------------- small pictures: true colour, the water outlined in red
def outline(m):
    p = np.pad(m, 1); v = p[1:-1, :-1] != p[1:-1, 1:]; h = p[:-1, 1:-1] != p[1:, 1:-1]; segs = []                  # v[r, j]: edge at x = j between pixel columns j-1 and j; h[i, c]: edge at y = i between rows i-1 and i
    for r, j in zip(*np.nonzero(v)): segs.append([(j, r), (j, r + 1)])
    for i, c in zip(*np.nonzero(h)): segs.append([(c, i), (c + 1, i)])
    return segs
ORDER = [(0, 3), (0, 4), (1, 2), (1, 3), (1, 4)] + [(r, c) for r in (2, 3, 4) for c in range(5)]; assert len(ORDER) == 20
NSEG = []; panel_axes = {}
for k, (r, c) in enumerate(ORDER):
    x, y = cell(r, c); ax = axes_px(x, y, C, C); ax.imshow(TCI[k], interpolation='nearest', extent=(0, 200, 200, 0)); ax.set_xlim(0, 200); ax.set_ylim(200, 0); ax.set_axis_off()
    segs = outline(WAT[k]); NSEG.append(len(segs))
    if segs: ax.add_collection(LineCollection(segs, colors=PAL['red'], linewidths=0.8, capstyle='projecting', zorder=4))
    sh = STRIP * 200 / C; ax.add_patch(Rectangle((0, 0), 200, sh, facecolor=PAL['bg'], alpha=0.88, edgecolor='none', zorder=6))
    p = PICKS[k]; T(ax, 4, sh / 2, f"{k + 1}  {fdate(p['date'])}", ha='left', fontsize=8.5, fontweight='bold', zorder=7); T(ax, 196, sh / 2, f"{p['water_km2_zone']:.2f} km²", ha='right', fontsize=8.5, zorder=7); panel_axes[k] = ax

# ---------------------------------------------------------------- the large picture: how often each pixel was water (a framed card of 2 x 2 cells; the picture is exactly 6 x 6 screen pixels per satellite pixel)
f = COUNTS / np.maximum(VC, 1); cmap = LinearSegmentedColormap.from_list('freq', [(0.0, '#B6DCDF'), (0.45, '#4E9FAB'), (1.0, '#0B3F4E')])
gray = TCI[0].astype(float) @ np.array([0.299, 0.587, 0.114]); back = 0.30 * gray[..., None] + 0.70 * cream; img = back.copy(); wet = COUNTS > 0; img[wet] = (cmap(f[wet])[:, :3] * 255)
hx, hy = cell(0, 0); HC = 2 * C + G; HS = 1200; HI = (HC - HS) // 2                                           # card 1,236 px, picture 1,200 px, inset 18 px
def card(x, y, w, h):
    a = axes_px(x, y, w, h); a.set_xlim(0, 100); a.set_ylim(100, 0); a.set_axis_off(); a.add_patch(Rectangle((0, 0), 100, 100, facecolor=PAL['bg'], edgecolor=PAL['muted'], lw=0.6)); return a
card(hx, hy, HC, HC)
hax = axes_px(hx + HI, hy + HI, HS, HS); hax.imshow(np.clip(img, 0, 255).astype(np.uint8), interpolation='nearest', extent=(0, 200, 200, 0)); hax.set_xlim(0, 200); hax.set_ylim(200, 0); hax.set_axis_off()
hs = STRIP * 200 / HS; hax.add_patch(Rectangle((0, 0), 200, hs, facecolor=PAL['bg'], alpha=0.9, edgecolor='none', zorder=6))
T(hax, 3, hs / 2, 'How often a pixel was water', ha='left', fontsize=9.5, fontweight='bold', zorder=7); T(hax, 197, hs / 2, f'{NFR} pictures', ha='right', fontsize=8.5, zorder=7)
hax.plot([6, 56], [188, 188], color=PAL['ink'], lw=2.2, solid_capstyle='butt', zorder=7)
for xx in (6, 56): hax.plot([xx, xx], [185.5, 190.5], color=PAL['ink'], lw=1.3, zorder=7)
T(hax, 61, 188, '500 m', ha='left', fontsize=8, zorder=8, bbox=dict(boxstyle='square,pad=0.15', fc=PAL['bg'], ec='none', alpha=0.85))
hax.annotate('', xy=(188, 30), xytext=(188, 52), arrowprops=dict(arrowstyle='-|>', color=PAL['ink'], lw=1.6, mutation_scale=14), zorder=8); T(hax, 188, 22, 'N', ha='center', fontsize=9, fontweight='bold', zorder=8, bbox=dict(boxstyle='square,pad=0.12', fc=PAL['bg'], ec='none', alpha=0.85))

# ---------------------------------------------------------------- key
kx, ky = cell(0, 2); kax = card(kx, ky, C, C)
T(kax, 5, 8, 'HOW TO READ', fontsize=8.5, fontweight='bold', color=PAL['teal'], ha='left')
kax.plot([5, 17], [21, 21], color=PAL['red'], lw=1.6, solid_capstyle='butt'); T(kax, 21, 21, 'water on that day', fontsize=7.6, ha='left')
kax.add_patch(Rectangle((5, 30), 6, 6, facecolor='#D9B48F', edgecolor=PAL['ink'], lw=0.6)); T(kax, 21, 33, 'one square = 10 m pixel', fontsize=7.6, ha='left')
kax.imshow(cmap(np.linspace(0, 1, 256))[None, :, :3], extent=(5, 95, 52, 46), aspect='auto', zorder=2); kax.set_xlim(0, 100); kax.set_ylim(100, 0)
for xx, s in ((5, '0'), (50, '50'), (95, '100 %')): kax.plot([xx, xx], [52, 54.5], color=PAL['ink'], lw=0.8); T(kax, xx, 60, s, fontsize=7.2, ha=('left' if xx == 5 else 'center' if xx == 50 else 'right'))
for i, s in enumerate(('Large picture: how often', 'a pixel was water in the', f'{NFR} clear pictures, 13 May', '2025 to 27 Nov 2026')): T(kax, 5, 73 + 6.6 * i, s, fontsize=7.6, ha='left')

# ---------------------------------------------------------------- chart: the water area of every clear picture, the 20 pictures marked
dn = lambda d: (dt.date.fromisoformat(d) - dt.date(2025, 4, 1)).days
CY, CH = 3655, 250; cx = axes_px(LM, CY, GW, CH); xs = [dn(r['date']) for r in SER]; ys = [float(r['water_km2_zone']) for r in SER]
cx.fill_between(xs, ys, color=PAL['teal'], alpha=0.16, lw=0); cx.plot(xs, ys, color=PAL['ink'], lw=1.0); px_ = [dn(p['date']) for p in PICKS]; py_ = [p['water_km2_zone'] for p in PICKS]
cx.scatter(px_, py_, s=24, color=PAL['ochre'], edgecolor=PAL['ink'], linewidth=0.7, zorder=5)
for k in range(20): texts.append((cx.annotate(str(k + 1), (px_[k], py_[k]), xytext=(0, 5), textcoords='offset points', ha='center', va='bottom', fontsize=7, fontweight='bold', color=PAL['ink'], zorder=6), cx))
xe = dn('2025-05-22'); cx.plot([xe, xe], [0, 0.39], color=PAL['terra'], lw=0.9, ls=(0, (4, 3)), zorder=2); texts.append((cx.text(xe + 5, 0.41, 'dam full, 22 May 2025 (Agency)', fontsize=7.4, color=PAL['terra'], fontweight='bold', va='center', ha='left'), cx))
cx.set_xlim(-8, dn('2026-12-01')); cx.set_ylim(0, 0.44); cx.set_yticks([0, 0.1, 0.2, 0.3]); cx.set_yticklabels(['0', '0.1', '0.2', '0.3'], fontsize=7.4, color=PAL['ink'])
ticks = [(dn('2025-04-01'), 'Apr 2025'), (dn('2025-07-01'), 'Jul'), (dn('2025-10-01'), 'Oct'), (dn('2026-01-01'), 'Jan 2026'), (dn('2026-04-01'), 'Apr'), (dn('2026-07-01'), 'Jul'), (dn('2026-10-01'), 'Oct')]; cx.set_xticks([t[0] for t in ticks]); cx.set_xticklabels([t[1] for t in ticks], fontsize=7.4, color=PAL['ink'])
for s in ('top', 'right'): cx.spines[s].set_visible(False)
for s in ('left', 'bottom'): cx.spines[s].set_color(PAL['muted']); cx.spines[s].set_linewidth(0.8)
cx.tick_params(colors=PAL['muted'], length=3, width=0.8); cx.set_facecolor(PAL['bg']); cx.grid(axis='y', color='#E4DCCB', lw=0.5, zorder=0)
T(ft, LM, CY - 32, 'Water area in the square, km², for every clear picture; the numbers mark the 20 small pictures', ha='left', fontsize=8.2, color=PAL['muted'])

# ---------------------------------------------------------------- credits
CRED = ['Pictures: Sentinel-2 Level-2A true colour, contains modified Copernicus Sentinel data 2025-2026, from the Earth Search archive.',
        'Water: near-infrared reflectance below 0.15 and NDWI above -0.05, inside a 1.5 km square round the reservoir; the red line follows pixel edges.',
        'Dam date: Hargeisa Water Agency. Cloudy pictures are not used. One picture a month hides changes inside the month.',
        'Made in Python (numpy, matplotlib) from the Sentinel-2 windows of the Kalqoray film. Pixels are drawn without smoothing.']
for i, s in enumerate(CRED): T(ft, LM, 4000 + 48 * i, s, ha='left', fontsize=7.2, color=PAL['muted'])

# ---------------------------------------------------------------- layout checks: every text inside its picture and inside the grid width, nothing overlapping, no country named; all problems are listed before stopping
fig.canvas.draw(); rnd = fig.canvas.get_renderer(); sc = DPI / 300; problems = []
for t, ax in texts:
    bb = t.get_window_extent(rnd); s = t.get_text()[:48]
    if ax is ft: ok = bb.x0 >= LM * sc - 1 and bb.x1 <= (LM + GW) * sc + 1 and bb.y0 > 0.1 * DPI and bb.y1 < 13.9 * DPI
    else: ab = ax.get_window_extent(rnd); ok = bb.x0 >= ab.x0 - 1 and bb.x1 <= ab.x1 + 1 and bb.y0 >= ab.y0 - 1 and bb.y1 <= ab.y1 + 1
    if not ok: problems.append(f'text leaves its box: {s!r}  x {bb.x0 / sc:.0f}-{bb.x1 / sc:.0f}  y {bb.y0 / sc:.0f}-{bb.y1 / sc:.0f} (300 dpi px, from the bottom)')
    if re.search(r'Somali\w*|Ethiopia\w*|Djibouti\w*|Kenya\w*|Yemen\w*|Eritrea\w*', t.get_text()): problems.append(f'name of a country or area: {s!r}')
boxes = [(t.get_text()[:30], t.get_window_extent(rnd)) for t, ax in texts if t.get_alpha() != 0]
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i][1], boxes[j][1]
        if a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0: continue
        problems.append(f'two texts overlap: {boxes[i][0]!r} and {boxes[j][0]!r}')
for k, ax in panel_axes.items():                                                                           # the pictures sit on whole pixels: 600 px (300 dpi) for the small ones, 1,200 px for the large one
    bb = ax.get_window_extent(rnd)
    if abs(bb.width - C * sc) > 0.51 or abs(bb.height - C * sc) > 0.51: problems.append(f'picture {k + 1} is {bb.width:.2f} x {bb.height:.2f} px')
bb = hax.get_window_extent(rnd)
if abs(bb.width - HS * sc) > 0.51 or abs(bb.height - HS * sc) > 0.51: problems.append(f'large picture is {bb.width:.2f} x {bb.height:.2f} px')
if problems: print('\n'.join(problems)); raise SystemExit('layout checks failed: %d' % len(problems))
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg']); print('saved', OUT, 'layout checks passed:', len(texts), 'texts')
if PREVIEW: raise SystemExit
(OUTPUT / 'Kalqoray_Dam_Trend_Key_numbers.json').write_text(json.dumps({'pictures': [{'panel': p['panel'], 'date': p['date'], 'scene': p['scene'], 'water_km2': p['water_km2_zone']} for p in PICKS], 'pictures_since_first_water': NFR, 'frequency': LOG['frequency'], 'outline_segments_per_picture': NSEG, 'crop': LOG['crop']}, indent=1) + '\n', encoding='utf-8')
