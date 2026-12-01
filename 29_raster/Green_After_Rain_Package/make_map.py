"""#30DayMapChallenge 2026 | Day 29: Raster | How green the land was after the rains. Version 1.

One raster: the greenness (NDVI) of every 30 m cell of Sentinel-2 tile 38PLR (109.8 x 109.8 km, UTM zone 38N; Borama at the west edge, Hargeisa at the east edge) on 10 June 2026, after the Gu rains, from two passes ten minutes apart.
A small picture below the map shows the same land on 11 January 2026, in the dry season, with the same colours. Cells that the product classes as cloud or cloud shadow are grey. Six towns of OpenStreetMap are named; no border is drawn and no country is named.
Reads data/ (prepare_ndvi.py, validate_ndvi.py): ndvi.npz, places.csv, ndvi_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Green_After_Rain_Day29_Raster_v1.png and Green_After_Rain_Key_numbers.json.
Optional MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). MAP_PREVIEW=1 with MAP_PREVIEW_OUT draws a draft before the checks have run (never used for the packaged files).
"""
import csv, json, os, re, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'; OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'
STEM = 'Green_After_Rain_Day29_Raster_v1'
OUT = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC')
INK = PAL['ink']; CLOUD, WATERC = '#CFCBC2', '#BFD3DA'
STOPS = [(0.05, '#EFE6D2'), (0.10, '#E7DFC2'), (0.15, '#D9DBA9'), (0.20, '#BECD8C'), (0.30, '#8DB66B'), (0.40, '#5E9B52'), (0.50, '#35803F'), (0.60, '#1A5C31')]      # NDVI, colour
VMIN, VMAX = STOPS[0][0], STOPS[-1][0]
cmap = LinearSegmentedColormap.from_list('green', [((v - VMIN) / (VMAX - VMIN), c) for v, c in STOPS])
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)

L = json.loads((DATA / 'ndvi_log.json').read_text(encoding='utf-8'))
if not PREVIEW:
    V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6
Z = np.load(DATA / 'ndvi.npz'); ext = Z['extent']
def picture(key):
    a = Z[key]; nd = a.astype(np.float32) / 10000.0; bad = a == -32768
    rgb = cmap(np.clip((nd - VMIN) / (VMAX - VMIN), 0, 1))[..., :3].astype(np.float32); rgb[Z[key + '_water']] = hexrgb(WATERC); rgb[bad] = hexrgb(CLOUD); return rgb
places = list(csv.DictReader(open(DATA / 'places.csv', newline='', encoding='utf-8')))
W = L['whole_tile']; G30 = W['green_share_pct_ndvi_30']

# ---------------------------------------------------------------- page: title band, the square map, the band with the colour bar, the January picture and the sources
PW, PH = 12.0, 14.0
TOP_H = 1.45; MS = 10.4; MX0 = (PW - MS) / 2; MY1 = PH - TOP_H - 0.08; MY0 = MY1 - MS
KM_IN = (ext[1] - ext[0]) / 1000 / MS
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MS / PW, MS / PH]); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
ax.imshow(picture('june'), extent=(ext[0], ext[1], ext[2], ext[3]), origin='upper', interpolation='antialiased', aspect='equal'); ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])
halo = [pe.withStroke(linewidth=2.6, foreground=PAL['band'], alpha=0.9)]
OFF = {'Hargeisa': (-9, 0, 'right', 'center'), 'Borama': (8, -9, 'left', 'top'), 'Gabiley': (8, 0, 'left', 'center'), 'Arabsiyo': (8, 0, 'left', 'center'), 'Tog Wajaale': (8, 0, 'left', 'center'), 'Baligubadle': (0, 9, 'center', 'bottom')}
labels = []
for p in places:
    x, y = float(p['x_m']), float(p['y_m']); dx, dy, ha, va = OFF[p['label']]; bold = p['label'] == 'Hargeisa'
    ax.plot([x], [y], 'o', ms=5.2 if bold else 4.2, mfc='none', mec=INK, mew=1.1, zorder=6)
    labels.append(ax.annotate(p['label'], xy=(x, y), xytext=(dx, dy), textcoords='offset points', ha=ha, va=va, fontsize=10.4 if bold else 9.0, fontweight='bold' if bold else 'normal', color=INK, zorder=7, path_effects=halo))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
# scale bar and north arrow, on the map (upper right, over nearly bare ground)
SB = 20.0 / KM_IN; SBX, SBY = MX0 + MS - SB - 0.75, MY1 - 0.62
pg.add_patch(Rectangle((SBX - 0.16, SBY - 0.18), SB + 0.72, 0.62, fc=PAL['band'], ec='none', alpha=0.82, zorder=10))
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB / 2, SBY + 0.19, '20 km', fontsize=8.8, ha='center')
NAX = SBX + SB + 0.34; pg.annotate('', xy=(NAX, SBY + 0.36), xytext=(NAX, SBY - 0.06), zorder=11, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.3, mutation_scale=12)); T(NAX, SBY - 0.12, 'N', ha='center', va='top', fontsize=8.6)

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 29  ·  RASTER', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join('HOW GREEN THE LAND WAS AFTER THE RAINS'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.21, 'Greenness on 10 June 2026 between Borama and Hargeisa, measured by the Sentinel-2 satellites. Each pixel is 30 m.', ha='center', fontsize=10.2, color=PAL['muted'])

