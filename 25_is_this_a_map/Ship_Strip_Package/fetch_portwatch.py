"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A strip of ships: fetch the IMF PortWatch daily count of ships through the Bab el-Mandeb Strait.   python -I fetch_portwatch.py

IMF PortWatch (portwatch.imf.org) publishes the number of ships that cross each of 28 chokepoints every day, estimated from ship-tracking (AIS) signals. Its public ArcGIS REST service needs no login:
  Daily_Chokepoints_Data   one row a day for each chokepoint: date, year, month, day, portid, portname, n_container, n_dry_bulk, n_general_cargo, n_roro, n_tanker, n_cargo, n_total, capacity_* (the Bab el-Mandeb Strait is portid chokepoint4)
  PortWatch_chokepoints_database   one row for each chokepoint, with a point (latitude, longitude)
  the dataset description of Daily_Chokepoints_Data (the service's metadata document), where the definitions are
One request for each: the whole daily series of chokepoint4 (about 2,900 rows, under the service's limit of 10,000 rows a request), the chokepoint's row, and the description. The requests carry the generic User-Agent personal-map-script/1.0.
Writes downloads/portwatch_daily_chokepoints/rows.json, downloads/portwatch_chokepoint_point/row.json, downloads/portwatch_dataset_description/metadata.xml, each with request.txt (URL and time) and headers.txt.
"""
import hashlib, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UA = {'User-Agent': 'personal-map-script/1.0'}
BASE = 'https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services'
JOBS = (('portwatch_daily_chokepoints', 'rows.json', f"{BASE}/Daily_Chokepoints_Data/FeatureServer/0/query?" + urllib.parse.urlencode({'where': "portid='chokepoint4'", 'outFields': '*', 'orderByFields': 'date ASC', 'resultRecordCount': 10000, 'f': 'json'})),
        ('portwatch_chokepoint_point', 'row.json', f"{BASE}/PortWatch_chokepoints_database/FeatureServer/0/query?" + urllib.parse.urlencode({'where': "portid='chokepoint4'", 'outFields': '*', 'returnGeometry': 'true', 'outSR': 4326, 'f': 'json'})),
        ('portwatch_dataset_description', 'metadata.xml', 'https://services9.arcgis.com/weJ1QsnbMYJlCHdG/ArcGIS/rest/services/Daily_Chokepoints_Data/FeatureServer/info/metadata'))
for folder, name, url in JOBS:
    d = ROOT / 'downloads' / folder; f = d / name
    if not f.exists():
        t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: body = r.read(); h = ''.join(f'{k}: {v}\n' for k, v in r.headers.items())
        f.write_bytes(body); (d / 'request.txt').write_text(url + '\n' + t + '\n', encoding='utf-8'); (d / 'headers.txt').write_text(h, encoding='utf-8'); time.sleep(0.5)
    print(folder, name, f.stat().st_size, 'bytes, SHA-256', hashlib.sha256(f.read_bytes()).hexdigest()[:16])
