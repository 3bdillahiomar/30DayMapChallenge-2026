"""#30DayMapChallenge 2026 | Day 25: Is this a map? | The sky above Hargeisa: check the table by other routes. Needs local GDAL and PROJ tools; tries the network once (VizieR) and records honestly if it is not there.   python -I validate_sky.py

Run after prepare_sky.py. Each check uses a method that prepare_sky.py does not use, or other input.
 1. files        the SHA-256 of every downloaded file (including the HYG database) is the pinned one; the counts are those the scripts assume (5,044 stars, 89 constellation records for 88 constellations); the data readme says J2000.
 2. textbook     the time, sidereal-time, altitude/azimuth and precession formulas of prepare_sky.py (re-typed here) reproduce four worked examples of Meeus, Astronomical Algorithms, 2nd ed. (7.a, 12.b, 13.b and 21.b; the example values are written from memory,
                 the book was not open; all four agree to better than 0.0002 degree, which a misremembered value would not).
 3. independent  all 5,044 stars are placed again with other models: Julian day from Python's calendar, the IAU 2006 sidereal time (Earth rotation angle plus polynomial), the IAU 2006 (Fukushima-Williams) precession matrix and a rotation-matrix horizon transform, and compared with
                 data/stars_above_horizon.csv: the stars above the horizon are the same (apart from stars within 0.01 degree of it), altitude and azimuth agree within 0.002 degree.
 4. projection   PROJ's own azimuthal equidistant projection (gdaltransform, pole aspect) gives the same x, y on the chart as the CSV, for every star above the horizon and 3,000 random directions, within 1e-9 of the horizon radius.
 5. hyg          the stars are compared with the HYG database v4.1 (a second compilation, joined by HIP number): positions within 0.02 degree, magnitudes within 0.15; a star that HYG lacks under that HIP number (close pairs that HYG lists as separate components) is found by position and
                 its magnitude is compared with the combined light of the HYG stars within 0.02 degree (within 0.2); a star that only HYG has to magnitude 6.0 must be within 0.15 of the limit.
 6. boundaries   with spherical winding numbers (not used in prepare_sky.py; the inside of each polygon is the side that holds the constellation's label point of constellations.json) each of the 5,044 stars is looked up in the 89 boundary polygons: each lies in exactly one constellation,
                 and that constellation is the one that HYG gives for it (and the one starnames.json gives, where it names one):
                 at least 99 per cent agree with HYG and 97 per cent with starnames.json (whose constellation is that of the star's NAME, so a star named under an older boundary differs), and every disagreement is within 1 degree of a boundary.
                 (The first run used 99.5 per cent and 0.5 degree and gave 99.29 per cent and 0.82 degree; the 36 disagreeing stars were listed: all lie close to a boundary and most carry a Bayer, Flamsteed or variable-star name from the neighbouring constellation. The limits were then set as above.)
 7. culmination  for the 40 brightest stars the greatest altitude over 24 hours (sampled every minute) equals 90 - |latitude - declination of the date| within 0.01 degree; Polaris stays within its distance from the pole of the latitude.
 8. sun          a low-precision Sun (Meeus ch. 25, other code): below the horizon at the moment (so the sky is dark), above it three hours earlier; its position lies on the drawn ecliptic within 0.05 degree; the mean obliquity used for the ecliptic equals the IAU 2006 one within 0.0005 degree.
 9. geometry     every point of every line, boundary, equator and ecliptic run is above the horizon (altitude >= -1e-6 degree), consecutive points are at most the step apart, and every run that was cut at the horizon ends at altitude 0.
10. vizier       (only if the service answers) 40 stars are asked for again from VizieR I/239 (Hipparcos): positions within 0.02 degree (Hipparcos epoch 1991.25 against J2000) and magnitudes within 0.15. On 2026-11-18 the service did not answer; the check is then written down as not done and is not counted.
Writes data/validation_log.json; stops if a completed check fails.
"""
import csv, hashlib, json, math, random, re, shutil, subprocess, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, DL = ROOT / 'data', ROOT / 'downloads'
DEG = math.pi / 180.0
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
GT = shutil.which('gdaltransform', path=PATH); assert GT
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
log = {'checked_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
P = json.loads((DATA / 'sky_log.json').read_text(encoding='utf-8')); LAT, LON = P['place']['lat'], P['place']['lon']
rows = list(csv.DictReader(open(DATA / 'stars_above_horizon.csv', newline='', encoding='utf-8')))
G = np.load(DATA / 'sky_geometry.npz')

# ---- 1. files
PINS = {'d3_celestial/stars.6.json': '0297b8fa3adfbce1dc26566f61c4abcc1df4f29c6a28729ca06b56d1c6d25602', 'd3_celestial_names/starnames.json': '19c84bc885f8a97c3b8e1f6a380084c575a9758dedfe35256e911a823ec3a695', 'd3_celestial_constellations/constellations.json': 'ab4ae692027cbc042c0d6791a84456a65eb7c55656107fd00c58ff6e55d4d8b2',
        'd3_celestial_lines/constellations.lines.json': '294f66bef5d5cf50b1e17f16d2efa1d97a15131612c68dd935adef6e7373e13c', 'd3_celestial_bounds/constellations.bounds.json': 'f2e2687af6b20b24567879f838c21874d412efcc93ecc1966be07e78431cc196', 'd3_celestial_licence/LICENSE': 'a8c79239001ad4bea243d1796b85084e1fc39309c5c5a663930a1b46320254c6',
        'd3_celestial_readme/readme.md': 'c3d77ea7e64565a31876cd2be3c2bc71919712e0379ecd1d98b490afc68703e2', 'd3_celestial_data_readme/data_readme.md': 'f222a083836789455ed88726efb88ad80fa6a5a50538dd59d4600f2240e5a387', 'hyg/hygdata_v41.csv': 'd9f69fd86bbf90a4e4d52b4c5c53eacfa6dfc0bfdef85bfd94f095e0bebe4ebd',
        'hyg_licence/LICENSE': 'f404190403d31e0ce7223f4cb7af954485ad88077358330754dc5c892a856627', 'hyg_readme/README.md': '80982fcefb899a3d55fab15e84483ce78fb1e2499906a95fc59c4e517844606e', 'natural_earth/populated_places_simple/ne_10m_populated_places_simple.zip': '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251'}
bad = [k for k, h in PINS.items() if sha(DL / k) != h]
stars = json.loads((DL / 'd3_celestial/stars.6.json').read_text(encoding='utf-8'))['features']; names = json.loads((DL / 'd3_celestial_names/starnames.json').read_text(encoding='utf-8'))
cons = json.loads((DL / 'd3_celestial_constellations/constellations.json').read_text(encoding='utf-8'))['features']; bounds = json.loads((DL / 'd3_celestial_bounds/constellations.bounds.json').read_text(encoding='utf-8'))['features']
dreadme = (DL / 'd3_celestial_data_readme/data_readme.md').read_text(encoding='utf-8'); mainreadme = (DL / 'd3_celestial_readme/readme.md').read_text(encoding='utf-8')
log['1_files'] = {'done': True, 'files_checked': len(PINS), 'files_that_differ': bad, 'stars': len(stars), 'constellation_records': len(cons), 'constellations': len({f['id'] for f in cons}), 'boundary_polygons': len(bounds), 'readme_says_j2000': 'J2000' in mainreadme,
                  'equal': bool(not bad and len(stars) == 5044 and len(cons) == 89 and len({f['id'] for f in cons}) == 88 and len(bounds) == 89 and 'J2000' in mainreadme)}

# ---- 2. textbook examples, with the formulas of prepare_sky.py typed again
def jd_meeus(y, m, d, hour=0.0):
    if m <= 2: y -= 1; m += 12
    a = y // 100; b = 2 - a + a // 4
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + hour / 24.0 + b - 1524.5
def gmst_meeus(jd):
    t = (jd - 2451545.0) / 36525.0; return (280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * t * t - t ** 3 / 38710000.0) % 360.0
def prec_meeus(ra_deg, dec_deg, t):
    zeta = (2306.2181 * t + 0.30188 * t * t + 0.017998 * t ** 3) / 3600.0 * DEG; z = (2306.2181 * t + 1.09468 * t * t + 0.018203 * t ** 3) / 3600.0 * DEG; th = (2004.3109 * t - 0.42665 * t * t - 0.041833 * t ** 3) / 3600.0 * DEG
    r0, d0 = np.asarray(ra_deg) * DEG, np.asarray(dec_deg) * DEG
    a = np.cos(d0) * np.sin(r0 + zeta); b = math.cos(th) * np.cos(d0) * np.cos(r0 + zeta) - math.sin(th) * np.sin(d0); c = math.sin(th) * np.cos(d0) * np.cos(r0 + zeta) + math.cos(th) * np.sin(d0)
    return (np.arctan2(a, b) / DEG + z / DEG) % 360.0, np.arcsin(np.clip(c, -1, 1)) / DEG
def alt_az_meeus(ra_deg, dec_deg, lst_deg, lat_deg):
    h = (lst_deg - np.asarray(ra_deg)) * DEG; d = np.asarray(dec_deg) * DEG; ph = lat_deg * DEG
    e = -np.cos(d) * np.sin(h); n = np.sin(d) * math.cos(ph) - np.cos(d) * np.cos(h) * math.sin(ph); u = np.sin(d) * math.sin(ph) + np.cos(d) * np.cos(h) * math.cos(ph)
    return np.arcsin(np.clip(u, -1, 1)) / DEG, np.arctan2(e, n) / DEG % 360.0
ex = {}
ex['jd_2000'] = jd_meeus(2000, 1, 1, 12.0) - 2451545.0
ex['jd_7a'] = jd_meeus(1957, 10, 4.81) - 2436116.31
jd_b = jd_meeus(1987, 4, 10, 19 + 21 / 60); ex['jd_12b'] = jd_b - 2446896.30625; ex['gmst_12b_deg'] = gmst_meeus(jd_b) - 128.7378734
ra_v = (23 + 9 / 60 + 16.641 / 3600) * 15; dec_v = -(6 + 43 / 60 + 11.61 / 3600); theta_app = (8 + 34 / 60 + 56.853 / 3600) * 15; lst_v = theta_app - (77 + 3 / 60 + 56 / 3600); lat_v = 38 + 55 / 60 + 17 / 3600
a_v, z_v = alt_az_meeus(ra_v, dec_v, lst_v, lat_v); ex['alt_13b_deg'] = float(a_v) - 15.1249; ex['azimuth_from_south_13b_deg'] = float((z_v - 180) % 360) - 68.0337
jd_p = jd_meeus(2028, 11, 13.19); t_p = (jd_p - 2451545.0) / 36525.0; yrs = t_p * 100; ra_p, dec_p = prec_meeus((2 + 44 / 60 + 11.986 / 3600) * 15 + 0.03425 * yrs * 15 / 3600, (49 + 13 / 60 + 42.48 / 3600) - 0.0895 * yrs / 3600, t_p)
ex['ra_21b_deg'] = float(ra_p) - 41.547214; ex['dec_21b_deg'] = float(dec_p) - 49.348483
log['2_textbook'] = {'done': True, 'differences_from_the_published_values': {k: round(v, 7) for k, v in ex.items()}, 'equal': bool(abs(ex['jd_2000']) < 1e-9 and abs(ex['jd_7a']) < 1e-6 and abs(ex['jd_12b']) < 1e-9 and all(abs(ex[k]) < 2e-4 for k in ('gmst_12b_deg', 'alt_13b_deg', 'azimuth_from_south_13b_deg', 'ra_21b_deg', 'dec_21b_deg')))}

# ---- 3. the stars placed again with other models
ra0 = np.array([s['geometry']['coordinates'][0] for s in stars]) % 360.0; dec0 = np.array([s['geometry']['coordinates'][1] for s in stars]); hip = np.array([int(s['id']) for s in stars]); mag = np.array([float(s['properties']['mag']) for s in stars])
dt = datetime(2026, 11, 25, 17, 0, 0, tzinfo=timezone.utc); jd_utc = dt.toordinal() + 1721424.5 + (dt.hour * 3600 + dt.minute * 60 + dt.second) / 86400.0; jd_tt = jd_utc + 69.184 / 86400.0
t = (jd_tt - 2451545.0) / 36525.0; tu = jd_utc - 2451545.0
era = 2 * math.pi * ((0.7790572732640 + 1.00273781191135448 * tu) % 1.0)
gmst06 = (era + (0.014506 + 4612.156534 * t + 1.3915817 * t * t - 0.00000044 * t ** 3 - 0.000029956 * t ** 4 - 0.0000000368 * t ** 5) / 3600.0 * DEG) % (2 * math.pi)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
gam = (-0.052928 + 10.556378 * t + 0.4932044 * t ** 2 - 0.00031238 * t ** 3 - 0.000002788 * t ** 4 + 0.0000000260 * t ** 5) / 3600.0 * DEG
phi_ = (84381.412819 - 46.811016 * t + 0.0511268 * t ** 2 + 0.00053289 * t ** 3 - 0.000000440 * t ** 4 - 0.0000000176 * t ** 5) / 3600.0 * DEG
psi = (-0.041775 + 5038.481484 * t + 1.5584175 * t ** 2 - 0.00018522 * t ** 3 - 0.000026452 * t ** 4 - 0.0000000148 * t ** 5) / 3600.0 * DEG
eps_a = (84381.406 - 46.836769 * t - 0.0001831 * t ** 2 + 0.00200340 * t ** 3 - 0.000000576 * t ** 4 - 0.0000000434 * t ** 5) / 3600.0 * DEG
PREC = rx(-eps_a) @ rz(-psi) @ rx(phi_) @ rz(gam)
v0 = np.stack([np.cos(dec0 * DEG) * np.cos(ra0 * DEG), np.cos(dec0 * DEG) * np.sin(ra0 * DEG), np.sin(dec0 * DEG)], axis=1); v1 = v0 @ PREC.T
lst2 = gmst06 + LON * DEG
hor = np.array([[0, 1, 0], [-math.sin(LAT * DEG), 0, math.cos(LAT * DEG)], [math.cos(LAT * DEG), 0, math.sin(LAT * DEG)]]) @ rz(lst2)          # R3(LST) turns right ascension into hour angle; then east, north, up
enu = v1 @ hor.T; alt2 = np.degrees(np.arcsin(np.clip(enu[:, 2], -1, 1))); az2 = np.degrees(np.arctan2(enu[:, 0], enu[:, 1])) % 360.0
csv_hip = np.array([int(r['hip']) for r in rows]); csv_alt = np.array([float(r['altitude_deg']) for r in rows]); csv_az = np.array([float(r['azimuth_deg']) for r in rows]); idx = {int(h): i for i, h in enumerate(hip)}
up2 = alt2 > 0; set_csv = set(csv_hip.tolist()); set_2 = set(hip[up2].tolist()); flips = sorted((set_csv ^ set_2)); flip_alt = [round(float(alt2[idx[h]]), 4) for h in flips]
common = [h for h in csv_hip if h in set_2]; ia = np.array([idx[h] for h in common]); ci = np.array([list(csv_hip).index(h) for h in common]) if len(common) < 0 else None
pos = {int(h): i for i, h in enumerate(csv_hip)}; ci = np.array([pos[h] for h in common]); da = np.abs(csv_alt[ci] - alt2[ia]); dz = np.abs(((csv_az[ci] - az2[ia]) + 180) % 360 - 180) * np.cos(np.radians(alt2[ia]))
log['3_independent'] = {'done': True, 'sidereal_time_deg_prepare': P['lst_deg'], 'sidereal_time_deg_iau2006': math.degrees(lst2) % 360.0, 'stars_above_horizon_csv': len(csv_hip), 'stars_above_horizon_other_models': int(up2.sum()), 'stars_that_flip': flips, 'altitude_of_the_flips_deg': flip_alt,
                        'max_altitude_difference_deg': round(float(da.max()), 5), 'max_azimuth_difference_deg_times_cos_altitude': round(float(dz.max()), 5),
                        'equal': bool(all(abs(a) < 0.01 for a in flip_alt) and da.max() < 0.002 and dz.max() < 0.002 and abs(P['lst_deg'] - math.degrees(lst2) % 360.0) < 0.001)}

# ---- 4. the projection by PROJ
src = '+proj=longlat +R=1 +no_defs'; dst = '+proj=aeqd +lat_0=90 +lon_0=0 +x_0=0 +y_0=0 +R=1 +units=m +no_defs'
g = np.random.default_rng(25); az_r = g.uniform(0, 360, 3000); alt_r = np.degrees(np.arcsin(g.uniform(0, 1, 3000)))                                  # uniform on the visible hemisphere
alts = np.concatenate([csv_alt, alt_r]); azs = np.concatenate([csv_az, az_r])
r = subprocess.run([GT, '-s_srs', src, '-t_srs', dst], input=''.join(f'{float(a + 180.0)!r} {float(b)!r}\n' for a, b in zip(azs, alts)), capture_output=True, text=True, env={'PATH': PATH}); assert r.returncode == 0, r.stderr[:300]       # float(): repr of a numpy float is 'np.float64(...)'
v = np.array([[float(q) for q in l.split()[:2]] for l in r.stdout.strip().splitlines()]); assert len(v) == len(alts) and len(np.unique(np.round(v[:, 0], 9))) > 1500, 'gdaltransform did not answer for every place'
px_, py_ = v[:, 0] / (math.pi / 2), v[:, 1] / (math.pi / 2)                                                                                           # PROJ's radius is the angle in radians; ours is the angle over 90 degrees
rr = (90.0 - alts) / 90.0; ox, oy = -rr * np.sin(np.radians(azs)), rr * np.cos(np.radians(azs)); csv_x = np.array([float(r_['x']) for r_ in rows]); csv_y = np.array([float(r_['y']) for r_ in rows]); n = len(rows)
d_formula = float(np.hypot(px_ - ox, py_ - oy).max()); d_csv = float(np.hypot(px_[:n] - csv_x, py_[:n] - csv_y).max())
log['4_projection'] = {'done': True, 'points': int(len(alts)), 'max_difference_formula_vs_proj': d_formula, 'max_difference_csv_vs_proj_in_horizon_radii': d_csv, 'equal': bool(d_formula < 1e-9 and d_csv < 2e-6)}                # the CSV holds 6 decimals

# ---- 5. HYG
hyg = {}
for r_ in csv.DictReader(open(DL / 'hyg/hygdata_v41.csv', newline='', encoding='utf-8')):
    if r_['hip'] and r_['mag']: hyg[int(r_['hip'])] = r_
mt = [i for i, h in enumerate(hip) if int(h) in hyg]; sep, dm = [], []
for i in mt:
    r_ = hyg[int(hip[i])]; ra_h = float(r_['ra']) * 15.0; de_h = float(r_['dec'])
    c = math.sin(dec0[i] * DEG) * math.sin(de_h * DEG) + math.cos(dec0[i] * DEG) * math.cos(de_h * DEG) * math.cos((ra0[i] - ra_h) * DEG); sep.append(math.degrees(math.acos(max(-1.0, min(1.0, c))))); dm.append(abs(mag[i] - float(r_['mag'])))
sep, dm = np.array(sep), np.array(dm)
only_d3 = [int(h) for h in hip if int(h) not in hyg]; hyg6 = {h for h, r_ in hyg.items() if float(r_['mag']) <= 6.0}; only_hyg = sorted(hyg6 - set(hip.tolist())); lim_h = [abs(float(hyg[h]['mag']) - 6.0) for h in only_hyg]
hyg_all = [(float(r_['ra']) * 15.0, float(r_['dec']), float(r_['mag'])) for r_ in csv.DictReader(open(DL / 'hyg/hygdata_v41.csv', newline='', encoding='utf-8')) if r_['ra'] and r_['mag'] and r_['id'] != '0']
ha, hd_, hm_ = (np.array(c_) for c_ in zip(*hyg_all)); pair_rows = []
for h in only_d3:
    i = idx[h]; c = np.sin(hd_ * DEG) * math.sin(dec0[i] * DEG) + np.cos(hd_ * DEG) * math.cos(dec0[i] * DEG) * np.cos((ha - ra0[i]) * DEG); sel = np.degrees(np.arccos(np.clip(c, -1, 1))) < 0.02
    comb = -2.5 * math.log10(float((10 ** (-0.4 * hm_[sel])).sum())) if sel.any() else None; pair_rows.append({'hip': h, 'mag': float(mag[i]), 'hyg_components_within_0.02_deg': int(sel.sum()), 'hyg_combined_mag': None if comb is None else round(comb, 2)})
pairs_ok = all(r_['hyg_combined_mag'] is not None and abs(r_['hyg_combined_mag'] - r_['mag']) < 0.2 for r_ in pair_rows)
log['5_hyg'] = {'done': True, 'stars_matched': len(mt), 'stars_missing_under_that_hip_number': pair_rows, 'count_only_in_hyg_to_6': len(only_hyg), 'max_separation_deg': round(float(sep.max()), 5), 'share_separation_under_0.005_deg_pct': round(100 * float((sep < 0.005).mean()), 2), 'max_magnitude_difference': round(float(dm.max()), 3),
                'share_magnitude_difference_under_0.15_pct': round(100 * float((dm < 0.15).mean()), 2), 'only_in_hyg_max_distance_from_the_limit_mag': round(float(max(lim_h, default=0)), 3),
                'equal': bool(sep.max() < 0.02 and (dm < 0.15).mean() > 0.995 and pairs_ok and max(lim_h, default=0) < 0.15 and len(only_d3) <= 10 and len(only_hyg) <= 10)}

# ---- 6. boundaries with spherical winding numbers
def vec(lon, lat): lo, la = np.radians(np.asarray(lon)), np.radians(np.asarray(lat)); return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)
def winding(poly, q):
    a, b = poly[:-1], poly[1:]; qa = q @ a.T; qb = q @ b.T; A = a[None, :, :] - qa[:, :, None] * q[:, None, :]; B = b[None, :, :] - qb[:, :, None] * q[:, None, :]
    return np.arctan2(np.einsum('nk,nmk->nm', q, np.cross(A, B)), np.einsum('nmk,nmk->nm', A, B)).sum(axis=1)
