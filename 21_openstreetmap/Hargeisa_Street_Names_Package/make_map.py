"""#30DayMapChallenge 2026 | Day 21: OpenStreetMap | Hargeisa's streets and their names in OpenStreetMap. Version 1.

Every road and street that OpenStreetMap holds in the box 43.95 to 44.17 E, 9.45 to 9.66 N (all ways tagged highway), drawn as it is: a way whose `name` tag is filled is drawn dark, every other way in terracotta.
Thicker lines are main roads (trunk, primary, secondary, tertiary). Nothing is estimated: it is the state of the database on 18 November 2026. No name in OpenStreetMap does not mean no name on the ground.
Reads data/ (made by prepare_data.py): ways.csv, ways.npz, streets_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Hargeisa_Street_Names_Day21_OpenStreetMap_v1.png, Hargeisa_Unnamed_Main_Roads.csv, Hargeisa_Street_Names.csv and Hargeisa_Street_Names_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, collections, json, math, os, re, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_Street_Names_Day21_OpenStreetMap_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, TERRA = PAL['ink'], PAL['terra']

z = np.load(DATA / 'ways.npz'); xy, off, frame = z['xy'].astype(float), z['off'], z['frame_xy'].astype(float)
rows = list(csv.DictReader(open(DATA / 'ways.csv', newline='', encoding='utf-8'))); slog = json.loads((DATA / 'streets_log.json').read_text(encoding='utf-8'))
assert len(rows) == len(off) - 1 == slog['ways'] and [int(r['id']) for r in rows] == [int(i) for i in z['way_id']]
named = np.array([r['name'] != '' for r in rows]); main = np.array([r['group'] == 'main road' for r in rows])
n_all, n_named = len(rows), int(named.sum()); share = 100 * n_named / n_all
lines = [xy[off[i]:off[i + 1]] for i in range(len(rows))]
BY = slog['by_group']; main_named, main_all = BY['main road']['named_ways'], BY['main road']['ways']; oth_named = BY['street']['named_ways'] + BY['other']['named_ways']; oth_all = BY['street']['ways'] + BY['other']['ways']
assert n_named == main_named + oth_named and n_all == main_all + oth_all

# ---------------------------------------------------------------- page: title band, the map window, the legend and source band
PW, PH = 12.0, 14.0
TOP_H, BOT = 1.45, 2.65
WIN_T = PH - TOP_H; WIN_H = WIN_T - BOT
S_KM = 2.4                                                                                           # kilometres a page inch stands for
CX, CY = (frame[:, 0].min() + frame[:, 0].max()) / 2, (frame[:, 1].min() + frame[:, 1].max()) / 2
XL, YL = (CX - PW / 2 * S_KM * 1000, CX + PW / 2 * S_KM * 1000), (CY - WIN_H / 2 * S_KM * 1000, CY + WIN_H / 2 * S_KM * 1000)
assert frame[:, 0].min() > XL[0] + 0.3 * S_KM * 1000 and frame[:, 0].max() < XL[1] - 0.3 * S_KM * 1000 and frame[:, 1].min() > YL[0] and frame[:, 1].max() < YL[1], 'the frame does not fit the window'
to_pg = lambda x, y: (PW / 2 + (x - CX) / 1000.0 / S_KM, BOT + WIN_H / 2 + (y - CY) / 1000.0 / S_KM)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([0, BOT / PH, 1, WIN_H / PH]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box')
panel = Polygon(frame, closed=True, fc=PAL['bg'], ec='none', zorder=1); ax.add_patch(panel)
def draw(idx, **kw):
    lc = LineCollection([lines[i] for i in idx], capstyle='round', joinstyle='round', **kw); lc.set_clip_path(panel); ax.add_collection(lc)
idx = lambda m: [i for i in range(n_all) if m[i]]
LW = dict(main_named=1.9, main_none=1.25, oth_named=1.0, oth_none=0.28)
draw(idx(~named & ~main), colors=TERRA, linewidths=LW['oth_none'], alpha=0.5, zorder=3)
draw(idx(~named & main), colors=TERRA, linewidths=LW['main_none'], alpha=0.95, zorder=4)
draw(idx(named & ~main), colors=INK, linewidths=LW['oth_named'], zorder=5)
draw(idx(named & main), colors=INK, linewidths=LW['main_named'], zorder=6)
ax.add_patch(Polygon(frame, closed=True, fc='none', ec=PAL['muted'], lw=0.9, zorder=9))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
halo = [pe.withStroke(linewidth=2.6, foreground=PAL['band'], alpha=0.92)]

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 21  ·  OPENSTREETMAP', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join("HARGEISA'S STREETS AND THEIR NAMES IN OPENSTREETMAP"), ha='center', fontsize=16.5, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, f'Every road and street in the city, as OpenStreetMap holds them on 18 November 2026. Dark lines have a name there: {n_named:,} of {n_all:,}, or {share:.1f} per cent.', ha='center', fontsize=10.2, color=PAL['muted'])

# ---------------------------------------------------------------- labels: the longest named streets, along their lines (a name is labelled once; spelling variants count as one)
keyof = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def label_text(name, name_en):
    """The text drawn for a name. Arabic script is not drawn (the plotting library does not shape it): a name with Arabic letters is drawn as its name:en tag when the way has one, otherwise as its Latin part; none left, no label."""
    if all(ord(c) <= 0x024F or not c.isalpha() and ord(c) < 0x0600 for c in name): return name
    if name_en: return name_en
    return re.sub(r'\s+', ' ', ''.join(c for c in name if ord(c) <= 0x024F)).strip(' /-')
tot = collections.defaultdict(float)
for r in rows:
    if r['name']: tot[r['name']] += float(r['length_in_box_m'])
name_en_of = {}
for r in rows:
    if r['name'] and r['name_en']: name_en_of.setdefault(r['name'], r['name_en'])
order = sorted(tot, key=lambda n: -tot[n]); labels = []; accepted = []; seen_keys = set()
fp = MPath(frame); inv = ax.transData.inverted()
def midpoint(i):
    P = lines[i]; seg = np.hypot(*(P[1:] - P[:-1]).T); c = np.concatenate([[0], np.cumsum(seg)]); h = c[-1] / 2; j = int(np.searchsorted(c, h)) - 1; j = max(0, min(j, len(seg) - 1))
    f = (h - c[j]) / seg[j] if seg[j] else 0.0; p = P[j] + f * (P[j + 1] - P[j]); d = P[j + 1] - P[j]
    return p, math.degrees(math.atan2(d[1], d[0]))
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
MAXL = 24
for name in order:
    if len(labels) >= MAXL: break
    text = label_text(name, name_en_of.get(name, ''))
    k = keyof(text)
    if not k or k in seen_keys: continue
    ways = [i for i, r in enumerate(rows) if r['name'] == name]; best = max(ways, key=lambda i: float(rows[i]['length_in_box_m']))
    if float(rows[best]['length_in_box_m']) < 700: continue                                           # too short to carry a label
    p, ang = midpoint(best)
    if not fp.contains_point(p): continue
    ang = ang + 180 if ang > 90 else ang - 180 if ang < -90 else ang
    x, y = to_pg(*p); t = T(x, y, text, ha='center', fontsize=6.6, fontweight='bold', rotation=ang, rotation_mode='anchor', path_effects=halo, zorder=12)
    bb = t.get_window_extent(rnd).expanded(1.03, 1.25); corners = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y0), (bb.x1, bb.y1), (bb.x0, bb.y1)])
    if not fp.contains_points(corners).all() or any(not (bb.x1 <= a.x0 or a.x1 <= bb.x0 or bb.y1 <= a.y0 or a.y1 <= bb.y0) for _, a, _ in accepted):
        t.remove(); continue
    accepted.append((name, bb, text)); labels.append(t); seen_keys.add(k)

# ---------------------------------------------------------------- legend, scale bar and sources (bottom band)
def swatch(x, y, colour, lw, alpha=1.0):
    pg.plot([x, x + 0.55], [y, y], color=colour, lw=lw, alpha=alpha, solid_capstyle='round', zorder=11)
rowy = BOT - 0.45
for j, (lab, col, lw, al) in enumerate((('main road with a name', INK, LW['main_named'], 1.0), ('main road with no name', TERRA, LW['main_none'], 0.95), ('street with a name', INK, LW['oth_named'], 1.0), ('street with no name', TERRA, 0.7, 0.7))):
    x0 = 0.68 + j * 2.7; swatch(x0, rowy, col, lw, al); T(x0 + 0.68, rowy, lab, fontsize=8.8)
T(0.68, BOT - 0.82, f'Main roads (trunk, primary, secondary, tertiary): {main_named:,} of {main_all:,} have a name. All other streets, including service roads and tracks: {oth_named:,} of {oth_all:,}.', fontsize=8.2, color=PAL['muted'])
SCALE_KM = 5.0; SB = SCALE_KM / S_KM; SCX, SCY = PW - 0.65 - SB, BOT - 1.18
pg.plot([SCX, SCX + SB], [SCY, SCY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SCX, SCX + SB): pg.plot([xx, xx], [SCY - 0.06, SCY + 0.06], color=INK, lw=1.1, zorder=11)
T(SCX + SB / 2, SCY + 0.17, f'{SCALE_KM:g} km', fontsize=8.6, ha='center'); T(0.68, BOT - 1.18, 'North is up.', fontsize=8.2, color=PAL['muted'])
SOURCES = (('Streets', f"© OpenStreetMap contributors. The data are available under the Open Database License (ODbL), openstreetmap.org/copyright. All ways tagged highway in the box 43.95 to 44.17 E, 9.45 to 9.66 N, "
                       f"from the Overpass API on 18 November 2026 (database time {slog['database_time'][11:16]} UTC)."),
           ('Note', 'No name in OpenStreetMap does not mean no name on the ground.'))
T(0.63, BOT - 1.55, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = BOT - 1.78
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last
fig.canvas.draw(); rnd = fig.canvas.get_renderer()

# the checks on the finished page
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
leg = [t for t in pg.texts if BOT - 1.3 < t.get_position()[1] < BOT - 0.3 and t not in labels]; lb = [(t.get_text(), t.get_window_extent(rnd)) for t in leg]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > 0.4 and lb[i][1].x1 / DPI < PW - 0.4, ('legend text outside the page margins', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('legend texts overlap', lb[i][0], lb[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'ways {n_all}, named {n_named} ({share:.2f} per cent); main roads {main_named} of {main_all}; labels drawn {len(labels)}: {[t for _, _, t in accepted]}')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Hargeisa_Unnamed_Main_Roads.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['osm_way_id', 'highway', 'ref', 'length_in_box_m', 'middle_latitude', 'middle_longitude', 'osm_link'])
    for r in sorted((r for r in rows if r['group'] == 'main road' and not r['name']), key=lambda r: -float(r['length_in_box_m'])):
        w.writerow([r['id'], r['highway'], r['ref'], r['length_in_box_m'], r['mid_lat'], r['mid_lon'], f"https://www.openstreetmap.org/way/{r['id']}"])
agg = collections.defaultdict(lambda: {'ways': 0, 'length': 0.0, 'classes': collections.Counter(), 'so': 0, 'en': 0, 'ar': 0})
for r in rows:
    if r['name']:
        a = agg[r['name']]; a['ways'] += 1; a['length'] += float(r['length_in_box_m']); a['classes'][r['highway']] += 1; a['so'] += r['name_so'] != ''; a['en'] += r['name_en'] != ''; a['ar'] += r['name_ar'] != ''
with open(OUTPUT / 'Hargeisa_Street_Names.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['name_as_tagged', 'ways', 'length_in_box_m', 'highway_classes', 'ways_with_name_so', 'ways_with_name_en', 'ways_with_name_ar', 'labelled_on_the_map'])
    lab = {n for n, _, _ in accepted}
    for n, a in sorted(agg.items(), key=lambda kv: (-kv[1]['length'], kv[0])):
        w.writerow([n, a['ways'], round(a['length'], 1), '; '.join(f'{k} {v}' for k, v in a['classes'].most_common()), a['so'], a['en'], a['ar'], n in lab])
(OUTPUT / 'Hargeisa_Street_Names_Key_numbers.json').write_text(json.dumps(dict(
    ways=n_all, ways_with_a_name=n_named, share_named_pct=round(share, 2), main_roads=main_all, main_roads_named=main_named, other_streets=oth_all, other_streets_named=oth_named, unnamed_main_roads=main_all - main_named,
    distinct_name_strings=len(agg), km_per_inch=S_KM, labels_drawn=[{'name_tag': n, 'text': t} for n, _, t in accepted], line_widths_pt=LW, database_time=slog['database_time']), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
