"""Shared code for the Day 4 Mogadishu package (how does the city connect?).

Reads the building footprints, finds exactly which buildings are linked at each link distance, and provides the drawing helpers used
by make_animation.py and make_still.py. It is the Hargeisa package's code with the footprint count changed and with exact handling of
footprints that share the same centre.

Clustering is single linkage on footprint centres: two buildings are linked when their centres are closer than the link distance, and
buildings joined through chains of links form a cluster. It is exact. The minimum spanning tree of a point set is part of the set's
Delaunay triangulation, so the clusters made from Delaunay edges shorter than d are exactly the clusters made from all pairs closer than d.
Buildings with exactly the same centre are joined by zero-length links (they are closer than any link distance above 0).
validate_links.py checks all of this against brute force.
"""
import gzip, json
import numpy as np
import matplotlib.tri as mtri

N_EXPECTED = 536960
MAX_LINK = 200.0                                   # metres: the largest link distance used

# cluster-size colour ramp (Day 3 v4 template colours): position = log10(cluster size) / log10(number of buildings)
RAMP = [(0.00, '#4B545D'), (0.08, '#3A6B83'), (0.22, '#4C93A6'), (0.40, '#5FBDB6'), (0.58, '#9BE0CB'), (0.76, '#F4B860'), (0.95, '#F0836B')]
KNOTS = np.array([k for k, _ in RAMP])
RGB = np.array([[int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] for _, c in RAMP])


def load_buildings(path, with_rings=False):
    """Footprint centres (centre of each footprint's bounding box) and, if asked, the outer rings, in EPSG:32638 metres."""
    with gzip.open(path, 'rt', encoding='utf-8') as fh:
        gj = json.load(fh)
    assert '32638' in json.dumps(gj['crs']), gj.get('crs')
    feats = gj['features']
    assert len(feats) == N_EXPECTED, len(feats)
    x, y = np.empty(len(feats)), np.empty(len(feats))
    rings = [] if with_rings else None
    for i, f in enumerate(feats):
        g = f['geometry']
        ring = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)[:, :2]
        x[i], y[i] = (ring[:, 0].min() + ring[:, 0].max()) / 2, (ring[:, 1].min() + ring[:, 1].max()) / 2
        if with_rings:
            rings.append(ring)
    return x, y, rings


