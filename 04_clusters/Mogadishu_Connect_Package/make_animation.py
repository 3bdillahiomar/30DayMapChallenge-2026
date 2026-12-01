"""#30DayMapChallenge 2026 | Day 4: Clusters | How does Mogadishu connect? (animated map)

The Mogadishu version of the Hargeisa animation. Every building footprint is a point (the centre of its bounding box). A building is linked
to each neighbour closer than a distance that grows from 0 to 200 m; buildings joined through chains of links form a cluster (exact single
linkage, see clusters_core.py). Each frame colours every building by the size of its cluster, with a glow that grows with the link distance,
and shows how many clusters remain and how much of the city sits in the biggest one. A small chart traces the share of buildings in the
biggest cluster as the distance grows.

Reads data/mogadishu_buildings.geojson.gz (Google Open Buildings footprints, EPSG:32638). Writes to outputs/: the MP4, a sheet of key
frames, the last frame, a table of the numbers (CSV) and a JSON of key numbers. Needs numpy, matplotlib and imageio-ffmpeg (which bundles
the ffmpeg encoder); no downloads.

Environment variables (all optional): PREVIEW=1 draws only the key frames and writes no video; END_CARD=0 leaves out the closing
plain-language card.
"""
import csv, json, os, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.patches import Circle

import clusters_core as core

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
PREVIEW = os.environ.get('PREVIEW', '0') == '1'
END_CARD = os.environ.get('END_CARD', '1') == '1'
PREFIX = 'Mogadishu_Connect'
OUT_MP4 = OUTPUT / f'{PREFIX}_Day04_Clusters.mp4'
OUT_KEYS = OUTPUT / f'{PREFIX}_Day04_Clusters_keyframes.png'
OUT_LAST = OUTPUT / f'{PREFIX}_Day04_Clusters_last_frame.png'
OUT_CSV = OUTPUT / f'{PREFIX}_Stats.csv'
OUT_JSON = OUTPUT / f'{PREFIX}_Key_numbers.json'

DAY, PROMPT, CITY = '04', 'CLUSTERS', 'MOGADISHU'
MAX_LINK = core.MAX_LINK
FPS = 15
HOLD_START, N_RAMP, HOLD_END = 15, 180, 60         # frames: hold at 0 m (1 s), grow (12 s), hold at 200 m with the closing card (4 s)
N_FRAMES = HOLD_START + N_RAMP + HOLD_END
CARD_FADE = 12                                      # frames over which the closing card fades in
W_PX, H_PX = 1080, 1350                            # 4:5 portrait
PAL = dict(bg='#141414', ink='#F2F2F2', muted='#A0A0A0', teal='#7DD8C8', rule='#3F3F3F', amber='#F4B860')   # Day 3 v4 template colours; page darker than #242424 for the glow
SEGMENTS = [(0, 15, 30), (15, 45, 100), (45, MAX_LINK, 50)]     # (from m, to m, ramp frames): slowest where the city fuses (about 20 to 35 m)
LINK_CARD = 30                                      # the link distance quoted on the closing card (and drawn in the still)

# ---------------------------------------------------------------- data, exact links, key numbers
plt.rcParams['font.family'] = 'DejaVu Sans'
t0 = time.time()
x, y, _ = core.load_buildings(DATA / 'mogadishu_buildings.geojson.gz')
N = len(x)
Ia, Ja, Da = core.delaunay_links(x, y, rmax=1e9)                         # every Delaunay edge, shortest first
nn = np.full(N, np.inf)                                                    # distance to the nearest neighbour (always a Delaunay edge)
np.minimum.at(nn, Ia, Da); np.minimum.at(nn, Ja, Da)
assert np.isfinite(nn).all()
NEAREST = dict(median_m=round(float(np.median(nn)), 1), p90_m=round(float(np.percentile(nn, 90)), 1), p99_m=round(float(np.percentile(nn, 99)), 1),
               share_under_10m_pct=round(100 * float((nn < 10).mean()), 1), share_under_30m_pct=round(100 * float((nn < 30).mean()), 1))
keep = Da <= MAX_LINK
I, J, D = Ia[keep], Ja[keep], Da[keep]                                     # the links used: up to 200 m
print(f'{N:,} buildings, {len(D):,} Delaunay links up to {MAX_LINK:.0f} m ({time.time() - t0:.1f} s); nearest neighbour: median {NEAREST["median_m"]} m, '
      f'90% within {NEAREST["p90_m"]} m, 99% within {NEAREST["p99_m"]} m', flush=True)

