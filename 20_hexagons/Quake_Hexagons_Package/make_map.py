"""#30DayMapChallenge 2026 | Day 20: Hexagons | Earthquakes in the Horn of Africa and Arabia, 1973 to 2025. Version 1.

Every earthquake of magnitude 4.5 or more in the USGS catalogue, 1973 to 2025, is put in the regular hexagon (6,495 km2, a side of 50 km, laid on a Lambert azimuthal equal-area projection so that all cells have the
same area) that contains its centre; the colour of a hexagon is the number of earthquakes in it. A hexagon with no earthquake is left blank. Rings mark the earthquakes of magnitude 6.5 or more inside the frame, with
magnitude and year. Nothing is smoothed, modelled or estimated: it is a count of recorded earthquakes. More earthquakes are recorded in recent decades because instruments improved, so the map shows where earthquakes
were recorded, not how hazardous a place is.
The frame is the box 28 to 62 E, 5 S to 24 N (the frame of Day 19); the earthquakes were asked for in a larger box so that every hexagon that touches the frame is counted in full.
Reads data/ (made by the earlier scripts): base.npz, events.csv, events_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Quake_Hexagons_Day20_Hexagons_v1.png, Quake_Hexagons_Cells.csv and Quake_Hexagons_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, collections, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Circle, Polygon, RegularPolygon
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Quake_Hexagons_Day20_Hexagons_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
LAND, BORDER = '#E3DAC6', '#B7AD97'
INK = PAL['ink']
CLASSES = [(1, 1, '#F2DDB0'), (2, 3, '#E8C06F'), (4, 7, '#DB9C3F'), (8, 15, '#CB7A34'), (16, 31, '#BC5436'), (32, 63, '#8A3A36'), (64, 10 ** 6, '#43232D')]       # number of earthquakes in a hexagon: from, to, colour
cls = lambda n: next(i for i, (a, b, _) in enumerate(CLASSES) if a <= n <= b)
label_of = lambda a, b: f'{a}' if a == b else f'{a} to {b}' if b < 10 ** 6 else f'{a} or more'
BIG = 6.5                                                                                              # earthquakes of at least this magnitude get a ring

z = np.load(DATA / 'base.npz'); frame = z['frame_xy'].astype(float)
hxy, hll, hn, hmax = z['hex_xy'].astype(float), z['hex_lonlat'].astype(float), z['hex_n'], z['hex_max_mag']
hy0, hy1 = z['hex_first_year'], z['hex_last_year']; exy, emag, eyr = z['event_xy'].astype(float), z['event_mag'], z['event_year']
elog = json.loads((DATA / 'events_log.json').read_text(encoding='utf-8')); glog = json.loads((DATA / 'geometry_log.json').read_text(encoding='utf-8'))
ev = list(csv.DictReader(open(DATA / 'events.csv', newline='', encoding='utf-8')))
SIDE = glog['hexagons']['side_km'] * 1000.0; AREA_KM2 = 1.5 * math.sqrt(3) * glog['hexagons']['side_km'] ** 2
assert len(exy) == len(ev) == elog['events'] == int(hn.sum()), (len(exy), len(ev), elog['events'], int(hn.sum()))

# ---------------------------------------------------------------- page: title band, the map window, the legend and source band (the layout of Day 19)
PW, PH = 12.0, 14.0
TOP_H, BOT = 1.45, 2.7
WIN_T = PH - TOP_H; WIN_H = WIN_T - BOT
S_KM = 345.0                                                                                          # kilometres a page inch stands for
CX, CY = (frame[:, 0].min() + frame[:, 0].max()) / 2, (frame[:, 1].min() + frame[:, 1].max()) / 2
XL, YL = (CX - PW / 2 * S_KM * 1000, CX + PW / 2 * S_KM * 1000), (CY - WIN_H / 2 * S_KM * 1000, CY + WIN_H / 2 * S_KM * 1000)
assert frame[:, 0].min() > XL[0] + 0.3 * S_KM * 1000 and frame[:, 0].max() < XL[1] - 0.3 * S_KM * 1000 and frame[:, 1].min() > YL[0] and frame[:, 1].max() < YL[1], 'the frame does not fit the window'
to_pg = lambda x, y: (PW / 2 + (x - CX) / 1000.0 / S_KM, BOT + WIN_H / 2 + (y - CY) / 1000.0 / S_KM)
seg = lambda a, off, keep=None: [a[off[i]:off[i + 1]] for i in range(len(off) - 1) if keep is None or keep[i]]
land_rings = seg(z['land_xy'], z['land_off']); bc = z['border_class']

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([0, BOT / PH, 1, WIN_H / PH]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box')
panel = Polygon(frame, closed=True, fc=PAL['bg'], ec='none', zorder=1); ax.add_patch(panel)
def clipped(c):
    c.set_clip_path(panel); ax.add_collection(c)
clipped(PolyCollection(land_rings, facecolors=LAND, edgecolors='none', zorder=2))
clipped(PolyCollection(seg(z['lake_xy'], z['lake_off']), facecolors=PAL['bg'], edgecolors='none', zorder=3))
clipped(LineCollection(seg(z['border_xy'], z['border_off'], bc == 0), colors=BORDER, linewidths=0.4, zorder=4))
clipped(LineCollection(seg(z['border_xy'], z['border_off'], bc > 0), colors=BORDER, linewidths=0.45, linestyles=[(0, (3.0, 2.2))], zorder=4))
clipped(LineCollection(seg(z['coast_xy'], z['coast_off']), colors=INK, linewidths=0.4, capstyle='round', joinstyle='round', zorder=5))

# ---------------------------------------------------------------- the hexagons: only those with at least one earthquake; colour = the number of earthquakes
corner = lambda cx, cy: [(cx + SIDE * math.cos(math.radians(60 * k)), cy + SIDE * math.sin(math.radians(60 * k))) for k in range(6)]
polys = [corner(*c) for c in hxy]
a0 = np.array(polys[0]); area0 = 0.5 * abs(np.dot(a0[:, 0], np.roll(a0[:, 1], -1)) - np.dot(a0[:, 1], np.roll(a0[:, 0], -1))) / 1e6
assert abs(area0 - AREA_KM2) < 0.01, (area0, AREA_KM2)                                                    # every cell has the area the legend states
grid_q, grid_r = np.meshgrid(np.arange(int(z['hex_q'].min()) - 3, int(z['hex_q'].max()) + 4), np.arange(int(z['hex_r'].min()) - 3, int(z['hex_r'].max()) + 4))
grid = [corner(SIDE * 1.5 * q, SIDE * math.sqrt(3) * (r + q / 2.0)) for q, r in zip(grid_q.ravel(), grid_r.ravel())]
grid = [g for g in grid if MPath(frame).contains_points(np.array(g)).any()]
clipped(LineCollection([g + [g[0]] for g in grid], colors=PAL['rule'], linewidths=0.3, zorder=3.5))
hc = PolyCollection(polys, facecolors=[CLASSES[cls(int(n))][2] for n in hn], edgecolors=PAL['band'], linewidths=0.35, zorder=6, alpha=0.96); hc.set_clip_path(panel); ax.add_collection(hc)
ax.add_patch(Polygon(frame, closed=True, fc='none', ec=PAL['muted'], lw=0.9, zorder=9))
fp = MPath(frame)
big = [i for i in range(len(exy)) if emag[i] >= BIG and fp.contains_point(exy[i])]
ax.scatter(exy[big, 0], exy[big, 1], s=(0.15 * 72) ** 2, facecolors='none', edgecolors=INK, linewidths=1.1, zorder=10)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
halo = [pe.withStroke(linewidth=2.4, foreground=PAL['band'], alpha=0.85)]

# ---------------------------------------------------------------- names: seas, Socotra, places (Hargeisa marked), and the big earthquakes
labels = []
SEA = {'Red Sea': ('RED SEA', -42), 'Gulf of Aden': ('GULF OF ADEN', 8), 'Arabian Sea': ('ARABIAN SEA', 0), 'INDIAN OCEAN': ('INDIAN OCEAN', 0)}
for name, xy in zip(z['sea_names'], z['sea_xy']):
    txt, rot = SEA[str(name)]; x, y = to_pg(*xy)
    labels.append(T(x, y, ' '.join(txt), ha='center', fontsize=8.6, fontstyle='italic', color=PAL['teal'], rotation=rot, rotation_mode='anchor', alpha=0.95, path_effects=[pe.withStroke(linewidth=3.2, foreground=PAL['band'], alpha=0.9)]))
PLACE = {'Hargeisa': (-0.10, 0.16, 'right', True), 'Addis Ababa': (-0.09, -0.15, 'right', False), 'Mogadishu': (0.10, -0.02, 'left', False), 'Nairobi': (-0.09, -0.14, 'right', False),
         'Khartoum': (0.10, 0.10, 'left', False), 'Sanaa': (0.09, 0.14, 'left', False), 'Salalah': (0.10, -0.12, 'left', False), 'Juba': (-0.10, -0.14, 'right', False)}
for name, xy in zip(z['place_names'], z['place_xy']):
    name = str(name); dx, dy, ha, bold = PLACE[name]; x, y = to_pg(*xy)
    if bold:
        pg.add_patch(Circle((x, y), 0.075, fc='none', ec=INK, lw=1.0, zorder=11)); pg.add_patch(Circle((x, y), 0.018, fc=INK, ec='none', zorder=11))
    else:
        pg.add_patch(Circle((x, y), 0.02, fc=INK, ec='none', zorder=11))
    labels.append(T(x + dx, y + dy, name, ha=ha, fontsize=8.4 if bold else 7.4, fontweight='bold' if bold else 'normal', path_effects=halo))
# the big earthquakes: one label a site (magnitude, year); the four of 1990 near Juba share one
SITE = lambda i: ('juba' if (emag[i] and abs(float(ev[i]['latitude']) - 5.3) < 0.8 and abs(float(ev[i]['longitude']) - 31.9) < 0.8) else f"{ev[i]['time'][:4]}-{ev[i]['mag']}")
sites = collections.OrderedDict()
for i in big: sites.setdefault(SITE(i), []).append(i)
OFFS = {'juba': (0.26, 0.05, 'left'), '1977-6.6': (-0.14, 0.12, 'right'), '1989-6.5': (-0.14, 0.12, 'right'), '2006-6.6': (0.12, 0.16, 'left'), '1983-6.7': (0.14, 0.10, 'left'),
        '1995-6.5': (0.14, 0.10, 'left'), '1986-6.5': (0.14, -0.10, 'left')}
for k, ids in sites.items():
    i0 = ids[0]; x, y = to_pg(*exy[i0]); dx, dy, ha = OFFS[k]
    txt = 'M' + ', '.join(f"{float(ev[i]['mag'])}" for i in sorted(ids, key=lambda i: -float(ev[i]['mag']))) + f", {ev[ids[0]]['time'][:4]}" if k == 'juba' else f"M{ev[i0]['mag']}, {ev[i0]['time'][:4]}"
    labels.append(T(x + dx, y + dy, txt, ha=ha, fontsize=7.2, fontweight='bold', path_effects=halo))

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 20  ·  HEXAGONS', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
title = ' '.join('EARTHQUAKES IN THE HORN OF AFRICA AND ARABIA, 1973 TO 2025')
t_title = T(PW / 2, PH - 0.86, title, ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, f'Each hexagon covers {AREA_KM2:,.0f} km². Its colour is the number of earthquakes of magnitude 4.5 or more that had their centre inside it.', ha='center', fontsize=10.2, color=PAL['muted'])

# ---------------------------------------------------------------- legend, scale bar and sources (bottom band)
T(0.63, BOT - 0.45, 'Earthquakes in a hexagon', fontsize=9.2, fontweight='bold')
x0 = 3.05; W = 0.72
for j, (a, b, col) in enumerate(CLASSES):
    cx = x0 + j * W
    pg.add_patch(RegularPolygon((cx, BOT - 0.45), 6, radius=0.17, orientation=0, fc=col, ec=PAL['band'], lw=0.5, zorder=11))
    T(cx, BOT - 0.74, label_of(a, b), ha='center', fontsize=8.0, color=INK)
pg.add_patch(Circle((x0 + 7 * W + 0.2, BOT - 0.45), 0.075, fc='none', ec=INK, lw=1.1, zorder=11))
T(x0 + 7 * W + 0.38, BOT - 0.45, f'magnitude {BIG:g} or more', fontsize=8.6)
T(x0 + 7 * W + 0.38, BOT - 0.66, '(magnitude, year)', fontsize=7.8, color=PAL['muted'])
T(0.63, BOT - 1.06, 'A hexagon with no earthquake is left blank, with a faint outline.', fontsize=8.0, color=PAL['muted'])
SCALE_KM = 500.0; SB = SCALE_KM / S_KM; SCX, SCY = PW - 0.65 - SB, BOT - 1.14
pg.plot([SCX, SCX + SB], [SCY, SCY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SCX, SCX + SB): pg.plot([xx, xx], [SCY - 0.06, SCY + 0.06], color=INK, lw=1.1, zorder=11)
T(SCX + SB / 2, SCY + 0.17, f'{SCALE_KM:,.0f} km', fontsize=8.6, ha='center')
fetched = elog['fetched_last'][:10]
SOURCES = (('Earthquakes', f"USGS Earthquake Hazards Program, ComCat catalogue, fetched {fetched[8:].lstrip('0')} November {fetched[:4]}: earthquakes of magnitude 4.5 and above, 1973 to 2025, drawn at their centres. Hexagons on the edge of the frame also count "
                           f"earthquakes just outside it. More earthquakes are recorded in recent decades because instruments improved, so the colours show where earthquakes were recorded, not how hazardous a place is."),
           ('Base', 'Coast, borders, lakes, places and seas: Natural Earth 1:10m.'))
T(0.63, BOT - 1.42, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = BOT - 1.65
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last
fig.canvas.draw(); rnd = fig.canvas.get_renderer()

# the legend texts must not overlap one another and must stay inside the page margins
leg = [t for t in pg.texts if BOT - 1.25 < t.get_position()[1] < BOT - 0.3]; lb = [(t.get_text(), t.get_window_extent(rnd)) for t in leg]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > 0.4 and lb[i][1].x1 / DPI < PW - 0.4, ('legend text outside the page margins', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('legend texts overlap', lb[i][0], lb[j][0])
# the checks on the finished page: titles inside the page; every name inside the frame and clear of every other name
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
inv = ax.transData.inverted(); boxes = []
for t in labels:
    bb = t.get_window_extent(rnd).expanded(1.02, 1.1); corners = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y0), (bb.x1, bb.y1), (bb.x0, bb.y1)])
    assert fp.contains_points(corners).all(), f"the name {t.get_text()!r} leaves the frame"; boxes.append((t.get_text(), bb))
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i][1], boxes[j][1]
        assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, f'the names {boxes[i][0]!r} and {boxes[j][0]!r} overlap'
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT)
in_frame = int(sum(fp.contains_point(p) for p in exy))
cells_in = [i for i in range(len(hn)) if fp.contains_point(hxy[i])]
print(f"events {len(exy)}, inside the frame {in_frame}; hexagons {len(hn)} ({len(cells_in)} with their centre inside the frame); rings {len(big)}; classes", [int(((hn >= a) & (hn <= b)).sum()) for a, b, _ in CLASSES])

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Quake_Hexagons_Cells.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['cell', 'centre_longitude', 'centre_latitude', 'earthquakes', 'largest_magnitude', 'first_year', 'last_year', 'colour_class', 'centre_inside_the_frame'])
    for i in sorted(range(len(hn)), key=lambda i: (-int(hn[i]), hll[i][0], hll[i][1])):
        w.writerow([f"h{int(z['hex_q'][i])}_{int(z['hex_r'][i])}", round(float(hll[i][0]), 4), round(float(hll[i][1]), 4), int(hn[i]), float(hmax[i]), int(hy0[i]), int(hy1[i]), label_of(*CLASSES[cls(int(hn[i]))][:2]), bool(fp.contains_point(hxy[i]))])
H = (9.560022, 44.06531); hargeisa_xy = z['place_xy'][list(map(str, z['place_names'])).index('Hargeisa')].astype(float)
dist_km = np.hypot(exy[:, 0] - hargeisa_xy[0], exy[:, 1] - hargeisa_xy[1]) / 1000.0
(OUTPUT / 'Quake_Hexagons_Key_numbers.json').write_text(json.dumps(dict(
    events=len(exy), events_inside_the_frame=in_frame, hexagons_with_earthquakes=len(hn), hexagons_with_centre_inside_the_frame=len(cells_in), hexagons_in_the_frame_by_centre=glog['hexagons']['cells_in_the_frame_by_centre'],
    hexagon_side_km=SIDE / 1000, hexagon_area_km2=round(AREA_KM2, 1), km_per_inch=S_KM, classes=[{'from': a, 'to': b if b < 10 ** 6 else None, 'colour': c, 'hexagons': int(((hn >= a) & (hn <= b)).sum()), 'earthquakes': int(hn[(hn >= a) & (hn <= b)].sum())} for a, b, c in CLASSES],
    most_earthquakes_in_one_hexagon={'n': int(hn.max()), 'centre_lonlat': [round(float(v), 3) for v in hll[int(np.argmax(hn))]]}, rings=[{'time': ev[i]['time'][:10], 'mag': float(ev[i]['mag']), 'place': ev[i]['place']} for i in big],
    hargeisa={'within_100_km': int((dist_km <= 100).sum()), 'within_200_km': int((dist_km <= 200).sum()), 'within_300_km': int((dist_km <= 300).sum()), 'nearest_km': round(float(dist_km.min()), 1),
              'note': 'straight-line distance in the projected plane from the Natural Earth point for Hargeisa; the projection is not distance-true away from its centre'},
    names_drawn=[t.get_text().replace(' ', '') for t in labels]), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
