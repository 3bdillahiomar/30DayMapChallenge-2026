"""Day 17 (Light & dark), The Horn of Africa at night: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DL = ROOT / 'outputs', ROOT / 'downloads' / 'nasa_gibs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
log, val, key, flog = read(ROOT / 'data' / 'prepare_log.json'), read(ROOT / 'data' / 'validation_log.json'), read(OUT / 'Night_Lights_Key_numbers.json'), read(DL / 'fetch_log.json')
assert all(v['passed'] for v in val.values())
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
places = {t['nameascii']: t for t in log['places']}
meta = {
    'built_on': '2026-11-15',
    'challenge': '#30DayMapChallenge 2026, Day 17: Light & dark ("Play with visual effects. What can you map with just light and shadows?")',
    'title': 'The Horn of Africa at night',
    'version': 'v1',
    'what_it_is': 'the median of six NASA night pictures (VIIRS Day/Night Band, NOAA-20) around the new moon of November 2026, drawn in gold on a dark page with coast, boundaries and 23 town names; recorded data, no estimate of mine, no statistics on the image',
    'sources': {
        'night_pictures': {'publisher': 'NASA Global Imagery Browse Services (GIBS), layer VIIRS_NOAA20_DayNightBand_At_Sensor_Radiance ("At Sensor Radiance (Day/Night Band, VIIRS, NOAA-20)"), fetched 2026-11-15 through WMS on the service\'s own 500 m grid',
                           'days': flog['days'], 'size_px': flog['size_px'], 'bbox_lon_lat': flog['bbox_lon_lat'], 'files': {f'{d}/night.png': fil(DL / d / 'night.png') for d in flog['days']},
                           'colour_map': fil(DL / 'colormap' / 'VIIRS_DayNightBand_At_Sensor_Radiance.xml'), 'check_tile': {p.name: fil(p) for p in sorted((DL / 'wmts_check').glob('tile_*.png'))},
                           'terms_read_2026-11-15_on_the_gibs_documentation_page': 'NASA promotes full and open sharing of data; it asks for the acknowledgment "We acknowledge the use of imagery provided by services from NASA\'s Global Imagery Browse Services (GIBS), part of NASA\'s Earth Science Data and Information System (ESDIS)." (https://nasa-gibs.github.io/gibs-api-docs/)'},
        'natural_earth': {'publisher': 'Natural Earth 1:10m countries 5.1.1, boundary lines 5.1.0, populated places 5.1.2 (from 12_power/East_Africa_Wind_Package/downloads/natural_earth/) and marine areas 5.1.0 (from 15_inside_out/Sea_Floor_Package/downloads/natural_earth/)',
                          'sha256': {k: v for k, v in log['inputs_sha256'].items() if k.startswith('ne_10m')}, 'licence': 'public domain as its terms are generally known; not re-read in this session'}},
    'results': {'window_lon_lat': log['window_lon_lat'], 'radiance_units': log['radiance_units'], 'top_coded_at': log['top_coded_at'], 'nights': log['nights'], 'combined': log['combined'],
                'display': key['display'], 'east_west_scale_error_pct': key['east_west_scale_error_pct'], 'names_on_the_map': key['names_on_the_map']},
    'validation': val,
    'method': 'see the docstrings of prepare_data.py and make_map.py',
    'checks': [
        'every pixel of all six pictures holds one of the 180 tones of the colour map (asserted in prepare_data.py)',
        f"one tile of the same layer fetched through the tile route is identical to the same {val['1_tile_route_against_the_picture']['pixels_compared']} pixels of the picture: nothing was resampled or shifted",
        f"median by a second calculation at {val['2_median_by_a_second_calculation']['pixels_tested']} pixels: largest difference {val['2_median_by_a_second_calculation']['largest_difference']}",
        f"lights where towns are: {val['3_lights_where_towns_are']['with_a_light_within_10_km']['as it is']} of the 20 most populous Natural Earth places have a light within 10 km; mirrored or shifted by 50 km the picture gives {min(v for k, v in val['3_lights_where_towns_are']['with_a_light_within_10_km'].items() if k != 'as it is')} to {max(v for k, v in val['3_lights_where_towns_are']['with_a_light_within_10_km'].items() if k != 'as it is')}",
        'the title block is asserted to lie over open, dark sea and every name to have a light (make_map.py)',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical night.npz and prepare_log.json; the Facebook JPEG was made twice with identical bytes',
        'the 300 dpi PNG was looked at whole and in full-size crops, a 600 dpi crop was looked at, and the Facebook JPEG was opened'],
    'interpretation_limits': [
        'for display the lights are widened (2 pixels, about 1 km, on every side), softened and given a glow, and the brightness is on a logarithmic scale: the map shows where it is lit and roughly how brightly, not amounts',
        f"at-sensor radiance, not corrected for cloud, haze or viewing angle; a town under cloud on three or more of the six nights is drawn dimmer than it is (Garowe: {places['Garoowe']['each_night_within_3_km']} on the six nights, drawn at {places['Garoowe']['median_within_3_km']})",
        'the scale is top-coded at 38.2 nW/(cm2 sr): city centres brighter than that all look the same',
        'the passes are in the small hours, around half past one (from the orbit of the satellite, not checked in the data); many lights are off then, so dark does not mean empty',
        'lights without a name were not identified; one is about 200 km out at sea near 48.5 E, 3.2 N, bright on five of the six nights (a ship or a platform)',
        'the 23 names are my choice of the larger lights; names sit beside the light found within 10 km of the Natural Earth point (those points are up to 7 km from the lights)',
        'boundary lines are Natural Earth\'s; lines it classes as disputed or indefinite are dashed and nothing is said about them in words on the image',
        'not reprojected: east-west distances are up to 2.3% too long at the top of the map and 0.4% too short at the bottom'],
    'not_checked': ['the pass time, and whether a picture filed under a day is the pass of that local night or the next', 'the moon by an ephemeris (the new moon was worked out from the mean lunar month: about 9 November 2026)',
                    'what the unnamed lights are', "NASA's terms beyond the documentation page quoted; the Natural Earth terms", 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_night.py', 'prepare_data.py', 'validate_night.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'post_text': {'Post_Day17_LinkedIn.txt': sha(ROOT / 'Post_Day17_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('night_lights_linkedin maps', 'night_lights_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
