"""#30DayMapChallenge 2026 | Day 13: Interactions | Where the Juba and Shabelle begin. Version 4: the dark theme of "Africa, drawn by water" (Day 10), with Natural Earth country boundaries. The same picture as version 3; only the credit text changed
(the sentence explaining the dashed lines was removed at the user's request; the lines themselves are drawn as before).

The same 23,065 HydroRIVERS reaches and the same country tags as version 1 (make_map.py, cream theme), redrawn on a near-black page: the rivers, and under them, in a quiet grey-blue, the Natural Earth
coastline and country boundary lines (plain international lines solid, lines Natural Earth classes as disputed or indefinite dashed). No land fill. Version 2 (make_map_v2.py) is the same
without coast and boundaries. Each reach is coloured by the country it lies in (Natural Earth units): a cool blue ramp in Ethiopia, a warm gold ramp in Somalia, a violet ramp in Kenya. Within each
ramp, width and brightness follow the area of land upstream of the reach (UPLAND_SKM, on a log scale), and the lines are slightly transparent and drawn from the smallest to the largest,
so dense parts glow. Nine towns are marked for orientation. The title, a one-line key and the credits sit at the bottom left; the line work fades out just above them.
No statistics are printed on the image.

Reads data/ (made by prepare_data.py): rivers.npz, lines_wide.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Juba_Shabelle_Day13_Interactions_v4.png. The tables (Juba_Shabelle_By_Country.csv, Juba_Shabelle_Key_numbers.json) are written by make_map.py and are not touched here.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import json, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Juba_Shabelle_Day13_Interactions_v4'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PW, PH = 12.0, 14.0
BG = '#0b0f14'                                                                                      # the page colour of the Africa water map
TXT, SUB, DIM, LABEL_COL = '#EAF2F8', '#8FA3B5', '#6F8497', '#CFDCE8'
BORDER_COL, COAST_COL = '#8492A6', '#4E5C70'                                                        # boundary lines a step brighter than the coast, both well below the rivers
# one ramp per Natural Earth unit, from dim (little land upstream) to bright (the main rivers); the cool one is the Africa water map's ramp with a less white top, so that the two countries stay apart on the main stems
RAMPS = {1: [(0.0, '#2E4560'), (0.35, '#34708F'), (0.68, '#3FB4D3'), (1.0, '#B9F1FF')],          # Ethiopia
         2: [(0.0, '#5A3B26'), (0.35, '#94572B'), (0.68, '#EE9A3A'), (1.0, '#FFDF9C')],          # Somalia
         3: [(0.0, '#3C3460'), (0.35, '#62519B'), (0.68, '#A183EE'), (1.0, '#E3D6FF')]}          # Kenya
UNIT_NAME = {1: 'in Ethiopia', 2: 'in Somalia', 3: 'in Kenya'}

z = np.load(DATA / 'rivers.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
rxy, roff, ru, rup = z['reach_xy'], z['reach_off'], z['reach_unit'], z['reach_upland'].astype(np.float64)
assert set(np.unique(ru).tolist()) <= set(RAMPS), np.unique(ru)
n = len(ru)
print(f"{n:,} reaches; by unit {dict(zip(*[a.tolist() for a in np.unique(ru, return_counts=True)]))}")

# ---------------------------------------------------------------- frame: the rivers fill the page above the title block
M_L, M_R, M_T, M_B = 0.7, 0.7, 0.6, 2.9                                                              # the bottom margin keeps Kismayo clear of the fade and the title block
FADE0, FADE1 = 2.3, 2.62                                                                            # inches from the bottom: the line work fades to the page colour between these heights
ex, ey = (float(rxy[:, 0].min()), float(rxy[:, 0].max())), (float(rxy[:, 1].min()), float(rxy[:, 1].max()))
M_PER_IN = max((ex[1] - ex[0]) / (PW - M_L - M_R), (ey[1] - ey[0]) / (PH - M_T - M_B))
X0 = ex[0] - M_L * M_PER_IN - ((PW - M_L - M_R) * M_PER_IN - (ex[1] - ex[0])) / 2                 # centred sideways
Y1 = ey[1] + M_T * M_PER_IN
XL, YL = (X0, X0 + PW * M_PER_IN), (Y1 - PH * M_PER_IN, Y1)
to_pg = lambda x, y: ((x - XL[0]) / M_PER_IN, (y - YL[0]) / M_PER_IN)
print(f'{M_PER_IN / 1000:.1f} km per inch; the two basins span {(ex[1] - ex[0]) / 1000:,.0f} x {(ey[1] - ey[0]) / 1000:,.0f} km')

# ---------------------------------------------------------------- colour, width and transparency from the area upstream
lu = np.log10(np.maximum(rup, 1.0)); lo, hi = np.percentile(lu, 2), lu.max()
tt = np.clip((lu - lo) / (hi - lo), 0, 1)
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
cols = np.zeros((n, 3))
for u, stops in RAMPS.items():
    m = ru == u
    cols[m] = np.stack([np.interp(tt[m], [s[0] for s in stops], [hexrgb(s[1])[c] for s in stops]) for c in range(3)], 1)
rgba = np.column_stack([cols, 0.42 + 0.50 * tt])
widths = 0.16 + 2.7 * tt ** 1.7
order = np.argsort(rup, kind='stable')                                                              # smallest first, so the main rivers are on top

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box')
w = np.load(DATA / 'lines_wide.npz')
assert float(w['box'][0]) < XL[0] and float(w['box'][2]) > XL[1] and float(w['box'][3]) > YL[1], 'the line work does not reach the page edges'
seg = lambda xy, off, keep=None: [xy[off[i]:off[i + 1]] for i in range(len(off) - 1) if keep is None or keep[i]]
ax.add_collection(LineCollection(seg(w['coast_xy'], w['coast_off']), colors=COAST_COL, linewidths=0.6, capstyle='round', joinstyle='round', zorder=2))
bc = w['border_class']
ax.add_collection(LineCollection(seg(w['border_xy'], w['border_off'], bc == 0), colors=BORDER_COL, linewidths=0.75, capstyle='round', joinstyle='round', zorder=2))
ax.add_collection(LineCollection(seg(w['border_xy'], w['border_off'], bc > 0), colors=BORDER_COL, linewidths=0.8, linestyles=[(0, (3.2, 2.4))], capstyle='butt', zorder=2))       # Natural Earth: disputed or indefinite
ax.add_collection(LineCollection([rxy[roff[i]:roff[i + 1]] for i in order], colors=rgba[order], linewidths=widths[order], capstyle='round', joinstyle='round', zorder=3))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
assert to_pg(0.0, ey[0])[1] > FADE1 + 0.2                                                           # the lowest river point stays clear of the fade
grad = np.zeros((64, 1, 4), np.uint8); grad[..., :3] = [int(BG[i:i + 2], 16) for i in (1, 3, 5)]; grad[:, 0, 3] = np.round(np.linspace(0, 255, 64))
pg.imshow(grad, extent=(0, PW, FADE0, FADE1), aspect='auto', interpolation='bilinear', zorder=6)      # coast and boundary lines fade into the page above the title block
pg.add_patch(Rectangle((0, 0), PW, FADE0, fc=BG, ec='none', zorder=6))
pg.set_xlim(0, PW); pg.set_ylim(0, PH)
HALO = [pe.withStroke(linewidth=2.6, foreground=BG)]
spaced = lambda s: ' '.join(list(s.replace(' ', '  ')))                                             # letter-spaced, as on the Africa water map
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', TXT); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)

# towns for orientation (positions from Natural Earth); offsets in inches, a negative x puts the name to the left of the dot
LAB = {'Mogadishu': (0.13, -0.03), 'Kismayo': (0.13, -0.05), 'Jowhar': (0.13, 0.02), 'Beledweyne': (0.13, 0.0), 'Luuq': (0.13, -0.03), 'Dolo': (-0.13, 0.07), 'Gode': (0.12, 0.09), 'Goba': (0.13, 0.0),
       'Addis Ababa': (0.13, 0.0)}
for name, (xm, ym) in zip((str(v) for v in z['town_names']), z['town_xy']):
    px, py = to_pg(float(xm), float(ym)); dx, dy = LAB[name]
    pg.scatter([px], [py], s=13, color=BG, edgecolors=LABEL_COL, linewidths=0.9, zorder=8)
    T(px + dx, py + dy, name, ha='left' if dx > 0 else 'right', fontsize=8.8, color=LABEL_COL, path_effects=HALO)
# the two river names, each beside the point of its main stem nearest to a chosen northing (map metres)
for stem, name, y_at, dx in ((z['juba_stem_xy'], 'Juba', -265000.0, -0.2), (z['shabelle_stem_xy'], 'Shabelle', -95000.0, -0.2)):
    k = int(np.argmin(np.abs(stem[:, 1] - y_at))); px, py = to_pg(float(stem[k, 0]), float(stem[k, 1]))
    T(px + dx, py, spaced(name), ha='right', fontsize=10.5, style='italic', color=TXT, path_effects=HALO)

# ---------------------------------------------------------------- title block at the bottom left
T(0.72, 2.12, '#30DAYMAPCHALLENGE 2026  ·  DAY 13  ·  INTERACTIONS', fontsize=9.0, fontweight='bold', color='#3FB4D3')
T(0.7, 1.62, 'Where the Juba and Shabelle begin', fontsize=31, fontweight='bold')
T(0.72, 1.17, "Every stream that feeds Somalia's two big rivers, coloured by the country it runs through. Thicker, brighter lines drain more land.", fontsize=9.6, color=SUB)
kx = 0.72
for u in (1, 2, 3):
    pg.plot([kx, kx + 0.34], [0.88, 0.88], color=RAMPS[u][2][1], lw=2.4, solid_capstyle='round', zorder=9)
    t = T(kx + 0.44, 0.88, UNIT_NAME[u], fontsize=9.4, color=LABEL_COL)
    kx += 1.55
credit = ('Data: HydroRIVERS v1.0 (HydroSHEDS; Lehner and Grill, 2013). The lines are drainage paths traced from elevation data: they show where water would run, not that it runs all year. '
          'The Shabelle is drawn joining the Juba, as in the data; in most years it dries up before reaching it. Coast, boundaries and towns: Natural Earth 1:10m.')
yy = 0.58
for line in textwrap.wrap(credit, 168):
    T(0.72, yy, line, fontsize=8.0, color=DIM); last = yy; yy -= 0.16
assert last > 0.2, last
fig.savefig(OUT, dpi=DPI, facecolor=BG)
print('saved', OUT)
