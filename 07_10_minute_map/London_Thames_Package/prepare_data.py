"""Day 7 (10-minute map) | The Thames through London: chain the OpenStreetMap river segments, find the main channel and measure it against the London outline.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded file is untrusted data, so Python ignores the current directory)

Inputs (read only; SHA-256 asserted):
  downloads/osm_overpass/thames.json         149 OpenStreetMap ways named "River Thames" (waterway=river) in a box around London, queried 2026-11-07 (see request.txt there)
  inputs/London_GLA_Boundary.(shp|shx|dbf|prj)   the Greater London Authority outline, EPSG:27700 (copied from Downloads/London GIS, which is not changed)
Uses the GDAL command-line tools gdaltransform and ogr2ogr found on PATH (GDAL 3.13.1 was used). No network access.

Method: all vertices are converted to British National Grid (EPSG:27700); the ways are joined into a graph by their OpenStreetMap node ids; the main channel is the shortest path from the westmost to the
eastmost vertex (side channels around islands are left out); the part of it between the first and the last vertex that lies inside the outline is the Thames "through London".

Writes to data/: thames_main_channel.npz (the main channel and the outline ring, EPSG:27700), thames_london_epsg27700.geojson (the channel from entry to exit, for QGIS) and prepare_log.json.
"""
import hashlib, heapq, json, math, shutil, subprocess, tempfile, collections
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, INP, DATA = ROOT / 'downloads' / 'osm_overpass', ROOT / 'inputs', ROOT / 'data'
DATA.mkdir(exist_ok=True)
SHAS = {DL / 'thames.json': '14670f7117214542abb91f136eae86f7121de8817ff5b5adb7b03a87c3a7fa04',
        INP / 'London_GLA_Boundary.shp': 'c2db37a31d454f10d6edaaac59c0894b5f96b931a42241b8f0b5b68434c2b287',
        INP / 'London_GLA_Boundary.shx': '40986fff03e794c0dd6c6b6e82a5b821ee354b114bd99bf896320d1a67b2e676',
        INP / 'London_GLA_Boundary.dbf': '9face085fbb13de0acd8a052004846a42444555a9f39b120508a3306cf7730a0',
        INP / 'London_GLA_Boundary.prj': 'd97d276680377a05a19a8b8030ae04c4a87e883a9e5c07d0c646e5402e773a89'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, want in SHAS.items():
    assert sha(p) == want, f'{p.name} is not the file this package was built from'


def tool(name):
    p = shutil.which(name)
    assert p, f'{name} not found on PATH (GDAL command-line tools are needed)'
    return p


def transform(points, s, t):
    r = subprocess.run([tool('gdaltransform'), '-s_srs', s, '-t_srs', t], input=''.join(f'{float(x)!r} {float(y)!r}\n' for x, y in points), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:300]
    res = [tuple(map(float, l.split()[:2])) for l in r.stdout.strip().splitlines()]
    assert len(res) == len(points), 'gdaltransform did not return one result per point'
    return res


d = json.loads((DL / 'thames.json').read_text(encoding='utf-8'))
ways = d['elements']
assert ways and all(w['type'] == 'way' and w['tags'].get('name') == 'River Thames' and w['tags'].get('waterway') == 'river' and 'nodes' in w for w in ways)
ll = {}
for w in ways:
    for nid, g in zip(w['nodes'], w['geometry']):
        ll[nid] = (g['lon'], g['lat'])
ids = list(ll)
xy = dict(zip(ids, transform([ll[i] for i in ids], 'EPSG:4326', 'EPSG:27700')))
with tempfile.TemporaryDirectory() as tmp:
    r = subprocess.run([tool('ogr2ogr'), '-f', 'GeoJSON', f'{tmp}/gla.geojson', str(INP / 'London_GLA_Boundary.shp'), '-lco', 'COORDINATE_PRECISION=1'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:300]
    feat = json.loads(Path(f'{tmp}/gla.geojson').read_text())['features']
assert len(feat) == 1 and feat[0]['geometry']['type'] == 'Polygon' and len(feat[0]['geometry']['coordinates']) == 1, 'the outline must be one polygon without holes'
ring = np.array(feat[0]['geometry']['coordinates'][0], float)
mpath = MPath(ring)
inside = {i: bool(mpath.contains_point(xy[i])) for i in ids}
# graph from the shared node ids
adj = collections.defaultdict(list); total_all = total_in = 0.0
for w in ways:
    for a, b in zip(w['nodes'][:-1], w['nodes'][1:]):
        L = math.dist(xy[a], xy[b]); adj[a].append((b, L)); adj[b].append((a, L)); total_all += L
        if inside[a] and inside[b]:
            total_in += L
seen, comps = {}, 0
for s in ids:
    if s in seen:
        continue
    comps += 1; stack = [s]; seen[s] = comps
    while stack:
        u = stack.pop()
        for v, _ in adj[u]:
            if v not in seen:
                seen[v] = comps; stack.append(v)
assert comps == 1, f'the river must be one connected network, found {comps} parts'
west = min(ids, key=lambda i: xy[i][0]); east = max(ids, key=lambda i: xy[i][0])
dist, prev, h = {west: 0.0}, {}, [(0.0, west)]
while h:
    du, u = heapq.heappop(h)
    if du > dist.get(u, 1e18):
        continue
    if u == east:
        break
    for v, L in adj[u]:
        if du + L < dist.get(v, 1e18):
            dist[v] = du + L; prev[v] = u; heapq.heappush(h, (du + L, v))
path = [east]
while path[-1] != west:
    path.append(prev[path[-1]])
path.reverse()
flags = [inside[i] for i in path]
i0, i1 = flags.index(True), len(flags) - 1 - flags[::-1].index(True)
seg = path[i0:i1 + 1]
segxy = np.array([xy[i] for i in seg])
step = np.hypot(*np.diff(segxy, axis=0).T)
length_km, straight_km = float(step.sum()) / 1000, math.dist(segxy[0], segxy[-1]) / 1000
a, b = ring[:-1], ring[1:]; ab = b - a
def to_edge(p):
    t = np.clip(((p - a) * ab).sum(1) / (ab ** 2).sum(1), 0, 1)
    return float(np.min(np.hypot(*(a + ab * t[:, None] - p).T)))
outside_max = max((to_edge(np.array(xy[i])) for i, f in zip(seg, flags[i0:i1 + 1]) if not f), default=0.0)
outside_km = sum(float(s) for s, fa, fb in zip(step, flags[i0:i1], flags[i0 + 1:i1 + 1]) if not (fa and fb)) / 1000
toggles = sum(1 for k in range(1, len(flags)) if flags[k] != flags[k - 1])
(e_ll, x_ll) = transform([tuple(segxy[0]), tuple(segxy[-1])], 'EPSG:27700', 'EPSG:4326')
np.savez_compressed(DATA / 'thames_main_channel.npz', path_xy=np.array([xy[i] for i in path]), inside=np.array(flags), i0=i0, i1=i1, ring=ring)
gj = {'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::27700'}},
      'features': [{'type': 'Feature', 'properties': {'name': 'River Thames, main channel from entry to exit of the London outline', 'length_km': round(length_km, 2), 'straight_km': round(straight_km, 2)},
                    'geometry': {'type': 'LineString', 'coordinates': [[round(float(x), 1), round(float(y), 1)] for x, y in segxy]}}]}
