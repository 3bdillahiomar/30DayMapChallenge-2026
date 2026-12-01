"""#30DayMapChallenge 2026 | Day 10: Prompting only | Nine days, six places. Version 2.

A map of the places this series visited (Days 1 to 9), with a thumbnail of each day's map. No borders are drawn: the places sit on a bare graticule.
Numbered badges are the day numbers; a place that was used on several days carries several badges. Mogadishu lies off the map to the south and is shown in a small overview.
Version 1 (deleted at the user's request on 2026-11-07) also printed the sentence that asked for each map; version 2 does not.

Reads series.csv and data/ (made by prepare_data.py): thumbs/dayNN.png, places.json, prepare_log.json. No downloads. Needs numpy, Pillow and matplotlib.
Writes outputs/Series_Map_Day10_PromptingOnly_v2.png, Series_Map_Places_v2.csv and Series_Map_Key_numbers_v2.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Series_Map_Day10_PromptingOnly_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '10', 'PROMPTING ONLY'
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F', amber='#F4B860')       # Day 3 v4 'neutral'

# ---------------------------------------------------------------- data
with open(ROOT / 'series.csv', encoding='utf-8', newline='') as fh:
    rows = list(csv.DictReader(fh))
places = json.loads((DATA / 'places.json').read_text(encoding='utf-8'))
assert [int(r['day']) for r in rows] == list(range(1, 10))
for r in rows:
    r['day'] = int(r['day']); r['places'] = r['places'].split(';')
    assert all(p in places for p in r['places']), r
    assert 'omalia' not in r['map_title'], 'no country name may be drawn'
days_at = {}
for r in rows:
    for p in r['places']:
        days_at.setdefault(p, []).append(r['day'])
def haversine(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a['lat'], a['lon'], b['lat'], b['lon']))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))
mog_km = haversine(places['Hargeisa'], places['Mogadishu'])
N_PLACES = len(days_at)
WORD = {4: 'F O U R', 5: 'F I V E', 6: 'S I X', 7: 'S E V E N', 8: 'E I G H T'}
assert N_PLACES in WORD
print('places and days:', days_at, f'; Mogadishu is {mog_km:.0f} km from Hargeisa')

# ---------------------------------------------------------------- page
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.19
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()               # everything is drawn in inches
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
HALO_S = [pe.withStroke(linewidth=2.2, foreground=PAL['band'])]

def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', 'white'); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0, ls='-'):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha, ls=ls))

# ---- the map (no borders): equirectangular, true to scale along the parallel of 10 degrees north
MX, MY, MW = 0.3, 8.85, 11.4
MH = WIN_T - 0.08 - MY
KM_IN = 49.0
LON0, LAT0 = 45.28, 10.05
def to_in(lon, lat, lon0=LON0, lat0=LAT0, cx=MX + MW / 2, cy=MY + MH / 2, km_in=KM_IN):
    return (cx + (lon - lon0) * math.cos(math.radians(lat0)) * 111.32 / km_in, cy + (lat - lat0) * 110.57 / km_in)
rect(MX, MY, MW, MH, PAL['band'], PAL['rule'], z=1)
for lon in range(42, 49):                                                    # graticule every degree, dotted
    x, _ = to_in(lon, LAT0)
    if MX < x < MX + MW:
        pg.plot([x, x], [MY, MY + MH], color='white', lw=0.6, ls=':', alpha=0.22, zorder=2)
        T(x + 0.05, MY + 0.1, f'{lon}°E', fontsize=7.4, color=PAL['muted'], va='bottom')
for lat in (9, 10, 11):
    _, y = to_in(LON0, lat)
    if MY < y < MY + MH:
        pg.plot([MX, MX + MW], [y, y], color='white', lw=0.6, ls=':', alpha=0.22, zorder=2)
        T(MX + 0.07, y + 0.05, f'{lat}°N', fontsize=7.4, color=PAL['muted'], va='bottom')
hx, hy = to_in(places['Hargeisa']['lon'], places['Hargeisa']['lat'])
clip = Rectangle((MX, MY), MW, MH, transform=pg.transData)
for km in (100, 200, 300):                                                   # how far from Hargeisa the series looked
    c = Circle((hx, hy), km / KM_IN, fc='none', ec=PAL['teal'], lw=0.9, ls=(0, (2, 3)), alpha=0.45, zorder=2)
    pg.add_patch(c); c.set_clip_path(clip)
    a_ = math.radians(20)
    T(hx + km / KM_IN * math.cos(a_), hy + km / KM_IN * math.sin(a_), f'{km} km', fontsize=7.8, color=PAL['teal'], ha='center', path_effects=HALO_S)
ring_r = {1: 0.17, 2: 0.21, 3: 0.25, 4: 0.28, 5: 0.31}
ring_a0 = {1: 50, 2: 140, 3: 90, 4: 90, 5: 90}
LABEL = {'Hargeisa': 'right', 'Borama': 'below', 'Berbera': 'right', 'Burco': 'right', 'Ceerigaabo': 'below'}
BR = 0.118                                                                   # badge radius, inches
def badge(x, y, n, z=7, face=PAL['amber'], r=BR, fs=8.6):
    pg.add_patch(Circle((x, y), r, fc=face, ec=PAL['band'], lw=1.3, zorder=z))
    pg.text(x, y - 0.004, str(n), ha='center', va='center', fontsize=fs, fontweight='bold', color='#141414', zorder=z + 1)
for name, ds in days_at.items():
    if name == 'Mogadishu':
        continue
    px_, py_ = to_in(places[name]['lon'], places[name]['lat'])
    n = len(ds); R = ring_r[min(n, 5)]
    for k, d in enumerate(sorted(ds)):
        a = math.radians(ring_a0[min(n, 5)] - 360 / n * k)
        bx, by = px_ + R * math.cos(a), py_ + R * math.sin(a)
        pg.plot([px_, bx], [py_, by], color='white', lw=0.7, alpha=0.5, zorder=5)
        badge(bx, by, d)
    pg.add_patch(Circle((px_, py_), 0.04, fc='white', ec=PAL['band'], lw=1.0, zorder=6))
    if LABEL[name] == 'right':
        T(px_ + R + BR + 0.07, py_, name, fontsize=10.4, fontweight='bold', path_effects=HALO)
    else:
        T(px_, py_ - (0.24 if n == 1 else R + BR + 0.1), name, fontsize=10.4, fontweight='bold', ha='center', path_effects=HALO)
# Mogadishu: off the map to the south
mx_, _ = to_in(places['Mogadishu']['lon'], places['Mogadishu']['lat'])
pg.annotate('', xy=(mx_, MY + 0.05), xytext=(mx_, MY + 0.26), zorder=6, arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=13))
badge(mx_, MY + 0.40, days_at['Mogadishu'][0])
T(mx_ - 0.19, MY + 0.40, f"Mogadishu · {round(mog_km, -1):.0f} km south", fontsize=9.2, fontweight='bold', ha='right', path_effects=HALO)
# scale bar and north arrow
sx, sy = MX + 0.25, MY + 0.30
pg.plot([sx, sx + 100 / KM_IN], [sy, sy], color='white', lw=2.2, solid_capstyle='butt', zorder=6)
for xx in (sx, sx + 100 / KM_IN):
    pg.plot([xx, xx], [sy - 0.05, sy + 0.05], color='white', lw=1.2, zorder=6)
T(sx + 50 / KM_IN, sy + 0.1, '100 km', fontsize=8.6, ha='center', va='bottom', path_effects=HALO)
pg.annotate('', xy=(MX + 0.5, MY + MH - 0.15), xytext=(MX + 0.5, MY + MH - 0.62), zorder=6, arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=13))
T(MX + 0.5, MY + MH - 0.70, 'N', ha='center', va='top', fontsize=10, path_effects=HALO)
# overview inset: the whole span of the series
IW = 1.95; IX, IY = MX + MW - 0.15 - IW, MY + 0.12
rect(IX, IY, IW, IW, '#101214', PAL['rule'], z=3)
s_in = IW / 12.0                                                             # inches per degree in the overview
def ov(lon, lat):
    return IX + (lon - 40.0) * s_in * math.cos(math.radians(6.5)), IY + (lat - 0.3) * s_in
for lon in (40, 44, 48, 52):
    x, _ = ov(lon, 0)
    if IX <= x <= IX + IW:
        pg.plot([x, x], [IY, IY + IW], color='white', lw=0.5, ls=':', alpha=0.25, zorder=4)
for lat in (0, 4, 8, 12):
    _, y = ov(40, lat)
    if IY <= y <= IY + IW:
        pg.plot([IX, IX + IW], [y, y], color='white', lw=0.5, ls=':', alpha=0.25, zorder=4)
b0 = ov(LON0 - MW / 2 * KM_IN / (111.32 * math.cos(math.radians(LAT0))), LAT0 - MH / 2 * KM_IN / 110.57)
b1 = ov(LON0 + MW / 2 * KM_IN / (111.32 * math.cos(math.radians(LAT0))), LAT0 + MH / 2 * KM_IN / 110.57)
pg.add_patch(Rectangle(b0, b1[0] - b0[0], b1[1] - b0[1], fc='none', ec=PAL['teal'], lw=1.0, zorder=5))
for name, p in places.items():
    x, y = ov(p['lon'], p['lat'])
    pg.add_patch(Circle((x, y), 0.028, fc=PAL['amber'] if name == 'Mogadishu' else 'white', ec='none', zorder=6))
mxo, myo = ov(places['Mogadishu']['lon'], places['Mogadishu']['lat'])
T(mxo + 0.07, myo, 'Mogadishu', fontsize=7.4, path_effects=HALO_S)
T(IX, IY + IW + 0.1, 'OVERVIEW OF THE WHOLE SERIES', fontsize=7.0, fontweight='bold', color=PAL['teal'])
T((b0[0] + b1[0]) / 2, b0[1] - 0.07, 'this map', fontsize=7.0, color=PAL['teal'], ha='center', va='top')

# ---- ten cells in two rows of five: nine thumbnails and this map
TWID, THGT, GAPX, LBL = 2.0, 2.0 * 7 / 6, 0.35, 0.55
row_tops = [MY - 0.15, MY - 0.15 - THGT - LBL]
assert row_tops[1] - THGT - LBL >= WIN_B + 0.1, (row_tops, WIN_B)
def cell_label(x0, y_top, day, theme, title):
    yb = y_top - THGT
    badge(x0 + 0.115, yb - 0.17, day, z=6, r=0.105, fs=8.2)
    T(x0 + 0.29, yb - 0.17, theme.upper(), fontsize=8.2, fontweight='bold', color=PAL['teal'])
    lines = textwrap.wrap(title, 27)
    assert len(lines) == 1, f'the title of day {day} must fit on one line: {title}'
    T(x0, yb - 0.38, lines[0], fontsize=8.8, fontweight='bold')
for r in rows:
    k = r['day'] - 1; col, row = k % 5, k // 5
    x0 = 0.3 + col * (TWID + GAPX); y_top = row_tops[row]
    im = np.asarray(Image.open(DATA / 'thumbs' / f"day{r['day']:02d}.png").convert('RGB'))
    pg.imshow(im, extent=(x0, x0 + TWID, y_top - THGT, y_top), origin='upper', aspect='auto', zorder=4, interpolation='antialiased')
    pg.add_patch(Rectangle((x0, y_top - THGT), TWID, THGT, fc='none', ec=PAL['rule'], lw=0.8, zorder=5))
    cell_label(x0, y_top, r['day'], r['theme'], r['map_title'])
x0 = 0.3 + 4 * (TWID + GAPX); y_top = row_tops[1]                          # the tenth cell: this map
rect(x0, y_top - THGT, TWID, THGT, 'none', PAL['muted'], lw=1.0, z=4, ls=(0, (3, 3)))
T(x0 + TWID / 2, y_top - THGT / 2, 'this map', fontsize=10.5, ha='center', color=PAL['muted'])
cell_label(x0, y_top, 10, 'Prompting only', 'Nine days, ' + WORD[N_PLACES].replace(' ', '').lower() + ' places')
pg.set_xlim(0, PW); pg.set_ylim(0, PH)

# ---- title band, legend and notes band
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH - 0.28, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH - 0.80, f'N I N E   D A Y S ,   {WORD[N_PLACES]}   P L A C E S', ha='center', fontsize=28, fontweight='bold', color=PAL['ink'], zorder=13)
T(PW / 2, PH - 1.22, 'Every map in this series was made only by describing it in words. Here is where each one went.', ha='center', fontsize=14.0, color=PAL['muted'], zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'EACH BADGE IS A DAY  ·  EACH PLACE IS WHERE THAT MAP LOOKED  ·  NO BORDERS ARE DRAWN', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.52
badge(0.72, yL, 7, z=13, r=0.105, fs=7.6)
T(0.92, yL, 'the day number (a place used on several days has several badges)', fontsize=8.8, zorder=13)
pg.add_patch(Circle((6.62, yL), 0.04, fc='white', ec=PAL['band'], lw=1.0, zorder=13))
T(6.78, yL, 'the place itself (the centre of its urban-centre polygon)', fontsize=8.8, zorder=13)
pg.add_patch(Circle((0.72, yL - 0.36), 0.09, fc='none', ec=PAL['teal'], lw=0.9, ls=(0, (2, 3)), zorder=13))
T(0.92, yL - 0.36, 'dotted rings: 100, 200 and 300 km from Hargeisa', fontsize=8.8, zorder=13)
notes = (
    "Prompting only: each map in this series was made by describing it in plain sentences to an AI assistant; no map was drawn by hand.",
    f"Places sit at the centre of their GHSL urban-centre polygon (2025 layer), so positions are approximate. Mogadishu is {round(mog_km, -1):.0f} km south of Hargeisa, off the main map, and appears in the overview.",
    "Thumbnails are the final LinkedIn versions of 7 November 2026. Where a day has several maps, one is shown (chosen in series.csv).",
    "Not checked: display on LinkedIn and Facebook.",
)
yy = 1.46
for s_ in notes:
    for line in textwrap.wrap(s_, 176):
        T(0.63, yy, line, fontsize=7.5, color=PAL['muted'], zorder=13); yy -= 0.15
    yy -= 0.05
assert yy > 0.08, yy
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Series_Map_Places_v2.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['place', 'lon', 'lat', 'days', 'ghsl_polygon_name'])
    for name, p in sorted(places.items()):
        w.writerow([name, f"{p['lon']:.5f}", f"{p['lat']:.5f}", ' '.join(map(str, sorted(days_at[name]))), p['ghsl_name']])
(OUTPUT / 'Series_Map_Key_numbers_v2.json').write_text(json.dumps(dict(
    dpi=DPI, png=OUT.name, days=[dict(day=r['day'], theme=r['theme'], title=r['map_title'], places=r['places'], image=r['image_path_from_project_root']) for r in rows],
    days_at={k: sorted(v) for k, v in days_at.items()}, places=N_PLACES, mogadishu_km_from_hargeisa=round(mog_km, 1), km_per_inch=KM_IN, main_map_centre_lon_lat=[LON0, LAT0]),
    indent=2, ensure_ascii=False), encoding='utf-8')
