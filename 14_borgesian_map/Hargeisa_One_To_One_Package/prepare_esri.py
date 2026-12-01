"""Day 14, Hargeisa down to one to one: turn the two saved Esri World Imagery pictures into arrays for the background of the close views (still version 5, video version 4).

Run from anywhere:   python -I prepare_esri.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted; fetched by fetch_esri.py on 2026-11-15)
  downloads/esri_world_imagery/spot_504m_60cm/world_imagery.jpg   1,008 m square at 0.60 m a pixel (1,680 x 1,680), centred on the corner chosen by prepare_data_v2.py, EPSG:32638
  downloads/esri_world_imagery/spot_2520m_3m/world_imagery.jpg    5,040 m square at 3.00 m a pixel (1,680 x 1,680), same centre
  downloads/esri_world_imagery/fetch_log.json                     what was asked and answered, the service's credit line, and the source and date of the imagery
Needs numpy and Pillow. No network. Nothing is resampled here.

Writes data/esri.npz (rgb06, ext06, rgb3, ext3; extents in metres from the corner: west, east, south, north) and data/esri_log.json.
"""
import hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads' / 'esri_world_imagery'
FILES = {'06': ('spot_504m_60cm', 'caa823b0c580e7dcafcee3a2e48cde221f3f8a5a4d4400e491696b48b8292d01', 504.0), '3': ('spot_2520m_3m', '385d6e4f4e1351e5d66eefcf459d1971e721fbe4a0d89b3f976dea3d4871ba4d', 2520.0)}
fl = json.loads((DL / 'fetch_log.json').read_text(encoding='utf-8'))
clean = json.loads((ROOT / 'data' / 'prepare_log_clean.json').read_text(encoding='utf-8'))
assert fl['corner_utm_e_n'] == clean['corner']['utm_e_n'], 'the pictures were fetched for another corner'
out, info = {}, {}
for key, (folder, h, half) in FILES.items():
    p = DL / folder / 'world_imagery.jpg'
    assert hashlib.sha256(p.read_bytes()).hexdigest() == h, f'{p} is not the file this package was built from'
    rec = next(i for i in fl['images'] if i['folder'] == folder); assert rec['sha256'] == h and rec['size_px'] == [1680, 1680]
    a = np.asarray(Image.open(p).convert('RGB')); assert a.shape == (1680, 1680, 3), a.shape
    out['rgb' + key] = a; out['ext' + key] = np.array([-half, half, -half, half])
    info[key] = {'file': rec['file'], 'sha256': h, 'size_px': [1680, 1680], 'metres_per_pixel': rec['metres_per_pixel'], 'half_width_m': half, 'mean_rgb': [round(float(v), 1) for v in a.reshape(-1, 3).mean(axis=0)],
                 'imagery_under_the_square': rec['imagery_under_the_square']}
src = sorted({(s['name'], s['provider'], s['source_date'], s['source_res_m']) for s in fl['images'][0]['imagery_under_the_square'].get('10', [])})
info.update({'credit_line_from_the_service': fl['service_copyright_text'], 'retrieved_utc': fl['retrieved_utc'], 'service': fl['service'], 'terms': fl['terms'],
             'source_under_the_spot_60cm_metadata_layer': [dict(name=a, provider=b, source_date=c, source_res_m=d) for a, b, c, d in src]})
np.savez_compressed(ROOT / 'data' / 'esri.npz', **out)
(ROOT / 'data' / 'esri_log.json').write_text(json.dumps(info, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: info[k] for k in ('credit_line_from_the_service', 'retrieved_utc', 'source_under_the_spot_60cm_metadata_layer')}, indent=1)); print({k: info[k]['mean_rgb'] for k in ('06', '3')})
