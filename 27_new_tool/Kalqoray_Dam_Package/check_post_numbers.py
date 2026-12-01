"""Day 27 (Kalqoray dam film): recompute every number of the LinkedIn post from the tables, and check that the post names no country.   ../../.venv/bin/python -I check_post_numbers.py   (plain Python and gdaltransform)"""
import csv, datetime as dt, json, math, re, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'
post = (ROOT / 'Post_Kalqoray_Dam_Film_LinkedIn.txt').read_text(encoding='utf-8'); body = post.split('Pictures:')[0]
V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 7
used = [r for r in csv.DictReader(open(DATA / 'water_timeseries.csv', newline='', encoding='utf-8')) if r['use'] == '1']; km = {r['date']: float(r['water_km2_zone']) for r in used}
dry = [r for r in used if r['date'] < '2025-05-01']; assert len(dry) == 70 and 'Seventy clear pictures' in body and max(float(r['water_km2_zone']) for r in dry) < 0.01 and dry[0]['date'].startswith('2024-01') and max(r['date'] for r in dry) == '2025-04-26'
assert 'from January 2024 to 26 April 2025 show an empty basin' in body
first = min(r['date'] for r in used if float(r['water_km2_zone']) > 0.05); assert first == '2025-05-13' and round(km[first], 2) == 0.29 and 'On 13 May 2025 it holds 0.29 km² of water' in body
agency = (ROOT / 'downloads' / 'pages' / 'largest-dam-in-somaliland-kalqoray-reaches-full-capacity.html').read_text(encoding='utf-8', errors='replace'); assert 'May 22, 2025' in agency and 'successful filling of the Kalqoray Dam' in agency
days = (dt.date(2025, 5, 22) - dt.date.fromisoformat(first)).days; assert days == 9 and 'nine days before the Agency announced the dam full' in body
after = [r for r in used if r['date'] >= first]; v = [float(r['water_km2_zone']) for r in after]; lo, hi = min(v), max(v); lo_date = after[v.index(lo)]['date']; assert round(lo, 2) == 0.18 and round(hi, 2) == 0.30 and 'covered 0.18 to 0.30 km²' in body and lo_date == '2026-03-17' and 'lowest in March 2026' in body
nxt = km['2026-04-08']; gap = (dt.date(2026, 4, 8) - dt.date(2026, 3, 17)).days; assert round(nxt, 2) == 0.29 and gap == 22 and 'back to 0.29 km² three weeks later' in body
# the distance from the dam (the centre of the pixels that are water in at least half of the clear scenes) to Hargeisa (Natural Earth's point, as in the Day 27 package)
f = np.load(DATA / 'water_frequency.npy'); ys, xs = np.nonzero(f >= 128); E = 387400 + (xs.mean() + 0.5) * 10; N = 1084800 - (ys.mean() + 0.5) * 10
r = subprocess.run(['/opt/homebrew/bin/gdaltransform', '-s_srs', 'EPSG:32638', '-t_srs', 'EPSG:4326'], input=f'{E} {N}\n', capture_output=True, text=True, env={'PATH': '/opt/homebrew/bin:/usr/bin:/bin', 'OSR_DEFAULT_AXIS_MAPPING_STRATEGY': 'TRADITIONAL_GIS_ORDER'}); lon, lat = [float(x) for x in r.stdout.split()[:2]]
H = {r['name']: r for r in csv.DictReader(open(ROOT.parent / 'Relief_Rayshader_Package' / 'data' / 'places.csv', newline='', encoding='utf-8'))}['Hargeisa']; hl, hp = float(H['longitude']), float(H['latitude'])
a = math.sin(math.radians(hp - lat) / 2) ** 2 + math.cos(math.radians(lat)) * math.cos(math.radians(hp)) * math.sin(math.radians(hl - lon) / 2) ** 2; dist = 2 * 6371.0088 * math.asin(math.sqrt(a)); assert 23 <= dist <= 27 and hp < lat and 'about 25 km north of Hargeisa' in body, dist
inaug = (ROOT / 'downloads' / 'pages' / 'the-inauguration-of-the-kalqoray-dam.html').read_text(encoding='utf-8', errors='replace'); assert 'Hargeisa Water Agency' in agency and 'funded primarily by the HWA' in inaug and 'built by the Hargeisa Water Agency' in body        # the agency built it (the inauguration page: funded primarily by the HWA)
assert not re.search(r'Somali\w*|Ethiopia\w*|Djibouti\w*|Kenya\w*|Yemen\w*|Eritrea\w*', post)                                                            # no country or area is named in the post (a standing wish of the user)
nums = set(re.findall(r'\d[\d.,]*\d|\d', body.replace('Sentinel-2', 'Sentinel').replace('#30Day', '#Day').replace('3D', 'D'))); assert nums == {'25', '2024', '2026', '26', '2025', '13', '0.29', '0.18', '0.30'}, nums
words = len(re.findall(r"[\w'’²-]+", body)); assert words < 150, words
print(f'post numbers match the tables: 70 dry pictures to 2025-04-26; first water {first} {km[first]:.4f} km2, {days} days before 22 May; range {lo:.4f} ({lo_date}) to {hi:.4f}; 2026-04-08 {nxt:.4f} ({gap} days later); dam centre {lon:.4f} E {lat:.4f} N, {dist:.1f} km from Hargeisa; no country named; {words} words before the credit line')
