"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A strip of ships: check the series, the calendar and the small map by other routes. Needs the network (the PortWatch service).   python -I validate_strip.py

Run after prepare_strip.py. Each check uses a method that prepare_strip.py does not use, or other input.
 1. again       the whole series is asked for again from the service: the same rows (date and every count), or the differences are listed (the service is revised from time to time and updated on Tuesdays); at least 99.9 per cent of the days are equal.
 2. server      the service itself computes the count of rows, the mean, least and most of n_total for each year (outStatistics): the same as the numbers computed here from the file (mean within 1e-9).
 3. definition  the service counts the rows where n_total differs from the sum of the five types: none; the first and the last date that the service holds are the first and last date of the file; the number of rows is the number of days from the first to the last.
 4. description the description of the data is asked for again: whether it is the same file (SHA-256) is reported, and the file on disk and the one now on the service both say what the README quotes: a transit is "when a ship transits through the chokepoint boundary", a ship is not counted again within 48 hours, n_total is the sum of the five types.
 5. calendar    300 random days: the square of the calendar (row = year, column = the day of the year in a leap year's calendar, found here with strftime and a correction for years that are not leap years) holds that day's n_total; the number of empty squares is 8 x 366 minus the days
                (the days after the last day, and 29 February in the years that are not leap years).
 6. point       the chokepoint's row is asked for again from the service: the same point; the point lies in the sea (ray casting in Natural Earth's land, not matplotlib; two points of the sea and three of the land are tested as controls) and is inside the small map's box.
 7. statistics  the yearly and monthly means are computed again with SQLite from data/daily.csv (another tool) and equal the log's; the three days that PortWatch names as blackouts of its source are the values the log gives.
