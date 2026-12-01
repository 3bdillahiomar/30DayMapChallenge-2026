"""Day 20 (Hexagons) | Earthquakes in the Horn of Africa and Arabia, 1973 to 2025: tidy the downloaded catalogue. No network.   python -I prepare_data.py

Reads downloads/usgs/events_*.csv and events_*.json (made by fetch_usgs.py).
Checks, for every event, that it is what was asked for: type earthquake, magnitude at least 4.5, a time from 1973-01-01 up to 2026-01-01, a position inside the box 25 to 65 E, 8 S to 27 N, a unique id; and,
for every window, that the number of rows equals the service's own count for it.
Nothing is dropped. Writes
  data/events.csv         one row an event: id, time (UTC), latitude, longitude, depth_km, mag, magType, status, place (the service's own text), net
  data/events_log.json    counts by window, year, decade, magnitude band, magnitude type, depth band and review status; the ten largest events; the first and last times.
"""
import collections, csv, json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D, DATA = ROOT / 'downloads' / 'usgs', ROOT / 'data'
BOX = (25.0, 65.0, -8.0, 27.0)                                                            # lon min, lon max, lat min, lat max
T0, T1 = '1973-01-01T00:00:00', '2026-01-01T00:00:00'
rows, seen = [], set(); per_window = {}
fetch = json.loads((D / 'fetch_log.json').read_text(encoding='utf-8'))
for w in fetch['windows']:
    a, b = w['from'][:4], w['to'][:4]
    got = list(csv.DictReader(open(D / f'events_{a}_{b}.csv', newline='', encoding='utf-8')))
    assert len(got) == w['events'] == w['count_before'] == w['count_after'], (a, b, len(got), w)
    per_window[f'{a}-{b}'] = len(got)
    for r in got:
        assert r['type'] == 'earthquake' and r['id'] not in seen, (r['id'], r['type']); seen.add(r['id'])
        la, lo, mg = float(r['latitude']), float(r['longitude']), float(r['mag'])
        assert mg >= 4.5 and BOX[0] <= lo <= BOX[1] and BOX[2] <= la <= BOX[3], (r['id'], mg, la, lo)
        assert T0 <= r['time'][:19] < T1 and w['from'] <= r['time'][:10] < w['to'], (r['id'], r['time'], w)
        rows.append({'id': r['id'], 'time': r['time'], 'latitude': la, 'longitude': lo, 'depth_km': r['depth'], 'mag': mg, 'magType': r['magType'], 'status': r['status'], 'place': r['place'], 'net': r['net']})
rows.sort(key=lambda r: (r['time'], r['id']))
assert len(rows) == fetch['events'] == 3152 or len(rows) == fetch['events'], (len(rows), fetch['events'])
with open(DATA / 'events.csv', 'w', newline='', encoding='utf-8') as fh:
    w_ = csv.DictWriter(fh, list(rows[0])); w_.writeheader(); w_.writerows(rows)
C = collections.Counter
year = lambda r: int(r['time'][:4])
band = lambda m: '4.5-4.9' if m < 5 else '5.0-5.4' if m < 5.5 else '5.5-5.9' if m < 6 else '6.0-6.4' if m < 6.5 else '6.5+'
dep = lambda s: 'not stated' if s == '' else '0-10 km' if float(s) <= 10 else '10-35 km' if float(s) <= 35 else '35-70 km' if float(s) <= 70 else 'deeper than 70 km'
big = sorted(rows, key=lambda r: -r['mag'])[:10]
log = {'fetched_first': fetch['first_window_fetched'], 'fetched_last': fetch['last_window_fetched'], 'service_version': fetch['service_version'], 'events': len(rows), 'per_window': per_window,
       'by_year': dict(sorted(C(year(r) for r in rows).items())), 'by_decade': dict(sorted(C(year(r) // 10 * 10 for r in rows).items())), 'by_magnitude_band': dict(sorted(C(band(r['mag']) for r in rows).items())),
       'by_magnitude_type': dict(C(r['magType'] for r in rows).most_common()), 'by_depth': dict(C(dep(r['depth_km']) for r in rows).most_common()), 'by_status': dict(C(r['status'] for r in rows)),
       'by_network_top': dict(C(r['net'] for r in rows).most_common(5)), 'first_event': rows[0]['time'], 'last_event': rows[-1]['time'],
       'largest_ten': [{k: r[k] for k in ('time', 'mag', 'magType', 'depth_km', 'latitude', 'longitude', 'place', 'id')} for r in big]}
(DATA / 'events_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k not in ('largest_ten', 'by_year')}, indent=1)); print('by year (first 5, last 5):', list(log['by_year'].items())[:5], list(log['by_year'].items())[-5:])
