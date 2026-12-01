"""#30DayMapChallenge 2026 | Day 22: Projections | Zooming out from Hargeisa (video). Step 1: check the inputs and project the seven circles of 500 km radius.   python3 -I prepare_video_data.py   (numpy only; no network)

Reads (SHA-256 asserted; copies of the Day 22 files in ../World_From_Hargeisa_Package/data/, made by that package's prepare_data.py)
  inputs/land.npz            Natural Earth 1:50m land, projected (azimuthal equidistant on a sphere of radius 6,371,007.181 m, centred on Hargeisa), as polygons with holes, in metres
  inputs/cities.csv          the 14 cities of Day 22 (my selection) with their projected position, great-circle distance and bearing from Hargeisa
  inputs/projection_log.json the centre (Natural Earth's point for Hargeisa, 9.560022 N, 44.065310 E), the radius, the rim (20,015.109 km), the antipode
  inputs/validation_log.json Day 22's own checks (read for one number: the largest difference to the WGS 84 ellipsoid, per cent)
What is new here: seven circles that are all the same size ON THE EARTH (a radius of 500 km on the sphere), placed at 2,500, 5,000, ... 17,500 km from Hargeisa, in bearings that turn by the golden angle (137.5 degrees, starting at 20 degrees) so that they are spread round the centre.
Each circle is 361 points on the sphere (angular radius 500 / 6,371.007 rad, one point per degree of azimuth round its centre, spherical destination formula), projected with the same azimuthal equidistant formula as the land. On this map distances along the radius from Hargeisa are true and the
distance round it is stretched by c / sin(c), where c is the angular distance from the centre; so each circle is drawn as a longer and longer ellipse-like shape. Measured and theoretical stretch are written side by side (validate_video_data.py checks the points against PROJ).
Writes data/circles.npz (lon, lat and projected x, y of every circle), data/circles.csv (the numbers per circle) and data/video_data_log.json.
"""
import csv, hashlib, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
IN, DATA = ROOT / 'inputs', ROOT / 'data'; DATA.mkdir(exist_ok=True)
SHA = {'land.npz': '11fb2d3846c5167446466372bf7acfde39c2112d8a9566e348a9165354182498', 'cities.csv': 'ce61167b30f55d2056e72dfa76d84cf293908909f891fe5cf26cd492d68a7a27',
       'projection_log.json': 'db6a245b85b660c87f80542746ecc406c90ec17dbdce4c7ecb530f5f21d269a6', 'validation_log.json': 'b615887c0e32598b613a6724480e1ced1fcbba3bf51e639b58dce1663e270e0e'}
for n, h in SHA.items():
    assert hashlib.sha256((IN / n).read_bytes()).hexdigest() == h, f'{n} is not the file this package was built from'
P = json.loads((IN / 'projection_log.json').read_text(encoding='utf-8')); R = P['sphere_radius_m']; LAT0, LON0 = P['centre']['lat'], P['centre']['lon']
RADIUS_KM, STEP_KM, N_CIRCLES, GOLDEN, B0 = 500.0, 2500.0, 7, 137.5, 20.0
RHO = RADIUS_KM * 1000 / R


def destination(lat, lon, bearing_deg, ang):
    """point at angular distance ang (rad) from (lat, lon) in degrees along the bearing (degrees from north); arrays allowed for bearing; returns degrees"""
    p, l, th = math.radians(lat), math.radians(lon), np.radians(bearing_deg)
    p2 = np.arcsin(math.sin(p) * np.cos(ang) + math.cos(p) * np.sin(ang) * np.cos(th))
    l2 = l + np.arctan2(np.sin(th) * np.sin(ang) * math.cos(p), np.cos(ang) - math.sin(p) * np.sin(p2))
    return np.degrees(p2), (np.degrees(l2) + 180) % 360 - 180


def aeqd(lon, lat):
    """the Day 22 formula: azimuthal equidistant on the sphere, centred on Hargeisa; metres, and the angular distance c in radians"""
    p, p0, dl = np.radians(lat), math.radians(LAT0), np.radians(np.asarray(lon, float) - LON0)
    a = np.cos(p) * np.sin(dl); b = math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(dl); cosc = math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(dl)
    c = np.arctan2(np.hypot(a, b), cosc); az = np.arctan2(a, b); return R * c * np.sin(az), R * c * np.cos(az), c


rows = []; lons = []; lats = []; xs = []; ys = []
for k in range(1, N_CIRCLES + 1):
    d_km = STEP_KM * k; bearing = (B0 + GOLDEN * k) % 360
    la_c, lo_c = destination(LAT0, LON0, bearing, d_km * 1000 / R)
    az = np.arange(0, 361.0, 1.0)
    la, lo = destination(float(la_c), float(lo_c), az, RHO)
    x, y, c = aeqd(lo, la); xc, yc, cc = aeqd(float(lo_c), float(la_c))
    xc, yc, cc = float(xc), float(yc), float(cc); ur = np.array([xc, yc]) / math.hypot(xc, yc); ut = np.array([-ur[1], ur[0]])
    q = np.column_stack([x, y]); radial = q @ ur; tang = q @ ut
    rad_ext, tan_ext = float(radial.max() - radial.min()), float(tang.max() - tang.min())
    rows.append(dict(k=k, distance_km=round(math.hypot(xc, yc) / 1000, 3), bearing_deg=round((math.degrees(math.atan2(xc, yc)) + 360) % 360, 3), centre_lat=round(float(la_c), 5), centre_lon=round(float(lo_c), 5),
                     angular_distance_rad=round(cc, 5), radial_extent_km=round(rad_ext / 1000, 1), tangential_extent_km=round(tan_ext / 1000, 1), measured_stretch=round(tan_ext / rad_ext, 3), theory_stretch_c_over_sin_c=round(cc / math.sin(cc), 3)))
    lons.append(lo); lats.append(la); xs.append(x); ys.append(y)
np.savez_compressed(DATA / 'circles.npz', lon=np.array(lons), lat=np.array(lats), x=np.array(xs), y=np.array(ys))
with open(DATA / 'circles.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
log = {'circle_radius_km': RADIUS_KM, 'circles': N_CIRCLES, 'first_distance_km': STEP_KM, 'step_km': STEP_KM, 'bearing_start_deg': B0, 'bearing_turn_deg': GOLDEN, 'points_per_circle': 361, 'sphere_radius_m': R, 'centre': P['centre'], 'rim_km': P['rim_km'],
       'largest_stretch_measured': max(r['measured_stretch'] for r in rows), 'smallest_stretch_measured': min(r['measured_stretch'] for r in rows), 'inputs': {n: {'sha256': h} for n, h in SHA.items()}}
(DATA / 'video_data_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
for r in rows: print(r)