(DATA / 'thames_london_epsg27700.geojson').write_text(json.dumps(gj, separators=(',', ':')) + '\n', encoding='utf-8')
log = {'inputs_sha256': {k.name: v for k, v in SHAS.items()}, 'osm_base_timestamp': d['osm3s']['timestamp_osm_base'], 'ways': len(ways), 'vertices': len(ids), 'connected_parts': comps,
       'all_ways_length_km': round(total_all / 1000, 1), 'all_ways_length_inside_outline_km': round(total_in / 1000, 1),
       'main_channel_data_box_km': round(dist[east] / 1000, 1), 'main_channel_vertices': len(path),
       'entry_leave': {'entry_e_n_m': [round(float(segxy[0][0])), round(float(segxy[0][1]))], 'entry_lon_lat': [round(e_ll[0], 5), round(e_ll[1], 5)],
                       'exit_e_n_m': [round(float(segxy[-1][0])), round(float(segxy[-1][1]))], 'exit_lon_lat': [round(x_ll[0], 5), round(x_ll[1], 5)]},
       'through_london': {'length_km': round(length_km, 2), 'straight_line_km': round(straight_km, 2), 'ratio': round(length_km / straight_km, 3), 'vertices': len(seg),
                          'inside_outline_toggles_on_whole_path': toggles, 'km_with_an_end_outside_the_polygon': round(outside_km, 2), 'max_m_outside_the_polygon': round(outside_max)},
       'outline': {'extent_e_m': [round(float(ring[:, 0].min())), round(float(ring[:, 0].max()))], 'extent_n_m': [round(float(ring[:, 1].min())), round(float(ring[:, 1].max()))], 'ring_vertices': len(ring)}}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
