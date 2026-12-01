"""#30DayMapChallenge 2026 | Day 22: Projections | The world measured from Hargeisa. Version 1.

An azimuthal equidistant map centred on Hargeisa (Natural Earth's point, 9.560022 N, 44.065310 E) on a sphere of radius 6,371 km. Every place is at its true distance and direction from Hargeisa; the straight line from the centre to a place is the
shortest route (a great circle) to it. Teal rings mark every 2,500 km; the edge of the circle, 20,015 km away, is one point, the opposite side of the Earth (9.56 S, 135.93 W, in the Pacific Ocean). Land is Natural Earth 1:50m; the 14 labelled
cities are my selection (Natural Earth populated places). Shapes and areas stretch towards the edge: only distances and directions from Hargeisa are true.
Reads data/ (made by prepare_data.py and validate_projection.py): land.npz, cities.csv, geodesic_check.csv, projection_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Hargeisa_World_Distances_Day22_Projections_v1.png, Hargeisa_World_Distances.csv and Hargeisa_World_Distances_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import PolyCollection
from matplotlib.patches import Circle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_World_Distances_Day22_Projections_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, LAND, EDGE = PAL['ink'], '#DBD0B9', '#A89F8A'

plog = json.loads((DATA / 'projection_log.json').read_text(encoding='utf-8')); vlog = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert vlog['passed']
R = plog['sphere_radius_m']; LAT0, LON0 = plog['centre']['lat'], plog['centre']['lon']; RIM_KM = plog['rim_km']
z = np.load(DATA / 'land.npz'); xy, off, ring_poly, ring_hole = z['xy'].astype(float), z['offsets'], z['ring_poly'], z['ring_hole']
cities = list(csv.DictReader(open(DATA / 'cities.csv', newline='', encoding='utf-8'))); geo = {r['name']: r for r in csv.DictReader(open(DATA / 'geodesic_check.csv', newline='', encoding='utf-8'))}
assert [c['name'] for c in cities] == plog['cities'] == list(geo)
RING_STEP = 2500.0

# ---------------------------------------------------------------- page
PW, PH = 12.0, 14.0
TOP_H = 1.45
RR = 5.3; CX = PW / 2; CY = PH - TOP_H - 0.05 - RR                   # the circle: radius, centre (inches)
KM_IN = RIM_KM / RR                                                  # kilometres per inch on the map
assert CX - RR >= 0.6 and CY - RR >= 1.8, (CX - RR, CY - RR)
to_page = lambda x_m, y_m: (CX + np.asarray(x_m) / 1000.0 / KM_IN, CY + np.asarray(y_m) / 1000.0 / KM_IN)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_facecolor(PAL['band'])
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
halo = lambda lw=2.4, fc=PAL['bg']: [pe.withStroke(linewidth=lw, foreground=fc)]

# ---------------------------------------------------------------- the circle, the land, the rings
pg.add_patch(Circle((CX, CY), RR, fc=PAL['bg'], ec='none', zorder=1))
shells = [np.column_stack(to_page(xy[off[i]:off[i + 1], 0], xy[off[i]:off[i + 1], 1])) for i in range(len(off) - 1) if not ring_hole[i]]
holes = [np.column_stack(to_page(xy[off[i]:off[i + 1], 0], xy[off[i]:off[i + 1], 1])) for i in range(len(off) - 1) if ring_hole[i]]
pg.add_collection(PolyCollection(shells, facecolors=LAND, edgecolors=EDGE, linewidths=0.3, zorder=2)); pg.add_collection(PolyCollection(holes, facecolors=PAL['bg'], edgecolors=EDGE, linewidths=0.3, zorder=2.1))
def project(lon, lat):
    """Azimuthal equidistant on the sphere (the same as prepare_data.py), lon and lat in degrees; metres from the centre."""
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(lon - LON0)
    a = np.cos(p) * np.sin(dl); b = math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl); cosc = math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)
    c = np.arctan2(np.hypot(a, b), cosc); az = np.arctan2(a, b)
    return R * c * np.sin(az), R * c * np.cos(az)
GRATICULE = os.environ.get('GRATICULE', '1') == '1'                                                            # parallels and meridians every 30 degrees
if GRATICULE:
    t_ = np.arange(-90.0, 90.001, 0.25); g_lines = []
    for lo in range(-180, 180, 30): g_lines.append(np.column_stack(to_page(*project(np.full_like(t_, float(lo)), t_))))
    t2 = np.arange(-180.0, 180.001, 0.25)
    for la in range(-60, 61, 30): g_lines.append(np.column_stack(to_page(*project(t2, np.full_like(t2, float(la))))))
    from matplotlib.collections import LineCollection
    pg.add_collection(LineCollection(g_lines, colors='#8F8872', linewidths=0.35, alpha=0.55, zorder=2.5))
rings_km = np.arange(RING_STEP, RIM_KM - 500.0, RING_STEP)                              # 2,500 to 17,500; the rim (20,015 km) is the last ring
for r_km in rings_km: pg.add_patch(Circle((CX, CY), r_km / KM_IN, fc='none', ec=PAL['teal'], lw=0.6, alpha=0.75, zorder=3))
pg.add_patch(Circle((CX, CY), RR, fc='none', ec=INK, lw=1.0, zorder=9))

# ---------------------------------------------------------------- labels: rings, poles, cities (no overlaps)
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
def box(t): bb = t.get_window_extent(rnd); return [bb.x0 / DPI, bb.y0 / DPI, bb.x1 / DPI, bb.y1 / DPI]
placed = []                                                                                  # [name, x0, y0, x1, y1]
def hit(b, pad=0.025): return any(not (b[2] + pad <= q[1] or q[3] + pad <= b[0] or b[3] + pad <= q[2] or q[4] + pad <= b[1]) for q in placed)
def in_disc(b, m=0.06): return all(math.hypot(px - CX, py - CY) < RR - m for px in (b[0], b[2]) for py in (b[1], b[3]))
RING_BEARING = 135.0
for k, r_km in enumerate(list(rings_km) + [RIM_KM]):
    inner = r_km >= RIM_KM
    rr = (RR - 0.14) if inner else r_km / KM_IN; th = math.radians(RING_BEARING)
    t = T(CX + rr * math.sin(th), CY + rr * math.cos(th), f'{r_km:,.0f} km', fontsize=7.3, color=PAL['teal'], ha='center', zorder=8, path_effects=halo(2.2))
    placed.append(['ring ' + t.get_text()] + box(t))
# the centre
pg.plot([CX], [CY], 'o', ms=6.2, mfc=PAL['terra'], mec=INK, mew=0.9, zorder=10)
t = T(CX + 0.10, CY - 0.09, 'Hargeisa', fontsize=9.6, fontweight='bold', ha='left', va='top', zorder=10, path_effects=halo(2.6)); placed.append(['Hargeisa'] + box(t))
placed.append(['centre dot', CX - 0.06, CY - 0.06, CX + 0.06, CY + 0.06])
# the poles (on the vertical axis)
ny_km = R * math.radians(90 - LAT0) / 1000; sy_km = -R * math.radians(90 + LAT0) / 1000
for lab, yk in (('North Pole', ny_km), ('South Pole', sy_km)):
    px, py = CX, CY + yk / KM_IN
    pg.plot([px], [py], marker='+', ms=7, mec=INK, mew=1.0, zorder=10)
    t = T(px + 0.09, py - 0.01, lab, fontsize=7.8, ha='left', va='center', zorder=10, path_effects=halo(2.4, LAND if lab == 'South Pole' else PAL['bg'])); placed.append([lab] + box(t)); placed.append([lab + ' mark', px - 0.06, py - 0.06, px + 0.06, py + 0.06])
# the cities: rays first, then dots, then labels
pos = {}
for c in cities:
    px, py = to_page(float(c['x_m']), float(c['y_m'])); pos[c['name']] = (float(px), float(py))
    pg.plot([CX, px], [CY, py], color=PAL['terra'], lw=0.8, alpha=0.85, solid_capstyle='round', zorder=5)
for c in cities:
    px, py = pos[c['name']]; pg.plot([px], [py], 'o', ms=4.2, mfc=PAL['terra'], mec=INK, mew=0.6, zorder=10); placed.append([c['name'] + ' dot', px - 0.05, py - 0.05, px + 0.05, py + 0.05])
rays = {c['name']: np.array([(CX + (pos[c['name']][0] - CX) * s, CY + (pos[c['name']][1] - CY) * s) for s in np.linspace(0, 1, 60)]) for c in cities}
def label_unit(name, dist_txt):
    a = T(0, 0, name, fontsize=8.8, fontweight='bold', va='baseline', zorder=10, path_effects=halo(2.4)); b = T(0, 0, dist_txt, fontsize=7.8, color=PAL['muted'], va='baseline', zorder=10, path_effects=halo(2.4))
    return a, b
dist_txt = {c['name']: f"{round(float(c['distance_km_sphere']) / 100) * 100:,} km" for c in cities}
order = sorted(cities, key=lambda c: float(c['distance_km_sphere']))
chosen = {}
for c in order:
    nm = c['name']; px, py = pos[nm]; th0 = math.radians(float(c['bearing_deg'])); a, b = label_unit(nm, dist_txt[nm])
    wa, wb = box(a)[2] - box(a)[0], box(b)[2] - box(b)[0]; ha_, hb = box(a)[3] - box(a)[1], box(b)[3] - box(b)[1]; W = max(wa, wb); H = ha_ + hb + 0.01
    best = None
    for k, dth in enumerate([0, 40, -40, 80, -80, 120, -120, 160, -160, 180]):
        th = th0 + math.radians(dth); sx, cy_ = math.sin(th), math.cos(th); ax_, ay_ = px + 0.10 * sx, py + 0.10 * cy_
        mode = 'left' if sx > 0.35 else 'right' if sx < -0.35 else 'center'; bx = {'left': ax_, 'right': ax_ - W, 'center': ax_ - W / 2}[mode]; by = ay_ if cy_ > 0.35 else ay_ - H if cy_ < -0.35 else ay_ - H / 2
        bb = [bx, by, bx + W, by + H]
        if not in_disc(bb) or hit(bb): continue
        cost = sum(1 for o, r in rays.items() if o != nm for q in r if bb[0] <= q[0] <= bb[2] and bb[1] <= q[1] <= bb[3]) + 0.5 * k
        if best is None or cost < best[0]: best = (cost, k, bx, by, mode)
    assert best is not None, ('no place for the label of', nm)
    _, k, bx, by, mode = best; xa = {'left': bx, 'right': bx + W, 'center': bx + W / 2}[mode]
    for t_, yy in ((a, by + hb + 0.01), (b, by)): t_.set_position((xa, yy)); t_.set_ha(mode)
    ub = [bx, by, bx + W, by + H]; placed.append([nm] + ub); chosen[nm] = (mode, k)

# ---------------------------------------------------------------- corners: keys and notes
KY = PH - TOP_H - 0.15
notes = []                                                                                   # texts in the corners: none may touch the circle
pg.plot([0.68, 1.18], [KY, KY], color=PAL['teal'], lw=0.9, alpha=0.9, zorder=11); notes.append(T(1.3, KY, f'a ring every {RING_STEP:,.0f} km', fontsize=8.2))
pg.plot([0.68, 1.18], [KY - 0.25, KY - 0.25], color=PAL['terra'], lw=1.0, zorder=11); notes.append(T(1.3, KY - 0.25, 'the shortest route from Hargeisa', fontsize=8.2))
pg.plot([0.68, 1.18], [KY - 0.50, KY - 0.50], color='#8F8872', lw=0.6, alpha=0.9, zorder=11); notes.append(T(1.3, KY - 0.50, 'parallels and meridians every 30°', fontsize=8.2))
ant = f"The edge of the circle is one point: the opposite side of the Earth from Hargeisa, in the Pacific Ocean."
yy = CY - RR + 0.52
for line in textwrap.wrap(ant, 28)[::-1]: notes.append(T(0.68, yy, line, fontsize=8.0, color=PAL['muted'])); yy += 0.17
stretch = 'Only distances and directions from Hargeisa are true. Shapes and sizes stretch towards the edge.'
yy = CY - RR + 0.52
for line in textwrap.wrap(stretch, 28)[::-1]: notes.append(T(PW - 0.68, yy, line, fontsize=8.0, color=PAL['muted'], ha='right')); yy += 0.17

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 22  ·  PROJECTIONS', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join('THE WORLD MEASURED FROM HARGEISA'), ha='center', fontsize=16.5, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, 'Every place is at its true distance and direction from Hargeisa. The edge of the circle is one point.', ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- sources
dmax = vlog['2_distances']['max_abs_difference_pct']
SOURCES = (('Land, cities', 'Natural Earth 1:50m land and 1:10m populated places (public domain). Made with Natural Earth. The 14 cities are my selection.'),
           ('Projection', f"Azimuthal equidistant projection on a sphere of radius 6,371 km, centred on Hargeisa ({LAT0:.2f}° N, {LON0:.2f}° E). Distances are along great circles, rounded to 100 km; "
                          f"on the WGS 84 ellipsoid they differ by at most {dmax:.1f} per cent."))
SY = CY - RR - 0.34
T(0.63, SY, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = SY - 0.25; last = yy
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.12, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
txts = [t for t in pg.texts if t.get_text() and not t.get_text().startswith('#')]
tb = [(t.get_text().replace('\n', ' ')[:24], t.get_window_extent(rnd)) for t in txts]
for n_, bb in tb: assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > 0.1, ('text outside the page margins', n_, bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
for i in range(len(tb)):
    for j in range(i + 1, len(tb)):
        a, b = tb[i][1], tb[j][1]
        assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('texts overlap', tb[i][0], tb[j][0])
city_labels = [(t.get_text(), t.get_window_extent(rnd)) for t in txts if t.get_text() in pos]
for n_, bb in city_labels:
    for px, py in (( bb.x0 / DPI, bb.y0 / DPI), (bb.x1 / DPI, bb.y1 / DPI)): assert math.hypot(px - CX, py - CY) < RR, ('city label outside the circle', n_)
for t_ in notes:
    bb = t_.get_window_extent(rnd)
    for px, py in ((bb.x0 / DPI, bb.y0 / DPI), (bb.x0 / DPI, bb.y1 / DPI), (bb.x1 / DPI, bb.y0 / DPI), (bb.x1 / DPI, bb.y1 / DPI)): assert math.hypot(px - CX, py - CY) > RR + 0.04, ('note touches the circle', t_.get_text())
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT)
print('label sides (mode, turn index):', chosen)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Hargeisa_World_Distances.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['name', 'adm0_a3', 'longitude', 'latitude', 'distance_km_sphere', 'distance_km_as_labelled', 'distance_km_wgs84_geodesic', 'difference_pct', 'bearing_deg_projection', 'bearing_deg_wgs84_geodesic'])
    for c in cities:
        g = geo[c['name']]; w.writerow([c['name'], c['adm0_a3'], c['longitude'], c['latitude'], c['distance_km_sphere'], round(float(c['distance_km_sphere']) / 100) * 100, g['distance_km_wgs84_geodesic'], g['difference_pct'], g['bearing_deg_projection'], g['bearing_deg_wgs84_geodesic']])
# the highest latitude reached by the shortest route from Hargeisa to each city, by sampling the great circle (and by the formula cos(lat) = sin(azimuth) cos(lat0))
def unit(lat, lon): la, lo = math.radians(lat), math.radians(lon); return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
A = unit(LAT0, LON0); peak = {}
for c in cities:
    B = unit(float(c['latitude']), float(c['longitude'])); om = math.acos(float(np.clip(A @ B, -1, 1))); tt = np.linspace(0, 1, 4001)[:, None]
    pts = (np.sin((1 - tt) * om) * A + np.sin(tt * om) * B) / math.sin(om); by_sampling = math.degrees(math.asin(float(pts[:, 2].max())))
    by_formula = math.degrees(math.acos(abs(math.sin(math.radians(float(c['bearing_deg'])))) * math.cos(math.radians(LAT0))))
    ends = max(float(c['latitude']), LAT0)
    if by_sampling > ends + 1e-6: assert abs(by_sampling - by_formula) < 0.05, (c['name'], by_sampling, by_formula)         # the route peaks inside the arc: the formula must agree with the sampling
    peak[c['name']] = round(max(by_sampling, ends), 1)
(OUTPUT / 'Hargeisa_World_Distances_Key_numbers.json').write_text(json.dumps(dict(
    centre={'name': 'Hargeisa', 'lat': LAT0, 'lon': LON0}, sphere_radius_km=R / 1000, rim_km=RIM_KM, km_per_inch=round(KM_IN, 3), ring_step_km=RING_STEP, rings=len(rings_km), antipode=plog['antipode'], north_pole_km=round(ny_km, 1), south_pole_km=round(-sy_km, 1),
    land_polygons_drawn=len(shells), land_holes_drawn=len(holes), cities=len(cities), max_abs_difference_to_wgs84_pct=dmax, highest_latitude_of_the_shortest_route_deg=peak), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
