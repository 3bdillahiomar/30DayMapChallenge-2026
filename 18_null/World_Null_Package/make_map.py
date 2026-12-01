"""#30DayMapChallenge 2026 | Day 18: NULL | The world's sea floor, measured and null. Version 1.

GEBCO_2026's Type Identifier grid says what the depth in each 460 m cell of the world sea-floor grid rests on. A cell is MEASURED if its depth comes from a direct method (echo-sounders, seismic surveys, soundings, lidar, optical sensors) and NULL if it is predicted
from satellite gravity or interpolated. The map is the whole ocean in an equal-area, ocean-interrupted projection (Goode homolosine, PROJ igh_o): every pixel is 5.9 km on a side and every pixel has the same area, so the blank has its fair share of the page. In each pixel the ink is the
share of its sea cells that are measured (teal, darker is more), the pale tint is the share interpolated between soundings, and a blank pixel is null. Under the map: what the whole sea floor rests on, and the measured share by latitude.
Reads data/ (made by prepare_world.py and validate_world.py): warped.npz, world_log.json, latitude_bands.csv, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/World_Null_Day18_Null_v1.png, World_Null_Key_numbers.json and World_Null_By_Class.csv.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). The colours are the light cream palette of the series.
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import Rectangle
import matplotlib.patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'World_Null_Day18_Null_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, PAGE, WIN, LANDC, HALO, DEEP = PAL['ink'], PAL['band'], PAL['bg'], '#DDD3C1', '#B6D9DF', '#0E4A60'
RAMP = LinearSegmentedColormap.from_list('measured', ['#A9D3DA', '#2F8FA3', '#0E4A60'])

L = json.loads((DATA / 'world_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 8
W = np.load(DATA / 'warped.npz'); XMIN, XMAX, YMIN, YMAX, PXM = (float(v) for v in W['extent']); alpha = W['alpha'].astype(bool); OH, OW = alpha.shape
sea = W['sea_ocean'] / 100.0; meas = (W['single'].astype(np.float64) + W['multi'] + W['other_direct']) / 100.0; c44 = W['c44'] / 100.0
bands = [r for r in csv.DictReader(open(DATA / 'latitude_bands.csv', newline='', encoding='utf-8'))]
CLS = L['share_of_sea_floor_pct_by_area']; M = L['measured_share_pct_by_area']; NUL = 100.0 - M
assert abs(sum(CLS.values()) - 100) < 1e-6 and abs(M - sum(CLS[k] for k in list(CLS)[:3])) < 1e-6

# ---------------------------------------------------------------- the colour of every pixel
with np.errstate(invalid='ignore', divide='ignore'):
    fm = np.where(sea > 0.5, np.clip(meas / sea, 0, 1), 0.0); f44 = np.where(sea > 0.5, np.clip(c44 / sea, 0, 1), 0.0)
t = fm ** 0.5                                                                                    # the ink: darker is more of the pixel measured, stretched so that single tracks show
sea_rgb = np.array(to_rgb(WIN))[None, None, :] * (1 - 0.9 * f44[..., None]) + np.array(to_rgb(HALO))[None, None, :] * (0.9 * f44[..., None])
ink = RAMP(t)[..., :3]; a_ink = np.clip(t * 1.15, 0, 1)[..., None]; sea_rgb = sea_rgb * (1 - a_ink) + ink * a_ink
share = np.clip(sea / 144.0, 0, 1); w_sea = np.clip((share - 0.15) / 0.7, 0, 1)[..., None]                       # a coastal pixel is part land, part sea
rgb = np.array(to_rgb(LANDC))[None, None, :] * (1 - w_sea) + sea_rgb * w_sea
rgba = np.dstack([rgb, alpha.astype(float)])

# ---------------------------------------------------------------- page
PW, PH = 12.0, 14.0
MAP_W = 11.4; MAP_H = MAP_W * OH / OW; MX0 = (PW - MAP_W) / 2; MY1 = PH - 1.62; MY0 = MY1 - MAP_H
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAGE)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()
pg.imshow(rgba, extent=(MX0, MX0 + MAP_W, MY0, MY1), origin='upper', interpolation='antialiased', zorder=2, aspect='auto')
xs_ = np.linspace(MX0, MX0 + MAP_W, OW); ys_ = np.linspace(MY1, MY0, OH)
pg.contour(xs_, ys_, alpha.astype(float), levels=[0.5], colors=[PAL['muted']], linewidths=0.45, zorder=3)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
for nm, (px, py) in zip(W['label_names'], W['label_xy']):                                          # names of the oceans, written on the map
    x = MX0 + (px - XMIN) / (XMAX - XMIN) * MAP_W; y = MY1 - (YMAX - py) / (YMAX - YMIN) * MAP_H
    T(x, y, chr(0x200A).join(str(nm)), ha='center', fontsize=8.0, color='#5E5848', zorder=9, path_effects=[pe.withStroke(linewidth=2.6, foreground=WIN)])

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.36, '#30DAYMAPCHALLENGE 2026  ·  DAY 18  ·  NULL', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.80, chr(0x200A).join("THE WORLD'S SEA FLOOR, MEASURED AND NULL"), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.15, f"In GEBCO's 2026 grid {M:.0f}% of the sea floor rests on a measurement. For the other {NUL:.0f}% the depth is predicted or interpolated, and here it is left blank.", ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- key under the map
KY = MY0 - 0.33
gx0, gw = MX0 + 0.05, 3.0
grad = RAMP(np.linspace(0, 1, 256) ** 1.0)[None, :, :3] * np.clip(np.linspace(0, 1, 256) * 1.15 + 0.1, 0, 1)[None, :, None] + np.array(to_rgb(WIN))[None, None, :] * (1 - np.clip(np.linspace(0, 1, 256) * 1.15 + 0.1, 0, 1)[None, :, None])
pg.imshow(grad, extent=(gx0, gx0 + gw, KY - 0.08, KY + 0.08), origin='upper', aspect='auto', zorder=5); pg.add_patch(Rectangle((gx0, KY - 0.08), gw, 0.16, fc='none', ec=PAL['muted'], lw=0.5, zorder=6))
T(gx0, KY + 0.23, 'ink: the share of the sea floor in the pixel that is measured', fontsize=8.0, fontweight='bold'); T(gx0, KY - 0.24, 'none', fontsize=7.6, color=PAL['muted']); T(gx0 + gw, KY - 0.24, 'all', fontsize=7.6, color=PAL['muted'], ha='right')
sx0 = gx0 + gw + 0.55
for k, (col, lab) in enumerate(((WIN, 'null: blank'), (HALO, 'interpolated between soundings'), (LANDC, 'land'))):
    xx = sx0 + (0, 1.25, 3.55)[k]; pg.add_patch(Rectangle((xx, KY - 0.08), 0.28, 0.16, fc=col, ec=PAL['muted'], lw=0.5, zorder=6)); T(xx + 0.38, KY, lab, fontsize=8.4)

# ---------------------------------------------------------------- what the whole sea floor rests on (one bar)
BY0 = KY - 1.40; BH = 0.34; BX0, BW = MX0 + 0.05, MAP_W - 0.1
T(BX0, BY0 + BH + 0.55, 'What the depth of the whole sea floor rests on', fontsize=9.6, fontweight='bold')
order = [('single-beam', 'single-beam echo-sounder', '#9CCBD3'), ('multibeam', 'multibeam echo-sounder', '#1E788A'), ('other direct (12 to 17)', 'seismic, soundings, lidar, optical', DEEP),
         ('between soundings (44)', 'interpolated between soundings', HALO), ('predicted from gravity (40)', 'predicted from satellite gravity', WIN), ('other indirect (41 to 43, 45 to 48, 70 to 72)', 'other indirect', '#E4DBCB')]
x = BX0; segs = []
for key, lab, col in order:
    wdt = CLS[key] / 100.0 * BW; pg.add_patch(Rectangle((x, BY0), wdt, BH, fc=col, ec=PAL['muted'], lw=0.5, zorder=6)); segs.append((x, wdt, key, lab, CLS[key])); x += wdt
pg.plot([BX0, BX0 + (CLS[order[0][0]] + CLS[order[1][0]] + CLS[order[2][0]]) / 100.0 * BW], [BY0 + BH + 0.09] * 2, color=INK, lw=1.3, zorder=7, solid_capstyle='butt')
T(BX0, BY0 + BH + 0.17, f'measured {M:.1f}%', fontsize=8.6, fontweight='bold', color=PAL['teal'], va='bottom')
nx = BX0 + (CLS[order[0][0]] + CLS[order[1][0]] + CLS[order[2][0]]) / 100.0 * BW; pg.plot([nx + 0.02, BX0 + BW], [BY0 + BH + 0.09] * 2, color=PAL['muted'], lw=1.3, zorder=7, solid_capstyle='butt'); T(BX0 + BW, BY0 + BH + 0.17, f'null {NUL:.1f}%', fontsize=8.6, fontweight='bold', color=PAL['muted'], ha='right', va='bottom')
LX = [BX0, BX0 + 3.75, BX0 + 7.5]                                                                 # the six classes in a grid under the bar: the three measured ones in the first row, the three null ones in the second
for k, (x0_, w_, key, lab, v) in enumerate(segs):
    r_, c_ = divmod(k, 3); xx = LX[c_]; yy = BY0 - 0.30 - 0.27 * r_
    pg.add_patch(Rectangle((xx, yy - 0.07), 0.26, 0.14, fc=order[k][2], ec=PAL['muted'], lw=0.5, zorder=6)); T(xx + 0.36, yy, lab, fontsize=7.8); T(xx + 3.45, yy, f'{v:.1f}%', ha='right', fontsize=7.8, fontweight='bold')

# ---------------------------------------------------------------- by latitude (a small chart)
CX0, CW, CH = MX0 + 0.55, MAP_W - 1.1, 1.85; CY0 = BY0 - 1.20 - CH
ax = fig.add_axes([CX0 / PW, CY0 / PH, CW / PW, CH / PH], facecolor=PAGE)
lo = np.array([float(b['south']) for b in bands]); sh = np.array([float(b['measured_pct']) if b['measured_pct'] != '' else np.nan for b in bands]); skm = np.array([float(b['sea_floor_km2']) for b in bands])
ok = skm > 1e5
ax.bar(lo[ok] + 2.5, sh[ok], width=4.5, color=PAL['teal'], zorder=3); ax.set_xlim(-90, 90); ax.set_ylim(0, 100)
ax.axhline(M, color=INK, lw=0.9, ls=(0, (4, 3)), zorder=4); ax.text(-88.5, M + 2.5, f'whole ocean {M:.0f}%', ha='left', va='bottom', fontsize=7.8, color=INK, zorder=5)
ax.set_xticks(range(-90, 91, 30)); ax.set_xticklabels(['90°S', '60°S', '30°S', '0°', '30°N', '60°N', '90°N'], fontsize=7.8, color=PAL['muted']); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_yticklabels(['0', '25', '50', '75', '100%'], fontsize=7.8, color=PAL['muted'])
for sp in ('top', 'right', 'left'): ax.spines[sp].set_visible(False)
ax.spines['bottom'].set_color(PAL['muted']); ax.tick_params(axis='both', length=0, pad=3); ax.yaxis.grid(True, color=PAL['rule'], lw=0.6, zorder=0); ax.set_axisbelow(True)
T(CX0, CY0 + CH + 0.30, 'The share of the sea floor that is measured, by latitude (bands of 5 degrees)', fontsize=9.6, fontweight='bold')
hi = max((i for i in range(len(sh)) if ok[i]), key=lambda i: sh[i]); lw_ = min((i for i in range(len(sh)) if ok[i] and skm[i] > 2e6), key=lambda i: sh[i])
ax.annotate(f'{sh[hi]:.0f}% at {int(abs(lo[hi]))}–{int(abs(lo[hi]) + 5)}°{"N" if lo[hi] >= 0 else "S"}', (lo[hi] + 2.5, sh[hi]), xytext=(lo[hi] + 2.5, min(94, sh[hi] + 14)), ha='center', fontsize=7.8, color=INK, arrowprops=dict(arrowstyle='-', lw=0.6, color=PAL['muted']), zorder=6)
ax.annotate(f'{sh[lw_]:.0f}% at {int(abs(lo[lw_]))}–{int(abs(lo[lw_]) + 5)}°{"N" if lo[lw_] >= 0 else "S"}', (lo[lw_] + 2.5, sh[lw_]), xytext=(lo[lw_] + 2.5, sh[lw_] + 22), ha='center', fontsize=7.8, color=INK, arrowprops=dict(arrowstyle='-', lw=0.6, color=PAL['muted']), zorder=6)

# ---------------------------------------------------------------- note and sources
NOTE = ("Measured means a direct method: echo-sounders, seismic surveys, soundings, lidar or optical sensors. Null means GEBCO's grid still has a depth there, predicted from satellite gravity or interpolated between soundings, but that cell was not itself measured. "
        "Measured here means shared: soundings kept private are null for everyone else. Shares are by area. The blank is no statement that nobody has ever looked.")
KN = CY0 - 0.55
note_t = [T(MX0 + 0.05, KN - 0.17 * k, line, fontsize=7.8, color=PAL['muted']) for k, line in enumerate(textwrap.wrap(NOTE, 165))]
SY = KN - 0.17 * len(note_t) - 0.22
T(MX0 + 0.05, SY, 'SOURCES', fontsize=8.4, fontweight='bold', color=PAL['teal'])
SOURCES = (('Source type', "GEBCO_2026 Type Identifier Grid (GEBCO Bathymetric Compilation Group 2026): which kind of source each 460 m cell of GEBCO's world sea-floor grid rests on. Not for navigation. Not a GEBCO product; GEBCO does not endorse it."),
           ('Map', "Ocean outline: Natural Earth 1:10m ocean (lakes and the bed under the Antarctic ice sheet are left out). Equal-area ocean-interrupted Goode homolosine (the cuts run through the continents, so the oceans stay whole); cells counted in blocks of 0.05 degree, areas exact on a sphere."))
yy = SY - 0.23; last = yy
for label, txt_ in SOURCES:
    T(MX0 + 0.05, yy, label, fontsize=8.5, fontweight='bold')
    for line in textwrap.wrap(txt_, 150): T(MX0 + 1.25, yy, line, fontsize=8.5, color=PAL['muted']); last = yy; yy -= 0.18
    yy -= 0.06
assert last > 0.2, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.3 and bb.x1 / DPI < PW - 0.3, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t_ in pg.texts:
    bb = t_.get_window_extent(rnd); assert bb.x0 / DPI > 0.2 and bb.x1 / DPI < PW - 0.2 and bb.y0 / DPI > 0.15, ('text outside the page margins', t_.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
labs = [(t_.get_text(), t_.get_window_extent(rnd)) for t_ in pg.texts if t_.get_text().replace(chr(0x200A), '').isupper() and t_.get_fontsize() < 8]
for i in range(len(labs)):
    for j in range(i + 1, len(labs)):
        a, b = labs[i][1], labs[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('labels overlap', labs[i][0], labs[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAGE)
print('saved', OUT); print(f'map {MAP_W:.2f} x {MAP_H:.2f} in ({OW} x {OH} px); measured {M:.2f}%; last source line at {last:.2f} in')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'World_Null_By_Class.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['class', 'share_of_the_sea_floor_pct_by_area', 'area_million_km2'])
    for k, v in CLS.items(): w.writerow([k, round(v, 4), round(v / 100 * L['sea_floor_area_km2'] / 1e6, 4)])
    w.writerow(['measured (the three direct classes)', round(M, 4), round(L['measured_area_km2'] / 1e6, 4)]); w.writerow(['null (everything else)', round(NUL, 4), round(L['null_area_km2'] / 1e6, 4)])
(OUTPUT / 'World_Null_Key_numbers.json').write_text(json.dumps(dict(sea_floor_area_million_km2=round(L['sea_floor_area_km2'] / 1e6, 3), measured_share_pct_by_area=round(M, 3), null_share_pct_by_area=round(NUL, 3), measured_share_pct_by_cells=round(L['measured_share_pct_by_cells'], 3),
                                                                 share_of_sea_floor_pct_by_class={k: round(v, 3) for k, v in CLS.items()}, outside_the_ocean=L['outside_the_ocean'], latitude_bands_extremes=L['latitude_bands_extremes'], pixel_km=round(PXM / 1000, 3), projection=L['projection']['proj']), indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
