"""#30DayMapChallenge 2026 | Day 24: Network | The communication towers of East Africa in OpenStreetMap. Step 2: sort the objects, place them, count them. No network.   ../../.venv/bin/python -I prepare_towers.py

Reads (SHA-256 asserted)
  downloads/osm_overpass/box_<i>.json   the nine Overpass answers (fetch_osm.py): every man_made tower, mast, communications_tower and antenna, everything with tower:type=communication, a communication:* tag or a telecom=* tag, in 23 to 52 E, 12.5 S to 18.8 N
  inputs/geometry.npz                   the map geometry of the Day 24 seismometer map (Natural Earth 1:10m countries, coast, lakes, boundary lines and the eleven units, already projected; a copy of ../Seismic_Network_East_Africa_Package/data/geometry.npz)
Rules
  - an object returned by two boxes is kept once (OSM type and id); a way or relation is placed at the centre Overpass gives; objects outside the frame are dropped.
  - DRAWN ("communication structure"): man_made is tower, mast, communications_tower or antenna AND one of: tower:type=communication; man_made=communications_tower; man_made=antenna; a communication:* tag that is not "no".
  - NOT drawn, counted apart: towers and masts of another kind (tower:type = minaret, observation, lighting, bell_tower, defensive, ...); towers and masts with NO tower:type (they may or may not be for communication: OpenStreetMap does not say); telecom=* objects that are not towers (exchanges, cabinets, ...).
  - two drawn objects closer than 25 m count as one PLACE (single linkage on a 25 m grid of neighbours): a node and a building outline of the same tower, or several masts on one site. The map draws objects; the tables give both numbers.
  - each object gets the code of the Natural Earth unit (ERI, DJI, ETH, SOL, SOM, SDS, KEN, UGA, RWA, BDI, TZA) whose polygon holds it, else "other"; these counts go to the tables only, never onto the image.
Projection: equirectangular, true scale at 3 N, centred on 37.5 E, sphere of 6,371 km (the Day 24 frame): x = R cos(3 N) (lon - 37.5 E), y = R lat.
Numbers: objects by kind, share with an operator tag, places, the one-degree squares that hold them and how few squares hold half of them.
Writes data/towers.csv (OSM type and id, position, man_made, tower:type, whether an operator is tagged, unit; no names), data/towers.npz, data/towers_log.json.
"""
import csv, hashlib, json, math
from collections import Counter
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA, IN = ROOT / 'downloads' / 'osm_overpass', ROOT / 'data', ROOT / 'inputs'
GEO_SHA = '4e1f98362d5d743630cfed3db30c2d9e86b09024d03ffbae2f0d4a5d693a8497'
W, S, E, N = 23.0, -12.5, 52.0, 18.8; R_KM, LON0, LAT0 = 6371.0, 37.5, 3.0
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(IN / 'geometry.npz') == GEO_SHA, 'inputs/geometry.npz is not the Day 24 file'
reqs = list(csv.DictReader(open(DL / 'requests.csv', newline='', encoding='utf-8'))); assert len(reqs) == 9
def proj(lon, lat): return R_KM * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon, float) - LON0), R_KM * 1000 * np.radians(np.asarray(lat, float))

objs = {}; raw = 0; bases = []
for r in reqs:
    p = DL / f"box_{r['box']}.json"; assert sha(p) == r['sha256'], p; j = json.loads(p.read_bytes()); bases.append(j['osm3s']['timestamp_osm_base'])
    for e in j['elements']:
        raw += 1; c = e if e['type'] == 'node' else e.get('center')
        if c is None or 'lat' not in c: continue
        objs.setdefault((e['type'], e['id']), (float(c['lat']), float(c['lon']), e.get('tags', {})))
in_frame = {k: v for k, v in objs.items() if S <= v[0] <= N and W <= v[1] <= E}
STRUCT = ('tower', 'mast', 'communications_tower', 'antenna')
def classify(t):
    mm = t.get('man_made', ''); kinds = [m for m in mm.replace(' ', '').split(';') if m in STRUCT]
    if not kinds: return 'not a tower (telecom or communication tag only)', ''
    kind = kinds[0]; tt = t.get('tower:type', '')
    comm_tag = any(k.startswith('communication:') and str(v).lower() not in ('no', 'false', '0') for k, v in t.items())
    if tt == 'communication' or kind in ('communications_tower', 'antenna') or comm_tag: return 'communication', kind
    if tt == '': return 'tower or mast with no type', kind
    return 'tower or mast of another kind', kind
