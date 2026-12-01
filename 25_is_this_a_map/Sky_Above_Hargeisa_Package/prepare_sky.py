"""#30DayMapChallenge 2026 | Day 25: Is this a map? | The sky above Hargeisa: place the stars, constellation lines, boundaries and names in the sky of Hargeisa at one moment and project them. No network.   python -I prepare_sky.py

Reads (SHA-256 asserted)
  downloads/d3_celestial*/   Olaf Frohn's d3-celestial data at one commit (BSD 3-clause): stars.6.json (5,044 stars to magnitude 6, XHIP/Hipparcos, J2000, with HIP number, magnitude and B-V), starnames.json, constellations.json (names and label positions),
                             constellations.lines.json (the lines), constellations.bounds.json (the boundaries of Davenhall and Leggett 1989). Longitude in these files is right ascension in degrees folded to -180...180 (0..12 h = 0..180, 12..24 h = -180..0).
  downloads/natural_earth/   Natural Earth 1:10m populated places (the same file as Days 12, 22 and 24) for the position of Hargeisa, 9.560022 N 44.065310 E.
The moment: 25 November 2026, 17:00:00 UTC = 20:00 East Africa Time (UTC+3, no daylight saving), the day of the challenge. What is done, in order:
  1. Julian day of the moment (Meeus, Astronomical Algorithms, ch. 7); TT = UTC + 69.184 s (TAI - UTC = 37 s, TT = TAI + 32.184 s); UT1 is taken as UTC (the difference is under 0.9 s, 0.004 degrees of sidereal time).
  2. Greenwich mean sidereal time (Meeus 12.4); local sidereal time = that + east longitude. The nutation (under 20 arcseconds) is not applied.
  3. Positions J2000 -> of the date with the IAU 1976 precession angles zeta, z, theta (Meeus 21.2 and 21.4). Proper motion since J2000 is not applied (the positions are already J2000 values; the largest proper motion among these stars moves a star by about 0.02 degrees in 27 years,
     0.001 inch on the chart). Aberration (under 21 arcseconds) is not applied.
  4. Hour angle H = LST - right ascension; the local east, north and up components of each direction: E = -cos(dec) sin H, N = sin(dec) cos(lat) - cos(dec) cos H sin(lat), U = sin(dec) sin(lat) + cos(dec) cos H cos(lat); altitude = asin U, azimuth = atan2(E, N) from north through east.
     Atmospheric refraction (about half a degree at the horizon) is not applied; only what is above the geometric horizon (altitude > 0) is kept.
  5. The chart is an azimuthal equidistant projection centred on the zenith: radius = (90 - altitude) / 90 of the horizon radius, north up, east LEFT (you look up): x = -r sin(azimuth), y = r cos(azimuth).
  6. Lines and boundaries: each segment is cut along its great circle into steps of at most 0.5 degree (lines) or 1 degree (boundaries), and the parts below the horizon are cut off at the horizon.
  7. The celestial equator and the ecliptic (obliquity of the date) are made the same way.
Writes data/stars_above_horizon.csv, data/sky_geometry.npz, data/constellation_labels.csv, data/sky_log.json.
Tools: ogr2ogr from the GDAL command-line tools on PATH (for the Natural Earth places); numpy.
"""
import csv, hashlib, json, math, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads', ROOT / 'data'
F = {'stars': DL / 'd3_celestial' / 'stars.6.json', 'names': DL / 'd3_celestial_names' / 'starnames.json', 'cons': DL / 'd3_celestial_constellations' / 'constellations.json', 'lines': DL / 'd3_celestial_lines' / 'constellations.lines.json',
     'bounds': DL / 'd3_celestial_bounds' / 'constellations.bounds.json', 'places': DL / 'natural_earth' / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip'}
SHA = {'stars': '0297b8fa3adfbce1dc26566f61c4abcc1df4f29c6a28729ca06b56d1c6d25602', 'names': '19c84bc885f8a97c3b8e1f6a380084c575a9758dedfe35256e911a823ec3a695', 'cons': 'ab4ae692027cbc042c0d6791a84456a65eb7c55656107fd00c58ff6e55d4d8b2', 'lines': '294f66bef5d5cf50b1e17f16d2efa1d97a15131612c68dd935adef6e7373e13c',
       'bounds': 'f2e2687af6b20b24567879f838c21874d412efcc93ecc1966be07e78431cc196', 'places': '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for k, p in F.items(): assert sha(p) == SHA[k], f'{p.name} is not the file this package was built from'
OGR = shutil.which('ogr2ogr', path='/opt/homebrew/bin:/usr/bin:/bin'); assert OGR, 'ogr2ogr (GDAL command-line tools) is needed'
UTC = (2026, 11, 25, 17, 0, 0.0); EAT = 3.0
TT_MINUS_UTC_S = 69.184
STEP_LINES, STEP_BOUNDS = 0.5, 1.0
DEG = math.pi / 180.0


def places_hargeisa():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / 'p.csv'
        r = subprocess.run([OGR, '-q', '-f', 'CSV', str(out), f"/vsizip/{F['places']}/ne_10m_populated_places_simple.shp", '-select', 'name,adm0_a3,latitude,longitude'], capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'GDAL_PAM_ENABLED': 'NO'}); assert r.returncode == 0, r.stderr[:300]
        rows = [r_ for r_ in csv.DictReader(open(out, newline='', encoding='utf-8')) if r_['name'] == 'Hargeisa']
    assert len(rows) == 1, rows; return float(rows[0]['latitude']), float(rows[0]['longitude'])


def julian_day(y, m, d, hour=0.0):
    """Meeus ch. 7, Gregorian calendar; d is the day of the month."""
    if m <= 2: y -= 1; m += 12
    a = y // 100; b = 2 - a + a // 4
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + hour / 24.0 + b - 1524.5


def gmst_deg(jd):
    t = (jd - 2451545.0) / 36525.0
    return (280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * t * t - t ** 3 / 38710000.0) % 360.0


def precession_angles(t):
    """zeta, z, theta in degrees, IAU 1976, t in Julian centuries of TT since J2000 (Meeus 21.2)."""
    zeta = (2306.2181 * t + 0.30188 * t * t + 0.017998 * t ** 3) / 3600.0; z = (2306.2181 * t + 1.09468 * t * t + 0.018203 * t ** 3) / 3600.0; theta = (2004.3109 * t - 0.42665 * t * t - 0.041833 * t ** 3) / 3600.0
    return zeta, z, theta


def precess(ra_deg, dec_deg, t):
    """J2000 -> mean equator and equinox of the date (Meeus 21.4); degrees in, degrees out."""
    zeta, z, theta = (v * DEG for v in precession_angles(t)); ra0, d0 = np.asarray(ra_deg) * DEG, np.asarray(dec_deg) * DEG
    a = np.cos(d0) * np.sin(ra0 + zeta); b = math.cos(theta) * np.cos(d0) * np.cos(ra0 + zeta) - math.sin(theta) * np.sin(d0); c = math.sin(theta) * np.cos(d0) * np.cos(ra0 + zeta) + math.cos(theta) * np.sin(d0)
    return (np.arctan2(a, b) / DEG + z / DEG) % 360.0, np.arcsin(np.clip(c, -1, 1)) / DEG


def horizontal(ra_deg, dec_deg, lst_deg, lat_deg):
    """Altitude and azimuth (from north through east), degrees, for coordinates of the date."""
    h = (lst_deg - np.asarray(ra_deg)) * DEG; d = np.asarray(dec_deg) * DEG; ph = lat_deg * DEG
    e = -np.cos(d) * np.sin(h); n = np.sin(d) * math.cos(ph) - np.cos(d) * np.cos(h) * math.sin(ph); u = np.sin(d) * math.sin(ph) + np.cos(d) * np.cos(h) * math.cos(ph)
    return np.arcsin(np.clip(u, -1, 1)) / DEG, np.arctan2(e, n) / DEG % 360.0


def disc_xy(alt, az):
    r = (90.0 - np.asarray(alt)) / 90.0; a = np.asarray(az) * DEG
    return -r * np.sin(a), r * np.cos(a)


def unit(lon_deg, lat_deg):
    lo, la = np.asarray(lon_deg) * DEG, np.asarray(lat_deg) * DEG; return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)


