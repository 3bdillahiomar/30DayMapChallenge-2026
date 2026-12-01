"""#30DayMapChallenge 2026 | Day 14: Borgesian map | Hargeisa down to one to one. Version 6: version 5 without the Esri credit line in the source band (removed at the user's request; the picture is otherwise version 5).
Esri World Imagery is still behind the five closest views (1:10,000 to 1:1) and the Sentinel-2 image behind the two widest. Esri asks for its credit on or near the image:
it is now only in the post text that goes with the image, so the image must not be posted without that text.

"A map so detailed it becomes the territory." Seven views of one spot in Hargeisa, each ten times closer than the one before: 1:1,000,000, 1:100,000, 1:10,000, 1:1,000, 1:100, 1:10 and, across
the bottom, 1:1. The spot is one corner of the clean rectangle nearest the middle of all footprints (chosen by rule in prepare_data_v2.py). The outlines are Google Open Buildings footprints. Behind them, lightened, are two pictures. The two widest views have a Sentinel-2 true-colour image of 2 November 2026
(averaged to 40 m at 1:1,000,000, its own 10 m pixels at 1:100,000). The other five have Esri World Imagery as the service gave it on 15 November 2026, sampled at 60 cm, the finest it offers here;
its source is a 2023 satellite image. From 1:1,000 on it is drawn without smoothing, so the squares are those 60 cm samples; by 1:10 a single sample fills most of the view.
The picture runs out of detail before the outlines do, and the outlines run out at 1:1. As the scale grows the data thins out: the whole city, a few thousand buildings, a few dozen, three, and at 1:1 a single corner, which is all the data has left at that size.
A teal frame in each view marks the next one. Beside each ratio a bar exactly 1 cm long says how much ground that centimetre covers; the 1:1 view carries a ruler instead.
The ratios are true when the page is printed 12 inches (30.48 cm) wide.

Reads data/: footprints_clean.npz and prepare_log_clean.json (prepare_data_v2.py), sentinel.npz and sentinel_log.json (prepare_sentinel.py; made for the first spot, shifted here by the
distance between the two corners), prepare_log.json for the first corner, and esri.npz and esri_log.json (prepare_esri.py). No downloads. Needs only numpy and matplotlib.
Writes outputs/Hargeisa_One_To_One_Day14_Borgesian_v6.png. The tables for this spot are written by make_map_v4.py and are not touched here.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of the series.
"""
import csv, json, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_One_To_One_Day14_Borgesian_v6'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '14', 'BORGESIAN MAP'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', stone='#D5CCB9', terra='#C05436', terra_light='#EBBBA9')
INK = PAL['ink']
IN_M = 0.0254
CM = 1 / 2.54                                                                                       # one centimetre in inches

