"""#30DayMapChallenge 2026 | Day 28: Feeling | Where people said they felt an earthquake. Version 1.

Every square of 10 km in which somebody answered the USGS question "Did You Feel It?" after an earthquake, in the frame of the Day 20 earthquake map (28 to 62 E, 5 S to 24 N, Lambert azimuthal equal-area centred on 45 E, 9.5 N, 345 km per inch).
One dot a square: its size is the number of answers (all earthquakes added up), its colour the strongest shaking anybody there reported (the USGS community intensity, on the Modified Mercalli scale); a hollow grey dot is a square where the only answers were "not felt".
Small crosses are the centres of the earthquakes that drew an answer in the frame (those centred inside it). Day 20 showed where the instruments recorded earthquakes and Day 24 where the instruments stand; this is the people.
It is a map of people who answered a web form, not of everybody who felt an earthquake: the subtitle says so. Thirteen earthquakes of 2011-2012 have only city-level answers; they are put in the square of the city (9 squares are drawn at the city's point). No country is named or tinted; seas and eight cities are named as on Day 20.
Reads data/ (prepare_felt.py, validate_felt.py) and inputs/base.npz (the Day 20 base). No downloads. Needs only numpy and matplotlib.
Writes outputs/Felt_Quakes_Day28_Feeling_v1.png, Felt_Quakes_Squares.csv, Felt_Quakes_Events.csv and Felt_Quakes_Key_numbers.json.
Optional MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). MAP_PREVIEW=1 with MAP_PREVIEW_OUT draws a draft before the checks have run (never used for the packaged files).
"""
import csv, json, math, os, re, shutil, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Circle, Polygon
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, IN, OUTPUT = ROOT / 'data', ROOT / 'inputs', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'
STEM = 'Felt_Quakes_Day28_Feeling_v1'
OUT = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
LAND, BORDER = '#E3DAC6', '#B7AD97'
INK = PAL['ink']
CLASSES = [('II-III', 'weak (II-III)', '#E8C06F'), ('IV', 'light (IV)', '#DB9C3F'), ('V', 'moderate (V)', '#C96A34'), ('VI', 'strong (VI)', '#A23C36'), ('VII+', 'very strong (VII or more)', '#43232D')]
COL = {k: c for k, _, c in CLASSES}
SIZES = [(1, 1, 7.0, '1'), (2, 9, 20.0, '2 to 9'), (10, 49, 52.0, '10 to 49'), (50, 10 ** 9, 120.0, '50 or more')]                      # answers in a square: from, to, dot area in points squared, label
def klass(cdi): r = int(math.floor(cdi + 0.5)); return 'I' if r <= 1 else 'II-III' if r <= 3 else 'IV' if r == 4 else 'V' if r == 5 else 'VI' if r == 6 else 'VII+'
def dot_size(n): return next(s for a, b, s, _ in SIZES if a <= n <= b)

L = json.loads((DATA / 'felt_log.json').read_text(encoding='utf-8'))
if not PREVIEW:
    V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6
z = np.load(IN / 'base.npz'); frame = z['frame_xy'].astype(float); F = np.load(DATA / 'felt.npz')
fx, fy, frep, fstr = F['x'], F['y'], F['reports'], F['strongest']; exy, ein = F['event_xy'], F['event_in_frame']
assert len(fx) == L['frame']['squares_with_a_report'] and int(frep.sum()) == L['frame']['reports']
Y0, Y1 = L['frame']['first_year'], L['frame']['last_year']

