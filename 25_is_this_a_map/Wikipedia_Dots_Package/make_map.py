"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A map made only of dots. Version 1.

No coast, no borders, no names, no grid: one dot for every English Wikipedia article that has a coordinate in the Horn of Africa and southern Arabia (28 to 62 E, 5 S to 24 N, the frame of the Day 19 and Day 20 maps). If the shape of the land appears by itself, is it a map?
The only things on the page besides the dots are the ones that make something look like a map: a frame (the true box in a Lambert azimuthal equal-area projection), a scale bar and a north arrow. Nothing is named and nothing is tinted; the layout is the one of the Day 18 maps (title band, legend, source band, no chart panels).

Reads data/ (made by prepare_dots.py and validate_dots.py): dots.npz, dots_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Wikipedia_Dots_Day25_IsThisAMap_v1.png and Wikipedia_Dots_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). The colours are the light cream palette of the series.
"""
import json, math, os, textwrap
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Wikipedia_Dots_Day25_IsThisAMap_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC')
INK = PAL['ink']

L = json.loads((DATA / 'dots_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 7
Z = np.load(DATA / 'dots.npz'); xy, frame, ext = Z['dot_xy'], Z['frame_xy'], Z['extent']
assert len(xy) == L['dots']
DUMP_DATE = datetime.strptime(L['dump']['run'], '%Y%m%d'); DUMP_TXT = f'{DUMP_DATE.day} {DUMP_DATE.strftime("%B %Y")}'
API_DATE = datetime.strptime(L['api']['first_request_utc'], '%Y-%m-%dT%H:%M:%SZ'); API_TXT = f'{API_DATE.day} {API_DATE.strftime("%B %Y")}'

# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
WIN_T = PH * (1 - 0.105); WIN_B = 1.32
XL, XR, YB, YT = ext
MW = 11.0; MH = MW * (YT - YB) / (XR - XL); MX0 = (PW - MW) / 2; MY0 = WIN_B + (WIN_T - WIN_B - MH) / 2
KM_IN = (XR - XL) / 1000 / MW
to_page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_axis_off()
poly = Polygon(frame, closed=True, facecolor=PAL['band'], edgecolor=PAL['muted'], linewidth=0.9, zorder=1); ax.add_patch(poly)
sc = ax.scatter(xy[:, 0], xy[:, 1], s=3.4, c=INK, alpha=0.78, linewidths=0, zorder=3); sc.set_clip_path(poly)
ax.set_xlim(XL, XR); ax.set_ylim(YB, YT)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)


def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)


def rect(x, y, w, h, fc, ec=None, lw=0.9, z=11):
    p = Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z); pg.add_patch(p); return p


# ---------------------------------------------------------------- key, scale bar and north arrow, in the empty corner at the lower right of the frame
KX = MX0 + MW - 3.55; KT = MY0 + 1.62
over_empty = []
pg.scatter([KX + 0.07], [KT], s=3.4, c=INK, alpha=0.78, linewidths=0, zorder=11); over_empty.append(T(KX + 0.26, KT, 'one English Wikipedia article', fontsize=9.6)); over_empty.append(T(KX + 0.26, KT - 0.22, 'that has a coordinate', fontsize=9.6))
SB = 500.0 / KM_IN; SBY = KT - 0.80
pg.plot([KX, KX + SB], [SBY, SBY], color=INK, lw=2.2, solid_capstyle='butt', zorder=11)
for xx in (KX, KX + SB): pg.plot([xx, xx], [SBY - 0.07, SBY + 0.07], color=INK, lw=1.2, zorder=11)
over_empty.append(T(KX + SB + 0.14, SBY, '500 km', fontsize=9.5))
NAX = KX + 2.75; NAY = KT - 0.58
arrow = pg.annotate('', xy=(NAX, NAY + 0.5), xytext=(NAX, NAY), zorder=11, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14)); over_empty.append(T(NAX, NAY - 0.08, 'N', ha='center', va='top', fontsize=10))
key_box = (KX - 0.12, SBY - 0.2, NAX + 0.25, KT + 0.2)

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12); pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), '#30DAYMAPCHALLENGE 2026  ·  DAY 25  ·  IS THIS A MAP?', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
title = '   '.join(' '.join(w) for w in 'A MAP MADE ONLY OF DOTS'.split())
t_title = T(PW / 2, 13.13, title, ha='center', fontsize=20, fontweight='bold', zorder=13)
t_sub = T(PW / 2, 12.78, 'No coast, no borders, no names: one dot for every English Wikipedia article that has a coordinate here.', ha='center', fontsize=10.2, color=PAL['muted'], zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12); pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (('Dots', f"English Wikipedia, table geo_tags of the dump of {DUMP_TXT} (dumps.wikimedia.org): the primary coordinate of every article in the frame, without pages that were no longer articles on {API_TXT}. Wikipedia contributors, CC BY-SA 4.0."),
           ('Projection', "Lambert azimuthal equal-area centred on 45° E, 9.5° N; the frame is the true box of 28 to 62 E and 5 S to 24 N, the frame of the Day 19 and Day 20 maps."))
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.43
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 135): T(1.75, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rend = fig.canvas.get_renderer()
fx, fy = to_page(frame[:, 0], frame[:, 1]); fpath = MPath(np.column_stack([fx, fy]))
dpx, dpy = to_page(xy[:, 0], xy[:, 1])
def box_points(x0, y0, x1, y1, n=25): gx, gy = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n)); return np.column_stack([gx.ravel(), gy.ravel()])
bp = box_points(*key_box); assert fpath.contains_points(bp).all(), 'the key is not inside the frame'
margin = 0.12; near = ((dpx[:, None] > key_box[0] - margin) & (dpx[:, None] < key_box[2] + margin) & (dpy[:, None] > key_box[1] - margin) & (dpy[:, None] < key_box[3] + margin)); assert not near.any(), f'{int(near.sum())} dots lie under the key'
for tx in (t_title, t_sub):
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > WIN_T + 0.08 and bb.y1 / DPI < 13.45, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for tx in pg.texts:
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.3 and bb.x1 / DPI < PW - 0.3 and bb.y0 / DPI > 0.15, ('text outside the page margins', tx.get_text()[:50])
    if bb.x0 / DPI > MX0 and bb.x1 / DPI < MX0 + MW and bb.y0 / DPI > MY0 and bb.y1 / DPI < MY0 + MH: assert tx in over_empty or tx is arrow, ('text inside the frame that is not the key, scale bar or arrow', tx.get_text())
for a in over_empty:
    bb = a.get_window_extent(rend); assert key_box[0] - 0.05 <= bb.x0 / DPI and bb.x1 / DPI <= key_box[2] + 0.05 and key_box[1] - 0.05 <= bb.y0 / DPI and bb.y1 / DPI <= key_box[3] + 0.05, ('the key text is outside its box', a.get_text())
assert MY0 > WIN_B + 0.15 and MY0 + MH < WIN_T - 0.15, (MY0, MH)
for tx in pg.texts:                                                                  # no country, area or place is named on the page
    assert not any(w in tx.get_text() for w in ('Yemen', 'Djibouti', 'Eritrea', 'Somali', 'Ethiopia', 'Kenya', 'Red Sea', 'Gulf', 'Arabia', 'Africa')), tx.get_text()
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in ({KM_IN:.0f} km per inch); dots {len(xy):,}; last source line at {last:.2f} in')
(OUTPUT / 'Wikipedia_Dots_Key_numbers.json').write_text(json.dumps(dict(
    dots=L['dots'], dump=L['dump'], api_first_request_utc=L['api']['first_request_utc'], frame_lon_lat=L['frame_lon_lat'], projection=L['projection'], frame_extent_km=L['frame_extent_km'], excluded=L['excluded'], distinct_coordinates=L['distinct_coordinates'], dots_on_land=L['dots_on_land'], dots_on_land_pct=round(L['dots_on_land_pct'], 3),
    squares_of_one_degree=L['squares_of_one_degree'], live_coordinate=L['live_coordinate'], km_per_inch=round(KM_IN, 2)), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
