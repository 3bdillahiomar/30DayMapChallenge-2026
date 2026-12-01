"""Day 6 (Vintage) | Berbera: prepare the derived data from the downloaded files.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only; each in its own folder under downloads/):
  downloads/google_open_buildings/3d9_buildings.csv.gz        Google Open Buildings v3, S2 level-4 tile 3d9 (47.7 MB): the town east of 45.0 E
  downloads/google_open_buildings_163/163_buildings.csv.gz    Google Open Buildings v3, S2 level-4 tile 163 (327.8 MB): the town west of 45.0 E
  downloads/osm_overpass/berbera_osm.json                     OpenStreetMap ways in a 25 x 22 km box: coastline, highways, piers, breakwater, harbour (Overpass, 6 Nov 2026)
Uses the GDAL command-line tools (ogr2ogr, gdaltransform) found on PATH; GDAL 3.13.1 was used. No network access.

Writes to data/:
  berbera_buildings.geojson.gz   the footprints of both tiles in the cut-out box, EPSG:32638, coordinates rounded to 0.1 m
  osm_utm38n.json.gz             the OpenStreetMap lines in EPSG:32638 (coastline, roads by class, piers, breakwater)
  town.npz                       which footprints form the town (the largest cluster linked within 150 m) and its centre
  prepare_log.json               counts and checks written while preparing
"""
import gzip, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
DATA.mkdir(exist_ok=True)
EPSG = 32638
CUT_LONLAT = (44.88, 10.37, 45.12, 10.52)                      # footprint cut-out: lon min, lat min, lon max, lat max
TILES = {'3d9': DL / 'google_open_buildings' / '3d9_buildings.csv.gz', '163': DL / 'google_open_buildings_163' / '163_buildings.csv.gz'}
TOWN_LINK_M = 150.0                                           # buildings closer than this (centre to centre) are in the same cluster
log = {}


def tool(name):
    p = shutil.which(name)
    assert p, f'{name} not found on PATH (GDAL command-line tools are needed to prepare the data)'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    assert r.returncode == 0, f'{cmd[0]} failed: {r.stderr[:300]}'
    return r.stdout


# ---------------------------------------------------------------- 1. footprints from the two tiles
feats = []
with tempfile.TemporaryDirectory() as tmp:
    for tid, src in TILES.items():
        gj = Path(tmp) / f'{tid}.geojson'
        run([tool('ogr2ogr'), '-f', 'GeoJSON', str(gj), f'/vsigzip/{src}', '-oo', 'GEOM_POSSIBLE_NAMES=geometry', '-oo', 'KEEP_GEOM_COLUMNS=NO',
             '-s_srs', 'EPSG:4326', '-t_srs', f'EPSG:{EPSG}', '-spat', *map(str, CUT_LONLAT), '-select', 'area_in_meters,confidence,full_plus_code',
             '-lco', 'COORDINATE_PRECISION=1', '-lco', 'WRITE_BBOX=NO'])
        part = json.load(open(gj))['features']
        log[f'footprints_from_tile_{tid}'] = len(part)
        feats += part
codes = [f['properties']['full_plus_code'] for f in feats]
log['footprints'] = len(feats)
log['repeated_plus_codes'] = len(codes) - len(set(codes))
print(f"footprints in the cut-out: {len(feats):,} (tile 3d9 {log['footprints_from_tile_3d9']:,}, tile 163 {log['footprints_from_tile_163']:,}); repeated plus codes {log['repeated_plus_codes']}")
gjz = {'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::32638'}}, 'features': feats}
with gzip.GzipFile(DATA / 'berbera_buildings.geojson.gz', 'wb', compresslevel=9, mtime=0) as fo:
    fo.write(json.dumps(gjz, separators=(',', ':')).encode('utf-8'))
