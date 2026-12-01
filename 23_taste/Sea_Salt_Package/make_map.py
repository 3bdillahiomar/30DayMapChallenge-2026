"""#30DayMapChallenge 2026 | Day 23: Taste | How salty the sea is around the Horn of Africa. Version 1.

Salt is a taste. The surface salinity of the Red Sea, the Gulf of Aden, the Arabian Sea and the Persian Gulf, as the average of the measurements of 1991 to 2020 in NOAA's World Ocean Atlas 2023: one square of 0.25 degrees (about 25 km) for each square of sea, coloured by the atlas's
analysed mean. Squares that hold no measurement of their own in the atlas are hatched: their value is NOAA's analysis from the squares around. The saltiest water here, in the Red Sea and the Persian Gulf, is also the least measured (about 9 and 10 per cent of their squares).
Reads data/ (made by prepare_data.py and validate_salinity.py): cells.csv, places.csv, geometry.npz, salinity_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Sea_Salt_Day23_Taste_v1.png, Sea_Salt_by_Sea.csv and Sea_Salt_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle, Polygon

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Sea_Salt_Day23_Taste_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, LANDC, COASTC = PAL['ink'], PAL['band'], '#8F8872'
VMIN, VMAX = 34.0, 41.0
CMAP = LinearSegmentedColormap.from_list('salt', [(0.0, '#EEF3EA'), (0.14, '#CFE6E1'), (0.29, '#93C8C9'), (0.43, '#4FA3B3'), (0.57, '#2B7F9C'), (0.71, '#235F86'), (0.86, '#1C3F66'), (1.0, '#182A36')])
NORM = Normalize(VMIN, VMAX)

slog = json.loads((DATA / 'salinity_log.json').read_text(encoding='utf-8')); vlog = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert vlog['passed']
R, LON0, LAT0 = slog['projection']['radius_m'], slog['projection']['lon0'], slog['projection']['lat0']
cells = list(csv.DictReader(open(DATA / 'cells.csv', newline='', encoding='utf-8'))); places = {p['name']: p for p in csv.DictReader(open(DATA / 'places.csv', newline='', encoding='utf-8'))}
z = np.load(DATA / 'geometry.npz'); lxy, loff = z['land_xy'].astype(float), z['land_off']
clon = np.array([float(c['lon']) for c in cells]); clat = np.array([float(c['lat']) for c in cells]); cobs = np.array([int(c['observations']) for c in cells]); can = np.array([float(c['analysed_mean']) for c in cells])
assert len(cells) == slog['sea_squares_in_the_download']


def laea(lon, lat):
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(lon - LON0)
    k = np.sqrt(2.0 / (1.0 + math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)))
    return R * k * np.cos(p) * np.sin(dl), R * k * (math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl))


def laea_inv(x, y):
    x, y = np.asarray(x, float) / R, np.asarray(y, float) / R; rho = np.hypot(x, y); c = 2 * np.arcsin(rho / 2); p0 = math.radians(LAT0)
    lat = np.arcsin(np.cos(c) * math.sin(p0) + np.where(rho > 0, y * np.sin(c) * math.cos(p0) / np.where(rho > 0, rho, 1), 0.0))
    lon = math.radians(LON0) + np.arctan2(x * np.sin(c), rho * math.cos(p0) * np.cos(c) - y * math.sin(p0) * np.sin(c))
    return np.degrees(lon), np.degrees(lat)


# ---------------------------------------------------------------- the frame: the lon/lat box 30 to 74 E, 8 S to 31 N, as a rectangle in the projection
FL = slog['frame_lon_lat']; edge = np.linspace(0, 1, 400)
bx = np.concatenate([FL[0] + (FL[2] - FL[0]) * edge, np.full_like(edge, FL[2]), FL[2] - (FL[2] - FL[0]) * edge, np.full_like(edge, FL[0])]); by = np.concatenate([np.full_like(edge, FL[1]), FL[1] + (FL[3] - FL[1]) * edge, np.full_like(edge, FL[3]), FL[3] - (FL[3] - FL[1]) * edge])
ex, ey = laea(bx, by); XL, XR, YB, YT = float(ex.min()), float(ex.max()), float(ey.min()), float(ey.max())
cx_, cy_ = laea_inv(np.array([XL, XR, XL, XR]), np.array([YB, YB, YT, YT]))                       # the corners of the rectangle must lie inside the downloaded box (26 to 80 E, 20 S to 34 N)
assert (cx_ > 26.5).all() and (cx_ < 79.5).all() and (cy_ > -19.5).all() and (cy_ < 33.5).all(), (cx_, cy_)
PW, PH = 12.0, 14.0
TOP_H = 1.45
MH_MAX = 9.1
asp = (XR - XL) / (YT - YB); MW = min(10.8, MH_MAX * asp); MH = MW / asp; MX0 = (PW - MW) / 2; MY1 = PH - TOP_H - 0.10; MY0 = MY1 - MH
S_KM = (XR - XL) / 1000.0 / MW                                                                       # kilometres per inch
page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['hatch.linewidth'] = 0.6
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(PAL['bg']); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)

# ---------------------------------------------------------------- the squares: one quadrilateral for each sea square of 0.25 degrees
h = 0.125
corners = [(clon - h, clat - h), (clon + h, clat - h), (clon + h, clat + h), (clon - h, clat + h)]
qx = np.stack([laea(lo, la)[0] for lo, la in corners], axis=1); qy = np.stack([laea(lo, la)[1] for lo, la in corners], axis=1)
quads = np.stack([qx, qy], axis=2)
vis = (qx.max(axis=1) >= XL) & (qx.min(axis=1) <= XR) & (qy.max(axis=1) >= YB) & (qy.min(axis=1) <= YT)
face = CMAP(NORM(np.clip(can, VMIN, VMAX)))
ax.add_collection(PolyCollection(quads[vis], facecolors=face[vis], edgecolors=face[vis], linewidths=0.35, zorder=2))
nom = vis & (cobs == 0)
ax.add_collection(PolyCollection(quads[nom], facecolors='none', edgecolors=PAL['band'], linewidths=0.0, hatch='////', alpha=0.7, zorder=3))
# land, blank, with its coast
ax.add_collection(PolyCollection([lxy[loff[i]:loff[i + 1]] for i in range(len(loff) - 1)], facecolors=LANDC, edgecolors=COASTC, linewidths=0.5, zorder=4))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
halo = lambda lw=2.6, fc=PAL['band']: [pe.withStroke(linewidth=lw, foreground=fc, alpha=0.9)]

# ---------------------------------------------------------------- labels: seas (with their numbers) and places
by = slog['by_sea']
def sea_label(name, lon, lat, dx, dy, ha, leader=True):
    s = by[name]; px, py = (float(v[0]) for v in page(*laea(np.array([lon]), np.array([lat]))))
    t1 = T(px + dx, py + dy + 0.10, name, fontsize=9.6, fontweight='bold', ha=ha, zorder=12, path_effects=halo())
    t2 = T(px + dx, py + dy - 0.09, f"{s['mean_analysed']:.1f} on average", fontsize=8.4, ha=ha, zorder=12, path_effects=halo())
    t3 = T(px + dx, py + dy - 0.26, f"{100 - s['share_without_a_measurement_pct']:.0f}% measured", fontsize=8.4, color=PAL['muted'], ha=ha, zorder=12, path_effects=halo())
    if leader:
        if ha == 'center': ex, ey = px + dx, (py + dy - 0.36 if dy > 0 else py + dy + 0.24)             # a centred label: the leader meets the text block from below (label above the sea) or from above
        else: ex, ey = px + dx + (0.04 if ha == 'right' else -0.04), py + dy - 0.09                       # a label to one side: the leader meets the middle of the block at its edge
        pg.plot([px, ex], [py, ey], color=INK, lw=0.6, zorder=11); pg.plot([px], [py], 'o', ms=2.6, color=INK, zorder=12)
    return [t1, t2, t3]
labels = []
labels += sea_label('Red Sea', 38.4, 21.5, -0.6, 0.55, 'right')
labels += sea_label('Persian Gulf', 51.6, 27.4, -1.0, 0.5, 'right')
labels += sea_label('Gulf of Aden', 49.5, 12.8, 0.0, 1.3, 'center')
labels += sea_label('Arabian Sea', 63.5, 14.5, 0.0, -0.1, 'center', leader=False)
for nm, dx, dy, ha in (('Hargeisa', -0.10, -0.02, 'right'), ('Berbera', 0.10, 0.10, 'left'), ('Mogadishu', 0.10, -0.02, 'left')):
    p = places[nm]; px, py = (float(v) for v in page(float(p['x_m']), float(p['y_m'])))
    pg.plot([px], [py], 'o', ms=4.2, mfc=PAL['terra'], mec=INK, mew=0.6, zorder=12)
    labels.append(T(px + dx, py + dy, nm, fontsize=8.6, fontweight='bold', ha=ha, zorder=12, path_effects=halo(2.4)))

# ---------------------------------------------------------------- scale bar (in the frame, lower right)
SB = 1000.0 / S_KM; SBX = MX0 + MW - 0.35 - SB; SBY = MY0 + 0.40
pg.add_patch(Rectangle((SBX - 0.17, MY0 + 0.10), SB + 0.34, 0.62, fc=PAL['band'], ec='none', alpha=0.9, zorder=9))
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB / 2, SBY + 0.19, '1,000 km at the centre', fontsize=8.2, ha='center')

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 23  ·  TASTE', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join('HOW SALTY THE SEA IS AROUND THE HORN OF AFRICA AND ARABIA'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, 'Salt is a taste. The saltiest water here, in the Red Sea and the Persian Gulf, is also the least measured.', ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- the key: colour bar with the world average, hatch, and the squares without a value
CB_X0, CB_W, CB_H = MX0, 5.9, 0.24; CB_Y = MY0 - 1.02
grad = np.linspace(0, 1, 512)[None, :]
cb = fig.add_axes([CB_X0 / PW, CB_Y / PH, CB_W / PW, CB_H / PH]); cb.imshow(grad, aspect='auto', cmap=CMAP, extent=[VMIN, VMAX, 0, 1]); cb.set_yticks([]); cb.set_xticks(range(34, 42)); cb.tick_params(labelsize=8.2, length=3, colors=INK, pad=2)
for sp in cb.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.6)
wm = slog['world_mean_analysed']; wx = CB_X0 + CB_W * (wm - VMIN) / (VMAX - VMIN)
pg.add_patch(Polygon([(wx - 0.06, CB_Y + CB_H + 0.14), (wx + 0.06, CB_Y + CB_H + 0.14), (wx, CB_Y + CB_H + 0.02)], closed=True, fc=PAL['terra'], ec='none', zorder=12))
T(wx + 0.10, CB_Y + CB_H + 0.13, f'world average {wm:.1f}', fontsize=8.2, color=PAL['terra'], fontweight='bold')
T(CB_X0, CB_Y + CB_H + 0.50, 'Surface salinity, the average of measurements from 1991 to 2020 (practical salinity, close to grams of salt per kilogram of water)', fontsize=8.6, fontweight='bold')
# hatch swatch and the no-value swatch
HX = CB_X0 + CB_W + 0.55
pg.add_patch(Rectangle((HX, CB_Y + 0.02), 0.42, CB_H - 0.04, fc=CMAP(NORM(38.5)), ec='none', zorder=11))
pg.add_patch(Rectangle((HX, CB_Y + 0.02), 0.42, CB_H - 0.04, fc='none', ec=PAL['band'], lw=0.0, hatch='////', alpha=0.7, zorder=12))
T(HX + 0.55, CB_Y + CB_H / 2 + 0.17, 'hatched: no measurement in the square;', fontsize=8.2)
T(HX + 0.55, CB_Y + CB_H / 2 - 0.02, "NOAA's analysis estimates it from measurements nearby", fontsize=8.2)
pg.add_patch(Rectangle((HX, CB_Y - 0.42), 0.42, 0.18, fc=PAL['bg'], ec=PAL['muted'], lw=0.5, zorder=11))
T(HX + 0.55, CB_Y - 0.33, 'no value in the atlas (next to the coast)', fontsize=8.2)
T(MX0, CB_Y - 0.60, 'A square is 0.25 degrees, about 25 km. Numbers on the sea names: the average of their squares, and the share of squares with a measurement.', fontsize=7.8, color=PAL['muted'])

# ---------------------------------------------------------------- sources
SOURCES = (('Data', 'NOAA National Centers for Environmental Information. World Ocean Atlas 2023, Volume 2: Salinity (Reagan et al. 2023, NOAA Atlas NESDIS 90, doi 10.25923/70qt-9574). Annual climatology 1991 to 2020, surface; '
                    f"squares of 0.25 degrees, the world average from squares of 1 degree ({slog['world_sea_squares_1deg']:,} sea squares, weighted by area)."),
           ('Land', 'Natural Earth 1:50m land, 1:10m marine polygons and populated places (public domain). Made with Natural Earth. Lambert azimuthal equal-area projection centred on 52° E, 11° N.'))
SY = CB_Y - 0.93
T(0.63, SY, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = SY - 0.25; last = yy
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t in pg.texts:
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > 0.15, ('text outside the page margins', t.get_text()[:40], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
lb = [(t.get_text(), t.get_window_extent(rnd)) for t in labels]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > MX0 + 0.03 and lb[i][1].x1 / DPI < MX0 + MW - 0.03 and lb[i][1].y0 / DPI > MY0 + 0.03 and lb[i][1].y1 / DPI < MY1 - 0.03, ('label outside the frame', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('labels overlap', lb[i][0], lb[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in; {S_KM:.1f} km per inch; squares drawn {int(vis.sum()):,}; hatched {int(nom.sum()):,}')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Sea_Salt_by_Sea.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['sea', 'squares', 'squares_without_a_measurement', 'share_with_a_measurement_pct', 'share_with_3_or_more_pct', 'observations_total', 'median_observations', 'mean_analysed', 'min_analysed', 'max_analysed', 'mean_of_measured_squares'])
    for n, s in by.items(): w.writerow([n, s['squares'], s['squares_without_a_measurement'], round(100 - s['share_without_a_measurement_pct'], 1), s['share_with_3_or_more_pct'], s['observations_total'], s['median_observations'], s['mean_analysed'], s['min_analysed'], s['max_analysed'], s['mean_of_measured_squares']])
    f = slog['frame_stats']; w.writerow(['whole frame (30 to 74 E, 8 S to 31 N)', f['squares'], f['squares_without_a_measurement'], round(100 - f['share_without_a_measurement_pct'], 1), f['share_with_3_or_more_pct'], f['observations_total'], f['median_observations'], f['mean_analysed'], f['min_analysed'], f['max_analysed'], f['mean_of_measured_squares']])
(OUTPUT / 'Sea_Salt_Key_numbers.json').write_text(json.dumps(dict(
    world_mean_analysed=wm, colour_scale=[VMIN, VMAX], km_per_inch=round(S_KM, 2), squares_drawn=int(vis.sum()), squares_hatched=int(nom.sum()), frame_stats=slog['frame_stats'], by_salinity_band=slog['by_salinity_band'], by_sea=by,
    places={n: {k: places[n][k] for k in ('sea', 'sea_square_lat', 'sea_square_lon', 'distance_to_square_km', 'analysed', 'observations', 'measured_mean')} for n in ('Berbera', 'Mogadishu')}), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