def delaunay_links(x, y, rmax=MAX_LINK):
    """Exact single-linkage links: the Delaunay edges no longer than rmax, shortest first. Returns (i, j, length).

    Buildings that share a centre with an earlier building are joined to it by a zero-length link, and only the distinct centres are triangulated."""
    n = len(x)
    uniq, first, inv = np.unique(np.stack([x, y], axis=1), axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    E = mtri.Triangulation(uniq[:, 0], uniq[:, 1]).edges
    assert np.unique(E.ravel()).size == len(uniq), 'a distinct point was left out of the triangulation'
    I, J = first[E[:, 0]], first[E[:, 1]]               # back to indices of the buildings
    L = np.hypot(x[I] - x[J], y[I] - y[J])
    dup = np.flatnonzero(first[inv] != np.arange(n))     # buildings that share their centre with an earlier one
    if len(dup):
        I = np.concatenate([I, first[inv[dup]]]); J = np.concatenate([J, dup]); L = np.concatenate([L, np.zeros(len(dup))])
    keep = L <= rmax
    I, J, L = I[keep], J[keep], L[keep]
    o = np.argsort(L, kind='stable')
    return I[o], J[o], L[o]


def pairs_between(xa, ya, xb, yb, rmax):
    """Distances of every pair (one point from set a, one from set b) closer than rmax, found exactly with a grid of rmax-sized cells."""
    ox, oy = min(xa.min(), xb.min()), min(ya.min(), yb.min())
    cells = {}
    for n, key in enumerate(zip(np.floor((xb - ox) / rmax).astype(int).tolist(), np.floor((yb - oy) / rmax).astype(int).tolist())):
        cells.setdefault(key, []).append(n)
    ca, cb = np.floor((xa - ox) / rmax).astype(int).tolist(), np.floor((ya - oy) / rmax).astype(int).tolist()
    out = []
    for n in range(len(xa)):
        cand = [m for da in (-1, 0, 1) for db in (-1, 0, 1) for m in cells.get((ca[n] + da, cb[n] + db), ())]
        if cand:
            d = np.hypot(xb[cand] - xa[n], yb[cand] - ya[n])
            out.append(d[d < rmax])
    return np.sort(np.concatenate(out)) if out else np.empty(0)


class Linker:
    """Union-find over links sorted by length. advance(d) links every pair closer than d (d must not decrease)."""

    def __init__(self, I, J, D, n):
        self.I, self.J, self.D = I.tolist(), J.tolist(), D.tolist()
        self.parent, self.size = list(range(n)), [1] * n
        self.n, self.e, self.clusters, self.largest = n, 0, n, 1

    def _find(self, a):
        parent = self.parent
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def _union_next(self):
        ra, rb = self._find(self.I[self.e]), self._find(self.J[self.e])
        self.e += 1
        if ra == rb:
            return
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.clusters -= 1
        if self.size[ra] > self.largest:
            self.largest = self.size[ra]

    def advance(self, d):
        ne = len(self.D)
        while self.e < ne and self.D[self.e] < d:
            self._union_next()

    def advance_until_largest(self, target):
        """Link in order of length until one cluster holds at least `target` buildings; return the length of the link that did it."""
        while self.largest < target:
            if self.e >= len(self.D):
                raise ValueError('the target cluster size is never reached')
            self._union_next()
        return self.D[self.e - 1]

    def roots(self):
        p = np.asarray(self.parent)
        while True:                                    # pointer jumping: every building points at the root of its cluster
            q = p[p]
            if (q == p).all():
                return p
            p = q

    def cluster_sizes(self):
        """Size of the cluster each building belongs to, and the sizes of all clusters."""
        p = self.roots()
        per_root = np.bincount(p, minlength=self.n)
        return per_root[p], per_root[per_root > 0]


def cluster_table(I, J, D, n, thresholds):
    """(distance, clusters, largest cluster) for each threshold, in one pass."""
    lk = Linker(I, J, D, n)
    out = []
    for d in thresholds:
        lk.advance(d)
        out.append((float(d), lk.clusters, lk.largest))
    return out


def ramp_colours(sizes, n=N_EXPECTED):
    t = np.log10(sizes) / np.log10(n)
    return np.stack([np.interp(t, KNOTS, RGB[:, c]) for c in range(3)], axis=1)


def gaussian_blur(img, s):
    h, w = img.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    kern = np.exp(-2 * np.pi ** 2 * s ** 2 * (fx ** 2 + fy ** 2))
    out = np.empty_like(img)
    for c in range(img.shape[2]):
        out[..., c] = np.fft.irfft2(np.fft.rfft2(img[..., c]) * kern, s=(h, w))
    return out


class Canvas:
    """A raster over a map window on which buildings are splatted as coloured points and blurred into a glow."""

    def __init__(self, x, y, x0, x1, y0, y1, mpp):
        self.cw, self.ch, self.mpp = int((x1 - x0) / mpp), int((y1 - y0) / mpp), mpp
        ix = np.clip(((x - x0) / mpp).astype(int), 0, self.cw - 1)
        iy = np.clip(((y1 - y) / mpp).astype(int), 0, self.ch - 1)
        self.flat = iy * self.cw + ix

    def light(self, col, d):
        """Light per pixel. The glow radius grows with the link distance d."""
        acc = np.stack([np.bincount(self.flat, weights=col[:, c], minlength=self.ch * self.cw) for c in range(3)], axis=1)
        acc = acc.reshape(self.ch, self.cw, 3)
        sig = max(0.8, (d / 2) / self.mpp / 1.3)
        return 0.55 * acc + 0.9 * gaussian_blur(acc, sig) + 0.45 * gaussian_blur(acc, sig * 2.6)


def soft_compress(light):
    """Compress brightness softly while keeping the hue, so dense areas keep their texture. Returns (hue, brightness 0-1)."""
    peak = light.max(axis=2, keepdims=True)
    return light / (peak + 1e-9), peak / (peak + 0.9)
