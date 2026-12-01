"""#30DayMapChallenge 2026 | Day 12: Power | Wind power in East Africa. Version 1.

Global Wind Atlas 4.0 mean wind power density at 100 m (W/m2, a modelled long-term average) over the land of ten countries, in the same seven classes as the Somalia map
(under 100 to 800 and over) and the same colours except a slightly yellower palest class. Country shapes, boundary lines, lakes and twelve cities come from Natural Earth 1:10m. The map fills the whole window: the mapped countries carry the wind colours,
other land is a flat neutral tone, the sea and the lakes are left as the window colour. Boundary lines are drawn as Natural Earth classes them: plain international lines solid, lines it
calls disputed or indefinite dashed. No country names and no statistics are printed; the figures are in the tables written next to the picture.

Reads data/ (made by prepare_data.py): grid.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/East_Africa_Wind_Day12_Power_v1.png, East_Africa_Wind_By_Country.csv and East_Africa_Wind_Key_numbers.json.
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
STEM = 'East_Africa_Wind_Day12_Power_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '12', 'POWER'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', other='#DBD5C7')
INK = PAL['ink']
BREAKS = [100, 200, 300, 400, 600, 800]                                                             # W/m2; class 0 = under 100 ... class 6 = 800 and over
RAMP = ['#F2E5BE', '#E8D39B', '#DDB760', '#C68A0C', '#C05436', '#5A3696', '#182A36']                # the Somalia map's ramp; only the palest class is a little yellower here, because half the land is in it and it must not look like water
LABELS = ['under 100', '100 to 200', '200 to 300', '300 to 400', '400 to 600', '600 to 800', '800 and over']

z = np.load(DATA / 'grid.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
pd, unit = z['pd'], z['unit']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = pd.shape
assert log['thresholds_w_m2'] == BREAKS
ok = np.isfinite(pd)
idx = np.full(pd.shape, 8, np.uint8)                                                                # 8 = sea or lake (left transparent)
idx[(unit == 100) | ((unit >= 1) & (unit <= 11))] = 7                                               # 7 = land that is not mapped (other countries, and the few region cells without an Atlas value)
idx[ok] = np.digitize(pd[ok], BREAKS).astype(np.uint8)                                              # 0..6 = the wind classes
share = [100 * float((idx == k).sum()) / float(ok.sum()) for k in range(7)]
assert all(abs(a - b) < 0.006 for a, b in zip(share, log['region']['class_shares_pct'])), (share, log['region']['class_shares_pct'])
print(f"region land with a wind value {float(ok.sum()) * CELL * CELL / 1e6:,.0f} km2; class shares {[round(s, 1) for s in share]}")

# ---------------------------------------------------------------- frame: the map fills the page width between the title band and the source band
PW, PH = 12.0, 14.0
TOP = 0.105
FX, FY = X1 - X0, Y1 - Y0
S_KM = FX / 1000.0 / PW                                                                          # km per inch
MH = FY / 1000.0 / S_KM
WIN_T = PH * (1 - TOP); WIN_B = WIN_T - MH
assert 1.2 < WIN_B < 1.35, WIN_B
to_page = lambda xm, ym: ((xm - X0) / 1000.0 / S_KM, WIN_B + (ym - Y0) / 1000.0 / S_KM)

def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
lut = np.zeros((9, 4), np.uint8)
for i, c in enumerate(RAMP):
    lut[i] = rgb(c) + [255]
lut[7] = rgb(PAL['other']) + [255]
img = lut[idx]
del idx

def segs(xy, off, keep=None):
    return [xy[off[i]:off[i + 1]] for i in range(len(off) - 1) if keep is None or keep[i]]

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, WIN_B / PH, 1, MH / PH]); ax.set_axis_off()
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='box')
ax.imshow(img, extent=(X0, X1, Y0, Y1), origin='upper', interpolation='antialiased', zorder=2)
ax.add_collection(LineCollection(segs(z['coast_xy'], z['coast_off']), colors=PAL['muted'], linewidths=0.5, capstyle='round', joinstyle='round', zorder=4))
ax.add_collection(LineCollection(segs(z['lake_xy'], z['lake_off']), colors=PAL['muted'], linewidths=0.4, capstyle='round', joinstyle='round', zorder=4))
bc, br = z['border_class'], z['border_region'].astype(bool)
bxy, boff = z['border_xy'], z['border_off']
ax.add_collection(LineCollection(segs(bxy, boff, ~br), colors=PAL['muted'], linewidths=0.4, capstyle='round', joinstyle='round', zorder=4))            # lines between two countries that are not mapped
ax.add_collection(LineCollection(segs(bxy, boff, br), colors=PAL['paper'], linewidths=1.7, alpha=0.9, capstyle='round', joinstyle='round', zorder=5))  # a light casing so that lines stay visible on the dark classes
ax.add_collection(LineCollection(segs(bxy, boff, br & (bc == 0)), colors=INK, linewidths=0.65, capstyle='round', joinstyle='round', zorder=6))
ax.add_collection(LineCollection(segs(bxy, boff, br & (bc > 0)), colors=INK, linewidths=0.75, linestyles=[(0, (3.2, 2.4))], capstyle='butt', zorder=6))  # Natural Earth: disputed or indefinite
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
HALO = [pe.withStroke(linewidth=2.6, foreground=PAL['paper'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# cities for orientation (positions from Natural Earth); offsets in inches, a negative x puts the name to the left of the dot
LAB = {'Asmara': (-0.13, 0.0), 'Djibouti': (0.13, 0.1), 'Addis Ababa': (0.13, 0.0), 'Hargeisa': (0.13, 0.0), 'Mogadishu': (0.14, -0.05), 'Juba': (0.13, 0.0), 'Kampala': (-0.13, 0.04),
       'Nairobi': (0.13, 0.0), 'Kigali': (-0.13, 0.03), 'Bujumbura': (-0.13, -0.03), 'Dodoma': (0.13, 0.0), 'Dar es Salaam': (0.14, -0.09)}
for name, (xm, ym) in zip((str(n) for n in z['city_names']), z['city_xy']):
    px, py = to_page(float(xm), float(ym)); dx, dy = LAB[name]
    pg.scatter([px], [py], s=17, color=PAL['paper'], edgecolors=INK, linewidths=0.95, zorder=8)
    T(px + dx, py + dy, name, ha='left' if dx > 0 else 'right', fontsize=9.2, fontweight='bold', path_effects=HALO, zorder=9)

# legend, north arrow and scale bar in the open sea to the right
LX, ly = 8.3, 5.8                                                                                   # high enough to clear the Aldabra atolls, which sit just under the last row otherwise
for line in textwrap.wrap('MEAN WIND POWER DENSITY AT 100 m ABOVE THE GROUND, WATTS PER SQUARE METRE (W/m²)', 36):
    T(LX, ly, line, fontsize=8.6, fontweight='bold', color=PAL['teal']); ly -= 0.2
ly -= 0.14
for k in range(6, -1, -1):
    rect(LX, ly - 0.105, 0.32, 0.21, RAMP[k], PAL['rule'] if k == 0 else None, lw=0.7, z=9)
    T(LX + 0.46, ly, LABELS[k], fontsize=9.8)
    ly -= 0.32
ly -= 0.04
rect(LX, ly - 0.105, 0.32, 0.21, PAL['other'], z=9)
T(LX + 0.46, ly, 'not mapped', fontsize=9.8, color=PAL['muted'])
ay = to_page(0.0, 0.0)[1]                                                                           # the latitude of the projection centre, where straight up is true north even at the right edge
pg.annotate('', xy=(PW - 0.6, ay + 0.3), xytext=(PW - 0.6, ay - 0.2), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
T(PW - 0.6, ay - 0.28, 'N', ha='center', va='top', fontsize=10)
sb = 500.0 / S_KM
sx, sy = PW - 0.6 - sb, WIN_B + 0.42
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '500 km', fontsize=9.5, ha='center', va='bottom')

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12)
pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'W I N D   P O W E R   I N   E A S T   A F R I C A', ha='center', fontsize=26, fontweight='bold', zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12)
pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (
    ('Wind', "Global Wind Atlas 4.0 (DTU Wind and Energy Systems, funded by the World Bank's ESMAP), mean power density at 100 m. A modelled average, not measurements. "
             'The thin line along the Equator is an artefact of the Atlas.'),
    ('Map', 'Natural Earth 1:10m (countries, boundaries, lakes, cities). Dashed lines are boundaries Natural Earth classes as disputed or indefinite.'),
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
with open(OUTPUT / 'East_Africa_Wind_By_Country.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['natural_earth_unit', 'adm0_a3', 'land_km2', 'land_km2_without_wind_value', 'median_w_m2', 'p10_w_m2', 'p90_w_m2', 'mean_w_m2', 'share_at_or_above_300_pct'] + [f'share_pct_{l.replace(" ", "_")}' for l in LABELS])
    for name, u in log['units'].items():
        w.writerow([name, u['natural_earth_adm0_a3'], u['land_km2'], u['land_km2_without_wind_value'], u['median_w_m2'], u['p10_w_m2'], u['p90_w_m2'], u['mean_w_m2'], u['share_at_or_above_300_pct']] + u['class_shares_pct'])
    r = log['region']
    w.writerow(['All eleven units', '', log['region_land_km2'], log['region_land_km2_without_wind_value'], r['median_w_m2'], r['p10_w_m2'], r['p90_w_m2'], r['mean_w_m2'], r['share_at_or_above_300_pct']] + r['class_shares_pct'])
(OUTPUT / 'East_Africa_Wind_Key_numbers.json').write_text(json.dumps(dict(
    region_land_km2=log['region_land_km2'], region_land_km2_without_wind_value=log['region_land_km2_without_wind_value'], region=log['region'], classes=LABELS,
    boundaries_not_plain_international=log['boundaries_not_plain_international'], km_per_inch=round(S_KM, 2), projection=log['projection'], grid=log['grid']), indent=2), encoding='utf-8')
