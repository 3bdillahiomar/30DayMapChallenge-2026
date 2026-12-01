"""Day 7 (10-minute map) | London's cycle hire docks: pick the docking stations out of the OpenStreetMap bike-rental points and measure how much of London lies near one.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded file is untrusted data, so Python ignores the current directory)

Inputs (read only; SHA-256 asserted):
  downloads/osm_overpass/bikes.json          1,341 OpenStreetMap bike-rental nodes and ways (all schemes) in a box around London, queried 2026-11-07 (see request.txt there)
  inputs/London_GLA_Boundary.(shp|shx|dbf|prj)   the Greater London Authority outline, EPSG:27700 (copied from Downloads/London GIS, which is not changed)
Uses the GDAL command-line tools gdaltransform and ogr2ogr found on PATH (GDAL 3.13.1 was used). No network access.

Method: the docking stations are the elements tagged network=tfl_cycle_hire (London's public cycle hire scheme); other schemes (Beryl, Brompton, Lime and untagged points) are left out. Positions are
converted to British National Grid (EPSG:27700); a way is placed at its centre. On a 100 m grid over the outline, each cell centre inside the outline gets its straight-line distance to the nearest station.

Writes to data/: docks.npz (positions, outline, the 800 m coverage grid), docks_epsg27700.geojson (the stations as points, for QGIS) and prepare_log.json.
"""
import collections, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, INP, DATA = ROOT / 'downloads' / 'osm_overpass', ROOT / 'inputs', ROOT / 'data'
DATA.mkdir(exist_ok=True)
SHAS = {DL / 'bikes.json': 'bc28faf950c729cdeb184cf8a189717a353b91bc6a527695b5b0e165cb4f9d5e',
        INP / 'London_GLA_Boundary.shp': 'c2db37a31d454f10d6edaaac59c0894b5f96b931a42241b8f0b5b68434c2b287',
        INP / 'London_GLA_Boundary.shx': '40986fff03e794c0dd6c6b6e82a5b821ee354b114bd99bf896320d1a67b2e676',
        INP / 'London_GLA_Boundary.dbf': '9face085fbb13de0acd8a052004846a42444555a9f39b120508a3306cf7730a0',
        INP / 'London_GLA_Boundary.prj': 'd97d276680377a05a19a8b8030ae04c4a87e883a9e5c07d0c646e5402e773a89'}
NETWORK = 'tfl_cycle_hire'
WALK_M = 800.0                                                            # 10 minutes at 80 m a minute
SHARES_M = (300, 500, 800, 1000, 2000, 5000)
CELL = 100.0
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


