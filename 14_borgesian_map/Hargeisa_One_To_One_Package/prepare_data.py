"""Day 14 (Borgesian map) | Hargeisa down to one to one: the building footprints of Hargeisa, re-centred on one corner of one building so that the same spot can be drawn at seven scales.

Run from anywhere:   python -I prepare_data.py

Input (read only, SHA-256 asserted; made for Day 3 and read by path)
  ../../03_polygons/Hargeisa_Buildings_Package/data/hargeisa_buildings.geojson.gz   190,035 building footprints for Hargeisa from Google Open Buildings (from a shapefile supplied by the project owner),
      polygons in EPSG:32638 (UTM zone 38N, metres), with area_in_me and confidence. The file header says xy_coordinate_resolution 0.1: in this copy every corner is rounded to 10 cm.
Tools: numpy only. No network, no GDAL.

Which spot
  The middle of Hargeisa's buildings is taken as the median easting and median northing of the footprint centres (the mean of each outline's corners). The footprint whose centre is nearest to that
  point is "the building"; its corner nearest to that point is "the corner". Every coordinate is then stored relative to the corner, in metres, so the corner is (0, 0) at every scale.
  UTM grid metres are used as they are: at Hargeisa they differ from distances on the ground by about 0.05% (grid scale factor and height together), far below the 10 cm rounding.

A footprint stored in several parts gives one outline per part, and holes are ignored (the counts are in the log).

Writes data/footprints.npz (outer rings as float32 metres from the corner, ring offsets, the index of the building, areas and confidence) and data/prepare_log.json.
"""
import gzip, hashlib, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parents[1] / '03_polygons' / 'Hargeisa_Buildings_Package' / 'data' / 'hargeisa_buildings.geojson.gz'
SHA = '46df0e487e8481c5d9d5dd95827b2d3467684245d186eb58f38856e1fb2a2359'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SHA, 'the footprint file is not the one this package was built from'
with gzip.open(SRC, 'rt', encoding='utf-8') as fh:
    raw = json.load(fh)
assert raw['crs']['properties']['name'] == 'urn:ogc:def:crs:EPSG::32638' and raw.get('xy_coordinate_resolution') == 0.1, (raw['crs'], raw.get('xy_coordinate_resolution'))
feats = raw['features']
types = sorted({f['geometry']['type'] for f in feats}); assert set(types) <= {'Polygon', 'MultiPolygon'}, types
rings, owner, with_holes, multi = [], [], 0, 0                                                     # one outer ring per polygon part; the last corner repeats the first
for i, f in enumerate(feats):
    parts = [f['geometry']['coordinates']] if f['geometry']['type'] == 'Polygon' else f['geometry']['coordinates']
    multi += len(parts) > 1
    for part in parts:
        with_holes += len(part) > 1
        rings.append(np.asarray(part[0], dtype=np.float64)); owner.append(i)
owner = np.array(owner)
assert all(len(r) >= 4 and (r[0] == r[-1]).all() for r in rings)
cent = np.array([r[:-1].mean(axis=0) for r in rings])
mid = np.median(cent, axis=0)                                                                       # the middle of the buildings
k = int(np.argmin(np.hypot(*(cent - mid).T)))                                                       # the building
ring = rings[k]
j = int(np.argmin(np.hypot(*(ring[:-1] - mid).T)))                                                  # the corner
C = ring[j].copy()
n = len(ring) - 1
a, b = ring[(j - 1) % n] - C, ring[(j + 1) % n] - C                                                 # the two sides that meet at the corner
ang = float(np.degrees(np.arccos(np.clip(np.dot(a, b) / (np.hypot(*a) * np.hypot(*b)), -1, 1))))
off = np.concatenate([[0], np.cumsum([len(r) for r in rings])]).astype(np.int64)
xy = (np.concatenate(rings) - C).astype(np.float32)
assert np.abs(xy.astype(np.float64) - (np.concatenate(rings) - C)).max() < 0.002                   # float32 keeps the 10 cm steps exactly enough (2 mm at the edge of the city)
area = np.array([feats[i]['properties']['area_in_me'] for i in owner], np.float32); conf = np.array([feats[i]['properties']['confidence'] for i in owner], np.float32)
bb = np.array([[r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()] for r in rings]) - np.concatenate([C, C])
def seen(hw, hh):
    return int(((bb[:, 0] < hw) & (bb[:, 2] > -hw) & (bb[:, 1] < hh) & (bb[:, 3] > -hh)).sum())
S_IN, STRIP_W_IN, STRIP_H_IN = 3.5, 11.1, 2.3                                                       # panel sizes on the page, as in make_map.py
panels = {f'1:{sc:,}': {'ground_width_m': round(S_IN * 0.0254 * sc, 4), 'footprints_touching_the_panel': seen(S_IN * 0.0254 * sc / 2, S_IN * 0.0254 * sc / 2)} for sc in (1000000, 100000, 10000, 1000, 100, 10)}
panels['1:1'] = {'ground_width_m': round(STRIP_W_IN * 0.0254, 4), 'ground_height_m': round(STRIP_H_IN * 0.0254, 4), 'footprints_touching_the_panel': seen(STRIP_W_IN * 0.0254 / 2, STRIP_H_IN * 0.0254 / 2)}
log = {'input_sha256': {SRC.name: SHA}, 'crs': 'EPSG:32638 (UTM zone 38N, metres)', 'xy_coordinate_resolution_m': 0.1, 'footprints': len(feats), 'outlines': len(rings), 'footprints_in_several_parts': int(multi), 'parts_with_holes_outer_ring_only': int(with_holes),
       'middle_of_buildings_utm': [round(float(v), 1) for v in mid], 'building': {'outline_index': k, 'feature_index': int(owner[k]), 'parts_of_this_feature': int((owner == owner[k]).sum()), 'plus_code': feats[int(owner[k])]['properties']['full_plus_'], 'area_m2': round(float(area[k]), 1), 'confidence': round(float(conf[k]), 4),
                                                                             'corners': n, 'centre_to_middle_m': round(float(np.hypot(*(cent[k] - mid))), 2), 'outline_from_the_corner_m': [[round(float(v), 1) for v in p] for p in (ring - C)]},
       'corner': {'utm_e_n': [round(float(v), 1) for v in C], 'corner_number': j, 'angle_between_its_two_sides_deg': round(ang, 1), 'side_lengths_m': [round(float(np.hypot(*a)), 1), round(float(np.hypot(*b)), 1)]},
       'extent_from_the_corner_m': {'west': round(float(xy[:, 0].min()), 1), 'east': round(float(xy[:, 0].max()), 1), 'south': round(float(xy[:, 1].min()), 1), 'north': round(float(xy[:, 1].max()), 1)},
       'panels': panels}
np.savez_compressed(DATA / 'footprints.npz', xy=xy, off=off, building=np.array([k]), corner=np.array([j]), area=area, conf=conf, bbox=bb.astype(np.float32))
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