Writes data/validation_log.json; stops if a check fails.
"""
import csv, datetime, hashlib, html, json, math, re, sqlite3, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
UA = {'User-Agent': 'personal-map-script/1.0'}
BASE = 'https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query'
L = json.loads((DATA / 'strip_log.json').read_text(encoding='utf-8'))
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}


def get(url, tries=5, binary=False):
    wait = 4; err = ''
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: b = r.read(); return b if binary else json.loads(b)
        except Exception as e:
            err = f'{type(e).__name__} {getattr(e, "code", "")}'; time.sleep(wait); wait *= 2
    raise SystemExit('could not read ' + url + ' ' + err)


def q(**kw): return BASE + '?' + urllib.parse.urlencode({'f': 'json', **kw})


WHERE = "portid='chokepoint4'"
mine = {r['attributes']['date'][:10]: r['attributes'] for r in json.loads((DL / 'portwatch_daily_chokepoints' / 'rows.json').read_text(encoding='utf-8'))['features']}
TYPES = ('n_container', 'n_dry_bulk', 'n_general_cargo', 'n_roro', 'n_tanker')

# 1. again
now = {r['attributes']['date'][:10]: r['attributes'] for r in get(q(where=WHERE, outFields='*', orderByFields='date ASC', resultRecordCount=10000))['features']}
both = set(mine) & set(now); changed = sorted(d for d in both if any(mine[d][k] != now[d][k] for k in ('n_total', 'n_cargo', *TYPES)))
log['1_again'] = {'done': True, 'rows_in_the_file': len(mine), 'rows_now': len(now), 'days_only_in_the_file': sorted(set(mine) - set(now))[:5], 'days_only_now': sorted(set(now) - set(mine))[:10], 'days_with_other_counts_now': changed[:20], 'number_of_days_with_other_counts': len(changed), 'equal': bool(len(changed) <= 0.001 * len(mine) and not (set(mine) - set(now)))}

# 2. the service's own statistics
stats = [{'statisticType': t, 'onStatisticField': 'n_total', 'outStatisticFieldName': t + '_n'} for t in ('count', 'avg', 'min', 'max')]
srv = get(q(where=WHERE, groupByFieldsForStatistics='year', outStatistics=json.dumps(stats), orderByFields='year'))['features']
srv = {int(r['attributes']['year']): r['attributes'] for r in srv}; diffs = []
for y, v in L['by_year'].items():
    s = srv[int(y)]; diffs.append(abs(s['avg_n'] - v['mean']) + abs(s['count_n'] - v['days']) + abs(s['min_n'] - v['min']) + abs(s['max_n'] - v['max']))
log['2_server'] = {'done': True, 'years': len(srv), 'largest_difference_in_mean_count_min_max': max(diffs), 'server_means': {str(y): round(s['avg_n'], 4) for y, s in srv.items()}, 'equal': bool(len(srv) == len(L['by_year']) and max(diffs) < 1e-9)}

# 3. the definition, the first and the last date, the number of rows
bad = get(q(where=WHERE + ' AND n_total <> (n_container + n_dry_bulk + n_general_cargo + n_roro + n_tanker)', returnCountOnly='true'))['count']
cnt = get(q(where=WHERE, returnCountOnly='true'))['count']
first = get(q(where=WHERE, outFields='date', orderByFields='date ASC', resultRecordCount=1))['features'][0]['attributes']['date'][:10]; last = get(q(where=WHERE, outFields='date', orderByFields='date DESC', resultRecordCount=1))['features'][0]['attributes']['date'][:10]
d0, d1 = datetime.date.fromisoformat(first), datetime.date.fromisoformat(last)
log['3_definition'] = {'done': True, 'rows_where_n_total_differs_from_the_sum': bad, 'rows_on_the_service': cnt, 'first_date_on_the_service': first, 'last_date_on_the_service': last, 'days_from_first_to_last': (d1 - d0).days + 1, 'first_date_in_the_file': L['series']['first_date'], 'last_date_in_the_file': L['series']['last_date'],
                       'equal': bool(bad == 0 and first == L['series']['first_date'] and (cnt - len(mine) == (d1 - datetime.date.fromisoformat(L['series']['last_date'])).days) and cnt == (d1 - d0).days + 1)}

# 4. the description
desc_now = get('https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Chokepoints_Data/FeatureServer/info/metadata', binary=True)
mine_desc = (DL / 'portwatch_dataset_description' / 'metadata.xml').read_bytes()
def plain(b): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', html.unescape(b.decode('utf-8')))))
def says(t): return {'transit_sentence': 'a transit call is defined when a ship transits through the chokepoint boundary' in t, 'threshold_48_hours': bool(re.search(r'threshold of 48 hours is applied before counting the same ship again', t)),
                     'sum_sentence': bool(re.search(r'sum of\s*n_container,\s*n_dry_bulk,\s*n_general_cargo,\s*n_roro\s*and\s*n_tanker', t))}
s_mine, s_now = says(plain(mine_desc)), says(plain(desc_now))
log['4_description'] = {'done': True, 'same_file_as_the_one_on_disk': hashlib.sha256(desc_now).hexdigest() == hashlib.sha256(mine_desc).hexdigest(), 'the_file_on_disk_says': s_mine, 'the_service_says_now': s_now, 'equal': bool(all(s_mine.values()) and all(s_now.values()))}

# 5. the calendar
G = np.load(DATA / 'grid.npz'); grid, years = G['grid'], G['years']
def column(d):                                                                  # the day of the year in a leap year's calendar
    doy = int(d.strftime('%j')); return doy + (1 if (d.year % 4 != 0 and doy > 59) else 0)
dates = sorted(mine); import random; rng = random.Random(25); pick = rng.sample(dates, 300); bad_c = 0
for ds in pick: d = datetime.date.fromisoformat(ds); bad_c += int(grid[d.year - int(years[0]), column(d) - 1] != mine[ds]['n_total'])
empty = int((grid < 0).sum()); expected_empty = len(years) * 366 - len(dates)
log['5_calendar'] = {'done': True, 'days_checked': len(pick), 'days_that_differ': bad_c, 'empty_squares': empty, 'expected_empty_squares': expected_empty, 'equal': bool(bad_c == 0 and empty == expected_empty)}

# 6. the point
pt_now = get('https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/PortWatch_chokepoints_database/FeatureServer/0/query?' + urllib.parse.urlencode({'where': WHERE, 'outFields': 'portid,fullname,lat,lon', 'returnGeometry': 'true', 'outSR': 4326, 'f': 'json'}))['features'][0]
plat, plon = pt_now['attributes']['lat'], pt_now['attributes']['lon']
LZ = np.load(DATA / 'locator.npz'); lxy, loff = LZ['land_xy'].astype(np.float64), LZ['land_off']; Rk, LON0, LAT0 = LZ['projection']
def in_land(lon, lat):
    x, y = Rk * 1000 * math.cos(math.radians(LAT0)) * math.radians(lon - LON0), Rk * 1000 * math.radians(lat); inside = False
    for i in range(len(loff) - 1):
        ring = lxy[loff[i]:loff[i + 1]]
        if ring[:, 0].min() <= x <= ring[:, 0].max() and ring[:, 1].min() <= y <= ring[:, 1].max() and ring_in(x, y, ring): inside = not inside
    return inside
def ring_in(x, y, ring):                                                        # even-odd rule
    ins = False; xs, ys = ring[:, 0], ring[:, 1]
    for a, b, c_, d_ in zip(xs[:-1], ys[:-1], xs[1:], ys[1:]):
        if b == d_: continue
        if (b <= y < d_ or d_ <= y < b) and x < (c_ - a) * (y - b) / (d_ - b) + a: ins = not ins
    return ins
on_land = in_land(plon, plat)
controls = {'a point of the Red Sea (20.0 N, 38.5 E)': (38.5, 20.0, False), 'the Gulf of Aden (12.0 N, 48.0 E)': (48.0, 12.0, False), 'Sanaa (15.35 N, 44.2 E)': (44.2, 15.35, True), 'Hargeisa (9.56 N, 44.07 E)': (44.07, 9.56, True), 'Asmara (15.3 N, 38.9 E)': (38.9, 15.3, True)}
ctl = {k: in_land(lo, la) == want for k, (lo, la, want) in controls.items()}
box = LZ['box']
log['6_point'] = {'done': True, 'point_now': [plat, plon], 'point_in_the_file': [L['point']['lat'], L['point']['lon']], 'difference_degrees': max(abs(plat - L['point']['lat']), abs(plon - L['point']['lon'])), 'in_natural_earths_land': on_land, 'controls_right': ctl, 'inside_the_box': bool(box[0] <= plon <= box[1] and box[2] <= plat <= box[3]),
                  'equal': bool(max(abs(plat - L['point']['lat']), abs(plon - L['point']['lon'])) < 1e-6 and not on_land and all(ctl.values()) and box[0] <= plon <= box[1] and box[2] <= plat <= box[3])}

# 7. the statistics again, with SQLite
con = sqlite3.connect(':memory:'); con.execute('CREATE TABLE d (date TEXT, n INT)')
con.executemany('INSERT INTO d VALUES (?, ?)', [(r['date'], int(r['n_total'])) for r in csv.DictReader(open(DATA / 'daily.csv', newline='', encoding='utf-8'))])
yr = {int(y): (c, m, lo, hi) for y, c, m, lo, hi in con.execute("SELECT substr(date,1,4), COUNT(*), AVG(n), MIN(n), MAX(n) FROM d GROUP BY 1")}
mo = {k: m for k, m in con.execute("SELECT substr(date,1,7), AVG(n) FROM d GROUP BY 1")}
dy = max(abs(yr[int(y)][1] - v['mean']) for y, v in L['by_year'].items()); dm = max(abs(mo[k] - v['mean']) for k, v in L['by_month'].items())
blk = {b: con.execute('SELECT n FROM d WHERE date = ?', (b,)).fetchone()[0] for b in L['blackout_days_named_by_portwatch']}
log['7_statistics'] = {'done': True, 'largest_difference_of_a_yearly_mean': dy, 'largest_difference_of_a_monthly_mean': dm, 'years': len(yr), 'months': len(mo), 'blackout_days': blk, 'equal': bool(dy < 1e-9 and dm < 1e-9 and len(mo) == len(L['by_month']) and all(blk[b] == v['n_total'] for b, v in L['blackout_days_named_by_portwatch'].items()))}
keys = ('1_again', '2_server', '3_definition', '4_description', '5_calendar', '6_point', '7_statistics'); checks = [log[k] for k in keys]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k]['equal'] for k in keys}, indent=1))
for k in keys: print(k, json.dumps({a: b for a, b in log[k].items() if a != 'done'}, default=str)[:600])
assert log['passed'], 'a check failed: see data/validation_log.json'
