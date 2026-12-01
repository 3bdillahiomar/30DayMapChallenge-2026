"""Who made the changesets that created today's roads in the Hargeisa box, burst by burst.   python3 -I road_creators.py

The Day 21 road package (../Hargeisa_Road_Sessions_Package/data/roads.csv) holds, for every road that exists today in the box 43.95 to 44.17 E, 9.45 to 9.66 N, the changeset that created it and the burst (busy days) it belongs to.
This script asks the OpenStreetMap API for each of those changesets (GET /api/0.6/changeset/<id>: one small answer each, no heavy bbox query) and writes what the changeset itself says in public: the user name, the time, the number of changes,
and the tags the editor wrote (created_by, comment, source, imagery_used, hashtags). One request a second, the User-Agent of the script the user pasted. Needs only the Python standard library.
Writes road_creators_by_changeset.csv (one row for each changeset: burst, roads it created that exist today in the box, the public tags) and road_creators_by_user.csv (burst, user, changesets, roads).
Answers are kept in raw/<id>.xml and not asked for twice.
"""
import csv, collections, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROADS = ROOT.parent / 'Hargeisa_Road_Sessions_Package' / 'data' / 'roads.csv'
RAW = ROOT / 'raw'; RAW.mkdir(exist_ok=True)
UA = 'hargeisa-30daymapchallenge/1.0 (personal map project)'
by = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(ROADS, newline='', encoding='utf-8')):
    if r['class'].startswith('burst_') and r['creation_changeset']: by[r['class']][r['creation_changeset']] += 1


def get(cid, tries=6):
    f = RAW / f'{cid}.xml'
    if f.exists(): return f.read_bytes()
    wait = 5
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(f'https://api.openstreetmap.org/api/0.6/changeset/{cid}', headers={'User-Agent': UA}), timeout=60).read(); f.write_bytes(b); time.sleep(1); return b
        except Exception as e:
            code = getattr(e, 'code', None)
            if code == 404 or k == tries - 1: raise
            time.sleep(wait); wait *= 2


rows = []
for burst in sorted(by):
    for cid, n in by[burst].most_common():
        c = ET.fromstring(get(cid)).find('changeset'); tags = {t.get('k'): t.get('v') for t in c.findall('tag')}
        rows.append({'burst': burst.split('_')[1], 'changeset': cid, 'roads_created_today_in_box': n, 'user': c.get('user'), 'created_at': c.get('created_at'), 'changes_count': c.get('changes_count'), 'editor': tags.get('created_by', ''), 'comment': tags.get('comment', ''), 'source': tags.get('source', ''), 'imagery_used': tags.get('imagery_used', ''), 'hashtags': tags.get('hashtags', '')})
    print('burst', burst, len(by[burst]), 'changesets', flush=True)
with open(ROOT / 'road_creators_by_changeset.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
u = collections.defaultdict(lambda: [0, 0])
for r in rows: u[(r['burst'], r['user'])][0] += 1; u[(r['burst'], r['user'])][1] += r['roads_created_today_in_box']
with open(ROOT / 'road_creators_by_user.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['burst', 'user', 'changesets', 'roads_created_today_in_box'])
    for (b, name), (k, n) in sorted(u.items(), key=lambda kv: (int(kv[0][0]), -kv[1][1])): w.writerow([b, name, k, n])
print(len(rows), 'changesets,', len(u), 'burst-user pairs')
