"""Day 26 (Water): recompute every number of the LinkedIn post from the tables written by make_map.py and compare.   python3 -I check_post_numbers.py   (plain Python, no packages)"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
K = json.loads((ROOT / 'outputs' / 'Water_Change_Key_numbers.json').read_text(encoding='utf-8'))['totals_km2']
post = (ROOT / 'Post_Day26_Water_Change_LinkedIn.txt').read_text(encoding='utf-8')
gain, loss = K['gain_50_points_or_more_km2'], K['loss_50_points_or_more_km2']
fmt = lambda x: f'{round(x, -2):,.0f}'
assert f'{fmt(gain)} km²' in post and f'{fmt(loss)} km²' in post, (fmt(gain), fmt(loss))
assert gain / loss > 5 and 'more than five to one' in post, gain / loss
for n in re.findall(r'\d[\d,]*(?= km²)', post): assert n in (fmt(gain), fmt(loss)), n
assert '50 percentage points' in post and '3 km of shore' in post and '1984' in post and '2000 to 2021' in post
words = len(re.findall(r"[\w'’²-]+", post.split('Data:')[0])); assert words < 150, words
print(f'post numbers match the tables: {fmt(gain)} km2 gained and {fmt(loss)} km2 lost by 50 points or more, ratio {gain / loss:.2f}; {words} words before the credit line')
