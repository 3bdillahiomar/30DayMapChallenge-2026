"""#30DayMapChallenge 2026 | Day 7: 10-minute map | The Thames through London. Version 2: the same map, recoloured.

One layer: the main channel of the River Thames (OpenStreetMap) between where it first enters and last leaves the Greater London outline, drawn on that outline (GLA).
A dashed straight line between the two points shows how much longer the river is than the straight way across.

Reads data/ (made by prepare_data.py): thames_main_channel.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/London_Thames_Day07_10MinuteMap_v2.png and London_Thames_Key_numbers_v2.json; stops if the numbers differ from version 1.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).

Version 2 changes colours only: a light cream page with navy, ochre, teal and terracotta (picked from a friend's two sample maps; the same palette as Day 8 version 2). Data, method, layout and
text are those of version 1, so every number is the same; the script checks this against version 1's key-numbers file and does not rewrite it.
"""
import datetime, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'London_Thames_Day07_10MinuteMap_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '07', '10-MINUTE MAP'
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C (darker AE7200 for the big number), teal 1E788A, terracotta C05436, grey-brown 96907E.
# 'muted' is the sample's grey-brown made darker so small notes reach a contrast of 5:1 on the cream page.
PAL = dict(bg='#FBF8F1', band='#FBF8F1', ink='#182A36', muted='#6F6A5B', teal='#1E788A', rule='#D8CFBC', amber='#C68A0C', amber_text='#AE7200', land='#F0E9DF', edge='#96907E')
INK = PAL['ink']

z = np.load(DATA / 'thames_main_channel.npz')
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
path, i0, i1, ring = z['path_xy'], int(z['i0']), int(z['i1']), z['ring']
river = path[i0:i1 + 1]
tl = log['through_london']
_d = datetime.date.fromisoformat(log['osm_base_timestamp'][:10])
QUERIED = f"{_d.day} {_d.strftime('%B %Y')}"
assert abs(float(np.hypot(*np.diff(river, axis=0).T).sum()) / 1000 - tl['length_km']) < 0.01, 'the drawn river must have the logged length'
LEN, STR, RATIO = tl['length_km'], tl['straight_line_km'], tl['ratio']
print(f'Thames through London: {LEN} km; straight {STR} km; ratio {RATIO}')

# ---------------------------------------------------------------- frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.19
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
KM_IN = 6.3
x_m = (ring[:, 0].min() + ring[:, 0].max()) / 2
y_m = (ring[:, 1].min() + ring[:, 1].max()) / 2
MAP_TOP = WIN_T - 0.12
MAP_H_IN = (ring[:, 1].max() - ring[:, 1].min()) / 1000 / KM_IN + 0.5
cy_in = MAP_TOP - MAP_H_IN / 2
def to_in(x, y):
    return 6.0 + (x - x_m) / 1000 / KM_IN, cy_in + (y - y_m) / 1000 / KM_IN
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()               # everything is drawn in inches
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# ---- the outline and the river
ring_in = np.array([to_in(x, y) for x, y in ring])
pg.add_patch(Polygon(ring_in, closed=True, fc=PAL['land'], ec=PAL['edge'], lw=1.3, zorder=3, joinstyle='round'))
riv = np.array([to_in(x, y) for x, y in river])
for lw, al in ((11, 0.10), (6, 0.18)):                                          # a soft glow
    pg.plot(riv[:, 0], riv[:, 1], color=PAL['teal'], lw=lw, alpha=al, solid_capstyle='round', solid_joinstyle='round', zorder=4)
pg.plot(riv[:, 0], riv[:, 1], color=PAL['teal'], lw=2.3, solid_capstyle='round', solid_joinstyle='round', zorder=5)
a, b = riv[0], riv[-1]
pg.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=1.1, ls=(0, (4, 3)), alpha=0.85, zorder=6)
mid = (a + b) / 2
T(mid[0], mid[1] + 0.2, f'{STR:.0f} km in a straight line', fontsize=9.4, ha='center', path_effects=HALO, zorder=8)
for p, label, dx, ha in ((a, 'the river enters', -0.14, 'right'), (b, 'and leaves', 0.14, 'left')):
    pg.scatter([p[0]], [p[1]], s=46, c='#FFFFFF', edgecolor=INK, linewidths=1.6, zorder=8)
    T(p[0] + dx, p[1] + 0.02, label, fontsize=9.6, fontweight='bold', ha=ha, path_effects=HALO, zorder=8)
# scale bar (10 km) and north arrow
sx, sy = 11.7 - 10 / KM_IN, WIN_B + 5.9 - 3.4
sy = cy_in - MAP_H_IN / 2 + 0.25
sx = 11.45 - 10 / KM_IN
pg.plot([sx, sx + 10 / KM_IN], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=7)
for xx in (sx, sx + 10 / KM_IN):
    pg.plot([xx, xx], [sy - 0.05, sy + 0.05], color=INK, lw=1.2, zorder=7)
