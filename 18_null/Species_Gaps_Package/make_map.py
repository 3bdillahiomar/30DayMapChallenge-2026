"""#30DayMapChallenge 2026 | Day 18: NULL | Where no species has been recorded. Version 1.

East Africa in squares of about 10 km (0.0879 degree). A square is inked if GBIF, the open biodiversity database, holds at least one occurrence record with a coordinate in it (darker: more records); a square with no record is left blank, and that blank is the null.
Only the land of the eleven Natural Earth units that the Day 12 and Day 24 maps used is counted; the neighbouring land is drawn tan and not counted; the sea and the lakes are pale. The layout is the one of the first Day 18 map (title band, legend, scale bar and north arrow, source band, no charts).
No country or area is named and none is tinted apart: Natural Earth's boundary lines are drawn as Natural Earth classes them (solid, or dashed for the other classes). No statistics are printed on the image except the legend: the numbers are in the tables written next to the picture.

Reads data/ (made by prepare_cells.py and validate_cells.py): grid.npz, geometry.npz, gaps_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Species_Gaps_Day18_Null_v1.png, Species_Gaps_By_Class.csv, Species_Gaps_By_Unit.csv and Species_Gaps_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). The colours are the light cream palette of the series.
"""
import csv, json, math, os, shutil, textwrap
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Species_Gaps_Day18_Null_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC')
INK, SEAC, LANDC, BLANKC, COASTC, BORDERC = PAL['ink'], '#D6E3E3', '#DDD3C1', PAL['band'], '#8F8872', '#9D937C'
RAMP = ['#9DCAD2', '#5FA9B9', '#2F8FA3', '#17657C', '#0B3C50']                                           # 1, 2 to 9, 10 to 99, 100 to 999, 1,000 or more records
RAMP_LAB = ['1 record', '2 to 9', '10 to 99', '100 to 999', '1,000 or more']

L = json.loads((DATA / 'gaps_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 8
G = np.load(DATA / 'grid.npz'); GEO = np.load(DATA / 'geometry.npz')
cls, cols, rows = G['cls'], G['cols'], G['rows']
R, LON0, LAT0 = L['projection']['radius_km'], L['projection']['lon0'], L['projection']['lat0']
W, S, E, N = L['frame_lon_lat']; D = L['tiles']['square_side_degrees']
FETCHED = datetime.strptime(L['tiles']['requested_at_utc'], '%Y-%m-%dT%H:%M:%SZ'); FETCHED_TXT = f'{FETCHED.day} {FETCHED.strftime("%B %Y")}'
rings = lambda xy, off, idx=None: [xy[off[i]:off[i + 1]].astype(np.float64) for i in (range(len(off) - 1) if idx is None else idx)]
lands, units, coasts, lakes_all, lines = rings(GEO['land_xy'], GEO['land_off']), rings(GEO['unit_xy'], GEO['unit_off']), rings(GEO['coast_xy'], GEO['coast_off']), GEO['lake_hole'], rings(GEO['line_xy'], GEO['line_off'])
lake_out = rings(GEO['lake_xy'], GEO['lake_off'], [i for i in range(len(GEO['lake_off']) - 1) if not GEO['lake_hole'][i]]); bcls = GEO['line_class']


def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))


# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
WIN_T = PH * (1 - 0.105); WIN_B = 1.32
XL, XR = proj(W, 0)[0], proj(E, 0)[0]; YB, YT = proj(0, S)[1], proj(0, N)[1]
MY0, MY1 = WIN_B + 0.12, WIN_T - 0.12; MH = MY1 - MY0; MW = MH * (XR - XL) / (YT - YB); MX0 = (PW - MW) / 2
KM_IN = (XR - XL) / 1000 / MW
to_page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
from_page = lambda px, py: (XL + (np.asarray(px) - MX0) / MW * (XR - XL), YB + (np.asarray(py) - MY0) / MH * (YT - YB))
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(SEAC); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
ax.add_collection(PolyCollection(lands, facecolors=LANDC, edgecolors='none', linewidths=0, zorder=2))                    # the land of the neighbours: tan, not counted
ax.add_collection(PolyCollection(units, facecolors=BLANKC, edgecolors='none', linewidths=0, zorder=2.1))                 # the eleven units: paper, that is blank, until a square has a record
# the squares with a record, clipped to the eleven units
x0, y_top = proj(-180 + cols[0] * D, 90 - rows[0] * D); x1, y_bot = proj(-180 + (cols[-1] + 1) * D, 90 - (rows[-1] + 1) * D)
img = np.zeros(cls.shape + (4,), np.float32)
for k, h in enumerate(RAMP, start=1):
    m = cls == k; img[m, :3] = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; img[m, 3] = 1.0
