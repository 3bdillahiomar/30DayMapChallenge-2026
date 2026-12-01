"""#30DayMapChallenge 2026 | Day 7: 10-minute map | Where cycle hire stops (London). Version 2: the same map, recoloured.

The docking stations of London's public cycle hire scheme (OpenStreetMap) as dots on the Greater London outline (GLA). The teal area is everywhere within a 10-minute walk (800 m, straight line)
of a docking station; a dashed ring around the middle of the scheme (the median position of the stations) holds every station.

Reads data/ (made by prepare_data.py): docks.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/London_Cycle_Hire_Day07_10MinuteMap_v2.png and London_Cycle_Hire_Key_numbers_v2.json; stops if the numbers differ from version 1.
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
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'London_Cycle_Hire_Day07_10MinuteMap_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '07', '10-MINUTE MAP'
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C (darker AE7200 for the big number), teal 1E788A, terracotta C05436, grey-brown 96907E.
# 'muted' is the sample's grey-brown made darker so small notes reach a contrast of 5:1 on the cream page.
PAL = dict(bg='#FBF8F1', band='#FBF8F1', ink='#182A36', muted='#6F6A5B', teal='#1E788A', rule='#D8CFBC', amber='#C68A0C', amber_text='#AE7200', land='#F0E9DF', edge='#96907E')
INK = PAL['ink']

z = np.load(DATA / 'docks.npz')
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
docks, ring, centre, cover = z['dock_xy'], z['ring'], z['centre'], z['cover']
gx0, gy0, cell = float(z['grid_x0']), float(z['grid_y0']), float(z['cell'])
N = len(docks)
assert N == log['docking_stations'] - log['outside_the_outline'] and log['walk_m'] == 800.0
SHARE = log['share_of_outline_area_within_m']['800']
RMAX = log['radius_from_centre_km']['max']; R90 = log['radius_from_centre_km']['p90']
FAR = log['outline_farthest_vertex_from_centre_km']
assert abs(float(np.hypot(*(docks - centre).T).max()) / 1000 - RMAX) < 0.01
_d = datetime.date.fromisoformat(log['osm_base_timestamp'][:10])
QUERIED = f"{_d.day} {_d.strftime('%B %Y')}"
print(f'{N} docking stations; {SHARE}% of the outline within 800 m; all within {RMAX} km of the middle; the outline reaches {FAR} km')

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
    return 6.0 + (np.asarray(x) - x_m) / 1000 / KM_IN, cy_in + (np.asarray(y) - y_m) / 1000 / KM_IN
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()               # everything is drawn in inches
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# ---- outline, 10-minute reach, docks, ring
ring_in = np.column_stack(to_in(ring[:, 0], ring[:, 1]))
pg.add_patch(Polygon(ring_in, closed=True, fc=PAL['land'], ec=PAL['edge'], lw=1.3, zorder=3, joinstyle='round'))
ny, nx = cover.shape
rgba = np.zeros((ny, nx, 4)); rgba[..., :3] = [int(PAL['teal'][i:i + 2], 16) / 255 for i in (1, 3, 5)]; rgba[..., 3] = cover * 0.40
xa, ya = to_in(gx0, gy0); xb, yb = to_in(gx0 + nx * cell, gy0 + ny * cell)
pg.imshow(rgba, extent=(float(xa), float(xb), float(ya), float(yb)), origin='lower', interpolation='bilinear', aspect='auto', zorder=4)
cx_, cy_ = to_in(centre[0], centre[1])
pg.add_patch(Circle((float(cx_), float(cy_)), RMAX / KM_IN, fc='none', ec=INK, lw=1.1, ls=(0, (4, 3)), alpha=0.9, zorder=6))
dx, dy = to_in(docks[:, 0], docks[:, 1])
pg.scatter(dx, dy, s=7.5, c=PAL['amber'], edgecolors=PAL['band'], linewidths=0.35, zorder=7)
a_ = math.radians(-58)
T(float(cx_) + (RMAX / KM_IN + 0.12) * math.cos(a_), float(cy_) + (RMAX / KM_IN + 0.12) * math.sin(a_), f'every dock is inside this ring\n{RMAX:.1f} km from the middle', fontsize=9.2, fontweight='bold', va='top', path_effects=HALO, zorder=8)
# scale bar and north arrow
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
T(0.55, SY + SH / 2 + 0.1, f'{SHARE:.0f}%', fontsize=58, fontweight='bold', color=PAL['amber_text'], zorder=9)
for k_, s_ in enumerate(('of Greater London is within a 10-minute walk', '(800 m) of a cycle hire docking station')):
    T(3.15, SY + SH / 2 + 0.34 - 0.34 * k_, s_, fontsize=12.4, zorder=9)
for k_, s_ in enumerate(textwrap.wrap(f'{N} docking stations in all. None lies more than {RMAX:.1f} km from the middle of the scheme, while the London outline reaches {FAR:.0f} km from it.', 78)):
    T(3.15, SY + 0.46 - 0.2 * k_, s_, fontsize=10, color=PAL['muted'], zorder=9)

# ---- title band, legend and notes band
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH - 0.28, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH - 0.80, 'W H E R E   C Y C L E   H I R E   S T O P S', ha='center', fontsize=28, fontweight='bold', color=PAL['ink'], zorder=13)
T(PW / 2, PH - 1.22, f"{N} docking stations inside the Greater London outline", ha='center', fontsize=14.5, color=PAL['muted'], zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'ONE KIND OF POINT  ·  LONDON’S PUBLIC CYCLE HIRE  ·  BRITISH NATIONAL GRID', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.55
pg.add_patch(Polygon([[0.62, yL - 0.09], [0.98, yL - 0.09], [0.98, yL + 0.09], [0.62, yL + 0.09]], closed=True, fc=PAL['land'], ec=PAL['edge'], lw=1.2, zorder=13))
T(1.1, yL, 'Greater London outline', fontsize=9, zorder=13)
pg.scatter([3.55], [yL], s=22, c=PAL['amber'], edgecolors=PAL['band'], linewidths=0.4, zorder=13)
T(3.72, yL, 'docking station', fontsize=9, zorder=13)
pg.add_patch(Polygon([[5.35, yL - 0.09], [5.71, yL - 0.09], [5.71, yL + 0.09], [5.35, yL + 0.09]], closed=True, fc=PAL['teal'], ec='none', alpha=0.45, zorder=13))
T(5.83, yL, 'within a 10-minute walk (800 m)', fontsize=9, zorder=13)
pg.plot([8.55, 8.95], [yL, yL], color=INK, lw=1.2, ls=(0, (4, 3)), zorder=13)
T(9.07, yL, 'ring holding every station', fontsize=9, zorder=13)
cap = log['capacity_tag']
notes = (
    f"Docking stations: OpenStreetMap contributors (ODbL 1.0), the points tagged network=tfl_cycle_hire ({log['as_nodes']} points and {log['as_ways_placed_at_their_centre']} areas placed at their centre), queried {QUERIED}. Other hire schemes (Beryl, Brompton, Lime) are not shown. The middle of the scheme is the median position of the stations.",
    f"The walk is 800 m in a straight line (80 m a minute); streets, the river and barriers are ignored. The share is of the outline's area ({log['outline_area_km2_on_the_grid']:,.0f} km2 on a 100 m grid), parks, water and industrial land included.",
    "Outline: Greater London Authority boundary, made from Ordnance Survey Boundary-Line (October 2019); contains OS data © Crown copyright and database right. The file does not state its licence: check before reuse.",
    f"Not checked: the station count against the operator's own list (two points tagged TfL or Transport for London under other network values were left out), and display on LinkedIn and Facebook.",
)
yy = 1.5
for s_ in notes:
    for line in textwrap.wrap(s_, 176):
        T(0.63, yy, line, fontsize=7.5, color=PAL['muted'], zorder=13); yy -= 0.145
    yy -= 0.04
assert yy > 0.04, yy
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)
key = dict(
    dpi=DPI, png=OUT.name, docking_stations=N, share_of_area_within_800m_pct=SHARE, share_of_area_within_m_pct=log['share_of_outline_area_within_m'], max_radius_km=RMAX, p90_radius_km=R90,
    outline_reaches_km=FAR, osm_base_timestamp=log['osm_base_timestamp'], km_per_inch=KM_IN, crs='EPSG:27700')
key1 = json.loads((OUTPUT / 'London_Cycle_Hire_Key_numbers.json').read_text(encoding='utf-8'))
assert {k: v for k, v in key.items() if k not in ('dpi', 'png')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 1'
print('key numbers identical to version 1')
(OUTPUT / 'London_Cycle_Hire_Key_numbers_v2.json').write_text(json.dumps(dict(key, version=2, palette=PAL), indent=2), encoding='utf-8')