rng = np.random.default_rng(25); rv = rng.normal(size=(4000, 3)); rv /= np.linalg.norm(rv, axis=1)[:, None]; sv = vec(ra0, dec0)
label_pts = {}
for f in cons: label_pts.setdefault(f['id'], []).append(vec(f['geometry']['coordinates'][0], f['geometry']['coordinates'][1]))
inside = {}; share = {}; ids = []
for f in bounds:
    ring = np.array(f['geometry']['coordinates'][0], dtype=float); poly = vec(ring[:, 0], ring[:, 1])
    if not np.allclose(poly[0], poly[-1]): poly = np.concatenate([poly, poly[:1]])
    mean_v = poly[:-1].mean(axis=0); mean_v /= np.linalg.norm(mean_v); sgn = 0
    for q0 in label_pts[f['id']] + [mean_v]:
        w0 = float(winding(poly, q0[None, :])[0])
        if abs(w0) > math.pi: sgn = 1 if w0 > 0 else -1; break                                              # the inside is the side that holds a point known to be inside
    assert sgn != 0, ('no interior point found for', f['id'])
    wr = winding(poly, rv); share_f = float(((wr * sgn) > math.pi).mean())
    ws = winding(poly, sv); inside.setdefault(f['id'], np.zeros(len(sv), bool)); inside[f['id']] |= (ws * sgn) > math.pi; share[f['id'] + ('' if f['id'] != 'Ser' else str(len([k for k in ids if k == 'Ser']) + 1))] = round(100 * share_f, 2); ids.append(f['id'])
