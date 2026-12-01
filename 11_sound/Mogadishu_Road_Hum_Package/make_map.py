"""#30DayMapChallenge 2026 | Day 11: Senses: Sound | The road hum of Mogadishu. Version 1.

An ESTIMATE, not noise data: how far the hum of the main roads reaches, drawn as four distance bands around the OpenStreetMap trunk, primary, secondary and tertiary roads (within 25 m, 25 to 50 m, 50 to 100 m,
100 to 200 m). Behind them the buildings (grey, darker where there are more) and the other mapped streets (pale lines) show the city. No noise survey or noise model of Mogadishu was used.

Reads data/ (made by prepare_data.py): grid.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Mogadishu_Road_Hum_Day11_Sound_v1.png, Mogadishu_Road_Hum_Bands.csv and Mogadishu_Road_Hum_Key_numbers.json.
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
STEM = 'Mogadishu_Road_Hum_Day11_Sound_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '11', 'SENSES: SOUND'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', ochre_text='#9A6400', stone='#BDB9A6')
INK = PAL['ink']
RAMP = ['#182A36', '#C05436', '#C68A0C', '#EBD8A6']                                                # within 25 m (navy), 25-50 (terracotta), 50-100 (ochre), 100-200 (pale yellow)
LABELS = ['within 25 m', '25 to 50 m', '50 to 100 m', '100 to 200 m']

z = np.load(DATA / 'grid.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
band, dens, main_xy, street_xy = z['band'], z['dens'], z['main_xy'], z['street_xy']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = band.shape
assert (NX, NY) == tuple(log['frame']['size'])
n_in = log['footprints_in_frame']
fb = log['footprints_by_band_in_frame']
counts = [fb['within_25m_only'], fb['25_to_50m'], fb['50_to_100m'], fb['100_to_200m']]
beyond = fb['beyond_200m']
assert sum(counts) + beyond == n_in
band_share = [100 * c / n_in for c in counts]
beyond_share = 100 * beyond / n_in
within = {d: log['share_of_frame_footprints_within_pct'][str(d)] for d in (25, 50, 100, 200)}
print(f"{n_in:,} footprints in frame; within 50 m of a main road {within[50]:.1f}%, within 100 m {within[100]:.1f}%, within 200 m {within[200]:.1f}%")

# ---------------------------------------------------------------- frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.215
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
FX, FY = X1 - X0, Y1 - Y0
MW = 11.4
S_M = FX / MW                                                                                    # metres per inch
MH = FY / S_M
assert MH <= WIN_T - WIN_B - 0.1, MH
MX, MY = (PW - MW) / 2, WIN_B + ((WIN_T - WIN_B) - MH) / 2

# ---------------------------------------------------------------- pictures: buildings (grey), bands (colour)
def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
alpha = np.clip(np.log1p(dens) / np.log1p(80), 0, 1) ** 0.7 * 0.95
dimg = np.zeros(dens.shape + (4,), np.uint8)
dimg[..., :3] = rgb(PAL['stone']); dimg[..., 3] = np.round(alpha * 255).astype(np.uint8)
lut = np.zeros((5, 4), np.uint8)
for i, c in enumerate(RAMP):
    lut[i + 1] = rgb(c) + [255]
bimg = lut[band]

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([MX / PW, MY / PH, MW / PW, MH / PH]); ax.set_axis_off()
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal', adjustable='box')
ext = (X0, X1, Y0, Y1)
ax.imshow(dimg, extent=ext, origin='upper', interpolation='bilinear', zorder=1)
ax.plot(street_xy[:, 0], street_xy[:, 1], color=PAL['paper'], lw=0.22, alpha=0.9, solid_joinstyle='round', zorder=2)
ax.imshow(bimg, extent=ext, origin='upper', interpolation='antialiased', zorder=3)
ax.add_patch(Rectangle((X0, Y0), FX, FY, fc='none', ec=PAL['rule'], lw=0.8, zorder=4))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
HALO = [pe.withStroke(linewidth=3, foreground=PAL['bg'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# north arrow, scale bar (5 km) and the headline number, in the empty corners of the window
pg.annotate('', xy=(0.6, WIN_T - 0.12), xytext=(0.6, WIN_T - 0.62), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14, path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['bg']), pe.Normal()]))
T(0.6, WIN_T - 0.7, 'N', ha='center', va='top', fontsize=10, path_effects=HALO)
sb = 5000.0 / S_M
sx, sy = PW - 0.6 - sb, WIN_B + 0.4
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '5 km', fontsize=9.5, ha='center', va='bottom', path_effects=HALO)
BXN, BYN = 5.8, WIN_B + 1.15
T(BXN, BYN + 0.62, f"{within[100]:.0f}%", fontsize=54, fontweight='bold', color=PAL['ochre_text'])
T(BXN + 2.15, BYN + 0.86, "of Mogadishu's buildings stand within", fontsize=12, path_effects=HALO)
T(BXN + 2.15, BYN + 0.58, '100 m of a mapped main road', fontsize=12, path_effects=HALO)
T(BXN + 2.15, BYN + 0.28, f"{within[50]:.0f}% within 50 m", fontsize=10.5, color=PAL['muted'], path_effects=HALO)

# ---------------------------------------------------------------- title band, legend band and notes
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'T H E   R O A D   H U M   O F   M O G A D I S H U', ha='center', fontsize=25, fontweight='bold', zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'HOW FAR THE ROAD HUM MAY REACH  ·  AN ESTIMATE FROM DISTANCE TO A MAPPED MAIN ROAD, NOT MEASURED NOISE', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.58
for k in range(4):
    x0 = 0.63 + k * 2.28
    rect(x0, yL - 0.09, 0.3, 0.18, RAMP[k], z=13)
    T(x0 + 0.42, yL + 0.05, LABELS[k], fontsize=9.6, zorder=13)
    T(x0 + 0.42, yL - 0.17, f'{band_share[k]:.1f}% of buildings', fontsize=8.4, color=PAL['muted'], zorder=13)
x0 = 0.63 + 4 * 2.28
rect(x0, yL - 0.09, 0.3, 0.18, PAL['paper'], PAL['rule'], z=13)
T(x0 + 0.42, yL + 0.05, 'beyond 200 m', fontsize=9.6, zorder=13)
T(x0 + 0.42, yL - 0.17, f'{beyond_share:.1f}% of buildings', fontsize=8.4, color=PAL['muted'], zorder=13)
yL2 = yL - 0.52
rect(0.63, yL2 - 0.09, 0.3, 0.18, PAL['stone'], z=13, alpha=0.85)
T(1.05, yL2, 'buildings (darker = more in 100 m); pale lines are other mapped streets, which make no hum in this estimate. Beyond 200 m is not necessarily quiet.', fontsize=9.2, zorder=13)
notes = (
    "An estimate, not noise data: no noise survey or noise model of Mogadishu was found or used. Each band is a distance from a main road. A steady line of traffic is usually put at about 3 dB less sound each time the distance doubles "
    "(a textbook rule of thumb, not checked here), so the bands step down in loudness, but their decibel levels are not known.",
    f"Main roads: OpenStreetMap trunk, primary, secondary and tertiary roads and their links as tagged by mappers ({log['main_road_lines_in_frame_plus_2km']} lines in and just around the frame; export of 22 June 2026, ODbL, © OpenStreetMap contributors). "
    "Busy streets tagged residential or unclassified are not counted, so the dense centre is under-counted. Traffic volume, speed, walls, other sources (generators, markets, aircraft, the sea) and the time of day are not in it.",
    f"Buildings: Google Open Buildings-style footprints, {log['footprints_total']:,} in the file and {n_in:,} in the frame, each counted once at the centre of its bounding box. Shares are of the buildings in the frame. Bands are measured on a 5 m grid.",
    "Not checked: the OSM road classes against the ground, the 3 dB rule, the licence of the building file, and display on LinkedIn and Facebook.",
)
yy = 1.42
for txt_ in notes:
    for line in textwrap.wrap(txt_, 198):
        T(0.63, yy, line, fontsize=7.3, color=PAL['muted'], zorder=13); yy -= 0.14
    yy -= 0.045
assert yy > 0.03, yy
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
cum = [within[d] for d in (25, 50, 100, 200)]
with open(OUTPUT / 'Mogadishu_Road_Hum_Bands.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['band', 'band_area_km2', 'buildings', 'share_of_frame_buildings_pct', 'cumulative_share_pct'])
    for k in range(4):
        w.writerow([LABELS[k], f"{log['band_area_km2'][k]:.2f}", counts[k], f'{band_share[k]:.2f}', f'{cum[k]:.2f}'])
    w.writerow(['beyond 200 m', '', beyond, f'{beyond_share:.2f}', ''])
(OUTPUT / 'Mogadishu_Road_Hum_Key_numbers.json').write_text(json.dumps(dict(
    buildings_in_frame=n_in, buildings_in_file=log['footprints_total'], share_pct_within_m={str(k): round(v, 2) for k, v in within.items()}, buildings_by_band=dict(zip(LABELS, counts), beyond_200_m=beyond),
    band_area_km2=dict(zip(LABELS, log['band_area_km2'])), km_per_inch=round(S_M / 1000, 2), crs='EPSG:32638', grid_cell_m=CELL), indent=2), encoding='utf-8')
