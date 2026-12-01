"""#30DayMapChallenge 2026 | Day 30: Pen and paper | How many times must the pen leave the paper? Step 1: the streets as a graph, the points where the pen must lift, and a real drawing plan.   ../../.venv/bin/python -I prepare_pen.py   (numpy only, no network)

Reads, in place and read only, the Day 21 data: every way tagged `highway` that OpenStreetMap held on 18 November 2026 and that touches a box of 43.95-44.17 E, 9.45-9.66 N round Hargeisa (10,342 ways, 89,183 points, in metres of a Lambert azimuthal equal-area projection centred on 9.56 N, 44.06 E).
THE PUZZLE: draw every street without retracing a line. Take every pair of neighbouring points of a way as one piece of line (an edge) and points that have the same position (to 1 cm) as one point; the number of edges at a point is its degree.
A pen can only start or stop at a point of odd degree (a dead end, a T-junction, a five-way junction...), and every odd point is the start or the end of exactly one stroke, so the fewest strokes is (odd points) / 2 for each connected piece of the network (at least 1).
This script builds such a plan, to prove the number can be reached: it joins every odd point to one extra point, walks an Euler circuit of that graph (Hierholzer), and cuts the circuit at the extra point: each piece is one stroke.
Writes data/pen_plan.npz (points, edges, the strokes), data/pen_log.json, and outputs/Hargeisa_One_Pen_Plan.svg (one path per stroke: a plan that a pen plotter could draw)."""
import hashlib, json
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; D21 = ROOT.parent.parent / '21_openstreetmap' / 'Hargeisa_Street_Names_Package' / 'data'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
V21 = json.loads((D21 / 'validation_log.json').read_text(encoding='utf-8')); assert V21.get('passed') is True or V21.get('checks_done'), 'the Day 21 checks did not pass'
z = np.load(D21 / 'ways.npz'); xy, off, wid, frame = z['xy'], z['off'], z['way_id'], z['frame_xy']; assert xy.shape == (89183, 2) and len(wid) == 10342 and off[-1] == len(xy)
key = np.round(xy * 100).astype(np.int64); kid = {}; vid = np.empty(len(xy), np.int64); first = []
for i, k in enumerate(map(tuple, key)):
    j = kid.get(k)
    if j is None: j = kid[k] = len(kid); first.append(i)
    vid[i] = j
nv = len(kid); P = xy[np.array(first)]                                                          # coordinates of the points (first occurrence)
edges = []; loops = 0
for w in range(len(wid)):
    for i in range(off[w], off[w + 1] - 1):
        a, b = int(vid[i]), int(vid[i + 1])
        if a == b: loops += 1
        else: edges.append((a, b))
E = np.array(edges); und = {(min(a, b), max(a, b)) for a, b in edges}; assert len(und) == len(edges), 'a piece of line is drawn twice in the data'
deg = np.bincount(E.ravel(), minlength=nv); odd = np.nonzero(deg % 2)[0]
# ---- connected pieces
par = list(range(nv))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for a, b in edges: par[find(a)] = find(b)
comp = defaultdict(lambda: [0, 0, 0.0])
for v in range(nv):
    if deg[v]: r = find(v); comp[r][0] += 1; comp[r][1] += int(deg[v] % 2)
strokes_min = sum(max(1, c[1] // 2) for c in comp.values()); assert all(c[1] > 0 for c in comp.values()) and strokes_min == len(odd) // 2
# ---- the plan: odd points joined to an extra point S, Euler circuit, cut at S
S = nv; m = len(edges); adj = [[] for _ in range(nv + 1)]
for eid, (a, b) in enumerate(edges): adj[a].append((b, eid)); adj[b].append((a, eid))
for k, v in enumerate(odd): adj[int(v)].append((S, m + k)); adj[S].append((int(v), m + k))
used = bytearray(m + len(odd)); ptr = [0] * (nv + 1); stack = [S]; path = []
while stack:
    v = stack[-1]; a = adj[v]
    while ptr[v] < len(a) and used[a[ptr[v]][1]]: ptr[v] += 1
    if ptr[v] < len(a): w, e = a[ptr[v]]; used[e] = 1; stack.append(w)
    else: path.append(stack.pop())
assert all(used) and path[0] == S and path[-1] == S and len(path) == m + len(odd) + 1
strokes = []; cur = []
for v in path:
    if v == S:
        if cur: strokes.append(cur); cur = []
    else: cur.append(v)
assert len(strokes) == len(odd) // 2 == strokes_min, (len(strokes), strokes_min)
L = lambda s: float(sum(np.hypot(*(P[s[i + 1]] - P[s[i]])) for i in range(len(s) - 1)))
lens = np.array([L(s) for s in strokes]); total = float(sum(np.hypot(*(P[b] - P[a])) for a, b in edges))
flat = np.concatenate([np.array(s) for s in strokes]); soff = np.concatenate([[0], np.cumsum([len(s) for s in strokes])])
np.savez_compressed(ROOT / 'data' / 'pen_plan.npz', P=P, E=E, deg=deg, odd=odd, flat=flat, soff=soff, frame=frame)
inside = lambda p: (frame[:, 0].min() <= p[0] <= frame[:, 0].max()) and (frame[:, 1].min() <= p[1] <= frame[:, 1].max())
log = {'source': {'file': '21_openstreetmap/Hargeisa_Street_Names_Package/data/ways.npz', 'sha256': sha(D21 / 'ways.npz'), 'ways': int(len(wid)), 'points': int(len(xy)), 'database_time': json.loads((D21 / 'streets_log.json').read_text(encoding='utf-8'))['database_time']},
       'graph': {'points': nv, 'edges': m, 'zero_length_pairs_skipped': loops, 'connected_pieces': len(comp), 'total_length_km': round(total / 1000, 1)},
       'degrees': {'dead_ends_1': int((deg == 1).sum()), 'degree_3': int((deg == 3).sum()), 'other_odd': int(((deg % 2 == 1) & (deg != 1) & (deg != 3)).sum()), 'odd_points': int(len(odd)), 'even_points': int(((deg % 2 == 0) & (deg > 0)).sum())},
       'odd_points_outside_the_box': int(sum(not inside(P[v]) for v in odd)), 'fewest_strokes': strokes_min,
       'plan': {'strokes': len(strokes), 'length_m': {'mean': round(float(lens.mean()), 1), 'median': round(float(np.median(lens)), 1), 'longest': round(float(lens.max()), 1), 'shortest': round(float(lens.min()), 2), 'strokes_under_100_m': int((lens < 100).sum()), 'strokes_over_5_km': int((lens > 5000).sum())}}}
(ROOT / 'data' / 'pen_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
x0, y1 = float(P[:, 0].min()), float(P[:, 1].max()); u = lambda p: f'{(p[0] - x0) / 10:.1f},{(y1 - p[1]) / 10:.1f}'; W = (P[:, 0].max() - x0) / 10; H = (y1 - P[:, 1].min()) / 10
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W / 10:.1f}cm" height="{H / 10:.1f}cm"><!-- Hargeisa: {len(strokes)} pen strokes, every OpenStreetMap street once; 1 unit = 10 m -->', '<g fill="none" stroke="#000" stroke-width="0.6" stroke-linejoin="round" stroke-linecap="round">']
for s in strokes: svg.append('<path d="M' + ' L'.join(u(P[v]) for v in s) + '"/>')
svg += ['</g></svg>']; (ROOT / 'outputs' / 'Hargeisa_One_Pen_Plan.svg').write_text('\n'.join(svg) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
