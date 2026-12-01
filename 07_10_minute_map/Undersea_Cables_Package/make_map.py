"""#30DayMapChallenge 2026 | Day 7: 10-minute map | Undersea cables. Version 1.

The world's undersea cable systems and their landing points (TeleGeography's Submarine Cable Map data: NOT open data, non-commercial use only) on Natural Earth land (public domain), in the Equal Earth
projection. The 16 systems with a route point inside a small box at the southern end of the Red Sea (the "gate") are amber; a zoom shows the gate. No borders are drawn.

Reads data/ (made by prepare_data.py): cables.npz, landing.npz, land.npz, prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Undersea_Cables_Day07_10MinuteMap_v1.png and Undersea_Cables_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import PathPatch, Rectangle, Circle
from matplotlib.path import Path as MPath
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Undersea_Cables_Day07_10MinuteMap_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '07', '10-MINUTE MAP'
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F', amber='#F4B860', land='#2E3335', sea='#1B1E20')       # Day 3 v4 'neutral'

cz, lz, nz = np.load(DATA / 'cables.npz'), np.load(DATA / 'landing.npz'), np.load(DATA / 'land.npz')
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
xy, part_off, part_cable = cz['xy'], cz['part_off'], cz['part_cable']
cable_ids = [str(c) for c in cz['cable_ids']]
lxy = lz['xy']
NC, NL, NG = log['cable_systems'], log['landing_points'], len(log['gate_systems'])
assert NC == len(cable_ids) and NL == len(lxy) and NG == log['systems_with_a_route_point_inside_box']['gate']
gate_set = {cable_ids.index(g['id']) for g in log['gate_systems']}
GB = log['boxes_lon_lat']['gate']
print(f'{NC} cable systems, {NL} landing points; {NG} systems through the gate {GB}')

# ---------------------------------------------------------------- projections
A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
def equal_earth(lon, lat):
    lam, phi = np.radians(lon), np.radians(lat)
    th = np.arcsin(np.sqrt(3) / 2 * np.sin(phi)); t2 = th ** 2; t6 = t2 ** 3
    return 2 * np.sqrt(3) * lam * np.cos(th) / (3 * (9 * A4 * t6 * t2 + 7 * A3 * t6 + 3 * A2 * t2 + A1)), th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))

PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.19
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
LAT_S, LAT_N = -58.0, 84.0
ex0, _ = equal_earth(-180.0, 0.0); ex1, _ = equal_earth(180.0, 0.0)
_, ey0 = equal_earth(0.0, LAT_S); _, ey1 = equal_earth(0.0, LAT_N)
WP = (0.3, 6.80, 11.4, WIN_T - 0.08 - 6.80)                                    # the world panel: x, y, w, h in inches
S_W = min((WP[2] - 0.2) / (ex1 - ex0), (WP[3] - 0.2) / (ey1 - ey0))
def world(lon, lat):
    x, y = equal_earth(lon, lat)
    return WP[0] + WP[2] / 2 + np.asarray(x) * S_W, WP[1] + WP[3] / 2 + (np.asarray(y) - (ey0 + ey1) / 2) * S_W
ZP = (5.45, WIN_B + 0.22, 6.25, 3.55)                                          # the zoom panel
Z_LON, Z_LAT = (27.0, 71.0), (4.0, 26.4)
ZK = min((ZP[2] - 0.1) / ((Z_LON[1] - Z_LON[0]) * math.cos(math.radians(15.2))), (ZP[3] - 0.55) / (Z_LAT[1] - Z_LAT[0]))
ZCX, ZCY = ZP[0] + ZP[2] / 2, ZP[1] + (ZP[3] - 0.45) / 2
def zoom(lon, lat):
    return ZCX + (np.asarray(lon) - 49.0) * math.cos(math.radians(15.2)) * ZK, ZCY + (np.asarray(lat) - 15.2) * ZK

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()               # everything is drawn in inches
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', 'white'); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

def land_patch(fn, clip):
    verts = np.column_stack(fn(nz['xy'][:, 0], nz['xy'][:, 1])); off = nz['off']
    codes = np.full(len(verts), MPath.LINETO, dtype=np.uint8)
    codes[off[:-1]] = MPath.MOVETO; codes[off[1:] - 1] = MPath.CLOSEPOLY
    p = PathPatch(MPath(verts, codes), fc=PAL['land'], ec='none', lw=0, zorder=3)
    pg.add_patch(p); p.set_clip_path(clip)
def lines(fn, which, color, lw, alpha, clip, z):
    segs = []
    for k in which:
        a, b = part_off[k], part_off[k + 1]
        if b - a >= 2:
            segs.append(np.column_stack(fn(xy[a:b, 0], xy[a:b, 1])))
    lc = LineCollection(segs, colors=color, linewidths=lw, alpha=alpha, zorder=z, capstyle='round', joinstyle='round')
    pg.add_collection(lc); lc.set_clip_path(clip)

# ---- the world panel
rect(WP[0], WP[1], WP[2], WP[3], PAL['sea'], PAL['rule'], z=1)
clip_w = Rectangle((WP[0], WP[1]), WP[2], WP[3], transform=pg.transData)
land_patch(world, clip_w)
for lon in range(-150, 181, 30):                                              # a dotted graticule, no labels
    la = np.linspace(LAT_S, LAT_N, 60); x, y = world(np.full(60, lon), la)
    pg.plot(x, y, color='white', lw=0.5, ls=':', alpha=0.15, zorder=4)
for lat in range(-30, 81, 30):
    lo = np.linspace(-180, 180, 120); x, y = world(lo, np.full(120, lat))
    pg.plot(x, y, color='white', lw=0.5, ls=':', alpha=0.15, zorder=4)
part_is_gate = np.array([c in gate_set for c in part_cable])
others = [k for k in range(len(part_cable)) if not part_is_gate[k]]; gates = [k for k in range(len(part_cable)) if part_is_gate[k]]
lines(world, others, PAL['teal'], 0.55, 0.55, clip_w, 5)
lines(world, gates, PAL['amber'], 0.9, 0.85, clip_w, 6)
wx, wy = world(lxy[:, 0], lxy[:, 1])
pg.scatter(wx, wy, s=1.6, c='white', alpha=0.8, linewidths=0, zorder=7)
zx0, zy0 = zoom(Z_LON[0], Z_LAT[0]); zx1, zy1 = zoom(Z_LON[1], Z_LAT[1])
wa = world(np.array([Z_LON[0], Z_LON[1], Z_LON[1], Z_LON[0], Z_LON[0]]), np.array([Z_LAT[0], Z_LAT[0], Z_LAT[1], Z_LAT[1], Z_LAT[0]]))
pg.plot(wa[0], wa[1], color='white', lw=0.9, alpha=0.9, zorder=8)
gx_, gy_ = world(np.array([(GB[0] + GB[2]) / 2]), np.array([(GB[1] + GB[3]) / 2]))
T(float(wa[0][0]), float(wa[1][3]) + 0.1, 'zoom below', fontsize=8.6, fontweight='bold', va='bottom', path_effects=HALO)
T(WP[0] + 0.2, WP[1] + WP[3] - 0.2, 'THE WORLD\u2019S UNDERSEA CABLE SYSTEMS', fontsize=8.2, fontweight='bold', color=PAL['teal'])

# ---- the zoom panel
rect(ZP[0], ZP[1], ZP[2], ZP[3], PAL['sea'], PAL['rule'], z=1)
clip_z = Rectangle((ZP[0], ZP[1]), ZP[2], ZP[3] - 0.38, transform=pg.transData)
land_patch(zoom, clip_z)
lines(zoom, others, PAL['teal'], 1.1, 0.7, clip_z, 5)
lines(zoom, gates, PAL['amber'], 1.5, 0.95, clip_z, 6)
zxx, zyy = zoom(lxy[:, 0], lxy[:, 1])
m = (zxx > ZP[0]) & (zxx < ZP[0] + ZP[2]) & (zyy > ZP[1]) & (zyy < ZP[1] + ZP[3] - 0.38)
pg.scatter(zxx[m], zyy[m], s=8, c='white', edgecolors=PAL['band'], linewidths=0.3, zorder=7)
ga, gb = zoom(GB[0], GB[1]), zoom(GB[2], GB[3])
pg.add_patch(Rectangle((float(ga[0]), float(ga[1])), float(gb[0] - ga[0]), float(gb[1] - ga[1]), fc='none', ec='white', lw=1.3, ls=(0, (3, 2)), zorder=8))
T(float(ga[0]) - 0.1, (float(ga[1]) + float(gb[1])) / 2, f'the gate: {NG} systems', fontsize=9.4, fontweight='bold', ha='right', path_effects=HALO)
for name, lon, lat in (('Red Sea', 36.0, 21.0), ('Gulf of Aden', 48.0, 11.2), ('Arabian Sea', 60.5, 12.6)):
    x, y = zoom(lon, lat)
    T(float(x), float(y), name, fontsize=8.6, ha='center', style='italic', color=PAL['muted'], path_effects=HALO)
T(ZP[0] + 0.15, ZP[1] + ZP[3] - 0.19, 'ZOOM: THE RED SEA AND THE GULF OF ADEN', fontsize=8.2, fontweight='bold', color=PAL['teal'])
sbx, sby = ZP[0] + 0.2, ZP[1] + 0.22
km = 500.0
wd = km / 111.32 * math.cos(math.radians(15.2)) * ZK                                  # inches for 500 km along the parallel of 15 degrees
pg.plot([sbx, sbx + wd], [sby, sby], color='white', lw=2.0, solid_capstyle='butt', zorder=8)
for xx in (sbx, sbx + wd):
    pg.plot([xx, xx], [sby - 0.05, sby + 0.05], color='white', lw=1.1, zorder=8)
T(sbx + wd / 2, sby + 0.1, '500 km', fontsize=8.4, ha='center', va='bottom', path_effects=HALO)

# ---- the number panel
NP = (0.3, WIN_B + 0.22, 4.95, 3.55)
rect(*NP, PAL['band'], PAL['rule'], z=8, alpha=0.97)
T(NP[0] + 0.2, NP[1] + NP[3] - 0.78, f'{NC}', fontsize=54, fontweight='bold', color=PAL['amber'], zorder=9)
for k_, s_ in enumerate(textwrap.wrap(f'cable systems cross the seas, and come ashore at {NL:,} landing points', 27)):
    T(NP[0] + 2.35, NP[1] + NP[3] - 0.58 - 0.27 * k_, s_, fontsize=11.6, zorder=9)
pg.plot([NP[0] + 0.2, NP[0] + NP[2] - 0.2], [NP[1] + 1.78] * 2, color=PAL['rule'], lw=0.9, zorder=9)
T(NP[0] + 0.2, NP[1] + 1.13, f'{NG}', fontsize=44, fontweight='bold', color=PAL['amber'], zorder=9)
for k_, s_ in enumerate(textwrap.wrap(f'of them squeeze through one narrow gate, at the southern end of the Red Sea', 31)):
    T(NP[0] + 1.35, NP[1] + 1.4 - 0.25 * k_, s_, fontsize=11.0, zorder=9)
for k_, s_ in enumerate(textwrap.wrap('Amber lines on both maps. The gate is the dashed box in the zoom, 1.5 degrees wide.', 56)):
    T(NP[0] + 0.2, NP[1] + 0.46 - 0.19 * k_, s_, fontsize=8.6, color=PAL['muted'], zorder=9)

# ---- title band, legend and notes band
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH - 0.28, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH - 0.80, 'U N D E R S E A   C A B L E S', ha='center', fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
T(PW / 2, PH - 1.22, f'The internet under the sea, and one narrow gate that {NG} of its cable systems share', ha='center', fontsize=13.5, color=PAL['muted'], zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'CABLE SYSTEMS  ·  LANDING POINTS  ·  EQUAL EARTH PROJECTION  ·  NO BORDERS ARE DRAWN', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.52
pg.plot([0.62, 1.0], [yL, yL], color=PAL['teal'], lw=1.6, zorder=13); T(1.12, yL, 'a cable system', fontsize=9, zorder=13)
pg.plot([3.2, 3.58], [yL, yL], color=PAL['amber'], lw=1.8, zorder=13); T(3.7, yL, f'one of the {NG} through the gate', fontsize=9, zorder=13)
pg.scatter([6.55], [yL], s=14, c='white', zorder=13); T(6.72, yL, 'landing point', fontsize=9, zorder=13)
pg.add_patch(Rectangle((8.35, yL - 0.08), 0.38, 0.16, fc=PAL['land'], ec='none', zorder=13)); T(8.85, yL, 'land (Natural Earth)', fontsize=9, zorder=13)
notes = (
    f"Cables and landing points: TeleGeography, Submarine Cable Map (www.submarinecablemap.com), fetched 7 November 2026. This data is for non-commercial use only and is not open data; it is used here for a personal post. The licence text was not found in the files, so check its terms before any reuse. Routes are stylised and the data includes cables not yet in service.",
    "Land: Natural Earth (public domain), 1:50 million. The three sea names in the zoom are typed by hand. The gate counts a system if at least one point of its drawn route lies inside the box (42.5 to 44 E, 12 to 13.5 N); the routes are stylised, so read it as 'about 16'.",
    "Not checked: the cable list against the operators' own lists or another map, the data's licence terms, and display on LinkedIn and Facebook.",
)
yy = 1.5
for s_ in notes:
    for line in textwrap.wrap(s_, 176):
        T(0.63, yy, line, fontsize=7.5, color=PAL['muted'], zorder=13); yy -= 0.145
    yy -= 0.04
assert yy > 0.04, yy
pg.set_xlim(0, PW); pg.set_ylim(0, PH)
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)
(OUTPUT / 'Undersea_Cables_Key_numbers.json').write_text(json.dumps(dict(
    dpi=DPI, png=OUT.name, cable_systems=NC, landing_points=NL, gate_systems=NG, gate_box_lon_lat=GB, gate_system_names=[g['name'] for g in log['gate_systems']],
    systems_with_a_route_point_inside_box=log['systems_with_a_route_point_inside_box'], retrieved=log['retrieved']), indent=2, ensure_ascii=False), encoding='utf-8')
