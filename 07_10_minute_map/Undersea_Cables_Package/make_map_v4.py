"""#30DayMapChallenge 2026 | Day 7: 10-minute map | Undersea cables. Version 4: version 3, recoloured.

The world's undersea cable systems and landing points (TeleGeography's Submarine Cable Map data: NOT open data, non-commercial use only) on Natural Earth land (public domain), in the Equal Earth
projection, with two zooms: the Gulf of Aden (one landing point, Berbera, is labelled) and South-East Asia. Version 2 had a zoom on north-western Europe instead of the Gulf of Aden.
Earlier builds of this version carried a regional outline and a regional name; the user asked for both to be removed, so no region other than the two zoom names is named. No borders are drawn.

Reads data/ (made by prepare_data.py): cables.npz, landing.npz, land.npz, prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Undersea_Cables_Day07_10MinuteMap_v4.png and Undersea_Cables_Key_numbers_v4.json; stops if the numbers differ from version 3.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).

Version 4 changes colours only: a light cream page with navy, ochre, teal, terracotta and purple (picked from a friend's two sample maps; the same palette as Day 8 version 2). Data, method, layout and
text are those of version 3, so every number is the same; the script checks this against version 3's files and does not rewrite them.
"""
import json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Undersea_Cables_Day07_10MinuteMap_v4'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '07', '10-MINUTE MAP'
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C, teal 1E788A, terracotta C05436, purple 5A369C, stone C6C3B4, grey-brown 96907E, sea E2EAEC.
# 'muted' is the sample's grey-brown made darker, and 'amber_text' / 'amber_small' are the sample's ochre made darker, so text reaches a contrast of 4.5:1 or more on the cream page.
PAL = dict(bg='#FBF8F1', band='#FBF8F1', ink='#182A36', muted='#6F6A5B', teal='#1E788A', rule='#D8CFBC', amber='#C68A0C', land='#D6D0BE', sea='#E2EAEC')
INK = PAL['ink']

cz, lz, nz = np.load(DATA / 'cables.npz'), np.load(DATA / 'landing.npz'), np.load(DATA / 'land.npz')
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
xy, part_off, part_cable = cz['xy'], cz['part_off'], cz['part_cable']
lxy = lz['xy']
_berbera = [k for k, i in enumerate(str(i) for i in lz['ids']) if i.startswith('berbera')]
assert len(_berbera) == 1, 'the label below assumes exactly one landing point whose id starts with berbera'
BERBERA = lxy[_berbera[0]]
NC, NL = log['cable_systems'], log['landing_points']
assert NC == len(cz['cable_ids']) and NL == len(lxy)
print(f'{NC} cable systems, {NL} landing points')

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

TITLE_H = 0.38
ZW, ZH, ZGAP = (11.4 - 0.15) / 2, 3.55, 0.15
ZOOMS = [dict(name='Gulf of Aden', short='Gulf of Aden', lon_c=46.0, lat_c=10.5, lon_span=11.0, mark_berbera=True, panel=(0.3, WIN_B + 0.22, ZW, ZH)),
         dict(name='South-East Asia', short='South-East Asia', lon_c=110.0, lat_c=8.0, lon_span=34.0, panel=(0.3 + ZW + ZGAP, WIN_B + 0.22, ZW, ZH))]
for z_ in ZOOMS:                                                                # the window that exactly fills the panel at the chosen longitude span
    px, py, pw, ph = z_['panel']
    inner_w, inner_h = pw - 0.1, ph - TITLE_H
    z_['k'] = inner_w / (z_['lon_span'] * math.cos(math.radians(z_['lat_c'])))     # inches per degree of latitude
    z_['lat_span'] = inner_h / z_['k']
    z_['box'] = (z_['lon_c'] - z_['lon_span'] / 2, z_['lat_c'] - z_['lat_span'] / 2, z_['lon_c'] + z_['lon_span'] / 2, z_['lat_c'] + z_['lat_span'] / 2)
    z_['cx'], z_['cy'] = px + pw / 2, py + inner_h / 2
    z_['fn'] = (lambda z: (lambda lon, lat: (z['cx'] + (np.asarray(lon) - z['lon_c']) * math.cos(math.radians(z['lat_c'])) * z['k'], z['cy'] + (np.asarray(lat) - z['lat_c']) * z['k'])))(z_)
