"""#30DayMapChallenge 2026 | Day 18: NULL | The world's sea floor, measured and null: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
L, V, K = read(DATA / 'world_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'World_Null_Key_numbers.json')
assert V['passed'] and V['checks_done'] == 8
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
proj = (subprocess.run([shutil.which('invgeod', path=PATH)], capture_output=True, text=True).stderr.splitlines() or [''])[0].strip()
requests = {}
for d in sorted([p for p in DL.iterdir() if p.is_dir() and (p / 'request.txt').exists()] + [p for p in (DL / 'natural_earth').iterdir() if p.is_dir()]):
    r = (d / 'request.txt').read_text(encoding='utf-8').splitlines(); f = [x for x in d.iterdir() if x.name not in ('request.txt', 'headers.txt', 'pieces_done.txt', 'source.txt')][0]
    requests[str(d.relative_to(DL))] = {'url': r[0], 'requested_at_utc': r[1] if len(r) > 1 else None, 'file': f'downloads/{d.relative_to(DL)}/{f.name}', 'bytes': f.stat().st_size}
raw = {f'{p.parent.name}/{p.name}': (L['nc_file']['sha256'] if p.name == 'gebco_2026_tid.nc' else sha(p)) for p in sorted(DL.rglob('*')) if p.is_file() and p.name not in ('request.txt', 'headers.txt', 'pieces_done.txt', 'source.txt')}
v = {k: V[k] for k in ('1_file', '2_placement', '3_codes', '4_blocks', '5_areas', '6_ocean', '7_projection', '8_shares')}
CLS = L['share_of_sea_floor_pct_by_area']; M = L['measured_share_pct_by_area']
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 18: NULL (the description on the challenge page is blank), theme read on 30daymapchallenge.com',
    'title': "The world's sea floor, measured and null",
    'version': 'v1 (world version; the Horn-of-Africa Day 18 map is ../Sea_Floor_Measured_Package/ and is not replaced)',
    'what_it_is': f"GEBCO_2026's Type Identifier grid (86,400 x 43,200 cells of 15 arc seconds) counted by what the depth in each cell rests on. Measured = a direct method (codes 10 to 17); null = predicted or interpolated. Of {L['sea_floor_area_km2'] / 1e6:,.1f} million km2 of sea floor (cells GEBCO does not code as land, inside blocks that touch Natural Earth's ocean polygon), "
                   f"{M:.2f} per cent by area ({L['measured_share_pct_by_cells']:.2f} per cent of the cells) rests on a measurement and {100 - M:.2f} per cent does not; of the whole sea floor {CLS['single-beam']:.2f} per cent is single-beam, {CLS['multibeam']:.2f} multibeam, {CLS['other direct (12 to 17)']:.2f} other direct methods, {CLS['between soundings (44)']:.2f} interpolated between soundings (44), "
                   f"{CLS['predicted from gravity (40)']:.2f} predicted from satellite gravity (40) and {CLS['other indirect (41 to 43, 45 to 48, 70 to 72)']:.2f} other indirect. Equal-area, ocean-interrupted Goode homolosine (PROJ igh_o), pixels 5.86 km on a side. Nothing is estimated: the classes are GEBCO's own codes.",
    'sources': {
        'requests': requests,
        'raw_files_sha256': raw,
        'gebco_terms_read_2026-11-15': 'gebco.net: public domain, free of charge; the source must be acknowledged ("GEBCO Bathymetric Compilation Group 2026 (2026). The GEBCO_2026 Grid - a continuous terrain model for oceans and land at 15 arc-second intervals. doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa"), no suggestion of official status or of endorsement by GEBCO, IHO or IOC, no misleading use, not for navigation; the grid\'s own licence text is in downloads/gebco_2026_tid_das/ (read again 2026-11-18); the DOI inside the file is one character short, the web page gives the DOI above',
        'natural_earth': 'Natural Earth 1:10m ocean, land (checks only), public domain (terms read 2026-11-18 for Day 24); "Made with Natural Earth."',
        'seabed2030_figure': "The Nippon Foundation-GEBCO Seabed 2030 Project's own figure, 28.7 per cent of the world's ocean floor mapped, published on iho.int on 2026-04-28 (page read 2026-11-18 by a web-fetch subagent; the page does not define 'mapped'); it is a different measure from the one here and the two are not compared on the image",
        'theme_text': 'https://30daymapchallenge.com/ (2026 themes table), Day 18 NULL'},
    'results': {k: L[k] for k in ('nc_file', 'ocean_mask', 'sphere_radius_km', 'total_area_km2', 'cells_total', 'codes_present', 'classes', 'sea_floor_cells_in_ocean', 'sea_floor_area_km2', 'measured_area_km2', 'measured_share_pct_by_area', 'measured_share_pct_by_cells', 'null_area_km2', 'null_share_pct_by_area',
                                 'share_of_sea_floor_pct_by_area', 'outside_the_ocean', 'ellipsoid_check', 'measured_area_by_type_km2', 'latitude_bands_extremes')} | {'projection': L['projection']},
    'validation': V,
    'method': 'see the docstrings of fetch_tid_global.py, fetch_natural_earth.py, prepare_world.py, validate_world.py and make_map.py',
    'checks': [
        f"the local 3.7 GB file has the server's size and {v['1_file']['pieces_asked_again']} pieces asked for again by range request are byte-identical ({v['1_file']['pieces_that_differ']} differ)",
        f"{v['2_placement']['windows']} windows of 6 x 6 cells asked for again from the OPeNDAP service have the same codes as the file ({v['2_placement']['cells_that_differ']} of {v['2_placement']['cells_compared']} differ) and the service's latitudes and longitudes are the cell centres",
        f"every code in the grid ({', '.join(str(c) for c in v['3_codes']['codes_present'])}) is in the file's own flag list and comment; code 127 does not occur",
        f"{v['4_blocks']['blocks_checked']} blocks and {v['4_blocks']['strips_checked']} whole strips were counted again from the raw grid with other routines: {v['4_blocks']['class_counts_that_differ']} and {v['4_blocks']['code_counts_that_differ']} differences",
        f"cell areas integrated numerically equal the exact formula (largest relative difference {v['5_areas']['max_relative_difference_of_a_cell_area']:.1e}); the sphere adds up; land {v['5_areas']['land_area_km2'] / 1e6:.1f} and sea-coded {v['5_areas']['sea_coded_area_km2'] / 1e6:.1f} million km2; the same shares with the zones of the WGS 84 ellipsoid, the area of every cell integrated numerically, give {v['5_areas']['ellipsoid']['measured_share_pct']:.4f} per cent measured against {L['measured_share_pct_by_area']:.4f} on the sphere",
        f"the ocean mask against Natural Earth's polygon read with ray casting: {v['6_ocean']['inside_but_not_in_the_mask']} of {v['6_ocean']['points_inside_the_polygon']:,} points inside the polygon are missed by the mask; six lakes and depressions and three points on the Antarctic ice sheet have a sea code and are outside it, three ice shelves are inside it; the sea-coded cells outside the mask are {v['6_ocean']['outside_share_of_sea_coded_area_pct']:.2f} per cent of the sea-coded area (south of 60 S {v['6_ocean']['outside_the_ocean_km2_in_the_log']['south_of_60S_km2'] / 1e6:.2f}, the Caspian box {v['6_ocean']['outside_the_ocean_km2_in_the_log']['caspian_box_km2'] / 1e6:.2f}, other lakes and basins {v['6_ocean']['outside_the_ocean_km2_in_the_log']['other_lakes_and_basins_km2'] / 1e6:.2f} million km2) and add up again from the blocks",
        f"the projection (PROJ's igh_o is equal-area on a sphere of 6,378 km): largest deviation of the areal scale {v['7_projection']['largest_areal_scale_deviation']:.5f} at 300 places; the domain of the map is {v['7_projection']['domain_over_sphere'] * 100:.2f} per cent of the sphere's area; {v['7_projection']['holes_in_alpha']} holes and {v['7_projection']['strays_in_alpha']} strays in {v['7_projection']['random_pixels']:,} fresh random pixels; "
        f"the sea area of the projected raster is within {abs(v['7_projection']['relative_difference']) * 100:.2f} per cent of the blocks' (largest difference in a band of 10 degrees with more than 1 million km2 of sea: {v['7_projection']['largest_band_difference'] * 100:.2f} per cent) and {v['7_projection']['agreement_more_sea_than_land_pct']:.1f} per cent of 3,000 blocks agree with their pixel",
        'the shares are summed again with math.fsum and equal the log\'s; the classes add up to 100 per cent',
        'make_map.py asserts that the titles fit the page, that every text lies inside the page margins, that the ocean names do not overlap and that the sources band fits',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; prepare_world.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG, crops of it and the final Facebook JPEG were looked at; crops of the 600 dpi PNG were looked at',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        '"measured" means that the cell is coded 10 to 17 in GEBCO\'s Type Identifier grid, that is a direct method, and that the data were shared with GEBCO; soundings kept private, by navies or companies, are null here. "Null" does not mean nobody has ever looked',
        'the Type Identifier grid says what a cell rests on, not how good it is: a single-beam track, a multibeam swath and a lidar survey all count as measured, and a measured cell may be old or coarse',
        "the figure of this map (cells whose depth rests on a direct method) is not the Seabed 2030 figure of the 'ocean floor mapped' (28.7 per cent, April 2026), which follows GEBCO's own definition of mapped",
        'cells are counted in blocks of 0.05 degree (12 x 12 cells) and projected with area averaging; a ship track is 1 or 2 cells wide (about 460 m to 900 m) and shows as a faint ribbon about 6 km wide, so the ink in a pixel is a share, not a line',
        'the sea is the set of cells that GEBCO does not code as land, inside blocks that touch Natural Earth\'s ocean polygon (coastal blocks are included in full); the 0.05 degree block is the unit of the mask, so cells a few kilometres inland of the polygon\'s edge with a non-land code count as sea, and the non-land cells outside the polygon (the bed under the Antarctic ice sheet, the Caspian Sea, other lakes and basins below sea level) are left out and counted apart; the floating ice shelves are inside the polygon',
        f"areas are exact on a sphere of 6,371 km; on the WGS 84 ellipsoid the measured share is {L['ellipsoid_check']['measured_share_pct_by_area']:.3f} per cent instead of {L['measured_share_pct_by_area']:.3f} (a difference of {abs(L['ellipsoid_check']['difference_from_the_sphere_in_share_points']):.4f} points), so the sphere does not change a share at the precision given",
        f"the picture is equal-area on the sphere of PROJ's igh_o (6,378 km), a pixel is {L['projection']['pixel_m'] / 1000:.2f} km on a side there; {L['projection']['removed_by_the_domain_test_pixels']:,} pixels beyond the edge of a lobe, where PROJ's inverse projection extrapolates, were removed; pixels at the edge of a lobe average land and sea of the next pixel; the polar bands (80 to 90 degrees) differ by up to {V['7_projection']['largest_band_difference'] * 100:.1f} per cent in sea area from the blocks",
        'GEBCO TID codes 70 to 72 and 45 to 48 are in "other indirect"; the split between gravity-predicted (40) and the rest of the null is GEBCO\'s',
        'the ocean names on the map are a drawing choice; the lobe outline comes from the projection'],
    'not_checked': ['the quality or age of the measurements', 'private soundings, which would reduce the null if they were shared', "how Seabed 2030's own coverage figure was computed (the page does not say)", 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal, 'proj': proj},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_tid_global.py', 'fetch_natural_earth.py', 'prepare_world.py', 'validate_world.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day18_World_LinkedIn.txt': sha(ROOT / 'Post_Day18_World_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('world_null_linkedin maps', 'world_null_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
stem = 'World_Null_Day18_Null_v1'
for k, d in ((f'{stem}_600dpi.png', 'world_null_linkedin maps'), (f'{stem}_facebook.jpg', 'world_null_facebook maps')):
    assert meta['posting_copies'][f'{d}/{k}']['sha256'] == meta['outputs'][k]['sha256'], k
assert meta['posting_copies']['world_null_linkedin maps/Post_Day18_World_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day18_World_LinkedIn.txt'] and len(meta['posting_copies']) == 3
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
