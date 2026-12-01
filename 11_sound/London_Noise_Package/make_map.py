"""#30DayMapChallenge 2026 | Day 11: Senses: Sound | Road and rail noise in London. Version 3 (v1 and v2 were titled "The hum of London"; v3 only changes the title).

Road and rail noise across Greater London as bands of annual-average sound level (Lden, 24 hours, evening and night weighted up), from the GLA London Datastore's "Noise Pollution in London" files. At each
10 m cell the louder of road and rail is shown, in five bands from 55 dB (pale) to 75 dB and over (dark). Everything below 55 dB, or not mapped, is left as paper. The figures are modelled, not measured.
Version 2: no headline number (v1 had '31% of London's area is above 55 dB' and '11% is above 65 dB'), the notes are a short source list instead of five paragraphs, and the map is a little larger.

Reads data/ (made by prepare_data.py): grid.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/London_Noise_Day11_Sound_v3.png, London_Noise_Classes.csv and London_Noise_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of Day 7 to Day 9 (read from two sample maps a friend sent).
"""
import csv, json, os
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
STEM = 'London_Noise_Day11_Sound_v3'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '11', 'SENSES: SOUND'
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C, teal 1E788A, terracotta C05436, purple 5A369C.
# 'muted' is the sample's grey-brown made darker so small notes reach a contrast of 4.8:1 on the land cream and 5.5:1 on the page cream.
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', ochre_text='#9A6400')
INK = PAL['ink']
RAMP = ['#EBD8A6', '#C68A0C', '#C05436', '#5A3696', '#182A36']                                    # 55-59.9, 60-64.9, 65-69.9, 70-74.9, 75 and over: pale yellow, ochre, terracotta, purple, navy
LABELS = ['55 to 59.9', '60 to 64.9', '65 to 69.9', '70 to 74.9', '75 and over']

z = np.load(DATA / 'grid.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
loud, road, rail, london = z['loud'], z['road'], z['rail'], z['london'].astype(bool)
X0, Y0 = (float(v) for v in z['origin']); CELL = float(z['cell'][0]); NY, NX = loud.shape
outline = z['outline']
assert (NX, NY) == tuple(log['grid']['size'])
cell_km2 = CELL * CELL / 1e6
london_km2 = float(london.sum()) * cell_km2
area = {k: [float(((g == c) & london).sum()) * cell_km2 for c in range(1, 6)] for k, g in (('road', road), ('rail', rail), ('loud', loud))}
share = {k: 100 * sum(v) / london_km2 for k, v in area.items()}
share65 = {k: 100 * sum(v[2:]) / london_km2 for k, v in area.items()}
band_share = [100 * a / london_km2 for a in area['loud']]
print(f"London {london_km2:,.1f} km2; at 55 dB or more: road or rail {share['loud']:.1f}% (road {share['road']:.1f}%, rail {share['rail']:.1f}%); 65 dB or more {share65['loud']:.1f}%")

# ---------------------------------------------------------------- frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.185
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
ex = (outline[:, 0].min() - 600, outline[:, 0].max() + 600)
ey = (outline[:, 1].min() - 600, outline[:, 1].max() + 600)
MW = 11.7
S_M = (ex[1] - ex[0]) / MW                                                                       # metres per inch
MH = (ey[1] - ey[0]) / S_M
assert MH <= WIN_T - WIN_B, MH
MX, MY = 0.15, WIN_B + ((WIN_T - WIN_B) - MH) / 2

# ---------------------------------------------------------------- the picture: one RGBA array, London as paper, the noise bands on it
def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
lut = np.zeros((7, 4), np.uint8)
lut[0] = rgb(PAL['paper']) + [255]
for i, c in enumerate(RAMP):
    lut[i + 1] = rgb(c) + [255]
lut[6] = [0, 0, 0, 0]
idx = np.where(london, loud, 6).astype(np.uint8)
img = lut[idx]                                                                                   # the grid's first row is the northern edge, as imshow(origin='upper') expects
del idx

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([MX / PW, MY / PH, MW / PW, MH / PH]); ax.set_axis_off()
ax.set_xlim(*ex); ax.set_ylim(*ey); ax.set_aspect('equal', adjustable='box')
ax.imshow(img, extent=(X0, X0 + NX * CELL, Y0, Y0 + NY * CELL), origin='upper', interpolation='antialiased', zorder=2)
ax.plot(outline[:, 0], outline[:, 1], color=INK, lw=0.7, solid_joinstyle='round', zorder=4)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
HALO = [pe.withStroke(linewidth=3, foreground=PAL['bg'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# north arrow and scale bar (10 km), in the empty corners of the window
pg.annotate('', xy=(0.6, WIN_T - 0.12), xytext=(0.6, WIN_T - 0.62), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14, path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['bg']), pe.Normal()]))
T(0.6, WIN_T - 0.7, 'N', ha='center', va='top', fontsize=10, path_effects=HALO)
sb = 10000.0 / S_M
sx, sy = PW - 0.6 - sb, WIN_B + 0.5
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '10 km', fontsize=9.5, ha='center', va='bottom', path_effects=HALO)