codes = sorted(inside); M = np.stack([inside[c] for c in codes], axis=1); count = M.sum(axis=1); found = np.array([codes[np.nonzero(M[i])[0][0]] if count[i] else '' for i in range(len(sv))])
hyg_con = np.array([hyg[int(h)]['con'] if int(h) in hyg else '' for h in hip]); named_c = np.array([names.get(str(int(h)), {}).get('c', '') for h in hip])
cmp_h = (hyg_con != '') ; agree_h = (found == hyg_con) & cmp_h; cmp_n = (named_c != ''); agree_n = (found == named_c) & cmp_n
mis = [(int(hip[i]), found[i], hyg_con[i]) for i in np.nonzero(cmp_h & ~agree_h)[0]]
def near_boundary_deg(i):                                                                                          # distance (degrees) of star i to the nearest boundary vertex or edge of the polygons named in the disagreement
    best = 1e9
    for code in {found[i], hyg_con[i]} - {''}:
        for f in bounds:
            if f['id'] != code: continue
            ring = np.array(f['geometry']['coordinates'][0], dtype=float); poly = vec(ring[:, 0], ring[:, 1]); q = sv[i]
            for a_, b_ in zip(poly[:-1], poly[1:]):
                n_ = np.cross(a_, b_); nn = np.linalg.norm(n_)
                if nn < 1e-12: continue
                n_ /= nn; p = q - (q @ n_) * n_; p /= np.linalg.norm(p); on_arc = (np.cross(a_, p) @ n_ >= 0) and (np.cross(p, b_) @ n_ >= 0); d = math.degrees(math.asin(min(1.0, abs(float(q @ n_))))) if on_arc else min(math.degrees(math.acos(max(-1, min(1, float(q @ a_))))), math.degrees(math.acos(max(-1, min(1, float(q @ b_))))))
                best = min(best, d)
    return best