def counts_in(box):
    lo0, la0, lo1, la1 = box
    inside = (xy[:, 0] >= lo0) & (xy[:, 0] <= lo1) & (xy[:, 1] >= la0) & (xy[:, 1] <= la1)
    has = np.add.reduceat(inside.astype(int), part_off[:-1]) > 0
    n_sys = len(set(part_cable[has].tolist()))
    n_lp = int(((lxy[:, 0] >= lo0) & (lxy[:, 0] <= lo1) & (lxy[:, 1] >= la0) & (lxy[:, 1] <= la1)).sum())
    return n_sys, n_lp
for z_ in ZOOMS:
    z_['n_sys'], z_['n_lp'] = counts_in(z_['box'])
    print(f"{z_['name']}: window {[round(v, 1) for v in z_['box']]}; {z_['n_sys']} cable systems with a route point inside, {z_['n_lp']} landing points")

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()               # everything is drawn in inches
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))
def land_patch(fn, clip):
    verts = np.column_stack(fn(nz['xy'][:, 0], nz['xy'][:, 1])); off = nz['off']
    codes = np.full(len(verts), MPath.LINETO, dtype=np.uint8)
    codes[off[:-1]] = MPath.MOVETO; codes[off[1:] - 1] = MPath.CLOSEPOLY
    p = PathPatch(MPath(verts, codes), fc=PAL['land'], ec='none', lw=0, zorder=3)
    pg.add_patch(p); p.set_clip_path(clip)
def lines(fn, color, lw, alpha, clip, z):
    segs = [np.column_stack(fn(xy[a:b, 0], xy[a:b, 1])) for a, b in zip(part_off[:-1], part_off[1:]) if b - a >= 2]
    lc = LineCollection(segs, colors=color, linewidths=lw, alpha=alpha, zorder=z, capstyle='round', joinstyle='round')
    pg.add_collection(lc); lc.set_clip_path(clip)

# ---- the world panel
rect(WP[0], WP[1], WP[2], WP[3], PAL['sea'], PAL['rule'], z=1)
clip_w = Rectangle((WP[0], WP[1]), WP[2], WP[3], transform=pg.transData)
land_patch(world, clip_w)
for lon in range(-150, 181, 30):                                              # a dotted graticule, no labels
    la = np.linspace(LAT_S, LAT_N, 60); x, y = world(np.full(60, lon), la)
    pg.plot(x, y, color=INK, lw=0.5, ls=':', alpha=0.15, zorder=4)
for lat in range(-30, 81, 30):
    lo = np.linspace(-180, 180, 120); x, y = world(lo, np.full(120, lat))
    pg.plot(x, y, color=INK, lw=0.5, ls=':', alpha=0.15, zorder=4)
lines(world, PAL['teal'], 0.6, 0.6, clip_w, 5)
wx, wy = world(lxy[:, 0], lxy[:, 1])
pg.scatter(wx, wy, s=1.6, c=INK, alpha=0.8, linewidths=0, zorder=7)
for z_ in ZOOMS:                                                              # the two zoom windows on the world map
    lo0, la0, lo1, la1 = z_['box']
    bx = np.concatenate([np.linspace(lo0, lo1, 20), np.full(20, lo1), np.linspace(lo1, lo0, 20), np.full(20, lo0)])
    by = np.concatenate([np.full(20, la0), np.linspace(la0, la1, 20), np.full(20, la1), np.linspace(la1, la0, 20)])
    x, y = world(bx, by)
    pg.plot(x, y, color=INK, lw=0.9, alpha=0.95, zorder=8)
    T(float(np.min(x)), float(np.max(y)) + 0.08, z_['short'], fontsize=8.6, fontweight='bold', va='bottom', path_effects=HALO)
T(WP[0] + 0.2, WP[1] + WP[3] - 0.2, 'THE WORLD’S UNDERSEA CABLE SYSTEMS', fontsize=8.2, fontweight='bold', color=PAL['teal'])

