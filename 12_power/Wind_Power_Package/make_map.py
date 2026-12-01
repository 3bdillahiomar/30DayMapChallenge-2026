"""#30DayMapChallenge 2026 | Day 12: Power | The power in the wind. Version 4 (v4 only corrects the credit: the files are Global Wind Atlas 4.0, not v3 as v1 to v3 said; the picture is otherwise v3).

Global Wind Atlas mean wind power density at 100 m (W/m2, a modelled long-term average) over the land, in seven classes from under 100 to 800 and over; the sea is left blank and no borders are drawn.
Version 3: no headline numbers (v1 and v2 had 41% of land at 300 W/m2 or more and the survey's 44% electricity beside the map); the map window is larger and the legend sits in the sea. Eight towns are marked for orientation.

Reads data/ (made by prepare_data.py): grid.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Wind_Power_Day12_Power_v4.png, Wind_Power_Classes.csv and Wind_Power_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of Day 7 to Day 9 and the London noise map.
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
STEM = 'Wind_Power_Day12_Power_v4'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '12', 'POWER'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', ochre_text='#9A6400')
INK = PAL['ink']
BREAKS = [100, 200, 300, 400, 600, 800]                                                             # W/m2; class 0 = under 100 ... class 6 = 800 and over
RAMP = ['#F1E8CC', '#E8D39B', '#DDB760', '#C68A0C', '#C05436', '#5A3696', '#182A36']
LABELS = ['under 100', '100 to 200', '200 to 300', '300 to 400', '400 to 600', '600 to 800', '800 and over']
THR = 300

z = np.load(DATA / 'grid.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
pd, land = z['pd'], z['land']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = pd.shape
towns = dict(zip((str(t) for t in z['towns']), z['towns_xy']))
ok = land & np.isfinite(pd)
cls = np.digitize(pd, BREAKS)                                                                       # 0..6
cell_km2 = CELL * CELL / 1e6
land_km2 = float(ok.sum()) * cell_km2
share = [100 * float(((cls == k) & ok).sum()) / float(ok.sum()) for k in range(7)]
share_thr = log['share_of_land_above_w_m2_pct'][str(THR)]
assert abs(sum(share) - 100) < 1e-6 and abs(100 * float((pd[ok] >= THR).mean()) - share_thr) < 0.01
print(f"land {land_km2:,.0f} km2 with wind data; {share_thr:.1f}% of it at or above {THR} W/m2; class shares {[round(s, 1) for s in share]}")

# ---------------------------------------------------------------- frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.09
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
FX, FY = X1 - X0, Y1 - Y0
MH = (WIN_T - WIN_B) - 0.24
S_KM = FY / 1000.0 / MH                                                                          # km per inch
MW = FX / 1000.0 / S_KM
MX, MY = 0.35, WIN_B + ((WIN_T - WIN_B) - MH) / 2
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
HALO = [pe.withStroke(linewidth=3, foreground=PAL['bg'])]
HALO_L = [pe.withStroke(linewidth=2.2, foreground=PAL['paper'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# towns for orientation (positions typed by hand from general knowledge; labels go to the sea side of the dot)
LAB = {'Mogadishu': (0.18, -0.02), 'Kismayo': (0.18, 0.0), 'Baidoa': (-0.18, 0.0), 'Beledweyne': (-0.18, 0.0), 'Garowe': (0.18, 0.0), 'Bosaso': (0.18, 0.12), 'Berbera': (0.0, 0.2), 'Hargeisa': (-0.18, 0.0)}
for name, (xm, ym) in towns.items():
    px, py = to_page(float(xm), float(ym)); dx, dy = LAB[name]
    pg.scatter([px], [py], s=16, color=PAL['paper'], edgecolors=INK, linewidths=0.9, zorder=8)
    T(px + dx, py + dy, name, ha='left' if dx > 0 else ('right' if dx < 0 else 'center'), fontsize=8.6, fontweight='bold', path_effects=HALO_L, zorder=9)

# north arrow, scale bar (500 km), headline block in the empty sea to the right
pg.annotate('', xy=(PW - 0.6, WIN_T - 0.12), xytext=(PW - 0.6, WIN_T - 0.62), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
T(PW - 0.6, WIN_T - 0.7, 'N', ha='center', va='top', fontsize=10)
sb = 500.0 / S_KM
sx, sy = PW - 0.6 - sb, WIN_B + 0.4
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '500 km', fontsize=9.5, ha='center', va='bottom')
# legend in the empty sea to the lower right of the map (highest class on top)
LX = 8.0
ly = 6.3
for line in textwrap.wrap('MEAN WIND POWER DENSITY AT 100 m ABOVE THE GROUND, WATTS PER SQUARE METRE (W/m²)  ·  SHARE OF THE LAND', 36):
    T(LX, ly, line, fontsize=8.6, fontweight='bold', color=PAL['teal']); ly -= 0.2
ly -= 0.22
for k in range(6, -1, -1):
    rect(LX, ly - 0.11, 0.32, 0.22, RAMP[k], PAL['rule'] if k == 0 else None, lw=0.7, z=9)
    T(LX + 0.46, ly, LABELS[k], fontsize=9.8)
    T(LX + 3.55, ly, f'{share[k]:.1f}%', fontsize=9.4, color=PAL['muted'], ha='right')
    ly -= 0.37

# ---------------------------------------------------------------- title band, legend band and notes
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'T H E   P O W E R   I N   T H E   W I N D', ha='center', fontsize=26, fontweight='bold', zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
SOURCES = (
    ('Wind', "Global Wind Atlas 4.0 (DTU Wind and Energy Systems, funded by the World Bank's ESMAP), mean power density at 100 m. A modelled average, not measurements. "
             'The faint line in the south-west is a step in the Atlas data at the Equator, not a boundary.'),
    ('Land', 'GHS-BUILT-S R2023A (European Commission JRC), used as the land mask.'),
)
T(0.63, yA - 0.21, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = yA - 0.47
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 140):
        T(1.35, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.2
    yy -= 0.08
assert last > 0.15, last
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
lo = [0] + BREAKS; hi = BREAKS + [None]
with open(OUTPUT / 'Wind_Power_Classes.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['class_w_m2', 'from_w_m2', 'to_w_m2', 'land_area_km2', 'share_of_land_pct'])
    for k in range(7):
        w.writerow([LABELS[k], lo[k], hi[k] if hi[k] else '', f'{float(((cls == k) & ok).sum()) * cell_km2:.1f}', f'{share[k]:.2f}'])
(OUTPUT / 'Wind_Power_Key_numbers.json').write_text(json.dumps(dict(
    land_km2_with_wind_value=round(land_km2, 1), share_of_land_pct_at_or_above_300_w_m2=share_thr, class_shares_pct=dict(zip(LABELS, [round(s, 2) for s in share])),
    power_density_land_w_m2=log['power_density_land_w_m2'], wind_speed_land_m_s=log['wind_speed_land_m_s'], share_of_land_above_w_m2_pct=log['share_of_land_above_w_m2_pct'],
    km_per_inch=round(S_KM, 2), projection=log['projection']), indent=2), encoding='utf-8')
