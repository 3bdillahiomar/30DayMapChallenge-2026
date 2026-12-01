"""#30DayMapChallenge 2026 | Day 22: Projections | Zooming out from Hargeisa. Video version 1.

The Day 22 map (azimuthal equidistant projection centred on Hargeisa) as a film: the view starts 800 km wide and zooms out, with the projection fixed, until it holds the whole Earth, 20,015 km from Hargeisa to the edge, which is one point: the opposite side of the Earth.
On the way: rings of true distance (their spacing changes as the view grows: 50, 100, 200, 500, 1,000, 2,000, 5,000 km), the 14 cities of Day 22 (my selection) with their shortest routes, the two poles, and seven circles that are all the same size on the Earth (a radius of 500 km), which the projection stretches more and more.
Land is Natural Earth 1:50m (public domain), already projected by ../World_From_Hargeisa_Package/prepare_data.py. Layout and colours are those of the series (cream, teal, terracotta); no country is named and none is tinted.

Reads inputs/ (copies of Day 22's files) and data/ (prepare_video_data.py, validate_video_data.py): land.npz, cities.csv, projection_log.json, circles.npz, circles.csv, video_validation_log.json. No downloads. Needs numpy, matplotlib and imageio-ffmpeg (which bundles the ffmpeg encoder).
Writes data/check_frames.npz (the nine key frames as drawn), outputs/Hargeisa_Zoom_Out_Day22_Projections.mp4 (1080 x 1350 px, 30 fps, H.264, 26 s), ..._keyframes.png, ..._last_frame.png, Hargeisa_Zoom_Out_Key_numbers.json and Hargeisa_Zoom_Out_Camera.csv (the view width at every second).
MAP_PREVIEW=1 draws only the key frames (no video, no checks of the whole run): a draft look; never used for the packaged files.
"""
import csv, json, math, os, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Circle, Polygon, Rectangle

ROOT = Path(__file__).resolve().parent
IN, DATA, OUT = ROOT / 'inputs', ROOT / 'data', ROOT / 'outputs'; OUT.mkdir(exist_ok=True)
PREVIEW = os.environ.get('MAP_PREVIEW') == '1'
STEM = 'Hargeisa_Zoom_Out_Day22_Projections'
MP4, KEYS, LAST = OUT / f'{STEM}.mp4', OUT / f'{STEM}_keyframes.png', OUT / f'{STEM}_last_frame.png'
if PREVIEW: KEYS, LAST = Path(os.environ['MAP_PREVIEW_OUT']), Path(os.environ['MAP_PREVIEW_OUT']).with_name('last.png')
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436')
INK, BG, BAND, TEAL, TERRA, MUTED = PAL['ink'], PAL['bg'], PAL['band'], PAL['teal'], PAL['terra'], PAL['muted']
LAND, EDGE = '#DBD0B9', '#A89F8A'

if not PREVIEW:
    V = json.loads((DATA / 'video_validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 5
P = json.loads((IN / 'projection_log.json').read_text(encoding='utf-8')); R = P['sphere_radius_m']; LAT0, LON0 = P['centre']['lat'], P['centre']['lon']; RIM_KM = P['rim_km']
DMAX = json.loads((IN / 'validation_log.json').read_text(encoding='utf-8'))['2_distances']['max_abs_difference_pct']
Z = np.load(IN / 'land.npz'); xy, off, ring_hole = Z['xy'].astype(float), Z['offsets'], Z['ring_hole']
cities = list(csv.DictReader(open(IN / 'cities.csv', newline='', encoding='utf-8'))); circ = list(csv.DictReader(open(DATA / 'circles.csv', newline='', encoding='utf-8'))); C = np.load(DATA / 'circles.npz')
assert [c['name'] for c in cities] == P['cities']

# ---------------------------------------------------------------- time, camera, page
FPS = 30; T_HOLD0, T_ZOOM, T_HOLD1 = 2.0, 18.0, 6.0
N_FRAMES = int(round((T_HOLD0 + T_ZOOM + T_HOLD1) * FPS)); SECONDS = N_FRAMES / FPS
R0_KM = 400.0; REND_KM = RIM_KM * 1.06                                  # half the width of the view at the start and at the end
def ease(u): return 0.25 * (0.5 - 0.5 * math.cos(math.pi * u)) + 0.75 * u          # slow start and end, no stop in the middle
def view_km(t):
    u = min(max((t - T_HOLD0) / T_ZOOM, 0.0), 1.0); return R0_KM * (REND_KM / R0_KM) ** ease(u)
PW, PH, DPI = 10.8, 13.5, 100; WIN = 10.8; WIN_Y0 = 1.2; WIN_Y1 = WIN_Y0 + WIN; CXP, CYP = PW / 2, WIN_Y0 + WIN / 2
W_PX, H_PX = int(PW * DPI), int(PH * DPI); assert (W_PX, H_PX) == (1080, 1350)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=BAND)
ax = fig.add_axes([0, WIN_Y0 / PH, 1, WIN / PH]); ax.set_axis_off(); ax.set_facecolor(BAND)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
halo = lambda lw=2.6, fc=BG: [pe.withStroke(linewidth=lw, foreground=fc)]
def T(x, y, s, axes=None, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return (axes or pg).text(x, y, s, **kw)
def project(lon, lat):
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(np.asarray(lon, float) - LON0)
    a = np.cos(p) * np.sin(dl); b = math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl); cosc = math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)
    c = np.arctan2(np.hypot(a, b), cosc); az = np.arctan2(a, b); return R * c * np.sin(az), R * c * np.cos(az)

