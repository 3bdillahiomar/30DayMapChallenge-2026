"""Day 27 (New tool): the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (about 5 minutes; QGIS 4 headless, no network)
Runs process_terrain.py twice (the pixels of the three rasters and the content of the contours, roads and places must be identical) and make_map_qgis.py twice at 300 dpi and twice at 600 dpi (the PNG must be byte-identical; the text of the project file inside the .qgz must be identical).
Writes data/repro_log.json."""
import hashlib, json, subprocess, sys, tempfile, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent; DATA, OUT = ROOT / 'data', ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
GDAL = '/opt/homebrew/bin/'
def sh(cmd, env=None):
    import os
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-500:]; return r.stdout
def raster_digest(p):
    with tempfile.TemporaryDirectory() as td: b = Path(td) / 'a.bin'; sh([GDAL + 'gdal_translate', '-q', '-of', 'ENVI', str(p), str(b)]); return sha(b)
def vector_digest(p):
    return hashlib.sha256(sh([GDAL + 'ogr2ogr', '-f', 'CSV', '/vsistdout/', str(p), '-lco', 'GEOMETRY=AS_WKT']).encode()).hexdigest()
def terrain():
    sh([sys.executable, '-I', 'process_terrain.py'])
    d = {f: raster_digest(DATA / f) for f in ('dem_utm38n_30m.tif', 'dem_land_utm38n_30m.tif', 'hillshade_multidirectional.tif')}; d.update({f: vector_digest(DATA / f) for f in ('contours_100m.gpkg', 'roads_main.gpkg', 'places.gpkg')}); return d
runs = [terrain(), terrain()]; assert runs[0] == runs[1], [k for k in runs[0] if runs[0][k] != runs[1][k]]
res = {'process_terrain_twice': {'files_compared': len(runs[0]), 'identical': True}}
for dpi in (300, 600):
    png = OUT / ('Relief_QGIS_Day27_NewTool_v1.png' if dpi == 300 else 'Relief_QGIS_Day27_NewTool_v1_600dpi.png'); hs = []
    for i in (1, 2):
        sh([sys.executable, '-I', 'run_make_map.py'], {'MAP_DPI': str(dpi)}); z = zipfile.ZipFile(ROOT / 'Relief_QGIS_Day27.qgz'); qgs = hashlib.sha256(z.read('Relief_QGIS_Day27.qgs')).hexdigest()
        hs.append({'png': sha(png), 'project_text': qgs, 'key_numbers': sha(OUT / 'Relief_QGIS_Key_numbers.json')})
    assert hs[0]['png'] == hs[1]['png'], (dpi, 'PNG differs'); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'png_identical': True, 'project_text_identical': hs[0]['project_text'] == hs[1]['project_text'], 'key_numbers_identical': hs[0]['key_numbers'] == hs[1]['key_numbers']}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
