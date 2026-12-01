"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A map of one place, drawn in time. Version 1.

Is this a map? One square for every day since 1 January 2019: the colour of the square is the number of cargo ships and tankers that crossed the Bab el-Mandeb Strait that day (IMF PortWatch, estimated from ship-tracking signals). A year in each row, a day in each column.
The place is not on the picture: it is on the small map in the corner, which locates the strait. Here the two axes are not east and north but the day of the year and the year. Nothing is named, no country is tinted, no event is marked; the layout is the one of the Day 18 maps
(title band, legend, source band, no chart panels).

Reads data/ (made by prepare_strip.py and validate_strip.py): daily.csv, grid.npz, locator.npz, strip_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Ship_Strip_Day25_IsThisAMap_v1.png, Ship_Strip_By_Year.csv and Ship_Strip_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). The colours are the light cream palette of the series.
"""
import csv, json, math, os, textwrap
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Ship_Strip_Day25_IsThisAMap_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC')
INK, SEAC, LANDC, COASTC = PAL['ink'], '#D6E3E3', '#DDD3C1', '#8F8872'
VMIN, VMAX = 10, 100
CMAP = LinearSegmentedColormap.from_list('ships', [(0.0, '#E3EEEE'), (0.30, '#8FC4CE'), (0.55, '#2F8FA3'), (0.78, '#17657C'), (1.0, '#0B3C50')])

L = json.loads((DATA / 'strip_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 7
G = np.load(DATA / 'grid.npz'); LOCZ = np.load(DATA / 'locator.npz')
grid, years, month_slot = G['grid'].astype(float), G['years'], G['month_slot']
assert grid.shape == (len(years), 366) and int((grid >= 0).sum()) == L['series']['rows'] and grid.max() <= VMAX and grid[grid >= 0].min() >= VMIN
FETCHED = datetime.strptime(L['series']['requested_at_utc'], '%Y-%m-%dT%H:%M:%SZ'); FETCHED_TXT = f'{FETCHED.day} {FETCHED.strftime("%B %Y")}'
LAST = datetime.strptime(L['series']['last_date'], '%Y-%m-%d'); LAST_TXT = f'{LAST.day} {LAST.strftime("%B %Y")}'

# ---------------------------------------------------------------- page
PW, PH = 12.0, 14.0
WIN_T = PH * (1 - 0.105); WIN_B = 1.32
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()


def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)


def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2):
    p = Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z); pg.add_patch(p); return p


# ---------------------------------------------------------------- the calendar: a year in each row, a day in each column
CX0, CW = 1.25, 10.35; ROWH, GAP = 0.82, 0.05
CY1 = 8.65; ny = len(years)
for i, y in enumerate(years):
    yt = CY1 - i * (ROWH + GAP); yb = yt - ROWH
    img = np.zeros((1, 366, 4)); row = grid[i]
    for c in range(366): img[0, c] = CMAP((min(max(row[c], VMIN), VMAX) - VMIN) / (VMAX - VMIN)) if row[c] >= 0 else matplotlib.colors.to_rgba(PAL['band'])
    pg.imshow(img, extent=(CX0, CX0 + CW, yb, yt), origin='upper', interpolation='nearest', aspect='auto', zorder=3)
    T(CX0 - 0.12, (yt + yb) / 2, str(int(y)), ha='right', fontsize=10, fontweight='bold')
CYB = CY1 - ny * ROWH - (ny - 1) * GAP
for m, s in enumerate(month_slot):
    T(CX0 + (s - 0.5) / 366 * CW, CY1 + 0.2, 'JFMAMJJASOND'[m], ha='center', fontsize=8.6, color=PAL['muted'])

# ---------------------------------------------------------------- the small map that locates the place
LX, LY1, LW = 1.25, 12.15, 2.9
lon_min, lon_max, lat_min, lat_max = LOCZ['box']; R_, LON0, LAT0 = LOCZ['projection']
proj = lambda lon, lat: (R_ * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R_ * 1000 * np.radians(np.asarray(lat)))
xl, yb_ = proj(lon_min, lat_min); xr, yt_ = proj(lon_max, lat_max); LH = LW * (yt_ - yb_) / (xr - xl); LY0 = LY1 - LH
ax = fig.add_axes([LX / PW, LY0 / PH, LW / PW, LH / PH]); ax.set_xlim(xl, xr); ax.set_ylim(yb_, yt_); ax.set_aspect('auto'); ax.set_facecolor(SEAC); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
off = LOCZ['land_off']; lxy = LOCZ['land_xy'].astype(float)
ax.add_collection(PolyCollection([lxy[off[i]:off[i + 1]] for i in range(len(off) - 1)], facecolors=LANDC, edgecolors=COASTC, linewidths=0.5, zorder=2))
px, py = LOCZ['point_xy']
ax.scatter([px], [py], s=170, facecolors='none', edgecolors=INK, linewidths=1.5, zorder=5); ax.scatter([px], [py], s=14, c=INK, zorder=6)
ax.set_xlim(xl, xr); ax.set_ylim(yb_, yt_)
KM_IN = (xr - xl) / 1000 / LW; SB = 500.0 / KM_IN; SBX, SBY = LX, LY0 - 0.27
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB + 0.12, SBY, '500 km', fontsize=8.6)

# ---------------------------------------------------------------- legend: the colour scale
GX0, GW, GY = 4.95, 5.6, 11.55
T(GX0, GY + 0.72, 'CARGO SHIPS AND TANKERS THAT CROSSED THE STRAIT IN A DAY', fontsize=8.6, fontweight='bold', color=PAL['teal'])
ramp = CMAP(np.linspace(0, 1, 256))[None, :, :]
pg.imshow(ramp, extent=(GX0, GX0 + GW, GY - 0.14, GY + 0.14), origin='upper', interpolation='bilinear', aspect='auto', zorder=3); pg.add_patch(Rectangle((GX0, GY - 0.14), GW, 0.28, fc='none', ec=PAL['muted'], lw=0.6, zorder=4))
for v in (20, 40, 60, 80, 100):
    xx = GX0 + (v - VMIN) / (VMAX - VMIN) * GW; pg.plot([xx, xx], [GY - 0.14, GY - 0.22], color=PAL['muted'], lw=0.6, zorder=4); T(xx, GY - 0.38, str(v), ha='center', fontsize=8.8)
T(GX0, GY - 0.80, 'One square is one day. A year in each row, from 1 January to 31 December.', fontsize=9.2, color=PAL['muted'])
rect(GX0, GY - 1.28, 0.32, 0.21, PAL['band'], PAL['rule'], z=4); T(GX0 + 0.46, GY - 1.175, f'no data: 29 February in other years, and the days after {LAST_TXT}', fontsize=9.2)

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12); pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
t_kick = T(PW / 2, PH * (1 - 0.0286), '#30DAYMAPCHALLENGE 2026  ·  DAY 25  ·  IS THIS A MAP?', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
title = '   '.join(' '.join(w) for w in 'A MAP OF ONE PLACE, DRAWN IN TIME'.split())
t_title = T(PW / 2, 13.13, title, ha='center', fontsize=20, fontweight='bold', zorder=13)
t_sub = T(PW / 2, 12.78, 'A square for every day since 2019: how many cargo ships and tankers crossed the Bab el-Mandeb Strait, the place marked on the small map.', ha='center', fontsize=10.2, color=PAL['muted'], zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12); pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (('Ships', f"IMF PortWatch, daily chokepoint transits of the Bab el-Mandeb Strait, fetched on {FETCHED_TXT}: the container, bulk, general-cargo, ro-ro and tanker ships that crossed each day, estimated from satellite ship-tracking (AIS) signals. "
                     "Sources: Kpler; UN Global Platform; IMF PortWatch (portwatch.imf.org)."),
           ('Land', "Natural Earth 1:10m countries (public domain), joined as one shape; made with Natural Earth. Equirectangular, true scale at 15° N."))
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.43
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 135): T(1.75, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rend = fig.canvas.get_renderer()
for tx in (t_title, t_sub):
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > WIN_T + 0.08 and bb.y1 / DPI < 13.45, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI, bb.y1 / DPI)
for tx in pg.texts:
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.3 and bb.x1 / DPI < PW - 0.3 and bb.y0 / DPI > 0.15, ('text outside the page margins', tx.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
assert CYB > WIN_B + 0.15 and LY0 - 0.5 > CY1 + 0.5, (CYB, LY0)                                                                    # the calendar and the small map do not touch each other or the bands
for tx in pg.texts:                                                                                                          # no country, area or place is named on the page
    assert not any(w in tx.get_text() for w in ('Yemen', 'Djibouti', 'Eritrea', 'Somali', 'Ethiopia', 'Red Sea', 'Gulf')), tx.get_text()
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT); print(f'calendar {CW:.2f} x {CY1 - CYB:.2f} in; small map {LW:.2f} x {LH:.2f} in ({KM_IN:.0f} km per inch); last source line at {last:.2f} in')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Ship_Strip_By_Year.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['year', 'days_in_the_data', 'mean_ships_a_day', 'median', 'least', 'most'])
    for y, v in L['by_year'].items(): w.writerow([y, v['days'], round(v['mean'], 2), v['median'], v['min'], v['max']])
(OUTPUT / 'Ship_Strip_Key_numbers.json').write_text(json.dumps(dict(
    first_date=L['series']['first_date'], last_date=L['series']['last_date'], days=L['series']['rows'], fetched_at_utc=L['series']['requested_at_utc'], mean_ships_a_day=round(L['series']['mean'], 2), least=L['series']['min'], least_date=L['series']['min_date'], most=L['series']['max'], most_date=L['series']['max_date'],
    by_year={y: {'days': v['days'], 'mean': round(v['mean'], 2), 'min': v['min'], 'max': v['max']} for y, v in L['by_year'].items()}, monthly_mean_2023_11_to_2024_02={k: round(L['by_month'][k]['mean'], 2) for k in ('2023-11', '2023-12', '2024-01', '2024-02')},
    blackout_days_named_by_portwatch=L['blackout_days_named_by_portwatch'], point=L['point'], locator_box=L['locator']['box_lon_lat'], projection=L['locator']['projection']), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
