"""#30DayMapChallenge 2026 | Day 26: Water | Where the water changed: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   ../../.venv/bin/python -I write_metadata.py
"""
import csv, hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
L, V, K, R = read(DATA / 'water_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Water_Change_Key_numbers.json'), read(DATA / 'repro_log.json')
assert V['passed'] and V['checks_done'] == 8
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
T = L['totals']; v = V['results']
tiles = list(csv.DictReader(open(DL / 'gsw_change' / 'tiles.csv', newline='', encoding='utf-8')))
meta = {
    'built_on': '2026-11-22',
    'challenge': '#30DayMapChallenge 2026, Day 26: Water',
    'title': 'Where the water changed',
    'version': 'v1',
    'what_it_is': f"The JRC Global Surface Water layer 'water occurrence change intensity' (v1.4, 2021 edition: Landsat 5, 7 and 8, 1984-2021, 30 m) for the frame 28 to 62 E, 5 S to 24 N, counted in blocks of 0.01 degree and drawn in a Lambert azimuthal equal-area projection centred on 45 E, 9.5 N: water seen more often in 2000-2021 than in 1984-1999 (teal), less often (terracotta), as often as before (grey-blue). "
                  f"Water seen at least 50 percentage points more often: {T['gain_50_points_or_more_km2']:,.0f} km2; at least 50 points less often: {T['loss_50_points_or_more_km2']:,.0f} km2. The sea and a 3 km shore strip are not drawn.",
    'sources': {
        'jrc_global_surface_water_change': {**{k: L['source'][k] for k in ('dataset', 'url_pattern', 'fetched_utc', 'record', 'epochs', 'citation', 'credit', 'terms')}, 'tiles': {t['name']: {'sha256': t['sha256'], 'bytes': int(t['bytes']), 'last_modified': t['last_modified']} for t in tiles},
                                            'codes': '0 to 200 change (100 = none, 0 = loss of 100 points, 200 = gain of 100 points); 253 not water; 254 no value; 255 no data (colour table of the tiles, Earth Engine catalogue page of JRC/GSW1_4 and Sentinel Hub readme agree; the JRC Data Users Guide was not read)'},
        'natural_earth': {'land': {'file': 'downloads/natural_earth/land/ne_10m_land.zip', 'sha256': sha(DL / 'natural_earth' / 'land' / 'ne_10m_land.zip')}, 'lakes': {'file': 'downloads/natural_earth/lakes/ne_10m_lakes.zip', 'sha256': sha(DL / 'natural_earth' / 'lakes' / 'ne_10m_lakes.zip')},
                          'note': 'Natural Earth 1:10m, public domain ("Made with Natural Earth."): copies of the files of the Day 18 packages; the land is drawn, land and lakes make the sea mask'}},
    'results': {'frame_lon_lat': L['frame_lon_lat'], 'blocks': L['blocks'], 'block_degrees': L['block_deg'], 'land_blocks_touch': L['land_blocks_touch'], 'land_blocks_centre': L['land_blocks_centre'], 'inland_blocks': L['inland_blocks'], 'coast_strip_blocks_left_out': L['coast_strip_blocks_left_out'],
                'coast_strip_width_blocks': L['coast_strip_width_blocks'], 'totals': T, 'patches': L['patches'], 'map': L['map']},
    'validation': V,
    'reproducibility': R,
    'method': 'see the docstrings of fetch_gsw.py, prepare_water.py, validate_water.py, make_map.py and repro_test.py',
    'checks': [
        f"the 20 tiles equal tiles.csv (SHA-256) and the server reports the same size and Last-Modified ({v['1_files']['tiles']} of {v['1_files']['tiles']})",
        f"{v['2_blocks_recounted']['blocks_from_the_local_tiles']} blocks cut from the local tiles and counted with np.bincount, {v['2_blocks_recounted']['blocks_also_from_the_live_server']} of them also cut straight from the live server ({v['2_blocks_recounted']['live_windows_skipped_after_a_timeout']} live windows skipped after a timeout): every count equals blocks.npz ({v['2_blocks_recounted']['mismatching_counts']} mismatches)",
        'two whole tiles counted by gdalinfo -hist: the classes and the change points equal the sums of their blocks',
        f"block areas sum to {v['4_area']['frame_area_km2_from_blocks']:,} km2 and the frame polygon in the equal-area projection is {v['4_area']['frame_area_km2_laea_polygon']:,} km2 (relative difference {v['4_area']['relative_difference']:.1e})",
        f"the projected layers hold the water areas of the block layers: gain {v['5_projection']['gain']['ratio']}, loss {v['5_projection']['loss']['ratio']}, unchanged {v['5_projection']['stable']['ratio']}",
        f"sea mask by ray casting through Natural Earth land and lakes: {v['6_sea_mask']['random_blocks']:,} random blocks, agreement {v['6_sea_mask']['agree_with_gdal_rasterize']}; six lakes inside, four sea points outside; the 3 km rule tested on {v['6b_inland_rule']['land_blocks_tested']} land blocks ({v['6b_inland_rule']['disagreements_with_ray_casting']} disagreements)",
        'places where a gain or a lasting lake is published (three reservoirs, the desert-depression lakes, the largest lake, a rift lake) show a whole square of gain or of unchanged water within a few kilometres; a lake that dried up was looked at for information only',
        'every share between 0 and 1; the six classes add up to 1,600 pixels in all 9,860,000 blocks; no byte value other than 0-200, 253, 254, 255',
        'make_map.py asserts that the legend and the sea names are inside the frame over sea with no drawn water, that the scale bar and arrow are over empty land, that nothing else is printed in the frame, and that no country or area is named',
        'check_post_numbers.py recomputes the numbers of the post from the tables',
        f"two runs of prepare_water.py gave identical files ({R['prepare_water_twice']['files_compared']} compared); two runs of make_map.py gave byte-identical PNG, JSON and CSV at 300 dpi and at 600 dpi",
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG, full-size crops of it and the final Facebook JPEG were looked at'],
    'interpretation_limits': [
        'the map shows a change in how often Landsat saw water, not a change in water: a value depends on the clear images of each period, and the numbers of images were not examined (they are in other JRC layers that were not used), so the size of this effect is not known',
        'causes (dams and their filling, lake levels, wet and dry years, irrigation, flood plains, mining ponds) are outside what the data say; patch names in the README are my reading of coordinates',
        'gain is much larger than loss (5.4 to 1 at 50 points); part is real (new reservoirs), part may come from the difference in observation counts, and the two cannot be separated with this layer',
        'the sea and a 3 km shore strip are not drawn (a first version showed a coastal strip of 265 blocks as the largest loss; all lay within 2 km of the sea); changes at the coast are outside the map',
        'blocks of 0.01 degree drawn on a 1 km grid at 338 km per inch: rivers and ponds narrower than a block show only as faint lines or specks',
        '1,487 km2 of the inland area has no value (254, 255) and is not counted as change',
        'Lambert azimuthal equal-area: areas are true, shapes bend away from the centre; the north arrow is true at the centre only'],
    'not_checked': ['the JRC Data Users Guide and the Copernicus Regulation (terms rest on the Earth Engine catalogue page)', 'the number of valid observations per period', 'a second source of water change', 'whether the patch names read from coordinates are right beyond their position', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_gsw.py', 'prepare_water.py', 'validate_water.py', 'make_map.py', 'package_outputs.py', 'check_post_numbers.py', 'repro_test.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day26_Water_Change_LinkedIn.txt': sha(ROOT / 'Post_Day26_Water_Change_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('water_change_linkedin maps', 'water_change_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
stem = 'Water_Change_Day26_Water_v1'
for k, d in ((f'{stem}_600dpi.png', 'water_change_linkedin maps'), (f'{stem}_facebook.jpg', 'water_change_facebook maps')):
    assert meta['posting_copies'][f'{d}/{k}']['sha256'] == meta['outputs'][k]['sha256'], k
assert meta['posting_copies']['water_change_linkedin maps/Post_Day26_Water_Change_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day26_Water_Change_LinkedIn.txt'] and len(meta['posting_copies']) == 3
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
