"""Day 14, Hargeisa down to one to one: turn the two saved Sentinel-2 windows into arrays for the background of version 2.

Run from anywhere:   python -I prepare_sentinel.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted; fetched by fetch_sentinel.py on 2026-11-13)
  downloads/sentinel2/S2C_38PLR_20261102_window10m/TCI_window_10m.tif   Sentinel-2C true colour, 2 November 2026, tile 38PLR: 1,001 x 1,001 native 10 m pixels, EPSG:32638, 8-bit RGB
  downloads/sentinel2/S2C_20261102_mosaic40m/TCI_40m.tif                the same pass, tiles 38PLR, 38PMR, 38PLS and 38PMS, a 92 km square averaged to 40 m (2,300 x 2,300 pixels)
Tools: gdal_translate from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Nothing is resampled here. The arrays are stored with their extents in metres from the corner used by prepare_data.py, so that make_map_v2.py can lay them under the outlines.
Writes data/sentinel.npz (rgb10, ext10, rgb40, ext40) and data/sentinel_log.json.
"""
import hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL = ROOT / 'downloads' / 'sentinel2'
F10 = (DL / 'S2C_38PLR_20261102_window10m' / 'TCI_window_10m.tif', '0a267af60e392951782fa10672d55575f4905299cccf29cd7b5467a0f8121772', 1001, 10.0, (392300.0, 1062570.0))
F40 = (DL / 'S2C_20261102_mosaic40m' / 'TCI_40m.tif', '8b77709daef671fa2296d5b818d6eb009841bdb633067814506e21c2d31b1e41', 2300, 40.0, (351320.0, 1103560.0))
log0 = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
CX, CY = log0['corner']['utm_e_n']
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
out, info = {}, {}
with tempfile.TemporaryDirectory() as td:
    for key, (path, h, n, res, (ox, oy)) in (('10', F10), ('40', F40)):
        assert sha(path) == h, f'{path.name} is not the file this package was built from'
        j = json.loads(subprocess.run([shutil.which('gdalinfo', path=env['PATH']), '-json', str(path)], capture_output=True, text=True, env=env).stdout)
        gt = j['geoTransform']; assert j['size'] == [n, n] and gt[0] == ox and gt[3] == oy and gt[1] == res and gt[5] == -res and len(j['bands']) == 3, (j['size'], gt)
        assert '32638' in json.dumps(j['coordinateSystem'])
        b = Path(td) / f'{key}.bin'
        r = subprocess.run([shutil.which('gdal_translate', path=env['PATH']), '-q', '-of', 'ENVI', '-co', 'INTERLEAVE=BIP', str(path), str(b)], capture_output=True, text=True, env=env); assert r.returncode == 0, r.stderr[:300]
        a = np.fromfile(b, np.uint8).reshape(n, n, 3)                                               # row 0 = the northern edge
        out['rgb' + key] = a
        out['ext' + key] = np.array([ox - CX, ox + n * res - CX, oy - n * res - CY, oy - CY])       # west, east, south, north in metres from the corner
        black = (a == 0).all(axis=2)
        info[key] = {'file': str(path.relative_to(ROOT)), 'sha256': h, 'size': [n, n], 'pixel_m': res, 'extent_from_the_corner_m': [float(v) for v in out['ext' + key]],
                     'pixels_with_no_data_pct': round(100 * float(black.mean()), 4), 'mean_rgb': [round(float(v), 1) for v in a[~black].mean(axis=0)]}
ix, iy = int((CX - F10[4][0]) // 10), int((F10[4][1] - CY) // 10)
px = out['rgb10'][iy, ix]
info['pixel_under_the_corner'] = {'column': ix, 'row': iy, 'west_edge_from_the_corner_m': round(F10[4][0] + ix * 10 - CX, 1), 'south_edge_from_the_corner_m': round(F10[4][1] - (iy + 1) * 10 - CY, 1), 'rgb': [int(v) for v in px]}
items = {p.stem[5:]: json.loads(p.read_text(encoding='utf-8')) for p in sorted((DL / 'S2C_20261102_mosaic40m').glob('item_*.json'))}
info['scenes'] = {k: {kk: v[kk] for kk in ('datetime', 'platform', 'grid_code', 'cloud_cover_pct', 'nodata_pixel_pct', 'product_uri')} for k, v in items.items()}
np.savez_compressed(ROOT / 'data' / 'sentinel.npz', **out)
(ROOT / 'data' / 'sentinel_log.json').write_text(json.dumps(info, indent=1) + '\n', encoding='utf-8')
print(json.dumps(info, indent=1))
