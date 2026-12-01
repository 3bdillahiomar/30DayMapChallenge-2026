"""#30DayMapChallenge 2026 | Day 28: Feeling | How hot the ground gets in East Africa. Step 2: turn the colours back into temperatures and find each place's hottest month. No network.   ../../.venv/bin/python -I prepare_lst.py

Reads (SHA-256 asserted against downloads/gibs_lst/files.csv)
  downloads/gibs_lst/lst_2025-MM.png   twelve monthly pictures of layer MODIS_Aqua_L3_Land_Surface_Temp_Monthly_Day (NASA GIBS): the monthly mean DAYTIME temperature of the land surface from the MODIS instrument on the Aqua satellite
                                       (product MYD11C3, a 0.05 degree grid, about 5.6 km; GIBS serves it on its finer picture grid of 0.017578125 degree, so three picture pixels show one data cell)
  downloads/gibs_lst/colormap.xml      the colour map: 251 colours, each a step of 0.6 K between 200 K and 350 K, one colour below and one above, and one "fill" colour (no data: water, or no clear view in the month)
  inputs/geometry.npz                  the map geometry of the Day 24 East Africa maps (a copy; Natural Earth 1:10m), for the frame, the land and the places
Each pixel's colour is looked up in the colour map; its temperature is the middle of its step (so it is known to within 0.3 K), in degrees Celsius (K - 273.15). A colour that is not in the map stops the script.
For every pixel: the HOTTEST of the twelve monthly values of 2025, which month that was, and how many months have a value. A pixel is kept if at least 9 of the 12 months have a value.
"Daytime" is the time of the satellite's pass, in the afternoon; a monthly value is the mean of the days with a clear view. It is the temperature of the ground's surface (bare soil, rock, leaves, roofs), not of the air.
The product also has values over lakes (the water's surface). The map draws Natural Earth's lakes over them, and the numbers leave out every pixel whose centre lies in one of those lakes. Along the coast the product's cells reach a little past
Natural Earth's coastline (a cell is about 5.6 km); those cells are kept.
Numbers (area-weighted by the cosine of the latitude): the median and the percentiles of the hottest-month temperature over the land in the frame, the shares of land at 40, 50 and 55 degrees or more, the hottest pixel, the month that is hottest most often, and the value at seven places (Natural Earth's points).
Writes data/lst.npz (hottest-month temperature, month, months with a value, the twelve months, the lake pixels), data/lst_log.json. Needs numpy, Pillow and matplotlib (for the point-in-polygon test).
"""
import csv, hashlib, json, math, re
from pathlib import Path
import numpy as np
from PIL import Image
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DL, DATA, IN = ROOT / 'downloads' / 'gibs_lst', ROOT / 'data', ROOT / 'inputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
files = {r['file']: r for r in csv.DictReader(open(DL / 'files.csv', newline='', encoding='utf-8'))}
for n, r in files.items(): assert sha(DL / n) == r['sha256'], n
G = json.loads((DL / 'grid.json').read_text(encoding='utf-8')); RES = G['degrees_per_pixel']; BW, BS, BE, BN = G['box_west_south_east_north']; WID, HEI = G['width'], G['height']
# ---- the colour map: rgb -> (lower K, upper K)
x = (DL / 'colormap.xml').read_text(encoding='utf-8'); ent = re.findall(r'<ColorMapEntry rgb="(\d+),(\d+),(\d+)" transparent="(\w+)" sourceValue="[^"]*"(?: value="\[([\d.]+),([\d.]+)\)")?(?: nodata="true")? ref="(\d+)"/>', x)
assert len(ent) == 253, len(ent)
lut = {}; FILL = None
for r_, g_, b_, tr, lo, hi, ref in ent:
    key = (int(r_) << 16) | (int(g_) << 8) | int(b_)
    if tr == 'true': FILL = key; continue
    assert key not in lut, 'two steps share a colour'; lut[key] = (float(lo), float(hi), int(ref))
