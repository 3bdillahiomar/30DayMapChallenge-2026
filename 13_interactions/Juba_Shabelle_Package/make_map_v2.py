"""#30DayMapChallenge 2026 | Day 13: Interactions | Where the Juba and Shabelle begin. Version 2: the dark theme of "Africa, drawn by water" (Day 10).

The same 23,065 HydroRIVERS reaches and the same country tags as version 1 (make_map.py, cream theme), redrawn on a near-black page with nothing but the rivers: no coastline, no boundary
lines, no land fill. Each reach is coloured by the country it lies in (Natural Earth units): a cool blue ramp in Ethiopia, a warm gold ramp in Somalia, a violet ramp in Kenya. Within each
ramp, width and brightness follow the area of land upstream of the reach (UPLAND_SKM, on a log scale), and the lines are slightly transparent and drawn from the smallest to the largest,
so dense parts glow. The change of colour is the only sign of the border. Nine towns are marked for orientation. The title, a one-line key and the credits sit at the bottom left.
No statistics are printed on the image.

Reads data/ (made by prepare_data.py): rivers.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Juba_Shabelle_Day13_Interactions_v2.png. The tables (Juba_Shabelle_By_Country.csv, Juba_Shabelle_Key_numbers.json) are written by make_map.py and are not touched here.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import json, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Juba_Shabelle_Day13_Interactions_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PW, PH = 12.0, 14.0
BG = '#0b0f14'                                                                                      # the page colour of the Africa water map
TXT, SUB, DIM, LABEL_COL = '#EAF2F8', '#8FA3B5', '#6F8497', '#CFDCE8'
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
M_L, M_R, M_T, M_B = 0.7, 0.7, 0.6, 2.7                                                              # the bottom margin keeps Kismayo clear of the title block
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
ax.add_collection(LineCollection([rxy[roff[i]:roff[i + 1]] for i in order], colors=rgba[order], linewidths=widths[order], capstyle='round', joinstyle='round', zorder=3))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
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
          'The Shabelle is drawn joining the Juba, as in the data; in most years it dries up before reaching it. Countries and towns: Natural Earth.')
yy = 0.58
for line in textwrap.wrap(credit, 168):
    T(0.72, yy, line, fontsize=8.0, color=DIM); last = yy; yy -= 0.16
assert last > 0.2, last
fig.savefig(OUT, dpi=DPI, facecolor=BG)
print('saved', OUT)