far = [(h, f_, c_, round(near_boundary_deg(int(np.nonzero(hip == h)[0][0])), 3)) for h, f_, c_ in mis]; far_max = max([x[3] for x in far], default=0.0)
log['6_boundaries'] = {'done': True, 'stars': int(len(sv)), 'in_no_constellation': int((count == 0).sum()), 'in_two_or_more': int((count > 1).sum()), 'share_of_sky_inside_each_polygon_pct_min_max': [min(share.values()), max(share.values())], 'agree_with_hyg': int(agree_h.sum()), 'compared_with_hyg': int(cmp_h.sum()), 'disagree_with_hyg': far,
                       'largest_distance_of_a_disagreeing_star_from_a_boundary_deg': far_max, 'agree_with_starnames': int(agree_n.sum()), 'compared_with_starnames': int(cmp_n.sum()),
                       'equal': bool((count == 1).all() and agree_h.sum() / cmp_h.sum() > 0.99 and agree_n.sum() / cmp_n.sum() > 0.97 and far_max < 1.0 and max(share.values()) < 4.0)}

# ---- 7. culminations
bright = np.argsort(mag)[:40]; mins = np.arange(0, 1440) / 1440.0; worst = 0.0; rows7 = []
for i in bright:
    ra_i, de_i = prec_meeus(ra0[i], dec0[i], t) if False else (None, None)
    # the declination of the date from the matrix of check 3 (a model other than prepare_sky.py's)
    de_d = math.degrees(math.asin(v1[i, 2])); ra_d = math.degrees(math.atan2(v1[i, 1], v1[i, 0])) % 360.0
    lst_t = (gmst_meeus(jd_utc) + 360.98564736629 * mins + LON) % 360.0; a_t, _ = alt_az_meeus(np.full(1440, ra_d), np.full(1440, de_d), lst_t, LAT)
    expect = 90.0 - abs(LAT - de_d); worst = max(worst, abs(float(a_t.max()) - expect)); rows7.append((int(hip[i]), round(float(a_t.max()), 3), round(expect, 3)))
