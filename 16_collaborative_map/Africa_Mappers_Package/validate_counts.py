"""Day 16 (Collaborative map) | Africa's big cities and the people who mapped them: check the counts by other routes. Needs the network.   python -I validate_counts.py

Run after prepare_data.py. Cities checked: the three of a million or more that answered fastest (a check needs three more answers each, so it cannot be done for every city), and every extra city
(v2: Hargeisa, a new city that no earlier check covered).
 1. again      the 40 km box is asked again, both questions (ever, yearly). The service's data does not change between two asks, so the answers must be identical to the stored ones.
 2. nested     a box 10 km across inside the same city's box is asked (ever). A mapper who edited inside the small box edited inside the big one, so the small count must not be larger.
 3. other      a second service, Overpass (the live OpenStreetMap database), is asked for the accounts that made the CURRENT version of any building or road way in the 10 km box. Someone who made the current
               version of an object there did edit it, so this number must not be larger than the ohsome count of mappers ever for the same 10 km box. (The two numbers measure different things, so they are not
               expected to be equal: the second leaves out everyone whose work was later overwritten or deleted.) If Overpass does not answer, the check is reported as not done and not as passed.
Also, with no network: every city appears once, and every box is the size the rule says.
Writes data/validation_log.json and stops if a check that was done fails. Requests carry the generic User-Agent personal-map-script/1.0.
"""
import csv, json, math, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / 'data', ROOT / 'downloads' / 'ohsome'
UA = {'User-Agent': 'personal-map-script/1.0'}
mj = json.loads((DATA / 'mappers.json').read_text(encoding='utf-8')); rows = mj['cities']
sel = json.loads((DATA / 'select_log.json').read_text(encoding='utf-8'))
Q = {'ever': ('users/count', {'time': '2007-10-08,2026-01-01', 'filter': 'building=* or highway=*'}), 'yearly': ('users/count', {'time': '2016-01-01/2026-01-01/P1Y', 'filter': 'building=* or highway=*'})}


def post(path, params, timeout=420):
    return json.loads(urllib.request.urlopen(urllib.request.Request(f'https://api.ohsome.org/v1/{path}', data=urllib.parse.urlencode(params).encode(), headers=UA), timeout=timeout).read().decode())


def small_box(r, half_km=5.0):
    la, lo = r['lat'], r['lon']; dlat = half_km / 110.574; dlon = half_km / (111.320 * math.cos(math.radians(la)))
    return [round(lo - dlon, 4), round(la - dlat, 4), round(lo + dlon, 4), round(la + dlat, 4)]


# ---------------------------------------------------------------- without the network: the cities and the boxes
assert len(rows) == sel['cities_kept'] and len({r['id'] for r in rows}) == len(rows)
for r in rows:
    w, s, e, n = r['bbox']; north_south = (n - s) * 110.574; east_west = (e - w) * 111.320 * math.cos(math.radians(r['lat']))
    assert abs(north_south - 40) < 0.1 and abs(east_west - 40) < 0.1, (r['city'], north_south, east_west)
log = {'cities_and_boxes': {'cities': len(rows), 'every_box_is_40_km_by_40_km_within_0.1_km': True}, 'checked_cities': {}}
fast = sorted((r for r in rows if not r['extra']), key=lambda r: r['seconds_for_the_three_queries'])[:3] + [r for r in rows if r['extra']]
ok_all, other_done = True, 0
for r in fast:
    c = {'mappers_ever_stored': r['mappers_ever'], 'per_year_stored': r['mappers_per_year_2016_2025']}; big = ','.join(str(v) for v in r['bbox'])
    ever = int(post(*(Q['ever'][0],), {**Q['ever'][1], 'bboxes': big})['result'][0]['value']); yr = [int(x['value']) for x in post(Q['yearly'][0], {**Q['yearly'][1], 'bboxes': big})['result']]
    c['again'] = {'ever': ever, 'per_year': yr, 'identical_to_stored': bool(ever == r['mappers_ever'] and yr == r['mappers_per_year_2016_2025'])}
    sb = small_box(r); sm = int(post(Q['ever'][0], {**Q['ever'][1], 'bboxes': ','.join(str(v) for v in sb)})['result'][0]['value'])
    c['nested'] = {'box_10_km': sb, 'mappers_ever_in_the_10_km_box': sm, 'not_more_than_the_40_km_box': bool(sm <= r['mappers_ever'])}
    w, s, e, n = sb
    qy = f'[out:csv(::uid;false;",")][timeout:150];(way["building"]({s},{w},{n},{e});way["highway"]({s},{w},{n},{e}););out meta;'
    try:
        txt = urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': qy}).encode(), headers=UA), timeout=200).read().decode('utf-8', 'replace')
        uids = {l.strip() for l in txt.splitlines() if l.strip().isdigit()}
        c['other_service'] = {'accounts_that_made_the_current_version_of_a_way_in_the_10_km_box': len(uids), 'not_more_than_the_ohsome_count_for_the_same_box': bool(len(uids) <= sm), 'done': True}; other_done += 1
    except Exception as e_:
        c['other_service'] = {'done': False, 'why': f'{type(e_).__name__}: {str(e_)[:80]}'}
    log['checked_cities'][r['city']] = c
    ok = c['again']['identical_to_stored'] and c['nested']['not_more_than_the_40_km_box'] and (not c['other_service']['done'] or c['other_service']['not_more_than_the_ohsome_count_for_the_same_box'])
    ok_all &= bool(ok); print(r['city'], json.dumps({k: v for k, v in c.items() if k not in ('per_year_stored',)}), flush=True); time.sleep(2)
log['other_service_checks_done'] = other_done; log['passed'] = bool(ok_all)
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
assert ok_all, 'a check failed: see data/validation_log.json'