steps = sorted(lut.values(), key=lambda v: v[2]); assert len(steps) == 252 and all(abs((b[0] - a[0]) - 0.6) < 1e-6 for a, b in zip(steps[1:-2], steps[2:-1])), 'the steps are not 0.6 K'
def decode(path):
    im = Image.open(path).convert('RGBA'); a = np.asarray(im); assert a.shape == (HEI, WID, 4), a.shape
    key = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2].astype(np.int64); out = np.full((HEI, WID), np.nan, np.float32); seen = np.zeros((HEI, WID), bool)
    transparent = a[..., 3] == 0; seen |= transparent
    for k, (lo, hi, ref) in lut.items():
        m = (key == k) & ~transparent
        if m.any():
            mid = (lo + hi) / 2 if 1 < ref < 252 else (lo if ref == 252 else hi)                 # the open steps at the two ends: their inner edge
            out[m] = mid - 273.15; seen |= m
    assert seen.all(), (path.name, 'colours that are not in the colour map:', int((~seen).sum()))
    return out, int((a[..., 3] != 0).sum()), int(((key == [k for k, v in lut.items() if v[2] == 1][0]) & ~transparent).sum()), int(((key == [k for k, v in lut.items() if v[2] == 252][0]) & ~transparent).sum())
months = []; info = {}
for m in range(1, 13):
    a, nval, n_low, n_high = decode(DL / f'lst_2025-{m:02d}.png'); months.append(a); info[f'2025-{m:02d}'] = {'pixels_with_a_value': nval, 'below_200_K': n_low, 'at_or_above_350_K': n_high, 'mean_c': round(float(np.nanmean(a)), 2)}
M = np.stack(months); have = np.isfinite(M); count = have.sum(axis=0); Mx = np.where(have, M, -999.0); hot = Mx.max(axis=0); when = Mx.argmax(axis=0) + 1
keep = count >= 9; hot = np.where(keep, hot, np.nan).astype(np.float32); when = np.where(keep, when, 0).astype(np.uint8)
lat = BN - (np.arange(HEI) + 0.5) * RES; lon = BW + (np.arange(WID) + 0.5) * RES; wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, WID))
W_, S_, E_, N_ = G['frame']; inframe = ((lat >= S_) & (lat <= N_))[:, None] & ((lon >= W_) & (lon <= E_))[None, :]
# ---- lakes: the product has values over lakes too (the water's surface). They are left out of the numbers: every pixel whose centre lies in a lake of Natural Earth (the lakes the map draws over the picture).
z = np.load(IN / 'geometry.npz'); assert sha(IN / 'geometry.npz').startswith('4e1f98362d5d7436'); R_, LON0, LAT0 = 6371.0, 37.5, 3.0; kx = R_ * 1000 * math.cos(math.radians(LAT0)); lake = np.zeros((HEI, WID), bool)
for hole in (False, True):                                                                       # first the lakes, then the islands in them
    for i in range(len(z['lake_off']) - 1):
        if bool(z['lake_hole'][i]) != hole: continue
        xy = z['lake_xy'][z['lake_off'][i]:z['lake_off'][i + 1]].astype(float); lo_ = LON0 + np.degrees(xy[:, 0] / kx); la_ = np.degrees(xy[:, 1] / (R_ * 1000))
        c_a, c_b = max(int((lo_.min() - BW) / RES), 0), min(int((lo_.max() - BW) / RES) + 1, WID); r_a, r_b = max(int((BN - la_.max()) / RES), 0), min(int((BN - la_.min()) / RES) + 1, HEI)
        if c_a >= c_b or r_a >= r_b: continue
        gx, gy = np.meshgrid(lon[c_a:c_b], lat[r_a:r_b]); inside = MPath(np.column_stack([lo_, la_])).contains_points(np.column_stack([gx.ravel(), gy.ravel()])).reshape(gy.shape)
        lake[r_a:r_b, c_a:c_b] = np.where(inside, not hole, lake[r_a:r_b, c_a:c_b])
ok = keep & inframe & ~lake
def wq(v, w, q):
    o = np.argsort(v); cw = np.cumsum(w[o]); return float(v[o][np.searchsorted(cw, q * cw[-1])])
