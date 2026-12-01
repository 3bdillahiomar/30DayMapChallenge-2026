"""#30DayMapChallenge 2026 | Day 18: NULL | Where the sea floor off the Horn of Africa has been measured. Version 1.

The theme is "NULL" and its description on the challenge page is left blank. This map draws the sea floor only where GEBCO's world sea-floor grid rests on a measurement, and leaves the rest
blank: that blank is the null. Three kinds of sea, taken straight from GEBCO's own Type Identifier Grid (prepare_data.py):
  measured             codes 10 to 17, GEBCO's direct methods: echo-sounders, seismic surveys, soundings taken from charts, lidar and optical sensors (deep teal)
  between soundings    code 44, a depth constrained by soundings in a compiled grid, interpolated between them (pale teal)
  no measurement       code 40, a depth estimated from satellite gravity (left blank, the colour of the window)
Land is GEBCO's own (code 0, plus the inland basins below sea level that prepare_data.py turns back into land) in a slightly darker tone with its coastline; the legend, the scale bar and the north arrow sit on the land, as on the Day 15 map, which has the same frame.
The only names on the map are names of the sea. No statistics are printed on the image; the areas are in the table written next to the picture.

Reads data/ (made by prepare_data.py): measured.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Sea_Floor_Measured_Day18_Null_v1.png, Sea_Floor_Measured_By_Code.csv and Sea_Floor_Measured_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of the series.
"""
import csv, json, os, textwrap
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
STEM = 'Sea_Floor_Measured_Day18_Null_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '18', 'NULL'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1')
INK = PAL['ink']
LAND, MEAS, BETW = '#DDD3C1', '#17657C', '#9DCAD2'                                                   # land, measured, between soundings; "no measurement" is the window colour
MEASURED, BETWEEN, NULL = (10, 11, 12, 13, 14, 15, 16, 17), (44,), (40,)                            # the code groups of prepare_data.py

z = np.load(DATA / 'measured.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
code = z['code']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = code.shape
assert set(int(v) for v in np.unique(code)) <= {0, *MEASURED, *BETWEEN, *NULL}
cls_names = list(log['by_class'])
print(f"sea {log['sea_km2']:,.0f} km2 of a {log['window_km2']:,.0f} km2 window; share of the sea by class {[log['by_class'][k]['share_of_sea_pct'] for k in cls_names]}")

# ---------------------------------------------------------------- frame: the map fills the page width between the title band and the source band (the frame of the Day 15 map)
PW, PH = 12.0, 14.0
TOP = 0.105
FX, FY = X1 - X0, Y1 - Y0
S_KM = FX / 1000.0 / PW                                                                          # km per inch
MH = FY / 1000.0 / S_KM
WIN_T = PH * (1 - TOP); WIN_B = WIN_T - MH
assert 1.2 < WIN_B < 1.35, WIN_B
def on_land(px, py):
    """Is this page position (inches) over land?"""
    r = int((Y1 - (Y0 + (py - WIN_B) * S_KM * 1000.0)) // CELL); c = int((px * S_KM * 1000.0) // CELL)
    assert 0 <= r < NY and 0 <= c < NX, (px, py)
    return code[r, c] == 0

def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
lut = np.zeros((256, 3), np.uint8); lut[:] = rgb(PAL['bg'])
lut[0] = rgb(LAND)
for c in MEASURED:
    lut[c] = rgb(MEAS)
for c in BETWEEN:
    lut[c] = rgb(BETW)
img = lut[code]

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, WIN_B / PH, 1, MH / PH]); ax.set_axis_off()
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='box')
ax.imshow(img, extent=(X0, X1, Y0, Y1), origin='upper', interpolation='antialiased', zorder=2)
xs = X0 + (np.arange(NX) + 0.5) * CELL; ys = Y1 - (np.arange(NY) + 0.5) * CELL
ax.contour(xs, ys, (code == 0).astype(np.float32), levels=[0.5], colors=INK, linewidths=0.45, zorder=4)   # the coast: where GEBCO's land stops
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2):
    p = Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z); pg.add_patch(p); return p
to_page = lambda xm, ym: ((xm - X0) / 1000.0 / S_KM, WIN_B + (ym - Y0) / 1000.0 / S_KM)

# the names of the sea (Natural Earth names; points typed by hand where few survey tracks lie under the text, and checked in prepare_data.py)
spaced = lambda s: ' '.join(list(s.replace(' ', '  ')))
STYLE = {'Gulf of Aden': dict(text='Gulf of Aden', fontsize=10.5, sp=False), 'Arabian Sea': dict(text='Arabian Sea', fontsize=12.5, sp=True), 'INDIAN OCEAN': dict(text='INDIAN OCEAN', fontsize=17, sp=True)}
for name, (xm, ym) in zip((str(n) for n in z['name_text']), z['name_xy']):
    px, py = to_page(float(xm), float(ym)); st = STYLE[name]
    T(px, py, spaced(st['text']) if st['sp'] else st['text'], ha='center', fontsize=st['fontsize'], fontstyle='italic', color='#756E60',
      path_effects=[pe.withStroke(linewidth=2.6, foreground=PAL['bg'], alpha=0.92)])

