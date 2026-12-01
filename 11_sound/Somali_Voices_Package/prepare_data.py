"""Day 11 (Senses: Sound), third map | Where Somali voices were born: singers, musicians, composers, reciters and poets with a recorded birthplace, from Wikidata, over the OSM coastline.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted):
  downloads/wikidata/wikidata_musicians_raw.csv   the answer of query.rq (same folder) from query.wikidata.org on 2026-11-11: people with Somali or Somaliland citizenship (P27 = Q1045 or Q34754) and an
                                                  occupation (P106) that is a kind of musician (Q639669), singer (Q177220), composer (Q36834), singer-songwriter (Q488205), conductor (Q158852),
                                                  poet (Q49757) or rapper (Q2252262), who have a place of birth (P19) with coordinates (P625). One row per person, occupation and birthplace type.
  ../../10_prompting_only/Water_Distance_Package/downloads/geofabrik_somalia/somalia-261109.osm.pbf   Geofabrik extract of Somalia (OpenStreetMap, ODbL); only the coastline is used, no borders
Tools: ogr2ogr and gdaltransform from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Decisions (made by hand, listed so they can be challenged)
  mapped      a birthplace is mapped when it is a town or village in Somali territory: Mogadishu, Hargeisa, Barawa, Berbera, Kismayo, Burao, Buuhoodle, Zeila, Dinsoor, Baidoa, Beledweyne, Jarahorato, Dusmareb,
              Garowe, El Hur.
  not mapped  'Somalia' (country dot), 'Somaliland', 'Puntland', 'Mudug', 'Sahil' (a country, states and regions: no real birthplace), 'Gobalka Gabiley' (a region whose Wikidata point is not the town),
              'Bannaanka Dabagorayaale' (a plain), and birthplaces abroad (Djibouti, Nairobi, London, Rome, Verona, Abu Dhabi). A person with no English label (the item shows only its Q number) is not named and not mapped.
  classes     'sound' = at least one occupation of singer, musician, composer, singer-songwriter, rapper, record producer, songwriter or qari (Quran reciter); 'poet' = every other mapped person (all poets).
  projection  Lambert azimuthal equal-area centred on 6 N, 47 E (+proj=laea +lat_0=6 +lon_0=47 +datum=WGS84), in metres.

Writes data/people.json (the mapped places with their people, and the counts of everyone not mapped) and data/coast.npz (the coastline lines, NaN-separated) and data/prepare_log.json.
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
RAW = ROOT / 'downloads' / 'wikidata' / 'wikidata_musicians_raw.csv'
RAW_SHA = '46427ece0dc740de4b08665d70a7334466eba14e78da5a84f7e5d67b9205bf3b'
QUERY = ROOT / 'downloads' / 'wikidata' / 'query.rq'
QUERY_SHA = '8ea9e7efc264a2731c2edf258286580c144808b90121ff9a333aec0e2711fa61'
PBF = PROJECT / '10_prompting_only' / 'Water_Distance_Package' / 'downloads' / 'geofabrik_somalia' / 'somalia-261109.osm.pbf'
PBF_SHA = 'e95a125a7b7f207ba41524a6722b89d5c783e738ac13866cb244c1c8a8ad0142'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
PROJ = '+proj=laea +lat_0=6 +lon_0=47 +datum=WGS84 +units=m'
MAPPED = ['Mogadishu', 'Hargeisa', 'Barawa', 'Berbera', 'Kismayo', 'Burao', 'Buuhoodle', 'Zeila', 'Dinsoor', 'Baidoa', 'Beledweyne', 'Jarahorato', 'Dusmareb', 'Garowe', 'El Hur']
NOT_PLACES = {'Somalia': 'country only', 'Somaliland': 'state only', 'Puntland': 'state only', 'Mudug': 'region only', 'Sahil': 'region only',
              'Gobalka Gabiley': 'region, point is not the town', 'Bannaanka Dabagorayaale': 'a plain'}
ABROAD = {'Djibouti', 'Nairobi', 'London', 'Rome', 'Verona', 'Abu Dhabi'}
SOUND = {'singer', 'musician', 'composer', 'singer-songwriter', 'rapper', 'record producer', 'songwriter', 'qāriʾ'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
env = {'GDAL_PAM_ENABLED': 'NO', 'OGR_INTERLEAVED_READING': 'YES', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
assert sha(RAW) == RAW_SHA and sha(QUERY) == QUERY_SHA, 'the Wikidata files are not the ones this package was built from'
assert sha(PBF) == PBF_SHA, 'the OSM extract is not the file this package was built from'


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def project(lonlat):
    """lon/lat (degrees) -> x, y metres in PROJ, by gdaltransform."""
    inp = '\n'.join(f'{lo} {la}' for lo, la in lonlat) + '\n'
    r = subprocess.run([tool('gdaltransform'), '-s_srs', '+proj=longlat +datum=WGS84', '-t_srs', PROJ], input=inp, capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[:300]
    out = np.array([[float(v) for v in line.split()[:2]] for line in r.stdout.strip().splitlines()])
    assert len(out) == len(lonlat)
    return out


# ---------------------------------------------------------------- people
rows = list(csv.DictReader(open(RAW, encoding='utf-8')))
person = {}
for r in rows:
    d = person.setdefault(r['p'], {'name': r['pLabel'], 'occ': set(), 'place': r['placeLabel'], 'loc': r['loc']})
    d['occ'].add(r['occLabel'])
    assert (d['place'], d['loc']) == (r['placeLabel'], r['loc']), 'a person with two birthplaces'
n_people = len(person)
mapped, skipped = defaultdict(list), defaultdict(list)
unnamed = 0
for q, d in person.items():
    if re.fullmatch(r'Q\d+', d['name']):
        unnamed += 1; continue
    if d['place'] in MAPPED:
        mapped[d['place']].append({'name': d['name'], 'class': 'sound' if d['occ'] & SOUND else 'poet', 'occupations': sorted(d['occ'])})
    elif d['place'] in NOT_PLACES:
        skipped[d['place'] + ' (' + NOT_PLACES[d['place']] + ')'].append(d['name'])
    else:
        assert d['place'] in ABROAD, f"unclassified birthplace: {d['place']}"
        skipped['abroad: ' + d['place']].append(d['name'])
loc = {}
for d in person.values():
    m = re.fullmatch(r'Point\(([-\d.]+) ([-\d.]+)\)', d['loc']); assert m, d['loc']
    loc[d['place']] = (float(m.group(1)), float(m.group(2)))
places = []
xy = project([loc[p] for p in MAPPED])
for p, (x, y) in zip(MAPPED, xy):
    people = sorted(mapped[p], key=lambda t: (t['class'], t['name']))
    places.append({'place': p, 'lon': loc[p][0], 'lat': loc[p][1], 'x_m': round(float(x), 1), 'y_m': round(float(y), 1), 'people': people})
n_mapped = sum(len(p['people']) for p in places)
assert n_mapped + unnamed + sum(len(v) for v in skipped.values()) == n_people
sea_labels = {'GULF OF ADEN': (48.0, 12.6), 'INDIAN OCEAN': (51.5, 3.0)}                                 # typed by hand, positions chosen by eye
lab = project(list(sea_labels.values()))
out = {'places': places, 'not_mapped': {k: len(v) for k, v in sorted(skipped.items())}, 'unnamed_on_wikidata': unnamed, 'people_with_birthplace': n_people, 'people_mapped': n_mapped,
       'classes': {c: sum(1 for p in places for t in p['people'] if t['class'] == c) for c in ('sound', 'poet')},
       'sea_labels': {k: [round(float(a), 1), round(float(b), 1)] for k, (a, b) in zip(sea_labels, lab)}}
(DATA / 'people.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')

# ---------------------------------------------------------------- coastline
with tempfile.TemporaryDirectory() as td:
    r = subprocess.run([tool('ogr2ogr'), '-f', 'CSV', str(Path(td) / 'coast.csv'), str(PBF), 'lines', '-where', "other_tags LIKE '%\"natural\"=>\"coastline\"%'", '-lco', 'GEOMETRY=AS_WKT', '-t_srs', PROJ],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[:400]
    csv.field_size_limit(10 ** 9)
    parts = []
    for row in list(csv.reader(open(Path(td) / 'coast.csv', encoding='utf-8')))[1:]:
        for part in re.findall(r'\(([^()]*)\)', row[0]):
            parts.append(np.array([[float(v) for v in p.split()[:2]] for p in part.split(',')]))
            parts.append(np.full((1, 2), np.nan))
coast = np.vstack(parts)
np.savez_compressed(DATA / 'coast.npz', coast=coast)
log = {'inputs_sha256': {'wikidata_musicians_raw.csv': RAW_SHA, 'query.rq': QUERY_SHA, 'somalia-261109.osm.pbf': PBF_SHA}, 'projection': PROJ,
       'rows_in_csv': len(rows), 'people_with_birthplace': n_people, 'people_mapped': n_mapped, 'unnamed_on_wikidata': unnamed, 'not_mapped_by_reason': out['not_mapped'],
       'classes': out['classes'], 'mapped_by_place': {p['place']: len(p['people']) for p in places}, 'coast_ways': int(np.isnan(coast[:, 0]).sum()), 'coast_vertices': int((~np.isnan(coast[:, 0])).sum()),
       'coast_extent_m': [float(np.nanmin(coast[:, 0])), float(np.nanmax(coast[:, 0])), float(np.nanmin(coast[:, 1])), float(np.nanmax(coast[:, 1]))]}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('people_with_birthplace', 'people_mapped', 'unnamed_on_wikidata', 'not_mapped_by_reason', 'classes', 'mapped_by_place', 'coast_ways', 'coast_vertices')}, indent=1))
