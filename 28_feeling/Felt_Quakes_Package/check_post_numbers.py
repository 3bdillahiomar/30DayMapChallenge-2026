"""Day 28: recompute every number of the LinkedIn post from the tables, and check that the post names no country.   python3 -I check_post_numbers.py   (plain Python)"""
import csv, json, math, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
post = (ROOT / 'Post_Day28_Felt_Quakes_LinkedIn.txt').read_text(encoding='utf-8'); K = json.loads((ROOT / 'outputs' / 'Felt_Quakes_Key_numbers.json').read_text(encoding='utf-8'))
cells = sorted(csv.DictReader(open(ROOT / 'outputs' / 'Felt_Quakes_Squares.csv', newline='', encoding='utf-8')), key=lambda c: -int(c['reports']))
assert f"{K['reports']:,} answers in {K['squares_with_a_report']} squares, after {K['events_with_a_report_in_the_frame']} earthquakes" in post
assert f"just {K['squares_that_hold_half_of_the_reports']} squares" in post and f"from {K['first_year']} to {K['last_year']}" in post
# the squares that hold half lie in six cities: the nearest city point of the USGS city tables, within 15 km
cities = list(csv.DictReader(open(ROOT / 'data' / 'cities.csv', newline='', encoding='utf-8')))
def hav(a, b, c, d): p1, p2, dl = math.radians(a), math.radians(c), math.radians(d - b); return 2 * 6371 * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
top = cells[:K['squares_that_hold_half_of_the_reports']]; names = set()
for c in top:
    n = min(cities, key=lambda k: hav(float(c['centre_latitude']), float(c['centre_longitude']), float(k['latitude']), float(k['longitude']))); assert hav(float(c['centre_latitude']), float(c['centre_longitude']), float(n['latitude']), float(n['longitude'])) < 15; names.add(n['usgs_location'].split('::')[0])
assert len(names) == 6 and 'in six cities' in post, names
# Hargeisa: the city tables (complete) within 30 km, the one event and its distance
H = K['places_30km']['Hargeisa']; assert H['reports'] == 4 and 'Hargeisa has 4 answers' in post
hg = [c for c in cells if abs(float(c['centre_latitude']) - 9.56) < 0.15 and abs(float(c['centre_longitude']) - 44.06) < 0.15]; assert len(hg) == 1 and hg[0]['events'] == '1' and hg[0]['strongest_event_date'].startswith('2011-08') and 'August 2011' in post
row = [l for l in (ROOT / 'downloads' / 'usgs_dyfi' / 'city' / f"{hg[0]['strongest_event']}.txt").read_text(encoding='utf-8', errors='replace').splitlines() if l.startswith('"Hargeisa')]; assert len(row) == 1 and row[0].split(',')[2] == '4' and row[0].split(',')[3] == '111' and '111 km away' in post
assert K['fetched'].startswith('2026-11-25') and '25 November 2026' in post
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Tanzania\w*|Uganda\w*|Rwanda\w*|Burundi\w*|Eritrea\w*|Djibouti\w*|Sudan\w*|Yemen\w*)\b', post)
words = len(re.findall(r"[\w'’-]+", post.split('Data:')[0])); assert words < 140, words
print(f"post numbers match the tables ({K['reports']:,} answers, {K['squares_with_a_report']} squares, {K['events_with_a_report_in_the_frame']} earthquakes, half in {K['squares_that_hold_half_of_the_reports']} squares in {sorted(names)}, Hargeisa 4 answers in August 2011 at 111 km); no country named; {words} words before the credit line")