# ---------------------------------------------------------------- page: title band, the map window, the legend and source band (the layout of Day 20)
PW, PH = 12.0, 14.0
TOP_H, BOT = 1.45, 2.7
WIN_T = PH - TOP_H; WIN_H = WIN_T - BOT
S_KM = 345.0
CX, CY = (frame[:, 0].min() + frame[:, 0].max()) / 2, (frame[:, 1].min() + frame[:, 1].max()) / 2
XL, YL = (CX - PW / 2 * S_KM * 1000, CX + PW / 2 * S_KM * 1000), (CY - WIN_H / 2 * S_KM * 1000, CY + WIN_H / 2 * S_KM * 1000)
to_pg = lambda x, y: (PW / 2 + (x - CX) / 1000.0 / S_KM, BOT + WIN_H / 2 + (y - CY) / 1000.0 / S_KM)
seg = lambda a, off, keep=None: [a[off[i]:off[i + 1]] for i in range(len(off) - 1) if keep is None or keep[i]]
bc = z['border_class']
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([0, BOT / PH, 1, WIN_H / PH]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box')
panel = Polygon(frame, closed=True, fc=PAL['bg'], ec='none', zorder=1); ax.add_patch(panel)
def clipped(c):
    c.set_clip_path(panel); ax.add_collection(c)
clipped(PolyCollection(seg(z['land_xy'], z['land_off']), facecolors=LAND, edgecolors='none', zorder=2))
clipped(PolyCollection(seg(z['lake_xy'], z['lake_off']), facecolors=PAL['bg'], edgecolors='none', zorder=3))
clipped(LineCollection(seg(z['border_xy'], z['border_off'], bc == 0), colors=BORDER, linewidths=0.4, zorder=4))
clipped(LineCollection(seg(z['border_xy'], z['border_off'], bc > 0), colors=BORDER, linewidths=0.45, linestyles=[(0, (3.0, 2.2))], zorder=4))
clipped(LineCollection(seg(z['coast_xy'], z['coast_off']), colors=INK, linewidths=0.4, capstyle='round', joinstyle='round', zorder=5))
ax.add_patch(Polygon(frame, closed=True, fc='none', ec=PAL['muted'], lw=0.9, zorder=9))
# the centres of the earthquakes that drew an answer in the frame (only the centres inside the frame)
ax.scatter(exy[ein, 0], exy[ein, 1], marker='+', s=16, c=PAL['muted'], linewidths=0.6, alpha=0.75, zorder=5.5)
# the squares: large dots first, so that small ones stay visible on top
kl = np.array([klass(float(v)) for v in fstr]); order = np.argsort(-frep, kind='stable'); sizes = np.array([dot_size(int(n)) for n in frep])
notfelt = kl == 'I'
i_f = [i for i in order if not notfelt[i]]
ax.scatter(fx[i_f], fy[i_f], s=sizes[i_f], c=[COL[kl[i]] for i in i_f], edgecolors=PAL['band'], linewidths=0.35, alpha=0.92, zorder=7)
i_n = [i for i in order if notfelt[i]]
ax.scatter(fx[i_n], fy[i_n], s=sizes[i_n], facecolors='none', edgecolors='#8A8676', linewidths=0.7, zorder=6.5)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
halo = [pe.withStroke(linewidth=2.4, foreground=PAL['band'], alpha=0.85)]

# ---------------------------------------------------------------- names: seas and the eight places of Day 20 (Hargeisa marked)
labels = []
SEA = {'Red Sea': ('RED SEA', -42), 'Gulf of Aden': ('GULF OF ADEN', 8), 'Arabian Sea': ('ARABIAN SEA', 0), 'INDIAN OCEAN': ('INDIAN OCEAN', 0)}
for name, xy in zip(z['sea_names'], z['sea_xy']):
    txt, rot = SEA[str(name)]; x, y = to_pg(*xy)
    labels.append(T(x, y, ' '.join(txt), ha='center', fontsize=8.6, fontstyle='italic', color=PAL['teal'], rotation=rot, rotation_mode='anchor', alpha=0.95, path_effects=[pe.withStroke(linewidth=3.2, foreground=PAL['band'], alpha=0.9)]))
PLACE = {'Hargeisa': (0.13, -0.01, 'left', True), 'Addis Ababa': (-0.12, -0.17, 'right', False), 'Mogadishu': (0.10, -0.02, 'left', False), 'Nairobi': (-0.12, -0.16, 'right', False),
         'Khartoum': (0.10, 0.10, 'left', False), 'Sanaa': (0.11, 0.15, 'left', False), 'Salalah': (0.10, -0.12, 'left', False), 'Juba': (-0.10, -0.14, 'right', False)}
for name, xy in zip(z['place_names'], z['place_xy']):
    name = str(name); dx, dy, ha, bold = PLACE[name]; x, y = to_pg(*xy)
    if bold: pg.add_patch(Circle((x, y), 0.085, fc='none', ec=INK, lw=1.0, zorder=11))
    labels.append(T(x + dx, y + dy, name, ha=ha, fontsize=8.4 if bold else 7.4, fontweight='bold' if bold else 'normal', path_effects=halo))

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 28  ·  FEELING', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join('WHERE PEOPLE SAID THEY FELT AN EARTHQUAKE'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, f'Answers to the USGS question "Did You Feel It?", {Y0} to {Y1}, added up in squares of 10 km. People who answered, not all who felt it.', ha='center', fontsize=10.2, color=PAL['muted'])

# ---------------------------------------------------------------- legend, scale bar and sources (bottom band)
ROW1, ROW2 = BOT - 0.42, BOT - 0.86
T(0.63, ROW1, 'Strongest shaking reported', fontsize=9.2, fontweight='bold')
x = 3.05
for k, lab, col in CLASSES:
    pg.scatter([x], [ROW1], s=52, c=col, edgecolors=PAL['band'], linewidths=0.35, zorder=11); t = T(x + 0.14, ROW1, lab, fontsize=8.2); x += 0.14 + 0.085 * len(lab) + 0.26
T(0.63, ROW2, 'Answers in the square', fontsize=9.2, fontweight='bold')
x = 3.05
for a, b, s, lab in SIZES:
    pg.scatter([x], [ROW2], s=s, c='#C96A34', edgecolors=PAL['band'], linewidths=0.35, zorder=11); T(x + 0.16, ROW2, lab, fontsize=8.2); x += 0.16 + 0.085 * len(lab) + 0.34
pg.scatter([x + 0.1], [ROW2], s=20, facecolors='none', edgecolors='#8A8676', linewidths=0.7, zorder=11); T(x + 0.25, ROW2, 'only "not felt"', fontsize=8.2); x += 0.25 + 0.085 * 15 + 0.3
pg.scatter([x + 0.1], [ROW2], marker='+', s=16, c=PAL['muted'], linewidths=0.6, zorder=11); T(x + 0.25, ROW2, 'centre of an earthquake', fontsize=8.2)
SCALE_KM = 500.0; SB = SCALE_KM / S_KM; SCX, SCY = PW - 0.65 - SB, BOT - 1.22
pg.plot([SCX, SCX + SB], [SCY, SCY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SCX, SCX + SB): pg.plot([xx, xx], [SCY - 0.06, SCY + 0.06], color=INK, lw=1.1, zorder=11)
T(SCX + SB / 2, SCY + 0.17, f'{SCALE_KM:,.0f} km', fontsize=8.6, ha='center')
fetched = L['list']['request'][1][:10]; MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int(fetched[5:7]) - 1]
SOURCES = (('Reports', f"U.S. Geological Survey, \"Did You Feel It?\" (Wald and others, 2011), community intensity in squares of 10 km for every earthquake of the USGS catalogue with an answer, fetched {int(fetched[8:])} {MONTH} {fetched[:4]}. "
                       "The form is on the web and in a few languages: a blank area can mean no shaking or nobody who answered."),
           ('Base', 'Coast, borders, lakes, places and seas: Natural Earth 1:10m. Lambert azimuthal equal-area projection.'))
T(0.63, BOT - 1.42, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = BOT - 1.65
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last
fig.canvas.draw(); rnd = fig.canvas.get_renderer()

# ---------------------------------------------------------------- layout checks
leg = [t for t in pg.texts if BOT - 1.3 < t.get_position()[1] < BOT - 0.3]; lb = [(t.get_text(), t.get_window_extent(rnd)) for t in leg]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > 0.4 and lb[i][1].x1 / DPI < PW - 0.4, ('legend text outside the page margins', lb[i][0], lb[i][1].x1 / DPI)
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('legend texts overlap', lb[i][0], lb[j][0])
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
fp = MPath(frame); inv = ax.transData.inverted(); boxes = []
for t in labels:
    bb = t.get_window_extent(rnd).expanded(1.02, 1.1); corners = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y0), (bb.x1, bb.y1), (bb.x0, bb.y1)])
    assert fp.contains_points(corners).all(), f"the name {t.get_text()!r} leaves the frame"; boxes.append((t.get_text(), bb))
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i][1], boxes[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, f'the names {boxes[i][0]!r} and {boxes[j][0]!r} overlap'
for t in pg.texts:                                                                   # no country or unit is named anywhere on the page
    assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Tanzania\w*|Uganda\w*|Eritrea\w*|Djibouti\w*|Sudan\w*|Yemen\w*|Saudi|Oman\w*|Iran\w*)\b', t.get_text()), t.get_text()