# the tipping point: the link that first puts half of all buildings in one cluster, and which two clusters it joins
lk = core.Linker(I, J, D, N)
while lk.largest < N / 2:
    ra, rb = lk._find(lk.I[lk.e]), lk._find(lk.J[lk.e])
    size_a, size_b = lk.size[ra], lk.size[rb]
    lk._union_next()
TIP = lk.D[lk.e - 1]
TIP_MERGED = lk.largest
size_a, size_b = max(size_a, size_b), min(size_a, size_b)
assert size_a + size_b == TIP_MERGED
bi, bj = lk.I[lk.e - 1], lk.J[lk.e - 1]                                   # the two buildings the tipping link connects
BRIDGE = (float((x[bi] + x[bj]) / 2), float((y[bi] + y[bj]) / 2))         # midpoint of the tipping link, EPSG:32638 metres
part_lk = core.Linker(I, J, D, N)
part_lk.advance(TIP)                                                       # every link shorter than the tipping link
part_root = part_lk.roots()
_, live_before = part_lk.cluster_sizes()
TOP_BEFORE = [int(v) for v in np.sort(live_before)[::-1][:6]]              # the biggest clusters just before the tipping link
PARTS = []                                                                 # the two clusters just before the tipping link joins them
for b in (bi, bj):
    m = part_root == part_root[b]
    PARTS.append(dict(buildings=int(m.sum()), centroid_e_n_m=[round(float(x[m].mean())), round(float(y[m].mean()))],
                      extent_e_m=[round(float(x[m].min())), round(float(x[m].max()))], extent_n_m=[round(float(y[m].min())), round(float(y[m].max()))]))
assert sorted(p['buildings'] for p in PARTS) == [size_b, size_a], PARTS
mA, mB = part_root == part_root[bi], part_root == part_root[bj]
gap = core.pairs_between(x[mA], y[mA], x[mB], y[mB], 60.0)               # every pair of buildings, one in each part, closer than 60 m
PAIR_T = (27, 28, 30, 40, 50, 60)
PAIRS = {f'{t} m': int((gap < t).sum()) for t in PAIR_T}
assert abs(gap[0] - TIP) < 1e-6, (gap[0], TIP)                           # the closest pair is the tipping link
print(f'biggest clusters just before the tipping link: {TOP_BEFORE}', flush=True)
print(f'pairs of buildings (one in each part) closer than: {PAIRS}; closest five {np.round(gap[:5], 2).tolist()} m', flush=True)
print(f'tipping point {TIP:.3f} m: one link joins clusters of {size_a:,} and {size_b:,} buildings into one of {TIP_MERGED:,} ({100 * TIP_MERGED / N:.1f}%)', flush=True)

grid = np.arange(0.0, MAX_LINK + 1e-9, 0.25)
lk = core.Linker(I, J, D, N)
curve = []
for d in grid:
    lk.advance(d)
    curve.append(lk.largest)
share_curve = 100 * np.asarray(curve) / N

TABLE_D = [0, 5, 10, 15, 20, 25, TIP + 1e-6, 30, 35, 40, 50, 60, 80, 100, 150, 200]
table = []
lk = core.Linker(I, J, D, N)
for d in TABLE_D:
    lk.advance(d)
    _, live = lk.cluster_sizes()
    srt = np.sort(live)[::-1]
    table.append(dict(d=float(d), clusters=lk.clusters, largest=lk.largest, second=int(srt[1]) if len(srt) > 1 else 0, share=100 * lk.largest / N,
                      n10=int((live >= 10).sum()), n100=int((live >= 100).sum()), apart=100 - 100 * lk.largest / N))
assert table[0]['clusters'] == N and table[0]['largest'] == 1, 'at 0 m every building must be alone'
assert all(a['clusters'] >= b['clusters'] and a['largest'] <= b['largest'] for a, b in zip(table, table[1:])), 'clusters must only merge'
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['link_distance_m', 'clusters', 'largest_cluster_buildings', 'second_largest_cluster_buildings', 'largest_cluster_share_pct',
                'clusters_of_10_plus', 'clusters_of_100_plus', 'buildings_outside_the_biggest_pct', 'note'])
    for r in table:
        w.writerow([f"{r['d']:.2f}", r['clusters'], r['largest'], r['second'], f"{r['share']:.2f}", r['n10'], r['n100'], f"{r['apart']:.2f}",
                    'tipping point: the first distance at which half of all buildings are in one cluster' if abs(r['d'] - TIP) < 1e-3 else ''])
