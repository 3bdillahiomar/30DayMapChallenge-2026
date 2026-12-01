"""#30DayMapChallenge 2026 | Day 30: Pen and paper | How many times must the pen leave the paper? Version 1.

Every street and track that OpenStreetMap holds round Hargeisa (10,342 ways, 3,079 km) drawn as a pen would draw it: black ink, a thicker pen for the main roads. The red dots are the 10,992 points where an odd number of streets meet (T-junctions, dead ends, a few five-way junctions):
a pen that never retraces a line can only start or stop there, and every stroke has two ends, so at least 5,496 strokes are needed. prepare_pen.py built such a plan (5,496 strokes) and validate_pen.py replayed it.
It is drawn by code, not by hand. Reads data/ (prepare_pen.py, validate_pen.py) and the Day 21 ways.csv (the group of each way). No downloads. Needs numpy and matplotlib.
Writes outputs/Hargeisa_One_Pen_Day30_Pen_And_Paper_v1.png and Hargeisa_One_Pen_Key_numbers.json.
Optional MAP_DPI (default 300 = 3600 x 4200 px; 600 and 1200 give 7200 x 8400 and 14400 x 16800 px). MAP_PREVIEW=1 with MAP_PREVIEW_OUT draws a draft before the checks have run (never used for the packaged files)."""
import csv, hashlib, json, os, re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle, Circle

ROOT = Path(__file__).resolve().parent; DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'; OUTPUT.mkdir(exist_ok=True); D21 = ROOT.parent.parent / '21_openstreetmap' / 'Hargeisa_Street_Names_Package' / 'data'
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'; assert DPI in (100, 300, 600, 1200), DPI
OUT = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUTPUT / f"Hargeisa_One_Pen_Day30_Pen_And_Paper_v1{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', red='#C8102E')
if not PREVIEW:
    V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6
    assert all(hashlib.sha256((DATA / n).read_bytes()).hexdigest() == h for n, h in V['data_sha256'].items()), 'the data changed after the checks: run validate_pen.py again'
PL = json.loads((DATA / 'pen_log.json').read_text(encoding='utf-8')); Z = np.load(DATA / 'pen_plan.npz'); P, E, odd, frame = Z['P'], Z['E'], Z['odd'], Z['frame']
z = np.load(D21 / 'ways.npz'); off = z['off']; rows = list(csv.DictReader(open(D21 / 'ways.csv', newline='', encoding='utf-8'))); assert len(rows) == len(off) - 1 == 10342
G, S, N_ = PL['degrees'], PL['plan'], PL['fewest_strokes']; assert N_ == 5496 and G['odd_points'] == 10992 and G['degree_3'] == 9509 and G['dead_ends_1'] == 1468 and G['other_odd'] == 15
fmt = lambda v: f'{int(round(v)):,}'

# ---------------------------------------------------------------- page, in pixels of a 300 dpi page of 3600 x 4200
W, H, sc = 3600, 4200, DPI / 300
fig = plt.figure(figsize=(12, 14), dpi=DPI, facecolor=PAL['bg']); plt.rcParams['font.family'] = 'DejaVu Sans'
A = fig.add_axes([0, 0, 1, 1]); A.set_xlim(0, W); A.set_ylim(H, 0); A.set_axis_off(); texts = []
def T(x, y, s, color=PAL['ink'], **kw): kw.setdefault('va', 'center'); t = A.text(x, y, s, color=color, zorder=20, **kw); texts.append(t); return t
xmin, xmax, ymin, ymax = float(frame[:, 0].min()), float(frame[:, 0].max()), float(frame[:, 1].min()), float(frame[:, 1].max())
MX0, MY0, MW = 300, 380, 3000; k = MW / (xmax - xmin); MH = (ymax - ymin) * k
px = lambda a: MX0 + (a[..., 0] - xmin) * k; py = lambda a: MY0 + (ymax - a[..., 1]) * k
clip = Rectangle((MX0, MY0), MW, MH, transform=A.transData)

# ---------------------------------------------------------------- the streets: two pens
main, other = [], []
xy = z['xy']
for w in range(len(rows)):
    pts = np.column_stack([px(xy[off[w]:off[w + 1]]), py(xy[off[w]:off[w + 1]])]); (main if rows[w]['group'] == 'main road' else other).append(pts)
lc1 = LineCollection(other, colors=PAL['ink'], linewidths=0.30, zorder=3, capstyle='round', joinstyle='round'); lc2 = LineCollection(main, colors=PAL['ink'], linewidths=0.85, zorder=4, capstyle='round', joinstyle='round')
A.add_collection(lc1); A.add_collection(lc2); lc1.set_clip_path(clip); lc2.set_clip_path(clip)
ox, oy = px(P[odd]), py(P[odd]); inside = (ox >= MX0) & (ox <= MX0 + MW) & (oy >= MY0) & (oy <= MY0 + MH)
sct = A.scatter(ox[inside], oy[inside], s=2.4, c=PAL['red'], linewidths=0, zorder=6); n_dots = int(inside.sum())
A.add_patch(Rectangle((MX0, MY0), MW, MH, fill=False, edgecolor=PAL['ink'], lw=0.9, zorder=8))