im = ax.imshow(img, extent=(x0, x1, y_bot, y_top), origin='upper', interpolation='nearest', zorder=2.5, aspect='auto')
verts = np.concatenate(units); codes = np.concatenate([[MPath.MOVETO] + [MPath.LINETO] * (len(r) - 2) + [MPath.CLOSEPOLY] for r in units]); clip = PathPatch(MPath(verts, codes), transform=ax.transData, facecolor='none', edgecolor='none'); ax.add_patch(clip); im.set_clip_path(clip)
ax.set_xlim(XL, XR); ax.set_ylim(YB, YT)
ax.add_collection(PolyCollection(lake_out, facecolors=SEAC, edgecolors=COASTC, linewidths=0.4, zorder=2.8))                  # lakes
ax.add_collection(LineCollection(coasts, colors=COASTC, linewidths=0.5, zorder=2.9))
solid = [i for i in range(len(lines)) if bcls[i] == 0]; other = [i for i in range(len(lines)) if bcls[i] != 0]
ax.add_collection(LineCollection([lines[i] for i in solid], colors=BORDERC, linewidths=0.7, zorder=3))
ax.add_collection(LineCollection([lines[i] for i in other], colors=BORDERC, linewidths=0.7, linestyles=[(0, (4.5, 2.6))], zorder=3))   # Natural Earth's other classes: same colour and weight, dashed
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)


def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)


def rect(x, y, w, h, fc, ec=None, lw=0.9, z=11):
    p = Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z); pg.add_patch(p); return p


# ---------------------------------------------------------------- legend (in the sea, lower right), scale bar and north arrow (on the land, lower left)
over_sea, over_land = [], []
LX = MX0 + MW - 3.2; ly0 = MY0 + 4.05
over_sea.append(T(LX, ly0, 'RECORDS IN EACH SQUARE OF ABOUT 10 KM', fontsize=8.2, fontweight='bold', color=PAL['teal']))
ly = ly0 - 0.42
for h, lab in zip(RAMP, RAMP_LAB):
    over_sea.append(rect(LX, ly - 0.105, 0.32, 0.21, h)); over_sea.append(T(LX + 0.46, ly, lab, fontsize=9.6)); ly -= 0.34
ly -= 0.10
for fc, ec, name, desc in ((BLANKC, COASTC, 'No record', 'the blank: nothing on record in GBIF'), (LANDC, None, 'Other land', 'not counted'), (SEAC, COASTC, 'Sea and lakes', None)):
    over_sea.append(rect(LX, ly - 0.105, 0.32, 0.21, fc, ec, lw=0.6))
    if desc: over_sea.append(T(LX + 0.46, ly + 0.07, name, fontsize=9.6)); over_sea.append(T(LX + 0.46, ly - 0.12, desc, fontsize=8.2, color=PAL['muted'])); ly -= 0.50
    else: over_sea.append(T(LX + 0.46, ly, name, fontsize=9.6)); ly -= 0.34