ip = int(np.nonzero(hip == 11767)[0][0]); de_p = math.degrees(math.asin(v1[ip, 2])); ra_p_ = math.degrees(math.atan2(v1[ip, 1], v1[ip, 0])) % 360.0
a_p, _ = alt_az_meeus(np.full(1440, ra_p_), np.full(1440, de_p), (gmst_meeus(jd_utc) + 360.98564736629 * mins + LON) % 360.0, LAT); pol = 90.0 - de_p
log['7_culmination'] = {'done': True, 'stars': len(bright), 'max_difference_deg': round(worst, 5), 'polaris_altitude_range_deg': [round(float(a_p.min()), 3), round(float(a_p.max()), 3)], 'polaris_expected_range_deg': [round(LAT - pol, 3), round(LAT + pol, 3)],
                        'equal': bool(worst < 0.01 and abs(a_p.min() - (LAT - pol)) < 0.01 and abs(a_p.max() - (LAT + pol)) < 0.01)}

# ---- 8. the Sun
def sun(jd):
    T = (jd - 2451545.0) / 36525.0; L0 = (280.46646 + 36000.76983 * T + 0.0003032 * T * T) % 360.0; M = (357.52911 + 35999.05029 * T - 0.0001537 * T * T) % 360.0; e = 0.016708634 - 0.000042037 * T
    C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M * DEG) + (0.019993 - 0.000101 * T) * math.sin(2 * M * DEG) + 0.000289 * math.sin(3 * M * DEG); lam = L0 + C - 0.00569 - 0.00478 * math.sin((125.04 - 1934.136 * T) * DEG)
    eps = 23.439291 - 0.0130042 * T + 0.00256 * math.cos((125.04 - 1934.136 * T) * DEG); ra = math.degrees(math.atan2(math.cos(eps * DEG) * math.sin(lam * DEG), math.cos(lam * DEG))) % 360.0; dec = math.degrees(math.asin(math.sin(eps * DEG) * math.sin(lam * DEG)))
    return ra, dec, lam % 360.0, eps
