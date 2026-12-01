"""#30DayMapChallenge 2026 | Day 30: Pen and paper | A sea chart of the Gulf of Aden, drawn in the manner of the old pen charts. Version 1.

A page of parchment with the coast in ink, the names of 20 coastal towns written at right angles to the coast (red ink for the towns of more than 200,000 people), the names of the seas, two compass roses with 16 rhumb lines each
(on this Mercator chart a straight line is a line of constant compass bearing), a graduated frame in degrees, and a scale bar. It is drawn by code from Natural Earth, not by hand: every line wobbles by up to 1.7 km (chart_lib.wobble) so that it looks like pen.
Reads data/ (prepare_chart.py, validate_chart.py): land_frame.geojson, places_frame.csv, validation_log.json. No downloads. Needs numpy and matplotlib, and the macOS system font Bradley Hand Bold for the lettering.
Writes outputs/Gulf_Of_Aden_Chart_Day30_Pen_And_Paper_v1.png and Gulf_Of_Aden_Chart_Key_numbers.json.
Optional MAP_DPI (default 300 = 3600 x 4200 px; 600 and 1200 give 7200 x 8400 and 14400 x 16800 px). MAP_PREVIEW=1 with MAP_PREVIEW_OUT draws a draft before the checks have run (never used for the packaged files)."""
import csv, hashlib, json, math, os, re, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import font_manager as fm
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle, Polygon, Circle
from matplotlib.path import Path as MPath
sys.path.insert(0, str(Path(__file__).resolve().parent)); import chart_lib as L

ROOT = Path(__file__).resolve().parent; DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'; OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'; assert DPI in (100, 300, 600, 1200), DPI
OUT = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUTPUT / f"Gulf_Of_Aden_Chart_Day30_Pen_And_Paper_v1{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAPER, SEA, LAND, INK, MUTED, TEAL, RED, TERRA = '#F3E9D2', '#E4E4CF', '#EEDFBC', '#1B2530', '#6A6556', '#1E788A', '#B5342A', '#C05436'
if not PREVIEW:
    V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6
    assert all(hashlib.sha256((DATA / n).read_bytes()).hexdigest() == h for n, h in V['data_sha256'].items()), 'the data changed after the checks: run validate_chart.py again'
HAND = Path('/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf'); assert HAND.exists(), 'macOS font Bradley Hand Bold not found'
hand = lambda size: fm.FontProperties(fname=str(HAND), size=size)
W, H, sc = L.PAGE_W, L.PAGE_H, DPI / 300
fig = plt.figure(figsize=(12, 14), dpi=DPI, facecolor=PAPER); plt.rcParams['font.family'] = 'DejaVu Sans'
A = fig.add_axes([0, 0, 1, 1]); A.set_xlim(0, W); A.set_ylim(H, 0); A.set_axis_off()
texts = []                                                                                                 # (Text, kind) for the layout checks
def T(x, y, s, fp=None, color=INK, z=20, **kw):
    kw.setdefault('va', 'center'); t = A.text(x, y, s, color=color, zorder=z, **({'fontproperties': fp} if fp else {}), **kw); return t
rng = np.random.default_rng(30)

# ---------------------------------------------------------------- the parchment: soft blotches, grain, a darker rim, a few fibres
def smooth_noise(h, w, ch, cw, seed, amp):
    r = np.random.default_rng(seed).normal(size=(ch, cw)); ys, xs = np.linspace(0, ch - 1, h), np.linspace(0, cw - 1, w)
    t = np.array([np.interp(xs, np.arange(cw), row) for row in r]); return amp * np.array([np.interp(ys, np.arange(ch), t[:, j]) for j in range(w)]).T