def arc_points(v, step_deg):
    """Points along the great-circle arcs that join consecutive unit vectors v (n, 3), at most step_deg apart; the first point of every arc is included, and the last vertex at the end."""
    out = []
    for a, b in zip(v[:-1], v[1:]):
        w = math.acos(max(-1.0, min(1.0, float(a @ b))))
        if w < 1e-9: continue
        k = max(1, int(math.ceil(w / (step_deg * DEG)))); t = np.arange(k) / k
        out.append((np.sin((1 - t) * w)[:, None] * a + np.sin(t * w)[:, None] * b) / math.sin(w))
    out.append(v[-1:]); return np.concatenate(out)


def horizon_runs(pts, lst, lat):
    """Cut a dense polyline of unit vectors (equatorial coordinates of the date) at the horizon: a list of (altitude, azimuth) arrays above it, with the crossing points interpolated."""
    ra = np.arctan2(pts[:, 1], pts[:, 0]) / DEG % 360.0; dec = np.arcsin(np.clip(pts[:, 2], -1, 1)) / DEG; alt, az = horizontal(ra, dec, lst, lat)
    runs, cur = [], []
    for i in range(len(pts)):
        if alt[i] >= 0:
            if not cur and i > 0 and alt[i - 1] < 0: cur.append(cross(pts[i - 1], pts[i], alt[i - 1], alt[i], lst, lat))
            cur.append((alt[i], az[i]))
        else:
            if cur:
                cur.append(cross(pts[i - 1], pts[i], alt[i - 1], alt[i], lst, lat)); runs.append(np.array(cur)); cur = []
    if cur: runs.append(np.array(cur))
    return [r for r in runs if len(r) >= 2]