d = json.loads((DL / 'bikes.json').read_text(encoding='utf-8'))
all_els = [e for e in d['elements'] if e['tags'].get('amenity') == 'bicycle_rental']
els = [e for e in all_els if e['tags'].get('network') == NETWORK]
assert len(els) > 700 and all(e['tags'].get('bicycle_rental') == 'docking_station' for e in els)
pos = [((e['lon'], e['lat']) if e['type'] == 'node' else (e['center']['lon'], e['center']['lat'])) for e in els]
xy = np.array(transform(pos, 'EPSG:4326', 'EPSG:27700'))
with tempfile.TemporaryDirectory() as tmp:
    r = subprocess.run([tool('ogr2ogr'), '-f', 'GeoJSON', f'{tmp}/gla.geojson', str(INP / 'London_GLA_Boundary.shp'), '-lco', 'COORDINATE_PRECISION=1'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:300]
    feat = json.loads(Path(f'{tmp}/gla.geojson').read_text())['features']
assert len(feat) == 1 and feat[0]['geometry']['type'] == 'Polygon' and len(feat[0]['geometry']['coordinates']) == 1
ring = np.array(feat[0]['geometry']['coordinates'][0], float)
mp = MPath(ring)
inside = mp.contains_points(xy)
n_outside = int((~inside).sum())
xy_in = xy[inside]
els_in = [e for e, f in zip(els, inside) if f]
# coverage on a 100 m grid over the outline
x0, y0 = float(ring[:, 0].min()), float(ring[:, 1].min())
gx = x0 + CELL / 2 + CELL * np.arange(int(np.ceil((ring[:, 0].max() - x0) / CELL)))
gy = y0 + CELL / 2 + CELL * np.arange(int(np.ceil((ring[:, 1].max() - y0) / CELL)))
GX, GY = np.meshgrid(gx, gy)
P = np.column_stack([GX.ravel(), GY.ravel()])
in_out = mp.contains_points(P)
dmin = np.full(len(P), np.inf)
for i in np.flatnonzero(in_out)[::20000]:
    pass
idx = np.flatnonzero(in_out)
for k in range(0, len(idx), 20000):
    sel = idx[k:k + 20000]
    dd = np.hypot(P[sel, None, 0] - xy_in[None, :, 0], P[sel, None, 1] - xy_in[None, :, 1])
    dmin[sel] = dd.min(1)
area_km2 = float(in_out.sum()) * CELL * CELL / 1e6
shares = {str(m): round(100 * float((dmin[idx] <= m).mean()), 2) for m in SHARES_M}
cover = (in_out & (dmin <= WALK_M)).reshape(GX.shape).astype(np.uint8)
centre = np.median(xy_in, axis=0)
r = np.hypot(*(xy_in - centre).T)
rq = {q: float(np.quantile(r, q)) for q in (0.5, 0.9, 0.95, 1.0)}
cap = [e['tags'].get('capacity') for e in els_in]
capn = [int(c) for c in cap if c and str(c).isdigit()]
others = collections.Counter(e['tags'].get('network') or e['tags'].get('operator') or e['tags'].get('brand') or 'untagged' for e in all_els if e['tags'].get('network') != NETWORK)
np.savez_compressed(DATA / 'docks.npz', dock_xy=xy_in, ring=ring, centre=centre, cover=cover, grid_x0=x0, grid_y0=y0, cell=CELL)
gj = {'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::27700'}},
      'features': [{'type': 'Feature', 'properties': {'osm_type': e['type'], 'osm_id': e['id'], 'name': e['tags'].get('name'), 'capacity': e['tags'].get('capacity')},
                    'geometry': {'type': 'Point', 'coordinates': [round(float(x), 1), round(float(y), 1)]}} for e, (x, y) in zip(els_in, xy_in)]}
(DATA / 'docks_epsg27700.geojson').write_text(json.dumps(gj, separators=(',', ':'), ensure_ascii=False) + '\n', encoding='utf-8')
log = {'inputs_sha256': {k.name: v for k, v in SHAS.items()}, 'osm_base_timestamp': d['osm3s']['timestamp_osm_base'], 'bike_rental_elements_all_schemes': len(all_els), 'network_used': NETWORK,
       'docking_stations': len(els), 'as_nodes': sum(e['type'] == 'node' for e in els), 'as_ways_placed_at_their_centre': sum(e['type'] == 'way' for e in els), 'outside_the_outline': n_outside,
       'other_elements_left_out': dict(others.most_common()), 'outline_area_km2_on_the_grid': round(area_km2, 1), 'walk_m': WALK_M,
       'share_of_outline_area_within_m': shares, 'centre_of_docks_e_n_m': [round(float(centre[0])), round(float(centre[1]))],
       'radius_from_centre_km': {'p50': round(rq[0.5] / 1000, 2), 'p90': round(rq[0.9] / 1000, 2), 'p95': round(rq[0.95] / 1000, 2), 'max': round(rq[1.0] / 1000, 2)},
       'share_of_docks_within_5km_of_centre_pct': round(100 * float((r <= 5000).mean()), 1), 'outline_farthest_vertex_from_centre_km': round(float(np.hypot(*(ring - centre).T).max()) / 1000, 1),
       'capacity_tag': {'stations_with_capacity': len(capn), 'of': len(els_in), 'sum': int(sum(capn)), 'min': int(min(capn)), 'median': int(np.median(capn)), 'max': int(max(capn))},
       'stations_sharing_a_10_m_position': sum(1 for v in collections.Counter(map(tuple, np.round(xy_in, -1))).values() if v > 1)}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
