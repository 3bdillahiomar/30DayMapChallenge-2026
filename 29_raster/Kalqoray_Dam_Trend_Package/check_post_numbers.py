"""Day 29 (the Kalqoray dam, month by month): recompute every number of the LinkedIn post and of the image text from the tables, and check that the post names no country.   ../../.venv/bin/python -I check_post_numbers.py   (no network)
Needs outputs/Kalqoray_Dam_Trend_Key_numbers.json (make_map.py), data/ (prepare_trend.py, validate_trend.py) and the post text."""
import csv, datetime as dt, json, re
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; D, O = ROOT / 'data', ROOT / 'outputs'; rd = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
post = (ROOT / 'Post_Day29_Kalqoray_Month_by_Month_LinkedIn.txt').read_text(encoding='utf-8'); body = post.split('Pictures: contains')[0]
V, K, L = rd(D / 'validation_log.json'), rd(O / 'Kalqoray_Dam_Trend_Key_numbers.json'), rd(D / 'trend_log.json'); assert V['passed'] and V['checks_done'] == 7
P = list(csv.DictReader(open(D / 'picks.csv', newline='', encoding='utf-8'))); F = L['frequency']; km = lambda r: float(r['water_km2_zone']); day = lambda s: dt.date.fromisoformat(s)
assert len(P) == 20 and 'Twenty Sentinel-2 pictures' in body and P[0]['month'] == '2025-04' and P[-1]['month'] == '2026-11' and 'from April 2025 to November 2026' in body
assert L['crop']['size_m'] == 2000 and '2 km square' in body and L['crop']['size_m'] / (L['crop']['columns'][1] - L['crop']['columns'][0] + 1) == 10 and 'a 10 m pixel' in body
assert P[0]['date'] == '2025-04-23' and int(P[0]['water_px_zone']) == 0 and 'On 23 April 2025 the basin holds no water' in body
assert P[1]['date'] == '2025-05-16' and f'{km(P[1]):.2f}' == '0.30' and 'On 16 May 2025 it holds 0.30 km²' in body
assert P[11]['date'] == '2026-03-17' and f'{km(P[11]):.2f}' == '0.18' and 'by 17 March 2026 only 0.18 km²' in body and min(km(r) for r in P[1:]) == km(P[11])
series = [r for r in csv.DictReader(open(D.parent.parent.parent / '27_new_tool' / 'Kalqoray_Dam_Package' / 'data' / 'water_timeseries.csv', newline='', encoding='utf-8')) if r['use'] == '1' and r['date'] >= '2025-05-13']; low = min(series, key=km); assert low['date'] == '2026-03-17' and len(series) == 117
gap = (day(P[12]['date']) - day(P[11]['date'])).days; assert P[12]['date'] == '2026-04-16' and f'{km(P[12]):.2f}' == '0.29' and 28 <= gap <= 31 and 'and a month later 0.29 km² again' in body, gap
assert K['pictures_since_first_water'] == L['pictures_since_first_water']['count'] == 117 and '117 clear pictures' in body and L['pictures_since_first_water']['first'] == '2025-05-13'
assert f"{F['km2_ever_water']:.2f}" == '0.33' and 'at least once' in body and '0.33 km² was water at least once' in body and f"{F['km2_always_water']:.2f}" == '0.17' and '0.17 km² every time' in body
nums = set(re.findall(r'\d[\d.]*\d|\d', body.replace('Sentinel-2', 'Sentinel').replace('Day 29', 'Day').replace('#30Day', '#Day'))); assert nums == {'2', '2025', '2026', '10', '23', '16', '0.30', '17', '0.18', '0.29', '117', '0.33', '0.17'}, nums
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Djibouti\w*|Eritrea\w*|Yemen\w*)\b', post); words = len(re.findall(r"[\w'’%-]+", body)); assert 100 <= words < 140, words
# the image: the key numbers file equals the tables; the outline edges equal the independent count of validation check 4; the sizes of the three PNGs
assert [(p['date'], p['water_km2']) for p in K['pictures']] == [(r['date'], km(r)) for r in P] and K['outline_segments_per_picture'] == V['checks']['4']['edges'] and K['frequency'] == F
assert '22 May 2025' in V['checks']['7']['agency_page_says'] and Image.open(O / 'Kalqoray_Dam_Trend_Day29_Raster_v1.png').size == (3600, 4200) and Image.open(O / 'Kalqoray_Dam_Trend_Day29_Raster_v1_600dpi.png').size == (7200, 8400) and Image.open(O / 'Kalqoray_Dam_Trend_Day29_Raster_v1_1200dpi.png').size == (14400, 16800)
print(f"post numbers match the tables: 20 pictures, 23 Apr 2025 dry, 16 May 2025 {km(P[1]):.4f} km2, 17 Mar 2026 {km(P[11]):.4f} km2 (lowest of the 117 clear pictures), 16 Apr 2026 {km(P[12]):.4f} km2 ({gap} days later), 117 pictures, ever {F['km2_ever_water']} / always {F['km2_always_water']} km2; no country named; {words} words before the credit line")
