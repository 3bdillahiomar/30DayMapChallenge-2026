"""#30DayMapChallenge 2026 | Day 8: Utopia | The 15 centres of Borama. Version 1.

A thought experiment: if every neighbourhood of Borama had a centre (a school, a clinic and a market), where would 15 centres go so that almost everyone lives
close to one? The centres are imaginary. Their places come from k-means clustering of the town's building positions, each centre then moved to the nearest
building. Each centre owns the ground that is closer to it than to any other (a stained-glass cell); the glass is brightest within a 5-minute walk
(400 m), dimmer within 10 minutes (800 m) and dimmest beyond. Walks are straight lines at 80 m a minute: streets, walls and hills are ignored.

Reads data/ (made by prepare_data.py): borama_buildings.geojson.gz, town.npz, prepare_log.json. Writes outputs/Borama_Centres_Day08_Utopia_v1.png,
Borama_Centres_Stats.csv, Borama_Centres_Curve.csv, Borama_Centres_Centres.csv and Borama_Centres_Key_numbers.json. No downloads. Needs only numpy and matplotlib.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, gzip, json, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Borama_Centres_Day08_Utopia_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"

DAY, PROMPT, CITY = '08', 'UTOPIA', 'BORAMA'
K = 15                                                          # the number of centres
WALK_M_PER_MIN, NEAR_M, FAR_M = 80.0, 400.0, 800.0              # 5 minutes = 400 m, 10 minutes = 800 m
PAL = dict(bg='#242424', band='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F', amber='#F4B860')            # Day 3 v4 'neutral'
HUES = ['#5FBDB6', '#F4B860', '#F0836B', '#9BE0CB', '#8FB8DE', '#D9B8A0']                                                              # glass colours (template teal, amber, coral, mint, blue, sand)
BRIGHT = (1.0, 0.62, 0.30)                                                                                                             # glass brightness: within 400 m, within 800 m, beyond
SEED = 20261107

# ---------------------------------------------------------------- data
feats = json.load(gzip.open(DATA / 'borama_buildings.geojson.gz', 'rt', encoding='utf-8'))['features']
log = json.loads((DATA / 'prepare_log.json').read_text())
town = np.load(DATA / 'town.npz')['town']
N = len(feats)
assert N == log['footprints_in_cutout'] and int(town.sum()) == log['town_footprints']
rings, cx, cy, area = [], np.empty(N), np.empty(N), np.empty(N)
for i, f in enumerate(feats):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    rings.append(r); cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
    area[i] = float(f['properties']['area_in_meters'])
P = np.stack([cx[town], cy[town]], 1)
M = len(P)

# ---------------------------------------------------------------- the centres: k-means, then each centre moved to the nearest building
def kmeans(k, rng, iters=30):
    C = [P[rng.integers(M)]]
    for _ in range(k - 1):
        d2 = np.min([((P - c) ** 2).sum(1) for c in C], axis=0)
        C.append(P[rng.choice(M, p=d2 / d2.sum())])
    C = np.array(C)
    for _ in range(iters):
        lab = ((P[:, None, :] - C[None, :, :]) ** 2).sum(2).argmin(1)
        C = np.array([P[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
    lab = ((P[:, None, :] - C[None, :, :]) ** 2).sum(2).argmin(1)
    return C, float(((P - C[lab]) ** 2).sum())

def centres_for(k, restarts, seed):
    best = None
    for s in range(restarts):
        C, inertia = kmeans(k, np.random.default_rng(seed + 1000 * k + s))
        if best is None or inertia < best[1]:
            best = (C, inertia)
    C = best[0]
    snapped = np.array([P[((P - c) ** 2).sum(1).argmin()] for c in C])         # a centre sits at a building
    d = np.sqrt(((P[:, None, :] - snapped[None, :, :]) ** 2).sum(2))
    return snapped, d.argmin(1), d.min(1)

curve = []
for k in range(1, 41):
    _, _, d = centres_for(k, 3 if k != K else 3, SEED)
    curve.append((k, float(d.mean()), 100 * float((d <= NEAR_M).mean()), 100 * float((d <= FAR_M).mean())))
C, lab, dmin = centres_for(K, 12, SEED)                                           # the map's centres: best of 12 starts
order = np.argsort(-np.bincount(lab, minlength=K))                                # number the centres by size, 1 = the most buildings
rank = np.empty(K, int); rank[order] = np.arange(K)
n_per = np.bincount(lab, minlength=K)
share5, share10 = 100 * float((dmin <= NEAR_M).mean()), 100 * float((dmin <= FAR_M).mean())
share_beyond = 100 - share10
stats = dict(mean=float(dmin.mean()), median=float(np.median(dmin)), p90=float(np.percentile(dmin, 90)), max=float(dmin.max()), share5=share5, share10=share10)
one = centres_for(1, 3, SEED)[2]
print(f'{M:,} town buildings; 1 centre: mean {one.mean():.0f} m; {K} centres: mean {stats["mean"]:.0f} m, median {stats["median"]:.0f} m, 90th pct {stats["p90"]:.0f} m, max {stats["max"]:.0f} m; '
      f'within 400 m {share5:.1f}%, within 800 m {share10:.1f}%, beyond {share_beyond:.1f}%; centres hold {sorted(n_per.tolist(), reverse=True)} buildings')

# ---------------------------------------------------------------- frame and the glass raster
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.165
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
CX0, CY0, W_M = float(log['town_centre_e_n_m'][0]), float(log['town_centre_e_n_m'][1]), 8400.0
M_PER_IN = W_M / PW
H_M = (WIN_T - WIN_B) * M_PER_IN
XLIM, YLIM = (CX0 - W_M / 2, CX0 + W_M / 2), (CY0 - H_M / 2, CY0 + H_M / 2)
in_frame = (cx >= XLIM[0]) & (cx <= XLIM[1]) & (cy >= YLIM[0]) & (cy <= YLIM[1])
assert in_frame[town].all(), 'the town lies inside the frame'
PX = 8.0
nx, ny = int(W_M / PX), int(H_M / PX)
gx = XLIM[0] + (np.arange(nx) + 0.5) * PX
gy = YLIM[1] - (np.arange(ny) + 0.5) * PX                                          # row 0 is the top
dd = np.sqrt((gx[None, :, None] - C[:, 0][None, None, :]) ** 2 + (gy[:, None, None] - C[:, 1][None, None, :]) ** 2)
cell, dpx = dd.argmin(2), dd.min(2)                                                # the cell each pixel belongs to, and its distance to that centre
occ, _, _ = np.histogram2d(cy[town], cx[town], bins=[np.append(gy[::-1] - PX / 2, gy[0] + PX / 2), np.append(gx - PX / 2, gx[-1] + PX / 2)])
occ = occ[::-1]
def blur(a, s):
    h, w = a.shape
    kern = np.exp(-2 * np.pi ** 2 * s ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None, :] ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * kern, s=(h, w))
built = blur((occ > 0).astype(float), 11.0) > 0.075                                # the glass is cut to the built-up area (about 90 to 150 m around the buildings)
adj = [set() for _ in range(K)]                                                    # which cells touch, to colour neighbours differently
for a, b in ((cell[:, :-1], cell[:, 1:]), (cell[:-1, :], cell[1:, :])):
    m = (a != b) & built[:a.shape[0], :a.shape[1]]
    for u, v in set(zip(a[m].tolist(), b[m].tolist())):
        adj[u].add(v); adj[v].add(u)
colour_of = {}
for u in sorted(range(K), key=lambda j: -len(adj[j])):
    used = {colour_of[v] for v in adj[u] if v in colour_of}
    colour_of[u] = next(c for c in range(len(HUES)) if c not in used)
bgc = np.array([int(PAL['bg'][i:i + 2], 16) / 255 for i in (1, 3, 5)])
hue_rgb = np.array([[int(HUES[colour_of[j]][i:i + 2], 16) / 255 for i in (1, 3, 5)] for j in range(K)])
band = np.where(dpx <= NEAR_M, BRIGHT[0], np.where(dpx <= FAR_M, BRIGHT[1], BRIGHT[2]))
img = bgc[None, None, :] + (hue_rgb[cell] - bgc[None, None, :]) * (0.80 * band)[..., None]
img = np.where(built[..., None], img, bgc[None, None, :])
lead = np.zeros((ny, nx), bool)                                                    # lead lines between cells
lead[:, :-1] |= cell[:, :-1] != cell[:, 1:]; lead[:-1, :] |= cell[:-1, :] != cell[1:, :]
img = np.where((lead & built)[..., None], np.array([int(PAL['band'][i:i + 2], 16) / 255 for i in (1, 3, 5)])[None, None, :], img)

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1)
TA = page.transAxes
axm = fig.add_axes([0, WIN_B / PH, 1, (WIN_T - WIN_B) / PH], facecolor=PAL['bg'])
axm.imshow(img, extent=(XLIM[0], XLIM[1], YLIM[0], YLIM[1]), origin='upper', interpolation='bilinear', zorder=1)
out = in_frame & ~town
axm.add_collection(PolyCollection([rings[j] for j in np.flatnonzero(out)], facecolors='#6E7780', edgecolors='#6E7780', linewidths=0.1, zorder=2))
axm.add_collection(PolyCollection([rings[j] for j in np.flatnonzero(town)], facecolors='#FFFFFF', edgecolors='#FFFFFF', linewidths=0.1, alpha=0.82, zorder=3))
axm.scatter(C[:, 0], C[:, 1], s=210, c='white', edgecolor=PAL['band'], linewidths=1.8, zorder=6)
for j in range(K):
    axm.text(C[j, 0], C[j, 1], str(rank[j] + 1), ha='center', va='center', fontsize=8.6, fontweight='bold', color=PAL['band'], zorder=7)
axm.set_xlim(*XLIM); axm.set_ylim(*YLIM); axm.set_aspect('equal'); axm.set_axis_off()
sbx, sby = XLIM[1] - 0.5 * M_PER_IN - 2000, YLIM[0] + 0.45 * M_PER_IN                # 2 km scale bar
from matplotlib import patheffects as pe
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
axm.plot([sbx, sbx + 2000], [sby, sby], color='white', lw=2.2, solid_capstyle='butt', zorder=9, path_effects=[pe.Stroke(linewidth=4.4, foreground=PAL['band']), pe.Normal()])
for xx in (sbx, sbx + 2000):
    axm.plot([xx, xx], [sby - 90, sby + 90], color='white', lw=1.2, zorder=9)
axm.text(sbx + 1000, sby + 160, '2 km', color='white', ha='center', va='bottom', fontsize=9, zorder=9, path_effects=HALO)
axm.annotate('', xy=(XLIM[1] - 0.6 * M_PER_IN, YLIM[1] - 0.3 * M_PER_IN), xytext=(XLIM[1] - 0.6 * M_PER_IN, YLIM[1] - 0.8 * M_PER_IN), zorder=9,
             arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=14, path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['band']), pe.Normal()]))
axm.text(XLIM[1] - 0.6 * M_PER_IN, YLIM[1] - 0.87 * M_PER_IN, 'N', ha='center', va='top', fontsize=10, color='white', zorder=9, path_effects=HALO)

# chart: share of the town's buildings within 5 and 10 minutes against the number of centres (upper left)
CHX, CHY, CHW, CHH = 0.3, WIN_T - 3.15, 4.0, 2.85
x_m = lambda xin: XLIM[0] + xin * M_PER_IN
y_m = lambda yin: YLIM[0] + (yin - WIN_B) * M_PER_IN
n_under_chart = int(((cx[town] >= x_m(CHX - 0.1)) & (cx[town] <= x_m(CHX + CHW + 0.1)) & (cy[town] >= y_m(CHY - 0.1)) & (cy[town] <= y_m(CHY + CHH + 0.1))).sum())
page.add_patch(Rectangle(((CHX - 0.1) / PW, (CHY - 0.1) / PH), (CHW + 0.2) / PW, (CHH + 0.2) / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9, alpha=0.95, zorder=8))
page.text((CHX + 0.1) / PW, (CHY + CHH - 0.03) / PH, 'HOW MANY CENTRES DOES IT TAKE?', transform=TA, ha='left', va='top', fontsize=8.4, fontweight='bold', color=PAL['teal'], zorder=9)
axc = fig.add_axes([(CHX + 0.62) / PW, (CHY + 0.5) / PH, (CHW - 0.8) / PW, (CHH - 0.95) / PH], facecolor=PAL['band']); axc.set_zorder(10)
ks = [c[0] for c in curve]
axc.plot(ks, [c[3] for c in curve], color=PAL['amber'], lw=1.8, label='within 10 min (800 m)')
axc.plot(ks, [c[2] for c in curve], color='#F0836B', lw=1.8, label='within 5 min (400 m)')
axc.plot([K], [share10], 'o', color='white', ms=5, zorder=5); axc.plot([K], [share5], 'o', color='white', ms=5, zorder=5)
axc.axvline(K, color='white', lw=0.7, ls=':', alpha=0.6)
axc.set_xlim(1, 40); axc.set_ylim(0, 103); axc.set_xticks([1, 10, 15, 20, 30, 40]); axc.set_yticks([0, 25, 50, 75, 100])
axc.set_yticklabels(['0', '25', '50', '75', '100%'])
axc.tick_params(colors=PAL['muted'], labelsize=7.4, length=2.5)
axc.set_xlabel('number of centres', color=PAL['muted'], fontsize=7.8, labelpad=2)
axc.legend(loc='lower right', fontsize=7.4, frameon=False, labelcolor='white', handlelength=1.4)
for s in axc.spines.values():
    s.set_edgecolor(PAL['rule'])

# the big number, lower left
BX, BY, BW, BH = 0.3, WIN_B + 0.3, 4.3, 1.55
n_under_box = int(((cx[town] >= x_m(BX - 0.1)) & (cx[town] <= x_m(BX + BW + 0.1)) & (cy[town] >= y_m(BY - 0.1)) & (cy[town] <= y_m(BY + BH + 0.1))).sum())
page.add_patch(Rectangle(((BX - 0.1) / PW, (BY - 0.1) / PH), (BW + 0.2) / PW, (BH + 0.2) / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9, alpha=0.95, zorder=8))
page.text((BX + 0.1) / PW, (BY + BH - 0.05) / PH, f'{share10:.0f}%', transform=TA, ha='left', va='top', fontsize=48, fontweight='bold', color=PAL['amber'], zorder=9)
for k, s in enumerate(("of the town's buildings", 'would be within a', '10-minute walk of a centre')):
    page.text((BX + 1.95) / PW, (BY + BH - 0.13 - 0.27 * k) / PH, s, transform=TA, ha='left', va='top', fontsize=11.2, color='white', zorder=9)
page.text((BX + 0.1) / PW, (BY + 0.08) / PH, f'and {share5:.0f}% within 5 minutes; the average walk is {stats["mean"]:.0f} m', transform=TA, ha='left', va='bottom', fontsize=8.8, color=PAL['muted'], zorder=9)

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.020, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.057, f'T H E   {K}   C E N T R E S   O F   B O R A M A', transform=TA, ha='center', va='center', fontsize=30, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.087, 'If every neighbourhood had a centre, how far would anyone have to walk?', transform=TA, ha='center', va='center', fontsize=14.5, color=PAL['muted'], zorder=13)

# legend + notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.045, BOT - 0.016, 'EACH CENTRE OWNS THE GROUND CLOSER TO IT THAN TO ANY OTHER  ·  THE GLASS IS BRIGHTEST NEAR THE CENTRE', transform=TA, ha='left', va='center', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
SW, SH = 0.021, 0.021 * 12 / 14
for x0, b, name, sub in ((0.045, BRIGHT[0], 'Within 5 minutes', f'{share5:.1f}% of the town\'s buildings  (400 m)'),
                         (0.35, BRIGHT[1], 'Within 10 minutes', f'{share10 - share5:.1f}% more  (800 m)'),
                         (0.62, BRIGHT[2], 'Further than 10 minutes', f'{share_beyond:.1f}% of the town\'s buildings')):
    yy = BOT - 0.047
    page.add_patch(Rectangle((x0, yy - SH / 2), SW, SH, transform=TA, fc=tuple(bgc + (hue_rgb[0] - bgc) * 0.8 * b), ec='none', zorder=13))
    page.text(x0 + SW + 0.01, yy + 0.0055, name, transform=TA, ha='left', va='center', fontsize=10, color='white', zorder=13)
    page.text(x0 + SW + 0.01, yy - 0.0105, sub, transform=TA, ha='left', va='center', fontsize=8.8, color=PAL['muted'], zorder=13)
page.scatter([0.87], [BOT - 0.047], s=90, c='white', edgecolor=PAL['band'], linewidths=1.4, transform=TA, zorder=13)
page.text(0.88, BOT - 0.047, 'a centre', transform=TA, ha='left', va='center', fontsize=10, color='white', zorder=13)
under = ('the chart and the number box cover no building' if n_under_chart + n_under_box == 0 else f'the chart and the number box cover {n_under_chart + n_under_box} town buildings')
notes = (
    f'A thought experiment, not a plan: the {K} centres are imaginary, placed by clustering the {M:,} town buildings and moved to the nearest building; 1 is the busiest.',
    "Distances are straight lines to the nearest centre at 80 m a minute; streets, walls, hills and land ownership are ignored. White blocks are the town's buildings.",
    f"Footprints: Google Open Buildings v3, machine-detected, not a survey. The town is the largest group linked within 150 m; {int(out.sum()):,} more lie outside it (grey, not counted).",
    f'WGS 84 / UTM zone 38N (EPSG:32638). The glass is cut to the built-up area, about 100 m around the buildings; {under}.',
)
for txt, yy in zip(notes, (0.0815, 0.0645, 0.0475, 0.0305)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=7.8, color=PAL['muted'], zorder=13)
page.text(0.045, 0.0105, '#30DayMapChallenge 2026  |  Day 8: Utopia', transform=TA, ha='left', va='center', fontsize=7.8, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT, f'; under the chart {n_under_chart}, under the number box {n_under_box}; footprints outside the town in the frame {int(out.sum()):,}')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Borama_Centres_Curve.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['centres', 'mean_walk_m', 'share_within_400m_pct', 'share_within_800m_pct'])
    for k, m_, a, b in curve:
        w.writerow([k, round(m_), f'{a:.1f}', f'{b:.1f}'])
with open(OUTPUT / 'Borama_Centres_Centres.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['centre_number', 'buildings_served', 'easting_m_epsg32638', 'northing_m_epsg32638'])
    for j in order:
        w.writerow([rank[j] + 1, int(n_per[j]), round(float(C[j, 0]), 1), round(float(C[j, 1]), 1)])
with open(OUTPUT / 'Borama_Centres_Stats.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['quantity', 'value'])
    for k_, v_ in (('town_buildings', M), ('centres', K), ('mean_walk_m', round(stats['mean'])), ('median_walk_m', round(stats['median'])), ('p90_walk_m', round(stats['p90'])),
                   ('max_walk_m', round(stats['max'])), ('share_within_400m_pct', round(share5, 1)), ('share_within_800m_pct', round(share10, 1)), ('share_beyond_800m_pct', round(share_beyond, 1)),
                   ('one_centre_mean_walk_m', round(float(one.mean())))):
        w.writerow([k_, v_])
(OUTPUT / 'Borama_Centres_Key_numbers.json').write_text(json.dumps(dict(
    dpi=DPI, png=OUT.name, centres=K, town_buildings=M, footprints_in_cutout=N, footprints_outside_town_in_frame=int(out.sum()), seed=SEED, walk_m_per_min=WALK_M_PER_MIN,
    mean_walk_m=round(stats['mean'], 1), median_walk_m=round(stats['median'], 1), p90_walk_m=round(stats['p90'], 1), max_walk_m=round(stats['max'], 1),
    share_within_400m_pct=round(share5, 1), share_within_800m_pct=round(share10, 1), share_beyond_800m_pct=round(share_beyond, 1), one_centre_mean_walk_m=round(float(one.mean()), 1),
    buildings_per_centre=sorted(n_per.tolist(), reverse=True), town_centre_lon_lat=log['town_centre_lon_lat'], frame_e_m=list(XLIM), frame_n_m=[round(v, 1) for v in YLIM],
    buildings_under_chart=n_under_chart, buildings_under_number_box=n_under_box, glass_colours_used=len(set(colour_of.values()))), indent=2), encoding='utf-8')