# ---- the two zoom panels
for z_ in ZOOMS:
    px, py, pw, ph = z_['panel']; fn = z_['fn']
    rect(px, py, pw, ph, PAL['sea'], PAL['rule'], z=1)
    clip_z = Rectangle((px, py), pw, ph - TITLE_H, transform=pg.transData)
    land_patch(fn, clip_z)
    lines(fn, PAL['teal'], 1.1, 0.75, clip_z, 5)
    zx, zy = fn(lxy[:, 0], lxy[:, 1])
    m = (zx > px) & (zx < px + pw) & (zy > py) & (zy < py + ph - TITLE_H)
    pg.scatter(zx[m], zy[m], s=8, c=INK, edgecolors=PAL['band'], linewidths=0.3, zorder=7)
    if z_.get('mark_berbera'):
        bxo, byo = fn(BERBERA[0], BERBERA[1])
        pg.scatter([float(bxo)], [float(byo)], s=34, c=PAL['amber'], edgecolors=PAL['band'], linewidths=0.6, zorder=8)
        T(float(bxo) - 0.1, float(byo) + 0.1, 'Berbera', fontsize=9.2, fontweight='bold', ha='right', va='bottom', path_effects=HALO)
    T(px + 0.15, py + ph - 0.19, z_['name'].upper(), fontsize=8.2, fontweight='bold', color=PAL['teal'])
    T(px + pw - 0.15, py + ph - 0.19, (f"{z_['n_sys']} systems cross this window" if z_.get('mark_berbera') else f"{z_['n_sys']} systems \u00b7 {z_['n_lp']} landing points"), fontsize=8.2, ha='right', color=PAL['muted'])
    km = 500.0
    wd = km / 111.32 * math.cos(math.radians(z_['lat_c'])) * z_['k']
    sbx, sby = px + 0.2, py + 0.22
    pg.plot([sbx, sbx + wd], [sby, sby], color=INK, lw=2.0, solid_capstyle='butt', zorder=8)
    for xx in (sbx, sbx + wd):
        pg.plot([xx, xx], [sby - 0.05, sby + 0.05], color=INK, lw=1.1, zorder=8)
    T(sbx + wd / 2, sby + 0.1, '500 km', fontsize=8.4, ha='center', va='bottom', path_effects=HALO)

# ---- title band, legend and notes band
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH - 0.28, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH - 0.80, 'U N D E R S E A   C A B L E S', ha='center', fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
T(PW / 2, PH - 1.22, f'{NC} cable systems come ashore at {NL:,} landing points', ha='center', fontsize=14.5, color=PAL['muted'], zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, 'CABLE SYSTEMS  ·  LANDING POINTS  ·  EQUAL EARTH PROJECTION  ·  NO BORDERS ARE DRAWN', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.52
pg.plot([0.62, 1.0], [yL, yL], color=PAL['teal'], lw=1.6, zorder=13); T(1.12, yL, 'a cable system', fontsize=9, zorder=13)
pg.scatter([3.35], [yL], s=14, c=INK, zorder=13); T(3.52, yL, 'landing point', fontsize=9, zorder=13)
pg.add_patch(Rectangle((5.35, yL - 0.08), 0.38, 0.16, fc=PAL['land'], ec='none', zorder=13)); T(5.85, yL, 'land (Natural Earth)', fontsize=9, zorder=13)
pg.add_patch(Rectangle((8.45, yL - 0.08), 0.38, 0.16, fc='none', ec=INK, lw=0.9, zorder=13)); T(8.95, yL, 'area shown in a zoom', fontsize=9, zorder=13)
notes = (
    "Cables and landing points: TeleGeography, Submarine Cable Map (www.submarinecablemap.com), fetched 7 November 2026. This data is for non-commercial use only and is not open data; it is used here for a personal post. The licence text was not found in the files, so check its terms before any reuse. Routes are stylised and the data includes cables not yet in service.",
    "Land: Natural Earth (public domain), 1:50 million. A system is counted in a zoom if at least one point of its drawn route lies inside the window, so the counts are approximate. The two zoom names and the label 'Berbera' are typed by hand.",
    "Not checked: the cable list against the operators' lists or another map, the data's licence terms, and display on LinkedIn and Facebook.",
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
key = dict(
    dpi=DPI, png=OUT.name, cable_systems=NC, landing_points=NL, retrieved=log['retrieved'], labelled_landing_point='Berbera',
    zooms=[dict(name=z['name'], window_lon_lat=[round(v, 2) for v in z['box']], systems_with_a_route_point_inside=z['n_sys'], landing_points_inside=z['n_lp']) for z in ZOOMS])
key3 = json.loads((OUTPUT / 'Undersea_Cables_Key_numbers_v3.json').read_text(encoding='utf-8'))
assert {k: v for k, v in key.items() if k not in ('dpi', 'png')} == {k: v for k, v in key3.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 3'
print('key numbers identical to version 3')
(OUTPUT / 'Undersea_Cables_Key_numbers_v4.json').write_text(json.dumps(dict(key, version=4, palette=PAL), indent=2, ensure_ascii=False), encoding='utf-8')