# ---------------------------------------------------------------- the map, in metres from Hargeisa
RIM_M = RIM_KM * 1000
ax.add_patch(Circle((0, 0), RIM_M, fc=BG, ec='none', zorder=1))
shells = [xy[off[i]:off[i + 1]] for i in range(len(off) - 1) if not ring_hole[i]]; holes = [xy[off[i]:off[i + 1]] for i in range(len(off) - 1) if ring_hole[i]]
ax.add_collection(PolyCollection(shells, facecolors=LAND, edgecolors=EDGE, linewidths=0.35, zorder=2)); ax.add_collection(PolyCollection(holes, facecolors=BG, edgecolors=EDGE, linewidths=0.35, zorder=2.1))
t_ = np.arange(-90.0, 90.001, 0.25); g_lines = [np.column_stack(project(np.full_like(t_, float(lo)), t_)) for lo in range(-180, 180, 30)]
t2 = np.arange(-180.0, 180.001, 0.25); g_lines += [np.column_stack(project(t2, np.full_like(t2, float(la)))) for la in range(-60, 61, 30)]
ax.add_collection(LineCollection(g_lines, colors='#8F8872', linewidths=0.4, alpha=0.5, zorder=2.5))
ax.add_patch(Circle((0, 0), RIM_M, fc='none', ec=INK, lw=1.1, zorder=9))

# ---------------------------------------------------------------- label sizes and the places of the labels (fixed, chosen once at the final scale, in inches from the dot)
FS_CITY, FS_DIST, FS_RING, FS_POLE, FS_HG = 10.6, 9.0, 8.6, 9.0, 11.0
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
def measure(s, **kw):
    t = pg.text(0, 0, s, **kw); bb = t.get_window_extent(rnd); t.remove(); return bb.width / DPI, bb.height / DPI
CH_W = measure('0000000000', fontsize=FS_RING)[0] / 10                        # inches per digit of a ring label
ring_w = lambda s: CH_W * (len(s) - 0.5) + 0.05; RING_H = measure('0', fontsize=FS_RING)[1] + 0.02
KM_IN_END = REND_KM / (WIN / 2)
to_page_end = lambda x, y: (CXP + x / 1000 / KM_IN_END, CYP + y / 1000 / KM_IN_END)
RR_END = RIM_KM / KM_IN_END                                                      # radius of the disc at the end (inches)
placed = []                                                                      # [name, x0, y0, x1, y1] in page inches at the final scale
def hit(b, pad=0.03): return any(not (b[2] + pad <= q[1] or q[3] + pad <= b[0] or b[3] + pad <= q[2] or q[4] + pad <= b[1]) for q in placed)
def in_disc(b, m=0.05): return all(math.hypot(px - CXP, py - CYP) < RR_END - m for px in (b[0], b[2]) for py in (b[1], b[3]))
RING_BEARING = 135.0
final_rings = list(np.arange(2500.0, RIM_KM - 500, 2500.0)) + [RIM_KM]
for r_km in final_rings:
    rr = (RR_END - 0.50) if r_km >= RIM_KM else r_km / KM_IN_END; th = math.radians(RING_BEARING); s = f'{r_km:,.0f} km'; w = ring_w(s)
    cx, cy = CXP + rr * math.sin(th), CYP + rr * math.cos(th); placed.append(['ring ' + s, cx - w / 2, cy - RING_H / 2, cx + w / 2, cy + RING_H / 2])
