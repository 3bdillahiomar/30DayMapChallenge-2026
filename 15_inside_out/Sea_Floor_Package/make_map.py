"""#30DayMapChallenge 2026 | Day 15: Inside out | The sea floor off the Horn of Africa. Version 1.

"Inside out, upside down. Something on this map is not quite right." Most maps of this series coloured the land and left the sea blank. This one does the opposite: the sea carries
the colour, in seven depth bands from the shore to 5,000 m and deeper (Natural Earth 1:10m bathymetry), and the land is left as the blank window colour, with only its coastline. The legend,
the scale bar and the north arrow sit on the empty land, where the sea used to hold them, and the only names on the map are names of the sea.
No statistics are printed; the area of each band is in the table written next to the picture.

Reads data/ (made by prepare_data.py): grid.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Sea_Floor_Day15_InsideOut_v1.png, Sea_Floor_Depth_Bands.csv and Sea_Floor_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of the series, with a teal ramp for depth.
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
STEM = 'Sea_Floor_Day15_InsideOut_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '15', 'INSIDE OUT'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1')
INK = PAL['ink']
RAMP = ['#D5E8E4', '#B2D5D3', '#88BDC1', '#5D9FAC', '#3D7D92', '#275C77', '#163B55']                # shore to deep: 0-200, 200-1,000, 1,000-2,000 ... 5,000 m and deeper
LABELS = ['0 to 200', '200 to 1,000', '1,000 to 2,000', '2,000 to 3,000', '3,000 to 4,000', '4,000 to 5,000', '5,000 and deeper']

z = np.load(DATA / 'grid.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
dc = z['depth_class']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = dc.shape
assert list(log['classes']) == LABELS and int(dc.max()) == 7
print(f"sea {log['sea_km2']:,.0f} km2 of a {log['window_km2']:,.0f} km2 window; share of the sea by band {[log['classes'][l]['share_of_sea_pct'] for l in LABELS]}")

# ---------------------------------------------------------------- frame: the map fills the page width between the title band and the source band
PW, PH = 12.0, 14.0
TOP = 0.105
FX, FY = X1 - X0, Y1 - Y0
S_KM = FX / 1000.0 / PW                                                                          # km per inch
MH = FY / 1000.0 / S_KM
WIN_T = PH * (1 - TOP); WIN_B = WIN_T - MH
assert 1.2 < WIN_B < 1.35, WIN_B
to_page = lambda xm, ym: ((xm - X0) / 1000.0 / S_KM, WIN_B + (ym - Y0) / 1000.0 / S_KM)
on_land = lambda px, py: dc[int((Y1 - (Y0 + (py - WIN_B) * S_KM * 1000.0)) // CELL), int((px * S_KM * 1000.0) // CELL)] == 0     # is this page position over land?

def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
lut = np.zeros((8, 4), np.uint8)                                                                    # class 0 (land) stays transparent: the window colour shows
for i, c in enumerate(RAMP):
    lut[i + 1] = rgb(c) + [255]
img = lut[dc]

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, WIN_B / PH, 1, MH / PH]); ax.set_axis_off()
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='box')
ax.imshow(img, extent=(X0, X1, Y0, Y1), origin='upper', interpolation='antialiased', zorder=2)
cxy, coff = z['coast_xy'], z['coast_off']
ax.add_collection(LineCollection([cxy[coff[i]:coff[i + 1]] for i in range(len(coff) - 1)], colors=INK, linewidths=0.5, capstyle='round', joinstyle='round', zorder=4))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# the names of the sea (Natural Earth names; points typed by hand and checked in prepare_data.py)
spaced = lambda s: ' '.join(list(s.replace(' ', '  ')))
STYLE = {'Gulf of Aden': dict(text='Gulf of Aden', fontsize=10.5, sp=False), 'Arabian Sea': dict(text='Arabian Sea', fontsize=12.5, sp=True), 'INDIAN OCEAN': dict(text='INDIAN OCEAN', fontsize=17, sp=True)}
for name, (xm, ym) in zip((str(n) for n in z['name_text']), z['name_xy']):
    px, py = to_page(float(xm), float(ym)); st = STYLE[name]
    T(px, py, spaced(st['text']) if st['sp'] else st['text'], ha='center', fontsize=st['fontsize'], fontstyle='italic', color=PAL['paper'],
      path_effects=[pe.withStroke(linewidth=1.6, foreground='#163B55', alpha=0.35)])

# legend, scale bar and north arrow on the empty land
LX, ly = 0.62, 8.35
T(LX, ly, 'DEPTH OF THE SEA FLOOR, METRES', fontsize=8.6, fontweight='bold', color=PAL['teal']); ly -= 0.36
place = [(LX, 8.35), (LX + 2.6, 8.35)]
for k in range(7):
    rect(LX, ly - 0.105, 0.32, 0.21, RAMP[k], z=9); place.append((LX + 2.3, ly))
    T(LX + 0.46, ly, LABELS[k], fontsize=9.8); ly -= 0.32
ly -= 0.06
rect(LX, ly - 0.105, 0.32, 0.21, PAL['bg'], PAL['rule'], lw=0.9, z=9)
T(LX + 0.46, ly, 'land, left blank', fontsize=9.8, color=PAL['muted']); place.append((LX + 2.0, ly))
sb = 500.0 / S_KM
sx, sy = LX, ly - 0.75
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '500 km', fontsize=9.5, ha='center', va='bottom'); place += [(sx, sy), (sx + sb, sy)]
NAX, NAY = 0.78, 10.9
pg.annotate('', xy=(NAX, NAY + 0.5), xytext=(NAX, NAY), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
T(NAX, NAY - 0.08, 'N', ha='center', va='top', fontsize=10); place += [(NAX, NAY - 0.3), (NAX, NAY + 0.5)]
assert all(on_land(px, py) for px, py in place), 'the legend, scale bar or north arrow is not over land'

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12)
pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'T H E   S E A   F L O O R   O F F   T H E   H O R N   O F   A F R I C A', ha='center', fontsize=20, fontweight='bold', zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12)
pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (
    ('Depth', 'Natural Earth 1:10m bathymetry: depth bands drawn from a global sea-floor model (SRTM Plus) and smoothed by hand. They are not soundings and not for navigation.'),
    ('Coast, names', 'Natural Earth 1:10m.'),
)
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.45
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.2
    yy -= 0.08
assert last > 0.15, last
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Sea_Floor_Depth_Bands.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['depth_band_m', 'area_km2', 'share_of_the_sea_in_the_window_pct'])
    for l in LABELS:
        w.writerow([l, log['classes'][l]['km2'], log['classes'][l]['share_of_sea_pct']])
    w.writerow(['all sea in the window', log['sea_km2'], 100.0]); w.writerow(['not sea (land)', log['not_sea_km2'], ''])
(OUTPUT / 'Sea_Floor_Key_numbers.json').write_text(json.dumps(dict(
    window_km2=log['window_km2'], sea_km2=log['sea_km2'], not_sea_km2=log['not_sea_km2'], classes=log['classes'], km_per_inch=round(S_KM, 2), projection=log['projection'], grid=log['grid'],
    names=log['names'], coast_check_cells=log['coast_check_cells']), indent=2), encoding='utf-8')
