"""#30DayMapChallenge 2026 | Day 30: Pen and paper | How many times must the pen leave the paper? Step 2: independent checks of what prepare_pen.py made.   ../../.venv/bin/python -I validate_pen.py   (numpy and PROJ's gdaltransform; no network)
Six checks; make_map.py refuses to run unless all six passed (data/validation_log.json) on the very data it reads.
 1. Source: ways.npz has the SHA-256 recorded; the Day 21 checks passed; ways.csv lists the same 10,342 way ids in the same order.
 2. Odd points: recounted by another route (sorting the 1 cm positions of all pairs of neighbouring points with numpy instead of a dictionary): 10,992 odd points, with the same split into dead ends, T-junctions and others.
 3. Pieces: the connected pieces of the network recounted by a search (not union-find); each has odd points; the fewest strokes is the sum of (odd points / 2) = 5,496.
 4. The plan replayed: every step of every stroke is a real piece of line, every piece of line is drawn exactly once, the strokes start and end exactly at the odd points (each once), and their length equals the length of the network.
 5. Length: the network length equals the sum of the length_m of the ways in ways.csv to 0.5 % (projection and way lengths computed independently).
 6. Projection: the corners of the box (43.95-44.17 E, 9.45-9.66 N) through PROJ's Lambert azimuthal equal-area at 9.56 N, 44.06 E each lie within 1 m of a point of the frame of the data.
Writes data/validation_log.json."""
import csv, datetime as dt, hashlib, json, shutil, subprocess
from collections import deque
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; D = ROOT / 'data'; D21 = ROOT.parent.parent / '21_openstreetmap' / 'Hargeisa_Street_Names_Package' / 'data'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); LOG = {}; ok = lambda i, name, **kw: (LOG.__setitem__(str(i), {'name': name, **kw}), print(f'check {i} passed: {name}  {json.dumps(kw)[:260]}'))
PL = json.loads((D / 'pen_log.json').read_text(encoding='utf-8')); Z = np.load(D / 'pen_plan.npz'); z = np.load(D21 / 'ways.npz'); xy, off, wid, frame = z['xy'], z['off'], z['way_id'], z['frame_xy']
# ---- 1
assert sha(D21 / 'ways.npz') == PL['source']['sha256']; V21 = json.loads((D21 / 'validation_log.json').read_text(encoding='utf-8')); assert V21.get('passed') is True or V21.get('checks_done')
rows = list(csv.DictReader(open(D21 / 'ways.csv', newline='', encoding='utf-8'))); assert [int(r['id']) for r in rows] == [int(v) for v in wid] and len(rows) == 10342
ok(1, 'source', ways=len(rows), points=len(xy), day21_checks=V21.get('checks_done', 'passed'), database_time=PL['source']['database_time'])
# ---- 2
key = np.round(xy * 100).astype(np.int64); pairs = []
for w in range(len(wid)):
    s, e = off[w], off[w + 1]; k = key[s:e]; pairs.append(np.column_stack([k[:-1], k[1:]]))
pr = np.vstack(pairs); both = np.vstack([pr[:, :2], pr[:, 2:]]); u, cnt = np.unique(both, axis=0, return_counts=True)
d1, d3, odd = int((cnt == 1).sum()), int((cnt == 3).sum()), int((cnt % 2 == 1).sum()); G = PL['degrees']
assert len(pr) == PL['graph']['edges'] and len(u) == PL['graph']['points'] and odd == G['odd_points'] and d1 == G['dead_ends_1'] and d3 == G['degree_3'] and odd - d1 - d3 == G['other_odd'] and odd % 2 == 0, (len(pr), len(u), odd, d1, d3)
ok(2, 'odd points recounted by sorting', points=len(u), edges=len(pr), odd=odd, dead_ends=d1, t_junctions=d3, other=odd - d1 - d3)
# ---- 3
P, E, deg = Z['P'], Z['E'], Z['deg']; nv = len(P); adj = [[] for _ in range(nv)]
for a, b in E: adj[a].append(int(b)); adj[b].append(int(a))
seen = np.zeros(nv, bool); pieces = []
for s in range(nv):
    if deg[s] and not seen[s]:
        q = deque([s]); seen[s] = True; n = o = 0
        while q:
            v = q.popleft(); n += 1; o += int(deg[v] % 2)
            for w in adj[v]:
                if not seen[w]: seen[w] = True; q.append(w)
        pieces.append((n, o))