by_d = {round(r['d']): r for r in table if abs(r['d'] - round(r['d'])) < 1e-6}
S20, S25, SCARD, S60, S200 = by_d[20], by_d[25], by_d[LINK_CARD], by_d[60], by_d[200]
print(f"at 60 m {S60['clusters']:,} clusters, {S60['share']:.1f}% in the biggest; "
      f"at 200 m {S200['clusters']:,} clusters, {S200['share']:.1f}% in the biggest, {S200['n100']} clusters of 100+", flush=True)

# ---------------------------------------------------------------- frame schedule: slow motion where the city fuses
def frame_distances(tip, n):
    """Link distance of each of n ramp frames: SEGMENTS gives the frames per range; the pace is slowest around the tipping point."""
    g = np.linspace(0, MAX_LINK, 20001)
    assert sum(k for *_, k in SEGMENTS) == n
    w = np.zeros_like(g)
    for a, b, k in SEGMENTS:
        m = (g >= a) & (g <= b)
        shape = np.ones(int(m.sum()))
        if a <= tip < b:
            shape = 1 + 3 * np.exp(-((g[m] - tip) / 6) ** 2) + 10 * np.exp(-((g[m] - tip) / 1.5) ** 2)
        area = float(((shape[1:] + shape[:-1]) / 2 * np.diff(g[m])).sum())
        w[m] = shape / area * k                                        # frames per metre
    ker = np.exp(-0.5 * (np.arange(-600, 601) / 200.0) ** 2); ker /= ker.sum()          # 2 m smoothing, so the pace changes gently
    w = np.convolve(np.pad(w, 600, mode='edge'), ker, mode='valid')
    cum = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(g))])
    return np.interp(np.linspace(0, cum[-1], n + 1)[1:], cum, g)

dist = np.r_[np.zeros(HOLD_START), frame_distances(TIP, N_RAMP), np.full(HOLD_END, MAX_LINK)]
assert len(dist) == N_FRAMES and np.all(np.diff(dist) >= 0) and dist[-1] == MAX_LINK
pre, clusters_at, largest_at = core.Linker(I, J, D, N), [], []
for d in dist:                                                          # first pass: only the union-find, to know each frame's numbers
    pre.advance(d)
    clusters_at.append(pre.clusters); largest_at.append(pre.largest)
tip_i = next(i for i, l in enumerate(largest_at) if l >= N / 2)       # the first frame in which half of all buildings are in one cluster
assert largest_at[tip_i - 1] < N / 2 and dist[tip_i - 1] < TIP <= dist[tip_i] + 1e-9, (dist[tip_i - 1], TIP, dist[tip_i])
card_i = N_FRAMES - HOLD_END                                           # the closing card starts to fade in here
key_ids = [0, int(np.argmin(np.abs(dist - 20.0))), tip_i - 1, tip_i, int(np.argmin(np.abs(dist - 50.0))), N_FRAMES - 1]
print(f'frames: tipping frame {tip_i} (just before it: {largest_at[tip_i - 1] / N * 100:.1f}% in the biggest, at it: {largest_at[tip_i] / N * 100:.1f}%); '
      f'0-15 m {int(((dist > 0) & (dist <= 15)).sum())} frames, 15-45 m {int(((dist > 15) & (dist <= 45)).sum())}, '
      f'45-200 m {int(((dist > 45) & (dist < MAX_LINK)).sum()) + 1}', flush=True)

# ---------------------------------------------------------------- drawing
X0, X1, Y0, Y1 = 523000.0, 555500.0, 214700.0, 241000.0          # the city and a margin, in metres
MPP = 32.5                                                          # 32.5 km across 1000 px
AX = [0.037, 0.27, 0.926, 0.60]                                     # map window in figure fractions
cv = core.Canvas(x, y, X0, X1, Y0, Y1, MPP)
BG_RGB = np.array([int(PAL['bg'][i:i + 2], 16) / 255 for i in (1, 3, 5)])

def render(sizes, d):
    hue, bright = core.soft_compress(cv.light(core.ramp_colours(sizes), d))
    return np.clip(BG_RGB + (1 - BG_RGB) * hue * bright, 0, 1)      # light added to the page colour, so the map panel matches the page

