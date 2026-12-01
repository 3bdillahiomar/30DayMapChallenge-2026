"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa, made in R with rayshader. Step 4: checks of the 3D picture and of the positions found in it, WITHOUT R.   ../../.venv/bin/python -I check_scene.py   (numpy, Pillow; no network)

Five checks; make_map.R refuses to run unless all five passed (data/scene_check.json).
 1. The files: scene.png is 7,200 x 6,280 px with transparency; the block lies inside the picture with at least 2 % to spare on every side; scene_half.png is the mean of 2 x 2 pixels of it (colours weighted by opacity), recomputed here.
 2. The middle line: the strip is laid along the line Berbera - Hargeisa and the camera looks along it, so Berbera, Hargeisa and the four balls in the air above the line must all fall on the vertical middle of the picture
    (within 0.2 % of its width).
 3. The cross-ratio. Four points on one straight line keep their cross-ratio in any perspective picture. The four balls in the air sit on one line at 0, 50, 100 km and at the line's end: the cross-ratio of their positions in the
    picture must equal that of their distances (within 1 %). This tests the perspective and the way positions are found, without knowing the camera.
 4. Left and right, near and far: grid north in the strip points towards the viewer and to the right (from strip.json), so the head of the north arrow must lie lower and further right in the picture than its tail; Hargeisa lies
    higher in the picture than Berbera; a ball on the ground lies lower in the picture than the ball in the air above it.
 5. What lies under the marks: sea (pale blue) under both ends of the north arrow and under the name of the sea; land under Hargeisa; sea AND land within 1.2 % of the picture's width around Berbera (a town on the coast).