# ---------------------------------------------------------------- the band below: colour bar, the January picture, sources
BY = MY0 - 0.42
T(0.63, BY, 'Greenness (NDVI)', fontsize=9.2, fontweight='bold')
CBX, CBW, CBH = 2.35, 4.6, 0.20
grad = cmap(np.linspace(0, 1, 512))[None, :, :3]; cax = fig.add_axes([CBX / PW, (BY - CBH / 2) / PH, CBW / PW, CBH / PH]); cax.imshow(grad, aspect='auto', extent=(VMIN, VMAX, 0, 1)); cax.set_yticks([]); cax.set_xticks([])
for sp in cax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.5)
for v in (0.1, 0.2, 0.3, 0.4, 0.5):
    xx = CBX + CBW * (v - VMIN) / (VMAX - VMIN); pg.plot([xx, xx], [BY - CBH / 2 - 0.05, BY - CBH / 2], color=INK, lw=0.8, zorder=11); T(xx, BY - CBH / 2 - 0.16, f'{v:.1f}', ha='center', fontsize=8.0)
T(CBX, BY - CBH / 2 - 0.36, 'bare ground', fontsize=8.0, color=PAL['muted']); T(CBX + CBW, BY - CBH / 2 - 0.36, 'dense green', ha='right', fontsize=8.0, color=PAL['muted'])
pg.add_patch(Rectangle((0.63, BY - 0.52), 0.26, 0.18, fc=CLOUD, ec=PAL['muted'], lw=0.4, zorder=11)); T(0.98, BY - 0.43, 'cloud or shadow', fontsize=8.2)
# the January picture
TH = 1.72; TX0, TY0 = PW - 0.63 - TH, 0.22
tax = fig.add_axes([TX0 / PW, TY0 / PH, TH / PW, TH / PH]); tax.imshow(picture('january')[::4, ::4], interpolation='antialiased', aspect='equal'); tax.set_xticks([]); tax.set_yticks([])
for sp in tax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.7)
t_jan = [T(TX0 - 0.14, TY0 + TH - 0.14, 'The same land on', ha='right', fontsize=8.6, fontweight='bold'), T(TX0 - 0.14, TY0 + TH - 0.34, '11 January 2026,', ha='right', fontsize=8.6, fontweight='bold'), T(TX0 - 0.14, TY0 + TH - 0.54, 'in the dry season', ha='right', fontsize=8.6, fontweight='bold')]
SOURCES = (('Satellite', "Contains modified Copernicus Sentinel data 2026 (Sentinel-2 Level-2A, tile 38PLR, two passes on each day; Earth Search archive). NDVI = (near infrared - red) / (near infrared + red)."),
           ('Towns', '© OpenStreetMap contributors (ODbL). UTM zone 38N.'))
T(0.63, BY - 0.74, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = BY - 0.96
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 92): T(1.62, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
boxes = []
for t in labels:                                                                    # town names inside the map and clear of each other
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > MX0 + 0.03 and bb.x1 / DPI < MX0 + MS - 0.03 and bb.y0 / DPI > MY0 + 0.03 and bb.y1 / DPI < MY1 - 0.03, ('a town name leaves the map', t.get_text()); boxes.append((t.get_text(), bb))
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i][1], boxes[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('names overlap', boxes[i][0], boxes[j][0])
low = [t for t in pg.texts if t.get_position()[1] < MY0 - 0.2]; lb = [(t.get_text(), t.get_window_extent(rnd)) for t in low]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > 0.4 and lb[i][1].x1 / DPI < PW - 0.4 and lb[i][1].y0 / DPI > 0.1, ('text outside the page margins', lb[i][0])
    assert not (lb[i][1].x1 / DPI > TX0 - 0.02 and lb[i][1].y0 / DPI < TY0 + TH + 0.02 and lb[i][1].y1 / DPI > TY0 - 0.02 and lb[i][1].x0 / DPI < TX0 + TH), ('a text runs into the January picture', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('texts overlap', lb[i][0], lb[j][0])
for t in pg.texts:
    assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Djibouti\w*|Kenya\w*)\b', t.get_text()), t.get_text()
assert MY0 > TY0 + TH + 0.05, 'the January picture touches the map'
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'map {MS:.1f} in square, {KM_IN:.2f} km per inch; last source line at {last:.2f} in; green on 10 June {G30["june"]} %, on 11 January {G30["january"]} %')
if PREVIEW: raise SystemExit
(OUTPUT / 'Green_After_Rain_Key_numbers.json').write_text(json.dumps(dict(tile=L['tile'], crs=L['crs'], extent_m=L['extent_m'], cell_m=L['cell_m'], area_km2=L['area_km2'], days={k: {x: d[x] for x in ('date', 'cells_from_the_wide_pass', 'cells_from_the_filling_pass', 'masked_share_pct', 'overlap_of_the_two_passes')} | {'scenes': [d['wide_pass']['scene'], d['filling_pass']['scene']], 'times_utc': [d['wide_pass']['datetime'], d['filling_pass']['datetime']]} for k, d in L['days'].items()},
    share_of_the_tile_compared_pct=L['share_of_the_tile_compared_pct'], whole_tile=W, around_towns_15_km=L['around_towns_15_km'], colour_stops=STOPS, km_per_inch=round(KM_IN, 3)), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
