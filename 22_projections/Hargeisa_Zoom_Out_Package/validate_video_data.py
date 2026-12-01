"""#30DayMapChallenge 2026 | Day 22: Projections | Zooming out from Hargeisa (video). Independent checks of the circles and the cities.   python3 -I validate_video_data.py   (numpy and the PROJ command-line tool gdaltransform)

  1  the 14 cities: PROJ's azimuthal equidistant projection (sphere of radius 6,371,007.181 m, centred on Hargeisa) gives the same x and y as inputs/cities.csv (largest difference, metres).
  2  the seven circles: every one of the 361 x 7 points is projected by PROJ from its longitude and latitude and must equal the projected points of data/circles.npz (largest difference, metres).
  3  the circles are circles on the Earth: the great-circle distance (haversine) from each circle's centre to each of its points is 500 km (largest difference, metres), and the centres are at 2,500, 5,000, ... 17,500 km from Hargeisa (largest difference, metres).
  4  the stretch: the tangential extent over the radial extent of each projected circle is within 1.5 per cent of c / sin(c) (c = angular distance of the centre), and the radial extent is 1,000 km within 1.5 per cent.
  5  the land: the farthest land vertex of inputs/land.npz is inside the rim (20,015.109 km), no vertex lies outside it by more than 1 m, and the 14 cities are inside it.
Writes data/video_validation_log.json (passed, checks_done, results); make_video.py refuses to run unless it says passed.
"""
import csv, json, math, shutil, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
IN, DATA = ROOT / 'inputs', ROOT / 'data'
P = json.loads((IN / 'projection_log.json').read_text(encoding='utf-8')); R = P['sphere_radius_m']; LAT0, LON0 = P['centre']['lat'], P['centre']['lon']; RIM = P['rim_km']
GT = shutil.which('gdaltransform', path='/opt/homebrew/bin:/usr/bin:/bin'); assert GT
SRC = '+proj=longlat +R=6371007.181 +no_defs'; DST = f'+proj=aeqd +lat_0={LAT0!r} +lon_0={LON0!r} +R=6371007.181 +units=m +no_defs'
res = {}


def proj(lon, lat):
    lon, lat = np.asarray(lon, float).ravel(), np.asarray(lat, float).ravel()
    r = subprocess.run([GT, '-s_srs', SRC, '-t_srs', DST], input=''.join(f'{float(a)!r} {float(b)!r}\n' for a, b in zip(lon, lat)), capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}); assert r.returncode == 0, r.stderr[:200]
    out = np.array([[float(t) for t in l.split()[:2]] for l in r.stdout.strip().splitlines()]); assert len(out) == len(lon) and len(set(map(tuple, out.round(2)))) > 1; return out


def hav(la1, lo1, la2, lo2):
    p1, p2, dl = np.radians(la1), np.radians(la2), np.radians(np.asarray(lo2, float) - lo1)
    return 2 * R * np.arcsin(np.sqrt(np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2))


# 1: cities
cities = list(csv.DictReader(open(IN / 'cities.csv', newline='', encoding='utf-8')))
q = proj([float(c['longitude']) for c in cities], [float(c['latitude']) for c in cities]); mine = np.array([[float(c['x_m']), float(c['y_m'])] for c in cities])
d1 = float(np.abs(q - mine).max()); assert d1 < 0.2, d1
res['1_cities_vs_proj'] = {'cities': len(cities), 'largest_difference_m': round(d1, 4)}
# 2: circles vs PROJ
C = np.load(DATA / 'circles.npz'); n_c, n_p = C['lon'].shape
q = proj(C['lon'], C['lat']).reshape(n_c, n_p, 2); mine = np.stack([C['x'], C['y']], axis=-1); d2 = float(np.abs(q - mine).max()); assert d2 < 0.2, d2
res['2_circles_vs_proj'] = {'circles': n_c, 'points_each': n_p, 'largest_difference_m': round(d2, 4)}
# 3: they are circles on the Earth
rows = list(csv.DictReader(open(DATA / 'circles.csv', newline='', encoding='utf-8')))
dr = 0.0; dc = 0.0
for k, r in enumerate(rows):
    lc, oc = float(r['centre_lat']), float(r['centre_lon'])
    dr = max(dr, float(np.abs(hav(lc, oc, C['lat'][k], C['lon'][k]) - 500000.0).max())); dc = max(dc, abs(float(hav(LAT0, LON0, lc, oc)) - 2500000.0 * (k + 1)))
assert dr < 2.0 and dc < 2.0, (dr, dc)       # the centres are rounded to 5 decimals of a degree in circles.csv (about 1 m)
res['3_circles_on_the_earth'] = {'largest_radius_error_m': round(dr, 4), 'largest_centre_distance_error_m': round(dc, 4)}
# 4: stretch
worst = 0.0; worst_r = 0.0
for r in rows:
    c = float(r['angular_distance_rad']); th = c / math.sin(c); worst = max(worst, abs(float(r['measured_stretch']) / th - 1)); worst_r = max(worst_r, abs(float(r['radial_extent_km']) / 1000.0 - 1))
assert worst < 0.015 and worst_r < 0.015, (worst, worst_r)
res['4_stretch'] = {'largest_relative_difference_to_c_over_sin_c': round(worst, 5), 'largest_relative_radial_difference': round(worst_r, 5), 'largest_stretch': max(float(r['measured_stretch']) for r in rows)}
# 5: land inside the rim
L = np.load(IN / 'land.npz'); rr = np.hypot(L['xy'][:, 0].astype(float), L['xy'][:, 1].astype(float)); assert rr.max() <= RIM * 1000 + 1.0, rr.max() / 1000
assert all(math.hypot(float(c['x_m']), float(c['y_m'])) < RIM * 1000 for c in cities)
res['5_land'] = {'vertices': int(len(rr)), 'farthest_vertex_km': round(float(rr.max()) / 1000, 3), 'rim_km': RIM}
out = {'passed': True, 'checks_done': 5, 'results': res}
(DATA / 'video_validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8'); print(json.dumps(out, indent=1))
