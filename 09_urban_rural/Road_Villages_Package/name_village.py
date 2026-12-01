"""Day 9, Villages follow the road | name the big village in the zoom: the nearest populated place in GeoNames to the dense cluster of buildings.

Run from anywhere:   python -I name_village.py        (-I: the downloaded GeoNames file is untrusted data)

Inputs (read only):
  data/corridor.npz                         made by prepare_data.py
  outputs/Road_Villages_Key_numbers.json    version 1's zoom window (where it sits along and across the corridor)
  ../../07_10_minute_map/Place_Names_Package/downloads/geonames_txt/SO.txt    GeoNames, Somalia (CC BY 4.0); SHA-256 asserted
Uses gdaltransform from the GDAL command-line tools found on PATH. No network.

Rule: inside the zoom window (buildings outside the two cities), take the 500 m square with the most buildings, then the mean position of all buildings within 1.5 km of it: the cluster centre.
The name is the nearest GeoNames record whose feature class is P (populated place) within 3 km of that centre; the other names within 8 km are listed in the log.
Writes data/village_label.json. The match is by position only: it has not been checked against another source or a local spelling.
"""
import hashlib, json, shutil, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
GEONAMES = ROOT.parents[1] / '07_10_minute_map' / 'Place_Names_Package' / 'downloads' / 'geonames_txt' / 'SO.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(GEONAMES) == 'd08d78c31988e25998a2b5ae041518df89e7c13b3933c916272a8ff6829016cf', 'the GeoNames file is not the one this package was built from'
z = np.load(ROOT / 'data' / 'corridor.npz')
key = json.loads((ROOT / 'outputs' / 'Road_Villages_Key_numbers.json').read_text(encoding='utf-8'))
zx, zy = key['zoom']['centre_along_across_corridor_m']; W, H = key['zoom']['width_km'] * 1000, key['zoom']['height_km'] * 1000
t, s = z['t'].astype(float), z['s'].astype(float)
w = ~z['in_city'] & (np.abs(t - zx) <= W / 2) & (np.abs(s - zy) <= H / 2)
bx, by, tt, ss = z['bx'].astype(float)[w], z['by'].astype(float)[w], t[w], s[w]
bins = {}
for i, (a, b) in enumerate(zip(tt // 500, ss // 500)):
    bins.setdefault((int(a), int(b)), []).append(i)
top = max(bins.values(), key=len)
c = np.array([tt[top].mean(), ss[top].mean()])
near = np.hypot(tt - c[0], ss - c[1]) <= 1500
cl_t, cl_s = float(tt[near].mean()), float(ss[near].mean())
E, N = float(bx[near].mean()), float(by[near].mean())
out = subprocess.run([shutil.which('gdaltransform'), '-s_srs', 'EPSG:32638', '-t_srs', 'EPSG:4326'], input=f'{E!r} {N!r}\n', capture_output=True, text=True)
assert out.returncode == 0, out.stderr[:300]
lon, lat = (float(v) for v in out.stdout.split()[:2])
assert 44.0 < lon < 45.5 and 9.0 < lat < 10.7
rows = []
for line in open(GEONAMES, encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    d = float(np.hypot((float(f[5]) - lon) * 111.32 * np.cos(np.radians(lat)), (float(f[4]) - lat) * 110.57))
    if d <= 8:
        rows.append(dict(km=round(d, 2), geonameid=f[0], name=f[1], alternate_names=f[3], feature_class=f[6], feature_code=f[7], population=f[14]))
rows.sort(key=lambda r: r['km'])
pick = [r for r in rows if r['feature_class'] == 'P' and r['km'] <= 3.0]
assert pick, 'no populated place within 3 km'
best = pick[0]
res = {'name': best['name'], 'alternate_names': best['alternate_names'], 'geonameid': best['geonameid'], 'distance_to_cluster_centre_km': best['km'], 'population_in_geonames': best['population'],
       'cluster': {'buildings_within_1500m_of_densest_500m_square': int(near.sum()), 'centre_along_across_corridor_m': [round(cl_t), round(cl_s)], 'centre_lon_lat': [round(lon, 4), round(lat, 4)]},
       'geonames_file_sha256': sha(GEONAMES), 'records_within_8_km': rows, 'note': 'matched by position only; not checked against another source or a local spelling'}
(ROOT / 'data' / 'village_label.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: res[k] for k in ('name', 'alternate_names', 'distance_to_cluster_centre_km', 'cluster')}, ensure_ascii=False))