n = len(feats)
cx, cy = np.empty(n), np.empty(n)
for i, f in enumerate(feats):
    g = f['geometry']
    r = np.asarray((g['coordinates'] if g['type'] == 'Polygon' else g['coordinates'][0])[0], float)
    cx[i], cy[i] = (r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2
log['footprint_extent_e_m'] = [round(float(cx.min())), round(float(cx.max()))]
log['footprint_extent_n_m'] = [round(float(cy.min())), round(float(cy.max()))]

# the town = the largest cluster of footprint centres linked within TOWN_LINK_M
par = np.arange(n)
def find(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
cells = {}
for i in range(n):
    cells.setdefault((int(cx[i] // TOWN_LINK_M), int(cy[i] // TOWN_LINK_M)), []).append(i)
for (gx, gy), idx in cells.items():
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for j in cells.get((gx + dx, gy + dy), ()):
                for i in idx:
                    if i < j and (cx[i] - cx[j]) ** 2 + (cy[i] - cy[j]) ** 2 < TOWN_LINK_M ** 2:
                        a, b = find(i), find(j)
                        if a != b:
                            par[a] = b
roots = np.array([find(i) for i in range(n)])
vals, counts = np.unique(roots, return_counts=True)
town = roots == vals[np.argmax(counts)]
TX, TY = float(np.median(cx[town])), float(np.median(cy[town]))
np.savez_compressed(DATA / 'town.npz', town=town, tx=TX, ty=TY)
log.update(town_footprints=int(town.sum()), next_largest_cluster=int(sorted(counts)[-2]), town_centre_e_n_m=[round(TX), round(TY)],
           town_extent_e_m=[round(float(cx[town].min())), round(float(cx[town].max()))], town_extent_n_m=[round(float(cy[town].min())), round(float(cy[town].max()))])
print(f"town = largest {TOWN_LINK_M:.0f} m cluster: {int(town.sum()):,} footprints, centre E {TX:.0f} N {TY:.0f}; next largest cluster {log['next_largest_cluster']:,}")

# ---------------------------------------------------------------- 2. OpenStreetMap lines to UTM 38N
osm = json.loads((DL / 'osm_overpass' / 'berbera_osm.json').read_text())
ways = osm['elements']
pts = [(p['lon'], p['lat']) for w in ways for p in w['geometry']]
xy = run([tool('gdaltransform'), '-s_srs', 'EPSG:4326', '-t_srs', f'EPSG:{EPSG}'], input='\n'.join(f'{a} {b}' for a, b in pts) + '\n').split('\n')
xy = [tuple(map(float, s.split()[:2])) for s in xy if s.strip()]
assert len(xy) == len(pts)
out, k = {'coastline': [], 'pier': [], 'breakwater': [], 'harbour': [], 'roads': {}}, 0
for w in ways:
    m = len(w['geometry'])
    line = [[round(x, 1), round(y, 1)] for x, y in xy[k:k + m]]
    k += m
    t = w.get('tags', {})
    if t.get('natural') == 'coastline':
        out['coastline'].append(line)
    elif 'highway' in t:
        out['roads'].setdefault(t['highway'], []).append(line)
    elif t.get('man_made') == 'pier':
        out['pier'].append(line)
    elif t.get('man_made') == 'breakwater':
        out['breakwater'].append(line)
    elif 'harbour' in t:
        out['harbour'].append(line)
assert k == len(xy)
with gzip.GzipFile(DATA / 'osm_utm38n.json.gz', 'wb', compresslevel=9, mtime=0) as fo:
    fo.write(json.dumps(out, separators=(',', ':')).encode('utf-8'))
log['osm_timestamp'] = osm['osm3s']['timestamp_osm_base']
log['osm_ways'] = {'coastline': len(out['coastline']), 'pier': len(out['pier']), 'breakwater': len(out['breakwater']), 'harbour': len(out['harbour']),
                   'roads': {c: len(v) for c, v in sorted(out['roads'].items())}}
print('OSM ways:', log['osm_ways'])
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=2), encoding='utf-8')
