"""#30DayMapChallenge 2026 | Day 25: Is this a map? | The sky above Hargeisa. Version 1.

The stars brighter than magnitude 6 that are above the horizon of Hargeisa (9.56 N, 44.07 E) on 25 November 2026 at 17:00 UTC (20:00 East Africa Time), on an azimuthal equidistant chart centred on the zenith: the distance from the centre is the angle from straight up, the edge is the horizon,
north is at the top and east on the left (you look up). Cream dots on a navy disc, sized by magnitude; ochre constellation lines, faint constellation boundaries, the celestial equator and the ecliptic as dashed lines; names of the constellations and of the stars brighter than magnitude 2.
Reads data/ (made by prepare_sky.py and validate_sky.py): stars_above_horizon.csv, constellation_labels.csv, sky_geometry.npz, sky_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Sky_Above_Hargeisa_Day25_IsThisAMap_v1.png and Sky_Above_Hargeisa_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Rectangle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Sky_Above_Hargeisa_Day25_IsThisAMap_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
NAVY, CREAM, OCHRE, TEAL_L, TERRA_L, GREY_L, RING, BOUND = PAL['ink'], PAL['band'], '#D9A21B', '#5BAFC0', '#E0805F', '#9DB1BD', '#3B5365', '#46606F'

L = json.loads((DATA / 'sky_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] >= 9
stars = list(csv.DictReader(open(DATA / 'stars_above_horizon.csv', newline='', encoding='utf-8'))); assert len(stars) == L['stars_above_horizon'] == 2453
clab = list(csv.DictReader(open(DATA / 'constellation_labels.csv', newline='', encoding='utf-8')))
G = np.load(DATA / 'sky_geometry.npz')
sx = np.array([float(r['x']) for r in stars]); sy = np.array([float(r['y']) for r in stars]); sm = np.array([float(r['mag']) for r in stars]); salt = np.array([float(r['altitude_deg']) for r in stars])

# ---------------------------------------------------------------- page and disc (inches)
PW, PH = 12.0, 14.0
R = 4.40; CX = PW / 2; CY = 7.78
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()
plt.rcParams['font.family'] = 'DejaVu Sans'
to_page = lambda x, y: (CX + R * np.asarray(x), CY + R * np.asarray(y))
disc = Circle((CX, CY), R, fc=NAVY, ec='none', zorder=1); pg.add_patch(disc)
def clipped(artist): artist.set_clip_path(disc); return artist
runs = lambda xy, off: [np.column_stack(to_page(xy[off[i]:off[i + 1], 0], xy[off[i]:off[i + 1], 1])) for i in range(len(off) - 1)]
# altitude rings (30 and 60 degrees)
for alt in (30.0, 60.0): pg.add_patch(Circle((CX, CY), R * (90 - alt) / 90.0, fc='none', ec=RING, lw=0.7, zorder=2))
# constellation boundaries, equator, ecliptic, constellation lines
pg.add_collection(clipped(LineCollection(runs(G['bound_xy'], G['bound_off']), colors=BOUND, linewidths=0.55, linestyles=[(0, (2.2, 2.2))], zorder=3)))
pg.add_collection(clipped(LineCollection(runs(G['equator_xy'], G['equator_off']), colors=TEAL_L, linewidths=0.8, linestyles=[(0, (5, 3))], alpha=0.85, zorder=4)))
pg.add_collection(clipped(LineCollection(runs(G['ecliptic_xy'], G['ecliptic_off']), colors=TERRA_L, linewidths=0.8, linestyles=[(0, (5, 3))], alpha=0.9, zorder=4)))
pg.add_collection(clipped(LineCollection(runs(G['line_xy'], G['line_off']), colors=OCHRE, linewidths=0.85, alpha=0.9, zorder=5)))
# the stars: area from magnitude
radius_pt = lambda m: 0.45 + 0.52 * (6.2 - np.asarray(m))
px_, py_ = to_page(sx, sy)
pg.scatter(px_, py_, s=(2 * radius_pt(sm)) ** 2, c=CREAM, linewidths=0, zorder=6)
# the horizon ring and the zenith
pg.add_patch(Circle((CX, CY), R, fc='none', ec=CREAM, lw=1.3, zorder=7))
pg.plot([CX - 0.07, CX + 0.07], [CY, CY], color=CREAM, lw=0.8, zorder=7); pg.plot([CX, CX], [CY - 0.07, CY + 0.07], color=CREAM, lw=0.8, zorder=7)
# degree ticks outside the horizon, letters for the directions
for az in range(0, 360, 5):
    a = math.radians(az); big = az % 30 == 0; r0, r1 = R, R + (0.12 if big else 0.06)
    pg.plot([CX - r0 * math.sin(a), CX - r1 * math.sin(a)], [CY + r0 * math.cos(a), CY + r1 * math.cos(a)], color=PAL['ink'], lw=0.9 if big else 0.5, zorder=7, solid_capstyle='butt')
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', PAL['ink']); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
for az, lab, big in ((0, 'N', True), (90, 'E', True), (180, 'S', True), (270, 'W', True), (45, 'NE', False), (135, 'SE', False), (225, 'SW', False), (315, 'NW', False)):
    a = math.radians(az); rr = R + (0.40 if big else 0.34); T(CX - rr * math.sin(a), CY + rr * math.cos(a), lab, ha='center', fontsize=13.5 if big else 8.6, fontweight='bold' if big else 'normal', color=PAL['ink'] if big else PAL['muted'])
# altitude labels along the north-south line, and the zenith label

# ---------------------------------------------------------------- labels: stars first, then constellations; each at a spot clear of other labels and of stars
rnd = fig.canvas.get_renderer()
def tsize(s, **kw):
    t = pg.text(0, 0, s, **kw); bb = t.get_window_extent(rnd); t.remove(); return bb.width / DPI, bb.height / DPI
spx, spy = np.asarray(px_), np.asarray(py_); sw = 0.4 + np.maximum(0.0, 4.2 - sm)                               # a bright star under a label costs more
OB = [(np.concatenate(runs(G['line_xy'], G['line_off'])), 1.4), (np.concatenate(runs(G['bound_xy'], G['bound_off'])), 0.25), (np.concatenate(runs(G['equator_xy'], G['equator_off']) + runs(G['ecliptic_xy'], G['ecliptic_off'])), 0.8)]   # lines under a label cost too
placed = []; log_lab = {'stars_named': 0, 'constellations_named': 0, 'constellations_skipped': []}
halo = [pe.withStroke(linewidth=2.2, foreground=NAVY, alpha=0.85)]
overlap = lambda a, b: not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
def inside_disc(box, margin=0.07): return all(math.hypot(x - CX, y - CY) < R - margin for x in (box[0], box[2]) for y in (box[1], box[3]))
def cost_of(box, own=None):
    c = 0.0
    if not inside_disc(box): c += 5000
    if any(overlap(box, q) for q in placed): c += 5000
    m = (spx > box[0]) & (spx < box[2]) & (spy > box[1]) & (spy < box[3])
    if own is not None: m &= np.arange(len(spx)) != own
    c += float(sw[m].sum())
    for pts, wgt in OB: c += wgt * float(((pts[:, 0] > box[0]) & (pts[:, 0] < box[2]) & (pts[:, 1] > box[1]) & (pts[:, 1] < box[3])).sum())
    return c
named = [(i, r) for i, r in enumerate(stars) if r['name'] and float(r['mag']) <= 2.0 and float(r['altitude_deg']) > 2.5]
named.sort(key=lambda t: float(t[1]['mag']))
for i, r in named:
    w, h = tsize(r['name'], fontsize=8.0, style='italic'); rad = radius_pt(sm[i]) / 72.0 + 0.045; x0, y0 = spx[i], spy[i]; best = None
    for k, (dx, dy, ha) in enumerate(((1, 0, 'l'), (1, 1, 'l'), (1, -1, 'l'), (-1, 0, 'r'), (-1, 1, 'r'), (-1, -1, 'r'), (0, 1, 'c'), (0, -1, 'c'))):
        xa = x0 + dx * rad + (0 if ha == 'l' else (-w if ha == 'r' else -w / 2)) + (0.0 if ha != 'c' else 0.0); ya = y0 + dy * (rad * 0.8 + h / 2) - h / 2 + (0 if dx else 0)
        box = (xa - 0.02, ya - 0.01, xa + w + 0.02, ya + h + 0.01); c = cost_of(box, own=i) + 0.5 * k
        if best is None or c < best[0]: best = (c, xa, ya, box)
    assert best[0] < 1000, ('no free place for the name of', r['name'])
    T(best[1], best[2] + h / 2, r['name'], fontsize=8.0, style='italic', color=CREAM, zorder=9, path_effects=halo); placed.append(best[3]); log_lab['stars_named'] += 1
    bx = best[3]; nx, ny = min(max(x0, bx[0]), bx[2]), min(max(y0, bx[1]), bx[3]); dist = math.hypot(nx - x0, ny - y0)                       # a thin tick from the star to its name when the name is not right beside it
    srad = radius_pt(sm[i]) / 72.0
    if dist - srad > 0.03: ux, uy = (nx - x0) / dist, (ny - y0) / dist; pg.plot([x0 + ux * (srad + 0.012), nx - ux * 0.012], [y0 + uy * (srad + 0.012), ny - uy * 0.012], color=CREAM, lw=0.45, alpha=0.8, zorder=8)
for r in sorted(clab, key=lambda r: -float(r['label_altitude_deg'])):
    alt = float(r['label_altitude_deg'])
    if alt < 5.0: continue
    name = chr(0x200A).join(r['name'].upper()); w, h = tsize(name, fontsize=6.8); x0, y0 = CX + R * float(r['x']), CY + R * float(r['y']); best = None
    for dx in (0, -0.12, 0.12, -0.24, 0.24, -0.36, 0.36, -0.5, 0.5):
        for dy in (0, -0.1, 0.1, -0.2, 0.2, -0.3, 0.3, -0.4, 0.4):
            box = (x0 + dx - w / 2 - 0.02, y0 + dy - h / 2 - 0.01, x0 + dx + w / 2 + 0.02, y0 + dy + h / 2 + 0.01); c = cost_of(box) + 3.0 * math.hypot(dx, dy)
            if best is None or c < best[0]: best = (c, x0 + dx, y0 + dy, box)
    if best[0] >= 1000: log_lab['constellations_skipped'].append(r['name']); continue
    T(best[1], best[2], name, ha='center', fontsize=6.8, color=GREY_L, zorder=8, path_effects=halo); placed.append(best[3]); log_lab['constellations_named'] += 1
assert len(log_lab['constellations_skipped']) <= 4, log_lab
for alt in (60, 30):                                                                    # the altitude of each ring is written on the ring, at the azimuth where it is least in the way
    rr = R * (90 - alt) / 90.0; w, h = tsize(f'{alt}°', fontsize=7.4); best = None
    for az in range(0, 360, 10):
        a = math.radians(az); x0, y0 = CX - rr * math.sin(a), CY + rr * math.cos(a); box = (x0 - w / 2 - 0.02, y0 - h / 2 - 0.01, x0 + w / 2 + 0.02, y0 + h / 2 + 0.01); c = cost_of(box) + 0.03 * min(az, 360 - az)
        if best is None or c < best[0]: best = (c, x0, y0, box)
    assert best[0] < 1000; T(best[1], best[2], f'{alt}°', ha='center', fontsize=7.4, color=GREY_L, zorder=8, path_effects=halo); placed.append(best[3])
w, h = tsize('straight up', fontsize=7.4); best = None                                    # the zenith label, beside the cross
for dx, dy in ((0.12 + w / 2, -0.02), (-0.12 - w / 2, -0.02), (0.0, -0.17), (0.0, 0.17), (0.12 + w / 2, 0.12), (-0.12 - w / 2, 0.12), (0.12 + w / 2, -0.14), (-0.12 - w / 2, -0.14)):
    box = (CX + dx - w / 2 - 0.02, CY + dy - h / 2 - 0.01, CX + dx + w / 2 + 0.02, CY + dy + h / 2 + 0.01); c = cost_of(box)
    if best is None or c < best[0]: best = (c, CX + dx, CY + dy, box)
assert best[0] < 1000; T(best[1], best[2], 'straight up', ha='center', fontsize=7.4, color=GREY_L, zorder=8, path_effects=halo); placed.append(best[3])

# ---------------------------------------------------------------- title band
n_up = len(stars)
t_kick = T(PW / 2, PH - 0.36, '#30DAYMAPCHALLENGE 2026  ·  DAY 25  ·  IS THIS A MAP?', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.80, chr(0x200A).join('THE SKY ABOVE HARGEISA'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.14, 'It has a north, a scale and a grid, like a map. Nothing on it is on the ground.', ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- key (below the disc)
KY = CY - R - 0.72
pg.add_patch(Rectangle((1.2, KY - 0.27), 4.35, 0.54, fc=NAVY, ec='none', zorder=9))
mags = (-1, 0, 1, 2, 3, 4, 5, 6); gx = 1.2 + 0.30
for k, m in enumerate(mags):
    cx_ = gx + k * 0.53; pg.scatter([cx_], [KY + 0.07], s=(2 * radius_pt(m)) ** 2, c=CREAM, linewidths=0, zorder=10); T(cx_, KY - 0.15, f'{m}'.replace('-', '−'), ha='center', fontsize=7.6, color=CREAM, zorder=10)
T(1.2, KY + 0.43, 'star brightness (magnitude): bigger is brighter', fontsize=8.0, fontweight='bold')
lx = 6.05; items = (('constellation line', OCHRE, '-'), ('constellation boundary', '#6E8796', (0, (2.2, 2.2))), ('celestial equator', TEAL_L, (0, (5, 3))), ('ecliptic, the Sun’s path', TERRA_L, (0, (5, 3))))
for k, (lab, col, ls) in enumerate(items):
    cxx = lx + (k // 2) * 2.55; cyy = KY + 0.13 - (k % 2) * 0.30; pg.plot([cxx, cxx + 0.42], [cyy, cyy], color=col, lw=1.2 if k < 2 else 1.1, ls=ls, zorder=10, solid_capstyle='butt'); T(cxx + 0.52, cyy, lab, fontsize=8.0)
# ---------------------------------------------------------------- note and sources
NOTE = (f"Looking up, with north at the top and east on the left. The centre is straight overhead, the edge is the horizon, and the distance from the centre is the angle from straight up (rings every 30°). The {n_up:,} stars brighter than magnitude 6 that are above the horizon "
        f"at 17:00 UTC on 25 November 2026, which is 20:00 in Hargeisa (9.56° N, 44.07° E), with the positions moved to that date for precession. No refraction, no Moon, no planets.")
KN = KY - 0.60
note_t = [T(1.2, KN - 0.17 * k, line, fontsize=7.8, color=PAL['muted']) for k, line in enumerate(textwrap.wrap(NOTE, 150))]
SY = KN - 0.17 * len(note_t) - 0.22
T(0.63, SY, 'SOURCES', fontsize=8.4, fontweight='bold', color=PAL['teal'])
SOURCES = (('Stars', "Hipparcos (ESA 1997) in the XHIP compilation (Anderson & Francis 2012), to magnitude 6, as packaged in the d3-celestial repository of Olaf Frohn (BSD licence); the same repository gives the constellation lines, names and the boundaries of Davenhall & Leggett (1989)."),
           ('Place, time', 'Hargeisa: Natural Earth. Sidereal time, precession and the horizon transform computed here after Meeus, Astronomical Algorithms; checked against the HYG database and the IAU 2006 models.'))
yy = SY - 0.23; last = yy
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.5, fontweight='bold')
    for line in textwrap.wrap(txt_, 142):
        T(1.62, yy, line, fontsize=8.5, color=PAL['muted']); last = yy; yy -= 0.18
    yy -= 0.06
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t in pg.texts:
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > 0.15 and bb.x1 / DPI < PW - 0.15 and bb.y0 / DPI > 0.15 and bb.y1 / DPI < PH - 0.1, ('text outside the page margins', t.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
boxes = []
for t in pg.texts:
    bb = t.get_window_extent(rnd); b = (bb.x0 / DPI, bb.y0 / DPI, bb.x1 / DPI, bb.y1 / DPI)
    if math.hypot((b[0] + b[2]) / 2 - CX, (b[1] + b[3]) / 2 - CY) < R - 0.1 : boxes.append((t.get_text(), b))
for i in range(len(boxes)):
    assert inside_disc(boxes[i][1], 0.03), ('label crosses the horizon ring', boxes[i][0])
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i][1], boxes[j][1]; assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], ('labels overlap', boxes[i][0], boxes[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f"disc radius {R} in = 90 degrees ({R / 90:.4f} in per degree); stars drawn {n_up:,}; labels {log_lab}; last source line at {last:.2f} in")
(OUTPUT / 'Sky_Above_Hargeisa_Key_numbers.json').write_text(json.dumps(dict(moment_utc=L['moment_utc'], moment_local=L['moment_local'], place=L['place'], stars_above_horizon=n_up, stars_in_file=L['stars_in_file'], lst_hours=L['lst_hours'], labels=log_lab,
                                                                          brightest_above_horizon=L['brightest_above_horizon'][:10], inches_per_degree=round(R / 90, 5)), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
