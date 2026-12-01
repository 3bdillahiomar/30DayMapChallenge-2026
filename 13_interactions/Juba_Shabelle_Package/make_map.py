"""#30DayMapChallenge 2026 | Day 13: Interactions | Where the Juba and Shabelle begin. Version 1.

Every drainage line of the Juba and the Shabelle in HydroRIVERS v1.0 (23,065 reaches), coloured by the country the reach lies in (Natural Earth units) and drawn thicker where more land drains
through it. The interaction is between two countries and one water system: about two thirds of both basins lie in Ethiopia, and both rivers end in Somalia. Land is one flat tone, the sea and
lakes stay the window colour. Boundary lines are drawn as Natural Earth classes them (plain international lines solid, disputed or indefinite lines dashed). Nine towns are marked for orientation.
No statistics are printed on the image; the figures are in the tables written next to the picture.

Reads data/ (made by prepare_data.py): rivers.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Juba_Shabelle_Day13_Interactions_v1.png, Juba_Shabelle_By_Country.csv and Juba_Shabelle_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of the series.
"""
import csv, json, os, textwrap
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
STEM = 'Juba_Shabelle_Day13_Interactions_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '13', 'INTERACTIONS'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1')
INK = PAL['ink']
UNIT_COL = {1: '#1E788A', 2: '#C05436', 3: '#5A3696'}                                              # Natural Earth unit of the reach: 1 Ethiopia (teal), 2 Somalia (terracotta), 3 Kenya (purple)
UNIT_NAME = {1: 'in Ethiopia', 2: 'in Somalia', 3: 'in Kenya'}
UP = [100, 1000, 10000, 50000]                                                                      # km2 drained through the reach: five width classes
WID = [0.2, 0.36, 0.8, 1.6, 2.8]
ALPHA = [0.5, 0.8, 1.0, 1.0, 1.0]

z = np.load(DATA / 'rivers.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame'])
unit = z['unit']
rxy, roff, ru, rup = z['reach_xy'], z['reach_off'], z['reach_unit'], z['reach_upland']
assert set(np.unique(ru).tolist()) <= set(UNIT_COL), np.unique(ru)                                  # a reach in a unit this script has no colour for must stop it
wcl = np.digitize(rup, UP)
print(f"{len(ru):,} reaches; by unit {dict(zip(*[a.tolist() for a in np.unique(ru, return_counts=True)]))}; by width class {np.bincount(wcl, minlength=5).tolist()}")

# ---------------------------------------------------------------- frame: the map fills the page width between the title band and the source band
PW, PH = 12.0, 14.0
TOP = 0.105
FX, FY = X1 - X0, Y1 - Y0
S_KM = FX / 1000.0 / PW                                                                          # km per inch
MH = FY / 1000.0 / S_KM
WIN_T = PH * (1 - TOP); WIN_B = WIN_T - MH
assert 1.2 < WIN_B < 1.35, WIN_B
to_page = lambda xm, ym: ((xm - X0) / 1000.0 / S_KM, WIN_B + (ym - Y0) / 1000.0 / S_KM)

img = np.zeros(unit.shape + (4,), np.uint8)
img[((unit >= 1) & (unit <= 100))] = [int(PAL['paper'][i:i + 2], 16) for i in (1, 3, 5)] + [255]      # all land one tone; sea (0) and lakes (200) stay transparent

def segs(xy, off, keep=None):
    return [xy[off[i]:off[i + 1]] for i in range(len(off) - 1) if keep is None or keep[i]]

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, WIN_B / PH, 1, MH / PH]); ax.set_axis_off()
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='box')
ax.imshow(img, extent=(X0, X1, Y0, Y1), origin='upper', interpolation='antialiased', zorder=2)
ax.add_collection(LineCollection(segs(z['coast_xy'], z['coast_off']), colors=PAL['muted'], linewidths=0.5, capstyle='round', joinstyle='round', zorder=3))
ax.add_collection(LineCollection(segs(z['lake_xy'], z['lake_off']), colors=PAL['muted'], linewidths=0.4, capstyle='round', joinstyle='round', zorder=3))
for k in range(5):                                                                                 # small streams first, the main rivers on top
    for u, colour in UNIT_COL.items():
        m = (wcl == k) & (ru == u)
        if m.any():
            ax.add_collection(LineCollection(segs(rxy, roff, m), colors=colour, linewidths=WID[k], alpha=ALPHA[k], capstyle='round', joinstyle='round', zorder=4 + k))
