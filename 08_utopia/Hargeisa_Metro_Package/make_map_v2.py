"""#30DayMapChallenge 2026 | Day 8: Utopia | A metro for Hargeisa. Version 2: the same map, recoloured.

Version 2 changes colours only: a light cream page with navy, ochre, teal, terracotta and purple (picked from a friend's two sample maps). Data, method, seed, layout and
text are those of version 1, so every number is the same; the script checks this against version 1's CSVs and key-numbers file and does not rewrite them.

An imaginary train network built from where people live. Stations are placed by clustering the city's building positions (k-means) and each is moved to the
nearest building; four lines cross at a central interchange, drawn at 45-degree angles between stations like a transit map. Buildings are coloured by how far
they are from the nearest station (5 minutes = 400 m, 10 minutes = 800 m at 80 m a minute, straight lines). A dashed arm points towards Berbera. Nothing here is
a plan: no cost, ridership, geology or land is considered, and OpenStreetMap shows no railway in or between the two cities.

Reads data/ (made by prepare_data.py): hargeisa_buildings.geojson.gz, city.npz, prepare_log.json. Writes outputs/Hargeisa_Metro_Day08_Utopia_v2.png and Hargeisa_Metro_Key_numbers_v2.json; stops if the numbers differ from version 1. No downloads. Needs only numpy and matplotlib.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, gzip, itertools, json, math, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Hargeisa_Metro_Day08_Utopia_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"

DAY, PROMPT, CITY = '08', 'UTOPIA', 'HARGEISA'
K = 40                                                         # stations (four lines of about ten)
NL = 4                                                         # lines; each is two opposite arms of 360 / (2 * NL) degrees
NEAR_M, FAR_M = 400.0, 800.0                                   # 5 and 10 minutes at 80 m a minute
SEED = 20261107
# light palette read from the two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C, teal 1E788A, terracotta C05436, purple 5A369C, stone C6C3B4.
# 'muted' is the sample's grey-brown (96907E) made darker so small notes reach a contrast of 5:1 on the cream page; 'amber_text' is the sample's darker ochre for the big number.
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6F6A5B', teal='#1E788A', rule='#D8CFBC', amber='#C68A0C', amber_text='#AE7200')
INK = PAL['ink']
LINE_COL = ['#5A3696', '#1E788A', '#C68A0C', '#C05436']                                                                                # the four lines: purple, teal, ochre, terracotta
B_NEAR, B_MID, B_FAR, B_OUT = '#182A36', '#8DB4BD', '#E08C72', '#C6C3B4'                                                             # buildings: within 400 m (navy), 800 m (pale teal), further (pale terracotta), outside the city (stone)

# ---------------------------------------------------------------- data
feats = json.load(gzip.open(DATA / 'hargeisa_buildings.geojson.gz', 'rt', encoding='utf-8'))['features']
log = json.loads((DATA / 'prepare_log.json').read_text())
dz = np.load(DATA / 'city.npz')
city, cx, cy, berbera = dz['city'], dz['cx'], dz['cy'], dz['berbera']
N = len(feats); assert N == log['footprints'] == len(city)
rings = []
for f in feats:
    g = f['geometry']
    rings.append(np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float))
P = np.stack([cx[city], cy[city]], 1)
M = len(P)
assert M == log['city_footprints']

def nearest(P_, S_):                                          # distance to the nearest station and its index, in chunks
    d = np.empty(len(P_)); idx = np.empty(len(P_), int)
    for i in range(0, len(P_), 20000):
        dd = np.sqrt(((P_[i:i + 20000, None, :] - S_[None, :, :]) ** 2).sum(2))
        idx[i:i + 20000] = dd.argmin(1); d[i:i + 20000] = dd.min(1)
    return d, idx

def kmeans(k, rng, iters=25):
    C = [P[rng.integers(M)]]
    for _ in range(k - 1):
        d2 = np.min([((P - c) ** 2).sum(1) for c in C], axis=0)
        C.append(P[rng.choice(M, p=d2 / d2.sum())])
    C = np.array(C)
    for _ in range(iters):
        _, lab = nearest(P, C)
        C = np.array([P[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
    d, lab = nearest(P, C)
    return C, float((d ** 2).sum())

def snap(C):                                                  # move each centre to the nearest building
    return np.array([P[((P - c) ** 2).sum(1).argmin()] for c in C])

curve = []
for k in range(10, 61, 5):
    C_, _ = kmeans(k, np.random.default_rng(SEED + 1000 * k))
    d_, _ = nearest(P, snap(C_))
    curve.append((k, float(d_.mean()), 100 * float((d_ <= NEAR_M).mean()), 100 * float((d_ <= FAR_M).mean())))
best = None
for s in range(6):
    C_, inertia = kmeans(K, np.random.default_rng(SEED + 1000 * K + s))
    if best is None or inertia < best[1]:
        best = (C_, inertia)
S = snap(best[0])
dmin, near_idx = nearest(P, S)
share5, share10 = 100 * float((dmin <= NEAR_M).mean()), 100 * float((dmin <= FAR_M).mean())
curve = [(k_, float(dmin.mean()), share5, share10) if k_ == K else (k_, m_, a_, b_) for k_, m_, a_, b_ in curve]          # the chart's point at K is the final solution
mean_walk, p90, dmax = float(dmin.mean()), float(np.percentile(dmin, 90)), float(dmin.max())
print(f'{M:,} city buildings; {K} stations: mean walk {mean_walk:.0f} m, 90th pct {p90:.0f} m, max {dmax:.0f} m; within 400 m {share5:.1f}%, within 800 m {share10:.1f}%')

# ---------------------------------------------------------------- the network: three lines through a central interchange
med = np.median(P, axis=0)
c_i = int(((S - med) ** 2).sum(1).argmin())                                         # the interchange: the station nearest the middle of the city
bearing = np.degrees(np.arctan2(S[:, 0] - S[c_i, 0], S[:, 1] - S[c_i, 1])) % 360
others = np.array([i for i in range(K) if i != c_i])
NA = 2 * NL; ARC = 360.0 / NA
pick = None
for off in np.arange(0.0, ARC, 5.0):                                                # 2 * NL arms; the turn that leaves every arm with the most stations
    arm_ = ((bearing[others] - off) // ARC).astype(int) % NA
    sc = int(np.bincount(arm_, minlength=NA).min())
    if pick is None or sc > pick[0]:
        pick = (sc, float(off), arm_)
arm_of = dict(zip(others.tolist(), pick[2].tolist()))
def along(a):                                                                         # stations of arm a in the order that makes the shortest path out from the interchange (every order tried; arms have at most 7 stations)
    members = [int(i) for i in others if arm_of[int(i)] == a]
    assert len(members) <= 8
    plen = lambda o: sum(float(np.hypot(*(S[b] - S[a_]))) for a_, b in zip([c_i] + list(o), o))
    return list(min(itertools.permutations(sorted(members)), key=plen))
arms = {a: along(a) for a in range(NA)}
lines = []                                                                          # line j = arm j reversed, the interchange, arm j + NL
for j in range(NL):
    lines.append(list(reversed(arms[j])) + [c_i] + arms[j + NL])
assert sorted(set(i for ln in lines for i in ln)) == list(range(K)), 'every station is on a line'

def octi(p, q, prev):
    d = q - p; sx, sy = np.sign(d[0]), np.sign(d[1]); dg = min(abs(d[0]), abs(d[1]))
    if dg < 1e-6 or abs(abs(d[0]) - abs(d[1])) < 1e-6:
        return [p, q], (q - p) / (np.hypot(*(q - p)) + 1e-9)
    diag = np.array([sx * dg, sy * dg]); rest = d - diag
    A = [p, p + diag, q]; B = [p, p + rest, q]                                      # diagonal first, or straight first
    dirA, dirB = diag / np.hypot(*diag), rest / np.hypot(*rest)
    use_a = prev is not None and float(dirA @ prev) > float(dirB @ prev)
    path = A if use_a else B
    last = (path[2] - path[1]) / np.hypot(*(path[2] - path[1]))
    return path, last

routes, link_m = [], []
for j, ln in enumerate(lines):
    for arm_list, rev in ((lines[j][:lines[j].index(c_i) + 1][::-1], False), (lines[j][lines[j].index(c_i):], False)):
        pts = [S[i] for i in arm_list]
        path, prev = [pts[0]], None
        for a, b in zip(pts[:-1], pts[1:]):
            seg, prev = octi(a, b, prev)
            path += seg[1:]
            link_m.append(float(np.hypot(*(b - a))))
        routes.append((j, np.array(path)))
line_len = [sum(float(np.hypot(*(S[b] - S[a]))) for a, b in zip(ln[:-1], ln[1:])) for ln in lines]
assert abs(sum(line_len) - sum(link_m)) < 1e-6
codes = {}
for j, ln in enumerate(lines):
    for n_, i in enumerate(ln):
        codes[i] = 'C' if i == c_i else f'{j + 1}.{n_ + 1}'
B_STATION = np.array(berbera)
to_b = B_STATION - np.array(med)
dist_berbera_km = float(np.hypot(*to_b)) / 1000
u_b = to_b / np.hypot(*to_b)
bearing_berbera = float(np.degrees(np.arctan2(u_b[0], u_b[1])) % 360)
ne_i = int((S @ u_b).argmax())                                                      # the station furthest towards Berbera
print(f'arm turn {pick[1]:.0f} deg, stations on the {NA} arms {[len(arms[a]) for a in range(NA)]}')
print(f'interchange: station {c_i} at E {S[c_i][0]:.0f} N {S[c_i][1]:.0f}; stations per line {[len(l) for l in lines]}; line lengths (km, straight between stations) {[round(v / 1000, 1) for v in line_len]}; '
      f'Berbera {dist_berbera_km:.0f} km at bearing {bearing_berbera:.0f}; mean hop {np.mean(link_m):.0f} m')

# ---------------------------------------------------------------- frame and raster
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.19
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
CX0 = (log['city_extent_e_m'][0] + log['city_extent_e_m'][1]) / 2
CY0 = (log['city_extent_n_m'][0] + log['city_extent_n_m'][1]) / 2
W_M = 22000.0
M_PER_IN = W_M / PW
H_M = (WIN_T - WIN_B) * M_PER_IN
XLIM, YLIM = (CX0 - W_M / 2, CX0 + W_M / 2), (CY0 - H_M / 2, CY0 + H_M / 2)
assert log['city_extent_e_m'][0] > XLIM[0] and log['city_extent_e_m'][1] < XLIM[1] and log['city_extent_n_m'][0] > YLIM[0] and log['city_extent_n_m'][1] < YLIM[1]
PXG = 40.0
nx, ny = int(W_M / PXG), int(H_M / PXG)
gx = XLIM[0] + (np.arange(nx) + 0.5) * PXG
gy = YLIM[1] - (np.arange(ny) + 0.5) * PXG
dpx = np.sqrt((gx[None, :, None] - S[:, 0][None, None, :]) ** 2 + (gy[:, None, None] - S[:, 1][None, None, :]) ** 2).min(2)
glow = np.zeros((ny, nx, 4)); glow[..., :3] = [int(PAL['amber'][i:i + 2], 16) / 255 for i in (1, 3, 5)]
glow[..., 3] = np.where(dpx <= NEAR_M, 0.22, np.where(dpx <= FAR_M, 0.11, 0.0))

# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1)
TA = page.transAxes
axm = fig.add_axes([0, WIN_B / PH, 1, (WIN_T - WIN_B) / PH], facecolor=PAL['bg'])
axm.imshow(glow, extent=(XLIM[0], XLIM[1], YLIM[0], YLIM[1]), origin='upper', interpolation='bilinear', zorder=1)
band_of = np.where(dmin <= NEAR_M, 0, np.where(dmin <= FAR_M, 1, 2))
city_idx = np.flatnonzero(city)
for k_, colour, alpha in ((2, B_FAR, 0.9), (1, B_MID, 0.85), (0, B_NEAR, 0.9)):
    js = city_idx[band_of == k_]
    axm.add_collection(PolyCollection([rings[j] for j in js], facecolors=colour, edgecolors=colour, linewidths=0.1, alpha=alpha, zorder=3))
outside = np.flatnonzero(~city)
axm.add_collection(PolyCollection([rings[j] for j in outside], facecolors=B_OUT, edgecolors=B_OUT, linewidths=0.1, zorder=2))
CASE = [pe.Stroke(linewidth=7.0, foreground=PAL['band']), pe.Normal()]
for j, path in routes:
    axm.plot(path[:, 0], path[:, 1], color=LINE_COL[j], lw=4.2, solid_capstyle='round', solid_joinstyle='round', zorder=6, path_effects=CASE)
# the arm towards Berbera
x0_, y0_ = S[ne_i]
tmax = min(((XLIM[1] - 700 - x0_) / u_b[0]) if u_b[0] > 0 else 1e9, ((YLIM[1] - 700 - y0_) / u_b[1]) if u_b[1] > 0 else 1e9)
axm.plot([x0_, x0_ + u_b[0] * tmax], [y0_, y0_ + u_b[1] * tmax], color=INK, lw=2.2, ls=(0, (4, 3)), zorder=5, path_effects=[pe.Stroke(linewidth=4.6, foreground=PAL['band']), pe.Normal()])
axm.annotate('', xy=(x0_ + u_b[0] * tmax, y0_ + u_b[1] * tmax), xytext=(x0_ + u_b[0] * (tmax - 900), y0_ + u_b[1] * (tmax - 900)), zorder=7,
             arrowprops=dict(arrowstyle='-|>', color=INK, lw=2.0, mutation_scale=16))
axm.text(x0_ + u_b[0] * tmax - 350, y0_ + u_b[1] * tmax - 120, f'to Berbera\n{dist_berbera_km:.0f} km (straight line)', color=INK, fontsize=10, fontweight='bold', ha='right', va='bottom', zorder=8, linespacing=1.3,
         path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
for i in range(K):
    big = i == c_i
    axm.scatter([S[i][0]], [S[i][1]], s=250 if big else 60, c='#FFFFFF', edgecolor=INK, linewidths=2.4 if big else 1.7, zorder=8)
    if big:
        axm.scatter([S[i][0]], [S[i][1]], s=70, c=INK, zorder=9)
    else:
        axm.text(S[i][0] + 150, S[i][1] + 130, codes[i], color=INK, fontsize=6.6, fontweight='bold', ha='left', va='bottom', zorder=9, path_effects=[pe.withStroke(linewidth=2.2, foreground=PAL['band'])])
avoid = [S[i] for i in range(K) if i != c_i] + [S[i] + np.array([330.0, 260.0]) for i in range(K) if i != c_i]       # stations and their codes
for _, path_ in routes:
    for a_, b_ in zip(path_[:-1], path_[1:]):
        avoid += [a_ + (b_ - a_) * t for t in np.linspace(0, 1, max(2, int(np.hypot(*(b_ - a_)) / 60)))]
avoid = np.array(avoid); LW, LH = 1500.0, 330.0                                                                                # the label's size in metres
best_l = None
for d_ in (330.0, 460.0, 600.0):
    for ha_, va_, sx, sy in (('left', 'bottom', 1, 1), ('left', 'top', 1, -1), ('right', 'bottom', -1, 1), ('right', 'top', -1, -1), ('center', 'bottom', 0, 1), ('center', 'top', 0, -1)):
        ax_, ay_ = S[c_i][0] + sx * d_, S[c_i][1] + sy * d_
        lx = ax_ - (0 if ha_ == 'left' else LW if ha_ == 'right' else LW / 2); ly = ay_ - (0 if va_ == 'bottom' else LH)
        ddx = np.maximum(np.maximum(lx - avoid[:, 0], avoid[:, 0] - (lx + LW)), 0); ddy = np.maximum(np.maximum(ly - avoid[:, 1], avoid[:, 1] - (ly + LH)), 0)
        clear = float(np.hypot(ddx, ddy).min())
        if best_l is None or clear > best_l[0] + 1e-9:
            best_l = (clear, ax_, ay_, ha_, va_)
print(f'interchange label: clearance {best_l[0]:.0f} m, {best_l[3]} {best_l[4]}')
axm.text(best_l[1], best_l[2], 'interchange', color=INK, fontsize=8.2, fontweight='bold', ha=best_l[3], va=best_l[4], zorder=9, path_effects=[pe.withStroke(linewidth=2.6, foreground=PAL['band'])])
axm.set_xlim(*XLIM); axm.set_ylim(*YLIM); axm.set_aspect('equal'); axm.set_axis_off()
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
sbx, sby = XLIM[0] + 0.5 * M_PER_IN, YLIM[0] + 0.4 * M_PER_IN                           # 5 km scale bar, lower left
axm.plot([sbx, sbx + 5000], [sby, sby], color=INK, lw=2.2, solid_capstyle='butt', zorder=9, path_effects=[pe.Stroke(linewidth=4.4, foreground=PAL['band']), pe.Normal()])
for xx in (sbx, sbx + 5000):
    axm.plot([xx, xx], [sby - 170, sby + 170], color=INK, lw=1.2, zorder=9)
axm.text(sbx + 2500, sby + 300, '5 km', color=INK, ha='center', va='bottom', fontsize=9, zorder=9, path_effects=HALO)
axm.annotate('', xy=(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.3 * M_PER_IN), xytext=(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.8 * M_PER_IN), zorder=9,
             arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14, path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['band']), pe.Normal()]))
axm.text(XLIM[0] + 0.55 * M_PER_IN, YLIM[1] - 0.87 * M_PER_IN, 'N', ha='center', va='top', fontsize=10, color=INK, zorder=9, path_effects=HALO)

x_m = lambda xin: XLIM[0] + xin * M_PER_IN
y_m = lambda yin: YLIM[0] + (yin - WIN_B) * M_PER_IN
def under(box):                                                                         # city buildings under a page box (x, y, w, h in inches)
    return int(((cx[city] >= x_m(box[0])) & (cx[city] <= x_m(box[0] + box[2])) & (cy[city] >= y_m(box[1])) & (cy[city] <= y_m(box[1] + box[3]))).sum())

# the big number, lower right
BX, BY, BW, BH = PW - 0.3 - 4.5, WIN_B + 0.3, 4.5, 1.6
n_under_box = under((BX - 0.1, BY - 0.1, BW + 0.2, BH + 0.2))
page.add_patch(Rectangle(((BX - 0.1) / PW, (BY - 0.1) / PH), (BW + 0.2) / PW, (BH + 0.2) / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9, alpha=0.95, zorder=8))
page.text((BX + 0.1) / PW, (BY + BH - 0.05) / PH, f'{share10:.0f}%', transform=TA, ha='left', va='top', fontsize=48, fontweight='bold', color=PAL['amber_text'], zorder=9)
for k_, s_ in enumerate(("of the city's buildings are", 'within a 10-minute walk', 'of a station')):
    page.text((BX + 1.9) / PW, (BY + BH - 0.13 - 0.27 * k_) / PH, s_, transform=TA, ha='left', va='top', fontsize=11.2, color=INK, zorder=9)
page.text((BX + 0.1) / PW, (BY + 0.08) / PH, f'{share5:.0f}% within 5 minutes; the average walk is {mean_walk:.0f} m', transform=TA, ha='left', va='bottom', fontsize=8.8, color=PAL['muted'], zorder=9)

# the chart, upper right
CHX, CHY, CHW, CHH = PW - 0.3 - 2.9, 5.2, 2.9, 2.4
n_under_chart = under((CHX - 0.1, CHY - 0.1, CHW + 0.2, CHH + 0.2))
page.add_patch(Rectangle(((CHX - 0.1) / PW, (CHY - 0.1) / PH), (CHW + 0.2) / PW, (CHH + 0.2) / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9, alpha=0.95, zorder=8))
page.text((CHX + 0.1) / PW, (CHY + CHH - 0.03) / PH, 'HOW MANY STATIONS DOES IT TAKE?', transform=TA, ha='left', va='top', fontsize=8.4, fontweight='bold', color=PAL['teal'], zorder=9)
axc = fig.add_axes([(CHX + 0.58) / PW, (CHY + 0.5) / PH, (CHW - 0.75) / PW, (CHH - 0.95) / PH], facecolor=PAL['band']); axc.set_zorder(10)
axc.plot([c[0] for c in curve], [c[3] for c in curve], color=PAL['amber'], lw=1.8, label='within 10 min')
axc.plot([c[0] for c in curve], [c[2] for c in curve], color='#C05436', lw=1.8, label='within 5 min')
axc.plot([K], [share10], 'o', color=INK, ms=5, zorder=5); axc.plot([K], [share5], 'o', color=INK, ms=5, zorder=5)
axc.axvline(K, color=INK, lw=0.7, ls=':', alpha=0.6)
axc.set_xlim(10, 60); axc.set_ylim(0, 103); axc.set_xticks([10, 20, 30, K, 50, 60]); axc.set_yticks([0, 25, 50, 75, 100]); axc.set_yticklabels(['0', '25', '50', '75', '100%'])
axc.tick_params(colors=PAL['muted'], labelsize=7.4, length=2.5)
axc.set_xlabel('number of stations', color=PAL['muted'], fontsize=7.8, labelpad=2)
axc.legend(loc='lower right', fontsize=7.4, frameon=False, labelcolor=INK, handlelength=1.4)
for s_ in axc.spines.values():
    s_.set_edgecolor(PAL['rule'])

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.020, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.057, 'A   M E T R O   F O R   H A R G E I S A', transform=TA, ha='center', va='center', fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.087, 'An imaginary train network, built from where people live', transform=TA, ha='center', va='center', fontsize=14.5, color=PAL['muted'], zorder=13)

# legend + notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.045, BOT - 0.015, 'FOUR LINES, ONE INTERCHANGE  ·  BUILDINGS COLOURED BY THE WALK TO THE NEAREST STATION', transform=TA, ha='left', va='center', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
for j in range(NL):
    x0 = 0.045 + j * 0.16
    page.plot([x0, x0 + 0.035], [BOT - 0.038] * 2, transform=TA, color=LINE_COL[j], lw=4.5, solid_capstyle='round', zorder=13)
    page.text(x0 + 0.045, BOT - 0.034, f'Line {j + 1}', transform=TA, ha='left', va='center', fontsize=10, color=INK, zorder=13)
    page.text(x0 + 0.045, BOT - 0.0505, f'{len(lines[j])} stations, {line_len[j] / 1000:.1f} km', transform=TA, ha='left', va='center', fontsize=8.4, color=PAL['muted'], zorder=13)
SW, SH = 0.016, 0.016 * 12 / 14
for x0, colour, name, sub in ((0.045, B_NEAR, 'Within 5 minutes', f'{share5:.1f}% of the city\'s buildings'), (0.30, B_MID, 'Within 10 minutes', f'{share10 - share5:.1f}% more'),
                              (0.55, B_FAR, 'Further than 10 minutes', f'{100 - share10:.1f}% of the buildings'), (0.80, B_OUT, 'Outside the city', f'{len(outside):,} footprints, not counted')):
    yy = BOT - 0.0805
    page.add_patch(Rectangle((x0, yy - SH / 2), SW, SH, transform=TA, fc=colour, ec='none', zorder=13))
    page.text(x0 + SW + 0.008, yy + 0.004, name, transform=TA, ha='left', va='center', fontsize=9.4, color=INK, zorder=13)
    page.text(x0 + SW + 0.008, yy - 0.0085, sub, transform=TA, ha='left', va='center', fontsize=8.0, color=PAL['muted'], zorder=13)
cov = ('the chart and the number box cover no building' if n_under_chart + n_under_box == 0 else f'the chart and the number box cover {n_under_chart + n_under_box:,} city buildings')
notes = (
    f'An imaginary network, not a plan: {K} stations placed by clustering the {M:,} buildings of the city, each moved to the nearest building. No cost, ridership, geology or land is considered.',
    'Walks are straight lines at 80 m a minute (5 min = 400 m, 10 min = 800 m); streets, walls and hills are ignored. Lines are drawn at 45 degrees; their length is the straight distance between stations.',
    f"Footprints: Google Open Buildings v3, machine-detected, not a survey; {cov}. Dashed arm: direction to Berbera only.",
    'OpenStreetMap shows no railway, abandoned line or station in or between Hargeisa and Berbera (queried 6 November 2026). The city is the largest group of footprints linked within 150 m. EPSG:32638.',
)
for txt, yy in zip(notes, (0.0555, 0.0405, 0.0255, 0.0105)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=7.6, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT, f'; city buildings under the chart {n_under_chart}, under the number box {n_under_box}')

# ---------------------------------------------------------------- tables: version 1's files are not rewritten; the numbers must be the same
import io
def table(header, rows):
    b = io.StringIO(newline=''); w = csv.writer(b); w.writerow(header)
    for r in rows:
        w.writerow(r)
    return b.getvalue().encode('utf-8')
n_near = np.bincount(near_idx, minlength=K)
tables = {
    'Hargeisa_Metro_Curve.csv': table(['stations', 'mean_walk_m', 'share_within_400m_pct', 'share_within_800m_pct'], [[k_, round(m_), f'{a_:.1f}', f'{b_:.1f}'] for k_, m_, a_, b_ in curve]),
    'Hargeisa_Metro_Stations.csv': table(['station_code', 'line', 'easting_m_epsg32638', 'northing_m_epsg32638', 'buildings_nearest_to_it'],
                                         [[codes[i], 'all' if i == c_i else j + 1, round(float(S[i][0]), 1), round(float(S[i][1]), 1), int(n_near[i])] for j, ln in enumerate(lines) for i in ln]),
    'Hargeisa_Metro_Stats.csv': table(['quantity', 'value'], [[k_, v_] for k_, v_ in (
        ('city_buildings', M), ('stations', K), ('lines', NL), ('mean_walk_m', round(mean_walk)), ('p90_walk_m', round(p90)), ('max_walk_m', round(dmax)),
        ('share_within_400m_pct', round(share5, 1)), ('share_within_800m_pct', round(share10, 1)), ('share_beyond_800m_pct', round(100 - share10, 1)),
        ('network_km_straight_between_stations', round(sum(line_len) / 1000, 1)), ('mean_hop_between_stations_m', round(float(np.mean(link_m)))),
        ('berbera_km_straight_line_from_city_middle', round(dist_berbera_km, 1)))]),
}
for name, data in tables.items():
    assert (OUTPUT / name).read_bytes() == data, f'{name} differs from version 1: the recolour must not change any number'
key = dict(
    dpi=DPI, png=OUT.name, stations=K, lines=NL, city_buildings=M, footprints_outside_city=int(len(outside)), seed=SEED, mean_walk_m=round(mean_walk, 1), p90_walk_m=round(p90, 1), max_walk_m=round(dmax, 1),
    share_within_400m_pct=round(share5, 1), share_within_800m_pct=round(share10, 1), share_beyond_800m_pct=round(100 - share10, 1),
    stations_per_line=[len(l) for l in lines], line_km_straight=[round(v / 1000, 2) for v in line_len], mean_hop_m=round(float(np.mean(link_m)), 1),
    interchange_e_n_m=[round(float(S[c_i][0]), 1), round(float(S[c_i][1]), 1)], arm_turn_degrees=int(pick[1]), min_stations_on_an_arm=int(pick[0]),
    berbera_km=round(dist_berbera_km, 1), berbera_bearing_deg=round(bearing_berbera, 1), frame_e_m=list(XLIM), frame_n_m=[round(v, 1) for v in YLIM],
    city_buildings_under_chart=n_under_chart, city_buildings_under_number_box=n_under_box)
key1 = json.loads((OUTPUT / 'Hargeisa_Metro_Key_numbers.json').read_text())
assert {k: v for k, v in key.items() if k not in ('dpi', 'png')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 1'
print('CSVs and key numbers identical to version 1')
(OUTPUT / 'Hargeisa_Metro_Key_numbers_v2.json').write_text(json.dumps(dict(key, version=2, palette=dict(PAL, lines=LINE_COL, buildings=[B_NEAR, B_MID, B_FAR, B_OUT])), indent=2), encoding='utf-8')
