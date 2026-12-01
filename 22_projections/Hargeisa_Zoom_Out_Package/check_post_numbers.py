"""Day 22 (Projections), Zooming out from Hargeisa: recompute every number of the LinkedIn post from the tables.   python3 -I check_post_numbers.py   (plain Python)"""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
post = (ROOT / 'Post_Day22_Zoom_Out_LinkedIn.txt').read_text(encoding='utf-8')
P = json.loads((ROOT / 'inputs' / 'projection_log.json').read_text(encoding='utf-8')); K = json.loads((ROOT / 'outputs' / 'Hargeisa_Zoom_Out_Key_numbers.json').read_text(encoding='utf-8'))
circ = list(csv.DictReader(open(ROOT / 'data' / 'circles.csv', newline='', encoding='utf-8'))); last = circ[-1]
assert f"{P['rim_km']:,.0f} km" in post and round(P['rim_km']) == 20015, P['rim_km']
assert K['circle_radius_km'] == 500 and '500 km in radius' in post
assert float(last['distance_km']) == 17500.0 and '17,500 km' in post
assert 6.5 < float(last['measured_stretch']) < 7.5 and 'about seven times' in post, last['measured_stretch']
assert len(P['cities']) == 14 and 'The 14 cities' in post
words = len(re.findall(r"[\w'’-]+", post.split('Land:')[0])); assert words < 130, words
print(f"post numbers match the tables: rim {P['rim_km']:,.0f} km, circle radius 500 km, last circle at {last['distance_km']} km stretched {last['measured_stretch']} times, 14 cities; {words} words before the credit line")