bc = z['border_class']; bxy, boff = z['border_xy'], z['border_off']
ax.add_collection(LineCollection(segs(bxy, boff), colors=PAL['paper'], linewidths=1.9, alpha=0.9, capstyle='round', joinstyle='round', zorder=10))    # light casing so the boundary stays readable across the river lines
ax.add_collection(LineCollection(segs(bxy, boff, bc == 0), colors=INK, linewidths=0.7, capstyle='round', joinstyle='round', zorder=11))
ax.add_collection(LineCollection(segs(bxy, boff, bc > 0), colors=INK, linewidths=0.8, linestyles=[(0, (3.2, 2.4))], capstyle='butt', zorder=11))       # Natural Earth: disputed or indefinite
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
HALO = [pe.withStroke(linewidth=2.8, foreground=PAL['paper'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# towns for orientation (positions from Natural Earth); offsets in inches, a negative x puts the name to the left of the dot
LAB = {'Mogadishu': (0.14, -0.05), 'Kismayo': (0.14, -0.06), 'Jowhar': (0.13, 0.03), 'Beledweyne': (0.13, 0.0), 'Luuq': (0.13, -0.02), 'Dolo': (-0.13, 0.06), 'Gode': (0.13, 0.03), 'Goba': (0.13, 0.0),
       'Addis Ababa': (0.13, 0.0)}
for name, (xm, ym) in zip((str(n) for n in z['town_names']), z['town_xy']):
    px, py = to_page(float(xm), float(ym)); dx, dy = LAB[name]
    pg.scatter([px], [py], s=17, color=PAL['paper'], edgecolors=INK, linewidths=0.95, zorder=8)
    T(px + dx, py + dy, name, ha='left' if dx > 0 else 'right', fontsize=9.2, fontweight='bold', path_effects=HALO, zorder=9)
# the two river names, each beside the point of its main stem nearest to a chosen northing (map metres)
for stem, name, y_at, dx, ha in ((z['juba_stem_xy'], 'Juba', -265000.0, -0.16, 'right'), (z['shabelle_stem_xy'], 'Shabelle', -95000.0, -0.16, 'right')):
    k = int(np.argmin(np.abs(stem[:, 1] - y_at))); px, py = to_page(float(stem[k, 0]), float(stem[k, 1]))
    T(px + dx, py, name, ha=ha, fontsize=12.5, fontstyle='italic', fontweight='bold', path_effects=HALO, zorder=9)

# legend, north arrow and scale bar in the sea to the right
LX, ly = 8.6, 3.72
for line in textwrap.wrap('DRAINAGE LINES OF THE JUBA AND SHABELLE, BY COUNTRY', 36):
    T(LX, ly, line, fontsize=8.6, fontweight='bold', color=PAL['teal']); ly -= 0.2
ly -= 0.14
for u in (1, 2, 3):
    pg.plot([LX, LX + 0.36], [ly, ly], color=UNIT_COL[u], lw=2.6, solid_capstyle='round', zorder=9)
    T(LX + 0.5, ly, UNIT_NAME[u], fontsize=9.8); ly -= 0.28
ly -= 0.06
for j, w in enumerate((0.36, 0.8, 1.6, 2.8)):
    pg.plot([LX + j * 0.1, LX + j * 0.1], [ly - 0.09, ly + 0.09], color=INK, lw=w, solid_capstyle='butt', zorder=9)
T(LX + 0.5, ly, 'thicker line: more land drained', fontsize=9.2, color=PAL['muted'])
ay = to_page(0.0, -160000.0)[1]                                                                     # 160 km south of the projection centre: straight up is true north within half a degree
pg.annotate('', xy=(PW - 0.6, ay + 0.25), xytext=(PW - 0.6, ay - 0.25), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
T(PW - 0.6, ay - 0.33, 'N', ha='center', va='top', fontsize=10)
sb = 200.0 / S_KM
sx, sy = PW - 0.6 - sb, WIN_B + 0.42
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '200 km', fontsize=9.5, ha='center', va='bottom')

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12)
pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'W H E R E   T H E   J U B A   A N D   S H A B E L L E   B E G I N', ha='center', fontsize=21, fontweight='bold', zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12)
pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (
    ('Rivers', 'HydroRIVERS v1.0 (HydroSHEDS; Lehner and Grill, 2013). Drainage lines traced from elevation data: they show where water would run, not that it runs all year. '
               'The Shabelle is drawn joining the Juba, as in the data; in most years it dries up before reaching it.'),
    ('Map', 'Natural Earth 1:10m (countries, boundaries, lakes, towns). Dashed lines are boundaries Natural Earth classes as disputed or indefinite.'),
)
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.45
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 140):
        T(1.35, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.2
    yy -= 0.08
assert last > 0.15, last
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Juba_Shabelle_By_Country.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['basin', 'natural_earth_unit', 'reaches', 'catchment_km2', 'share_of_basin_pct', 'river_km'])
    for key, label in (('juba', 'Juba (with the shared lower course)'), ('shabelle', 'Shabelle'), ('both', 'Both')):
        for u, d in log[key]['by_unit'].items():
            w.writerow([label, u, d['reaches'], d['catchment_km2'], d['share_pct'], d['river_km']])
        w.writerow([label, 'all', log[key]['reaches'], log[key]['catchment_km2'], 100.0, round(sum(d['river_km'] for d in log[key]['by_unit'].values()), 1)])
(OUTPUT / 'Juba_Shabelle_Key_numbers.json').write_text(json.dumps(dict(
    reaches_drawn=int(len(ru)), both=log['both'], juba=log['juba'], shabelle=log['shabelle'], juba_main_stem=log['juba_main_stem'], shabelle_main_stem=log['shabelle_main_stem'],
    width_classes_upstream_km2=UP, km_per_inch=round(S_KM, 2), projection=log['projection'], grid=log['grid']), indent=2, ensure_ascii=False), encoding='utf-8')