def cross(p, q, a_p, a_q, lst, lat):
    """The point where the arc p-q crosses altitude 0 (linear in altitude, the arcs are at most 1 degree long); returns (altitude 0, azimuth)."""
    f = (0.0 - a_p) / (a_q - a_p); v = (1 - f) * p + f * q; v /= np.linalg.norm(v)
    ra = math.atan2(v[1], v[0]) / DEG % 360.0; dec = math.asin(max(-1.0, min(1.0, v[2]))) / DEG; alt, az = horizontal(ra, dec, lst, lat); return (0.0, float(az))


def pack(runs):
    xy = [np.column_stack(disc_xy(r[:, 0], r[:, 1])) for r in runs]
    return (np.concatenate(xy) if xy else np.zeros((0, 2))), np.concatenate([[0], np.cumsum([len(a) for a in xy])]).astype(np.int64)


# ---- the place and the moment
LAT, LON = places_hargeisa()
JD_UTC = julian_day(*UTC[:3], hour=UTC[3] + UTC[4] / 60.0 + UTC[5] / 3600.0); JD_TT = JD_UTC + TT_MINUS_UTC_S / 86400.0; T = (JD_TT - 2451545.0) / 36525.0
GMST = gmst_deg(JD_UTC); LST = (GMST + LON) % 360.0; ZETA, Z, THETA = precession_angles(T)
EPS = 23.439291111 - 0.0130042 * T                                                   # mean obliquity of the date (degrees; Meeus 22.2, first term)

