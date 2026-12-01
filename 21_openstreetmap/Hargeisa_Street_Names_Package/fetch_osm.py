"""Day 21 (OpenStreetMap) | How many of Hargeisa's streets have a name in OpenStreetMap: fetch the data. Needs the network.   python -I fetch_osm.py

Sources (open, no login), all asked with the generic User-Agent personal-map-script/1.0 and nothing else about the sender:
  Overpass API  https://overpass-api.de/api/interpreter   the streets themselves, today: every way tagged highway=* with a node in the box 43.95 to 44.17 E, 9.45 to 9.66 N, with its geometry and tags
                ("out geom tags"), one request. The public server says it is meant for human-operated tools and asks automated users to keep volume low and to back off on a 502; this script makes a few
                requests in all and waits and retries when it is busy.
  ohsome API    https://api.ohsome.org/v1/   the history of the same box: counts of highway ways and of highway ways with a name tag on 1 January of every year 2012 to 2026, and on 2026-07-27 (the last day the
                service holds), for the history in the README and the post and for an independent check of the Overpass numbers (see validate_osm.py).
Writes, in downloads/:
  overpass/highways.json           the answer as received (about 6.5 MB); overpass/highways.request.json: the query, the time of the request, the seconds it took, the number of attempts and the database time
  overpass/count_after.json        a count of the same ways asked for right after the download, with its database time, to see whether the database changed during the download
  ohsome/history_*.json            the ohsome answers as received, with the request and the time
A file that exists is never fetched again.
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OP, OH = ROOT / 'downloads' / 'overpass', ROOT / 'downloads' / 'ohsome'
OP.mkdir(parents=True, exist_ok=True); OH.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'personal-map-script/1.0'}
BBOX = (43.95, 9.45, 44.17, 9.66)                                   # west, south, east, north
S, W, N, E = BBOX[1], BBOX[0], BBOX[3], BBOX[2]
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def overpass(query, tries=6, timeout=300):
    for k in range(1, tries + 1):
        t = time.time()
        try:
            data = urllib.parse.urlencode({'data': query}).encode()
            txt = urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter', data=data, headers=UA), timeout=timeout).read().decode('utf-8')
            r = json.loads(txt)
            return txt, r, round(time.time() - t, 1), k
        except Exception as e:
            print(f'  Overpass attempt {k} failed after {time.time() - t:.0f} s ({type(e).__name__}: {str(e)[:70]})', flush=True); time.sleep(20 * 2 ** (k - 1) if k < 5 else 300)
    sys.exit('STOP: Overpass did not answer')


def ohsome(path, params, timeout=300):
    url = 'https://api.ohsome.org/v1/' + path
    for k in range(1, 4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, data=urllib.parse.urlencode(params).encode(), headers=UA), timeout=timeout).read().decode('utf-8'))
        except Exception as e:
            print(f'  ohsome attempt {k} failed ({type(e).__name__}: {str(e)[:70]})', flush=True); time.sleep(20 * k)
    sys.exit('STOP: ohsome did not answer')


# 1. the streets, today
f = OP / 'highways.json'
if not f.exists():
    q = f'[out:json][timeout:240];way["highway"]({S},{W},{N},{E});out geom tags;'
    txt, r, sec, k = overpass(q)
    f.write_text(txt, encoding='utf-8')
    (OP / 'highways.request.json').write_text(json.dumps({'url': 'https://overpass-api.de/api/interpreter', 'query': q, 'fetched': now(), 'seconds': sec, 'attempts': k, 'database_time': r['osm3s']['timestamp_osm_base'], 'ways': len(r['elements']), 'bytes': len(txt.encode('utf-8'))}, indent=1) + '\n', encoding='utf-8')
    print(f"streets: {len(r['elements'])} ways, database time {r['osm3s']['timestamp_osm_base']}, {sec} s, attempt {k}", flush=True)
f = OP / 'count_after.json'
if not f.exists():
    out = {}
    for name, flt in (('highway_ways', '["highway"]'), ('highway_ways_with_name', '["highway"]["name"]')):
        txt, r, sec, k = overpass(f'[out:json][timeout:120];way{flt}({S},{W},{N},{E});out count;')
        out[name] = {'ways': int(r['elements'][0]['tags']['ways']), 'database_time': r['osm3s']['timestamp_osm_base'], 'fetched': now()}; time.sleep(3)
    f.write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print('count after:', out, flush=True)
# 2. the history, from ohsome
bb = f'{W},{S},{E},{N}'
JOBS = {'history_highway_ways': ('elements/count', {'bboxes': bb, 'time': '2012-01-01/2026-01-01/P1Y', 'filter': 'highway=* and type:way'}),
        'history_highway_ways_with_name': ('elements/count', {'bboxes': bb, 'time': '2012-01-01/2026-01-01/P1Y', 'filter': 'highway=* and name=* and type:way'}),
        'last_day_highway_ways': ('elements/count', {'bboxes': bb, 'time': '2026-07-27', 'filter': 'highway=* and type:way'}),
        'last_day_highway_ways_with_name': ('elements/count', {'bboxes': bb, 'time': '2026-07-27', 'filter': 'highway=* and name=* and type:way'})}
for name, (path, params) in JOBS.items():
    f = OH / f'{name}.json'
    if not f.exists():
        r = ohsome(path, params); f.write_text(json.dumps({'url': 'https://api.ohsome.org/v1/' + path, 'params': params, 'fetched': now(), 'response': r}, indent=1) + '\n', encoding='utf-8'); print(name, [round(x['value']) for x in r['result']], flush=True); time.sleep(1)
if not (OH / 'metadata.json').exists():
    (OH / 'metadata.json').write_text(json.dumps({'fetched': now(), 'response': json.loads(urllib.request.urlopen(urllib.request.Request('https://api.ohsome.org/v1/metadata', headers=UA), timeout=60).read().decode('utf-8'))}, indent=1) + '\n', encoding='utf-8')
print('done')
