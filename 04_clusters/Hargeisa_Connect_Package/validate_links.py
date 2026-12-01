"""Check that the exact (Delaunay) clustering equals brute force.

For three windows of the city (dense, medium, sparse) it builds the links twice, using only the buildings inside the window: once from
the Delaunay triangulation (what the maps use) and once from every pair of buildings closer than 200 m (brute force, found by cell
hashing), and compares the clusters at several link distances. Writes outputs/validation_exact_links.txt.
"""
import time
from pathlib import Path
import numpy as np
import clusters_core as core

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs' / 'validation_exact_links.txt'
WINDOWS = {                                         # name: (xmin, xmax, ymin, ymax) in EPSG:32638 metres
    'centre (dense, 3 x 3 km)': (396000, 399000, 1055000, 1058000),
    'south (medium, 3 x 3 km)': (396000, 399000, 1049000, 1052000),
    'east (medium to sparse, 3 x 3 km)': (402000, 405000, 1055000, 1058000),
    'west edge (sparse, 3 x 3 km)': (383000, 386000, 1056000, 1059000),
    'whole city (all footprints)': (0, 1e9, 0, 1e9),
}
THRESHOLDS = (20, 30, 34, 34.34, 35, 40, 60, 100, 200)


def brute_force_links(x, y, rmax):
    """Every pair of points closer than rmax (i < j), found with a grid of rmax-sized cells."""
    cx, cy = np.floor((x - x.min()) / rmax).astype(int), np.floor((y - y.min()) / rmax).astype(int)
    cells = {}
    for n, key in enumerate(zip(cx.tolist(), cy.tolist())):
        cells.setdefault(key, []).append(n)
    A, B, L = [], [], []
    for (a, b), mem in cells.items():
        cand = np.asarray([m for da in (-1, 0, 1) for db in (-1, 0, 1) for m in cells.get((a + da, b + db), [])])
        mem = np.asarray(mem)
        d = np.hypot(x[mem][:, None] - x[cand][None, :], y[mem][:, None] - y[cand][None, :])
        r, c = np.nonzero((d < rmax) & (mem[:, None] < cand[None, :]))
        A.append(mem[r]); B.append(cand[c]); L.append(d[r, c])
    A, B, L = np.concatenate(A), np.concatenate(B), np.concatenate(L)
    o = np.argsort(L, kind='stable')
    return A[o], B[o], L[o]


x, y, _ = core.load_buildings(ROOT / 'data' / 'hargeisa_buildings.geojson.gz')
lines, all_equal = [], True
for name, (x0, x1, y0, y1) in WINDOWS.items():
    sel = np.flatnonzero((x >= x0) & (x < x1) & (y >= y0) & (y < y1))
    xs, ys = x[sel], y[sel]
    t0 = time.time()
    I, J, D = core.delaunay_links(xs, ys, rmax=200.0)
    A, B, L = brute_force_links(xs, ys, 200.0)
    a = core.cluster_table(I, J, D, len(xs), THRESHOLDS)
    b = core.cluster_table(A, B, L, len(xs), THRESHOLDS)
    lines.append(f'{name}: {len(xs):,} buildings; Delaunay links {len(D):,}; brute-force pairs closer than 200 m {len(L):,}')
    for (d, c1, l1), (_, c2, l2) in zip(a, b):
        same = (c1, l1) == (c2, l2)
        all_equal &= same
        lines.append(f'  link distance {d:6.2f} m: Delaunay {c1:>6,} clusters, largest {l1:>6,} | brute force {c2:>6,} clusters, largest {l2:>6,} | {"identical" if same else "DIFFERENT"}')
    print(f'{name} done in {time.time() - t0:.0f} s', flush=True)
lines.append('')
lines.append('RESULT: ' + ('the Delaunay clusters are identical to brute force in every window at every distance tested.' if all_equal else 'DIFFERENCES FOUND'))
OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines))
assert all_equal
