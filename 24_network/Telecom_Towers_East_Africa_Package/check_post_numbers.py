"""Day 24 (towers): recompute every number of the LinkedIn post from the tables, and check that the post names no country.   python3 -I check_post_numbers.py   (plain Python)"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
post = (ROOT / 'Post_Day24_Telecom_Towers_LinkedIn.txt').read_text(encoding='utf-8'); K = json.loads((ROOT / 'outputs' / 'Telecom_Towers_Key_numbers.json').read_text(encoding='utf-8'))
sq = K['one_degree_squares']; untyped = K['classes']['tower or mast with no type']
for want in (f"{K['drawn']:,} in the area shown", f"{sq['squares_that_hold_half']} of the {sq['with_a_tower']} one-degree squares", f"Only {K['drawn_with_operator']} of them name an operator", f"{untyped:,} more towers and masts", '24 November 2026'):
    assert want in post, want
assert K['as_of_osm_database_time'][1].startswith('2026-11-24')
nums = set(re.findall(r'\d[\d,]*', post.split('Data:')[0])) - {'24', '30'}; assert nums == {f"{K['drawn']:,}", str(sq['squares_that_hold_half']), str(sq['with_a_tower']), str(K['drawn_with_operator']), f'{untyped:,}'}, nums
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Tanzania\w*|Uganda\w*|Rwanda\w*|Burundi\w*|Eritrea\w*|Djibouti\w*|Sudan\w*|Yemen\w*|Malawi\w*)\b', post)
words = len(re.findall(r"[\w'’-]+", post.split('Data:')[0])); assert words < 140, words
print(f"post numbers match the tables ({K['drawn']:,} dots, {sq['squares_that_hold_half']} of {sq['with_a_tower']} squares, {K['drawn_with_operator']} with an operator, {untyped:,} untyped); no country named; {words} words before the credit line")
