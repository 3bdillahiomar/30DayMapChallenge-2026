"""#30DayMapChallenge 2026 | Day 17: Light & dark | The Horn of Africa at night. Version 1.

"Play with visual effects. What can you map with just light and shadows?" The map is nothing but light on dark: the lights NASA's night pictures recorded on six nights around the
new moon of 9 November 2026 (the median of the six, see prepare_data.py), in gold on a near-black page. The land is one shade lighter than the sea; the coast and the Natural Earth
boundary lines are drawn dimly (plain international lines solid, lines Natural Earth classes as disputed or indefinite dashed); 23 lights carry the name of their town.

What is done to the picture for display, and only for display
  scale   radiance is drawn on a logarithmic scale from 0.5 nW/(cm2 sr), which is drawn dark (the darkest sea and empty land read 0.1 to 0.35), to 38.2, the top of NASA's scale
  widen   every light is widened by two pixels (about 1 km) on every side and softened, so that a town of one or two pixels can be seen on a page of this size
  glow    a soft glow about 7 pixels (3.5 km) wide is added around the lights; it is strongest around the large cities
So the lights on the map are wider than the lights on the ground, and the map shows where it is lit and roughly how brightly, not amounts.
The picture is not reprojected: its pixels stay on NASA's longitude-latitude grid, stretched so that the scale is true north-south everywhere and east-west at 5.6 N. East-west
distances are drawn up to 2.3% too long at the top of the map (13.5 N) and 0.4% too short at the bottom. North is straight up everywhere.
No statistics are printed on the image.

Reads data/ (made by prepare_data.py): night.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Night_Lights_Day17_LightDark_v1.png, Night_Lights_Places.csv and Night_Lights_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Night_Lights_Day17_LightDark_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PW, PH = 12.0, 14.0
SEA, LAND = '#090c11', '#11171e'                                                                    # the page (sea) and the land, one shade lighter
TXT, SUB, DIM, LABEL_COL = '#EAF2F8', '#8FA3B5', '#6F8497', '#CFDCE8'                               # the text colours of the dark maps of this series
COAST_COL, BORDER_COL, SEA_NAME_COL, ACCENT = '#36434F', '#4A5767', '#4E6078', '#F0A63A'
RAMP = [(0.0, '#3B2413'), (0.2, '#7A4A1E'), (0.45, '#C97A22'), (0.7, '#F4B03F'), (0.88, '#FFE19A'), (1.0, '#FFF9EA')]   # dim to bright: the gold of sodium street lights
R0, RTOP = 0.5, 38.2                                                                                # nW/(cm2 sr): drawn dark below R0; RTOP is the top of NASA's scale
WIDEN_PX, SOFT_PX, GLOW_PX, GLOW_GAIN = 2, 1.0, 7.0, 0.55
# Natural Earth name -> the name printed, and where it sits from the middle of the light (inches right, inches up, alignment)
LABELS = {'Hargeysa': ('Hargeisa', 0.0, -0.26, 'center'), 'Berbera': ('Berbera', 0.13, 0.03, 'left'), 'Burco': ('Burao', 0.12, 0.0, 'left'), 'Boorama': ('Borama', -0.07, 0.14, 'right'),
          'Ceerigaabo': ('Erigavo', 0.1, 0.0, 'left'), 'Laascaanood': ('Las Anod', 0.1, 0.0, 'left'), 'Boosaaso': ('Bosaso', 0.12, 0.0, 'left'), 'Garoowe': ('Garowe', 0.12, 0.0, 'left'),
          'Gaalkacyo': ('Galkayo', 0.1, 0.0, 'left'), 'Mogadishu': ('Mogadishu', 0.16, -0.02, 'left'), 'Kismaayo': ('Kismayo', 0.12, -0.02, 'left'), 'Baydhabo': ('Baidoa', 0.1, 0.0, 'left'),
          'Beledweyne': ('Beledweyne', 0.1, 0.0, 'left'), 'Djibouti': ('Djibouti', -0.14, 0.05, 'right'), 'Jijiga': ('Jijiga', 0.0, 0.16, 'center'), 'Dire Dawa': ('Dire Dawa', -0.1, 0.13, 'right'),
          'Harar': ('Harar', -0.08, -0.15, 'right'), 'Addis Ababa': ('Addis Ababa', 0.2, 0.14, 'left'), 'Nazret': ('Adama', 0.12, -0.03, 'left'), 'Awasa': ('Hawassa', 0.13, 0.0, 'left'),
          'Aden': ('Aden', 0.15, 0.02, 'left'), 'Garissa': ('Garissa', 0.11, 0.0, 'left'), 'Wajir': ('Wajir', 0.1, 0.0, 'left')}

z = np.load(DATA / 'night.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
med, land = z['median'], z['land']
BW, BS, BE, BN = (float(v) for v in z['bbox']); LON_W, LAT_S, LON_E, LAT_N = (float(v) for v in z['window']); KM_PER_INCH = float(z['km_per_inch'][0])
H, W = med.shape
to_pg = lambda lon, lat: ((lon - LON_W) / (LON_E - LON_W) * PW, (lat - LAT_S) / (LAT_N - LAT_S) * PH)
to_px = lambda lon, lat: (int((BN - lat) / (BN - BS) * H), int((lon - BW) / (BE - BW) * W))       # row, column of the picture
print(f'window {LON_W:.3f} to {LON_E:.3f} E, {LAT_S} to {LAT_N} N; {KM_PER_INCH:.1f} km per inch; {100 * float((med >= R0).mean()):.2f}% of the picture is at {R0} or more')


def gauss(a, sigma):
    n = int(math.ceil(3 * sigma)); k = np.exp(-0.5 * (np.arange(-n, n + 1) / sigma) ** 2).astype(np.float32); k /= k.sum()
    out = np.zeros_like(a); p = np.pad(a, ((0, 0), (n, n)), mode='edge')
    for i, w in enumerate(k):
        out += w * p[:, i:i + a.shape[1]]
    a2, out = out, np.zeros_like(a); p = np.pad(a2, ((n, n), (0, 0)), mode='edge')
    for i, w in enumerate(k):
        out += w * p[i:i + a.shape[0], :]
    return out


def widen(a, r):
    out = a.copy(); p = np.pad(a, r, mode='constant')
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                np.maximum(out, p[r + dy:r + dy + a.shape[0], r + dx:r + dx + a.shape[1]], out=out)
    return out


t = np.clip(np.log(np.maximum(med, R0) / R0) / math.log(RTOP / R0), 0, 1).astype(np.float32)        # 0 at the dark point, 1 at the top of NASA's scale
d = gauss(widen(t, WIDEN_PX), SOFT_PX)
T = 1 - (1 - d) * (1 - GLOW_GAIN * gauss(d, GLOW_PX))
hexrgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def ramp(v):
    return np.stack([np.interp(v, [s[0] for s in RAMP], [hexrgb(s[1])[c] for s in RAMP]) for c in range(3)], -1)
lights = np.empty((H, W, 4), np.uint8)
lights[..., :3] = np.round(ramp(T)); lights[..., 3] = np.round(255 * np.clip(T / 0.10, 0, 1) ** 0.8)
land_img = np.zeros((H, W, 4), np.uint8); land_img[..., :3] = hexrgb(LAND); land_img[..., 3] = np.where(land > 0, 255, 0)

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=SEA)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(LON_W, LON_E); ax.set_ylim(LAT_S, LAT_N); ax.set_aspect('auto')
ax.imshow(land_img, extent=(BW, BE, BS, BN), origin='upper', interpolation='bilinear', aspect='auto', zorder=1)
seg = lambda xy, off, keep=None: [xy[off[i]:off[i + 1]] for i in range(len(off) - 1) if keep is None or keep[i]]
ax.add_collection(LineCollection(seg(z['coast_xy'], z['coast_off']), colors=COAST_COL, linewidths=0.55, capstyle='round', joinstyle='round', zorder=2))
bc = z['border_class']
ax.add_collection(LineCollection(seg(z['border_xy'], z['border_off'], bc == 0), colors=BORDER_COL, linewidths=0.6, capstyle='round', joinstyle='round', zorder=2))
ax.add_collection(LineCollection(seg(z['border_xy'], z['border_off'], bc > 0), colors=BORDER_COL, linewidths=0.65, linestyles=[(0, (3.2, 2.4))], capstyle='butt', zorder=2))     # Natural Earth: disputed or indefinite
ax.imshow(lights, extent=(BW, BE, BS, BN), origin='upper', interpolation='bilinear', aspect='auto', zorder=3)
ax.set_xlim(LON_W, LON_E); ax.set_ylim(LAT_S, LAT_N)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
HALO = [pe.withStroke(linewidth=2.4, foreground=SEA, alpha=0.85)]
spaced = lambda s: ' '.join(list(s.replace(' ', '  ')))
def T_(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', TXT); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)

# names of the sea (Natural Earth names; points typed by hand and checked in prepare_data.py)
for name, (lon, lat) in zip((str(n) for n in z['sea_name']), z['sea_xy']):
    px, py = to_pg(float(lon), float(lat))
    T_(px, py, spaced(name) if name.isupper() else name, ha='center', fontsize=13 if name.isupper() else 10.5, fontstyle='italic', color=SEA_NAME_COL)
# town names, each beside the middle of its light
names = [str(n) for n in z['place_name']]; placed = {}
for ne_name, (label, dx, dy, ha) in LABELS.items():
    k = names.index(ne_name); lx, ly = (float(v) for v in z['place_light_xy'][k])
    assert not math.isnan(lx) and float(z['place_light'][k]) >= 1.0, f'no light was found at {ne_name}: a name without a light is not drawn'
    px, py = to_pg(lx, ly)
    assert 0.1 < px < PW - 0.1 and 0.1 < py < PH - 0.1, ne_name
    T_(px + dx, py + dy, label, ha=ha, fontsize=8.8, color=LABEL_COL, path_effects=HALO)
    placed[label] = {'natural_earth_name': ne_name, 'light_lon_lat': [round(lx, 4), round(ly, 4)], 'median_within_10_km': round(float(z['place_light'][k]), 2)}

# ---------------------------------------------------------------- title block, over the open sea at the bottom right
BX, BR = 5.95, 11.45                                                                                # left and right edge of the block, inches
for px in np.linspace(BX - 0.15, BR + 0.15, 30):                                                    # the block must lie over open, dark sea
    for py in np.linspace(0.12, 2.75, 14):
        r, c = to_px(LON_W + px / PW * (LON_E - LON_W), LAT_S + py / PH * (LAT_N - LAT_S))
        assert land[r, c] == 0 and med[r, c] < R0, 'the title block is not over open, dark sea'
T_(BX + 0.02, 2.52, '#30DAYMAPCHALLENGE 2026  ·  DAY 17  ·  LIGHT & DARK', fontsize=9.0, fontweight='bold', color=ACCENT)
title = T_(BX, 2.04, 'The Horn of Africa at night', fontsize=25.5, fontweight='bold')
yy = 1.6
subtitle = []
for line in textwrap.wrap('Lights seen from space on six nights around the new moon, 7 to 12 November 2026, at about half past one in the morning.', 72):
    subtitle.append(T_(BX + 0.02, yy, line, fontsize=9.6, color=SUB)); yy -= 0.19
# key: the colour scale and a scale bar
KY = 1.02
grad = np.round(ramp(np.linspace(0.08, 1, 256))).astype(np.uint8)[None, :, :]
pg.imshow(grad, extent=(BX + 0.02, BX + 1.62, KY - 0.055, KY + 0.055), aspect='auto', interpolation='bilinear', zorder=9)
T_(BX + 1.74, KY, 'fainter to brighter', fontsize=8.6, color=LABEL_COL)
sb = 200.0 / KM_PER_INCH; sx = BR - sb
pg.plot([sx, sx + sb], [KY - 0.03, KY - 0.03], color=LABEL_COL, lw=1.6, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [KY - 0.085, KY + 0.025], color=LABEL_COL, lw=1.0, zorder=9)
T_(sx + sb / 2, KY + 0.13, '200 km', ha='center', fontsize=8.6, color=LABEL_COL)
pg.set_xlim(0, PW); pg.set_ylim(0, PH)
credit = ('Night pictures: NASA (GIBS), VIIRS Day/Night Band, NOAA-20 satellite. Each point shows the middle value of the six nights. '
          'Lights are brightened and widened with a soft glow so that small towns can be seen: they look wider than they are. '
          'Dark does not mean empty: many lights are off at that hour. Coast, boundaries and names: Natural Earth.')
yy = 0.72; block = [title] + subtitle
for line in textwrap.wrap(credit, 90):
    block.append(T_(BX + 0.02, yy, line, fontsize=7.9, color=DIM)); last = yy; yy -= 0.155
assert last > 0.14, last
fig.canvas.draw()
for tx in block:
    bb = tx.get_window_extent(fig.canvas.get_renderer())
    assert bb.x1 / DPI < BR + 0.25, (tx.get_text()[:30], bb.x1 / DPI)                               # the block stays inside its width
fig.savefig(OUT, dpi=DPI, facecolor=SEA)
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Night_Lights_Places.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['natural_earth_name', 'name_on_the_map', 'lon', 'lat', 'natural_earth_pop_max', 'median_radiance_within_3_km', 'median_radiance_within_10_km', 'brightest_pixel_km_from_the_point',
                'middle_of_the_light_lon', 'middle_of_the_light_lat'] + [f'night_{d}_within_3_km' for d in log['nights']])
    for t in log['places']:
        c = t['middle_of_the_light_lon_lat'] or ['', '']
        w.writerow([t['nameascii'], LABELS.get(t['nameascii'], ('',))[0], t['lon'], t['lat'], t['pop_max'], t['median_within_3_km'], t['median_within_10_km'], t['brightest_pixel_km_from_the_point'], c[0], c[1]]
                   + t['each_night_within_3_km'])
(OUTPUT / 'Night_Lights_Key_numbers.json').write_text(json.dumps(dict(
    window_lon_lat=log['window_lon_lat'], layer=log['layer'], nights=list(log['nights']), radiance_units=log['radiance_units'], top_coded_at=log['top_coded_at'], combined=log['combined'],
    display={'drawn_dark_below': R0, 'scale': 'logarithmic from the dark point to the top of the scale', 'widened_by_pixels': WIDEN_PX, 'softened_sigma_pixels': SOFT_PX, 'glow_sigma_pixels': GLOW_PX, 'glow_gain': GLOW_GAIN,
             'pixel_km': round(log['grid']['degrees_per_pixel'] * log['window_lon_lat']['metres_per_degree_at_that_latitude']['latitude'] / 1000.0, 3)},
    east_west_scale_error_pct={'at_the_top': round(100 * (math.cos(math.radians(5.6)) / math.cos(math.radians(LAT_N)) - 1), 2), 'at_the_bottom': round(100 * (math.cos(math.radians(5.6)) / math.cos(math.radians(LAT_S)) - 1), 2)},
    names_on_the_map=placed), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
