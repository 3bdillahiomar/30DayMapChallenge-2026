"""#30DayMapChallenge 2026 | Day 6: Vintage | Berbera: a plan of the town in the manner of an old engraved plan. Version 1.

The look is borrowed from old town plans (parchment, sepia ink, a double-rule border, water-lining along the shore, a compass rose and a scale of
metres); the data is not old. Every building footprint of Google Open Buildings v3 inside the frame is a block of ink, as on a figure-ground plan;
streets, piers and the breakwater come from OpenStreetMap, and the shore is the OpenStreetMap coastline, with the sea found by flood-filling from open
water and the water-lining drawn from it.

Reads data/ (made by prepare_data.py): berbera_buildings.geojson.gz, osm_utm38n.json.gz, town.npz, prepare_log.json.
Writes outputs/Berbera_Plan_Day06_Vintage_v1.png, Berbera_Plan_Stats.csv and Berbera_Plan_Key_numbers.json. No downloads. Needs only numpy and matplotlib.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px and a file name ending _600dpi).
"""
import csv, gzip, json, math, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Rectangle, Polygon, Circle, Wedge

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Berbera_Plan_Day06_Vintage_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_STATS, OUT_KEY = OUTPUT / 'Berbera_Plan_Stats.csv', OUTPUT / 'Berbera_Plan_Key_numbers.json'

DAY, PROMPT, CITY = '06', 'VINTAGE', 'BERBERA'
PAPER, INK, INK2, INK3 = '#E8DCBE', '#2A2017', '#6B573F', '#A08B6B'          # parchment, dark sepia, mid sepia, light sepia
RED, SEA_FILL, SEA_INK = '#9A3B28', '#B7C3BB', '#4D6670'                      # faded red (north point, ornaments), sea wash, water-lining ink
PW, PH = 12.0, 14.0
WX, WY, WW, WH = 0.65, 1.55, 10.70, 9.45                                    # the plan's window on the page, inches (x, y from the bottom, width, height)
CX, CY, W_M = 500000.0, 1153300.0, 9000.0                                  # frame centre (EPSG:32638) and width in metres
M_PER_IN = W_M / WW
H_M = WH * M_PER_IN
XLIM, YLIM = (CX - W_M / 2, CX + W_M / 2), (CY - H_M / 2, CY + H_M / 2)
rng = np.random.default_rng(20261106)

# ---------------------------------------------------------------- data
feats = json.load(gzip.open(DATA / 'berbera_buildings.geojson.gz', 'rt', encoding='utf-8'))['features']
N_ALL = len(feats)
rings, cx, cy, area = [], np.empty(N_ALL), np.empty(N_ALL), np.empty(N_ALL)
for i, f in enumerate(feats):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    rings.append(r); cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
    area[i] = float(f['properties']['area_in_meters'])
osm = json.load(gzip.open(DATA / 'osm_utm38n.json.gz', 'rt', encoding='utf-8'))
town = np.load(DATA / 'town.npz')['town']
log = json.loads((DATA / 'prepare_log.json').read_text())
in_frame = (cx >= XLIM[0]) & (cx <= XLIM[1]) & (cy >= YLIM[0]) & (cy <= YLIM[1])
N_FR = int(in_frame.sum())
assert N_ALL == log['footprints'] == 18006

# ---------------------------------------------------------------- the sea: rasterise the OSM coastline, flood-fill from open water
CELL = 10.0
mx0, mx1, my0, my1 = XLIM[0] - 1000, XLIM[1] + 1000, YLIM[0] - 1000, YLIM[1] + 1000
nx, ny = int((mx1 - mx0) / CELL), int((my1 - my0) / CELL)
coast = np.zeros((ny, nx), bool)
for line in osm['coastline']:
    a = np.asarray(line)
    for p, q in zip(a[:-1], a[1:]):
        k = max(2, int(np.hypot(*(q - p)) / (CELL / 3)))
        t = np.linspace(0, 1, k)
        xi = ((p[0] + (q[0] - p[0]) * t - mx0) / CELL).astype(int); yi = ((p[1] + (q[1] - p[1]) * t - my0) / CELL).astype(int)
        ok = (xi >= 0) & (xi < nx) & (yi >= 0) & (yi < ny)
        coast[yi[ok], xi[ok]] = True
