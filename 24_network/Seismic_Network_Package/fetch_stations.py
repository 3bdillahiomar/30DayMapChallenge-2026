"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers around Somalia: fetch the station lists of the open data centres. Needs the network.   python -I fetch_stations.py

What is asked, in order (every answer is saved as received in its own new directory under downloads/, with request.txt: the URL and the time of the request, and headers.txt):
 1. downloads/federator/        EarthScope's FDSN federator (https://service.iris.edu/irisws/fedcatalog/1/query, format=request, net=* sta=*, the box below): which data centres hold stations in the box, and one request line for each station they hold.
 2. downloads/<centre>/         for each data centre named by the federator, its own FDSN station service (level=station, format=text): network, station, latitude, longitude, elevation, site name, start and end time of each station epoch.
 3. downloads/isc_registry/     the International Seismological Centre's International Registry of Seismograph Stations, searched for a rectangle that holds Somalia (one request; HTML as received). Used only as a check.
The box is 30 to 62 E, 5 S to 24 N. A station service that answers HTTP 5xx is asked again after a wait (5, 10, 20, 40 s). A directory that already holds its file is not fetched again.
The requests carry the generic User-Agent personal-map-script/1.0 and nothing else about the sender. No login is used.
"""
import re, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads'
W, S, E, N = 30.0, -5.0, 62.0, 24.0
UA = {'User-Agent': 'personal-map-script/1.0'}


def get(url, tries=5, timeout=170):
    wait = 5
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read(), dict(r.headers)
        except Exception as e:
            code = getattr(e, 'code', None)
            if code is not None and code < 500: raise
            print(f'  retry {k + 1} after {type(e).__name__} {code or ""}; waiting {wait} s'); time.sleep(wait); wait *= 2
    raise SystemExit('could not fetch ' + url)


def save(name, url, fname='stations.txt'):
    d = DL / name; f = d / fname
    if f.exists(): print('already fetched:', name); return f.read_bytes().decode('utf-8', 'replace')
    body, headers = get(url); d.mkdir(parents=True, exist_ok=False); f.write_bytes(body)
    (d / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in headers.items()), encoding='utf-8'); (d / 'request.txt').write_text(url + '\n' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + '\n', encoding='utf-8')
    print('fetched', name, len(body), 'bytes'); return body.decode('utf-8', 'replace')


# 1. the federator
fed = save('federator', 'https://service.iris.edu/irisws/fedcatalog/1/query?' + urllib.parse.urlencode({'net': '*', 'sta': '*', 'minlat': S, 'maxlat': N, 'minlon': W, 'maxlon': E, 'level': 'station', 'format': 'request', 'includeoverlaps': 'false', 'nodata': '404'}), 'fedcatalog_request.txt')
centres, cur = {}, None
for line in fed.splitlines():
    if line.startswith('DATACENTER='): cur = line.split('=', 1)[1].split(',')[0]; centres[cur] = {'lines': 0, 'nets': set()}
    elif line.startswith('STATIONSERVICE=') and cur: centres[cur]['service'] = line.split('=', 1)[1].strip()
    elif cur and re.match(r'^[A-Z0-9]{1,2} \S+ ', line): centres[cur]['lines'] += 1; centres[cur]['nets'].add(line.split()[0])
print({k: (v['lines'], sorted(v['nets'])[:8]) for k, v in centres.items()})
# 2. each data centre's own station service
for name, c in centres.items():
    q = {'minlatitude': S, 'maxlatitude': N, 'minlongitude': W, 'maxlongitude': E, 'level': 'station', 'format': 'text', 'nodata': '404'}
    if name == 'RASPISHAKE': q['network'] = 'AM'                                        # the only network the federator lists for it
    save(name.lower(), c['service'].rstrip('/') + '/query?' + urllib.parse.urlencode(q))
# 3. the ISC registry, for the check
save('isc_registry', 'https://www.isc.ac.uk/cgi-bin/stations_iscb?' + urllib.parse.urlencode({'stnsearch': 'RECT', 'stn_bot_lat': -2, 'stn_top_lat': 12.5, 'stn_left_lon': 40.5, 'stn_right_lon': 52}), 'result.html')
