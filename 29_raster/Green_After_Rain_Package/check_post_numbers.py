"""Day 29 (green after rain): recompute every number of the LinkedIn post from the tables, and check that the post names no country.   ../../.venv/bin/python -I check_post_numbers.py   (numpy; no network)"""
import json, re
from datetime import date
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent
post = (ROOT / 'Post_Day29_Green_After_Rain_LinkedIn.txt').read_text(encoding='utf-8'); body = post.split('Data:')[0]
K = json.loads((ROOT / 'outputs' / 'Green_After_Rain_Key_numbers.json').read_text(encoding='utf-8')); V = json.loads((ROOT / 'data' / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6
WT = K['whole_tile']; T = K['around_towns_15_km']; g = WT['green_share_pct_ndvi_30']
assert K['days']['june']['date'] == '2026-06-10' and K['days']['january']['date'] == '2026-01-11' and '10 June 2026' in body and '11 January' in body
assert round(g['june']) == 19 and 'On that day 19% of the land was clearly green (NDVI of 0.3 or more)' in body, g; assert round(g['january']) == 1 and 'in the dry season, it was 1%' in body, g
side = (K['extent_m'][2] - K['extent_m'][0]) / 1000; assert round(side) == 110 and round((K['extent_m'][3] - K['extent_m'][1]) / 1000) == 110 and '110 km by 110 km' in body, side
cells = round((side * 1000 / K['cell_m']) ** 2); assert K['cell_m'] == 30.0 and round(cells / 1e6) == 13 and '13 million pixels of 30 m' in body, cells
months = (date(2026, 6, 10) - date(2026, 1, 11)).days / 30.44; assert round(months) == 5 and 'five months apart' in body, months
tw, hg = T['Tog Wajaale']['green_share_pct_ndvi_30']['june'], T['Hargeisa']['green_share_pct_ndvi_30']['june']; assert round(tw) == 24 and 'Within 15 km of Tog Wajaale 24% was green' in body, tw; assert round(hg) == 5 and 'within 15 km of Hargeisa, 5%' in body, hg
# "thickens to the south-west": the south-west quarter of the tile is the greenest of the four quarters on 10 June
Z = np.load(ROOT / 'data' / 'ndvi.npz'); J = Z['june']; ok = (J != -32768) & ~Z['june_water']; h = J.shape[0] // 2
q = {n: 100 * float((J[sl][ok[sl]] >= 3000).mean()) for n, sl in (('north-west', np.s_[:h, :h]), ('north-east', np.s_[:h, h:]), ('south-west', np.s_[h:, :h]), ('south-east', np.s_[h:, h:]))}; assert max(q, key=q.get) == 'south-west' and 'thickens to the south-west' in body, q
nums = set(re.findall(r'\d[\d.]*\d|\d', body.replace('Sentinel-2', 'Sentinel').replace('Day 29', 'Day').replace('#30Day', '#Day'))); assert nums == {'10', '2026', '110', '13', '30', '19', '0.3', '11', '1', '15', '24', '5'}, nums
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Djibouti\w*|Eritrea\w*|Yemen\w*)\b', post)
words = len(re.findall(r"[\w'’%-]+", body)); assert words < 140, words
print(f"post numbers match the tables: green {g['june']} % on 10 June and {g['january']} % on 11 January; {cells:,} cells; Tog Wajaale {tw} %, Hargeisa {hg} %; quarters {({k: round(v, 1) for k, v in q.items()})}; no country named; {words} words before the credit line")