barrier = coast.copy()                                                         # one cell thick is enough for a 4-neighbour fill; thicken by one for safety
barrier[1:, :] |= coast[:-1, :]; barrier[:-1, :] |= coast[1:, :]; barrier[:, 1:] |= coast[:, :-1]; barrier[:, :-1] |= coast[:, 1:]
SEED = (497000.0, 1157000.0)                                                   # open water north of the spit (checked on the preview)
sea = np.zeros((ny, nx), bool)
sj, si = int((SEED[0] - mx0) / CELL), int((SEED[1] - my0) / CELL)
assert not barrier[si, sj]
sea[si, sj] = True
while True:
    new = sea.copy()
    new[1:, :] |= sea[:-1, :]; new[:-1, :] |= sea[1:, :]; new[:, 1:] |= sea[:, :-1]; new[:, :-1] |= sea[:, 1:]
    new &= ~barrier
    if (new == sea).all():
        break
    sea = new
sea_share_frame = float(sea[int((YLIM[0] - my0) / CELL):int((YLIM[1] - my0) / CELL), int((XLIM[0] - mx0) / CELL):int((XLIM[1] - mx0) / CELL)].mean())
fi, fj = ((cy - my0) / CELL).astype(int), ((cx - mx0) / CELL).astype(int)
inmask = (fi >= 0) & (fi < ny) & (fj >= 0) & (fj < nx)
n_in_sea = int((sea[np.clip(fi, 0, ny - 1), np.clip(fj, 0, nx - 1)] & inmask & in_frame).sum())       # footprints whose centre falls in the sea: should be about nil
def dist_to_lines(px, py, lines):
    best = np.full(len(px), np.inf)
    for line in lines:
        a = np.asarray(line)
        for p, q in zip(a[:-1], a[1:]):
            d = q - p; L2 = float(d @ d)
            t = np.clip(((px - p[0]) * d[0] + (py - p[1]) * d[1]) / L2, 0, 1) if L2 > 0 else np.zeros(len(px))
            best = np.minimum(best, np.hypot(px - (p[0] + t * d[0]), py - (p[1] + t * d[1])))
    return best
sea_idx = np.flatnonzero(sea[np.clip(fi, 0, ny - 1), np.clip(fj, 0, nx - 1)] & inmask & in_frame)
d_sea = np.minimum(dist_to_lines(cx[sea_idx], cy[sea_idx], osm['coastline']), dist_to_lines(cx[sea_idx], cy[sea_idx], osm['pier'] + osm['breakwater']))
print(f'sea covers {100 * sea_share_frame:.1f}% of the frame; footprints in the frame whose centre is in the sea: {n_in_sea} (nearest coastline, pier or breakwater: median {np.median(d_sea):.0f} m, max {d_sea.max():.0f} m)')

def blur(a, s):
    h, w = a.shape
    kern = np.exp(-2 * np.pi ** 2 * s ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None, :] ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * kern, s=(h, w))

field = blur(sea.astype(float), 28.0)                                           # 280 m blur; its contours seaward of the shore are the water-lining
xs_m, ys_m = mx0 + (np.arange(nx) + 0.5) * CELL, my0 + (np.arange(ny) + 0.5) * CELL

