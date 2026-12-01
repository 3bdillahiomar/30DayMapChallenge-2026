"""#30DayMapChallenge 2026 | Day 12: Power | Wind power along the Gulf of Aden coast (Facebook version, zoomed on Zeila to Berbera). Version 1.

The same Global Wind Atlas mean wind power density at 100 m (W/m2, a modelled long-term average), in the same seven classes and colours as the national map, redrawn at 250 m cells for a window of
350 km by 308 km. Five towns are marked: Zeila, Lughaya, Bulhar and Berbera on the coast, and Hargeisa inland for orientation. Land only; the sea and the neighbouring countries are blank; no borders are drawn
and no country is named. No statistics are printed on the image; the figures behind the caption are in Wind_Power_Somaliland_Coast_Towns.csv.

Reads data/ (made by prepare_zoom_coast.py): zoom_coast.npz and zoom_coast_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Wind_Power_Somaliland_Coast_Day12_v1.png, Wind_Power_Somaliland_Coast_Towns.csv and Wind_Power_Somaliland_Coast_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of the national map.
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
STEM = 'Wind_Power_Somaliland_Coast_Day12_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '12', 'POWER'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1')
INK = PAL['ink']
BREAKS = [100, 200, 300, 400, 600, 800]                                                             # W/m2; class 0 = under 100 ... class 6 = 800 and over (as on the national map)
RAMP = ['#F1E8CC', '#E8D39B', '#DDB760', '#C68A0C', '#C05436', '#5A3696', '#182A36']
LABELS = ['under 100', '100 to 200', '200 to 300', '300 to 400', '400 to 600', '600 to 800', '800 and over']

z = np.load(DATA / 'zoom_coast.npz'); log = json.loads((DATA / 'zoom_coast_log.json').read_text(encoding='utf-8'))
pd, land = z['pd'], z['land']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = pd.shape
towns = dict(zip((str(t) for t in z['towns']), z['towns_xy']))
ok = land & np.isfinite(pd)
cls = np.digitize(pd, BREAKS)                                                                       # 0..6
cell_km2 = CELL * CELL / 1e6
print(f"window {NX} x {NY} cells of {CELL:.0f} m; land {float(ok.sum()) * cell_km2:,.0f} km2 with a wind value")

# ---------------------------------------------------------------- frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.145
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
FX, FY = X1 - X0, Y1 - Y0
MW = 11.7
S_KM = FX / 1000.0 / MW                                                                          # km per inch
MH = FY / 1000.0 / S_KM
assert MH <= WIN_T - WIN_B, MH
MX, MY = 0.15, WIN_B + ((WIN_T - WIN_B) - MH) / 2
to_page = lambda xm, ym: (MX + (xm - X0) / 1000.0 / S_KM, MY + (ym - Y0) / 1000.0 / S_KM)

def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
lut = np.zeros((8, 4), np.uint8)
for i, c in enumerate(RAMP):
    lut[i] = rgb(c) + [255]
img = np.where(ok[..., None], lut[np.clip(cls, 0, 6)], np.zeros(4, np.uint8)).astype(np.uint8)

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([MX / PW, MY / PH, MW / PW, MH / PH]); ax.set_axis_off()
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='box')
ax.imshow(img, extent=(X0, X1, Y0, Y1), origin='upper', interpolation='antialiased', zorder=2)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
HALO_L = [pe.withStroke(linewidth=2.4, foreground=PAL['paper'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# towns (positions typed by hand from general knowledge; the coastal names go to the sea side of the dot, Hargeisa inland to the right)
LAB = {'Zeila': (0.0, 0.26), 'Lughaya': (0.0, 0.26), 'Bulhar': (0.0, 0.26), 'Berbera': (0.0, 0.26), 'Hargeisa': (0.17, 0.0)}
for name, (xm, ym) in towns.items():
    px, py = to_page(float(xm), float(ym)); dx, dy = LAB[name]
    pg.scatter([px], [py], s=22, color=PAL['paper'], edgecolors=INK, linewidths=1.0, zorder=8)
    T(px + dx, py + dy, name, ha='left' if dx > 0 else 'center', fontsize=10.5, fontweight='bold', path_effects=HALO_L, zorder=9)

# north arrow and a 50 km scale bar in the sea at the top right
pg.annotate('', xy=(PW - 0.6, WIN_T - 0.12), xytext=(PW - 0.6, WIN_T - 0.62), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
T(PW - 0.6, WIN_T - 0.7, 'N', ha='center', va='top', fontsize=10)
sb = 50.0 / S_KM
sx, sy = PW - 0.6 - sb, WIN_T - 1.5
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '50 km', fontsize=9.5, ha='center', va='bottom')

# ---------------------------------------------------------------- title band, legend and sources
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'W I N D   P O W E R   A L O N G   T H E   G U L F   O F   A D E N', ha='center', fontsize=21, fontweight='bold', zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'MEAN WIND POWER DENSITY AT 100 m ABOVE THE GROUND, WATTS PER SQUARE METRE (W/m²)', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.55
for k in range(7):
    x0 = 0.63 + k * 1.58
    rect(x0, yL - 0.09, 0.3, 0.18, RAMP[k], PAL['rule'] if k == 0 else None, lw=0.7, z=13)
    T(x0 + 0.42, yL, LABELS[k], fontsize=9.6, zorder=13)
SOURCES = (
    ('Wind', 'Global Wind Atlas v3 (DTU Wind and Energy Systems with the World Bank Group), mean power density at 100 m. A modelled average, not measurements.'),
    ('Land', 'GHS-BUILT-S R2023A (European Commission JRC), used as the land mask. Town positions are approximate.'),
)
T(0.63, yA - 0.98, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = yA - 1.24
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 140):
        T(1.35, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.2
    yy -= 0.08
assert last > 0.15, last
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Wind_Power_Somaliland_Coast_Towns.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['town', 'position', 'land_cells_within_10_km', 'median_w_m2', 'p10_w_m2', 'p90_w_m2', 'share_at_or_above_300_pct', 'share_at_or_above_600_pct', 'point_on_land_cell', 'distance_to_coast_km'])
    for name in towns:
        t = log['towns'][name]
        w.writerow([name, 'coast' if name != 'Hargeisa' else 'inland', t['land_cells_within_10_km'], f"{t['median_w_m2']:.0f}", f"{t['p10_w_m2']:.0f}", f"{t['p90_w_m2']:.0f}",
                    t['share_at_or_above_300_pct'], t['share_at_or_above_600_pct'], t['on_land_with_wind_value'], t['distance_to_nearest_opposite_cell_km'] if name != 'Hargeisa' else ''])
(OUTPUT / 'Wind_Power_Somaliland_Coast_Key_numbers.json').write_text(json.dumps(dict(
    window_km=log['grid']['window_km'], cell_m=CELL, land_km2_in_window=round(float(ok.sum()) * cell_km2, 1), land_cells_without_wind_value=log['land_cells_without_wind_value'],
    power_density_land_in_window_w_m2=log['power_density_land_w_m2'], km_per_inch=round(S_KM, 2), projection=log['projection']), indent=2), encoding='utf-8')
