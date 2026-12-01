"""#30DayMapChallenge 2026 | Day 28: Feeling | How hot the ground gets in East Africa. Version 1 (a second Day 28 map; the first is in ../Felt_Quakes_Package/).

The temperature of the land surface in each place's hottest month of 2025, at the satellite's afternoon pass, measured by the MODIS instrument on NASA's Aqua satellite (monthly means, cells of about 5.6 km), on the frame of the Day 24 East Africa maps
(23 to 52 E, 12.5 S to 18.8 N; equirectangular projection, true scale at 3 N). It is the ground you would touch, not the air. The product also has values over lakes; Natural Earth's lakes are drawn over them as water.
The note under the map says how much higher NASA's second method reads (the number comes from validate_lst.py).
No country or area is named on the map and none is tinted or coloured apart; Natural Earth's boundary lines are drawn as Natural Earth classes them (solid, or dashed for its other classes), one weight and one tone.
Reads data/ (prepare_lst.py, validate_lst.py) and inputs/geometry.npz (the Day 24 geometry). No downloads. Needs only numpy and matplotlib.
Writes outputs/Hot_Ground_Day28_Feeling_v1.png and Hot_Ground_Key_numbers.json.
Optional MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). MAP_PREVIEW=1 with MAP_PREVIEW_OUT draws a draft before the checks have run (never used for the packaged files).
"""
import json, math, os, re, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parent
DATA, IN, OUTPUT = ROOT / 'data', ROOT / 'inputs', ROOT / 'outputs'; OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'
STEM = 'Hot_Ground_Day28_Feeling_v1'
OUT = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC')
INK, LANDC, COASTC, BORDERC, SEAC = PAL['ink'], '#E4E0D6', '#8F8872', '#4B4640', PAL['bg']
STOPS = [(20, '#3E7C8A'), (25, '#8FBDB2'), (30, '#E6E3BD'), (35, '#EDCF85'), (40, '#E6A650'), (45, '#D7743A'), (50, '#BB4438'), (55, '#832B3B'), (60, '#3F1A2E')]        # degrees Celsius, colour
VMIN, VMAX = STOPS[0][0], STOPS[-1][0]
cmap = LinearSegmentedColormap.from_list('heat', [((v - VMIN) / (VMAX - VMIN), c) for v, c in STOPS])

L = json.loads((DATA / 'lst_log.json').read_text(encoding='utf-8'))
VP = DATA / 'validation_log.json'; V = json.loads(VP.read_text(encoding='utf-8')) if VP.exists() else None
if not PREVIEW: assert V and V['passed'] and V['checks_done'] == 6
OFFSET = V['checks']['4']['second_minus_map_c']['median'] if V and '4' in V['checks'] else None      # how much higher the second NASA product reads (median, degrees)
R, LON0, LAT0 = 6371.0, 37.5, 3.0; W, S, E, N = L['grid']['frame']
z = np.load(IN / 'geometry.npz')
lxy, loff, cxy, coff, kxy, koff, khole = z['land_xy'].astype(float), z['land_off'], z['coast_xy'].astype(float), z['coast_off'], z['lake_xy'].astype(float), z['lake_off'], z['lake_hole']
bxy, boff, bcls = z['line_xy'].astype(float), z['line_off'], z['line_class']
Z = np.load(DATA / 'lst.npz'); hot = Z['hottest']; BW, BS, BE, BN = [float(v) for v in Z['box']]
def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))
rgba = cmap(np.clip((hot - VMIN) / (VMAX - VMIN), 0, 1)).astype(np.float32); rgba[~np.isfinite(hot), 3] = 0.0