placed.append(['centre dot', CXP - 0.08, CYP - 0.08, CXP + 0.08, CYP + 0.08])
w_hg, h_hg = measure('Hargeisa', fontsize=FS_HG, fontweight='bold'); HG_OFF = (0.12, -0.10); placed.append(['Hargeisa', CXP + HG_OFF[0], CYP + HG_OFF[1] - h_hg, CXP + HG_OFF[0] + w_hg, CYP + HG_OFF[1]])
NY_KM = R * math.radians(90 - LAT0) / 1000; SY_KM = -R * math.radians(90 + LAT0) / 1000
poles = {}
for lab, yk in (('North Pole', NY_KM), ('South Pole', SY_KM)):
    px, py = CXP, CYP + yk / KM_IN_END; w, h = measure(lab, fontsize=FS_POLE); poles[lab] = (yk * 1000, w, h)
    placed.append([lab, px + 0.10, py - h / 2, px + 0.10 + w, py + h / 2]); placed.append([lab + ' mark', px - 0.07, py - 0.07, px + 0.07, py + 0.07])
circ_boxes = []
for k in range(len(circ)):
    qx, qy = to_page_end(C['x'][k], C['y'][k]); circ_boxes.append([qx.min(), qy.min(), qx.max(), qy.max()])
pos_end = {c['name']: to_page_end(float(c['x_m']), float(c['y_m'])) for c in cities}
for c in cities: placed.append([c['name'] + ' dot', pos_end[c['name']][0] - 0.07, pos_end[c['name']][1] - 0.07, pos_end[c['name']][0] + 0.07, pos_end[c['name']][1] + 0.07])
rays = {c['name']: np.array([(CXP + (pos_end[c['name']][0] - CXP) * s, CYP + (pos_end[c['name']][1] - CYP) * s) for s in np.linspace(0, 1, 60)]) for c in cities}
dist_txt = {c['name']: f"{round(float(c['distance_km_sphere']) / 100) * 100:,} km" for c in cities}
label_geom = {}                                                                  # name -> dict(mode, off_name, off_dist, box_rel)
for c in sorted(cities, key=lambda c: float(c['distance_km_sphere'])):
    nm = c['name']; px, py = pos_end[nm]; th0 = math.radians(float(c['bearing_deg']))
    wa, ha_ = measure(nm, fontsize=FS_CITY, fontweight='bold'); wb, hb = measure(dist_txt[nm], fontsize=FS_DIST); Wd = max(wa, wb); Hd = ha_ + hb + 0.01
    best = None
    for k, dth in enumerate([0, 40, -40, 80, -80, 120, -120, 160, -160, 180]):
        th = th0 + math.radians(dth); sx, cy_ = math.sin(th), math.cos(th); ax_, ay_ = px + 0.11 * sx, py + 0.11 * cy_
        mode = 'left' if sx > 0.35 else 'right' if sx < -0.35 else 'center'; bx = {'left': ax_, 'right': ax_ - Wd, 'center': ax_ - Wd / 2}[mode]; by = ay_ if cy_ > 0.35 else ay_ - Hd if cy_ < -0.35 else ay_ - Hd / 2
        bb = [bx, by, bx + Wd, by + Hd]
        if not in_disc(bb) or hit(bb): continue
        cost = sum(1 for o, r in rays.items() if o != nm for q in r if bb[0] <= q[0] <= bb[2] and bb[1] <= q[1] <= bb[3]) + 0.5 * k + 3 * sum(1 for cb in circ_boxes if not (bb[2] < cb[0] or cb[2] < bb[0] or bb[3] < cb[1] or cb[3] < bb[1]))
        if best is None or cost < best[0]: best = (cost, k, bx, by, mode)
    assert best is not None, ('no place for the label of', nm)
    _, k, bx, by, mode = best; xa = {'left': bx, 'right': bx + Wd, 'center': bx + Wd / 2}[mode]
    label_geom[nm] = dict(mode=mode, name_off=(xa - px, by + hb + 0.01 - py), dist_off=(xa - px, by - py), box_rel=(bx - px, by - py, bx - px + Wd, by - py + Hd), turn=k)
    placed.append([nm, bx, by, bx + Wd, by + Hd])