T(sx + 5 / KM_IN, sy + 0.1, '10 km', fontsize=9, ha='center', va='bottom', path_effects=HALO)
pg.annotate('', xy=(0.6, MAP_TOP - 0.1), xytext=(0.6, MAP_TOP - 0.6), zorder=7, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
T(0.6, MAP_TOP - 0.68, 'N', ha='center', va='top', fontsize=10, path_effects=HALO)

# ---- the number strip under the map
SY, SH = WIN_B + 0.22, MAP_TOP - MAP_H_IN - 0.15 - (WIN_B + 0.22)
assert SH > 1.3, SH
rect(0.3, SY, 11.4, SH, PAL['band'], PAL['rule'], z=8, alpha=0.97)
T(0.55, SY + SH / 2 + 0.1, f'{LEN:.0f} km', fontsize=58, fontweight='bold', color=PAL['amber_text'], zorder=9)
for k_, s_ in enumerate(('of Thames run through London,', 'from where the river enters the outline', 'to where it leaves')):
    T(5.0, SY + SH / 2 + 0.36 - 0.34 * k_, s_, fontsize=12.4, zorder=9)
T(5.0, SY + 0.28, f'In a straight line those two points are {STR:.0f} km apart: the river is {RATIO:.1f} times as long.', fontsize=10, color=PAL['muted'], zorder=9)

# ---- title band, legend and notes band
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH - 0.28, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH - 0.80, 'T H E   T H A M E S', ha='center', fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
T(PW / 2, PH - 1.22, 'The river alone, inside the London outline', ha='center', fontsize=14.5, color=PAL['muted'], zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'ONE LAYER  ·  THE MAIN CHANNEL OF THE RIVER THAMES  ·  BRITISH NATIONAL GRID', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.55
pg.add_patch(Polygon([[0.62, yL - 0.09], [0.98, yL - 0.09], [0.98, yL + 0.09], [0.62, yL + 0.09]], closed=True, fc=PAL['land'], ec=PAL['edge'], lw=1.2, zorder=13))
T(1.1, yL, 'Greater London outline', fontsize=9, zorder=13)
pg.plot([3.9, 4.3], [yL, yL], color=PAL['teal'], lw=2.6, solid_capstyle='round', zorder=13)
T(4.42, yL, 'River Thames, main channel', fontsize=9, zorder=13)
pg.plot([7.15, 7.55], [yL, yL], color=INK, lw=1.2, ls=(0, (4, 3)), zorder=13)
T(7.67, yL, 'straight line between entry and exit', fontsize=9, zorder=13)
notes = (
    f"River: OpenStreetMap contributors (ODbL 1.0), the ways named River Thames, queried {QUERIED}. Only the main channel is drawn; side channels around islands are not. The length is its centreline, from the first to the last point inside the outline.",
    "Outline: Greater London Authority boundary, made from Ordnance Survey Boundary-Line (October 2019); contains OS data © Crown copyright and database right. The file does not state its licence: check before reuse.",
    f"The outline follows the river closely: between entry and exit the river lies at most {tl['max_m_outside_the_polygon']} m outside it. The river is as drawn in OpenStreetMap, which generalises curves. A web search found one figure of about 42 miles (68 km), Hampton to Dartford Creek; this map's {LEN:.0f} km is about {100 * (LEN / 67.59 - 1):.0f}% higher. Not checked further: display on LinkedIn and Facebook.",
)
yy = 1.28
for s_ in notes:
    for line in textwrap.wrap(s_, 176):
        T(0.63, yy, line, fontsize=7.5, color=PAL['muted'], zorder=13); yy -= 0.15
    yy -= 0.05
assert yy > 0.08, yy
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)
key = dict(
    dpi=DPI, png=OUT.name, river_km=LEN, straight_km=STR, ratio=RATIO, osm_base_timestamp=log['osm_base_timestamp'], entry_lon_lat=log['entry_leave']['entry_lon_lat'], exit_lon_lat=log['entry_leave']['exit_lon_lat'],
    max_m_outside_polygon=tl['max_m_outside_the_polygon'], km_per_inch=KM_IN, crs='EPSG:27700')
key1 = json.loads((OUTPUT / 'London_Thames_Key_numbers.json').read_text(encoding='utf-8'))
assert {k: v for k, v in key.items() if k not in ('dpi', 'png')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 1'
print('key numbers identical to version 1')
(OUTPUT / 'London_Thames_Key_numbers_v2.json').write_text(json.dumps(dict(key, version=2, palette=PAL), indent=2), encoding='utf-8')