# ---------------------------------------------------------------- page and frame (the layout of the Day 24 East Africa maps)
PW, PH = 12.0, 14.0
TOP_H = 1.35
XL, XR = proj(W, 0)[0], proj(E, 0)[0]; YB, YT = proj(0, S)[1], proj(0, N)[1]
MW = 9.3; MH = MW * (YT - YB) / (XR - XL); MX0 = (PW - MW) / 2; MY1 = PH - TOP_H - 0.10; MY0 = MY1 - MH
KM_IN = (XR - XL) / 1000 / MW
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_facecolor(SEAC); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
rings = lambda xy, off, idx=None: [xy[off[i]:off[i + 1]] for i in (range(len(off) - 1) if idx is None else idx)]
ax.add_collection(PolyCollection(rings(lxy, loff), facecolors=LANDC, edgecolors='none', linewidths=0, zorder=2))                                   # land with no value (almost none): pale grey
x0, y1 = proj(BW, BN); x1, y0 = proj(BE, BS)
ax.imshow(rgba, extent=(float(x0), float(x1), float(y0), float(y1)), origin='upper', interpolation='nearest', zorder=2.5, aspect='auto'); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT)
ax.add_collection(PolyCollection(rings(kxy, koff, [i for i in range(len(koff) - 1) if not khole[i]]), facecolors=SEAC, edgecolors=COASTC, linewidths=0.4, zorder=2.8))               # lakes
ax.add_collection(LineCollection(rings(cxy, coff), colors=COASTC, linewidths=0.5, zorder=2.9))
solid = [i for i in range(len(boff) - 1) if bcls[i] == 0]; other = [i for i in range(len(boff) - 1) if bcls[i] != 0]
ax.add_collection(LineCollection(rings(bxy, boff, solid), colors=BORDERC, linewidths=0.55, alpha=0.75, zorder=3))
ax.add_collection(LineCollection(rings(bxy, boff, other), colors=BORDERC, linewidths=0.55, alpha=0.75, linestyles=[(0, (4.5, 2.6))], zorder=3))                                      # Natural Earth's other classes: same colour and weight, dashed
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)

# ---------------------------------------------------------------- key (in the open sea, right): colour bar and scale bar. There are no country or area names on the map.
KX = MX0 + MW - 3.05; KT = MY0 + 3.00                                                # above the small islands of the south-east corner, which have values
T(KX, KT, 'ground temperature, °C', fontsize=8.8, fontweight='bold'); T(KX, KT - 0.22, 'in the hottest month of 2025', fontsize=8.6)
CBW, CBH = 2.7, 0.19; CBY = KT - 0.62
cax = fig.add_axes([KX / PW, (CBY - CBH / 2) / PH, CBW / PW, CBH / PH]); cax.imshow(cmap(np.linspace(0, 1, 512))[None, :, :3], aspect='auto', extent=(VMIN, VMAX, 0, 1)); cax.set_xticks([]); cax.set_yticks([]); cax.set_zorder(12)
for sp in cax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.5)
for v in (20, 30, 40, 50, 60):
    xx = KX + CBW * (v - VMIN) / (VMAX - VMIN); pg.plot([xx, xx], [CBY - CBH / 2 - 0.05, CBY - CBH / 2], color=INK, lw=0.8, zorder=11); T(xx, CBY - CBH / 2 - 0.17, {20: '\u226420', 60: '\u226560'}.get(v, f'{v}'), ha='center', fontsize=8.2)                 # the end colours also stand for everything below 20 and above 60
SB = 500.0 / KM_IN; SBX = KX; SBY = CBY - 0.85
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB + 0.12, SBY, '500 km', fontsize=8.2)
key_box = (KX - 0.20, SBY - 0.15, KX + CBW + 0.20, KT + 0.15)

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.36, '#30DAYMAPCHALLENGE 2026  ·  DAY 28  ·  FEELING', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.80, chr(0x200A).join('HOW HOT THE GROUND GETS IN EAST AFRICA'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.14, 'The surface of the land in its hottest month of 2025, in the afternoon, measured from space. The ground, not the air.', ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- note and sources (below the frame)
KY = MY0 - 0.30
NOTE = ("Each cell (about 5.6 km) shows the highest of the twelve monthly means of daytime land surface temperature in 2025. A monthly mean is the average of the days with a clear sky, at the hour the satellite passes in the afternoon. "
        "The surface of bare ground in the sun is much hotter than the air above it. These are the readings of NASA's standard method; "
        + (f"its second method for the same instrument reads about {OFFSET:.0f} degrees higher." if OFFSET is not None else "its second method for the same instrument reads higher (draft: not yet measured)."))
note_t = [T(MX0, KY - 0.17 * k, line, fontsize=7.8, color=PAL['muted']) for k, line in enumerate(textwrap.wrap(NOTE, 160))]
fetched = L['fetched']; MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int(fetched[5:7]) - 1]
SOURCES = (('Data', f"NASA MODIS on the Aqua satellite, land surface temperature, monthly, 0.05 degree (product MYD11C3), as served by NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS), fetched {int(fetched[8:10])} {MONTH} {fetched[:4]}. "
                    "Temperatures are read from the service's colours, in steps of 0.6 degrees."),
           ('Map', 'Natural Earth 1:10m countries, boundary lines and lakes (public domain), drawn as Natural Earth has them. Made with Natural Earth. Equirectangular projection, true scale at 3° N.'))
