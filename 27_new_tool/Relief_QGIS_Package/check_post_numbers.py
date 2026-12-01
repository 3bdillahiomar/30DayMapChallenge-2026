"""Day 27: recompute every number of the LinkedIn post from the tables.   python3 -I check_post_numbers.py   (plain Python)"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
post = (ROOT / 'Post_Day27_Relief_QGIS_LinkedIn.txt').read_text(encoding='utf-8'); V = json.loads((ROOT / 'data' / 'terrain_validation_log.json').read_text(encoding='utf-8'))['results']['6_places']; K = json.loads((ROOT / 'outputs' / 'Relief_QGIS_Key_numbers.json').read_text(encoding='utf-8'))
assert round(V['distance_hargeisa_berbera_km_wgs84']) == 142 and '142 km' in post
h, b = V['labels']['Hargeisa'], V['labels']['Burco']; assert h == '1,260 m' and b == '1,040 m' and h in post.replace('about ', '') and b in post.replace('about ', ''), (h, b)
assert round(K['dem_at_the_places_m']['Hargeisa'], -1) == 1260 and round(K['dem_at_the_places_m']['Burco'], -1) == 1040 and K['dem_at_the_places_m']['Berbera'] < 15
assert 'every 100 m' in post and '0 to 2,000 m' in post and [r[0] for r in K['ramp']][-1] == 2000 and 'QGIS 4' in post
words = len(re.findall(r"[\w'’-]+", post.split('Elevation:')[0])); assert words < 150, words
print(f'post numbers match the tables (142 km, 1,260 m, 1,040 m, 100 m lines, 0 to 2,000 m); {words} words before the credit line')
