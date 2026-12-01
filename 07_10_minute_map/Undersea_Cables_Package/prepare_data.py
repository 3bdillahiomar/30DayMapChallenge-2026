"""Day 7 (10-minute map) | Undersea cables: turn the cable lines, landing points and the land outline into compact arrays and count the systems that pass through a gate.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only; SHA-256 asserted; no network):
  downloads/telegeography/cable-geo.json, landing-point-geo.json, all.json   TeleGeography's Submarine Cable Map data, fetched 2026-11-07. NOT OPEN DATA: non-commercial use only (see NOTICE.txt there)
  downloads/natural_earth/ne_50m_land.geojson                                Natural Earth 1:50 million land (public domain)
Needs only numpy.

Writes to data/: cables.npz (every cable line part, its cable index, the cable ids and names), landing.npz (landing points), land.npz (land polygon rings) and prepare_log.json (counts, and the cable systems
with at least one route point inside each named box: the "gate" at the southern end of the Red Sea and a few other seas, as a sanity check).
"""
import hashlib, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
TG, NE, DATA = ROOT / 'downloads' / 'telegeography', ROOT / 'downloads' / 'natural_earth', ROOT / 'data'
DATA.mkdir(exist_ok=True)
SHAS = {TG / 'cable-geo.json': '6f78d85c8b77f0a2e4f215f6b49aa174440e94fc2a8a4b800027e1f674372d57',
        TG / 'landing-point-geo.json': '2c73906d7d3e47d50ef6a5cfd0f6089e3c17793876281a47a5ad2bc9dfa55af3',
        TG / 'all.json': '0a91ea63059dbe3dfc20684b63dffe22dd2eb6e35cb91c2c6dbe8e70d03414bf',
        NE / 'ne_50m_land.geojson': 'e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b'}
BOXES = {'gate': (42.5, 12.0, 44.0, 13.5),                              # lon_min, lat_min, lon_max, lat_max: the narrow southern end of the Red Sea
         'red_sea': (32.0, 13.0, 44.0, 30.0), 'gulf_of_aden': (43.0, 10.0, 52.0, 15.0), 'mediterranean': (-6.0, 30.0, 36.0, 46.0),
         'english_channel': (-6.0, 48.0, 2.0, 52.0), 'strait_of_malacca': (98.0, 1.0, 104.0, 6.0)}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, want in SHAS.items():
    assert sha(p) == want, f'{p.name} is not the file this package was built from'

cg = json.loads((TG / 'cable-geo.json').read_text(encoding='utf-8'))
lp = json.loads((TG / 'landing-point-geo.json').read_text(encoding='utf-8'))
al = json.loads((TG / 'all.json').read_text(encoding='utf-8'))
names = {c['id']: c['name'] for c in al}
assert len(names) == len(al)
cable_ids = sorted({f['properties']['id'] for f in cg['features']})
assert set(cable_ids) == set(names), 'the geometry and the list must hold the same cables'
cidx = {c: i for i, c in enumerate(cable_ids)}
xy, part_off, part_cable = [], [0], []
for f in cg['features']:
    assert f['geometry']['type'] == 'MultiLineString'
    for part in f['geometry']['coordinates']:
        assert all(abs(a[0] - b[0]) < 180 for a, b in zip(part[:-1], part[1:])), 'a line must not jump across the antimeridian'
        xy += part; part_off.append(len(xy)); part_cable.append(cidx[f['properties']['id']])
xy = np.array(xy, float); part_off = np.array(part_off); part_cable = np.array(part_cable)
np.savez_compressed(DATA / 'cables.npz', xy=xy, part_off=part_off, part_cable=part_cable, cable_ids=np.array(cable_ids), cable_names=np.array([names[c] for c in cable_ids]))
lxy = np.array([f['geometry']['coordinates'] for f in lp['features']], float)
tbd = np.array([bool(f['properties'].get('is_tbd')) for f in lp['features']])
np.savez_compressed(DATA / 'landing.npz', xy=lxy, tbd=tbd, ids=np.array([f['properties']['id'] for f in lp['features']]))
land = json.loads((NE / 'ne_50m_land.geojson').read_text(encoding='utf-8'))
rings = []
for f in land['features']:
    polys = f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']]
    for poly in polys:
        for k, r in enumerate(poly):
            rings.append((np.array(r, float), k > 0))
r_off = np.cumsum([0] + [len(r) for r, _ in rings])
np.savez_compressed(DATA / 'land.npz', xy=np.concatenate([r for r, _ in rings]), off=r_off, is_hole=np.array([h for _, h in rings]))

def systems_in(box):
    lo0, la0, lo1, la1 = box
    inside = (xy[:, 0] >= lo0) & (xy[:, 0] <= lo1) & (xy[:, 1] >= la0) & (xy[:, 1] <= la1)
    part_has = np.add.reduceat(inside.astype(int), part_off[:-1]) > 0
    return sorted(set(part_cable[part_has].tolist()))
box_counts = {k: len(systems_in(b)) for k, b in BOXES.items()}
gate_ids = [cable_ids[i] for i in systems_in(BOXES['gate'])]
lo0, la0, lo1, la1 = BOXES['gate']
log = {'inputs_sha256': {k.name: v for k, v in SHAS.items()}, 'retrieved': '2026-11-07', 'cable_systems': len(cable_ids), 'cable_line_features': len(cg['features']), 'cable_line_parts': len(part_cable),
       'route_vertices': int(len(xy)), 'landing_points': int(len(lxy)), 'landing_points_to_be_determined': int(tbd.sum()),
       'land_polygon_rings': len(rings), 'systems_with_a_route_point_inside_box': box_counts, 'boxes_lon_lat': BOXES,
       'gate_systems': [{'id': i, 'name': names[i]} for i in gate_ids],
       'landing_points_inside_gate_box': int(((lxy[:, 0] >= lo0) & (lxy[:, 0] <= lo1) & (lxy[:, 1] >= la0) & (lxy[:, 1] <= la1)).sum())}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('gate_systems', 'boxes_lon_lat', 'inputs_sha256')}, indent=1)); print('gate systems:', [g['name'] for g in log['gate_systems']])
