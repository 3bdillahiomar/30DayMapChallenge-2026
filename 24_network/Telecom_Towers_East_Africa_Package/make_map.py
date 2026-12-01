"""#30DayMapChallenge 2026 | Day 24: Network | The communication towers of East Africa in OpenStreetMap. Version 1 (a second Day 24 map, next to the seismometer map).

One dot for every tower, mast, communications tower and antenna that is tagged for communication in OpenStreetMap, in the frame of the Day 24 seismometer map (23 to 52 E, 12.5 S to 18.8 N). The picture is what mappers have added, not what stands on the ground: the subtitle and the note say so.
No country or area is named on the map and none is tinted or coloured apart: the land is one colour, and Natural Earth's boundary lines are drawn as Natural Earth classes them (solid for plain international lines, dashed for its other classes, one weight and one tone), as on the seismometer map.
All numbers on the image are for the whole frame. Equirectangular projection, true scale at 3 N.
Reads data/ (prepare_towers.py, validate_towers.py) and inputs/geometry.npz (the Day 24 geometry). No downloads. Needs only numpy and matplotlib.
Writes outputs/Telecom_Towers_East_Africa_Day24_Network_v1.png, Telecom_Towers_by_Unit.csv and Telecom_Towers_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). MAP_PREVIEW=1 with MAP_PREVIEW_OUT draws a draft before the checks have run (never used for the packaged files).
"""
import csv, json, math, os, re, textwrap
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection

ROOT = Path(__file__).resolve().parent
DATA, IN, OUTPUT = ROOT / 'data', ROOT / 'inputs', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'
STEM = 'Telecom_Towers_East_Africa_Day24_Network_v1'
OUT = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, LANDC, COASTC, BORDERC, SEAC = PAL['ink'], PAL['band'], '#8F8872', '#9D937C', PAL['bg']

L = json.loads((DATA / 'towers_log.json').read_text(encoding='utf-8'))
if not PREVIEW:
    V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6
R, LON0, LAT0 = L['projection']['radius_km'], L['projection']['lon0'], L['projection']['lat0']
W, S, E, N = L['frame_lon_lat']
z = np.load(IN / 'geometry.npz')
lxy, loff, cxy, coff, kxy, koff, khole = z['land_xy'].astype(float), z['land_off'], z['coast_xy'].astype(float), z['coast_off'], z['lake_xy'].astype(float), z['lake_off'], z['lake_hole']
bxy, boff, bcls = z['line_xy'].astype(float), z['line_off'], z['line_class']
T_ = np.load(DATA / 'towers.npz'); tx, ty = T_['x'], T_['y']; assert len(tx) == L['drawn']
AS_OF = datetime.strptime(L['osm_base_last'], '%Y-%m-%dT%H:%M:%SZ'); AS_OF_TXT = f'{AS_OF.day} {AS_OF.strftime("%B %Y")}'


def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))


# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
TOP_H = 1.35
XL, XR = proj(W, 0)[0], proj(E, 0)[0]; YB, YT = proj(0, S)[1], proj(0, N)[1]
MW = 9.3; MH = MW * (YT - YB) / (XR - XL); MX0 = (PW - MW) / 2; MY1 = PH - TOP_H - 0.10; MY0 = MY1 - MH
KM_IN = (XR - XL) / 1000 / MW
page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(SEAC); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
rings = lambda xy, off, idx=None: [xy[off[i]:off[i + 1]] for i in (range(len(off) - 1) if idx is None else idx)]
ax.add_collection(PolyCollection(rings(lxy, loff), facecolors=LANDC, edgecolors='none', linewidths=0, zorder=2))                                                                      # the land: Natural Earth's countries in the frame, one colour
ax.add_collection(PolyCollection(rings(kxy, koff, [i for i in range(len(koff) - 1) if not khole[i]]), facecolors=SEAC, edgecolors=COASTC, linewidths=0.4, zorder=2.8))               # lakes
ax.add_collection(PolyCollection(rings(kxy, koff, [i for i in range(len(koff) - 1) if khole[i]]), facecolors=LANDC, edgecolors=COASTC, linewidths=0.4, zorder=2.85))                  # islands in lakes
ax.add_collection(LineCollection(rings(cxy, coff), colors=COASTC, linewidths=0.5, zorder=2.9))                                                                                         # coast: the outline of all countries together
solid = [i for i in range(len(boff) - 1) if bcls[i] == 0]; other = [i for i in range(len(boff) - 1) if bcls[i] != 0]
ax.add_collection(LineCollection(rings(bxy, boff, solid), colors=BORDERC, linewidths=0.7, zorder=3))
ax.add_collection(LineCollection(rings(bxy, boff, other), colors=BORDERC, linewidths=0.7, linestyles=[(0, (4.5, 2.6))], zorder=3))                                                       # Natural Earth's other classes: same colour and weight, dashed
DOT = dict(s=5.0, c=PAL['teal'], alpha=0.55, linewidths=0)
ax.scatter(tx, ty, zorder=6, **DOT)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)

# ---------------------------------------------------------------- key (in the sea, lower right), scale bar. There are no country or area names on the map.
KX = MX0 + MW - 2.75; KT = MY0 + 2.30; DY = 0.235
pg.scatter([KX + 0.07], [KT], zorder=11, **DOT); T(KX + 0.26, KT, 'one tower, mast or antenna', fontsize=8.6, fontweight='bold')
T(KX + 0.26, KT - DY, 'tagged for communication', fontsize=8.6); T(KX + 0.26, KT - 2 * DY, 'in OpenStreetMap', fontsize=8.6)
SB = 500.0 / KM_IN; SBX = KX; SBY = KT - 4.2 * DY
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB + 0.12, SBY, '500 km', fontsize=8.2)
key_box = (KX - 0.10, SBY - 0.15, KX + 2.65, KT + 0.15)