z = np.load(DATA / 'footprints_clean.npz'); log = json.loads((DATA / 'prepare_log_clean.json').read_text(encoding='utf-8'))
first = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))['corner']['utm_e_n']
DX, DY = first[0] - log['corner']['utm_e_n'][0], first[1] - log['corner']['utm_e_n'][1]           # the image extents were stored from the first corner; this moves them to the new one
xy, off, bb, K = z['xy'], z['off'], z['bbox'], int(z['building'][0])
ring = lambda i: xy[off[i]:off[i + 1]]
sz = np.load(DATA / 'sentinel.npz'); slog = json.loads((DATA / 'sentinel_log.json').read_text(encoding='utf-8'))
SAT, TINT = 0.55, 0.62                                                                              # how much of the image's colour is kept, and how much of the image shows over the paper
def tone(a):
    a = a.astype(np.float32); g = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    a = g + (a - g) * SAT
    paper = np.array([int(PAL['paper'][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    return np.clip(np.round(paper + (a - paper) * TINT), 0, 255).astype(np.uint8)
shift = lambda e: [float(e[0]) + DX, float(e[1]) + DX, float(e[2]) + DY, float(e[3]) + DY]
ez = np.load(DATA / 'esri.npz'); elog = json.loads((DATA / 'esri_log.json').read_text(encoding='utf-8'))
SAT_E, TINT_E = 0.85, 0.72                                                                          # the Esri picture keeps more of its colour and strength than the Sentinel one: its detail is the point
def tone_e(a):
    a = a.astype(np.float32); g = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    a = g + (a - g) * SAT_E
    paper = np.array([int(PAL['paper'][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    return np.clip(np.round(paper + (a - paper) * TINT_E), 0, 255).astype(np.uint8)
BACK = {40: (tone(sz['rgb40']), shift(sz['ext40'])), 10: (tone(sz['rgb10']), shift(sz['ext10'])), 'esri': (tone_e(ez['rgb06']), [float(v) for v in ez['ext06']])}

# ---------------------------------------------------------------- page
PW, PH = 12.0, 14.0
WIN_T, WIN_B = PH * (1 - 0.105), 1.42                                                              # the three one-line sources fit the band of v4 again
S, GAP, MARG = 3.5, 0.3, 0.45                                                                       # six square views of 3.5 in
STRIP_W, STRIP_H = PW - 2 * MARG, 2.3                                                               # the 1:1 view
assert abs(S - 3.5) < 1e-9 and abs(STRIP_W - 11.1) < 1e-9 and abs(STRIP_H - 2.3) < 1e-9          # the sizes prepare_data.py counted footprints for
ROW1_T = WIN_T - 0.45; ROW2_T = ROW1_T - S - 0.52; STRIP_T = ROW2_T - S - 0.52
assert STRIP_T - STRIP_H > WIN_B + 0.25
XS = [MARG + k * (S + GAP) for k in range(3)]
VIEWS = [(1000000, XS[0], ROW1_T, '10 km'), (100000, XS[1], ROW1_T, '1 km'), (10000, XS[2], ROW1_T, '100 m'), (1000, XS[0], ROW2_T, '10 m'), (100, XS[1], ROW2_T, '1 m'), (10, XS[2], ROW2_T, '10 cm')]

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

LW = {1000000: 0.07, 100000: 0.2, 10000: 0.5, 1000: 0.9, 100: 1.1, 10: 1.1, 1: 1.1}                      # outline width in points for each view
LW_K = {10000: 0.9, 1000: 1.6, 100: 1.8, 10: 1.8, 1: 1.8}

def view(x0, ytop, w, h, scale):
    """One view: an axes w by h inches whose centre is the corner, at 1:scale. Returns the number of outlines drawn."""
    hw, hh = w * IN_M * scale / 2, h * IN_M * scale / 2
    ax = fig.add_axes([x0 / PW, (ytop - h) / PH, w / PW, h / PH]); ax.set_xlim(-hw, hw); ax.set_ylim(-hh, hh); ax.set_aspect('equal', adjustable='box')
    ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor(PAL['paper']); ax.set_zorder(2)
    for sp in ax.spines.values():
        sp.set_edgecolor(PAL['rule']); sp.set_linewidth(1.0)
    img, (w0, e0, s0, n0) = BACK[40 if scale == 1000000 else (10 if scale == 100000 else 'esri')]
    assert w0 <= -hw and e0 >= hw and s0 <= -hh and n0 >= hh, 'the image does not cover this view'
    ax.imshow(img, extent=(w0, e0, s0, n0), origin='upper', interpolation='antialiased' if scale in (1000000, 10000) else 'nearest', zorder=1)   # 1:10,000 is near the picture's own size; closer views show its samples as squares
    ax.set_xlim(-hw, hw); ax.set_ylim(-hh, hh); ax.set_aspect('equal', adjustable='box')
    hit = np.flatnonzero((bb[:, 0] < hw) & (bb[:, 2] > -hw) & (bb[:, 1] < hh) & (bb[:, 3] > -hh))
    others = [ring(i) for i in hit if i != K]
    if others:                                                                                      # outline only, nothing filled: a thinner line the further away, so the far views do not clog
        ax.add_collection(PolyCollection(others, facecolors='none', edgecolors=INK, linewidths=LW[scale], zorder=3))
    if K in hit:                                                                                    # the building: a red outline once it is large enough to see
        ax.add_collection(PolyCollection([ring(K)], facecolors='none', edgecolors=PAL['terra'] if scale <= 10000 else INK, linewidths=LW_K.get(scale, LW[scale]), zorder=4))
    return ax, len(hit)

counts = {}
for k, (scale, x0, ytop, ground) in enumerate(VIEWS):
    ax, counts[scale] = view(x0, ytop, S, S, scale)
    nw, nh = (S / 10, S / 10) if scale > 10 else (STRIP_W / 10, STRIP_H / 10)                       # the frame of the next view, ten times smaller on this one
    rect(x0 + S / 2 - nw / 2, ytop - S / 2 - nh / 2, nw, nh, 'none', PAL['teal'], lw=1.1, z=8)
    T(x0, ytop + 0.19, f'1 : {scale:,}', fontsize=11.5, fontweight='bold')
    bx1 = x0 + S; by = ytop + 0.19
    pg.plot([bx1 - CM, bx1], [by, by], color=INK, lw=1.8, solid_capstyle='butt', zorder=9)
    for xx in (bx1 - CM, bx1):
        pg.plot([xx, xx], [by - 0.055, by + 0.055], color=INK, lw=1.0, zorder=9)
    T(bx1 - CM - 0.09, by, ground, ha='right', fontsize=9.2, color=PAL['muted'])
assert counts == {int(k.split(':')[1].replace(',', '')): v['footprints_touching_the_panel'] for k, v in log['panels'].items() if k != '1:1'}, counts

# the 1:1 view: a strip as wide as the page allows, with a centimetre ruler along its lower edge
ax1, counts[1] = view(MARG, STRIP_T, STRIP_W, STRIP_H, 1)
assert counts[1] == log['panels']['1:1']['footprints_touching_the_panel']
T(MARG, STRIP_T + 0.19, '1 : 1', fontsize=11.5, fontweight='bold')
T(MARG + STRIP_W, STRIP_T + 0.19, 'one centimetre of page is one centimetre of Hargeisa', ha='right', fontsize=9.2, color=PAL['muted'])
yb = STRIP_T - STRIP_H
for c in range(0, int(STRIP_W / CM) + 1):
    x = MARG + c * CM
    pg.plot([x, x], [yb, yb + (0.13 if c % 5 == 0 else 0.07)], color=PAL['muted'], lw=0.8, zorder=8)
    if c % 5 == 0 and c > 0:
        T(x, yb + 0.21, f'{c} cm' if c == 25 else str(c), ha='center', fontsize=7.6, color=PAL['muted'])
QX, QY = MARG + 0.3, STRIP_T - 0.42
T(QX, QY, '“So we now use the country itself, as its own map,', fontsize=11, fontstyle='italic')            # the sentence as printed in Sylvie and Bruno Concluded (1893), chapter XI
T(QX, QY - 0.24, 'and I assure you it does nearly as well.”', fontsize=11, fontstyle='italic')
T(QX, QY - 0.56, 'Lewis Carroll, 1893. Borges retold the idea in On Exactitude in Science, 1946.', fontsize=8.4, color=INK)                # ink, not grey: the picture behind is darker than paper

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12)
pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'H A R G E I S A   D O W N   T O   O N E   T O   O N E', ha='center', fontsize=24, fontweight='bold', zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12)
pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (
    ('Buildings', 'Google Open Buildings: outlines traced by a model from satellite images, corners rounded to 10 cm in the copy used.'),
    ('Background', 'Satellite images, lightened. The two widest views are Sentinel-2, 2 November 2026 (contains modified Copernicus Sentinel data 2026).'),
    ('Scale', 'Seven views of one spot, each ten times closer, centred on a corner of the building outlined in red. Ratios hold when printed 30.5 cm wide.'),
)
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.45
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 150):
        T(1.62, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.2
    yy -= 0.08
assert last > 0.15, last
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT, '| outlines drawn per view:', counts, '| Sentinel-2 of', sorted({v['datetime'][:10] for v in slog['scenes'].values()}), '| Esri source', elog['source_under_the_spot_60cm_metadata_layer'])


