"""#30DayMapChallenge 2026 | Day 21: OpenStreetMap | Hargeisa's buildings in OpenStreetMap, May and June 2026. Version 1.

OpenStreetMap kept 14,470 buildings in the Hargeisa box until 24 May 2026. On that day 82,734 more were added, in 16 batches of edits (changesets) between 07:58 and 20:03 UTC; 46,542 of them were deleted again,
nearly all on 9 and 10 June. The map puts one dot, at its centre, for every building: dark for those already there on 23 May, teal for those added on 24 May that were still there on 27 July (the end of the data),
terracotta for those added on 24 May and deleted. Under the map, the number of buildings in the box from 15 April to 27 July, drawn from the exact times of the edits. Nothing is estimated and no editor is named.
The data say what was added and deleted and when, not why.
Reads data/ (made by prepare_data.py): buildings.csv, buildings_log.json, timeline.csv. No downloads. Needs only numpy and matplotlib.
Writes outputs/Hargeisa_Building_Surge_Day21_OpenStreetMap_v1.png, Hargeisa_Building_Changesets.csv and Hargeisa_Building_Surge_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, collections, json, math, os, textwrap
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_Building_Surge_Day21_OpenStreetMap_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK = PAL['ink']
COL = {'earlier_present': INK, 'added_kept': PAL['teal'], 'added_deleted': PAL['terra']}

rows = list(csv.DictReader(open(DATA / 'buildings.csv', newline='', encoding='utf-8'))); log = json.loads((DATA / 'buildings_log.json').read_text(encoding='utf-8'))
tl = [(datetime.strptime(r[0], '%Y-%m-%dT%H:%M'), int(r[1])) for r in list(csv.reader(open(DATA / 'timeline.csv')))[1:]]
C = log['classes']; n_old, n_kept, n_del = C['earlier_present'], C['added_kept'], C['added_deleted']; n_added = n_kept + n_del
pts = {c: np.array([[float(r['x_m']), float(r['y_m'])] for r in rows if r['class'] == c]) for c in COL}
assert [len(pts[c]) for c in ('earlier_present', 'added_kept', 'added_deleted')] == [n_old, n_kept, n_del]
t_add = [r['created'] for r in rows if r['class'] in ('added_deleted', 'added_kept')]; first_add, last_add = min(t_add)[11:16], max(t_add)[11:16]
d_main = [r['deleted'] for r in rows if r['class'] == 'added_deleted' and r['deleted'][:10] in ('2026-06-09', '2026-06-10')]; n_main = len(d_main)
first_del, last_del = min(d_main)[:16], max(d_main)[:16]
changesets = {r['creation_changeset'] for r in rows if r['class'] in ('added_deleted', 'added_kept')}
assert len(changesets) == log['creation_changesets_of_the_added']['count'] == 16
present_end = log['buildings_present_at']['2026-07-27T09:00:00']

# ---------------------------------------------------------------- page: title band, the map, the timeline, the legend and source band
PW, PH = 12.0, 14.0
TOP_H = 1.45
MX0, MW = 0.6, 10.8                                                                                   # the map: left edge and width, inches
XL, XR = -9500.0, 8000.0; MH = MW * 0.64                                                              # the shown part, local metres; the height follows from the width
YB = -5200.0; YT = YB + (XR - XL) * MH / MW
MY1 = PH - TOP_H - 0.1; MY0 = MY1 - MH                                                                # top and bottom of the map on the page
S_KM = (XR - XL) / 1000.0 / MW
outside = sum(int(((p[:, 0] < XL) | (p[:, 0] > XR) | (p[:, 1] < YB) | (p[:, 1] > YT)).sum()) for p in pts.values())
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(PAL['bg']); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
SZ = (0.0115 * 72) ** 2                                                                              # a dot is 0.0115 in square (about 19 m on the ground)
for c, al in (('added_deleted', 0.85), ('added_kept', 0.85), ('earlier_present', 1.0)):
    ax.scatter(pts[c][:, 0], pts[c][:, 1], s=SZ, marker='s', c=COL[c], alpha=al, linewidths=0, zorder={'added_deleted': 2, 'added_kept': 3, 'earlier_present': 4}[c])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
SB = 5.0 / S_KM; SBX = MX0 + MW - 0.35 - SB; SBY = MY0 + 0.38                                         # scale bar, 5 km, in a box inside the map at the lower right
pg.add_patch(Rectangle((SBX - 0.17, MY0 + 0.08), SB + 0.34, 0.66, fc=PAL['band'], ec='none', alpha=0.9, zorder=9))
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB / 2, SBY + 0.19, '5 km', fontsize=8.6, ha='center'); T(SBX, MY0 + 0.19, 'North is up.', fontsize=7.6, color=PAL['muted'])

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 21  ·  OPENSTREETMAP', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join("HARGEISA'S BUILDINGS IN OPENSTREETMAP, MAY AND JUNE 2026"), ha='center', fontsize=16.5, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, f'On 24 May {n_added:,} buildings were added in one day. {n_del:,} of them were deleted again, nearly all on 9 and 10 June.', ha='center', fontsize=10.2, color=PAL['muted'])

# ---------------------------------------------------------------- the timeline
CH_Y0, CH_H = MY0 - 2.62, 2.0
cx = fig.add_axes([(MX0 + 0.55) / PW, CH_Y0 / PH, (MW - 0.55) / PW, CH_H / PH]); cx.set_facecolor(PAL['band'])
xs = [tl[0][0]] + [t for t, _ in tl] + [datetime(2026, 7, 27, 9)]; ys = [tl[0][1]] + [n for _, n in tl] + [tl[-1][1]]
cx.step(xs, ys, where='post', color=INK, lw=1.6, zorder=3); cx.fill_between(xs, ys, step='post', color=PAL['rule'], alpha=0.55, zorder=2)
cx.set_xlim(datetime(2026, 4, 15), datetime(2026, 7, 27, 9)); cx.set_ylim(0, 112000)
cx.set_yticks([0, 50000, 100000]); cx.set_yticklabels(['0', '50,000', '100,000'], fontsize=8, color=PAL['muted'])
cx.xaxis.set_major_locator(mdates.MonthLocator()); cx.xaxis.set_major_formatter(mdates.DateFormatter('%-d %b')); cx.tick_params(axis='x', labelsize=8, colors=PAL['muted'], length=3); cx.tick_params(axis='y', length=0)
for sp in ('top', 'right', 'left'): cx.spines[sp].set_visible(False)
cx.spines['bottom'].set_color(PAL['muted']); cx.grid(axis='y', color=PAL['rule'], lw=0.5, zorder=0)
cx.annotate(f'24 May, {first_add} to {last_add} UTC:\n{n_added:,} buildings added', xy=(datetime(2026, 5, 24, 12), 97115), xytext=(datetime(2026, 4, 27), 99000), fontsize=8.4, fontweight='bold', color=INK, va='center', ha='left', arrowprops=dict(arrowstyle='-', color=PAL['muted'], lw=0.7))
cx.annotate(f'9 June {first_del[11:]} to 10 June {last_del[11:]} UTC:\n{n_main:,} deleted', xy=(datetime(2026, 6, 9, 22), 76000), xytext=(datetime(2026, 6, 14), 92000), fontsize=8.4, fontweight='bold', color=INK, va='center', ha='left', arrowprops=dict(arrowstyle='-', color=PAL['muted'], lw=0.7))
cx.text(datetime(2026, 7, 26), 56000, f'{present_end:,}', fontsize=8.4, fontweight='bold', color=INK, ha='right', va='bottom'); cx.text(datetime(2026, 5, 20), 17500, f"{log['buildings_present_at']['2026-05-23T23:59:59']:,}", fontsize=8.4, fontweight='bold', color=INK, ha='right', va='bottom')
T(MX0, CH_Y0 + CH_H + 0.18, 'Buildings in OpenStreetMap in the box, 15 April to 27 July 2026', fontsize=8.8, fontweight='bold')

# ---------------------------------------------------------------- legend and sources
LY = CH_Y0 - 0.62
for j, (c, lab) in enumerate((('earlier_present', f'already there on 23 May: {n_old:,}'), ('added_kept', f'added on 24 May, still there on 27 July: {n_kept:,}'), ('added_deleted', f'added on 24 May, deleted: {n_del:,}'))):
    x0 = 0.68 + (0, 3.1, 7.1)[j]; pg.add_patch(Rectangle((x0, LY - 0.07), 0.14, 0.14, fc=COL[c], ec='none', zorder=11)); T(x0 + 0.24, LY, lab, fontsize=8.8)
T(0.68, LY - 0.34, f'One square is one building, at its centre. Not drawn: {outside:,} buildings outside the frame (the box reaches beyond it) and 1 building created after 24 May. Times are UTC.', fontsize=8.0, color=PAL['muted'])
SOURCES = (('Buildings', "© OpenStreetMap contributors. The data are available under the Open Database License (ODbL), openstreetmap.org/copyright. Every edit to a way tagged building in the box 43.95 to 44.17 E, "
                         "9.45 to 9.66 N, from the ohsome API (HeiGIT), data to 27 July 2026; the building layer at each date was rebuilt from the edits and equals ohsome's own count at ten dates."),
           ('Note', 'The data say what was added and deleted and when, not why. No editor is named.'))
T(0.63, LY - 0.72, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = LY - 0.95
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.12, last
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
txts = [t for t in pg.texts if t.get_position()[1] < LY + 0.2 and t.get_position()[1] > LY - 0.5]; lb = [(t.get_text(), t.get_window_extent(rnd)) for t in txts]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > 0.4 and lb[i][1].x1 / DPI < PW - 0.4, ('legend text outside the page margins', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('legend texts overlap', lb[i][0], lb[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'old {n_old:,}, added kept {n_kept:,}, added deleted {n_del:,} ({n_main:,} on 9 to 10 June); outside the frame {outside:,}; creations {first_add} to {last_add}; main deletion {first_del} to {last_del}')

# ---------------------------------------------------------------- tables
cs = collections.defaultdict(lambda: {'created': 0, 'deleted': 0, 'first': '9', 'last': '0'})
for r in rows:
    if r['class'] in ('added_deleted', 'added_kept'):
        c = cs[r['creation_changeset']]; c['created'] += 1; c['deleted'] += r['class'] == 'added_deleted'; c['first'] = min(c['first'], r['created']); c['last'] = max(c['last'], r['created'])
with open(OUTPUT / 'Hargeisa_Building_Changesets.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['creation_changeset', 'first_building_added_utc', 'last_building_added_utc', 'buildings_added', 'deleted_later', 'still_there_on_27_July'])
    for k, v in sorted(cs.items(), key=lambda kv: kv[1]['first']): w.writerow([k, v['first'], v['last'], v['created'], v['deleted'], v['created'] - v['deleted']])
(OUTPUT / 'Hargeisa_Building_Surge_Key_numbers.json').write_text(json.dumps(dict(
    earlier_present=n_old, added=n_added, added_kept=n_kept, added_deleted=n_del, deleted_on_9_and_10_june=n_main, deleted_other_days=n_del - n_main, creation_changesets=len(changesets), first_added_utc=min(t_add), last_added_utc=max(t_add), first_main_deletion_utc=min(d_main), last_main_deletion_utc=max(d_main),
    present_at_the_end=present_end, not_drawn_outside_the_frame=outside, km_per_inch=S_KM, frame_local_metres={'x': [XL, XR], 'y': [YB, round(YT, 1)]}), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
