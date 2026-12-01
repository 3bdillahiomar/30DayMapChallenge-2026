"""Day 28 (hot ground): recompute every number of the LinkedIn post from the data, and check that the post names no country.   ../../.venv/bin/python -I check_post_numbers.py   (numpy; no network)"""
import json, math, re
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'
post = (ROOT / 'Post_Day28_Hot_Ground_LinkedIn.txt').read_text(encoding='utf-8'); body = post.split('Data:')[0]
Z = np.load(DATA / 'lst.npz'); HOT, WHEN, CNT, LAKE = Z['hottest'], Z['month'], Z['count'], Z['lake']; BW, BS, BE, BN = [float(v) for v in Z['box']]; RES = float(Z['res']); HEI, WID = HOT.shape
V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6
lat = BN - (np.arange(HEI) + 0.5) * RES; lon = BW + (np.arange(WID) + 0.5) * RES; ok = ((lat >= -12.5) & (lat <= 18.8))[:, None] & ((lon >= 23) & (lon <= 52))[None, :] & np.isfinite(HOT) & (CNT >= 9) & ~LAKE
w = (np.cos(np.radians(lat))[:, None] * np.ones((1, WID)))[ok]; v = HOT[ok].astype(float); share = lambda t: 100 * float(w[v >= t].sum() / w.sum())
s43, s50 = share(43.0), share(50.0); assert s43 >= 50.0 and 'Half of the land passes 43 °C' in body, s43                       # half of the land (lakes left out) is at 43 degrees or more
assert 22.0 <= s50 < 25.0 and 'almost a quarter passes 50 °C' in body, s50
i = int(np.argmax(np.where(ok, HOT, -np.inf))); r, c = divmod(i, WID); top = float(HOT[r, c]); assert round(top) == 63 and int(WHEN[r, c]) == 4 and 'averaged 63 °C on the clear afternoons of April' in body, (top, int(WHEN[r, c]))
assert 12.0 < lat[r] < 14.5 and 40.0 < lon[c] < 42.5 and 'in the Danakil desert' in body, (lat[r], lon[c])                    # the hottest cell lies in the Danakil (about 12 to 14.5 N, 40 to 42.5 E)
at = lambda la, lo: float(HOT[int((BN - la) / RES), int((lo - BW) / RES)])
berbera, hargeisa = at(10.43555, 45.016415), at(9.560022, 44.06531); assert round(berbera) == 50 and "Berbera's ground reaches about 50 °C" in body, berbera; assert round(hargeisa) == 42 and 'Hargeisa, up on the plateau, about 42 °C' in body, hargeisa
peaks = {'Mount Kenya': at(-0.15, 37.31), 'Kilimanjaro': at(-3.07, 37.35)}; assert all(17.0 <= t <= 23.0 for t in peaks.values()) and 'The highest mountains stay near 20 °C' in body, peaks
off = V['checks']['4']['second_minus_map_c']['median']; assert round(off) == 5 and 'reads about 5 degrees higher' in body and V['checks']['4']['share_where_the_second_is_higher_pct'] > 90, off
assert abs(0.05 * math.pi / 180 * 6371.0 - 5.6) < 0.05 and 'cells of about 5.6 km' in body
nums = set(re.findall(r'\d[\d.,]*\d|\d', body)) - {'28', '30'}; assert nums == {'2025', '5.6', '43', '50', '63', '42', '20', '5'}, nums
assert not re.search(r'\b(Somali\w*|Ethiopia\w*|Kenya\w*|Tanzania\w*|Uganda\w*|Rwanda\w*|Burundi\w*|Eritrea\w*|Djibouti\w*|Sudan\w*|Yemen\w*|Malawi\w*|Congo\w*|Saudi\w*)\b', post)
words = len(re.findall(r"[\w'’-]+", body)); assert words < 140, words
print(f'post numbers match the data: {s43:.1f} % of the land at 43 or more, {s50:.1f} % at 50 or more, hottest cell {top:.1f} (April, {lat[r]:.2f} N {lon[c]:.2f} E), Berbera {berbera:.1f}, Hargeisa {hargeisa:.1f}, peaks {peaks}, second method +{off}; no country named; {words} words before the credit line')