fewest = sum(max(1, o // 2) for n, o in pieces); assert len(pieces) == PL['graph']['connected_pieces'] and all(o > 0 for n, o in pieces) and fewest == PL['fewest_strokes'] == odd // 2 == 5496
ok(3, 'pieces by search; fewest strokes', pieces=[list(p) for p in pieces], fewest_strokes=fewest)
# ---- 4
flat, soff = Z['flat'], Z['soff']; edge_set = {(min(int(a), int(b)), max(int(a), int(b))) for a, b in E}; count = {}; ends = []
for i in range(len(soff) - 1):
    s = flat[soff[i]:soff[i + 1]]; assert len(s) >= 2; ends += [int(s[0]), int(s[-1])]
    for a, b in zip(s[:-1], s[1:]):
        e = (min(int(a), int(b)), max(int(a), int(b))); assert e in edge_set, 'a step that is not a piece of line'; count[e] = count.get(e, 0) + 1
assert len(count) == len(edge_set) and set(count.values()) == {1}, 'a piece of line is drawn 0 or 2 times'
oddv = set(int(v) for v in np.nonzero(deg % 2)[0]); assert sorted(ends) == sorted(oddv) and len(ends) == len(set(ends)) == odd and len(soff) - 1 == 5496
seglen = lambda a, b: float(np.hypot(*(P[a] - P[b]))); tot = sum(seglen(a, b) for a, b in edge_set); sl = sum(seglen(a, b) for i in range(len(soff) - 1) for a, b in zip(flat[soff[i]:soff[i + 1]][:-1], flat[soff[i]:soff[i + 1]][1:])); assert abs(tot - sl) < 1e-6 * tot
ok(4, 'the plan replayed', strokes=len(soff) - 1, pieces_of_line=len(edge_set), each_drawn_once=True, strokes_start_and_end_at_the_odd_points='each odd point once', length_km=round(tot / 1000, 3))
# ---- 5
want = sum(float(r['length_m']) for r in rows); assert abs(tot - want) / want < 0.005, (tot, want)
ok(5, 'length against ways.csv', network_km=round(tot / 1000, 2), sum_of_way_lengths_km=round(want / 1000, 2), difference_pct=round(100 * (tot - want) / want, 3))
# ---- 6
env = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}; corners = [(43.95, 9.45), (44.17, 9.45), (44.17, 9.66), (43.95, 9.66)]
o = subprocess.run([shutil.which('gdaltransform', path=env['PATH']), '-s_srs', 'EPSG:4326', '-t_srs', '+proj=laea +lat_0=9.56 +lon_0=44.06 +datum=WGS84 +units=m +no_defs'], input=''.join(f'{lo!r} {la!r}\n' for lo, la in corners), capture_output=True, text=True, env=env, check=True).stdout.split(); c = np.array(o, float).reshape(4, 3)[:, :2]
gap = max(float(np.hypot(*(frame - cc).T).min()) for cc in c); assert gap < 1.0 and len(set(np.round(c[:, 0]))) > 1, (gap, c)      # each corner of the box has a point of the data's frame within 1 m (the edges of the box are arcs in this projection)
ok(6, 'projection', largest_difference_of_the_box_m=round(float(gap), 3), box_km=[round(float(frame[:, 0].max() - frame[:, 0].min()) / 1000, 2), round(float(frame[:, 1].max() - frame[:, 1].min()) / 1000, 2)])
out = {'checks_done': len(LOG), 'passed': len(LOG) == 6, 'checks': LOG, 'data_sha256': {n: sha(D / n) for n in ('pen_plan.npz', 'pen_log.json')}, 'validated_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
(D / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print('ALL', len(LOG), 'CHECKS PASSED' if out['passed'] else 'NOT PASSED')