def covered(rect):
    """Buildings under a rectangle given in figure fractions (x, y, w, h) that lies over the map window."""
    xa = X0 + (rect[0] - AX[0]) / AX[2] * (X1 - X0); xb = X0 + (rect[0] + rect[2] - AX[0]) / AX[2] * (X1 - X0)
    ya = Y0 + (rect[1] - AX[1]) / AX[3] * (Y1 - Y0); yb = Y0 + (rect[1] + rect[3] - AX[1]) / AX[3] * (Y1 - Y0)
    return int(((x >= xa) & (x <= xb) & (y >= ya) & (y <= yb)).sum())

def covered_data(xa, xb, ya, yb):
    return int(((x >= xa) & (x <= xb) & (y >= ya) & (y <= yb)).sum())

fig = plt.figure(figsize=(W_PX / 100, H_PX / 100), dpi=100, facecolor=PAL['bg'])
fig.text(0.5, 0.972, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'])
fig.text(0.5, 0.940, ' '.join(CITY), ha='center', va='center', fontsize=46, fontweight='bold', color=PAL['ink'])
fig.text(0.5, 0.908, 'How does the city connect?', ha='center', va='center', fontsize=19, color=PAL['muted'])
fig.text(0.5, 0.889, 'A building is linked to every neighbour closer than the distance shown (centre to centre)', ha='center', va='center', fontsize=10.5, color=PAL['muted'])
ax = fig.add_axes(AX, facecolor=PAL['bg'])
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
im = ax.imshow(np.zeros((cv.ch, cv.cw, 3)), extent=(X0, X1, Y0, Y1), origin='upper', interpolation='bilinear')
sbx, sby = X1 - 1500 - 5000, Y0 + 1000                              # 5 km scale bar, lower right (open sea)
ax.plot([sbx, sbx + 5000], [sby, sby], color='white', lw=2.0, solid_capstyle='butt')
for xx in (sbx, sbx + 5000):
    ax.plot([xx, xx], [sby - 200, sby + 200], color='white', lw=1.2)
ax.text(sbx + 2500, sby + 350, '5 km', color='white', ha='center', va='bottom', fontsize=9)
ax.annotate('', xy=(X1 - 1500, Y1 - 1200), xytext=(X1 - 1500, Y1 - 3400), arrowprops=dict(arrowstyle='-|>', color='white', lw=1.3, mutation_scale=13))
ax.text(X1 - 1500, Y1 - 3900, 'N', color='white', ha='center', va='top', fontsize=9)
TIP_LINES = [f'tipping point  ·  {TIP:.0f} m', "the city's two big parts join up", f'{round(size_a, -3):,} + {round(size_b, -3):,} buildings']
CAP_X, CAP_Y, CAP_DY = X0 + 700, Y1 - 600, 1250.0                   # tipping-point caption, upper left (empty ground inland of the city)
tip_t = [ax.text(CAP_X, CAP_Y - k * CAP_DY, s, color=PAL['amber'], ha='left', va='top', fontsize=(13 if k == 0 else 11.5),
                 fontweight=('bold' if k == 0 else 'normal'), alpha=0.0) for k, s in enumerate(TIP_LINES)]
n_under_caption = covered_data(CAP_X - 300, CAP_X + 10800, CAP_Y - 3 * CAP_DY - 300, CAP_Y + 300)
RING_R = 650.0                                                      # a ring marks where the tipping link is (a link of this length is a single pixel here)
ring = ax.add_patch(Circle(BRIDGE, RING_R, fill=False, ec='white', lw=1.6, alpha=0.0, zorder=6))
ring_t = ax.text(BRIDGE[0] + 1000, BRIDGE[1], 'where they join', color='white', ha='left', va='center', fontsize=10.5, fontweight='bold', alpha=0.0, zorder=6,
                 path_effects=[pe.withStroke(linewidth=3, foreground=PAL['bg'])])

# the chart in the lower-right corner of the map window (open sea); count the buildings it covers
CH = [0.600, 0.345, 0.335, 0.122]
n_under_chart = covered([CH[0] - 0.02, CH[1] - 0.04, CH[2] + 0.04, CH[3] + 0.075])
print(f'the chart covers {n_under_chart:,} buildings and the tipping-point caption {n_under_caption:,} (of {N:,}) in the corners of the map window', flush=True)
axc = fig.add_axes(CH, facecolor=PAL['bg'])
axc.set_xlim(0, MAX_LINK); axc.set_ylim(0, 100); axc.set_xticks([0, 50, 100, 150, 200]); axc.set_yticks([0, 50, 100]); axc.set_yticklabels(['0', '50', '100%'])
axc.tick_params(colors=PAL['muted'], labelsize=8.5, length=2.5, pad=2)
for s in axc.spines.values():
    s.set_color(PAL['rule'])
axc.set_xlabel('link distance (m)', color=PAL['muted'], fontsize=8.5, labelpad=1.5)
fig.text(CH[0], CH[1] + CH[3] + 0.009, 'share of buildings in the biggest cluster', color=PAL['muted'], fontsize=9, ha='left', va='bottom')
axc.axhline(50, color=PAL['rule'], lw=0.9, ls=':')
axc.plot(grid, share_curve, color=PAL['rule'], lw=1.4)
prog, = axc.plot([], [], color=PAL['amber'], lw=2.2)
dot, = axc.plot([], [], 'o', color='white', ms=6)
tipv = axc.axvline(TIP, ls=':', color=PAL['amber'], lw=1.0, alpha=0.0)
tipl = axc.text(TIP + 5, 7, f'{TIP:.0f} m', color=PAL['amber'], fontsize=9, fontweight='bold', alpha=0.0)

big = fig.text(0.04, 0.215, '', ha='left', va='center', fontsize=38, fontweight='bold', color=PAL['ink'])
sub = fig.text(0.04, 0.178, '', ha='left', va='center', fontsize=15.5, color=PAL['muted'])
end_big = fig.text(0.04, 0.215, 'one city and its outposts', ha='left', va='center', fontsize=35, fontweight='bold', color=PAL['amber'], alpha=0.0)
end_sub = fig.text(0.04, 0.178, f"{SCARD['share']:.0f}% of buildings are one block at {LINK_CARD} m; {S200['share']:.0f}% at 200 m", ha='left', va='center',
                   fontsize=15.5, color=PAL['ink'], alpha=0.0)
cb = fig.add_axes([0.04, 0.105, 0.50, 0.013]); cb.set_xticks([]); cb.set_yticks([])
gradient = np.stack([np.interp(np.linspace(0, 1, 256), core.KNOTS, core.RGB[:, c]) for c in range(3)], axis=1)[None, :, :]
cb.imshow(gradient, aspect='auto')
for s in cb.spines.values():
    s.set_visible(False)
fig.text(0.04, 0.083, '1 building', fontsize=8.5, color=PAL['muted'], ha='left', va='center')
fig.text(0.54, 0.083, f'{round(N, -3):,} buildings', fontsize=8.5, color=PAL['muted'], ha='right', va='center')
fig.text(0.04, 0.128, 'size of the cluster a building belongs to (log scale)', fontsize=9, color=PAL['muted'], ha='left', va='center')
fig.text(0.04, 0.052, f'Data: Google Open Buildings ({N:,} footprints, centre of each)  ·  WGS 84 / UTM zone 38N  ·  exact single-linkage clustering', fontsize=8.2, color=PAL['muted'], ha='left', va='center')
fig.text(0.04, 0.032, '#30DayMapChallenge 2026  |  Day 4: Clusters', fontsize=8.2, color=PAL['muted'], ha='left', va='center')

def draw_frame(i, d, sizes, clusters, largest):
    share = 100 * largest / N
    past_tip = largest >= N / 2
    im.set_data(render(sizes, d))
    for t in tip_t:
        t.set_alpha(1.0 if past_tip else 0.0)
    since = i - tip_i                                                              # frames since the tipping link was added
    ring.set_alpha(0.0 if not past_tip else (1.0 if since < 10 else 0.75)); ring_t.set_alpha(ring.get_alpha())
    ring.set_radius(RING_R + (450.0 * max(0.0, 1 - since / 10) if past_tip else 0.0))   # the ring closes in on the link, then stays
    big.set_text('separate buildings' if d < 0.05 else (f'within {d:.1f} m' if d < 100 else f'within {d:.0f} m'))
    sub.set_text(f'{clusters:,} clusters  ·  {share:.1f}% of buildings in the biggest' if d >= 0.05 else f'{N:,} clusters  ·  none linked yet')
    k = int(np.searchsorted(grid, d, side='right'))
    prog.set_data(np.r_[grid[:k], d], np.r_[share_curve[:k], share]); dot.set_data([d], [share])
    tipv.set_alpha(1.0 if past_tip else 0.0); tipl.set_alpha(1.0 if past_tip else 0.0)
    a = float(np.clip((i - card_i) / CARD_FADE, 0, 1)) if END_CARD else 0.0       # cross-fade to the closing card
    big.set_alpha(1 - a); sub.set_alpha(1 - a); end_big.set_alpha(a); end_sub.set_alpha(a)
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()

# ---------------------------------------------------------------- run: link in order of length, draw each frame
writer = None
if not PREVIEW:
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(str(OUT_MP4), (W_PX, H_PX), fps=FPS, codec='libx264', pix_fmt_in='rgb24', pix_fmt_out='yuv420p',
                                         quality=None, macro_block_size=1, ffmpeg_log_level='error',
                                         output_params=['-crf', '17', '-preset', 'medium', '-movflags', '+faststart'])
    writer.send(None)
lk = core.Linker(I, J, D, N)
key_imgs = {}
t0 = time.time()
for i, d in enumerate(dist):
    lk.advance(d)
    assert (lk.clusters, lk.largest) == (clusters_at[i], largest_at[i])       # the first pass and this one agree
    if PREVIEW and i not in key_ids:
        continue
    sizes, _ = lk.cluster_sizes()
    fr = draw_frame(i, float(d), sizes, lk.clusters, lk.largest)
    if i in key_ids:
        key_imgs[i] = fr
    if writer is not None:
        writer.send(fr.tobytes())
if writer is not None:
    writer.close()
print(f'{len(key_imgs) if PREVIEW else N_FRAMES} frames drawn in {time.time() - t0:.0f} s', flush=True)

from PIL import Image
sheet = Image.new('RGB', (3 * 540, 2 * 675), (20, 20, 20))
for n, i in enumerate(key_ids):
    sheet.paste(Image.fromarray(key_imgs[i]).resize((540, 675), Image.LANCZOS), ((n % 3) * 540, (n // 3) * 675))
sheet.save(OUT_KEYS)
Image.fromarray(key_imgs[N_FRAMES - 1]).save(OUT_LAST)

def pick(r, *keys):
    return {k: r[k] for k in keys}

OUT_JSON.write_text(json.dumps(dict(
    buildings=N, delaunay_links_up_to_200m=int(len(D)), nearest_neighbour_distance=NEAREST,
    tipping_point=dict(link_m=round(float(TIP), 3), joins_clusters_of=[int(size_a), int(size_b)], into=int(TIP_MERGED), share_pct=round(100 * TIP_MERGED / N, 2),
                       link_midpoint_e_n_m=[round(BRIDGE[0]), round(BRIDGE[1])], the_two_clusters_before=PARTS, biggest_clusters_just_before=TOP_BEFORE,
                       pairs_of_buildings_between_the_two_clusters_closer_than=PAIRS, second_closest_pair_m=round(float(gap[1]), 2),
                       five_closest_pairs_between_the_two_clusters_m=[round(float(v), 2) for v in gap[:5]]),
    at_20m=pick(S20, 'clusters', 'largest', 'second', 'share'), at_25m=pick(S25, 'clusters', 'largest', 'second', 'share'),
    at_card_distance=dict(link_m=LINK_CARD, **pick(SCARD, 'clusters', 'largest', 'second', 'share', 'n10', 'n100', 'apart')),
    at_60m=pick(S60, 'clusters', 'largest', 'second', 'share', 'n10', 'n100', 'apart'),
    at_200m=pick(S200, 'clusters', 'largest', 'second', 'share', 'n10', 'n100', 'apart'),
    buildings_under_chart=n_under_chart, buildings_under_tipping_caption=n_under_caption,
    frames=N_FRAMES, fps=FPS, seconds=round(N_FRAMES / FPS, 2), tipping_frame=int(tip_i)), indent=2) + '\n', encoding='utf-8')
for i in key_ids:
    print(f'  key frame {i:>3}: within {dist[i]:6.2f} m')
if writer is not None:
    print('video:', OUT_MP4.name, f'{OUT_MP4.stat().st_size / 1e6:.1f} MB,', f'{N_FRAMES / FPS:.1f} s at {FPS} fps')
