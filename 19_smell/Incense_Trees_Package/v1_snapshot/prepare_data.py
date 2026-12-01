"""Day 19 (Smell) | Where frankincense and myrrh trees have been recorded: tidy the downloaded records into tables. No network.   python -I prepare_data.py

Reads downloads/gbif/<Genus>/page_*.json, downloads/gbif/datasets/*.json and downloads/gbif/fetch_log.json (made by fetch_gbif.py).
Checks, for every record, that it is what was asked for: the genus is the one fetched, the key is unique, the coordinates are numbers inside the box 28 to 62 E, 5 S to 24 N, the status is a presence, the
basis is not a fossil, the licence is one of the three that occur, and the number of records is the number GBIF reported for the same question before and after the paging.
Rule for the map: every record stays (nothing is dropped); a "place" is a distinct position (latitude and longitude rounded to 0.0001 degrees, about 11 m) of one genus. Many records share a position
(duplicate herbarium sheets, trees in one survey plot), so the map draws places and the legend counts both.
Writes
  data/records.csv        one row a record: gbif_id, genus, species (blank when only the genus is known), taxon_rank, latitude, longitude, uncertainty_m (blank when not stated), year (blank when none), basis, country,
                          dataset_key, record_licence, institution_code. No collector or identifier names are kept.
  data/datasets.csv       one row a dataset: key, title, doi, dataset licence, records of each genus. The credits.
  data/records_log.json   counts by genus, country, kind of record, decade, licence, stated uncertainty, and the numbers of places.
"""
import csv, collections, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D, DATA = ROOT / 'downloads' / 'gbif', ROOT / 'data'
BOX = (28.0, 62.0, -5.0, 24.0)                                                  # lon min, lon max, lat min, lat max
LIC = {'http://creativecommons.org/licenses/by/4.0/legalcode': 'CC BY 4.0', 'http://creativecommons.org/publicdomain/zero/1.0/legalcode': 'CC0 1.0', 'http://creativecommons.org/licenses/by-nc/4.0/legalcode': 'CC BY-NC 4.0'}
GENERA = {'Boswellia': 3190439, 'Commiphora': 2972896}
log0 = json.loads((D / 'fetch_log.json').read_text(encoding='utf-8'))
datasets = {f.stem: json.loads(f.read_text(encoding='utf-8'))['response'] for f in sorted((D / 'datasets').glob('*.json'))}
rows, seen = [], set()
for g, gk in GENERA.items():
    got = [r for f in sorted((D / g).glob('page_*.json')) for r in json.loads(f.read_text(encoding='utf-8'))['response']['results']]
    assert len(got) == log0['count_after'][g] == log0['count_before'][g], (g, len(got), log0['count_after'][g])
    for r in got:
        assert r['genusKey'] == gk and r['genus'] == g, (r['key'], r.get('genus'))
        assert r['key'] not in seen, f"duplicate key {r['key']}"; seen.add(r['key'])
        la, lo = r['decimalLatitude'], r['decimalLongitude']
        assert isinstance(la, float) and isinstance(lo, float) and BOX[0] <= lo <= BOX[1] and BOX[2] <= la <= BOX[3], (r['key'], la, lo)
        assert r['occurrenceStatus'] in ('PRESENT', 'DETECTED'), (r['key'], r['occurrenceStatus'])
        assert r['basisOfRecord'] != 'FOSSIL_SPECIMEN' and r['license'] in LIC and r['datasetKey'] in datasets, (r['key'], r['basisOfRecord'], r['license'])
        u = r.get('coordinateUncertaintyInMeters')
        rows.append({'gbif_id': r['key'], 'genus': g, 'species': r.get('species', ''), 'taxon_rank': r.get('taxonRank', ''), 'latitude': la, 'longitude': lo, 'uncertainty_m': '' if u is None else round(u, 1),
                     'year': r.get('year', ''), 'basis': r['basisOfRecord'], 'country': r.get('countryCode', ''), 'dataset_key': r['datasetKey'], 'record_licence': LIC[r['license']], 'institution_code': r.get('institutionCode', '')})
head = list(rows[0])
with open(DATA / 'records.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, head); w.writeheader(); w.writerows(rows)
per_ds = collections.defaultdict(lambda: collections.Counter())
for r in rows: per_ds[r['dataset_key']][r['genus']] += 1
with open(DATA / 'datasets.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['dataset_key', 'title', 'doi', 'dataset_licence', 'records_Boswellia', 'records_Commiphora', 'records_total'])
    for k, c in sorted(per_ds.items(), key=lambda kv: -sum(kv[1].values())):
        d = datasets[k]; w.writerow([k, d['title'], d.get('doi', ''), LIC.get(d.get('license'), d.get('license')), c['Boswellia'], c['Commiphora'], sum(c.values())])
C = collections.Counter
place = lambda r: (r['genus'], round(r['latitude'], 4), round(r['longitude'], 4))
places = {p for p in map(place, rows)}
dec = lambda g: dict(sorted(C(int(r['year']) // 10 * 10 for r in rows if r['genus'] == g and r['year'] != '').items()))
blurred = [r for r in rows if r['uncertainty_m'] != '' and 25000 <= r['uncertainty_m'] < 50000]
log = {'fetched': log0['finished'], 'filters': log0['filters'], 'records': len(rows), 'datasets': len(per_ds), 'dataset_licences': dict(C(LIC.get(d.get('license')) for k, d in datasets.items() if k in per_ds)),
       'datasets_with_a_doi': sum(bool(datasets[k].get('doi')) for k in per_ds),
       'by_genus': {g: {'records': sum(r['genus'] == g for r in rows), 'places': sum(1 for p in places if p[0] == g), 'only_genus_known': sum(r['genus'] == g and r['species'] == '' for r in rows),
                        'by_country': dict(C(r['country'] for r in rows if r['genus'] == g).most_common()), 'by_basis': dict(C(r['basis'] for r in rows if r['genus'] == g)),
                        'by_record_licence': dict(C(r['record_licence'] for r in rows if r['genus'] == g)), 'no_year': sum(r['genus'] == g and r['year'] == '' for r in rows), 'by_decade': dec(g),
                        'year_range': [min(int(r['year']) for r in rows if r['genus'] == g and r['year'] != ''), max(int(r['year']) for r in rows if r['genus'] == g and r['year'] != '')],
                        'species_top': dict(C(r['species'] for r in rows if r['genus'] == g and r['species']).most_common(8))} for g in GENERA},
       'places_in_all': len(places), 'uncertainty': {'stated': sum(r['uncertainty_m'] != '' for r in rows), 'not_stated': sum(r['uncertainty_m'] == '' for r in rows), 'blurred_25_to_50_km': len(blurred),
                                                    'blurred_by_dataset': dict(C(datasets[r['dataset_key']]['title'] for r in blurred)), 'blurred_by_genus': dict(C(r['genus'] for r in blurred)),
                                                    'stated_over_50_km': sum(r['uncertainty_m'] != '' and r['uncertainty_m'] >= 50000 for r in rows)}}
(DATA / 'records_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k != 'by_genus'}, indent=1))
for g, v in log['by_genus'].items(): print(g, {k: v[k] for k in ('records', 'places', 'only_genus_known', 'year_range', 'no_year')}, list(v['by_country'].items())[:6])