# ---- stars
stars = json.loads(F['stars'].read_text(encoding='utf-8'))['features']; names = json.loads(F['names'].read_text(encoding='utf-8'))
hip = np.array([int(s['id']) for s in stars]); mag = np.array([float(s['properties']['mag']) for s in stars]); bv = np.array([float(s['properties']['bv']) if s['properties']['bv'] not in ('', None) else np.nan for s in stars])
lon = np.array([s['geometry']['coordinates'][0] for s in stars]); lat_ = np.array([s['geometry']['coordinates'][1] for s in stars]); ra0 = lon % 360.0
assert len(set(hip.tolist())) == len(hip) == 5044 and mag.max() <= 6.0 and mag.min() < -1.4
ra_d, dec_d = precess(ra0, lat_, T); alt, az = horizontal(ra_d, dec_d, LST, LAT); sx, sy = disc_xy(alt, az); up = alt > 0
proper = {int(k): v['name'].strip() for k, v in names.items() if v.get('name', '').strip()}
DATA.mkdir(exist_ok=True)
with open(DATA / 'stars_above_horizon.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['hip', 'name', 'mag', 'bv', 'ra_j2000_deg', 'dec_j2000_deg', 'ra_of_date_deg', 'dec_of_date_deg', 'altitude_deg', 'azimuth_deg', 'x', 'y'])
    for i in np.nonzero(up)[0]:
        w.writerow([hip[i], proper.get(int(hip[i]), ''), f'{mag[i]:.2f}', '' if np.isnan(bv[i]) else f'{bv[i]:.3f}', f'{ra0[i]:.5f}', f'{lat_[i]:.5f}', f'{ra_d[i]:.5f}', f'{dec_d[i]:.5f}', f'{alt[i]:.4f}', f'{az[i]:.4f}', f'{sx[i]:.6f}', f'{sy[i]:.6f}'])

# ---- constellation lines and boundaries, cut at the horizon
lines = json.loads(F['lines'].read_text(encoding='utf-8'))['features']; bounds = json.loads(F['bounds'].read_text(encoding='utf-8'))['features']; cons = json.loads(F['cons'].read_text(encoding='utf-8'))['features']
assert len(lines) == len(bounds) == len(cons) == 89 and len({f['id'] for f in cons}) == 88
def equ_of_date(vlonlat):
    ra, dec = precess(vlonlat[:, 0] % 360.0, vlonlat[:, 1], T); return unit(ra, dec)
line_runs, line_ids, n_line_segments = [], [], 0
for f in lines:
    for part in f['geometry']['coordinates']:
        v = equ_of_date(np.array(part, dtype=float)); n_line_segments += len(part) - 1
        for r in horizon_runs(arc_points(v, STEP_LINES), LST, LAT): line_runs.append(r); line_ids.append(f['id'])
bound_runs, bound_ids = [], []
for f in bounds:
    ring = np.array(f['geometry']['coordinates'][0], dtype=float); assert np.allclose(ring[0], ring[-1]) or True
    v = equ_of_date(ring)
    if not np.allclose(v[0], v[-1]): v = np.concatenate([v, v[:1]])
    for r in horizon_runs(arc_points(v, STEP_BOUNDS), LST, LAT): bound_runs.append(r); bound_ids.append(f['id'])
# celestial equator and ecliptic (coordinates of the date already)
lam = np.linspace(0, 360, 721); eq_v = unit(lam, np.zeros_like(lam)); ecl_v = np.stack([np.cos(lam * DEG), np.sin(lam * DEG) * math.cos(EPS * DEG), np.sin(lam * DEG) * math.sin(EPS * DEG)], axis=-1)
eq_runs = horizon_runs(eq_v, LST, LAT); ecl_runs = horizon_runs(ecl_v, LST, LAT)
# constellation names at the label positions of the file
cl = []
for f in cons:
    lo, la = f['geometry']['coordinates']; rd, dd = precess(np.array([lo % 360.0]), np.array([la]), T); a_, z_ = horizontal(rd, dd, LST, LAT); x_, y_ = disc_xy(a_, z_)
    cl.append((f['id'], f['properties']['name'], lo % 360.0, la, float(a_[0]), float(z_[0]), float(x_[0]), float(y_[0])))
with open(DATA / 'constellation_labels.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['id', 'name', 'label_ra_j2000_deg', 'label_dec_j2000_deg', 'label_altitude_deg', 'label_azimuth_deg', 'x', 'y'])
    for r in cl: w.writerow([r[0], r[1], f'{r[2]:.4f}', f'{r[3]:.4f}', f'{r[4]:.4f}', f'{r[5]:.4f}', f'{r[6]:.6f}', f'{r[7]:.6f}'])
lxy, loff = pack(line_runs); bxy, boff = pack(bound_runs); exy, eoff = pack(eq_runs); cxy, coff = pack(ecl_runs)
np.savez_compressed(DATA / 'sky_geometry.npz', line_xy=lxy, line_off=loff, line_id=np.array(line_ids), bound_xy=bxy, bound_off=boff, bound_id=np.array(bound_ids), equator_xy=exy, equator_off=eoff, ecliptic_xy=cxy, ecliptic_off=coff)

# ---- a few facts for the log
order = np.argsort(mag); bright_up = [i for i in order if up[i]][:14]
zen_ra, zen_dec = LST, LAT; dz = np.degrees(np.arccos(np.clip(np.sin(dec_d * DEG) * math.sin(zen_dec * DEG) + np.cos(dec_d * DEG) * math.cos(zen_dec * DEG) * np.cos((ra_d - zen_ra) * DEG), -1, 1))); nz = int(np.argmin(dz))
log = {'place': {'name': 'Hargeisa', 'lat': LAT, 'lon': LON, 'source': "Natural Earth 1:10m populated places (the same point as Days 22 and 24)"}, 'moment_utc': '2026-11-25T17:00:00Z', 'moment_local': '2026-11-25 20:00 East Africa Time (UTC+3)', 'jd_utc': JD_UTC, 'jd_tt': JD_TT, 't_centuries_tt_since_j2000': T,
       'gmst_deg': GMST, 'lst_deg': LST, 'lst_hours': LST / 15.0, 'precession_zeta_z_theta_deg': [ZETA, Z, THETA], 'obliquity_deg': EPS, 'stars_in_file': int(len(hip)), 'stars_above_horizon': int(up.sum()), 'stars_below_horizon': int((~up).sum()),
       'stars_above_horizon_by_magnitude': {f'{lo}..{lo + 1}': int(((mag >= lo) & (mag < lo + 1) & up).sum()) for lo in range(-2, 6)} | {'6.0': int(((mag == 6.0) & up).sum())},
       'brightest_above_horizon': [{'hip': int(hip[i]), 'name': proper.get(int(hip[i]), ''), 'mag': float(mag[i]), 'altitude_deg': round(float(alt[i]), 2), 'azimuth_deg': round(float(az[i]), 2)} for i in bright_up],
       'zenith': {'ra_of_date_deg': zen_ra, 'dec_of_date_deg': zen_dec, 'nearest_star': {'hip': int(hip[nz]), 'name': proper.get(int(hip[nz]), ''), 'mag': float(mag[nz]), 'distance_deg': round(float(dz[nz]), 2)}},
       'lines': {'constellations': len(lines), 'segments_in_file': n_line_segments, 'runs_above_horizon': len(line_runs)}, 'bounds': {'polygons': len(bounds), 'runs_above_horizon': len(bound_runs)},
       'constellation_labels_above_horizon': int(sum(1 for r in cl if r[4] > 0)), 'steps_deg': {'lines': STEP_LINES, 'bounds': STEP_BOUNDS}, 'tt_minus_utc_s': TT_MINUS_UTC_S}
(DATA / 'sky_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('place', 'moment_local', 'jd_utc', 'gmst_deg', 'lst_hours', 'precession_zeta_z_theta_deg', 'stars_above_horizon', 'stars_above_horizon_by_magnitude', 'zenith', 'lines', 'bounds', 'constellation_labels_above_horizon')}, indent=1))
for b in log['brightest_above_horizon']: print(b)
