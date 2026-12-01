"""#30DayMapChallenge 2026 | Day 22: Projections | The world measured from Hargeisa: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import csv, hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, NE = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads' / 'natural_earth'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
plog, val, key = read(DATA / 'projection_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Hargeisa_World_Distances_Key_numbers.json')
assert val['passed'] and val['checks_done'] == 6 and key['cities'] == 14 == len(plog['cities'])
rows = list(csv.DictReader(open(OUT / 'Hargeisa_World_Distances.csv', newline='', encoding='utf-8')))
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
proj = (subprocess.run([shutil.which('invgeod', path=PATH)], capture_output=True, text=True).stderr.splitlines() or [''])[0].strip()
raw = {f'{p.parent.name}/{p.name}': sha(p) for p in sorted(NE.rglob('*')) if p.is_file() and p.suffix in ('.geojson', '.zip')}
v1, v2, v3, v4, v6 = val['1_projection'], val['2_distances'], val['3_bearings'], val['4_edge_and_poles'], val['6_antipode_is_ocean']
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 22: Projections ("The different ways of representing a globe on a flat surface. What does your favourite map projection say about you?"), theme text read on 30daymapchallenge.com 2026-11-18',
    'title': 'The world measured from Hargeisa',
    'version': 'v1',
    'what_it_is': f"The land of the world and {key['cities']} labelled cities on an azimuthal equidistant projection centred on Hargeisa ({plog['centre']['lat']:.6f} N, {plog['centre']['lon']:.6f} E, Natural Earth's point), on a sphere of radius {plog['sphere_radius_m'] / 1000:,.3f} km. "
                   f"Distance and direction from Hargeisa are true; a straight line from the centre is the shortest route (a great circle) to a place; teal rings every 2,500 km; the edge of the circle, {key['rim_km']:,} km away, is one point, the opposite side of the Earth (9.56 S, 135.93 W, ocean). Parallels and meridians every 30 degrees. "
                   "Shapes and areas stretch towards the edge. Nothing is estimated; no borders or country names are drawn.",
    'sources': {
        'land': {'file': 'downloads/natural_earth/land/ne_50m_land.geojson', 'source': 'Natural Earth 1:50m land, https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson, fetched 2026-11-07 for Day 7 (copied here from 07_10_minute_map/Undersea_Cables_Package/downloads/natural_earth/; SHA-256 asserted in prepare_data.py); the version of the repository file was not recorded', 'features': plog['land_features']},
        'cities': {'file': 'downloads/natural_earth/populated_places_simple/ne_10m_populated_places_simple.zip', 'source': 'Natural Earth 1:10m populated places (simple), version 5.1.2, https://naciscdn.org/naturalearth/10m/cultural/ne_10m_populated_places_simple.zip, fetched 2026-11-12 for Day 12 (copied here; SHA-256 asserted)',
                   'used_for': 'the 14 labelled cities and the position of Hargeisa (9.560022 N, 44.065310 E; Natural Earth lists it with ADM0_A3 SOL, which is not used or shown)'},
        'raw_files_sha256': raw,
        'licence_and_credit': 'Natural Earth terms of use (https://www.naturalearthdata.com/about/terms-of-use/), read 2026-11-18: all versions of the vector and raster data are in the public domain; no permission is needed; crediting the authors is unnecessary; the suggested citation is "Made with Natural Earth." The image carries "Natural Earth ... (public domain). Made with Natural Earth."',
        'theme_text': 'https://30daymapchallenge.com/ (2026 themes table), read 2026-11-18'},
    'results': {'centre': plog['centre'], 'sphere_radius_m': plog['sphere_radius_m'], 'rim_km': key['rim_km'], 'km_per_inch': key['km_per_inch'], 'antipode': plog['antipode'], 'north_pole_km_from_centre': key['north_pole_km'], 'south_pole_km_from_centre': key['south_pole_km'],
                'land': {k: plog[k] for k in ('land_features', 'land_polygons', 'land_rings', 'land_holes', 'land_vertices_after_densifying', 'max_edge_deg', 'farthest_land_vertex_km')}, 'cities': rows, 'highest_latitude_of_the_shortest_route_deg': key['highest_latitude_of_the_shortest_route_deg']},
    'validation': val,
    'method': 'see the docstrings of prepare_data.py, validate_projection.py and make_map.py',
    'checks': [
        f"the projection written out in numpy equals PROJ's own aeqd (gdaltransform, same sphere and centre) at {v1['points']:,} places (3,000 random, the 14 cities and the two poles) within {v1['max_difference_m']} m (test: below 1 m); the first run of this check failed because of a script error (numpy floats were written as 'np.float64(...)' to gdaltransform); fixed and an assertion added that every place gets its own answer",
        f"the distance of each city from the centre, read from the projected position, equals its haversine distance on the same sphere (asserted in prepare_data.py); against the WGS 84 geodesic (invgeod) the largest difference is {v2['max_abs_difference_pct']} per cent ({v2['worst'][0]}); test: below 0.6 per cent",
        f"the bearing of each city, read from the projected position, differs from the WGS 84 forward azimuth by at most {v3['max_abs_difference_deg']} degrees ({v3['worst'][0]}); test: below 0.5 degrees",
        f"every land vertex lies within the rim ({v4['farthest_land_vertex_km']:,} km at most, rim {v4['rim_km']:,} km); the poles lie on the vertical axis at {v4['north_pole_km_above_centre']:,} km above and {v4['south_pole_km_below_centre']:,} km below the centre, as R x (90 degrees -/+ latitude of the centre) gives",
        f"the antipode is ocean: no land feature has its extent within 2 degrees of it ({v6['land_features_within_2_degrees']}); a box of 5 degrees catches {v6['land_features_within_5_degrees_positive_control']} (positive control)",
        'the highest latitude of each shortest route was computed by sampling the great circle (4,001 points) and, where the route peaks inside the arc, by the formula cos(lat) = sin(azimuth) cos(lat0); they agree within 0.05 degrees (asserted in make_map.py)',
        'make_map.py asserts that the titles fit the page, that no text overlaps another text, that every city label lies inside the circle and every note and key line outside it, and that the sources band fits',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, four files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG and crops of it (the centre, the top-left key, the bottom) were looked at; two crops of the 600 dpi PNG (Tokyo and Beijing; the bottom band) were looked at on an earlier render that differs from the final one only in the position of the key and the wrapping of the two corner notes; the final Facebook JPEG was opened',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        'only distances and directions from Hargeisa are true; shapes and areas stretch towards the edge, most near the rim: the small islands near the opposite side of the Earth (6 land features within 5 degrees of the antipode) are smeared into slivers along it',
        f"the sphere has the radius of equal surface area to the WGS 84 ellipsoid ({plog['sphere_radius_m']:,} m); distances on the WGS 84 ellipsoid differ by at most {v2['max_abs_difference_pct']} per cent and bearings by at most {v3['max_abs_difference_deg']} degrees for the 14 cities; labels are rounded to 100 km",
        'the 14 cities are my selection, not a ranking or a sample; the points are Natural Earth\'s positions for those places (classes: admin-0 capital, admin-1 capital, populated place) and one point stands for a whole urban area',
        'the shortest route on the map is a great circle on a sphere, not a flight path or a road: no airspace, borders or terrain are considered',
        'land is Natural Earth 1:50m: small islands are left out and coasts are generalised; its edges are straight in longitude and latitude and were cut into pieces of at most 0.25 degrees before projecting; no borders and no country names are drawn',
        'the Natural Earth point for Hargeisa carries the code SOL in the populated places file; only its coordinates are used',
        'the land file was fetched from a GitHub mirror of Natural Earth on 2026-11-07; the file version was not recorded'],
    'not_checked': ['display on LinkedIn and Facebook', 'the version of the Natural Earth GitHub file', 'the map against a third-party implementation of the projection other than PROJ'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal, 'proj': proj},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'validate_projection.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day22_LinkedIn.txt': sha(ROOT / 'Post_Day22_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('hargeisa_world_distances_linkedin maps', 'hargeisa_world_distances_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