rows = []; cls = Counter(); other_types = Counter()
for (typ, oid), (la, lo, t) in sorted(in_frame.items()):
    c, kind = classify(t); cls[c] += 1
    if c == 'tower or mast of another kind': other_types[t.get('tower:type', '')] += 1
    if c == 'communication': rows.append(dict(osm_type=typ, osm_id=oid, latitude=la, longitude=lo, man_made=kind, tower_type=t.get('tower:type', ''), operator_tagged=int(bool(t.get('operator'))), height_tagged=int(bool(t.get('height'))), name_tagged=int(bool(t.get('name')))))
lat = np.array([r['latitude'] for r in rows]); lon = np.array([r['longitude'] for r in rows]); x, y = proj(lon, lat)
# ---- places: objects within 25 m of each other (union-find over a grid of 25 m cells; distances in the projection, true to 0.2 per cent between 12.5 S and 18.8 N... measured on the sphere below)
def hav(la1, lo1, la2, lo2):
    p1, p2, dl = math.radians(la1), math.radians(la2), math.radians(lo2 - lo1); return 2 * R_KM * 1000 * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
parent = list(range(len(rows)))
def find(a):
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
CELL = 0.0005                                                          # about 55 m: neighbours within 25 m are in the same or an adjacent cell
grid = {}
for i, (la, lo) in enumerate(zip(lat, lon)): grid.setdefault((int(math.floor(la / CELL)), int(math.floor(lo / CELL))), []).append(i)
for (a, b), members in grid.items():
    for da in (-1, 0, 1):
        for db in (-1, 0, 1):
            for j in grid.get((a + da, b + db), []):
                for i in members:
                    if i < j and hav(lat[i], lon[i], lat[j], lon[j]) <= 25.0:
                        ri, rj = find(i), find(j)
                        if ri != rj: parent[ri] = rj
place = np.array([find(i) for i in range(len(rows))]); n_places = len(set(place.tolist()))
# ---- Natural Earth units (tables only)
G = np.load(IN / 'geometry.npz'); uxy, uoff, ucode = G['unit_xy'].astype(float), G['unit_off'], G['unit_code']
unit = np.array(['other'] * len(rows), dtype='<U5'); pts = np.column_stack([x, y])
for k in range(len(uoff) - 1):
    m = MPath(uxy[uoff[k]:uoff[k + 1]]).contains_points(pts); unit[m & (unit == 'other')] = ucode[k]
for r, u, pl in zip(rows, unit, place): r['unit'] = str(u); r['place'] = int(pl)
# ---- one-degree squares
sq = Counter((int(math.floor(la)), int(math.floor(lo))) for la, lo in zip(lat, lon)); counts = sorted(sq.values(), reverse=True); half = len(rows) / 2; acc = 0; k_half = 0
for c in counts:
    acc += c; k_half += 1
    if acc >= half: break
DATA.mkdir(exist_ok=True)
with open(DATA / 'towers.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=['osm_type', 'osm_id', 'latitude', 'longitude', 'man_made', 'tower_type', 'operator_tagged', 'height_tagged', 'name_tagged', 'unit', 'place'], lineterminator='\n'); w.writeheader()
    for r in rows: w.writerow({**r, 'latitude': f"{r['latitude']:.7f}", 'longitude': f"{r['longitude']:.7f}"})
np.savez_compressed(DATA / 'towers.npz', x=x, y=y, kind=np.array([r['man_made'] for r in rows]), operator=np.array([r['operator_tagged'] for r in rows], bool))
log = {'frame_lon_lat': [W, S, E, N], 'projection': {'name': 'equirectangular, true scale at 3 N', 'radius_km': R_KM, 'lon0': LON0, 'lat0': LAT0}, 'osm_base_times': sorted(set(bases)), 'osm_base_first': min(bases), 'osm_base_last': max(bases),
       'objects_returned': raw, 'distinct_objects': len(objs), 'distinct_objects_in_frame': len(in_frame), 'classes': dict(cls), 'other_kinds': dict(other_types.most_common(15)),
       'drawn': len(rows), 'drawn_by_man_made': dict(Counter(r['man_made'] for r in rows)), 'drawn_by_osm_type': dict(Counter(r['osm_type'] for r in rows)), 'drawn_with_operator': int(sum(r['operator_tagged'] for r in rows)), 'drawn_with_height': int(sum(r['height_tagged'] for r in rows)),
       'drawn_with_name': int(sum(r['name_tagged'] for r in rows)), 'places_25m': n_places, 'objects_sharing_a_place': int(len(rows) - n_places), 'by_unit': dict(Counter(unit.tolist()).most_common()),
       'one_degree_squares': {'with_a_tower': len(sq), 'squares_that_hold_half': k_half, 'most_in_one': counts[0], 'share_in_the_ten_fullest_pct': round(100 * sum(counts[:10]) / len(rows), 2)}}
(DATA / 'towers_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps(log, indent=1))