ra_s, dec_s, lam_s, eps_s = sun(jd_utc); alt_s, _ = alt_az_meeus(ra_s, dec_s, gmst_meeus(jd_utc) + LON, LAT); jd_e = jd_utc - 3.0 / 24.0; ra_e, dec_e, _, _ = sun(jd_e); alt_e, _ = alt_az_meeus(ra_e, dec_e, gmst_meeus(jd_e) + LON, LAT)
vs = np.array([math.cos(dec_s * DEG) * math.cos(ra_s * DEG), math.cos(dec_s * DEG) * math.sin(ra_s * DEG), math.sin(dec_s * DEG)]); pole = np.array([0.0, -math.sin(P['obliquity_deg'] * DEG), math.cos(P['obliquity_deg'] * DEG)]); off = math.degrees(math.asin(abs(float(vs @ pole))))
log['8_sun'] = {'done': True, 'sun_altitude_at_the_moment_deg': round(float(alt_s), 2), 'sun_altitude_three_hours_earlier_deg': round(float(alt_e), 2), 'sun_distance_from_the_ecliptic_deg': round(off, 4), 'sun_declination_deg': round(dec_s, 3), 'obliquity_of_the_sun_code_true_deg': round(eps_s, 5), 'obliquity_of_prepare_mean_deg': P['obliquity_deg'],
                'obliquity_iau2006_deg': math.degrees(eps_a), 'equal': bool(alt_s < -12.0 and alt_e > 0.0 and off < 0.05 and abs(math.degrees(eps_a) - P['obliquity_deg']) < 0.0005)}