# ---------------------------------------------------------------- title band
n = L['drawn']; sqs = L['one_degree_squares']; untyped = L['classes'].get('tower or mast with no type', 0); with_op = L['drawn_with_operator']
t_kick = T(PW / 2, PH - 0.36, '#30DAYMAPCHALLENGE 2026  ·  DAY 24  ·  NETWORK', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.80, chr(0x200A).join('THE COMMUNICATION TOWERS OF EAST AFRICA'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.14, f"The {n:,} towers, masts and antennas that mappers have added to OpenStreetMap in the area shown. Many that exist are not mapped.", ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- note and sources (below the frame)
KY = MY0 - 0.30
NOTE = (f"A dot is an object that OpenStreetMap tags as a tower, mast, communications tower or antenna and as used for communication. Half of the {n:,} dots lie in {sqs['squares_that_hold_half']} of the {sqs['with_a_tower']} one-degree squares that hold any: "
        f"the map shows where mappers have worked as much as where towers stand. {with_op:,} of the dots name an operator. {untyped:,} more towers and masts carry no type and are not drawn.")
note_t = [T(MX0, KY - 0.17 * k, line, fontsize=7.8, color=PAL['muted']) for k, line in enumerate(textwrap.wrap(NOTE, 160))]
SOURCES = (('Data', f"© OpenStreetMap contributors, Open Database License (ODbL): objects tagged man_made = tower, mast, communications_tower or antenna with a communication tag, asked through the Overpass API on {AS_OF_TXT}."),
           ('Map', 'Natural Earth 1:10m countries, boundary lines and lakes (public domain), drawn as Natural Earth has them. Made with Natural Earth. Equirectangular projection, true scale at 3° N.'))
SY = KY - 0.17 * len(note_t) - 0.22
T(0.63, SY, 'SOURCES', fontsize=8.4, fontweight='bold', color=PAL['teal'])
yy = SY - 0.23; last = yy
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.5, fontweight='bold')
    for line in textwrap.wrap(txt_, 142):
        T(1.62, yy, line, fontsize=8.5, color=PAL['muted']); last = yy; yy -= 0.18
    yy -= 0.06
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw()
rnd = fig.canvas.get_renderer()
for t_ in (t_kick, t_title, t_sub):
    bb = t_.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (t_.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t in pg.texts:
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > 0.15, ('text outside the page margins', t.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
spx, spy = page(tx, ty); m_key = (spx > key_box[0]) & (spx < key_box[2]) & (spy > key_box[1]) & (spy < key_box[3]); assert not m_key.any(), ('dots lie under the key', int(m_key.sum()))
assert key_box[0] > MX0 and key_box[2] < MX0 + MW and key_box[1] > MY0 and key_box[3] < MY0 + MH
for t in pg.texts:                                                                   # nothing printed inside the frame except the key: no names, no numbers on the map
    bb = t.get_window_extent(rnd)
    if bb.x0 / DPI > MX0 and bb.x1 / DPI < MX0 + MW and bb.y0 / DPI > MY0 and bb.y1 / DPI < MY0 + MH: assert bb.x0 / DPI >= key_box[0] and bb.x1 / DPI <= key_box[2] and bb.y0 / DPI >= key_box[1] and bb.y1 / DPI <= key_box[3], ('text inside the frame that is not the key', t.get_text())
for t in pg.texts:                                                                   # no country or unit is named anywhere on the page
    assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Tanzania\w*|Uganda\w*|Rwanda\w*|Burundi\w*|Eritrea\w*|Djibouti\w*|Sudan\w*|Yemen\w*|Congo\w*|Zambia\w*|Malawi\w*|Mozambique\w*|Saudi)\b', t.get_text()), t.get_text()
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in; {KM_IN:.1f} km per inch; dots drawn {len(tx):,}; last source line at {last:.2f} in')
if PREVIEW: raise SystemExit

# ---------------------------------------------------------------- tables (the per-unit counts are here only, never on the image)
rows = list(csv.DictReader(open(DATA / 'towers.csv', newline='', encoding='utf-8')))
from collections import Counter, defaultdict
by = defaultdict(lambda: Counter())
for r in rows: by[r['unit']]['objects'] += 1; by[r['unit']]['with_operator'] += int(r['operator_tagged']); by[r['unit']][r['man_made']] += 1
places = defaultdict(set)
for r in rows: places[r['unit']].add(r['place'])
with open(OUTPUT / 'Telecom_Towers_by_Unit.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['natural_earth_unit', 'objects', 'places_25m', 'tower', 'mast', 'communications_tower', 'antenna', 'with_operator_tag'])
    for u, c in sorted(by.items(), key=lambda kv: -kv[1]['objects']): w.writerow([u, c['objects'], len(places[u]), c['tower'], c['mast'], c['communications_tower'], c['antenna'], c['with_operator']])
(OUTPUT / 'Telecom_Towers_Key_numbers.json').write_text(json.dumps(dict(
    as_of_osm_database_time=[L['osm_base_first'], L['osm_base_last']], frame_lon_lat=L['frame_lon_lat'], drawn=n, drawn_by_man_made=L['drawn_by_man_made'], drawn_with_operator=with_op, places_25m=L['places_25m'], classes=L['classes'], other_kinds=L['other_kinds'],
    one_degree_squares=sqs, by_unit=L['by_unit'], km_per_inch=round(KM_IN, 2)), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
