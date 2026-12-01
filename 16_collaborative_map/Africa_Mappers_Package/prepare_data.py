"""Day 16 (Collaborative map) | Africa's big cities and the people who mapped them: tidy the downloaded answers into one table. No network.   python -I prepare_data.py

Reads downloads/ohsome/<id>_<city>/{ever,yearly,buildings}.json (made by fetch_counts.py), data/cities.json and downloads/ohsome/metadata.json.
Checks, for every city, that the answers are what was asked for: the time stamps of the ten yearly values are the calendar years 2016 to 2025; every count is a whole number of at least 0; the number
of mappers who ever edited is at least the busiest single year (a mapper active in a year has edited, so a total smaller than one of its parts means the answers do not belong together).
Method for the two flags: the busiest year is the year with most active mappers; a city has a "wave" when its busiest year has at least 50 mappers and at least 2.5 times the median of its other nine years.
Writes data/mappers.csv (one row a city) and data/mappers.json (the same with the checks and what the service says about its data).
"""
import csv, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'downloads' / 'ohsome', ROOT / 'data'
YEARS = list(range(2016, 2026))
cities = json.loads((DATA / 'cities.json').read_text(encoding='utf-8'))['cities']
meta = json.loads((OUT / 'metadata.json').read_text(encoding='utf-8'))
rows = []
for c in cities:
    d = OUT / f"{c['id']}_{c['city'].replace(' ', '_')}"
    got = {q: json.loads((d / f'{q}.json').read_text(encoding='utf-8')) for q in ('ever', 'yearly', 'buildings')}
    ever = got['ever']['response']['result']; yr = got['yearly']['response']['result']; bl = got['buildings']['response']['result']
    assert len(ever) == 1 and ever[0]['fromTimestamp'].startswith('2007-10-08') and ever[0]['toTimestamp'].startswith('2026-01-01'), (c['city'], ever)
    assert len(yr) == 10 and [int(x['fromTimestamp'][:4]) for x in yr] == YEARS and yr[-1]['toTimestamp'].startswith('2026-01-01'), (c['city'], [x['fromTimestamp'] for x in yr])
    assert len(bl) == 1 and bl[0]['timestamp'].startswith('2026-01-01'), (c['city'], bl)
    n_ever, per, n_b = ever[0]['value'], [x['value'] for x in yr], bl[0]['value']
    for v in [n_ever, n_b] + per:
        assert float(v) == int(v) and v >= 0, (c['city'], v)
    n_ever, per, n_b = int(n_ever), [int(v) for v in per], int(n_b)
    assert n_ever >= max(per), f"{c['city']}: {n_ever} mappers ever but {max(per)} in one year"
    pk = max(range(10), key=lambda i: per[i]); others = [per[i] for i in range(10) if i != pk]; med = statistics.median(others)
    rows.append({'id': c['id'], 'city': c['city'], 'country': c['country'], 'adm0_a3': c['adm0_a3'], 'pop_max': c['pop_max'], 'lat': c['lat'], 'lon': c['lon'], 'bbox': c['bbox'], 'merged_in': [m['name'] for m in c['merged']], 'extra': bool(c.get('extra')),
                 'mappers_ever': n_ever, 'mappers_per_year_2016_2025': per, 'buildings_2026': n_b, 'busiest_year': YEARS[pk], 'busiest_year_mappers': per[pk], 'median_of_other_years': med,
                 'wave': bool(per[pk] >= 50 and per[pk] >= 2.5 * med), 'buildings_per_mapper': round(n_b / n_ever) if n_ever else None, 'seconds_for_the_three_queries': round(sum(got[q]['seconds'] for q in got))})
head = ['id', 'city', 'country', 'adm0_a3', 'pop_max', 'lat', 'lon', 'mappers_ever'] + [f'active_{y}' for y in YEARS] + ['busiest_year', 'busiest_year_mappers', 'median_of_other_years', 'wave', 'buildings_2026', 'buildings_per_mapper', 'merged_in', 'extra']
with open(DATA / 'mappers.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(head)
    for r in rows:
        w.writerow([r['id'], r['city'], r['country'], r['adm0_a3'], r['pop_max'], r['lat'], r['lon'], r['mappers_ever']] + r['mappers_per_year_2016_2025'] + [r['busiest_year'], r['busiest_year_mappers'], r['median_of_other_years'], r['wave'], r['buildings_2026'], r['buildings_per_mapper'], '; '.join(r['merged_in']), r['extra']])
resp = meta['response']
(DATA / 'mappers.json').write_text(json.dumps({'cities': rows, 'service': {'fetched': meta['fetched'], 'api_version': resp.get('apiVersion'), 'data_until': resp['extractRegion']['temporalExtent']['toTimestamp'], 'attribution': resp.get('attribution')},
                                              'checks': {'cities': len(rows), 'every_answer_has_the_asked_for_time_stamps_and_whole_counts': True, 'ever_is_at_least_the_busiest_year_in_every_city': True}}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(len(rows), 'cities; data until', resp['extractRegion']['temporalExtent']['toTimestamp'], '; attribution:', resp.get('attribution'))
for r in sorted(rows, key=lambda r: -r['mappers_ever'])[:10]:
    print(f"  {r['city']:14} {r['mappers_ever']:>6,} ever; busiest {r['busiest_year']} with {r['busiest_year_mappers']}; wave {r['wave']}")
print('waves:', [f"{r['city']} {r['busiest_year']}" for r in rows if r['wave']])