# ---------------------------------------------------------------- the things that fade in: cities, poles, circles
def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def appear(frac, a=0.80, b=0.92): return smooth((b - frac) / (b - a))              # 1 while the thing is inside 80 per cent of the half-width of the view, 0 at 92 per cent
fade = []                                                                        # (name, artists, frac_m, kind)
for c in cities:
    nm = c['name']; x, y = float(c['x_m']), float(c['y_m']); g = label_geom[nm]
    ray, = ax.plot([0, x], [0, y], color=TERRA, lw=1.0, solid_capstyle='round', zorder=5)
    dot, = ax.plot([x], [y], 'o', ms=5.4, mfc=TERRA, mec=INK, mew=0.7, zorder=10)
    l1 = ax.annotate(nm, xy=(x, y), xytext=(g['name_off'][0] * 72, g['name_off'][1] * 72), textcoords='offset points', ha=g['mode'], va='baseline', fontsize=FS_CITY, fontweight='bold', color=INK, zorder=10, path_effects=halo(), annotation_clip=False)
    l2 = ax.annotate(dist_txt[nm], xy=(x, y), xytext=(g['dist_off'][0] * 72, g['dist_off'][1] * 72), textcoords='offset points', ha=g['mode'], va='baseline', fontsize=FS_DIST, color=MUTED, zorder=10, path_effects=halo(), annotation_clip=False)
    fade.append(dict(name=nm, kind='city', x=x, y=y, arts=[ray, dot, l1, l2], a_ray=0.85, texts=[l1, l2], rel=g['box_rel']))
for lab, (yk, w, h) in poles.items():
    mk, = ax.plot([0], [yk], marker='+', ms=8, mec=INK, mew=1.1, zorder=10)
    tx = ax.annotate(lab, xy=(0, yk), xytext=(0.10 * 72, 0), textcoords='offset points', ha='left', va='center', fontsize=FS_POLE, color=INK, zorder=10, path_effects=halo(2.4, BG if lab == 'North Pole' else LAND), annotation_clip=False)
    fade.append(dict(name=lab, kind='pole', x=0.0, y=yk, arts=[mk, tx], texts=[tx], rel=(0.10, -h / 2, 0.10 + w, h / 2)))
for k in range(len(circ)):
    pol = Polygon(np.column_stack([C['x'][k], C['y'][k]]), closed=True, fc=TEAL, ec=TEAL, lw=1.0, zorder=3.2); ax.add_patch(pol)
    fade.append(dict(name=f'circle {k + 1}', kind='circle', x=0.0, y=0.0, arts=[pol], texts=[], bbox=(float(np.abs(C['x'][k]).max()), float(np.abs(C['y'][k]).max())), pol=pol))
hg_dot, = ax.plot([0], [0], 'o', ms=7.6, mfc=TERRA, mec=INK, mew=1.0, zorder=10)
hg_txt = ax.annotate('Hargeisa', xy=(0, 0), xytext=(HG_OFF[0] * 72, HG_OFF[1] * 72), textcoords='offset points', ha='left', va='top', fontsize=FS_HG, fontweight='bold', color=INK, zorder=10, path_effects=halo(2.8), annotation_clip=False)

# ---------------------------------------------------------------- bands and fixed texts
pg.add_patch(Rectangle((0, WIN_Y1), PW, PH - WIN_Y1, fc=BAND, ec='none', zorder=12)); pg.add_patch(Rectangle((0, 0), PW, WIN_Y0, fc=BAND, ec='none', zorder=12))
pg.plot([0, PW], [WIN_Y1] * 2, color=PAL['rule'], lw=1.0, zorder=13); pg.plot([0, PW], [WIN_Y0] * 2, color=PAL['rule'], lw=1.0, zorder=13)
t_kick = T(PW / 2, PH - 0.38, '#30DAYMAPCHALLENGE 2026  ·  DAY 22  ·  PROJECTIONS', ha='center', fontsize=10.6, fontweight='bold', color=TEAL, zorder=13)
t_title = T(PW / 2, PH - 0.84, ' '.join('THE WORLD MEASURED FROM HARGEISA'), ha='center', fontsize=14.6, fontweight='bold', zorder=13)
t_sub = T(PW / 2, PH - 1.2, 'Every place is at its true distance and direction from Hargeisa.', ha='center', fontsize=10.0, color=MUTED, zorder=13)
t_view = T(PW / 2, 0.93, '', ha='center', fontsize=13.5, fontweight='bold', zorder=13)
caps = [(0.3, 5.5, 'Rings mark true distance from Hargeisa.'), (5.9, 11.1, 'A straight line from the centre is the shortest route.'), (11.5, 16.2, 'Each teal shape is the same circle: a radius of 500 km on the Earth.'),
        (16.6, 20.2, 'The farther from Hargeisa, the more a shape stretches.'), (20.6, 999.0, 'The edge of the circle is one point: the opposite side of the Earth.')]