# ---------------------------------------------------------------- title band, legend band and notes
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'R O A D   A N D   R A I L   N O I S E   I N   L O N D O N', ha='center', fontsize=24, fontweight='bold', zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'ROAD AND RAIL NOISE, DECIBELS (Lden)  ·  ANNUAL AVERAGE OVER 24 HOURS  ·  THE LOUDER OF THE TWO', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.58
for k in range(5):
    x0 = 0.63 + k * 2.28
    rect(x0, yL - 0.09, 0.3, 0.18, RAMP[k], z=13)
    T(x0 + 0.42, yL + 0.05, f'{LABELS[k]} dB', fontsize=9.6, zorder=13)
    T(x0 + 0.42, yL - 0.17, f'{band_share[k]:.1f}% of London', fontsize=8.4, color=PAL['muted'], zorder=13)
yL2 = yL - 0.52
rect(0.63, yL2 - 0.09, 0.3, 0.18, PAL['paper'], PAL['rule'], z=13)
T(1.05, yL2, 'below 55 dB, or not mapped (not necessarily quiet)', fontsize=9.2, zorder=13)
import textwrap
SOURCES = (
    ('Noise', 'Greater London Authority, London Datastore, "Noise Pollution in London" (road and rail, Lden), files dated 2018. Modelled annual averages, not measurements. '
              'Road and rail only: aircraft, nightlife and building work are not included.'),
    ('Outline', 'Greater London Authority boundary. Contains OS data © Crown copyright and database right.'),
)
T(0.63, yL2 - 0.5, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = yL2 - 0.76
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 138):
        T(1.45, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.2
    yy -= 0.08
assert last > 0.15, last
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'London_Noise_Classes.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['band_db_lden', 'road_km2', 'rail_km2', 'louder_of_road_and_rail_km2', 'louder_of_road_and_rail_share_of_london_pct'])
    for k in range(5):
        w.writerow([LABELS[k], f"{area['road'][k]:.2f}", f"{area['rail'][k]:.2f}", f"{area['loud'][k]:.2f}", f'{band_share[k]:.2f}'])
(OUTPUT / 'London_Noise_Key_numbers.json').write_text(json.dumps(dict(
    london_area_km2=round(london_km2, 1), share_of_london_pct_55_plus={k: round(v, 2) for k, v in share.items()}, share_of_london_pct_65_plus={k: round(v, 2) for k, v in share65.items()},
    area_km2_by_band={k: [round(a, 2) for a in v] for k, v in area.items()}, bands=LABELS, km_per_inch=round(S_M / 1000, 2), crs='EPSG:27700', grid_cell_m=CELL), indent=2), encoding='utf-8')