# legend, scale bar and north arrow on the land
LX = 0.62
over_land = []                                                                                      # everything that must lie over land
t = T(LX, 8.95, "WHAT THE DEPTH IN GEBCO'S SEA-FLOOR GRID IS BASED ON", fontsize=8.6, fontweight='bold', color=PAL['teal']); over_land.append(t)
ENTRIES = [(MEAS, None, 'Measured', 'by echo-sounder, seismic survey, lidar or optical sensor'),
           (BETW, None, 'Between soundings', 'interpolated, in a compiled grid'),
           (PAL['bg'], PAL['rule'], 'No measurement', 'depth estimated from satellite gravity'),
           (LAND, INK, 'Land', None)]
ly = 8.5
for fc, ec, name, desc in ENTRIES:
    over_land.append(rect(LX, ly - 0.105, 0.32, 0.21, fc, ec, lw=0.6 if ec == INK else 0.9, z=9))
    if desc:
        over_land.append(T(LX + 0.46, ly + 0.07, name, fontsize=9.8)); over_land.append(T(LX + 0.46, ly - 0.12, desc, fontsize=8.4, color=PAL['muted'])); ly -= 0.52
    else:
        over_land.append(T(LX + 0.46, ly, name, fontsize=9.8)); ly -= 0.52
sb = 500.0 / S_KM
sx, sy = LX, ly - 0.3
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
over_land.append(T(sx + sb / 2, sy + 0.2, '500 km', fontsize=9.5, ha='center', va='bottom'))
NAX, NAY = 0.78, 10.9
pg.annotate('', xy=(NAX, NAY + 0.5), xytext=(NAX, NAY), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
over_land.append(T(NAX, NAY - 0.08, 'N', ha='center', va='top', fontsize=10))
anchors = [(sx, sy), (sx + sb, sy), (NAX, NAY - 0.3), (NAX, NAY + 0.5)]
assert all(on_land(px, py) for px, py in anchors), 'the scale bar or north arrow is not over land'

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12)
pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
title = '   '.join(' '.join(w) for w in 'WHERE THE SEA FLOOR HAS BEEN MEASURED'.split())
t_title = T(PW / 2, 13.13, title, ha='center', fontsize=20, fontweight='bold', zorder=13)
t_sub = T(PW / 2, 12.78, 'Off the Horn of Africa. Most of the sea is blank: its depth is estimated, not measured.', ha='center', fontsize=10.2, color=PAL['muted'], zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12)
pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (
    ('Source type', "GEBCO_2026 Type Identifier Grid (GEBCO Bathymetric Compilation Group 2026): which kind of source each 460 m cell of GEBCO's world sea-floor grid is based on. "
                    "Measured means GEBCO's direct methods. Not for navigation."),
    ('Land, names', "GEBCO's land cells; sea names: Natural Earth 1:10m."),
)
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.43
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- the checks that need the finished layout: text over land, text inside the page and its band
fig.canvas.draw(); rend = fig.canvas.get_renderer()
for a in over_land:
    bb = a.get_window_extent(rend)
    for px in np.linspace(bb.x0 - 4, bb.x1 + 4, 13):
        for py in np.linspace(bb.y0 - 4, bb.y1 + 4, 5):
            assert on_land(px / DPI, py / DPI), f'part of the legend, scale bar or north arrow is not over land: {a.get_text() if hasattr(a, "get_text") else a}'
for tx in (t_title, t_sub):
    bb = tx.get_window_extent(rend)
    assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > WIN_T + 0.08 and bb.y1 / DPI < 13.45, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI, bb.y1 / DPI)
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
group = lambda c: 'land' if c == 0 else 'measured' if c in MEASURED else 'between soundings' if c in BETWEEN else 'no measurement'
with open(OUTPUT / 'Sea_Floor_Measured_By_Code.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['gebco_code', 'map_class', 'gebco_definition', 'area_km2', 'share_of_the_sea_in_the_window_pct'])
    for c, v in log['by_code'].items():
        w.writerow([c, group(int(c)), v['meaning'], v['km2'], v['share_of_sea_pct'] if v['share_of_sea_pct'] is not None else ''])
    for k, v in log['by_class'].items():
        w.writerow(['', k, 'sum of the codes of the class', v['km2'], v['share_of_sea_pct']])
    w.writerow(['', 'all sea in the window', '', log['sea_km2'], 100.0]); w.writerow(['', 'land', "GEBCO's own land cells (code 0)", log['land_km2'], ''])
(OUTPUT / 'Sea_Floor_Measured_Key_numbers.json').write_text(json.dumps(dict(
    window_km2=log['window_km2'], sea_km2=log['sea_km2'], land_km2=log['land_km2'], by_class=log['by_class'], within_50_km_of_the_berbera_piers=log['within_50_km_of_the_berbera_piers'], km_per_inch=round(S_KM, 2),
    projection=log['projection'], grid=log['grid'], source=log['source'], land_against_day_15=log['land_against_day_15']), indent=2), encoding='utf-8')
