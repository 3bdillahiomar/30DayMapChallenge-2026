"""Check that the exact (Delaunay) clustering equals brute force. Writes outputs/validation_exact_links.txt.

1. Five windows of the city (dense to very sparse, 3 x 3 km each): the clusters are built twice from the buildings inside the window, once
   from the Delaunay triangulation (what the maps use) and once from every pair of buildings closer than 200 m (brute force, found by cell
   hashing), and compared at several link distances (number of clusters and size of the biggest cluster).
2. The whole city (all footprints). Brute-forcing 100 million pairs would need far more memory than a laptop has for a union-find, so the
   check is made in an equivalent way. Delaunay links are themselves pairs closer than the link distance, so the Delaunay clusters can only
   be finer than the brute-force clusters or equal to them. They are equal exactly when every pair of buildings closer than the link
   distance already lies inside one Delaunay cluster. The script streams over all pairs closer than 200 m (cell hashing) and counts, at each
   link distance, the pairs closer than it whose two buildings are in different Delaunay clusters. Zero such pairs at every distance means
   the two clusterings are identical.
"""
import time
from pathlib import Path
import numpy as np
import clusters_core as core

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs' / 'validation_exact_links.txt'
WINDOWS = {                                         # name: (xmin, xmax, ymin, ymax) in EPSG:32638 metres
    'centre (dense, 3 x 3 km)': (532000, 535000, 224000, 227000),
    'north-east (medium, 3 x 3 km)': (541000, 544000, 227000, 230000),
    'north-west (the separate neighbourhood clusters, 3 x 3 km)': (526000, 529000, 228000, 231000),
    'outskirts (sparse, 3 x 3 km)': (538000, 541000, 233000, 236000),
    'west edge (very sparse, 3 x 3 km)': (523000, 526000, 224000, 227000),
}
THRESHOLDS = (15, 20, 25, 25.98, 26, 30, 35, 40, 50, 60, 100, 200)
RMAX = 200.0


def cells_of(x, y, rmax):
    cx, cy = np.floor((x - x.min()) / rmax).astype(int), np.floor((y - y.min()) / rmax).astype(int)
    cells = {}
    for n, key in enumerate(zip(cx.tolist(), cy.tolist())):
        cells.setdefault(key, []).append(n)
    return cells


def pairs_in_cell(x, y, cells, key):
    """Every pair (i < j) closer than RMAX with i in this cell and j in this or a neighbouring cell: (i, j, length)."""
    a, b = key
    cand = np.asarray([m for da in (-1, 0, 1) for db in (-1, 0, 1) for m in cells.get((a + da, b + db), [])])
    mem = np.asarray(cells[key])
    d = np.hypot(x[mem][:, None] - x[cand][None, :], y[mem][:, None] - y[cand][None, :])
    r, c = np.nonzero((d < RMAX) & (mem[:, None] < cand[None, :]))
    return mem[r], cand[c], d[r, c]


def brute_force_links(x, y):
    """Every pair of points closer than RMAX, shortest first."""
    cells = cells_of(x, y, RMAX)
    A, B, L = [], [], []
    for key in cells:
        a, b, l = pairs_in_cell(x, y, cells, key)
        A.append(a); B.append(b); L.append(l)
    A, B, L = np.concatenate(A), np.concatenate(B), np.concatenate(L)
    o = np.argsort(L, kind='stable')
    return A[o], B[o], L[o]


x, y, _ = core.load_buildings(ROOT / 'data' / 'mogadishu_buildings.geojson.gz')
lines, all_equal, n_compared = [], True, 0
for name, (x0, x1, y0, y1) in WINDOWS.items():
    sel = np.flatnonzero((x >= x0) & (x < x1) & (y >= y0) & (y < y1))
    xs, ys = x[sel], y[sel]
    t0 = time.time()
    I, J, D = core.delaunay_links(xs, ys, rmax=RMAX)
    A, B, L = brute_force_links(xs, ys)
    a = core.cluster_table(I, J, D, len(xs), THRESHOLDS)
    b = core.cluster_table(A, B, L, len(xs), THRESHOLDS)
    lines.append(f'{name}: {len(xs):,} buildings; Delaunay links {len(D):,}; brute-force pairs closer than 200 m {len(L):,}')
    for (d, c1, l1), (_, c2, l2) in zip(a, b):
        same = (c1, l1) == (c2, l2)
        all_equal &= same
        n_compared += 1
        lines.append(f'  link distance {d:6.2f} m: Delaunay {c1:>6,} clusters, largest {l1:>6,} | brute force {c2:>6,} clusters, largest {l2:>6,} | {"identical" if same else "DIFFERENT"}')
    print(f'{name} done in {time.time() - t0:.0f} s', flush=True)

# the whole city: every pair closer than a link distance must lie inside one Delaunay cluster at that distance
t0 = time.time()
n = len(x)
I, J, D = core.delaunay_links(x, y, rmax=RMAX)
lk = core.Linker(I, J, D, n)
roots, counts = {}, {}
for t in THRESHOLDS:
    lk.advance(t)
    roots[t] = lk.roots().copy()
    counts[t] = (lk.clusters, lk.largest)
cells = cells_of(x, y, RMAX)
n_pairs = 0
closer = {t: 0 for t in THRESHOLDS}
split = {t: 0 for t in THRESHOLDS}
for key in cells:
    a, b, l = pairs_in_cell(x, y, cells, key)
    n_pairs += len(l)
    for t in THRESHOLDS:
        m = l < t
        closer[t] += int(m.sum())
        split[t] += int((roots[t][a[m]] != roots[t][b[m]]).sum())
lines.append(f'whole city (all footprints): {n:,} buildings; Delaunay links {len(D):,}; pairs of buildings closer than 200 m {n_pairs:,} (all checked)')
for t in THRESHOLDS:
    same = split[t] == 0
    all_equal &= same
    n_compared += 1
    lines.append(f'  link distance {t:6.2f} m: Delaunay {counts[t][0]:>7,} clusters, largest {counts[t][1]:>7,} | pairs closer than this {closer[t]:>11,}, '
                 f'of which in different Delaunay clusters {split[t]:,} | {"identical" if same else "DIFFERENT"}')
print(f'whole city done in {time.time() - t0:.0f} s', flush=True)
lines.append('')
lines.append('RESULT: ' + ('the Delaunay clusters are identical to brute force in every window and for the whole city at every distance tested.' if all_equal else 'DIFFERENCES FOUND'))
OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines))
assert all_equal