SY = KY - 0.17 * len(note_t) - 0.22
T(0.63, SY, 'SOURCES', fontsize=8.4, fontweight='bold', color=PAL['teal'])
yy = SY - 0.23; last = yy
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.5, fontweight='bold')
    for line in textwrap.wrap(txt_, 142): T(1.62, yy, line, fontsize=8.5, color=PAL['muted']); last = yy; yy -= 0.18
    yy -= 0.06
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for t_ in (t_kick, t_title, t_sub):
    bb = t_.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (t_.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t in pg.texts:
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > 0.15, ('text outside the page margins', t.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
# the key lies over the sea: no cell with a value under it
res = float(Z['res']); kx0, ky0 = XL + (key_box[0] - MX0) / MW * (XR - XL), YB + (key_box[1] - MY0) / MH * (YT - YB); kx1, ky1 = XL + (key_box[2] - MX0) / MW * (XR - XL), YB + (key_box[3] - MY0) / MH * (YT - YB)
lon_ = lambda x: LON0 + math.degrees(x / (R * 1000 * math.cos(math.radians(LAT0)))); lat_ = lambda y: math.degrees(y / (R * 1000))
c_a, c_b = int((lon_(kx0) - BW) / res), int((lon_(kx1) - BW) / res) + 1; r_a, r_b = int((BN - lat_(ky1)) / res), int((BN - lat_(ky0)) / res) + 1
assert not np.isfinite(hot[r_a:r_b, c_a:c_b]).any(), ('land with a value lies under the key', int(np.isfinite(hot[r_a:r_b, c_a:c_b]).sum()))
assert key_box[0] > MX0 and key_box[2] < MX0 + MW and key_box[1] > MY0 and key_box[3] < MY0 + MH
inkey = [t.get_window_extent(rnd) for t in pg.texts if MX0 < t.get_window_extent(rnd).x0 / DPI and t.get_window_extent(rnd).x1 / DPI < MX0 + MW and MY0 < t.get_window_extent(rnd).y0 / DPI and t.get_window_extent(rnd).y1 / DPI < MY0 + MH]
for i_, a_ in enumerate(inkey):                                                      # the texts of the key do not touch each other
    for b_ in inkey[i_ + 1:]: assert a_.x1 + 0.03 * DPI < b_.x0 or b_.x1 + 0.03 * DPI < a_.x0 or a_.y1 < b_.y0 or b_.y1 < a_.y0, 'two texts of the key overlap'
for t in pg.texts:                                                                   # nothing printed inside the frame except the key: no names on the map
    bb = t.get_window_extent(rnd)
    if bb.x0 / DPI > MX0 and bb.x1 / DPI < MX0 + MW and bb.y0 / DPI > MY0 and bb.y1 / DPI < MY0 + MH: assert bb.x0 / DPI >= key_box[0] and bb.x1 / DPI <= key_box[2] and bb.y0 / DPI >= key_box[1] and bb.y1 / DPI <= key_box[3], ('text inside the frame that is not the key', t.get_text())
for t in pg.texts:
    assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Tanzania\w*|Uganda\w*|Rwanda\w*|Burundi\w*|Eritrea\w*|Djibouti\w*|Sudan\w*|Yemen\w*|Congo\w*|Saudi)\b', t.get_text()), t.get_text()
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in; {KM_IN:.1f} km per inch; last source line at {last:.2f} in')
if PREVIEW: raise SystemExit
(OUTPUT / 'Hot_Ground_Key_numbers.json').write_text(json.dumps(dict(layer=L['layer'], product=L['product'], year=L['year'], fetched=L['fetched'], frame=L['frame'], hottest_month_c=L['hottest_month_c'], hottest_month_which=L['hottest_month_which'], hottest_pixel=L['hottest_pixel'], coolest_pixel=L['coolest_pixel'],
    places=L['places'], colour_stops=STOPS, km_per_inch=round(KM_IN, 2)), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