SB = 500.0 / KM_IN; SBX, SBY = MX0 + 0.45, MY0 + 0.62
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.2, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.07, SBY + 0.07], color=INK, lw=1.2, zorder=11)
over_land.append(T(SBX + SB / 2, SBY + 0.2, '500 km', fontsize=9.5, ha='center', va='bottom'))
NAX, NAY = MX0 + 0.75, MY0 + 1.25
over_land.append(pg.annotate('', xy=(NAX, NAY + 0.5), xytext=(NAX, NAY), zorder=11, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))); over_land.append(T(NAX, NAY - 0.08, 'N', ha='center', va='top', fontsize=10))
anchors = [(SBX, SBY), (SBX + SB, SBY), (NAX, NAY - 0.3), (NAX, NAY + 0.5)]

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12); pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), '#30DAYMAPCHALLENGE 2026  ·  DAY 18  ·  NULL', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
title = '   '.join(' '.join(w) for w in 'WHERE NO SPECIES HAS BEEN RECORDED'.split())
t_title = T(PW / 2, 13.13, title, ha='center', fontsize=20, fontweight='bold', zorder=13)
t_sub = T(PW / 2, 12.78, 'East Africa in squares of about 10 km. A blank square has no record in GBIF, the open biodiversity database.', ha='center', fontsize=10.2, color=PAL['muted'], zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12); pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (('Records', f"GBIF.org, occurrence density tiles (api.gbif.org/v2/map/occurrence), fetched on {FETCHED_TXT}: the number of occurrence records with a coordinate in each square. Counts only. "
                       "Blank means no record in GBIF, not a square without species."),
           ('Land, lines', "Natural Earth 1:10m countries, boundary lines and lakes (public domain), as Natural Earth draws them; the eleven units counted are those of the Day 12 and Day 24 maps. Made with Natural Earth. Equirectangular projection, true scale at 3° N."))
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.43
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 135): T(1.75, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- the checks that need the finished layout
land_paths = [MPath(r) for r in lands + units]; lake_paths = [MPath(r) for r in lake_out]
def inside(px, py, paths):
    pts = np.column_stack(from_page(px, py)); m = np.zeros(len(pts), bool)
    for p in paths: m |= p.contains_points(pts)
    return m
fig.canvas.draw(); rend = fig.canvas.get_renderer()
def samples(a):
    bb = a.get_window_extent(rend); gx, gy = np.meshgrid(np.linspace(bb.x0 - 4, bb.x1 + 4, 13) / DPI, np.linspace(bb.y0 - 4, bb.y1 + 4, 5) / DPI); return gx.ravel(), gy.ravel()
for a in over_sea:
    gx, gy = samples(a); assert not inside(gx, gy, land_paths).any(), f'part of the legend lies over land: {a.get_text() if hasattr(a, "get_text") else a}'
    assert (gx > MX0).all() and (gx < MX0 + MW).all() and (gy > MY0).all() and (gy < MY0 + MH).all()
for a in [a for a in over_land if a.get_text()]:
    gx, gy = samples(a); assert inside(gx, gy, land_paths).all() and not inside(gx, gy, lake_paths).any(), f'part of the scale bar or north arrow is not over land: {a.get_text() if hasattr(a, "get_text") else a}'
ax_, ay_ = np.array([p[0] for p in anchors]), np.array([p[1] for p in anchors]); assert inside(ax_, ay_, land_paths).all() and not inside(ax_, ay_, lake_paths).any()
for tx in (pg.texts[0], t_title, t_sub):
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for tx in pg.texts:
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.3 and bb.x1 / DPI < PW - 0.3 and bb.y0 / DPI > 0.15, ('text outside the page margins', tx.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
for tx in pg.texts:                                                                  # nothing printed inside the frame except the legend, the scale bar and the north arrow: no names, no numbers
    bb = tx.get_window_extent(rend)
    if bb.x0 / DPI > MX0 and bb.x1 / DPI < MX0 + MW and bb.y0 / DPI > MY0 and bb.y1 / DPI < MY0 + MH: assert tx in over_sea or tx in over_land, ('text inside the frame that is not the legend, scale bar or arrow', tx.get_text())
assert abs(sum(1 for _ in RAMP) - 5) == 0 and set(np.unique(cls)) <= {0, 1, 2, 3, 4, 5}
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in; {KM_IN:.1f} km per inch; last source line at {last:.2f} in')

# ---------------------------------------------------------------- tables
C = L['counted']
with open(OUTPUT / 'Species_Gaps_By_Class.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['records_in_the_square', 'squares', 'share_of_squares_pct', 'area_km2', 'records'])
    for k, v in L['by_class'].items(): w.writerow([k, v['squares'], round(100 * v['squares'] / C['squares'], 3), round(v['area_km2'], 0), v['records']])
    w.writerow(['all counted squares', C['squares'], 100.0, round(C['area_km2'], 0), C['records']])
shutil.copyfile(DATA / 'units.csv', OUTPUT / 'Species_Gaps_By_Unit.csv')
(OUTPUT / 'Species_Gaps_Key_numbers.json').write_text(json.dumps(dict(
    fetched_at_utc=L['tiles']['requested_at_utc'], frame_lon_lat=L['frame_lon_lat'], square_side_degrees=D, counted_squares=C['squares'], counted_area_km2=round(C['area_km2']), blank_squares=C['blank_squares'], blank_share_of_squares_pct=round(C['blank_share_of_squares_pct'], 3),
    blank_area_km2=round(C['blank_area_km2']), blank_share_of_area_pct=round(C['blank_share_of_area_pct'], 3), recorded_squares=C['recorded_squares'], records_in_counted_squares=C['records'], by_class={k: {'squares': v['squares'], 'records': v['records']} for k, v in L['by_class'].items()},
    largest_blank_patch=L['largest_blank_patch'], search_api_frame=dict(with_coordinate=L['search_api_frame']['with_coordinate'], present_no_geospatial_issue=L['search_api_frame']['present_no_geospatial_issue']), km_per_inch=round(KM_IN, 2), projection=L['projection']), indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