cap_txt = [T(PW / 2, 0.56, s, ha='center', fontsize=10.6, color=MUTED, zorder=13) for _, _, s in caps]
SRC1 = 'Natural Earth 1:50m land (public domain). Azimuthal equidistant projection on a sphere of radius 6,371 km, centred on Hargeisa.'
SRC2 = f'The 14 cities are my selection. Distances are rounded to 100 km; on the WGS 84 ellipsoid they differ by at most {DMAX:.1f} per cent.'
t_src = T(PW / 2, 0.27, SRC1, ha='center', fontsize=7.2, color=MUTED, zorder=13); t_src2 = T(PW / 2, 0.11, SRC2, ha='center', fontsize=7.2, color=MUTED, zorder=13)

# ---------------------------------------------------------------- the rings, a few spacings that cross-fade
SPACINGS = [50, 100, 200, 500, 1000, 2000, 5000]
def ring_set(Rv):
    """distance (km) -> opacity: for every spacing d the rings k*d, with an opacity that is 1 while the view shows 2.6 to 4.5 of them and fades to 0 at 1.4 and at 7.5 (never more than two spacings are seen together); a ring that several spacings share takes the largest"""
    out = {}
    for d in SPACINGS:
        n = Rv / d; a = smooth((n - 1.4) / 1.2) * smooth((7.5 - n) / 3.0)
        if a <= 0.01: continue
        k = 1
        while k * d <= min(RIM_KM - 500, 1.42 * Rv):                      # the rim has its own line and label: no ring within 500 km of it
            key = round(k * d, 3); out[key] = max(out.get(key, 0.0), a); k += 1
    return out
dyn = []

def view_text(Rv):
    if Rv >= RIM_KM: return 'The whole Earth around Hargeisa'
    w = 2 * Rv; w = round(w, -1) if w < 1000 else round(w, -2) if w < 10000 else round(w, -3) if w < 30000 else round(w, -3)
    return f'This view is {w:,.0f} km wide'

def fade_in_out(t, a, b, f=0.4):
    return smooth((t - a) / f) * smooth((b - t) / f) if b < 900 else smooth((t - a) / f)

