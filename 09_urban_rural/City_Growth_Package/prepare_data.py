"""Day 9 (Urban-rural), second idea | How four cities grew: cut a window around each city from the GHSL built-up rasters of five years.

Run from anywhere:   python -I prepare_data.py

Inputs (read only):
  downloads/ghsl_built_s/E{1975,1990,2000,2010,2020}_{R8_C23,R9_C23}/*.zip    GHS-BUILT-S R2023A, 100 m, World Mollweide (ESRI:54009), built-up surface in square metres per cell (JRC, CC BY 4.0).
                                                                              R8_C23 holds Hargeisa, Burco and Garoowe; R9_C23 holds Mogadishu.
  ../Built_Land_Package/data/urban_centres_mollweide.geojson                  the GHSL urban-centre polygons (ESRI:54009); a city's seed is the vertex mean of its polygon (the same seed rule as Day 10).
Uses the GDAL command-line tool gdal_translate found on PATH (GDAL 3.13.1 was used) with GDAL_PAM_ENABLED=NO (no sidecar files). No network access.

Writes to data/: hargeisa.npz, mogadishu.npz, garoowe.npz, burco.npz (a 600 x 600 window of 100 m cells for each of the five years, plus the window's upper-left corner) and prepare_log.json
(the SHA-256 of every zip, the checks on every raster, and the number of cells and square kilometres above three built-up thresholds, so the choice of threshold can be seen).
"""
import hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DL, DATA = ROOT / 'downloads' / 'ghsl_built_s', ROOT / 'data'
DATA.mkdir(exist_ok=True)
UC = ROOT.parent / 'Built_Land_Package' / 'data' / 'urban_centres_mollweide.geojson'
YEARS = (1975, 1990, 2000, 2010, 2020)
CITIES = {'Hargeisa': ('Hargeisa', 'R8_C23'), 'Burco': ('Burao', 'R8_C23'), 'Garoowe': ('Garoowe', 'R8_C23'), 'Mogadishu': ('Mogadishu', 'R9_C23')}      # map name -> (name in the GHSL layer, tile)
TILE_UL = {'R8_C23': (3959000.0, 2000000.0), 'R9_C23': (3959000.0, 1000000.0)}                                                                    # from gdalinfo: origin of each tile
HALF_M, CELL = 30000.0, 100.0
NODATA = 65535
THRESH = (250, 500, 1000)                                                                                                                         # square metres of built-up surface in a 10,000 m2 cell
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
gdal_translate = shutil.which('gdal_translate'); assert gdal_translate, 'gdal_translate not found on PATH'

fc = json.loads(UC.read_text(encoding='utf-8'))
log = {'uc_file_sha256': sha(UC), 'zips': {}, 'cities': {}}
for name, (ghsl_name, tile) in CITIES.items():
    f = [x for x in fc['features'] if x['properties']['gc_ucn_mai'] == ghsl_name]
    assert len(f) == 1, name
    g = f[0]['geometry']
    ring = np.array(g['coordinates'][0] if g['type'] == 'Polygon' else g['coordinates'][0][0])
    sx, sy = (float(v) for v in ring.mean(0))
    ulx = round(sx / CELL) * CELL - HALF_M; uly = round(sy / CELL) * CELL + HALF_M                       # the window is aligned to the 100 m grid of the tile
    assert (ulx - TILE_UL[tile][0]) % CELL == 0 and (TILE_UL[tile][1] - uly) % CELL == 0
    lrx, lry = ulx + 2 * HALF_M, uly - 2 * HALF_M
    assert TILE_UL[tile][0] <= ulx and lrx <= TILE_UL[tile][0] + 1e6 and TILE_UL[tile][1] - 1e6 <= lry and uly <= TILE_UL[tile][1], f'{name}: the window leaves tile {tile}'
    arrays, per_year = {}, {}
    for y in YEARS:
        stem = f'GHS_BUILT_S_E{y}_GLOBE_R2023A_54009_100_V1_0_{tile}'
        zp = DL / f'E{y}_{tile}' / f'{stem}.zip'
        log['zips'].setdefault(zp.name, {'sha256': sha(zp), 'bytes': zp.stat().st_size})
        with tempfile.TemporaryDirectory() as td:
            dst = Path(td) / 'w'
            env = dict(os.environ, GDAL_PAM_ENABLED='NO')
            r = subprocess.run([gdal_translate, '-q', '-of', 'ENVI', '-ot', 'UInt16', '-projwin', str(ulx), str(uly), str(lrx), str(lry), f'/vsizip/{zp}/{stem}.tif', str(dst)], capture_output=True, text=True, env=env)
            assert r.returncode == 0, r.stderr[:400]
            hdr = (Path(td) / 'w.hdr').read_text()
            h = {k.strip(): v.strip() for k, v in (l.split('=', 1) for l in hdr.splitlines() if '=' in l)}
            assert h['samples'] == '600' and h['lines'] == '600' and h['data type'] == '12' and h['byte order'] == '0' and h['bands'] == '1', h
            a = np.fromfile(dst, dtype='<u2').reshape(600, 600)
            assert not list(Path(td).glob('*.xml')), 'a sidecar file was written'
        valid = a != NODATA
        assert a[valid].max() <= 10000, f'{name} {y}: a cell holds more than 10,000 m2, so the values are not square metres per 100 m cell'
        arrays[f'e{y}'] = a
        per_year[y] = {'nodata_cells': int((~valid).sum()), 'max_m2': int(a[valid].max()), 'cells_above_0': int((valid & (a > 0)).sum()),
                       'total_built_km2': round(float(a[valid].sum()) / 1e6, 3), **{f'cells_ge_{t}m2': int((valid & (a >= t)).sum()) for t in THRESH}}
    np.savez_compressed(DATA / f'{name.lower()}.npz', ul=np.array([ulx, uly]), seed=np.array([sx, sy]), **arrays)
    log['cities'][name] = {'ghsl_name': ghsl_name, 'tile': tile, 'seed_e_n_m': [round(sx, 1), round(sy, 1)], 'window_ul_e_n_m': [ulx, uly], 'window_cells': [600, 600], 'years': per_year}
    print(name, tile, 'seed', round(sx), round(sy), {y: (v['cells_ge_500m2'], v['total_built_km2']) for y, v in per_year.items()})
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
