"""#30DayMapChallenge 2026 | Day 19: Smell | Where frankincense and myrrh trees have been recorded. Version 2 (version 1 plus the Somali names in the legend; v1's files are kept unchanged).

How do you map the things the nose can sense? Here, the sources of two famous scents: Boswellia, the frankincense trees, and Commiphora, the genus that includes the myrrh trees (most of its species give no myrrh).
Every dot is a place where one of them was recorded in GBIF, the Global Biodiversity Information Facility: a herbarium sheet, a survey, an observer's photo. The map shows where people recorded these trees, which is not
the same as where they grow: collectors went where they could go, some observers' places are blurred on purpose, and a blank is a place nobody recorded (or recorded and did not share). No range is drawn and nothing is estimated.
The frame is the box the records were asked for (28 to 62 E, 5 S to 24 N): the map shows nothing outside it.
Reads data/ (made by the earlier scripts): base.npz, records_log.json, records.csv, somali_names.csv. No downloads. Needs only numpy and matplotlib.
Writes outputs/Incense_Trees_Day19_Smell_v2.png, Incense_Trees_By_Country_v2.csv and Incense_Trees_Key_numbers_v2.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, collections, json, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Incense_Trees_Day19_Smell_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
LAND, BORDER = '#E3DAC6', '#B7AD97'
INK = PAL['ink']
SOMALI = {'frankincense': 'foox', 'myrrh': 'malmal', 'myrrh tree': 'didin'}                          # the Somali words on the map; each must be in data/somali_names.csv (see README, "Somali names")
_names = (Path(__file__).resolve().parent / 'data' / 'somali_names.csv').read_text(encoding='utf-8').lower()
assert all(w in _names for w in SOMALI.values()), 'a Somali word on the map is not in data/somali_names.csv'
COUNTRY = {'YE': 'Yemen', 'ET': 'Ethiopia', 'OM': 'Oman', 'SO': 'Somalia (with Somaliland)', 'KE': 'Kenya', 'TZ': 'Tanzania', 'SD': 'Sudan', 'UG': 'Uganda', 'BI': 'Burundi', 'DJ': 'Djibouti', 'SA': 'Saudi Arabia', 'RW': 'Rwanda', 'ER': 'Eritrea', 'CD': 'DR Congo'}

z = np.load(DATA / 'base.npz'); frame = z['frame_xy'].astype(float)
dxy, dg, dn = z['dot_xy'].astype(float), z['dot_genus'], z['dot_records']
rlog = json.loads((DATA / 'records_log.json').read_text(encoding='utf-8'))
recs = list(csv.DictReader(open(DATA / 'records.csv', newline='', encoding='utf-8')))
assert len(recs) == rlog['records'] == int(dn.sum()) and len(dxy) == rlog['places_in_all']
BOS, COM = rlog['by_genus']['Boswellia'], rlog['by_genus']['Commiphora']
y_lo = min(int(r['year']) for r in recs if r['year']); y_hi = max(int(r['year']) for r in recs if r['year'])
fetched = rlog['fetched'][:10]

# ---------------------------------------------------------------- page: title band, the map window, the legend and source band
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
ax.add_patch(Polygon(frame, closed=True, fc='none', ec=PAL['muted'], lw=0.9, zorder=8))

# ---------------------------------------------------------------- the records: one dot a place; the frankincense places on top of the myrrh-genus places
D_COM, D_BOS = 0.052, 0.078                                                                           # dot diameters, inches
pt2 = lambda d: (d * 72.0) ** 2
m = dg == 1
ax.scatter(dxy[m, 0], dxy[m, 1], s=pt2(D_COM), c=PAL['terra'], alpha=0.55, linewidths=0, zorder=6)
m = dg == 0
ax.scatter(dxy[m, 0], dxy[m, 1], s=pt2(D_BOS), c=PAL['ochre'], alpha=0.92, edgecolors=INK, linewidths=0.35, zorder=7)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
halo = [pe.withStroke(linewidth=2.4, foreground=PAL['band'], alpha=0.85)]

# checks on the data as drawn: inside the frame; on Natural Earth land or not
fp = MPath(frame)
inside = fp.contains_points(dxy)
on_land = np.zeros(len(dxy), bool)
for ring in land_rings:
    r = ring.astype(float); bb = (r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max())
    cand = (~on_land) & (dxy[:, 0] >= bb[0]) & (dxy[:, 0] <= bb[1]) & (dxy[:, 1] >= bb[2]) & (dxy[:, 1] <= bb[3])
    if cand.any(): on_land[cand] = MPath(r).contains_points(dxy[cand])

keys = sorted({(r['genus'], round(float(r['latitude']), 4), round(float(r['longitude']), 4)) for r in recs}); assert len(keys) == len(dxy) and all((k[0] == 'Boswellia') == (g == 0) for k, g in zip(keys, dg))
blur_key = {(r['genus'], round(float(r['latitude']), 4), round(float(r['longitude']), 4)) for r in recs if r['uncertainty_m'] != '' and 25000 <= float(r['uncertainty_m']) < 50000}
blurred = np.array([k in blur_key for k in keys])

# ---------------------------------------------------------------- names: seas, Socotra, seven places (Hargeisa marked)
labels = []
SEA = {'Red Sea': ('RED SEA', -42), 'Gulf of Aden': ('GULF OF ADEN', 8), 'Arabian Sea': ('ARABIAN SEA', 0), 'INDIAN OCEAN': ('INDIAN OCEAN', 0)}
for name, xy in zip(z['sea_names'], z['sea_xy']):
    txt, rot = SEA[str(name)]; x, y = to_pg(*xy)
    labels.append(T(x, y, ' '.join(txt), ha='center', fontsize=8.6, fontstyle='italic', color=PAL['teal'], rotation=rot, rotation_mode='anchor', alpha=0.9, zorder=9))
sx, sy = to_pg(*z['socotra_xy'][0]); labels.append(T(sx + 0.22, sy - 0.30, 'Socotra', fontsize=7.4, color=INK, path_effects=halo, ha='left'))
PLACE = {'Hargeisa': (-0.10, 0.16, 'right', True), 'Addis Ababa': (-0.09, -0.15, 'right', False), 'Mogadishu': (0.10, -0.02, 'left', False), 'Nairobi': (-0.09, -0.14, 'right', False),
         'Khartoum': (0.10, 0.10, 'left', False), 'Sanaa': (0.09, 0.14, 'left', False), 'Salalah': (0.10, -0.12, 'left', False)}
for name, xy in zip(z['place_names'], z['place_xy']):
    name = str(name); dx, dy, ha, bold = PLACE[name]; x, y = to_pg(*xy)
    if bold:
        pg.add_patch(Circle((x, y), 0.075, fc='none', ec=INK, lw=1.0, zorder=9))
        pg.add_patch(Circle((x, y), 0.018, fc=INK, ec='none', zorder=9))
    else:
        pg.add_patch(Circle((x, y), 0.02, fc=INK, ec='none', zorder=9))
    labels.append(T(x + dx, y + dy, name, ha=ha, fontsize=8.4 if bold else 7.4, fontweight='bold' if bold else 'normal', path_effects=halo))

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 19  ·  SMELL', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
title = ' '.join('WHERE FRANKINCENSE AND MYRRH TREES HAVE BEEN RECORDED')
t_title = T(PW / 2, PH - 0.86, title, ha='center', fontsize=16.5, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, f'Boswellia is the frankincense genus; Commiphora includes the myrrh trees. Each dot is a place where one of them was recorded, {y_lo} to {y_hi}.', ha='center', fontsize=10.2, color=PAL['muted'])

# ---------------------------------------------------------------- legend, scale bar and sources (bottom band)
def legend_dot(x, y, d, fc, alpha, ec=None):
    pg.add_patch(Circle((x, y), d / 2 * 1.5, fc=fc, ec=ec if ec else 'none', lw=0.5, alpha=alpha, zorder=9))
legend_dot(0.78, BOT - 0.45, D_BOS, PAL['ochre'], 0.92, INK); T(1.05, BOT - 0.45, 'Boswellia', fontsize=9.2, fontweight='bold'); T(2.05, BOT - 0.45, 'the frankincense trees', fontsize=8.6, color=PAL['muted'])
T(4.65, BOT - 0.45, f"{BOS['records']:,} records at {BOS['places']:,} places", fontsize=8.6, color=INK)
T(7.05, BOT - 0.45, f"Somali: {SOMALI['frankincense']} (frankincense)", fontsize=8.6, color=INK, fontstyle='italic')
legend_dot(0.78, BOT - 0.78, D_COM, PAL['terra'], 0.65); T(1.05, BOT - 0.78, 'Commiphora', fontsize=9.2, fontweight='bold'); T(2.05, BOT - 0.78, 'the genus that includes the myrrh trees', fontsize=8.6, color=PAL['muted'])
T(4.65, BOT - 0.78, f"{COM['records']:,} records at {COM['places']:,} places", fontsize=8.6, color=INK)
T(7.05, BOT - 0.78, f"Somali: {SOMALI['myrrh']} (myrrh), {SOMALI['myrrh tree']} (the myrrh tree)", fontsize=8.6, color=INK, fontstyle='italic')
T(0.78, BOT - 1.06, 'One dot is one place with at least one record; dots overlap where places lie close together.', fontsize=8.0, color=PAL['muted'])
SCALE_KM = 500.0; SB = SCALE_KM / S_KM; SCX, SCY = PW - 0.65 - SB, BOT - 1.14
pg.plot([SCX, SCX + SB], [SCY, SCY], color=INK, lw=2.0, solid_capstyle='butt', zorder=9)
for xx in (SCX, SCX + SB): pg.plot([xx, xx], [SCY - 0.06, SCY + 0.06], color=INK, lw=1.1, zorder=9)
T(SCX + SB / 2, SCY + 0.17, f'{SCALE_KM:,.0f} km', fontsize=8.6, ha='center')
datasets = rlog['datasets']
SOURCES = (('Records', f"GBIF.org ({fetched[8:]} November {fetched[:4]}), occurrence search for Boswellia and Commiphora: {rlog['records']:,} records with coordinates from {datasets} datasets (credits in the README). "
                       f"A dot shows where a tree was collected or seen, not where it grows; some places are blurred on purpose by up to 31 km."),
           ('Base', 'Coast, borders, lakes, places and seas: Natural Earth 1:10m. Somali names: a Somaliland plant-name list (somalilandbiodiversity.org), ICRAF and Wikipedia; spellings vary.'))
T(0.63, BOT - 1.42, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = BOT - 1.65
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last
fig.canvas.draw(); rnd = fig.canvas.get_renderer()

# the legend texts (everything between the map and the sources) must not overlap one another and must stay inside the page margins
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
print(f"places inside the frame {int(inside.sum())} of {len(dxy)}; on Natural Earth land {int(on_land.sum())}; not on land {int((~on_land).sum())} (Boswellia {int(((~on_land) & (dg == 0)).sum())}, Commiphora {int(((~on_land) & (dg == 1)).sum())})")

# ---------------------------------------------------------------- tables
cnt = collections.defaultdict(lambda: [0, set()])
for r in recs:
    k = (r['country'], r['genus']); cnt[k][0] += 1; cnt[k][1].add((round(float(r['latitude']), 4), round(float(r['longitude']), 4)))
assert {k[0] for k in cnt} <= set(COUNTRY), {k[0] for k in cnt} - set(COUNTRY)
with open(OUTPUT / 'Incense_Trees_By_Country_v2.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['country_code', 'country', 'genus', 'records', 'places'])
    for (c, g), (n, ps) in sorted(cnt.items(), key=lambda kv: (kv[0][1], -kv[1][0])):
        w.writerow([c, COUNTRY[c], g, n, len(ps)])
(OUTPUT / 'Incense_Trees_Key_numbers_v2.json').write_text(json.dumps(dict(
    records=rlog['records'], places=len(dxy), datasets=datasets, years=[y_lo, y_hi], km_per_inch=S_KM, frame_km=[round((frame[:, 0].max() - frame[:, 0].min()) / 1000), round((frame[:, 1].max() - frame[:, 1].min()) / 1000)],
    dot_diameter_in={'Boswellia': D_BOS, 'Commiphora': D_COM}, places_inside_the_frame=int(inside.sum()), places_on_natural_earth_land=int(on_land.sum()),
    places_not_on_land={'Boswellia': int(((~on_land) & (dg == 0)).sum()), 'Commiphora': int(((~on_land) & (dg == 1)).sum()), 'of_which_with_a_blurred_record': int(((~on_land) & blurred).sum())},
    places_with_a_blurred_record=int(blurred.sum()),
    genera={g: {'records': v['records'], 'places': v['places']} for g, v in rlog['by_genus'].items()}, names_drawn=[t.get_text().replace(' ', '') for t in labels], somali_words_on_the_map=SOMALI), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