def draw_frame(i):
    t = i / FPS; Rv = view_km(t); Rm = Rv * 1000; km_in = Rv / (WIN / 2)
    ax.set_xlim(-Rm, Rm); ax.set_ylim(-Rm, Rm)
    for a in dyn: a.remove()
    dyn.clear()
    shown = []                                                                   # [text, page box] of everything that is read, for the checks
    boxes = []                                                                   # page boxes that a ring label must keep clear of
    to_pg = lambda x, y: (CXP + x / 1000 / km_in, CYP + y / 1000 / km_in)
    px0, py0 = CXP, CYP
    for f in fade:
        if f['kind'] == 'circle': ext_in = max(f['bbox']) / 1000 / km_in                                 # how far from the centre (inches, along an axis) the shape reaches
        else: ext_in = max(abs(f['x']) / 1000 / km_in + max(abs(f['rel'][0]), abs(f['rel'][2])), abs(f['y']) / 1000 / km_in + max(abs(f['rel'][1]), abs(f['rel'][3])))     # dot and label together
        a = smooth((5.15 - ext_in) / 0.5)                                                                 # 1 while it lies 0.75 in or more inside the edge of the window, 0 at 0.25 in
        for art in f['arts']: art.set_visible(a > 0.004)
        if a > 0.004:
            if f['kind'] == 'city': f['arts'][0].set_alpha(a * f['a_ray']); f['arts'][1].set_alpha(a); f['arts'][2].set_alpha(a); f['arts'][3].set_alpha(a)
            elif f['kind'] == 'pole': f['arts'][0].set_alpha(a); f['arts'][1].set_alpha(a)
            else: f['pol'].set_facecolor((*matplotlib.colors.to_rgb(TEAL), 0.22 * a)); f['pol'].set_edgecolor((*matplotlib.colors.to_rgb(TEAL), 0.9 * a))
        f['alpha'] = a
        if a > 0.3 and f['kind'] != 'circle':
            dx, dy = to_pg(f['x'], f['y']); r = f['rel']; boxes.append([dx + r[0], dy + r[1], dx + r[2], dy + r[3]])
            for tx in f['texts']: shown.append(tx)
    boxes.append([px0 + HG_OFF[0], py0 + HG_OFF[1] - h_hg, px0 + HG_OFF[0] + w_hg, py0 + HG_OFF[1]]); boxes.append([px0 - 0.09, py0 - 0.09, px0 + 0.09, py0 + 0.09]); shown.append(hg_txt)
    for f in fade:
        if f['kind'] == 'city' and f['alpha'] > 0.3: dx, dy = to_pg(f['x'], f['y']); boxes.append([dx - 0.08, dy - 0.08, dx + 0.08, dy + 0.08])
    # rings and their labels
    placed_rings = []; rs = ring_set(Rv)
    for d_km in sorted(rs):
        a = rs[d_km]; c = Circle((0, 0), d_km * 1000, fc='none', ec=TEAL, lw=0.85, alpha=0.8 * a, zorder=3); ax.add_patch(c); dyn.append(c)
    for d_km in sorted(rs, reverse=True):
        a = rs[d_km]
        if a < 0.5: continue
        th = math.radians(RING_BEARING); s = f'{d_km:,.0f} km'; w = ring_w(s); x, y = d_km * 1000 * math.sin(th), d_km * 1000 * math.cos(th)
        cx, cy = to_pg(x, y)
        if abs(cx - CXP) + w / 2 > WIN / 2 - 0.12 or abs(cy - CYP) + RING_H / 2 > WIN / 2 - 0.12: continue
        b = [cx - w / 2, cy - RING_H / 2, cx + w / 2, cy + RING_H / 2]
        if any(not (b[2] + 0.04 <= q[0] or q[2] + 0.04 <= b[0] or b[3] + 0.03 <= q[1] or q[3] + 0.03 <= b[1]) for q in boxes + placed_rings): continue
        placed_rings.append(b); t_ = ax.text(x, y, s, ha='center', va='center', fontsize=FS_RING, color=TEAL, alpha=min(1.0, a * 1.1), zorder=8, path_effects=halo(2.4)); dyn.append(t_); shown.append(t_)
    if (RIM_M - 0.5 * km_in * 1000) * 0.7071 + 0.45 * km_in * 1000 < Rm * 0.93:                  # the rim label, inside the edge of the disc
        th = math.radians(RING_BEARING); rr = RIM_M - 0.50 * km_in * 1000; s = f'{RIM_KM:,.0f} km'; w = ring_w(s)
        cx, cy = to_pg(rr * math.sin(th), rr * math.cos(th)); b = [cx - w / 2, cy - RING_H / 2, cx + w / 2, cy + RING_H / 2]
        if not any(not (b[2] + 0.04 <= q[0] or q[2] + 0.04 <= b[0] or b[3] + 0.03 <= q[1] or q[3] + 0.03 <= b[1]) for q in boxes + placed_rings):
            t_ = ax.text(rr * math.sin(th), rr * math.cos(th), s, ha='center', va='center', fontsize=FS_RING, color=TEAL, zorder=8, path_effects=halo(2.4)); dyn.append(t_); shown.append(t_)
    t_view.set_text(view_text(Rv))
    for tx, (a, b, _) in zip(cap_txt, caps): tx.set_alpha(fade_in_out(t, a, b))
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[..., :3].copy(), Rv, shown

def check_layout(shown, Rv, i):
    """texts that are read: inside the window with a margin, not touching each other; the title, subtitle and bottom lines inside the page margins"""
    rr = fig.canvas.get_renderer(); items = []
    for tx in shown:
        bb = tx.get_window_extent(rr); b = [bb.x0 / DPI, bb.y0 / DPI, bb.x1 / DPI, bb.y1 / DPI]
        assert b[0] > 0.08 and b[2] < PW - 0.08 and b[1] > WIN_Y0 + 0.04 and b[3] < WIN_Y1 - 0.04, ('label outside the window', i, tx.get_text(), b)
        items.append((tx.get_text(), b))
    for j in range(len(items)):
        for k in range(j + 1, len(items)):
            a, b = items[j][1], items[k][1]; assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], ('labels overlap', i, items[j][0], items[k][0])
    for tx in (t_kick, t_title, t_sub, t_view, t_src, t_src2) + tuple(c for c, (a, b, _) in zip(cap_txt, caps) if a - 0.5 < i / FPS < (b if b < 900 else 1e9)):
        bb = tx.get_window_extent(rr); assert bb.x0 / DPI > 0.3 and bb.x1 / DPI < PW - 0.3 and bb.y0 / DPI > 0.05, ('text outside the page margins', i, tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)

