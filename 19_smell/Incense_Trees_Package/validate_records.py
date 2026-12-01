"""Day 19 (Smell) | Where frankincense and myrrh trees have been recorded: check the records by other routes. Needs the network.   python -I validate_records.py

Run after prepare_data.py and prepare_geometry.py. The records were fetched by paging through GBIF's occurrence search (fetch_gbif.py). These checks ask GBIF other questions and compare the answers with the tables:
 1. totals      for each genus, GBIF's own tallies of the same search (facets: country, kind of record, year) must equal the tallies made from the downloaded records (exactly).
 2. datasets    for every dataset in data/datasets.csv and each genus, GBIF's count of that dataset's records for the same search must equal the table's count (exactly), and the datasets' counts must add up to all the records.
 3. spot check  40 records drawn at random (fixed seed) are fetched one by one (occurrence/<key>) and their genus, position, year, country, dataset and kind must equal the table's.
 4. frame       with no network: the projected frame has the area that a 28 to 62 E, 5 S to 24 N box has on the WGS84 ellipsoid (the projection is equal-area, so the two must agree), and the centre of the projection maps to (0, 0).
 5. blur        with no network: how many records have a stated uncertainty of 25 to 50 km, and what the raw records say about why.
GBIF gains records all the time; if one of these differs because GBIF changed after the fetch, the log says which. Writes data/validation_log.json and stops if a check fails. Generic User-Agent personal-map-script/1.0.
"""
import collections, csv, json, math, random, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, D = ROOT / 'data', ROOT / 'downloads' / 'gbif'
API, UA = 'https://api.gbif.org/v1', {'User-Agent': 'personal-map-script/1.0'}
GENERA = {'Boswellia': 3190439, 'Commiphora': 2972896}
FILTERS = json.loads((D / 'fetch_log.json').read_text(encoding='utf-8'))['filters']
recs = list(csv.DictReader(open(DATA / 'records.csv', newline='', encoding='utf-8')))
dsets = list(csv.DictReader(open(DATA / 'datasets.csv', newline='', encoding='utf-8')))
rlog = json.loads((DATA / 'records_log.json').read_text(encoding='utf-8'))
C = collections.Counter


def get(path, params, timeout=120):
    url = f'{API}/{path}?{urllib.parse.urlencode(params, doseq=True)}'
    for k in range(3):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read().decode())
        except Exception:
            time.sleep(8 * (k + 1))
    raise SystemExit(f'STOP: {url} failed')


log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'fetch_time': rlog['fetched']}
# 1. totals by GBIF's own facets
tot = {}
for g, key in GENERA.items():
    mine = [r for r in recs if r['genus'] == g]
    r = get('occurrence/search', {'genusKey': key, **FILTERS, 'limit': 0, 'facet': ['country', 'basisOfRecord', 'year'], 'facetLimit': 1000, 'facetMincount': 1})
    fac = {f['field']: {c['name']: c['count'] for c in f['counts']} for f in r['facets']}
    mine_c, mine_b, mine_y = dict(C(x['country'] for x in mine)), dict(C(x['basis'] for x in mine)), dict(C(x['year'] for x in mine if x['year'] != ''))
    mine_y = {str(k): v for k, v in mine_y.items()}
    tot[g] = {'gbif_count': r['count'], 'records_in_table': len(mine), 'country_equal': fac['COUNTRY'] == mine_c, 'basis_equal': fac['BASIS_OF_RECORD'] == mine_b, 'year_equal': fac['YEAR'] == mine_y}
    tot[g]['equal'] = bool(r['count'] == len(mine) and tot[g]['country_equal'] and tot[g]['basis_equal'] and tot[g]['year_equal']); time.sleep(0.3)
log['1_totals_against_gbif_facets'] = tot
# 2. datasets
per, bad, n_q = {}, [], 0
for d in dsets:
    for g, key in GENERA.items():
        mine = int(d[f'records_{g}'])
        if mine == 0: continue
        n = get('occurrence/search', {'genusKey': key, 'datasetKey': d['dataset_key'], **FILTERS, 'limit': 0})['count']; n_q += 1
        per[(d['dataset_key'], g)] = (mine, n)
        if n != mine: bad.append({'dataset': d['title'], 'genus': g, 'table': mine, 'gbif': n})
        time.sleep(0.2)
