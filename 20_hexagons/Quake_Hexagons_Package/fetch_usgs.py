"""Day 20 (Hexagons) | Earthquakes in the Horn of Africa and Arabia, 1973 to 2025: fetch the catalogue. Needs the network.   python -I fetch_usgs.py

Source: the USGS Earthquake Hazards Program's ComCat catalogue through its FDSN event web service, https://earthquake.usgs.gov/fdsnws/event/1/ (open, no login).
Questions asked (query method, format csv):
  eventtype   earthquake (not quarry blasts, explosions and the like)
  magnitude   4.5 and above (below about 4 the catalogue thins out in this region: see README)
  time        1973-01-01 up to 2026-01-01, that is the whole years 1973 to 2025, in windows of five years (the service documents a limit of 1,830 days for searches in a rectangle, which is
              "not enforced yet"; the windows keep to it)
  area        the box 25 to 65 E, 8 S to 27 N: the map frame (28 to 62 E, 5 S to 24 N) plus a margin of one hexagon, so that every hexagon that touches the frame is counted in full
Writes, in downloads/usgs/:
  events_<from>_<to>.csv      each window's answer as received
  events_<from>_<to>.json     the request, the time of the request, the seconds it took, and the service's own count for the same window before and after
  service.json                the service version, and the contributors method's answer
  fetch_log.json             what was fetched and when (made from the per-window records)
A window that has been fetched is never fetched again. Requests carry the generic User-Agent personal-map-script/1.0 and nothing else about the sender.
The catalogue is revised over time (events are updated, added, deleted): a later run can give slightly different data. The fetch time and counts are stored.
"""
import json, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'usgs'; OUT.mkdir(parents=True, exist_ok=True)
API, UA = 'https://earthquake.usgs.gov/fdsnws/event/1', {'User-Agent': 'personal-map-script/1.0'}
BASE = {'eventtype': 'earthquake', 'minmagnitude': '4.5', 'minlatitude': '-8', 'maxlatitude': '27', 'minlongitude': '25', 'maxlongitude': '65'}
WINDOWS = [(y, min(y + 5, 2026)) for y in range(1973, 2026, 5)]                      # 1973-1978, 1978-1983, ..., 2023-2026
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def get(path, params, tries=3, timeout=180):
    url = f'{API}/{path}?{urllib.parse.urlencode(params)}'
    for k in range(1, tries + 1):
        t = time.time()
        try:
            return url, urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read().decode('utf-8'), round(time.time() - t, 1)
        except Exception as e:
            print(f'  attempt {k} failed ({type(e).__name__}: {str(e)[:80]})', flush=True); time.sleep(10 * k)
    sys.exit(f'STOP: {url} failed {tries} times')


def win(a, b):
    return {'starttime': f'{a}-01-01', 'endtime': f'{b}-01-01'}


log = {'windows': [], 'requests': 0}
for a, b in WINDOWS:
    stem = f'events_{a}_{b}'; fc, fj = OUT / f'{stem}.csv', OUT / f'{stem}.json'
    if fc.exists() and fj.exists():
        info = json.loads(fj.read_text(encoding='utf-8')); log['windows'].append(info['window']); continue
    n_before = int(get('count', {**BASE, **win(a, b)})[1])
    url, txt, sec = get('query', {**BASE, **win(a, b), 'format': 'csv', 'orderby': 'time-asc'})
    n_rows = max(0, len(txt.strip().splitlines()) - 1)
    n_after = int(get('count', {**BASE, **win(a, b)})[1])
    assert n_rows == n_before == n_after, (a, b, n_before, n_rows, n_after)
    fc.write_text(txt, encoding='utf-8')
    w = {'from': f'{a}-01-01', 'to': f'{b}-01-01', 'days': (datetime(b, 1, 1) - datetime(a, 1, 1)).days, 'events': n_rows, 'count_before': n_before, 'count_after': n_after}
    assert w['days'] <= 1830, w
    fj.write_text(json.dumps({'url': url, 'fetched': now(), 'seconds': sec, 'window': w}, indent=1) + '\n', encoding='utf-8')
    log['windows'].append(w); log['requests'] += 3; print(f"{a}-{b}: {n_rows} events", flush=True); time.sleep(0.5)
ver = get('version', {})[1]; con = get('contributors', {})[1]; (OUT / 'service.json').write_text(json.dumps({'fetched': now(), 'version': ver.strip(), 'contributors_method_as_received': con}, indent=1) + '\n', encoding='utf-8')
infos = [json.loads((OUT / f'events_{a}_{b}.json').read_text(encoding='utf-8')) for a, b in WINDOWS]                      # the log is made from the per-window records, so a re-run does not change it
log = {'base_filters': BASE, 'windows': [i['window'] for i in infos], 'requests': 3 * len(infos), 'requests_per_window': 'count, query, count', 'service_version': ver.strip(), 'events': sum(i['window']['events'] for i in infos),
       'first_window_fetched': min(i['fetched'] for i in infos), 'last_window_fetched': max(i['fetched'] for i in infos), 'seconds_of_the_queries': round(sum(i['seconds'] for i in infos), 1)}
(OUT / 'fetch_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in log.items() if k != 'windows'}, indent=1))
