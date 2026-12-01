"""Day 11 (Senses: Sound) | The hum of London: turn the GLA road and rail noise polygons into one 10 m grid, inside the Greater London outline.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted):
  downloads/gla_noise/Road_Lden_London/Road_Lden_London.zip    GLA London Datastore, "Noise Pollution in London": road noise, Lden (annual average over 24 hours; evening +5 dB, night +10 dB), polygons in EPSG:27700
  downloads/gla_noise/Rail_Lden_London/Rail_Lden_London.zip    the same for rail noise
  ../../07_10_minute_map/London_Thames_Package/inputs/London_GLA_Boundary.shp    the Greater London outline (EPSG:27700), the copy used for the Day 7 London maps
Tools: gdal_rasterize from the GDAL command-line tools found on PATH (GDAL 3.13.1 was used), numpy. No network access.
(The other four files in downloads/gla_noise - LAeq,16h for road and rail, Lnight for road and rail - are downloaded but not used by this map.)

Method
  classes   the field NoiseClass holds the band: 55.0-59.9 = 1, 60.0-64.9 = 2, 65.0-69.9 = 3, 70.0-74.9 = 4, 75 and over = 5; 0 = below 55 dB or not mapped
  grid      10 m cells in EPSG:27700 covering the outline plus 1 km; each source (road, rail) is rasterised separately; 'loud' is the higher class of the two at each cell
  outline   a cell counts as London when its centre lies inside the Greater London outline; noise outside the outline is not used

Writes data/grid.npz (road, rail, loud and london arrays, uint8; the grid origin; the outline's ring) and data/prepare_log.json (checksums, counts and the area of every class inside London).
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
DL = ROOT / 'downloads' / 'gla_noise'
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
SRC = {'road': ('Road_Lden_London', '5e6737745c28df16138eeb76e77ea2b7f544e0a8207479364070e00f7ca31995'),
       'rail': ('Rail_Lden_London', 'a0c5d4f559adab88638276eac2c7cafc58d768e63e33000176801efbc8af123c')}
OUTLINE = PROJECT / '07_10_minute_map' / 'London_Thames_Package' / 'inputs' / 'London_GLA_Boundary.shp'
OUTLINE_SHA = 'c2db37a31d454f10d6edaaac59c0894b5f96b931a42241b8f0b5b68434c2b287'
CLASSES = ['55.0-59.9', '60.0-64.9', '65.0-69.9', '70.0-74.9', '>=75.0']
CELL = 10.0
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
gdal_rasterize = shutil.which('gdal_rasterize'); assert gdal_rasterize, 'gdal_rasterize (GDAL command-line tools) is needed'
assert sha(OUTLINE) == OUTLINE_SHA, 'the outline is not the file this package was built from'
for k, (n, h) in SRC.items():
    assert sha(DL / n / f'{n}.zip') == h, f'{n} is not the file this package was built from'
# the grid: the outline's extent plus 1 km, on a 10 m lattice
ext = (503568.2, 155850.8, 561957.5, 200933.9)                                           # from ogrinfo of the outline (also in the Day 7 metadata)
x0, y0 = np.floor(ext[0] / CELL) * CELL - 1000, np.floor(ext[1] / CELL) * CELL - 1000
x1, y1 = np.ceil(ext[2] / CELL) * CELL + 1000, np.ceil(ext[3] / CELL) * CELL + 1000
NX, NY = int(round((x1 - x0) / CELL)), int(round((y1 - y0) / CELL))


def rasterise(src, dst, extra):
    cmd = [gdal_rasterize, '-q', '-of', 'ENVI', '-ot', 'Byte', '-init', '0', '-te', str(x0), str(y0), str(x1), str(y1), '-tr', str(CELL), str(CELL), *extra, src, str(dst)]
    r = subprocess.run(cmd, capture_output=True, text=True, env={'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'})
    assert r.returncode == 0, r.stderr[:400]
    hdr = Path(str(dst) + '.hdr').read_text() if Path(str(dst) + '.hdr').exists() else Path(str(dst).replace('.bin', '') + '.hdr').read_text()
    h = {a.strip(): b.strip() for a, b in (l.split('=', 1) for l in hdr.splitlines() if '=' in l)}
    assert int(h['samples']) == NX and int(h['lines']) == NY and h['data type'] == '1', h
    return np.fromfile(dst, dtype=np.uint8).reshape(NY, NX)


grids, counts = {}, {}
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    case = ' '.join(f"WHEN '{c}' THEN {i + 1}" for i, c in enumerate(CLASSES[:-1])) + ' ELSE 5'
    for key, (n, _) in SRC.items():
        grids[key] = rasterise(f'/vsizip/{DL / n / (n + ".zip")}/{n}.shp', td / f'{key}.bin',
                               ['-sql', f'SELECT geometry, CASE NoiseClass {case} END AS k FROM {n}', '-dialect', 'SQLite', '-a', 'k'])
    london = rasterise(str(OUTLINE), td / 'london.bin', ['-burn', '1'])
loud = np.maximum(grids['road'], grids['rail'])
with tempfile.TemporaryDirectory() as td:                                                   # the outline's ring, for drawing the line
    r = subprocess.run([shutil.which('ogr2ogr'), '-f', 'CSV', str(Path(td) / 'o.csv'), str(OUTLINE), '-lco', 'GEOMETRY=AS_WKT'], capture_output=True, text=True, env={'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'})
    assert r.returncode == 0, r.stderr[:300]
    csv.field_size_limit(10 ** 9)
    wkt = next(csv.DictReader(open(Path(td) / 'o.csv', encoding='utf-8')))['WKT']
rings = [np.fromstring(g.split('),')[0].replace('(', '').replace(')', '').replace(',', ' '), sep=' ').reshape(-1, 2) for g in re.findall(r'\(\(([^()]*(?:\),\s*\([^()]*)*)\)\)', wkt)]
assert len(rings) == 1, f'{len(rings)} polygons in the outline'
outline = rings[0]
inside = london == 1
cell_km2 = CELL * CELL / 1e6
area = {k: [round(float(((g == c) & inside).sum()) * cell_km2, 3) for c in range(1, 6)] for k, g in (('road', grids['road']), ('rail', grids['rail']), ('loud', loud))}
london_km2 = float(inside.sum()) * cell_km2
log = {'inputs_sha256': {n: h for n, h in [(v[0], v[1]) for v in SRC.values()]}, 'outline_sha256': OUTLINE_SHA, 'grid': {'origin_e_n_m': [x0, y0], 'cell_m': CELL, 'size': [NX, NY]},
       'london_area_km2_from_grid': round(london_km2, 1), 'london_area_km2_from_outline_field': 'see the outline HECTARES field (Greater London is about 1,572 km2)',
       'area_km2_by_class_inside_london': {'classes': CLASSES, **area},
       'share_of_london_pct_55_plus': {k: round(100 * float(((g >= 1) & inside).sum()) / float(inside.sum()), 2) for k, g in (('road', grids['road']), ('rail', grids['rail']), ('loud', loud))},
       'share_of_london_pct_65_plus': {k: round(100 * float(((g >= 3) & inside).sum()) / float(inside.sum()), 2) for k, g in (('road', grids['road']), ('rail', grids['rail']), ('loud', loud))},
       'cells_with_noise_outside_london': int(((loud >= 1) & ~inside).sum())}
np.savez_compressed(DATA / 'grid.npz', road=grids['road'], rail=grids['rail'], loud=loud, london=inside.astype(np.uint8), origin=np.array([x0, y0]), cell=np.array([CELL]), outline=outline)
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('grid', 'london_area_km2_from_grid', 'share_of_london_pct_55_plus', 'share_of_london_pct_65_plus', 'area_km2_by_class_inside_london')}, indent=1))