# ---------------------------------------------------------------- title, key numbers, legend, credits
T(W / 2, 92, '#30DAYMAPCHALLENGE 2026  ·  DAY 30  ·  PEN AND PAPER', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
T(W / 2, 190, chr(0x200A).join('HOW MANY TIMES MUST THE PEN LEAVE THE PAPER?'), ha='center', fontsize=17, fontweight='bold')
T(W / 2, 290, f'Every street of Hargeisa in OpenStreetMap, drawn without lifting the pen or going over a line twice: at least {fmt(N_)} strokes', ha='center', fontsize=10.5, color=PAL['muted'])
by = MY0 + MH + 150; colw = MW / 3
BIG = [(fmt(10342), ['streets and tracks that touch the box,', f"{fmt(PL['graph']['total_length_km'])} km in all"], PAL['ink']),
       (fmt(G['odd_points']), ['red points where an odd number of streets meet:', f"{fmt(G['degree_3'])} T-junctions, {fmt(G['dead_ends_1'])} dead ends,", f"{G['other_odd']} others"], PAL['red']),
       (fmt(N_), ['strokes at least: each stroke has two ends.', f"In my plan the mean stroke is {fmt(S['length_m']['mean'])} m,", f"the median {fmt(S['length_m']['median'])} m"], PAL['ink'])]
for i, (num, lines, col) in enumerate(BIG):
    x = MX0 + i * colw + 6; T(x, by, num, ha='left', fontsize=34, fontweight='bold', color=col)
    for j, ln in enumerate(lines): T(x, by + 112 + 50 * j, ln, ha='left', fontsize=9, color=PAL['ink'])
ly = by + 330; A.plot([MX0, MX0 + 70], [ly, ly], color=PAL['ink'], lw=0.5, zorder=8); T(MX0 + 90, ly, 'street or track (one pen)', ha='left', fontsize=8.6)
A.plot([MX0 + 1000, MX0 + 1070], [ly, ly], color=PAL['ink'], lw=1.5, zorder=8); T(MX0 + 1090, ly, 'main road (a thicker pen)', ha='left', fontsize=8.6)
A.add_patch(Circle((MX0 + 2020, ly), 9, facecolor=PAL['red'], edgecolor='none', zorder=8)); T(MX0 + 2050, ly, 'the pen must start or stop here', ha='left', fontsize=8.6)
CRED = ['Streets: © OpenStreetMap contributors (ODbL): every way tagged highway that touches a 24 x 23 km box round Hargeisa, as on 18 November 2026 (Day 21 data). Lengths on a flat map projection.',
        'Method: a pen can only start or stop where an odd number of lines meet, so the fewest strokes is half the odd points. The plan (Euler circuit, Hierholzer) is in Hargeisa_One_Pen_Plan.svg.',
        'Drawn by code, not by hand. OpenStreetMap is incomplete and some roads are not joined where they should be: the count is for the map, not for the ground.']
for i, s in enumerate(CRED): T(MX0, 4010 + 48 * i, s, ha='left', fontsize=7.2, color=PAL['muted'])

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rnd = fig.canvas.get_renderer(); problems = []
ext = lambda t: (lambda bb: (bb.x0 / sc, H - bb.y1 / sc, bb.x1 / sc, H - bb.y0 / sc))(t.get_window_extent(rnd))
for t in texts:
    e = ext(t)
    if not (MX0 - 12 <= e[0] and e[2] <= MX0 + MW + 12 and 40 <= e[1] and e[3] <= H - 40): problems.append(f'text outside the grid width or the page: {t.get_text()[:40]!r} {[round(v) for v in e]}')
    if re.search(r'Somali\w*|Ethiopia\w*|Djibouti\w*|Kenya\w*|Yemen\w*|Eritrea\w*', t.get_text()): problems.append(f'name of a country or area: {t.get_text()[:40]!r}')
bx = [(t.get_text()[:30], ext(t)) for t in texts]
for i in range(len(bx)):
    for j in range(i + 1, len(bx)):
        a, b = bx[i][1], bx[j][1]
        if not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]): problems.append(f'two texts overlap: {bx[i][0]!r} and {bx[j][0]!r}')
if MY0 + MH + 150 - 70 < MY0 + MH + 20: problems.append('key numbers too close to the map')
if problems: print('\n'.join(problems)); raise SystemExit('layout checks failed: %d' % len(problems))
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg']); print('saved', OUT, 'layout checks passed:', len(texts), 'texts;', n_dots, 'red points inside the box;', len(main), 'main-road ways,', len(other), 'others')
if PREVIEW: raise SystemExit
(OUTPUT / 'Hargeisa_One_Pen_Key_numbers.json').write_text(json.dumps({'ways': 10342, 'main_road_ways': len(main), 'other_ways': len(other), 'odd_points': G['odd_points'], 'odd_points_drawn_inside_the_box': n_dots, 'dead_ends': G['dead_ends_1'], 'degree_3': G['degree_3'], 'other_odd': G['other_odd'], 'fewest_strokes': N_, 'plan': S, 'total_length_km': PL['graph']['total_length_km'], 'box_km': [round((xmax - xmin) / 1000, 2), round((ymax - ymin) / 1000, 2)]}, indent=1) + '\n', encoding='utf-8')