v, w = hot[ok], wgt[ok]; km2 = (RES * 111.195) ** 2
log = {'layer': G['layer'], 'fetched': max(r['checked_utc'] for r in files.values())[:10], 'product': 'MYD11C3 (MODIS/Aqua Land Surface Temperature/Emissivity Monthly L3 Global 0.05Deg CMG), versions 006 and 061 named by the service', 'year': 2025, 'grid': G, 'colour_steps': {'n': 251, 'step_K': 0.6, 'from_K': 200.0, 'to_K': 350.0}, 'months': info,
       'frame': {'pixels_in_frame': int(inframe.sum()), 'pixels_kept_9_months_or_more': int(ok.sum()), 'lake_pixels_left_out': int((keep & inframe & lake).sum()), 'lake_area_km2_left_out': round(float((wgt[keep & inframe & lake] * (RES * 111.195) ** 2).sum()), 0), 'pixels_with_a_value_in_some_month_but_fewer_than_9': int((inframe & (count > 0) & ~keep).sum()), 'pixels_with_all_12_months': int((inframe & (count == 12)).sum()),
                 'land_area_km2_kept': round(float((w * km2).sum()), 0)},
       'hottest_month_c': {'median': round(wq(v, w, 0.5), 1), 'p05': round(wq(v, w, 0.05), 1), 'p25': round(wq(v, w, 0.25), 1), 'p75': round(wq(v, w, 0.75), 1), 'p95': round(wq(v, w, 0.95), 1), 'min': round(float(v.min()), 1), 'max': round(float(v.max()), 1),
                           'share_of_land_pct': {f'{t}_or_more': round(100 * float(w[v >= t].sum() / w.sum()), 2) for t in (30, 40, 45, 50, 55, 60)}},
       'hottest_month_which': {str(k): round(100 * float(wgt[ok & (when == k)].sum() / w.sum()), 2) for k in range(1, 13)}}
i = np.nanargmax(np.where(ok, hot, np.nan)); r_, c_ = divmod(int(i), WID); log['hottest_pixel'] = {'c': round(float(hot[r_, c_]), 1), 'lat': round(float(lat[r_]), 3), 'lon': round(float(lon[c_]), 3), 'month': int(when[r_, c_])}
i = np.nanargmin(np.where(ok, hot, np.nan)); r_, c_ = divmod(int(i), WID); log['coolest_pixel'] = {'c': round(float(hot[r_, c_]), 1), 'lat': round(float(lat[r_]), 3), 'lon': round(float(lon[c_]), 3), 'month': int(when[r_, c_])}
PLACES = {'Hargeisa': (9.560022, 44.06531), 'Berbera': (10.43555, 45.016415), 'Addis Ababa': (9.035256, 38.698059), 'Nairobi': (-1.283347, 36.816657), 'Mogadishu': (2.068627, 45.364732), 'Djibouti': (11.595014, 43.148002), 'Kampala': (0.316659, 32.583324)}      # Natural Earth populated places (the points of earlier days)
log['places'] = {}
for nm, (la, lo) in PLACES.items():
    r_, c_ = int((BN - la) / RES), int((lo - BW) / RES); win = hot[r_ - 4:r_ + 5, c_ - 4:c_ + 5]; mm = M[:, r_, c_]
    log['places'][nm] = {'hottest_month_c': None if not np.isfinite(hot[r_, c_]) else round(float(hot[r_, c_]), 1), 'month': int(when[r_, c_]), 'coolest_month_c': None if not np.isfinite(mm).any() else round(float(np.nanmin(mm)), 1), 'months_with_a_value': int(count[r_, c_]),
                         'median_within_about_8_km_c': None if not np.isfinite(win).any() else round(float(np.nanmedian(win)), 1)}
DATA.mkdir(exist_ok=True)
np.savez_compressed(DATA / 'lst.npz', hottest=hot, month=when, count=count.astype(np.uint8), months=M.astype(np.float32), lake=lake, box=np.array([BW, BS, BE, BN]), res=np.array(RES))
(DATA / 'lst_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print(json.dumps({k: log[k] for k in ('frame', 'hottest_month_c', 'hottest_month_which', 'hottest_pixel', 'coolest_pixel', 'places')}, indent=1)); print({k: (v['pixels_with_a_value'], v['mean_c']) for k, v in info.items()})
