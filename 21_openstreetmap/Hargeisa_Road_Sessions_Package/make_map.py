"""#30DayMapChallenge 2026 | Day 21: OpenStreetMap | When Hargeisa's roads were added to OpenStreetMap. Version 1.

Every road and street in the box 43.95 to 44.17 E, 9.45 to 9.66 N that OpenStreetMap holds (ways tagged highway, 18 November 2026), coloured by the burst of work in which it was created. A day is "busy" when at least 100
of today's roads were created on it; busy days 8 days or less apart form one burst; roads created on any other day are grey. Eight bursts account for 65 per cent of the roads. Thicker lines are main roads (trunk, primary,
secondary, tertiary). Under the map, the roads created in each month, coloured the same way. No editor is named. "Created" is the creation of the OpenStreetMap way: splitting a road makes new ways, so a road can carry the
date of a later edit that split an older one.
Reads data/ (made by prepare_data.py): roads.csv, street_ways.npz, bursts.csv, monthly.csv, roads_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Hargeisa_Road_Sessions_Day21_OpenStreetMap_v1.png, Hargeisa_Road_Bursts.csv and Hargeisa_Road_Sessions_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, collections, json, math, os, textwrap
from datetime import date, datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon, Rectangle
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_Road_Sessions_Day21_OpenStreetMap_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK = PAL['ink']
BCOL = {1: '#C68A0C', 2: '#7B5EA7', 3: '#2E8B6B', 4: '#1E788A', 5: '#C05436', 6: '#8C5A3C', 7: '#3A5FA0', 8: '#182A36'}              # the eight bursts
OTHER, NEW = '#B7AD97', '#D3C9B3'                                                                                                      # roads created on other days; roads newer than the history

z = np.load(DATA / 'street_ways.npz'); xy, off, frame = z['xy'].astype(float), z['off'], z['frame_xy'].astype(float)
rows = list(csv.DictReader(open(DATA / 'roads.csv', newline='', encoding='utf-8'))); log = json.loads((DATA / 'roads_log.json').read_text(encoding='utf-8'))
bursts = list(csv.DictReader(open(DATA / 'bursts.csv', newline='', encoding='utf-8'))); monthly = list(csv.DictReader(open(DATA / 'monthly.csv', newline='', encoding='utf-8')))
assert [int(i) for i in z['way_id']] == [int(r['osm_id']) for r in rows] and len(rows) == len(off) - 1 == log['roads_today']
lines = [xy[off[i]:off[i + 1]] for i in range(len(rows))]
cl = np.array([r['class'] for r in rows]); main = np.array([r['group'] == 'main road' for r in rows])
n_all = len(rows); n_burst = int(np.char.startswith(cl, 'burst_').sum()); share_burst = 100 * n_burst / n_all; km_burst = log['created_in_a_burst']['km']
n_new = int((cl == 'after_the_history').sum()); km_new = log['created_after_the_history']['km']

# ---------------------------------------------------------------- page
PW, PH = 12.0, 14.0
TOP_H = 1.45
MX0, MW = 0.6, 10.8
XL, XR = -9000.0, 9000.0; MH = MW * 0.60; YB = -4900.0; YT = YB + (XR - XL) * MH / MW
MY1 = PH - TOP_H - 0.1; MY0 = MY1 - MH; S_KM = (XR - XL) / 1000.0 / MW
panel = np.array([(XL, YB), (XR, YB), (XR, YT), (XL, YT)])
inside = lambda ln: bool(((ln[:, 0] >= XL) & (ln[:, 0] <= XR) & (ln[:, 1] >= YB) & (ln[:, 1] <= YT)).any())
outside = sum(1 for ln in lines if not inside(ln))
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(PAL['bg']); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
def draw(sel, colour, lw, alpha=1.0, z=3):
    ids = [i for i in range(n_all) if sel[i]]
    if ids: ax.add_collection(LineCollection([lines[i] for i in ids], colors=colour, linewidths=lw, alpha=alpha, capstyle='round', joinstyle='round', zorder=z))
draw((cl == 'other_days') & ~main, OTHER, 0.35, 0.8, 3); draw((cl == 'after_the_history') & ~main, NEW, 0.4, 0.95, 3); draw((cl == 'other_days') & main, OTHER, 1.0, 1.0, 4); draw((cl == 'after_the_history') & main, NEW, 1.0, 1.0, 4)
for k in range(1, 9):
    draw((cl == f'burst_{k}') & ~main, BCOL[k], 0.6, 0.95, 5 + k * 0.01); draw((cl == f'burst_{k}') & main, BCOL[k], 1.5, 1.0, 6 + k * 0.01)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
SB = 5.0 / S_KM; SBX = MX0 + MW - 0.35 - SB; SBY = MY0 + 0.38
pg.add_patch(Rectangle((SBX - 0.17, MY0 + 0.08), SB + 0.34, 0.66, fc=PAL['band'], ec='none', alpha=0.9, zorder=9))
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB / 2, SBY + 0.19, '5 km', fontsize=8.6, ha='center'); T(SBX, MY0 + 0.19, 'North is up.', fontsize=7.6, color=PAL['muted'])

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 21  ·  OPENSTREETMAP', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join("WHEN HARGEISA'S ROADS WERE ADDED TO OPENSTREETMAP"), ha='center', fontsize=16.0, fontweight='bold')
b4 = bursts[3]; b1 = bursts[0]
t_sub = T(PW / 2, PH - 1.21, f"Each road is coloured by the burst of work that created it. Eight bursts made {share_burst:.0f} per cent of the {n_all:,} roads.", ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- the key and timeline: roads created in each month, coloured by burst
CH_Y0, CH_H = MY0 - 2.95, 2.3
cx = fig.add_axes([(MX0 + 0.55) / PW, CH_Y0 / PH, (MW - 0.55) / PW, CH_H / PH]); cx.set_facecolor(PAL['band'])
months = sorted({r['month'] for r in monthly}); tot = {m: collections.Counter() for m in months}
for r in monthly: tot[r['month']][r['burst_class']] += int(r['roads'])
mid = {m: datetime(int(m[:4]), int(m[5:7]), 15) for m in months}
order = ['other_days'] + [f'burst_{k}' for k in range(1, 9)]
colour = {'other_days': OTHER, **{f'burst_{k}': BCOL[k] for k in range(1, 9)}}
bottoms = {m: 0 for m in months}
for c in order:
    h = [tot[m][c] for m in months]; cx.bar([mid[m] for m in months], h, bottom=[bottoms[m] for m in months], width=44, color=colour[c], linewidth=0, zorder=3)
    for m, v in zip(months, h): bottoms[m] += v
cx.set_xlim(datetime(2010, 12, 1), datetime(2026, 8, 31)); cx.set_ylim(0, 3900)
cx.set_yticks([0, 1000, 2000, 3000]); cx.set_yticklabels(['0', '1,000', '2,000', '3,000'], fontsize=8, color=PAL['muted'])
cx.xaxis.set_major_locator(mdates.YearLocator(1)); cx.xaxis.set_major_formatter(mdates.DateFormatter('%Y')); cx.tick_params(axis='x', labelsize=8, colors=PAL['muted'], length=3); cx.tick_params(axis='y', length=0)
for sp in ('top', 'right', 'left'): cx.spines[sp].set_visible(False)
cx.spines['bottom'].set_color(PAL['muted']); cx.grid(axis='y', color=PAL['rule'], lw=0.5, zorder=0)
mname = lambda d: datetime.strptime(d, '%Y-%m-%d').strftime('%-d %b %Y'); mshort = lambda d: datetime.strptime(d, '%Y-%m-%d').strftime('%-d %b')
def span(b):
    a, z_ = b['first_busy_day'], b['last_busy_day']
    if a == z_: return mname(a)
    return f"{mshort(a)} {a[:4]} to {mname(z_)}" if a[:4] != z_[:4] else f"{mshort(a)} to {mname(z_)}"
LAB = {1: (datetime(2011, 9, 15), 2150, 'left'), 2: (datetime(2015, 10, 1), 1000, 'right'), 3: (datetime(2016, 12, 1), 1000, 'center'), 4: (datetime(2018, 10, 15), 3150, 'left'), 5: (datetime(2019, 7, 1), 1500, 'left'),
       6: (datetime(2022, 6, 1), 440, 'left'), 7: (datetime(2022, 6, 1), 1150, 'left'), 8: (datetime(2024, 4, 1), 1750, 'left')}
labs = []
for b in bursts:
    k = int(b['burst']); xx, yy, ha = LAB[k]; peak = max((tot[m][f'burst_{k}'], m) for m in months)
    cx.annotate('', xy=(mid[peak[1]], bottoms[peak[1]]), xytext=(xx, yy), arrowprops=dict(arrowstyle='-', color=BCOL[k], lw=0.8, shrinkA=2, shrinkB=0), zorder=5)
    txt = cx.text(xx, yy, f"{span(b)}\n{int(b['roads_today']):,} roads, {float(b['km_in_box']):.0f} km", fontsize=7.8, fontweight='bold', color=BCOL[k], va='center', ha=ha, zorder=6,
                  bbox=dict(boxstyle='square,pad=0.15', fc=PAL['band'], ec='none', alpha=0.9)); labs.append(txt)
T(MX0, CH_Y0 + CH_H + 0.22, f"Roads of today by month of creation, 2011 to 2026 (grey: created on other days)", fontsize=8.8, fontweight='bold')

# ---------------------------------------------------------------- legend and sources
LY = CH_Y0 - 0.55
for j, (lab, col, lw) in enumerate(((f'main road', INK, 1.5), ('other street', INK, 0.6), (f'created on another day: {len(rows) - n_burst - n_new:,}', OTHER, 1.2), (f'newer than the history, after 27 July: {n_new:,}', NEW, 1.2))):
    x0 = 0.68 + (0, 1.65, 3.3, 7.0)[j]; pg.plot([x0, x0 + 0.5], [LY, LY], color=col, lw=lw, solid_capstyle='round', zorder=11); T(x0 + 0.62, LY, lab, fontsize=8.6)
T(0.68, LY - 0.3, f"Thick line: main road (trunk, primary, secondary, tertiary). Not drawn: {outside:,} roads that lie wholly outside the frame (the box reaches beyond it).", fontsize=7.8, color=PAL['muted'])
SOURCES = (('Roads', "© OpenStreetMap contributors. The data are available under the Open Database License (ODbL), openstreetmap.org/copyright. All ways tagged highway in the box 43.95 to 44.17 E, 9.45 to 9.66 N from the Overpass "
                     "API on 18 November 2026; the edit that created each road from the ohsome API (HeiGIT), data to 27 July 2026. A burst is a run of days, no more than 8 days apart, each with at least 100 of today's roads created."),
           ('Note', '"Created" is the creation of the OpenStreetMap way: splitting a road makes new ways, so a road can carry the date of a later edit. No editor is named.'))
T(0.63, LY - 0.66, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = LY - 0.89
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.12, last
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
lab_bb = [(t.get_text().split('\n')[0], t.get_window_extent(rnd)) for t in labs]
for i in range(len(lab_bb)):
    assert lab_bb[i][1].x1 / DPI < PW - 0.4 and lab_bb[i][1].x0 / DPI > 0.4, ('chart label outside the page', lab_bb[i][0])
    for j in range(i + 1, len(lab_bb)):
        a, b = lab_bb[i][1], lab_bb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('chart labels overlap', lab_bb[i][0], lab_bb[j][0])
cb = cx.get_window_extent(rnd)
for n_, bb in lab_bb: assert bb.y1 <= cb.y1 + 2 and bb.y0 >= cb.y0, ('chart label outside the chart', n_)
leg = [t for t in pg.texts if LY - 0.45 < t.get_position()[1] < LY + 0.2]; lb = [(t.get_text(), t.get_window_extent(rnd)) for t in leg]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > 0.4 and lb[i][1].x1 / DPI < PW - 0.4, ('legend text outside the page margins', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('legend texts overlap', lb[i][0], lb[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'roads {n_all:,}; in bursts {n_burst:,} ({share_burst:.1f}%); outside the frame {outside:,}; after the history {n_new}')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Hargeisa_Road_Bursts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['burst', 'first_busy_day', 'last_busy_day', 'busy_days', 'roads_today', 'km_in_box', 'main_roads', 'changesets', 'largest_changeset', 'roads_in_the_largest_changeset', 'colour_on_the_map'])
    for b in bursts: w.writerow([b['burst'], b['first_busy_day'], b['last_busy_day'], b['busy_days'], b['roads_today'], b['km_in_box'], b['main_roads'], b['changesets'], b['largest_changeset'], b['roads_in_the_largest_changeset'], BCOL[int(b['burst'])]])
(OUTPUT / 'Hargeisa_Road_Sessions_Key_numbers.json').write_text(json.dumps(dict(
    roads=n_all, roads_in_bursts=n_burst, share_in_bursts_pct=round(share_burst, 1), km_in_bursts=km_burst, other_days=n_all - n_burst - n_new, after_the_history=n_new, km_after_the_history=km_new, not_drawn_outside_the_frame=outside,
    km_per_inch=round(S_KM, 3), frame_local_metres={'x': [XL, XR], 'y': [YB, round(YT, 1)]}, bursts=[{**b, 'colour': BCOL[int(b['burst'])]} for b in bursts]), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