assert set(np.unique(kl)) <= {'I', 'II-III', 'IV', 'V', 'VI', 'VII+'}
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'squares {len(fx):,} (only "not felt": {int(notfelt.sum())}); answers {int(frep.sum()):,}; earthquake centres drawn {int(ein.sum())}; last source line at {last:.2f} in')
if PREVIEW: raise SystemExit

# ---------------------------------------------------------------- tables
shutil.copyfile(DATA / 'cells.csv', OUTPUT / 'Felt_Quakes_Squares.csv'); shutil.copyfile(DATA / 'events_in_frame.csv', OUTPUT / 'Felt_Quakes_Events.csv')
Fr = L['frame']
(OUTPUT / 'Felt_Quakes_Key_numbers.json').write_text(json.dumps(dict(
    fetched=L['list']['request'][1], frame_lon_lat=L['frame_lon_lat'], events_in_the_list=L['list']['events'], events_without_a_10km_file=L['list']['events_without_a_10km_file'], squares_with_a_report=Fr['squares_with_a_report'], reports=Fr['reports'],
    events_with_a_report_in_the_frame=Fr['events_with_a_report_in_the_frame'], of_them_centred_in_the_frame=Fr['of_them_with_the_epicentre_in_the_frame'], squares_by_strongest_class=Fr['squares_by_strongest_class'], squares_with_one_report=Fr['squares_with_one_report'],
    squares_with_10_or_more=Fr['squares_with_10_or_more'], most_reports_in_one_square=Fr['most_reports_in_one_square'], squares_that_hold_half_of_the_reports=Fr['squares_that_hold_half_of_the_reports'], strongest=Fr['strongest'], first_year=Y0, last_year=Y1,
    events_by_year=Fr['events_by_year'], reports_by_year=Fr['reports_by_year'], top_events_by_reports_in_frame=L['top_events_by_reports_in_frame'], farthest_felt_in_frame=L['farthest_felt_in_frame'], places_30km=L['places_30km'], km_per_inch=S_KM), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
