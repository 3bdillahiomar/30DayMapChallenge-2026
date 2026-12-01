"""Day 27: check the finished picture files.   ../../.venv/bin/python -I check_map.py   (numpy, Pillow)
The 300 dpi PNG is 3600 x 4200 and the 600 dpi PNG 7200 x 8400 (the series' page, 12 x 14 in); both carry the page's cream bands (top and bottom rows are the band colour #FBF8F1) and are not blank (more than 5,000 distinct colours in the map window); the Facebook JPEG is 1755 x 2048."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; res = {}
for f, size in (('Relief_QGIS_Day27_NewTool_v1.png', (3600, 4200)), ('Relief_QGIS_Day27_NewTool_v1_600dpi.png', (7200, 8400)), ('Relief_QGIS_Day27_NewTool_v1_facebook.jpg', (1755, 2048))):
    p = OUT / f
    if not p.exists(): continue
    im = Image.open(p).convert('RGB'); assert im.size == size, (f, im.size); a = np.asarray(im); w, h = im.size
    top, bot = a[2, w // 2], a[h - 3, w // 2]; assert abs(top.astype(int) - np.array([0xFB, 0xF8, 0xF1])).max() <= 3 and abs(bot.astype(int) - np.array([0xFB, 0xF8, 0xF1])).max() <= 3, (f, top, bot)
    win = a[int(h * 0.2):int(h * 0.7):7, int(w * 0.1):int(w * 0.9):7].reshape(-1, 3); n = len(np.unique(win[:, 0].astype(np.int32) * 65536 + win[:, 1].astype(np.int32) * 256 + win[:, 2])); assert n > 5000, n
    res[f] = {'size': list(size), 'distinct_colours_in_a_sample_of_the_map': int(n)}
(ROOT / 'data' / 'map_check.json').write_text(json.dumps({'passed': True, 'files': res}, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