h0, w0 = 1050, 900; base = np.array([int(PAPER[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
n = smooth_noise(h0, w0, 36, 30, 1, 0.020) + smooth_noise(h0, w0, 210, 180, 2, 0.010) + np.random.default_rng(3).normal(size=(h0, w0)) * 0.006
yy, xx = np.mgrid[0:h0, 0:w0]; rim = ((xx / w0 - 0.5) ** 2 + (yy / h0 - 0.5) ** 2) / 0.5; img = np.clip(base[None, None, :] * (1 - 0.10 * rim ** 2.2)[..., None] + n[..., None] * np.array([1.0, 1.0, 1.15]), 0, 1)
A.imshow(img, extent=(0, W, H, 0), interpolation='bilinear', zorder=0, aspect='auto'); A.set_xlim(0, W); A.set_ylim(H, 0)
fx, fy = rng.uniform(0, W, 1600), rng.uniform(0, H, 1600); fa, fl = rng.uniform(0, np.pi, 1600), rng.uniform(14, 60, 1600)
A.add_collection(LineCollection([[(x, y), (x + l * np.cos(a), y + l * np.sin(a))] for x, y, a, l in zip(fx, fy, fa, fl)], colors='#8A7A55', linewidths=0.25, alpha=0.10, zorder=1))

# ---------------------------------------------------------------- data in page pixels
land = json.loads((DATA / 'land_frame.geojson').read_text(encoding='utf-8'))['features']; rings = []
for f in land:
    g = f['geometry']
    for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']): x, y = L.to_px(*np.array(poly[0], float).T); rings.append(np.column_stack([x, y]))
places = [r for r in csv.DictReader(open(DATA / 'places_frame.csv', newline='', encoding='utf-8')) if r['drawn'] == '1']
clip = Rectangle((L.CX0, L.CY0), L.CW, L.CH, transform=A.transData); ring_paths = [MPath(r) for r in rings]
on_land = lambda p: any(rp.contains_point(p) for rp in ring_paths)
A.add_patch(Rectangle((L.CX0, L.CY0), L.CW, L.CH, facecolor=SEA, edgecolor='none', zorder=2))
maxdisp = [0.0]
def ink(P, seed, lw=1.4, color=INK, amp=L.WOBBLE_AMP, z=10, vary=0.35, alpha=1.0, clipit=True, step=3.0):
    """A pen line: the points densified, wobbled, drawn as segments whose width swells and thins."""
    P = L.densify(P, step); Q = L.wobble(P, seed, amp); maxdisp[0] = max(maxdisp[0], float(np.hypot(*(Q - P).T).max())); s = L.arclen(Q); r = np.random.default_rng(seed + 7); ph = r.uniform(0, 6.3, 2)
    w = lw * (1 + vary * np.sin(2 * np.pi * s / 230 + ph[0]) + 0.6 * vary * np.sin(2 * np.pi * s / 71 + ph[1]))
    lc = LineCollection(np.stack([Q[:-1], Q[1:]], axis=1), linewidths=w[:-1], colors=color, alpha=alpha, capstyle='round', joinstyle='round', zorder=z)
    A.add_collection(lc); lc.set_clip_path(clip) if clipit else None; return Q

# ---------------------------------------------------------------- coast: a wash on the sea side, the land, the ink
for k, rg in enumerate(rings):
    for lw, al in ((17, 0.05), (11, 0.07), (6, 0.10)):
        ln = A.plot(rg[:, 0], rg[:, 1], color=TEAL, lw=lw, alpha=al, solid_capstyle='round', zorder=3)[0]; ln.set_clip_path(clip)
for rg in rings:
    p = Polygon(rg, closed=True, facecolor=LAND, edgecolor='none', zorder=4); A.add_patch(p); p.set_clip_path(clip)
# ---------------------------------------------------------------- rhumb lines from two compass roses
roses = [(*[float(v) for v in L.to_px(r[0], r[1])], float(L.SX * math.radians(r[2]))) for r in L.ROSES]; rhumb = []
for ri, (cx, cy, rr) in enumerate(roses):
    for k in range(16):
        th = math.radians(k * 22.5); d = np.array([math.sin(th), -math.cos(th)]); main = k % 2 == 0
        P = np.array([[cx, cy] - d * 6000, [cx, cy] + d * 6000]); ink(P, 100 + 20 * ri + k, lw=0.55 if main else 0.45, color=INK if main else TEAL, amp=1.0, z=6, vary=0.1, alpha=0.50 if main else 0.55, step=8.0); rhumb.append((ri, k * 22.5))
for k, rg in enumerate(rings):
    ink(rg, 500 + k, lw=1.6, z=10); ink(rg, 900 + k, lw=0.6, z=9, alpha=0.5)                       # the coast, drawn twice as a sketch is

# ---------------------------------------------------------------- compass roses
def rose(cx, cy, rr, seed, big):
    for f_, wd in ((0.50, 0.9), (0.54, 0.5)):
        th = np.linspace(0, 2 * np.pi, 200); ink(np.column_stack([cx + rr * f_ * np.cos(th), cy + rr * f_ * np.sin(th)]), seed + int(f_ * 100), lw=wd, z=12, amp=0.6, clipit=False, step=5.0)
    for k in range(16):
        a = math.radians(k * 22.5 - 90); tip = rr * (1.0 if k % 4 == 0 else 0.80 if k % 2 == 0 else 0.60); half = math.radians(11.25); bl, br = rr * 0.17, rr * 0.17
        t = np.array([cx + tip * math.cos(a), cy + tip * math.sin(a)]); b1 = np.array([cx + bl * math.cos(a - half), cy + bl * math.sin(a - half)]); b2 = np.array([cx + br * math.cos(a + half), cy + br * math.sin(a + half)]); c = np.array([cx, cy])
        for tri, fc in (((t, b1, c), INK if k % 4 else TERRA), ((t, b2, c), PAPER)):
            A.add_patch(Polygon(L.wobble(np.array(tri + (tri[0],)), seed + k, 0.5)[:3], closed=True, facecolor=fc, edgecolor=INK, lw=0.6, zorder=13))
    A.add_patch(Circle((cx, cy), rr * 0.045, facecolor=PAPER, edgecolor=INK, lw=0.6, zorder=14))
    T(cx, cy - rr * 1.12, 'N', hand(17 if big else 12), z=15, ha='center')
for ri, (cx, cy, rr) in enumerate(roses): rose(cx, cy, rr * (0.92 if ri == 0 else 0.95), 300 + 40 * ri, ri == 1)

# ---------------------------------------------------------------- town names at right angles to the coast
fig.canvas.draw(); rnd = fig.canvas.get_renderer(); halo = [pe.withStroke(linewidth=3.2, foreground=PAPER)]
def ext(t): bb = t.get_window_extent(rnd); return (bb.x0 / sc, H - bb.y1 / sc, bb.x1 / sc, H - bb.y0 / sc)
hit = lambda a, b, pad=5: not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])
placed = [(L.CX0 - 3, L.CY0 - 3, L.CX0 + L.CW + 3, L.CY0 - 2)]                                                # keep-out: the chart edge is checked separately
for cx, cy, rr in roses: placed.append((cx - rr * 0.95, cy - rr * 0.95 - 40, cx + rr * 0.95, cy + rr * 0.95))
coast = np.vstack(rings); ring_of = np.concatenate([[i] * len(r) for i, r in enumerate(rings)]); start = np.cumsum([0] + [len(r) for r in rings])
labels = []; failed = []
for pl in sorted(places, key=lambda r: -int(r['pop_max'])):
    px, py = (float(v) for v in L.to_px(float(pl['lon']), float(pl['lat']))); i = int(np.argmin(np.hypot(coast[:, 0] - px, coast[:, 1] - py))); ri = ring_of[i]; lo, n_ = start[ri], len(rings[ri]); j = i - lo
    t = rings[ri][(j + 4) % n_] - rings[ri][(j - 4) % n_]; t = t / np.hypot(*t); nrm = np.array([-t[1], t[0]])
    if not on_land(coast[i] + 8 * nrm): nrm = -nrm
    big = int(pl['pop_max']) >= 200000; col = RED if big else INK; found = None
    for size in (13.5, 12, 10.5):                                                     # the largest size first; the name leaves the coast at a right angle, or a little off it, on the land side or on the sea side
        for dev in (0, 28, -28, 50, -50):
            for side in (1, -1):
                c_, s_ = math.cos(math.radians(dev)), math.sin(math.radians(dev)); n0 = side * nrm; n2 = np.array([c_ * n0[0] - s_ * n0[1], s_ * n0[0] + c_ * n0[1]])
                ang = math.degrees(math.atan2(-n2[1], n2[0])); flip = ang > 90 or ang < -90; rot = ang + 180 if flip else ang; rot = (rot + 180) % 360 - 180
                tx = A.text(px + 9 * n2[0], py + 9 * n2[1], pl['name'], fontproperties=hand(size), color=col, rotation=rot, rotation_mode='anchor', ha='right' if flip else 'left', va='center', zorder=22, path_effects=halo)
                e = ext(tx); inside = L.CX0 + 8 <= e[0] and e[2] <= L.CX0 + L.CW - 8 and L.CY0 + 8 <= e[1] and e[3] <= L.CY0 + L.CH - 8
                if inside and not any(hit(e, b) for b in placed): found = (tx, e, side, size, dev); break
                tx.remove()
            if found: break
        if found: break
    if not found: failed.append(pl['name']); continue
    tx, e, side, size, dev = found; placed.append(e); texts.append((tx, 'town')); labels.append({'name': pl['name'], 'red': big, 'side': 'land' if side == 1 else 'sea', 'size': size, 'degrees_off_the_right_angle': dev})
    A.add_patch(Circle((px, py), 9 if big else 7, facecolor=RED if big else INK, edgecolor=PAPER, lw=0.9, zorder=21))
assert not failed, f'no room for: {failed}'

# ---------------------------------------------------------------- names of the seas, letter by letter
def spaced(s): return '   '.join(' '.join(w) for w in s.split(' '))
SEAS = [('Gulf of Aden', 49.2, 12.75, 9.0, 23, TEAL), ('Arabian Sea', 53.0, 10.6, 18.0, 20, TEAL), ('Red Sea', 41.75, 16.0, -48.0, 15, TEAL)]
for name, lon, lat, ang, size, col in SEAS:                                                                  # the name is moved along its line, or made smaller, until it is clear of the towns and wholly on the sea
    found = None
    for sz in (size, size - 2, size - 4):
        for dlon in (0, -0.4, 0.4, -0.8, 0.8, -1.2, 1.2):
            x, y = (float(v) for v in L.to_px(lon + dlon * math.cos(math.radians(ang)), lat + dlon * math.sin(math.radians(ang))))
            tx = A.text(x, y, spaced(name), fontproperties=hand(sz), color=col, rotation=ang, rotation_mode='anchor', ha='center', va='center', zorder=18, alpha=0.9); e = ext(tx)
            half = (e[2] - e[0]) / 2 / max(math.cos(math.radians(ang)), 0.3) * 0.92; along = [(x + f * half * math.cos(math.radians(ang)), y - f * half * math.sin(math.radians(ang))) for f in np.linspace(-1, 1, 9)]
            if not any(hit(e, b, 3) for b in placed) and not any(on_land(q) for q in along): found = (tx, e); break
            tx.remove()
        if found: break
    assert found, ('no room for the sea name', name); placed.append(found[1]); texts.append((found[0], 'sea'))

# ---------------------------------------------------------------- graduated frame, ruled
GR = 34; C0, C1 = (L.CX0, L.CY0), (L.CX0 + L.CW, L.CY0 + L.CH)
def band(p0, p1, vertical, k): A.add_patch(Rectangle(p0, p1[0] - p0[0], p1[1] - p0[1], facecolor=INK if k % 2 == 0 else PAPER, edgecolor=INK, lw=0.8, zorder=24))
lons = list(range(int(L.LON0), int(L.LON1) + 1)); lats = list(range(int(L.LAT0), int(math.floor(L.LAT1)) + 1)) + [L.LAT1]
for k in range(len(lons) - 1):
    xa, xb = float(L.to_px(lons[k], 10)[0]), float(L.to_px(lons[k + 1], 10)[0]); band((xa, C0[1] - GR), (xb, C0[1]), False, k); band((xa, C1[1]), (xb, C1[1] + GR), False, k)
for k in range(len(lats) - 1):
    ya, yb = float(L.to_px(41, lats[k + 1])[1]), float(L.to_px(41, lats[k])[1]); band((C0[0] - GR, ya), (C0[0], yb), True, k); band((C1[0], ya), (C1[0] + GR, yb), True, k)
A.add_patch(Rectangle(C0, L.CW, L.CH, facecolor='none', edgecolor=INK, lw=1.3, zorder=25)); A.add_patch(Rectangle((C0[0] - GR, C0[1] - GR), L.CW + 2 * GR, L.CH + 2 * GR, facecolor='none', edgecolor=INK, lw=1.6, zorder=25))
for lon in lons[::2]:
    x = float(L.to_px(lon, 10)[0]); texts.append((T(x, C0[1] - GR - 26, f'{lon}°E', hand(12), ha='center'), 'frame')); texts.append((T(x, C1[1] + GR + 26, f'{lon}°E', hand(12), ha='center'), 'frame'))
for lat in lats[:-1][::2]:
    y = float(L.to_px(41, lat)[1]); texts.append((T(C0[0] - GR - 12, y, f'{lat}°N', hand(12), ha='right'), 'frame')); texts.append((T(C1[0] + GR + 12, y, f'{lat}°N', hand(12), ha='left'), 'frame'))

# ---------------------------------------------------------------- title, legend, scale bar, credits
fT = lambda *a, **k: texts.append((T(*a, **k), 'page'))
fT(W / 2, 92, '#30DAYMAPCHALLENGE 2026  ·  DAY 30  ·  PEN AND PAPER', ha='center', fontsize=11, fontweight='bold', color=TEAL)
fT(W / 2, 228, 'A sea chart of the Gulf of Aden', hand(44), ha='center')
fT(W / 2, 410, 'Drawn by code in the manner of the old pen charts: town names at right angles to the coast, rhumb lines from two compass roses', ha='center', fontsize=10, color=MUTED)
y0 = C1[1] + GR + 120; km = 100 / L.km_per_px(11.0)                                                         # a scale bar of three 100 km sections at 11 degrees north
for k in range(3): A.add_patch(Rectangle((L.CX0 + k * km, y0), km, 20, facecolor=INK if k % 2 == 0 else PAPER, edgecolor=INK, lw=0.9, zorder=24))
for k in range(4): fT(L.CX0 + k * km, y0 + 52, str(k * 100) + (' km' if k == 3 else ''), hand(12), ha='center')
fT(L.CX0, y0 + 108, 'scale at 11°N; larger toward the north', ha='left', fontsize=7.6, color=MUTED)
lx = 1420; ly = y0 + 10
A.add_patch(Circle((lx, ly + 5), 8, facecolor=RED, edgecolor=PAPER, lw=0.8, zorder=24)); fT(lx + 32, ly + 5, 'red ink: towns of more than 200,000 people', hand(14), ha='left')
A.add_patch(Circle((lx, ly + 62), 6, facecolor=INK, edgecolor=PAPER, lw=0.8, zorder=24)); fT(lx + 32, ly + 62, 'black ink: smaller towns on the coast', hand(14), ha='left')
A.plot([lx - 14, lx + 14], [ly + 119, ly + 119], color=INK, lw=0.8, zorder=24); A.plot([lx - 14, lx + 14], [ly + 129, ly + 129], color=TEAL, lw=0.8, zorder=24); fT(lx + 32, ly + 124, 'thin lines: fixed compass bearings, from the two roses', hand(14), ha='left')
CRED = ['Coast: Natural Earth land, 1:10 million. Towns: Natural Earth populated places, those within 12 km of the coast. Public domain; made with Natural Earth.',
        'Drawn by code, not by hand: every line wobbles by up to 2 km so that it looks like pen. The wobble is style, not survey: a chart to look at, not to sail by.',
        'Rhumb lines are straight lines of constant compass bearing on this Mercator chart: 16 from each of the two roses. Lettering: Bradley Hand.']
for i, s in enumerate(CRED): fT(L.CX0, 3990 + 48 * i, s, ha='left', fontsize=7.4, color=MUTED)

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); problems = []; assert maxdisp[0] <= 3.5, maxdisp
for t, kind in texts:
    e = ext(t); s = t.get_text()[:40]
    if not (60 <= e[0] and e[2] <= W - 60 and 40 <= e[1] and e[3] <= H - 40): problems.append(f'text near the page edge: {s!r} {e}')
    if re.search(r'Somali\w*|Ethiopia\w*|Djibouti\w*|Kenya\w*|Yemen\w*|Eritrea\w*|Oman\b|Saudi\w*|Sudan\w*', t.get_text()): problems.append(f'name of a country or area: {s!r}')
boxes = [(t.get_text()[:30], ext(t)) for t, k in texts]
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        if hit(boxes[i][1], boxes[j][1], 0): problems.append(f'two texts overlap: {boxes[i][0]!r} and {boxes[j][0]!r}')
if problems: print('\n'.join(problems)); raise SystemExit('layout checks failed: %d' % len(problems))
fig.savefig(OUT, dpi=DPI, facecolor=PAPER); print('saved', OUT, 'layout checks passed:', len(texts), 'texts; largest wobble', round(maxdisp[0], 2), 'px =', round(maxdisp[0] * L.km_per_px(11), 2), 'km')
if PREVIEW: raise SystemExit
(OUTPUT / 'Gulf_Of_Aden_Chart_Key_numbers.json').write_text(json.dumps({'towns_drawn': len(labels), 'towns_red': sum(l['red'] for l in labels), 'labels': labels, 'rhumb_lines': len(rhumb), 'largest_wobble_px': round(maxdisp[0], 3), 'largest_wobble_km_at_11N': round(maxdisp[0] * L.km_per_px(11), 3), 'km_per_px_at_11N': round(L.km_per_px(11), 5), 'scale_100km_px': round(km, 2), 'roses': L.ROSES, 'seas': [s[0] for s in SEAS], 'frame': [L.LON0, L.LON1, L.LAT0, L.LAT1]}, indent=1) + '\n', encoding='utf-8')
