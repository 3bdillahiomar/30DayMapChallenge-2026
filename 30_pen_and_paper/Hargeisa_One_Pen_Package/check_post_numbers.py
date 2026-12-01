"""Day 30 (How many times must the pen leave the paper?): recompute every number of the LinkedIn post from the tables, and check that the post names no country.   ../../.venv/bin/python -I check_post_numbers.py   (no network)"""
import json, re
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; D, O = ROOT / 'data', ROOT / 'outputs'; rd = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
post = (ROOT / 'Post_Day30_One_Pen_LinkedIn.txt').read_text(encoding='utf-8'); body = post.split('Streets: ©')[0]
V, K, L = rd(D / 'validation_log.json'), rd(O / 'Hargeisa_One_Pen_Key_numbers.json'), rd(D / 'pen_log.json'); assert V['passed'] and V['checks_done'] == 6; G = L['degrees']; S = L['plan']['length_m']
assert V['checks']['3']['fewest_strokes'] == K['fewest_strokes'] == L['fewest_strokes'] == 5496 and 'At least 5,496.' in body and 'so 5,496 strokes' in body and G['odd_points'] // 2 == 5496
assert G['odd_points'] == 10992 and '10,992 such points' in body and G['degree_3'] == 9509 and '9,509 T-junctions' in body and G['dead_ends_1'] == 1468 and '1,468 dead ends' in body and G['other_odd'] == 15 and 'and 15 others' in body and 9509 + 1468 + 15 == 10992
assert round(S['mean']) == 560 and 'the average stroke is 560 m' in body and round(S['median']) == 200 and 'the median 200 m' in body and L['plan']['strokes'] == 5496
assert K['ways'] == 10342 and '10,342 streets and tracks' in body and L['source']['ways'] == 10342
nums = set(re.findall(r'\d[\d,]*\d|\d', body.replace('Day 30', 'Day').replace('#30Day', '#Day'))); assert nums == {'5,496', '10,992', '9,509', '1,468', '15', '560', '200', '10,342'}, nums
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Djibouti\w*|Eritrea\w*|Yemen\w*)\b', post); words = len(re.findall(r"[\w'’%-]+", body)); assert 100 <= words < 140, words
svg = (O / 'Hargeisa_One_Pen_Plan.svg').read_text(encoding='utf-8'); assert svg.count('<path') == 5496
assert Image.open(O / 'Hargeisa_One_Pen_Day30_Pen_And_Paper_v1.png').size == (3600, 4200) and Image.open(O / 'Hargeisa_One_Pen_Day30_Pen_And_Paper_v1_600dpi.png').size == (7200, 8400) and Image.open(O / 'Hargeisa_One_Pen_Day30_Pen_And_Paper_v1_1200dpi.png').size == (14400, 16800)
print(f"post numbers match the tables: 5,496 strokes = 10,992 odd points / 2 (9,509 + 1,468 + 15), mean {S['mean']} m, median {S['median']} m, 10,342 ways, {svg.count('<path')} paths in the SVG; no country named; {words} words before the credit line")
