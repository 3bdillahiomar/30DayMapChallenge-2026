"""Day 27 (rayshader), the FILM: recompute every number of the film's LinkedIn post from the package's tables, and check that it names no country.   python3 -I check_film_post.py   (plain Python)"""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent; DATA, VID = ROOT / 'data', ROOT / 'video'
post = (ROOT / 'Post_Day27_Relief_Rayshader_Film_LinkedIn.txt').read_text(encoding='utf-8'); body = post.split('Elevation:')[0]
V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); R = json.loads((DATA / 'render_log.json').read_text(encoding='utf-8')); F = json.loads((VID / 'frames_log.json').read_text(encoding='utf-8')); CC = json.loads((VID / 'camera_check.json').read_text(encoding='utf-8'))
assert V['passed'] and V['checks_done'] == 5 and CC['passed'] and CC['checks_done'] == 4
P = {r['name']: r for r in csv.DictReader(open(DATA / 'places.csv', newline='', encoding='utf-8'))}; path = list(csv.DictReader(open(VID / 'camera_path.csv', newline='', encoding='utf-8')))
km = V['checks']['2']['berbera_to_hargeisa_ellipsoid_km']; assert round(km) == 142 and '142 km from Berbera in a straight line' in body, km
hh = float(P['Hargeisa']['height_30m']); assert round(hh, -1) == 1260 and 'about 1,260 m above the sea' in body, hh
assert F['pictures'] == len(path) == 451 and '451 pictures in all' in body
assert float(path[0]['phi']) > 89 and 'starts from straight above' in body and float(path[-1]['phi']) == R['camera']['phi'] and 'the camera tilts down' in body          # first picture from straight above, last at the still map's angle
assert R['vertical_exaggeration'] == 5 and 'heights are drawn 5 times too high' in body
nums = set(re.findall(r'\d[\d,]*', body.replace('Day 27', 'Day').replace('#30Day', '#Day').replace('3D', 'D'))); assert nums == {'1,260', '142', '451', '5'}, nums
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Djibouti\w*|Kenya\w*|Yemen\w*)\b', post)
words = len(re.findall(r"[\w'’-]+", body)); assert words < 140, words
print(f'film post numbers match the tables: {km} km, Hargeisa {hh:.1f} m, {len(path)} pictures, exaggeration x5; no country named; {words} words before the credit line')