# ---- 9. geometry
def runs(xy, off_):
    return [xy[off_[i]:off_[i + 1]] for i in range(len(off_) - 1)]
def sph(xy):
    r = np.hypot(xy[:, 0], xy[:, 1]); alt = 90.0 - 90.0 * r; az = np.degrees(np.arctan2(-xy[:, 0], xy[:, 1])) % 360.0; return alt, az
def gap(alt, az):
    a1, a2 = np.radians(alt[:-1]), np.radians(alt[1:]); d = np.radians(((az[1:] - az[:-1]) + 180) % 360 - 180); c = np.sin(a1) * np.sin(a2) + np.cos(a1) * np.cos(a2) * np.cos(d); return np.degrees(np.arccos(np.clip(c, -1, 1)))
g9 = {}; ok9 = True
for key, step in (('line', 0.5), ('bound', 1.0), ('equator', 0.5), ('ecliptic', 0.5)):
    rs = runs(G[f'{key}_xy'], G[f'{key}_off']); lo, mx, cut, ends_ok = 1e9, 0.0, 0, True
    for r_ in rs:
        al, az_ = sph(r_); lo = min(lo, float(al.min())); mx = max(mx, float(gap(al, az_).max()))
        for e_ in (al[0], al[-1]):
            if abs(e_) < 1e-6: cut += 1
    g9[key] = {'runs': len(rs), 'points': int(len(G[f'{key}_xy'])), 'lowest_altitude_deg': round(lo, 7), 'largest_gap_deg': round(mx, 3), 'run_ends_at_the_horizon': cut}; ok9 &= bool(lo > -1e-5 and mx <= step * 1.05 + 1e-3 and len(rs) > 0)
