"""Day 17 (Light & dark), The Horn of Africa at night: check the combined picture by other routes.

Run after prepare_data.py:   python -I validate_night.py

 1. tile      the pictures were fetched through the service's WMS route. One tile of the same layer and day (9 November) fetched through its tile route (WMTS), which serves the stored
              tiles untouched, must hold exactly the same tones in the same pixels: so nothing was resampled or shifted on the way.
 2. median    600 random pixels: the six tones are read again with Pillow's getpixel, turned into radiance with a colour map parsed here a second time, and their median taken with
              Python's statistics module. It must be the stored value.
 3. places    lights where towns are. Of the 20 most populous Natural Earth places in the window, how many have a light (1 nW/(cm2 sr) or more in the combined picture) within 10 km;
              and how many would if the picture were mirrored north-south, mirrored east-west, or shifted by 50 km. A misplaced or flipped picture would lose its towns.
Writes data/validation_log.json and stops if a check fails. Needs numpy and Pillow. No network.
"""
import json, math, re, statistics
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads' / 'nasa_gibs', ROOT / 'data'
flog = json.loads((DL / 'fetch_log.json').read_text(encoding='utf-8')); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
G = flog['degrees_per_pixel']; C0, C1 = flog['columns_from_180W']; R0, R1 = flog['rows_from_90N']; DAYS = flog['days']
z = np.load(DATA / 'night.npz'); med = z['median']; H, W = med.shape

# ---------------------------------------------------------------- 1. the tile route against the picture
lvl, trow, tcol = flog['wmts_tile_level_row_col']
tile_path = next((DL / 'wmts_check').glob('tile_*.png')); tile = np.asarray(Image.open(tile_path).convert('RGBA'))
pic = np.asarray(Image.open(DL / '2026-11-09' / 'night.png').convert('RGBA'))
r_a, c_a = trow * 512 - R0, tcol * 512 - C0                                                         # where the tile's top left pixel falls in the picture
assert 0 <= r_a and r_a + 512 <= H and 0 <= c_a and c_a + 512 <= W, 'the check tile is not wholly inside the picture'
same = (pic[r_a:r_a + 512, c_a:c_a + 512] == tile).all(axis=2)
off_by_one = {k: round(100 * float((pic[r_a + dy:r_a + dy + 512, c_a + dx:c_a + dx + 512] == tile).all(axis=2).mean()), 2) for k, (dy, dx) in {'one pixel south': (1, 0), 'one pixel east': (0, 1)}.items()}
ok1 = bool(same.all())

# ---------------------------------------------------------------- 2. the median by a second calculation
cm = (DL / 'colormap' / 'VIIRS_DayNightBand_At_Sensor_Radiance.xml').read_text(encoding='utf-8')
value = {}
for m in re.finditer(r'<ColorMapEntry ([^>]*)/>', cm):
    att = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
    if att.get('transparent') == 'true':
        continue
    a, b = (float(v) for v in att['value'].strip('[]()').split(','))
    value[int(att['rgb'].split(',')[0])] = 38.2 if b > 1000 else (a + b) / 2
ims = [Image.open(DL / d / 'night.png') for d in DAYS]
rng = np.random.default_rng(17); N = 600
rr = rng.integers(0, H, N); cc = rng.integers(0, W, N)
bright = np.argwhere(med >= 5.0); pick = bright[rng.choice(len(bright), 100, replace=False)]        # and 100 pixels that are lit, so the test is not only about dark ones
rr = np.concatenate([rr, pick[:, 0]]); cc = np.concatenate([cc, pick[:, 1]])
worst = 0.0
for r, c in zip(rr.tolist(), cc.tolist()):
    six = [value[im.getpixel((c, r))[0]] for im in ims]
    worst = max(worst, abs(statistics.median(six) - float(med[r, c])))
ok2 = worst < 1e-3

# ---------------------------------------------------------------- 3. lights where towns are, and not if the picture were turned or moved
top = sorted(log['places'], key=lambda t: -t['pop_max'])[:20]
km_lat = log['window_lon_lat']['metres_per_degree_at_that_latitude']['latitude'] / 1000.0
n10 = int(math.ceil(10.0 / (G * km_lat)))
yy, xx = np.mgrid[-n10:n10 + 1, -n10:n10 + 1]; disc = (np.hypot(yy, xx) * G * km_lat) <= 10.0
def lit(arr, shift_px=(0, 0)):
    n = 0
    for t in top:
        r = int((90 - t['lat']) / G) - R0 + shift_px[0]; c = int((t['lon'] + 180) / G) - C0 + shift_px[1]
        if n10 <= r < H - n10 and n10 <= c < W - n10 and float(arr[r - n10:r + n10 + 1, c - n10:c + n10 + 1][disc].max()) >= 1.0:
            n += 1
    return n
s50 = int(round(50.0 / (G * km_lat)))
found = {'as it is': lit(med), 'mirrored north-south': lit(med[::-1]), 'mirrored east-west': lit(med[:, ::-1]), 'shifted 50 km north': lit(med, (s50, 0)), 'shifted 50 km south': lit(med, (-s50, 0)),
         'shifted 50 km east': lit(med, (0, -s50)), 'shifted 50 km west': lit(med, (0, s50))}
ok3 = found['as it is'] >= 17 and max(v for k, v in found.items() if k != 'as it is') <= found['as it is'] - 8
offs = [t['brightest_pixel_km_from_the_point'] for t in top if t['median_within_10_km'] >= 1.0]
out = {'1_tile_route_against_the_picture': {'tile': tile_path.name, 'pixels_compared': int(same.size), 'identical_pct': round(100 * float(same.mean()), 4), 'identical_pct_if_the_picture_were_off_by': off_by_one, 'passed': ok1},
       '2_median_by_a_second_calculation': {'pixels_tested': int(len(rr)), 'of_which_lit_5_or_more': 100, 'largest_difference': round(worst, 6), 'passed': ok2},
       '3_lights_where_towns_are': {'places_tested': [t['nameascii'] for t in top], 'with_a_light_within_10_km': found, 'without_a_light': [t['nameascii'] for t in top if t['median_within_10_km'] < 1.0],
                                    'km_from_the_natural_earth_point_to_the_brightest_pixel': {'median': round(float(np.median(offs)), 2), 'largest': round(float(max(offs)), 2)}, 'passed': bool(ok3)}}
(DATA / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out, indent=1))
assert ok1, 'the tile and the picture differ'
assert ok2, 'the stored median does not match the second calculation'
assert ok3, 'the lights are not where the towns are'
