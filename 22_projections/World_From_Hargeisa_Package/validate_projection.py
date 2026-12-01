"""#30DayMapChallenge 2026 | Day 22: Projections | The world measured from Hargeisa: check the projection, the distances and the bearings by other routes. Local tools only (gdaltransform and invgeod from PROJ); no network.   python -I validate_projection.py

Run after prepare_data.py. prepare_data.py writes the azimuthal equidistant projection out by hand (numpy). Here:
 1. projection  PROJ's own `aeqd` (gdaltransform, same sphere, same centre) projects 3,000 random places (fixed seed; none within 0.5 degrees of the antipode), the 14 cities, and the two poles: the positions must equal numpy's within 1 m.
 2. distances   the distance of each labelled city from the centre, read from the projected position, equals the haversine distance on the same sphere (asserted in prepare_data.py) and is compared with the geodesic distance on the WGS 84 ellipsoid
                (invgeod): the difference is reported per city and must be below 0.6 per cent, since the labels are rounded to 100 km.
 3. bearings    the bearing of each city, read from the projected position, is compared with the forward azimuth of the WGS 84 geodesic (invgeod): reported per city and must be below 0.5 degrees.
 4. map edge    every projected land vertex lies within the rim (pi x R from the centre); the poles lie on the vertical axis at R x (90 degrees - latitude of the centre) above and R x (90 degrees + latitude) below the centre; points 0.01 degrees from the antipode lie within 3 km of the rim.
 5. land        the land file holds as many features as the Natural Earth file says (1,420) and every one is a polygon with at least one shell.
 6. antipode    no land feature has its extent within 2 degrees of the antipode (9.56 S, 135.93 W), so the edge of the map is ocean; a box of 5 degrees does catch land, as a control.
Writes data/geodesic_check.csv and data/validation_log.json; stops if a check fails.
"""
import csv, json, math, shutil, subprocess, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT, IG = shutil.which('gdaltransform', path=PATH), shutil.which('invgeod', path=PATH); assert GT and IG, 'gdaltransform and invgeod (GDAL and PROJ command-line tools) are needed'
plog = json.loads((DATA / 'projection_log.json').read_text(encoding='utf-8')); R = plog['sphere_radius_m']; LAT0, LON0 = plog['centre']['lat'], plog['centre']['lon']
cities = list(csv.DictReader(open(DATA / 'cities.csv', newline='', encoding='utf-8')))
SRC = '+proj=longlat +R=%s +no_defs' % R
DST = '+proj=aeqd +lat_0=%s +lon_0=%s +R=%s +units=m +no_defs' % (LAT0, LON0, R)


def run(cmd, text):
    r = subprocess.run(cmd, input=text, capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:400]
    return r.stdout


def project(lon, lat):
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(lon - LON0)
    a = np.cos(p) * np.sin(dl); b = math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl); cosc = math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)
    c = np.arctan2(np.hypot(a, b), cosc); az = np.arctan2(a, b)
    return R * c * np.sin(az), R * c * np.cos(az)


def proj_by_proj(lon, lat):
    out = run([GT, '-s_srs', SRC, '-t_srs', DST], ''.join(f'{float(x)!r} {float(y)!r}\n' for x, y in zip(lon, lat)))      # float(): repr of a numpy float is 'np.float64(...)'
    v = np.array([[float(t) for t in l.split()[:2]] for l in out.strip().splitlines()]); assert len(v) == len(lon) and len(np.unique(v[:, 0])) > len(lon) // 2, 'gdaltransform did not answer for every place'
    return v[:, 0], v[:, 1]


log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
# 1. projection by PROJ
rng = np.random.default_rng(22)
lon = rng.uniform(-180, 180, 6000); lat = np.degrees(np.arcsin(rng.uniform(-1, 1, 6000)))                     # uniform on the sphere
anti_lat, anti_lon = -LAT0, LON0 - 180 if LON0 > 0 else LON0 + 180
far = np.degrees(np.arccos(np.clip(np.sin(math.radians(anti_lat)) * np.sin(np.radians(lat)) + math.cos(math.radians(anti_lat)) * np.cos(np.radians(lat)) * np.cos(np.radians(lon - anti_lon)), -1, 1)))
keep = far > 0.5; lon, lat = lon[keep][:3000], lat[keep][:3000]
clon = np.array([float(c['longitude']) for c in cities]); clat = np.array([float(c['latitude']) for c in cities])
lon = np.concatenate([lon, clon, [0.0, 0.0]]); lat = np.concatenate([lat, clat, [90.0, -90.0]])
x1, y1 = project(lon, lat); x2, y2 = proj_by_proj(lon, lat); d = np.hypot(x1 - x2, y1 - y2)
log['1_projection'] = {'done': True, 'points': int(len(lon)), 'max_difference_m': round(float(d.max()), 6), 'equal': bool(d.max() < 1.0)}
# 2. and 3. WGS 84 geodesics
inp = ''.join(f'{LAT0!r} {LON0!r} {c["latitude"]} {c["longitude"]}\n' for c in cities)
geo = [[float(t) for t in l.split()] for l in run([IG, '+ellps=WGS84', '-f', '%.7f'], inp).strip().splitlines()]; assert len(geo) == len(cities)
rows, dmax, amax = [], 0.0, 0.0
for c, (az1, az2, dist) in zip(cities, geo):
    sph, brg = float(c['distance_km_sphere']), float(c['bearing_deg']); ell = dist / 1000; az = az1 % 360
    dd = 100 * (ell - sph) / sph; da = ((az - brg + 180) % 360) - 180; dmax, amax = max(dmax, abs(dd)), max(amax, abs(da))
    rows.append([c['name'], c['adm0_a3'], sph, round(ell, 3), round(dd, 3), brg, round(az, 3), round(da, 3)])