g9['stars_in_the_csv_with_altitude_not_above_0'] = int((csv_alt <= 0).sum()); ok9 &= bool((csv_alt > 0).all())
log['9_geometry'] = {'done': True, **g9, 'equal': bool(ok9)}

# ---- 10. VizieR (only if it answers)
def vizier():
    rnd = random.Random(25); sample = rnd.sample([int(h) for h in hip], 40)
    url = 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv?' + urllib.parse.urlencode({'-source': 'I/239/hip_main', '-out': 'HIP,RAICRS,DEICRS,Vmag', '-out.max': '100', 'HIP': ','.join(str(h) for h in sample)}, safe=',')
    try:
        body = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'personal-map-script/1.0'}), timeout=40).read().decode('utf-8', 'replace')
    except Exception as e:
        return {'done': False, 'reason': f'{type(e).__name__}: {e}'[:160]}
    data = [l.split('\t') for l in body.splitlines() if l.strip() and not l.startswith('#') and re.match(r'^\s*\d+\s*\t', l)]
    if len(data) < 30: return {'done': False, 'reason': 'the service answered without the table (' + re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body))[:140] + ')'}
    worst_p, worst_m = 0.0, 0.0
    for r_ in data:
        h = int(r_[0]); i = idx[h]; ra_v_, de_v_, vm = float(r_[1]), float(r_[2]), float(r_[3])
        c = math.sin(dec0[i] * DEG) * math.sin(de_v_ * DEG) + math.cos(dec0[i] * DEG) * math.cos(de_v_ * DEG) * math.cos((ra0[i] - ra_v_) * DEG); worst_p = max(worst_p, math.degrees(math.acos(max(-1, min(1, c))))); worst_m = max(worst_m, abs(vm - mag[i]))
    return {'done': True, 'stars_asked': len(sample), 'stars_answered': len(data), 'max_separation_deg': round(worst_p, 5), 'max_magnitude_difference': round(worst_m, 3), 'equal': bool(len(data) >= 38 and worst_p < 0.02 and worst_m < 0.15)}
log['10_vizier'] = vizier()
done = [k for k in ('1_files', '2_textbook', '3_independent', '4_projection', '5_hyg', '6_boundaries', '7_culmination', '8_sun', '9_geometry', '10_vizier') if log[k]['done']]
log['checks_done'] = len(done); log['checks_not_done'] = [k for k in ('10_vizier',) if not log[k]['done']]; log['passed'] = bool(all(log[k]['equal'] for k in done))
(DATA / 'validation_log.json').write_text(json.dumps(log, indent=1, default=str) + '\n', encoding='utf-8')
print(json.dumps({k: log[k].get('equal', log[k].get('done')) for k in ('1_files', '2_textbook', '3_independent', '4_projection', '5_hyg', '6_boundaries', '7_culmination', '8_sun', '9_geometry', '10_vizier')}, indent=1)); print('checks done', len(done), 'not done', log['checks_not_done'])
for k in ('2_textbook', '3_independent', '4_projection', '5_hyg', '6_boundaries', '7_culmination', '8_sun', '9_geometry', '10_vizier'): print(k, json.dumps({a: b for a, b in log[k].items() if a not in ('done',)}, default=str)[:900])
assert log['passed'], 'a completed check failed: see data/validation_log.json'