"""
import csv, json
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'
S = json.loads((DATA / 'strip.json').read_text(encoding='utf-8')); R = json.loads((DATA / 'render_log.json').read_text(encoding='utf-8'))
Q = {r['name']: r for r in csv.DictReader(open(DATA / 'scene_points.csv', newline='', encoding='utf-8'))}; fx = lambda n: float(Q[n]['x_frac']); fy = lambda n: float(Q[n]['y_frac'])
log = {'checks_done': 0, 'passed': False, 'checks': {}}
def done(n, name, **kw): log['checks'][str(n)] = {'name': name, **kw}; log['checks_done'] = n; print(f'check {n} passed: {name}', json.dumps(kw)[:420], flush=True)

# ---------------------------------------------------------------- 1. the files
im = Image.open(DATA / 'scene.png'); assert im.mode == 'RGBA' and im.size == (7200, 6280) == tuple(R['picture_px']), (im.mode, im.size); a = np.asarray(im); H, W = a.shape[:2]
alpha = a[..., 3]; ys, xs = np.nonzero(alpha > 0); box = [xs.min() / W, (xs.max() + 1) / W, ys.min() / H, (ys.max() + 1) / H]; assert box[0] > 0.02 and box[1] < 0.98 and box[2] > 0.02 and box[3] < 0.98, box
hf = np.asarray(Image.open(DATA / 'scene_half.png')); assert hf.shape == (H // 2, W // 2, 4)
al = alpha.astype(np.float64) / 255; blk = lambda z: (z[0::2, 0::2] + z[1::2, 0::2] + z[0::2, 1::2] + z[1::2, 1::2]) / 4; a2 = blk(al); worst = 0.0
for k in range(3):
    v = blk(a[..., k].astype(np.float64) / 255 * al); mine = np.where(a2 > 0, v / np.maximum(a2, 1e-12), 0.0); d = np.abs(mine * 255 - hf[..., k]); worst = max(worst, float(d[a2 > 0.02].max()))          # nearly transparent pixels: the colour does not matter
worst_a = float(np.abs(a2 * 255 - hf[..., 3]).max()); assert worst <= 1.0 and worst_a <= 0.51, (worst, worst_a)
done(1, 'the picture files', picture_px=[W, H], block_from_left_to_right=[round(box[0], 3), round(box[1], 3)], block_from_top_to_bottom=[round(box[2], 3), round(box[3], 3)], opaque_share_pct=round(100 * float((alpha == 255).mean()), 2),
     half_size_largest_colour_difference_of_255=round(worst, 2), half_size_largest_opacity_difference_of_255=round(worst_a, 2))

# ---------------------------------------------------------------- 2. the middle line
mid = {n: round(fx(n), 5) for n in ('Berbera', 'Hargeisa', 'air_0', 'air_50', 'air_100', 'air_end')}; assert all(abs(v - 0.5) < 0.002 for v in mid.values()), mid
done(2, 'the six marks on the line fall on the vertical middle of the picture', x_as_fraction_of_the_width=mid)

# ---------------------------------------------------------------- 3. the cross-ratio of the four balls in the air
dist = [0.0, 50000.0, 100000.0, S['line_length_grid_m']]; yy = [fy(n) for n in ('air_0', 'air_50', 'air_100', 'air_end')]; cr = lambda p: ((p[2] - p[0]) * (p[3] - p[1])) / ((p[2] - p[1]) * (p[3] - p[0]))
want, got = cr(dist), cr(yy); assert abs(got / want - 1) < 0.01 and yy[0] > yy[1] > yy[2] > yy[3], (want, got, yy)
done(3, 'cross-ratio of four points on a line', from_the_distances=round(want, 5), from_the_picture=round(got, 5), difference_pct=round(100 * (got / want - 1), 3), y_as_fraction_of_the_height=[round(v, 5) for v in yy])

# ---------------------------------------------------------------- 4. left and right, near and far
north_along, north_right = S['unit_along'][1], S['unit_across_right'][1]; assert north_along < 0 and north_right > 0                       # grid north (0, 1): towards the viewer and to the right
assert fy('arrow_head') > fy('arrow_tail') and fx('arrow_head') > fx('arrow_tail') and fy('Hargeisa') < fy('Berbera') and fy('Berbera') > fy('air_0') and fy('Hargeisa') > fy('air_end')
done(4, 'left and right, near and far', north_in_the_strip={'along_the_line': round(north_along, 4), 'to_the_right': round(north_right, 4)}, arrow_tail=[round(fx('arrow_tail'), 4), round(fy('arrow_tail'), 4)], arrow_head=[round(fx('arrow_head'), 4), round(fy('arrow_head'), 4)],
     berbera_y=round(fy('Berbera'), 4), hargeisa_y=round(fy('Hargeisa'), 4))

# ---------------------------------------------------------------- 5. what lies under the marks
sea_rgb = np.array([int(R['sea_colour'][i:i + 2], 16) for i in (1, 3, 5)], float)
def patch(x, y, r): c, rw = int(x * W), int(y * H); return a[max(rw - r, 0):rw + r + 1, max(c - r, 0):c + r + 1].astype(float)
def is_sea(px): return (px[..., 3] == 255) & (px[..., 2] > px[..., 0] + 6) & (np.abs(px[..., :3] / np.maximum(px[..., :3].sum(axis=-1, keepdims=True), 1) - sea_rgb / sea_rgb.sum()).max(axis=-1) < 0.02)      # blue above red, and the sea's proportions of red, green, blue
def is_land(px): return (px[..., 3] == 255) & (px[..., 0] > px[..., 2] + 10)                                                             # the height colours are all warmer than the sea
K = json.loads((ROOT / 'outputs' / 'Relief_Rayshader_Key_numbers.json').read_text(encoding='utf-8')) if (ROOT / 'outputs' / 'Relief_Rayshader_Key_numbers.json').exists() else None
GULF = (0.705, 0.685)                                                                                                                       # where make_map.R writes the name of the sea (fractions of the picture)
res = {}
for nm, (x, y) in {'arrow_tail': (fx('arrow_tail'), fy('arrow_tail')), 'arrow_head': (fx('arrow_head'), fy('arrow_head')), 'name_of_the_sea': GULF}.items(): s = float(is_sea(patch(x, y, 40)).mean()); assert s > 0.98, (nm, s); res[nm] = {'sea_share': round(s, 3)}
s = float(is_land(patch(fx('Hargeisa'), fy('Hargeisa'), 40)).mean()); assert s > 0.98, s; res['Hargeisa'] = {'land_share': round(s, 3)}
pb = patch(fx('Berbera'), fy('Berbera'), int(0.012 * W)); sb, lb = float(is_sea(pb).mean()), float(is_land(pb).mean()); assert sb > 0.05 and lb > 0.05, (sb, lb); res['Berbera'] = {'sea_share': round(sb, 3), 'land_share': round(lb, 3)}
src = (ROOT / 'make_map.R').read_text(encoding='utf-8'); assert 'GULF <- c(0.705, 0.685)' in src                                           # the page script writes the name where it was tested
done(5, 'what lies under the marks', **res)
log['passed'] = True
(DATA / 'scene_check.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print('ALL 5 CHECKS PASSED')