with open(DATA / 'geodesic_check.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['name', 'adm0_a3', 'distance_km_sphere', 'distance_km_wgs84_geodesic', 'difference_pct', 'bearing_deg_projection', 'bearing_deg_wgs84_geodesic', 'bearing_difference_deg']); w.writerows(rows)
log['2_distances'] = {'done': True, 'cities': len(rows), 'max_abs_difference_pct': round(dmax, 3), 'equal': bool(dmax < 0.6), 'test': 'sphere versus WGS 84 geodesic, below 0.6 per cent', 'worst': max(rows, key=lambda r: abs(r[4]))[:5]}
log['3_bearings'] = {'done': True, 'max_abs_difference_deg': round(amax, 3), 'equal': bool(amax < 0.5), 'test': 'projection versus WGS 84 forward azimuth, below 0.5 degrees', 'worst': max(rows, key=lambda r: abs(r[7]))[0:1] + max(rows, key=lambda r: abs(r[7]))[5:8]}
# 4. the edge and the poles
z = np.load(DATA / 'land.npz'); xy = z['xy'].astype(np.float64); rmax = float(np.hypot(xy[:, 0], xy[:, 1]).max()); rim = math.pi * R
nx, ny = project(np.array([0.0]), np.array([90.0])); sx, sy = project(np.array([0.0]), np.array([-90.0]))
al = anti_lon + 0.01; ax_, ay_ = project(np.array([al]), np.array([anti_lat])); near = float(np.hypot(ax_, ay_)[0])
ok = bool(rmax <= rim + 1 and abs(ny[0] - R * math.radians(90 - LAT0)) < 1 and abs(nx[0]) < 1 and abs(sy[0] + R * math.radians(90 + LAT0)) < 1 and abs(sx[0]) < 1 and rim - near < 3000)
log['4_edge_and_poles'] = {'done': True, 'rim_km': round(rim / 1000, 3), 'farthest_land_vertex_km': round(rmax / 1000, 3), 'north_pole_km_above_centre': round(float(ny[0]) / 1000, 3), 'south_pole_km_below_centre': round(-float(sy[0]) / 1000, 3),
                           'point_0.01_deg_from_antipode_km_inside_rim': round((rim - near) / 1000, 3), 'equal': ok}
# 5. land
off, hole, poly = z['offsets'], z['ring_hole'], z['ring_poly']; shells = int((~hole).sum())
log['5_land'] = {'done': True, 'features_in_the_natural_earth_file': plog['land_features'], 'polygons': int(poly.max()) + 1, 'shell_rings': shells, 'hole_rings': int(hole.sum()), 'every_polygon_has_a_shell': bool(len(set(poly[~hole].tolist())) == int(poly.max()) + 1), 'equal': bool(plog['land_features'] == 1420 and len(set(poly[~hole].tolist())) == int(poly.max()) + 1)}
# 6. the antipode is in the ocean: no land feature has its extent within 2 degrees of it; a box of 5 degrees does catch land (a positive control: the Marquesas)
import re
OI = shutil.which('ogrinfo', path=PATH); assert OI, 'ogrinfo is needed'
def land_in_box(h):
    out = run([OI, '-so', '-al', '-spat', *(str(v) for v in (anti_lon - h, anti_lat - h, anti_lon + h, anti_lat + h)), str(ROOT / 'downloads' / 'natural_earth' / 'land' / 'ne_50m_land.geojson')], '')
    return int(re.search(r'Feature Count: (\d+)', out).group(1))
n2, n5 = land_in_box(2.0), land_in_box(5.0)
log['6_antipode_is_ocean'] = {'done': True, 'antipode': {'lat': round(anti_lat, 6), 'lon': round(anti_lon, 6)}, 'land_features_within_2_degrees': n2, 'land_features_within_5_degrees_positive_control': n5, 'equal': bool(n2 == 0 and n5 > 0)}
checks = [log[k] for k in ('1_projection', '2_distances', '3_bearings', '4_edge_and_poles', '5_land', '6_antipode_is_ocean')]
log['checks_done'] = len(checks); log['passed'] = bool(all(c['equal'] for c in checks))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps(log, indent=1))
assert log['passed'], 'a check failed: see data/validation_log.json'
