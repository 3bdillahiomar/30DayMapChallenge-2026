"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa (QGIS 4): write SOURCE_METADATA.json (checksums of the sources, scripts, data, outputs and posting copies, results, checks and limits).
Run last, after everything under "Reproduce" in README.md:   ../../.venv/bin/python -I write_metadata.py"""
import csv, hashlib, json, platform, shutil, subprocess
from pathlib import Path
import numpy, PIL
ROOT = Path(__file__).resolve().parent; OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 24), b''): h.update(b)
    return h.hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}; read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
V, K, R, PL, PC, MC = read(DATA / 'terrain_validation_log.json'), read(OUT / 'Relief_QGIS_Key_numbers.json'), read(DATA / 'repro_log.json'), read(DATA / 'process_log.json'), read(DATA / 'project_check.json'), read(DATA / 'map_check.json')
assert V['passed'] and V['checks_done'] == 7 and PC['passed'] and MC['passed']; v = V['results']
tiles = list(csv.DictReader(open(DL / 'copernicus_dem' / 'tiles.csv', newline='', encoding='utf-8')))
gdal = subprocess.run([shutil.which('gdalinfo', path='/opt/homebrew/bin:/usr/bin:/bin'), '--version'], capture_output=True, text=True).stdout.strip()
stem = 'Relief_QGIS_Day27_NewTool_v1'
meta = {
    'built_on': '2026-11-23', 'challenge': '#30DayMapChallenge 2026, Day 27: New tool', 'title': 'The climb from the sea to Hargeisa', 'version': 'v1', 'new_tool': 'QGIS ' + K['qgis'] + ' (every earlier map of the series was drawn with Python and matplotlib); run headless: qgis_process for the terrain, PyQGIS for the styles, the labels and the print layout',
    'request': 'the user said only "day 27": the tool and the idea are the maker\'s choice',
    'what_it_is': f"A relief map of the land between the Gulf of Aden and Hargeisa, 240 x 210 km in EPSG:32638: height tint 0-2,000 m, multidirectional hillshade, contours every 100 m, OSM trunk and primary roads, three places with the height read from the model (Hargeisa {v['6_places']['labels']['Hargeisa']}, Burco {v['6_places']['labels']['Burco']}, Berbera {v['6_places']['labels']['Berbera']}); Hargeisa to Berbera {v['6_places']['distance_hargeisa_berbera_km_wgs84']} km in a straight line (WGS 84).",
    'sources': {
        'copernicus_glo30': {'tiles': {t['tile']: {'source': t['source'], 'bytes': int(t['bytes']), 'sha256': t['sha256'], 'last_modified': t['last_modified'], 'path': t['path']} for t in tiles},
                             'credit': 'produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved', 'note': 'modified here (reprojected, sea masked, shaded, contoured); the wording of the notice comes from secondary sources, as on Day 5: the licence document was not opened'},
        'openstreetmap_roads': {'file': 'hotosm_som_roads_osm_shp/roads_lines.shp in the user\'s Downloads (HOT export, snapshot of 2026-06-22), read only', 'filter': "highway IN ('trunk','primary')", 'features_in_frame': v['7_roads']['features'], 'credit': '© OpenStreetMap contributors, ODbL'},
        'natural_earth_places': {'file': 'downloads/natural_earth/populated_places_simple/ne_10m_populated_places_simple.zip', 'sha256': sha(DL / 'natural_earth' / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip'), 'note': 'public domain; the points and names of Hargeisa, Berbera and Burco (Natural Earth code SOL, used only to pick the rows)'}},
    'qgis': {'versions': PL['qgis'], 'algorithms': [{k: s[k] for k in ('step', 'algorithm', 'parameters')} for s in PL['steps']], 'places': PL['places_ogr2ogr'], 'project_check': PC,
             'note': 'the QGIS window was never opened (the MCP link to a running QGIS did not answer); two plugins of the profile print an error at headless start and are not used'},
    'results': {'frame_epsg32638': K['extent_epsg32638'], 'dem_at_the_places_m': K['dem_at_the_places_m'], 'ramp': K['ramp'], 'land_share_of_frame': v['3_sea_mask']['land_share_of_frame'], 'distance_hargeisa_berbera_km_wgs84': v['6_places']['distance_hargeisa_berbera_km_wgs84'],
                'height_within_5_km_of_the_hargeisa_point_m': {'min': 1225.6, 'median': 1297.1, 'max': 1389.5, 'note': 'computed once on 2026-11-23 from data/dem_utm38n_30m.tif (not by a packaged script)'}},
    'validation': V, 'reproducibility': R, 'map_check': MC, 'method': 'see the docstrings of fetch_dem.py, process_terrain.py, validate_terrain.py, make_map_qgis.py, check_project.py and repro_test.py',
    'checks': [f"QGIS's warp against bilinear interpolation of the source tiles at {v['2_warp']['points']} points: median {v['2_warp']['median_difference_m']} m, 99th percentile {v['2_warp']['p99_difference_m']} m, largest {v['2_warp']['largest_difference_m']} m",
               f"sea mask equals its formula in {v['3_sea_mask']['cells_compared_to_the_formula']:,} cells; agrees with Natural Earth land in {100 * v['3_sea_mask']['agreement']:.2f} per cent of {v['3_sea_mask']['random_cells_vs_natural_earth_land']} random cells",
               f"hillshade: mean shade {v['4_shading']['mean_shade_flat']} on flat ground, {v['4_shading']['mean_shade_steeper_than_30_degrees']} on ground steeper than 30 degrees", f"contours: {v['5_contours']['vertices_checked']} vertices on their height (95th percentile difference {v['5_contours']['p95_difference_m']} m)",
               f"places: PROJ equals the GeoPackage within {v['6_places']['projection_difference_m']} m; labels {v['6_places']['labels']}", f"roads: {v['7_roads']['features']} lines, trunk and primary only, equal to an ogr2ogr count",
               'QGIS 4 opens the saved project: six valid layers, EPSG:32638, relative paths, the layout; no country or area named in the layout', 'PNG sizes and bands checked; two runs of the terrain and of the map gave identical rasters, vectors and byte-identical PNGs (QGIS text chunks with the export time are removed); the project file text is not identical between runs',
               'check_post_numbers.py recomputes the numbers of the post', 'posting copies byte-identical to the package outputs (SHA-256)', 'the whole 300 dpi PNG and full-size crops were looked at'],
    'interpretation_limits': ['Copernicus GLO-30 is a surface model (ground, roof or tree top, averaged over about 30 m); the heights printed are the model at Natural Earth\'s point, rounded to 10 m; a town is not at one height', 'the sea is every cell at or under 0.5 m; low land is drawn as sea',
                              '142 km is the straight line, not the road', 'the shading is exaggerated (z factor 1.5) and multidirectional; the colour ramp stops at 2,000 m (highest cell 2,001 m)', 'roads are OSM classes as tagged on 2026-06-22', 'typeface Helvetica Neue (system font), not the DejaVu Sans of the other maps'],
    'not_checked': ['opening the project in the QGIS window', 'the Copernicus licence document', 'a second elevation source', 'the length of the road', 'display on LinkedIn and Facebook'],
    'environment': {'python_for_checks': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal_for_checks': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_dem.py', 'qgis_env.py', 'process_terrain.py', 'validate_terrain.py', 'make_map_qgis.py', 'run_make_map.py', 'check_project.py', 'check_map.py', 'check_post_numbers.py', 'package_outputs.py', 'repro_test.py', 'write_metadata.py')},
    'project_file': {'Relief_QGIS_Day27.qgz': fil(ROOT / 'Relief_QGIS_Day27.qgz')}, 'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()}, 'post_text': {'Post_Day27_Relief_QGIS_LinkedIn.txt': sha(ROOT / 'Post_Day27_Relief_QGIS_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('relief_qgis_linkedin maps', 'relief_qgis_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
for k, d in ((f'{stem}_600dpi.png', 'relief_qgis_linkedin maps'), (f'{stem}_facebook.jpg', 'relief_qgis_facebook maps')): assert meta['posting_copies'][f'{d}/{k}']['sha256'] == meta['outputs'][k]['sha256'], k
assert meta['posting_copies']['relief_qgis_linkedin maps/Post_Day27_Relief_QGIS_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day27_Relief_QGIS_LinkedIn.txt'] and len(meta['posting_copies']) == 3
assert R['make_map_twice_300dpi']['png_sha256'] == meta['outputs'][f'{stem}.png']['sha256'] and R['make_map_twice_600dpi']['png_sha256'] == meta['outputs'][f'{stem}_600dpi.png']['sha256'], 'the PNGs are not the ones of the reproducibility test'
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8'); print('wrote SOURCE_METADATA.json')
