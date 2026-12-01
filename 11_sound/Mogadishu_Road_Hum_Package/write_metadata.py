"""Day 11 (Senses: Sound), The road hum of Mogadishu: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run after prepare_data.py, make_map.py (300 and 600 dpi), validate_bands.py and package_outputs.py:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
val = json.loads((ROOT / 'data' / 'validation_log.json').read_text(encoding='utf-8'))
key = json.loads((OUT / 'Mogadishu_Road_Hum_Key_numbers.json').read_text(encoding='utf-8'))
gdal = subprocess.run([shutil.which('gdal_rasterize'), '--version'], capture_output=True, text=True).stdout.strip()
meta = {
    'built_on': '2026-11-11',
    'challenge': '#30DayMapChallenge 2026, Day 11: Senses: Sound (second map; the London noise map is the first)',
    'title': 'The road hum of Mogadishu',
    'version': 'v1',
    'what_it_is': 'an ESTIMATE of how far the hum of the main roads may reach, from distance to the nearest mapped main road; not noise data and not a noise model. No noise survey of Mogadishu was found or used (none was searched for beyond the files on this machine)',
    'sources': {
        'roads': {'publisher': 'OpenStreetMap contributors, an `oex` export of Somalia dated 2026-06-22 (roads_lines.shp, beside the project folder)', 'sha256': log['inputs_sha256']['roads'],
                  'licence': 'ODbL 1.0 (attribution printed on the map)'},
        'buildings': {'publisher': 'Google Open Buildings-style footprints of Mogadishu (536,960), the geojson.gz made by the Day 4 package from Buildingfootprint_Mogadishu.shp and used for Day 3',
                      'file': '03_polygons/Mogadishu_Buildings_Package/data/mogadishu_buildings.geojson.gz', 'sha256': log['inputs_sha256']['footprints'], 'licence': 'not confirmed in this session'}},
    'results': {k: key[k] for k in ('buildings_in_frame', 'buildings_in_file', 'share_pct_within_m', 'buildings_by_band', 'band_area_km2', 'km_per_inch')},
    'frame': log['frame'],
    'main_road_classes_in_frame_plus_2km': log['main_road_classes'],
    'street_classes_in_frame_plus_2km': log['street_classes'],
    'footprints_outside_frame': log['footprints_outside_frame'],
    'validation': val,
    'method': 'see the docstrings of prepare_data.py, make_map.py and validate_bands.py: OSM trunk/primary/secondary/tertiary (and links) rasterised on a 5 m grid, gdal_proximity.py distances to 250 m, bands within 25, 25-50, 50-100 and 100-200 m; buildings counted at the bounding-box centre of their first outer ring',
    'checks': [
        'two consecutive runs gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256 compared); two runs of prepare_data.py gave identical arrays; the Facebook JPEG is made by a deterministic resize',
        f"band check: for {val['sample']:,} random buildings the exact point-to-segment distance gives the same band as the raster for {val['agree_pct']}% of them; every mismatch lies within {val['max_distance_to_nearest_limit_m_of_those_that_differ']} m of a band limit (less than one 5 m cell)",
        'the PNG was opened and criticised twice: the first frame (26 x 22.5 km) left the bands thin and the city mass faint, so the frame was tightened to E 524-548 km, N 218.5-237.5 km, the building shading strengthened and the headline moved off the frame edge; a full-resolution crop of the dense centre shows all four bands',
        'a first run of prepare_data.py gave a wrong distance raster (only the road cells): the newer `gdal raster proximity` of GDAL 3.13.1 wrote its fixed value 0 to every cell in range; the legacy gdal_proximity.py was used instead and its distances were inspected (5, 7.07, 10, 11.18 m ... as expected for 5 m cells)'],
    'interpretation_limits': [
        'distance to a road is not a sound level; the bands show where the hum is likely to be loudest (nearest the road), not decibels',
        'the 3 dB per doubling of distance behind the band spacing is a textbook rule of thumb for a steady line of traffic and was not checked in this session',
        'main roads are as tagged by OSM mappers; no traffic counts were used; busy streets tagged residential or unclassified are not counted, so the dense centre is under-counted',
        'traffic volume, speed, walls and buildings, other sources (generators, markets, aircraft, the sea) and the time of day are not in it',
        'beyond 200 m is not necessarily quiet, and a building with no mapped main road nearby may still be near a busy road',
        'building counts use the bounding-box centre of each footprint; shares are of the 535,470 footprints inside the frame (1,490 of the 536,960 are outside it)'],
    'not_checked': [
        'the OSM road classes against the ground',
        'the 3 dB rule of thumb',
        'the licence of the building file',
        'whether a noise survey of Mogadishu exists (none was searched for)',
        'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'make_map.py', 'validate_bands.py', 'package_outputs.py', 'write_metadata.py')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('mogadishu_road_hum_linkedin maps', 'mogadishu_road_hum_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