# ---------------------------------------------------------------- run
KEY_T = [0.5, 6.0, 9.0, 12.0, 14.5, 17.0, 20.0, 22.0, 25.9]
key_ids = [min(int(round(t * FPS)), N_FRAMES - 1) for t in KEY_T]
writer = None; t_run = time.time(); key_imgs = {}; cam = []
if not PREVIEW:
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(str(MP4), (W_PX, H_PX), fps=FPS, codec='libx264', pix_fmt_in='rgb24', pix_fmt_out='yuv420p', quality=None, macro_block_size=1, ffmpeg_log_level='error',
                                         output_params=['-crf', '17', '-preset', 'medium', '-movflags', '+faststart'])
    writer.send(None)
radii = []
for i in range(N_FRAMES):
    if PREVIEW and i not in key_ids: continue
    fr, Rv, shown = draw_frame(i); radii.append(Rv)
    check_layout(shown, Rv, i)
    if i in key_ids: key_imgs[i] = fr
    if writer is not None: writer.send(fr.tobytes())
if writer is not None: writer.close()
print(f'{len(key_imgs) if PREVIEW else N_FRAMES} frames drawn and checked in {time.time() - t_run:.0f} s', flush=True)
from PIL import Image
sheet = Image.new('RGB', (3 * 540, 3 * 675), (240, 233, 223))
for n, i in enumerate(key_ids): sheet.paste(Image.fromarray(key_imgs[i]).resize((540, 675), Image.LANCZOS), ((n % 3) * 540, (n // 3) * 675))
sheet.save(KEYS); Image.fromarray(key_imgs[key_ids[-1]]).save(LAST)
if not PREVIEW: np.savez_compressed(DATA / 'check_frames.npz', ids=np.array(key_ids), frames=np.stack([key_imgs[i] for i in key_ids]))          # the frames as drawn, for check_video.py
if PREVIEW: raise SystemExit

# ---------------------------------------------------------------- tables
cam_rows = [(s, round(view_km(float(s)), 1), round(2 * view_km(float(s)), 1), view_text(view_km(float(s)))) for s in range(0, int(SECONDS) + 1)]
with open(OUT / 'Hargeisa_Zoom_Out_Camera.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['second', 'half_width_km', 'width_km', 'text_on_screen']); w.writerows(cam_rows)
appear_t = {}
for f in fade:
    if f['kind'] == 'circle': continue
    for i in range(N_FRAMES):
        km_in_ = view_km(i / FPS) / (WIN / 2)
        ext_in = max(abs(f['x']) / 1000 / km_in_ + max(abs(f['rel'][0]), abs(f['rel'][2])), abs(f['y']) / 1000 / km_in_ + max(abs(f['rel'][1]), abs(f['rel'][3])))
        if smooth((5.15 - ext_in) / 0.5) >= 0.99: appear_t[f['name']] = round(i / FPS, 2); break
(OUT / 'Hargeisa_Zoom_Out_Key_numbers.json').write_text(json.dumps(dict(
    frames=N_FRAMES, fps=FPS, seconds=SECONDS, size_px=[W_PX, H_PX], zoom_seconds=[T_HOLD0, T_HOLD0 + T_ZOOM], start_width_km=2 * R0_KM, end_half_width_km=round(REND_KM, 1), rim_km=RIM_KM, centre=P['centre'], sphere_radius_km=R / 1000,
    ring_spacings_km=SPACINGS, circle_radius_km=500, circles=[dict(distance_km=float(c['distance_km']), bearing_deg=float(c['bearing_deg']), stretch=float(c['measured_stretch'])) for c in circ], seconds_when_a_city_is_fully_visible=appear_t,
    captions=[dict(from_s=a, to_s=(b if b < 900 else SECONDS), text=s) for a, b, s in caps]), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('video:', MP4.name, f'{MP4.stat().st_size / 1e6:.1f} MB,', f'{SECONDS:.1f} s at {FPS} fps')