# ---------------------------------------------------------------- paper
def paper_image(h=1400, w=1200):
    def field_(s):
        n = rng.standard_normal((h, w)); return blur(n, s) / blur(n, s).std()
    base = np.array([int(PAPER[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    n = 0.030 * field_(60) + 0.016 * field_(14) + 0.008 * field_(2.5)
    yy, xx = np.mgrid[0:h, 0:w]
    vig = ((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) / 0.5                    # 0 at the centre, 1 at the corners
    img = base[None, None, :] * (1 + n[..., None]) * (1 - 0.16 * vig[..., None] ** 1.6)
    for _ in range(26):                                                         # a few foxing spots
        x0, y0, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(8, 38)
        d = ((xx - x0) ** 2 + (yy - y0) ** 2) / r ** 2
        img *= (1 - 0.05 * np.exp(-d))[..., None] * np.array([1.0, 0.97, 0.92])[None, None, :] ** np.exp(-d)[..., None]
    return np.clip(img, 0, 1)

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Serif'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAPER)
bg = fig.add_axes([0, 0, 1, 1]); bg.set_axis_off(); bg.imshow(paper_image(), extent=(0, PW, 0, PH), origin='upper', interpolation='bilinear', aspect='auto'); bg.set_zorder(0)
deco = fig.add_axes([0, 0, 1, 1]); deco.set_axis_off(); deco.set_xlim(0, PW); deco.set_ylim(0, PH); deco.set_zorder(20)
axm = fig.add_axes([WX / PW, WY / PH, WW / PW, WH / PH]); axm.set_facecolor('none'); axm.set_zorder(5)
axm.set_xlim(*XLIM); axm.set_ylim(*YLIM); axm.set_xticks([]); axm.set_yticks([])
for s in axm.spines.values():
    s.set_visible(False)
assert abs((XLIM[1] - XLIM[0]) / WW - (YLIM[1] - YLIM[0]) / WH) < 1e-6

rgba = np.zeros((ny, nx, 4)); rgba[..., :3] = [int(SEA_FILL[i:i + 2], 16) / 255 for i in (1, 3, 5)]; rgba[..., 3] = 0.55 * blur(sea.astype(float), 1.2).clip(0, 1)
axm.imshow(rgba, extent=(mx0, mx1, my0, my1), origin='lower', interpolation='bilinear', zorder=1)
axm.contour(xs_m, ys_m, np.where(sea, field, 0.0), levels=[0.56, 0.66, 0.75, 0.83, 0.90, 0.95], colors=SEA_INK, linewidths=[0.9, 0.8, 0.7, 0.6, 0.5, 0.4], alpha=0.85, zorder=2)
ROAD_W = {'trunk': 1.0, 'tertiary': 0.8, 'tertiary_link': 0.8, 'residential': 0.38, 'unclassified': 0.45, 'service': 0.3, 'path': 0.3}
for cls, lines in osm['roads'].items():
    if cls == 'track':
        axm.add_collection(LineCollection([np.asarray(l) for l in lines], colors=INK3, linewidths=0.5, linestyles=(0, (1.2, 2.2)), zorder=3))
    else:
        axm.add_collection(LineCollection([np.asarray(l) for l in lines], colors=INK2 if ROAD_W[cls] >= 0.8 else INK3, linewidths=ROAD_W[cls], zorder=3))
axm.add_collection(PolyCollection([rings[j] for j in np.flatnonzero(in_frame)], facecolors=INK, edgecolors=INK, linewidths=0.15, zorder=5))
for line in osm['pier']:
    axm.plot(*np.asarray(line).T, color=INK, lw=2.4, solid_capstyle='butt', zorder=6)
for line in osm['breakwater']:
    axm.plot(*np.asarray(line).T, color=INK, lw=3.2, solid_capstyle='butt', zorder=6)
for line in osm['coastline']:
    axm.plot(*np.asarray(line).T, color=INK, lw=1.15, zorder=6)

# neat line: double rule around the plan
for pad, lw in ((0.0, 1.5), (0.07, 0.6)):
    deco.add_patch(Rectangle((WX - pad, WY - pad), WW + 2 * pad, WH + 2 * pad, fill=False, ec=INK, lw=lw))

# page border: double rule
for inset, lw in ((0.33, 2.4), (0.45, 0.8)):
    deco.add_patch(Rectangle((inset, inset), PW - 2 * inset, PH - 2 * inset, fill=False, ec=INK, lw=lw))
for (x, y) in ((0.33, 0.33), (PW - 0.33, 0.33), (0.33, PH - 0.33), (PW - 0.33, PH - 0.33)):
    deco.add_patch(Polygon([(x, y + 0.07), (x + 0.07, y), (x, y - 0.07), (x - 0.07, y)], closed=True, fc=PAPER, ec=INK, lw=0.8, zorder=22))

# title block
deco.text(PW / 2, 13.22, f'#30DAYMAPCHALLENGE 2026   ·   DAY {DAY}   ·   {PROMPT}', ha='center', va='center', fontsize=8.6, color=INK2)
deco.text(PW / 2, 12.80, 'P L A N   O F   T H E   T O W N   O F', ha='center', va='center', fontsize=12.5, color=INK)
deco.text(PW / 2, 12.05, ' '.join(CITY), ha='center', va='center', fontsize=52, fontweight='bold', color=INK)
for sgn in (-1, 1):
    deco.plot([PW / 2 + sgn * 0.45, PW / 2 + sgn * 4.6], [11.46, 11.46], color=INK, lw=0.9)
    deco.plot([PW / 2 + sgn * 0.45, PW / 2 + sgn * 4.6], [11.40, 11.40], color=INK, lw=0.4)
deco.add_patch(Polygon([(PW / 2, 11.58), (PW / 2 + 0.16, 11.43), (PW / 2, 11.28), (PW / 2 - 0.16, 11.43)], closed=True, fc=RED, ec=INK, lw=0.7))
deco.text(PW / 2, 11.17, 'every building, street and shore, drawn from satellite footprints and OpenStreetMap', ha='center', va='center', fontsize=10.2, style='italic', color=INK2)

# compass rose (over open water, upper left of the plan)
RX, RY, RR = 2.15, 9.72, 0.78
n_under_rose = int(((cx >= XLIM[0] + (RX - RR - WX) * M_PER_IN) & (cx <= XLIM[0] + (RX + RR - WX) * M_PER_IN) &
                    (cy >= YLIM[0] + (RY - RR - WY) * M_PER_IN) & (cy <= YLIM[0] + (RY + RR - WY) * M_PER_IN)).sum())
deco.add_patch(Circle((RX, RY), RR * 0.62, fill=False, ec=INK, lw=0.8)); deco.add_patch(Circle((RX, RY), RR * 0.56, fill=False, ec=INK, lw=0.4))
for ang, r_out, wdt in [(a, RR if a % 90 == 0 else RR * 0.62, 0.11 if a % 90 == 0 else 0.07) for a in range(0, 360, 45)]:
    t = math.radians(90 - ang)
    tip = (RX + r_out * math.cos(t), RY + r_out * math.sin(t))
    l = (RX + wdt * math.cos(t + math.pi / 2), RY + wdt * math.sin(t + math.pi / 2)); r = (RX + wdt * math.cos(t - math.pi / 2), RY + wdt * math.sin(t - math.pi / 2))
    deco.add_patch(Polygon([tip, l, (RX, RY)], closed=True, fc=INK if ang % 90 == 0 else INK3, ec=INK, lw=0.5))
    deco.add_patch(Polygon([tip, r, (RX, RY)], closed=True, fc=PAPER, ec=INK, lw=0.5))
deco.add_patch(Polygon([(RX, RY + RR), (RX + 0.11, RY + 0.1), (RX, RY), (RX - 0.11, RY + 0.1)], closed=True, fc=RED, ec=INK, lw=0.5))
deco.text(RX, RY + RR + 0.14, 'N', ha='center', va='bottom', fontsize=13, fontweight='bold', color=INK)

# label on the open water
sx_, sy_ = WX + (499300 - XLIM[0]) / M_PER_IN, WY + (1156250 - YLIM[0]) / M_PER_IN
deco.text(sx_, sy_, 'G U L F   O F   A D E N', ha='center', va='center', rotation=17, fontsize=13, style='italic', color=SEA_INK)

# scale of metres, bottom left: four alternating bars of 500 m
BX, BY, BW_ = 0.85, 1.05, 500.0 / M_PER_IN
for k in range(4):
    deco.add_patch(Rectangle((BX + k * BW_, BY), BW_, 0.075, fc=INK if k % 2 == 0 else PAPER, ec=INK, lw=0.7))
for k, lab in enumerate(('0', '500', '1,000', '1,500', '2,000')):
    deco.text(BX + k * BW_, BY - 0.07, lab, ha='center', va='top', fontsize=7.6, color=INK)
deco.text(BX + 2 * BW_, BY + 0.17, 'S C A L E   O F   M E T R E S', ha='center', va='bottom', fontsize=7.8, color=INK)

# notes
km_roads = sum(len(v) for v in osm['roads'].values())
notes = (
    'Each footprint inside the frame is a block of ink; open ground and streets are left as paper.',
    'Streets, piers and the shore: OpenStreetMap contributors (ODbL), queried 6 November 2026.',
    'Footprints: Google Open Buildings v3, machine-detected from satellite imagery, not a survey.',
    f'{N_FR:,} are drawn; {N_ALL - N_FR:,} more in the cut-out lie beyond the frame.',
    'The style is old; the data is not. WGS 84 / UTM zone 38N (EPSG:32638).',
)
for k, t in enumerate(notes):
    deco.text(4.3, 1.34 - 0.17 * k, t, ha='left', va='center', fontsize=7.7, style='italic', color=INK2)
deco.text(BX, 0.66, f'{N_FR:,} buildings drawn', ha='left', va='center', fontsize=9.6, color=INK, fontweight='bold')

fig.savefig(OUT, dpi=DPI, facecolor=PAPER)
print('saved', OUT)

# ---------------------------------------------------------------- tables
fr_area = float(area[in_frame].sum() / 1e6)
n_town_fr = int((town & in_frame).sum())
KEY = dict(dpi=DPI, png=OUT.name, frame_e_m=[XLIM[0], XLIM[1]], frame_n_m=[round(YLIM[0], 1), round(YLIM[1], 1)], scale_m_per_inch=round(M_PER_IN, 2),
           footprints_in_cutout=N_ALL, footprints_in_frame=N_FR, footprints_beyond_frame=N_ALL - N_FR, town_footprints=int(town.sum()), town_footprints_in_frame=n_town_fr,
           footprint_area_km2_in_frame=round(fr_area, 3), median_footprint_m2_in_frame=round(float(np.median(area[in_frame])), 1),
           osm_ways_drawn={'coastline': len(osm['coastline']), 'roads': km_roads, 'pier': len(osm['pier']), 'breakwater': len(osm['breakwater'])},
           osm_timestamp=log['osm_timestamp'], sea_share_of_frame_pct=round(100 * sea_share_frame, 1), footprint_centres_in_sea=n_in_sea,
           sea_footprints_distance_to_coast_pier_or_breakwater_m=dict(median=round(float(np.median(d_sea)), 1), max=round(float(d_sea.max()), 1)) if n_in_sea else None,
           footprints_under_compass_rose=n_under_rose)
OUT_KEY.write_text(json.dumps(KEY, indent=2), encoding='utf-8')
with open(OUT_STATS, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['quantity', 'value'])
    for k in ('footprints_in_cutout', 'footprints_in_frame', 'footprints_beyond_frame', 'town_footprints', 'town_footprints_in_frame', 'footprint_area_km2_in_frame',
              'median_footprint_m2_in_frame', 'sea_share_of_frame_pct', 'footprint_centres_in_sea', 'footprints_under_compass_rose'):
        w.writerow([k, KEY[k]])
print(f"frame {W_M / 1000:.0f} x {H_M / 1000:.1f} km; footprints in frame {N_FR:,} (town {n_town_fr:,}); area {fr_area:.2f} km2; under the compass rose {n_under_rose}; in the sea {n_in_sea}")
