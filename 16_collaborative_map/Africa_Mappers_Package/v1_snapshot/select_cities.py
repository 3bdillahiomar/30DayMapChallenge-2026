"""Day 16 (Collaborative map) | Africa's big cities and the people who mapped them: choose the cities and their boxes. No network.   python -I select_cities.py

Inputs (read only, SHA-256 asserted; the files downloaded for Day 12, read by path)
  ../../12_power/East_Africa_Wind_Package/downloads/natural_earth/populated_places_simple/ne_10m_populated_places_simple.zip   Natural Earth 1:10m populated places 5.1.2
  ../../12_power/East_Africa_Wind_Package/downloads/natural_earth/admin_0_countries/ne_10m_admin_0_countries.zip              Natural Earth 1:10m countries 5.1.1 (which units are in Africa)
Tools: ogr2ogr from the GDAL command-line tools, Python standard library.

Rule
  cities   every Natural Earth populated place in an African country unit with pop_max of 1,000,000 or more (pop_max is Natural Earth's own figure, the largest of its population estimates).
  merging  two cities less than 40 km apart would have overlapping boxes and count the same mappers twice, so the smaller one is folded into the larger and listed under it.
  box      40 km by 40 km on the ground, centred on the Natural Earth point (half a side = 20 km north-south and 20 km / cos(latitude) east-west). Natural Earth's points are not always the middle of a city.
Writes data/cities.json (kept cities with their boxes, the merged ones, the rule) and data/select_log.json.
"""
import csv, hashlib, json, math, shutil, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NE = ROOT.parents[1] / '12_power' / 'East_Africa_Wind_Package' / 'downloads' / 'natural_earth'
PLACES = (NE / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip', '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251')
COUNTRIES = (NE / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip', 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6')
MIN_POP, MERGE_KM, HALF_KM = 1_000_000, 40.0, 20.0
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in (PLACES, COUNTRIES):
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
ogr = shutil.which('ogr2ogr', path=env['PATH']); assert ogr, 'ogr2ogr is needed'


def to_csv(src, shp, name, args):
    out = Path(td) / name
    r = subprocess.run([ogr, '-q', '-f', 'CSV', str(out), f'/vsizip/{src}/{shp}', *args], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[:400]
    return list(csv.DictReader(open(out, newline='', encoding='utf-8')))


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


with tempfile.TemporaryDirectory() as td:
    african = {r['ADM0_A3'] for r in to_csv(COUNTRIES[0], 'ne_10m_admin_0_countries.shp', 'c.csv', ['-where', "CONTINENT='Africa'", '-select', 'ADM0_A3'])}
    rows = to_csv(PLACES[0], 'ne_10m_populated_places_simple.shp', 'p.csv', ['-where', f'pop_max >= {MIN_POP}', '-select', 'nameascii,name,adm0name,adm0_a3,pop_max,latitude,longitude,featurecla'])
cands = sorted((r for r in rows if r['adm0_a3'] in african), key=lambda r: -int(float(r['pop_max'])))
kept, merged = [], []
for r in cands:
    pt = (float(r['latitude']), float(r['longitude']))
    near = next((k for k in kept if km(pt, (k['lat'], k['lon'])) < MERGE_KM), None)
    if near:
        near['merged'].append({'name': r['nameascii'], 'pop_max': int(float(r['pop_max'])), 'km_away': round(km(pt, (near['lat'], near['lon'])), 1)}); merged.append((r['nameascii'], near['city']))
        continue
    la, lo = pt
    dlat = HALF_KM / 110.574; dlon = HALF_KM / (111.320 * math.cos(math.radians(la)))
    kept.append({'id': f"c{len(kept) + 1:02d}", 'city': r['nameascii'], 'country': r['adm0name'], 'adm0_a3': r['adm0_a3'], 'pop_max': int(float(r['pop_max'])), 'lat': la, 'lon': lo,
                 'bbox': [round(lo - dlon, 4), round(la - dlat, 4), round(lo + dlon, 4), round(la + dlat, 4)], 'merged': []})
log = {'rule': {'min_pop_max': MIN_POP, 'merge_if_closer_than_km': MERGE_KM, 'box_km': 2 * HALF_KM}, 'african_units_in_natural_earth': len(african), 'places_of_a_million_or_more_in_africa': len(cands), 'cities_kept': len(kept),
       'merged': merged, 'inputs_sha256': {PLACES[0].name: PLACES[1], COUNTRIES[0].name: COUNTRIES[1]}}
(ROOT / 'data' / 'cities.json').write_text(json.dumps({'cities': kept, 'log': log}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
(ROOT / 'data' / 'select_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"{len(cands)} places of a million or more in Africa; {len(kept)} cities after merging neighbours within {MERGE_KM:.0f} km")
print('merged:', merged)
print(', '.join(f"{c['city']} ({c['country']}, {c['pop_max'] / 1e6:.1f} M)" for c in kept))
