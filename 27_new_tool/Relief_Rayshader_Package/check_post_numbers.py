"""Day 27 (rayshader): recompute every number of the LinkedIn post from the package's tables, and check that the post names no country.   python3 -I check_post_numbers.py   (plain Python)"""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'
post = (ROOT / 'Post_Day27_Relief_Rayshader_LinkedIn.txt').read_text(encoding='utf-8'); body = post.split('Elevation:')[0]
S = json.loads((DATA / 'strip.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); C = json.loads((DATA / 'scene_check.json').read_text(encoding='utf-8')); R = json.loads((DATA / 'render_log.json').read_text(encoding='utf-8'))
assert V['passed'] and V['checks_done'] == 5 and C['passed'] and C['checks_done'] == 5
P = {r['name']: r for r in csv.DictReader(open(DATA / 'places.csv', newline='', encoding='utf-8'))}
km = V['checks']['2']['berbera_to_hargeisa_ellipsoid_km']; assert round(km) == 142 and '142 km away in a straight line' in body, km
hh = float(P['Hargeisa']['height_30m']); assert round(hh, -1) == 1260 and 'about 1,260 m up' in body, hh
hb = float(P['Berbera']['height_30m']); assert hb < 20 and 'near sea level' in body, hb
wide, long_ = S['columns_across'] * S['cell_m'] / 1000, S['rows_along'] * S['cell_m'] / 1000; assert round(wide) == 110 and round(long_) == 195 and '110 km wide and 195 km long' in body, (wide, long_)
assert R['vertical_exaggeration'] == 5 and 'heights are drawn 5 times too high' in body
bearing = R['looking_towards_bearing_deg']; assert 202.5 < bearing < 247.5 and 'looks south-west' in body, bearing                    # south-west is 225 degrees, give or take half a compass point
assert C['checks']['5']['name_of_the_sea']['sea_share'] > 0.98 and 'from above the Gulf of Aden' in body
nums = set(re.findall(r'\d[\d,]*', body.replace('Day 27', 'Day').replace('#30Day', '#Day').replace('3D', 'D'))); assert nums == {'142', '1,260', '110', '195', '5'}, nums
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Djibouti\w*|Kenya\w*|Yemen\w*)\b', post)
words = len(re.findall(r"[\w'’-]+", body)); assert words < 140, words
print(f'post numbers match the tables: {km} km, Hargeisa {hh:.1f} m, Berbera {hb:.1f} m, block {wide:.0f} x {long_:.1f} km, exaggeration x5, looking towards {bearing} degrees; no country named; {words} words before the credit line')