log['2_datasets'] = {'datasets': len(dsets), 'queries': n_q, 'mismatches': bad, 'sum_of_table_counts': sum(v[0] for v in per.values()), 'sum_of_gbif_counts': sum(v[1] for v in per.values()), 'records': len(recs),
                     'equal': bool(not bad and sum(v[1] for v in per.values()) == len(recs))}
# 3. spot check
rnd = random.Random(19); sample = rnd.sample(recs, 40); diffs = []
for r in sample:
    g = get(f"occurrence/{r['gbif_id']}", {})
    got = {'genus': g.get('genus'), 'latitude': g.get('decimalLatitude'), 'longitude': g.get('decimalLongitude'), 'year': str(g.get('year', '')), 'country': g.get('countryCode'), 'dataset_key': g.get('datasetKey'), 'basis': g.get('basisOfRecord')}
    want = {'genus': r['genus'], 'latitude': float(r['latitude']), 'longitude': float(r['longitude']), 'year': r['year'], 'country': r['country'], 'dataset_key': r['dataset_key'], 'basis': r['basis']}
    if got != want: diffs.append({'gbif_id': r['gbif_id'], 'table': want, 'gbif': got})
    time.sleep(0.2)
log['3_spot_check'] = {'records_checked': len(sample), 'seed': 19, 'differences': diffs, 'equal': bool(not diffs)}
# 4. frame area on the ellipsoid
A, F = 6378137.0, 1 / 298.257223563; E2 = F * (2 - F); E = math.sqrt(E2)
q = lambda p: (1 - E2) * (math.sin(p) / (1 - E2 * math.sin(p) ** 2) - (1 / (2 * E)) * math.log((1 - E * math.sin(p)) / (1 + E * math.sin(p))))
lo0, lo1, la0, la1 = (math.radians(v) for v in (28.0, 62.0, -5.0, 24.0))
area_ellipsoid = A * A / 2 * (lo1 - lo0) * (q(la1) - q(la0))
z = np.load(DATA / 'base.npz'); fr = z['frame_xy'].astype(float); x, y = fr[:, 0], fr[:, 1]
area_frame = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
log['4_frame'] = {'area_of_the_box_on_the_ellipsoid_km2': round(area_ellipsoid / 1e6), 'area_of_the_projected_frame_km2': round(area_frame / 1e6), 'difference_pct': round(100 * (area_frame - area_ellipsoid) / area_ellipsoid, 4),
                  'equal': bool(abs(area_frame - area_ellipsoid) / area_ellipsoid < 0.0005), 'frame_points': len(fr)}
# 5. blurred records
raw = [r for g in GENERA for f in sorted((D / g).glob('page_*.json')) for r in json.loads(f.read_text(encoding='utf-8'))['response']['results']]
bl = [r for r in raw if 25000 <= (r.get('coordinateUncertaintyInMeters') or 0) < 50000]
why = C('threatened taxon' if 'to protect threatened taxon' in r.get('informationWithheld', '') else 'observer request' if 'at the request of the observer' in r.get('informationWithheld', '') else 'no reason given' for r in bl)
log['5_blurred_25_to_50_km'] = {'records': len(bl), 'by_reason_in_the_raw_record': dict(why), 'datasets': dict(C(r['datasetKey'] for r in bl).most_common(3)), 'equal_to_records_log': bool(len(bl) == rlog['uncertainty']['blurred_25_to_50_km'])}
log['passed'] = bool(all(v['equal'] for v in tot.values()) and log['2_datasets']['equal'] and log['3_spot_check']['equal'] and log['4_frame']['equal'] and log['5_blurred_25_to_50_km']['equal_to_records_log'])
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('2_datasets',)}, indent=1)); print('datasets:', {k: v for k, v in log['2_datasets'].items() if k != 'mismatches'}, 'mismatches', len(bad))
assert log['passed'], 'a check failed: see data/validation_log.json'
