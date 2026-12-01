"""Day 18 (NULL), Where the sea floor has been measured: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DL = ROOT / 'outputs', ROOT / 'downloads' / 'gebco_2026_tid'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
log, val, key = read(ROOT / 'data' / 'prepare_log.json'), read(ROOT / 'data' / 'validation_log.json'), read(OUT / 'Sea_Floor_Measured_Key_numbers.json')
assert all(v['passed'] for v in val.values())
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
cl = log['by_class']; names = list(cl)
meta = {
    'built_on': '2026-11-15',
    'challenge': '#30DayMapChallenge 2026, Day 18: NULL (the description on the challenge page is blank)',
    'title': 'Where the sea floor has been measured',
    'version': 'v1',
    'what_it_is': "the sea floor off the Horn of Africa drawn only where GEBCO's world sea-floor grid rests on a measurement; everything else is left blank. GEBCO's own Type Identifier Grid, nothing estimated by me; no statistics on the image",
    'sources': {
        'tid_grid': {'publisher': 'GEBCO_2026 Type Identifier Grid, GEBCO Bathymetric Compilation Group 2026; held at the British Oceanographic Data Centre, served by CEDA (THREDDS, OPeNDAP); file gebco_2026_tid.nc dated 2026-04-22, created 2026-04-17 by its own attributes',
                     'box_fetched_2026-11-15': {'lon': [37, 62], 'lat': [-5.5, 17.5], 'rows_from_90S': [20280, 25799], 'columns_from_180W': [52080, 58079]}, 'box': fil(DL / 'box' / 'gebco_2026_tid_37E_62E_5.5S_17.5N.dods'),
                     'description_of_the_file_itself': fil(DL / 'das' / 'gebco_2026_tid.das'), 'plain_text_samples': {f'{d.name}/{p.name}': fil(p) for d in sorted(DL.iterdir()) if d.name.startswith('ascii_check') for p in sorted(d.glob('*.txt'))},
                     'licence_as_written_in_the_file': log['source']['licence_as_written_in_the_file'],
                     'terms_read_2026-11-15_on_gebco.net': 'placed in the public domain and may be used free of charge; users must acknowledge the source, must not suggest official status or endorsement by GEBCO, the IHO or the IOC, and must not mislead or misrepresent; not to be used for navigation or any purpose involving safety at sea',
                     'acknowledgment_given_by_gebco': 'GEBCO Bathymetric Compilation Group 2026 (2026). The GEBCO_2026 Grid - a continuous terrain model for oceans and land at 15 arc-second intervals. doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa (the file\'s own id attribute gives the DOI one letter short)'},
        'natural_earth': {'publisher': 'Natural Earth 1:10m marine areas 5.1.0 (sea names; from 15_inside_out/Sea_Floor_Package/downloads/natural_earth/) and the Day 15 grid of Natural Earth land and sea (15_inside_out/Sea_Floor_Package/data/grid.npz), used only for the inland-basin and coast checks',
                          'sha256': {k: v for k, v in log['inputs_sha256'].items() if k.startswith(('ne_10m', '15_inside_out'))}, 'licence': 'public domain as its terms are generally known; not re-read in this session'}},
    'results': {'window_km2': log['window_km2'], 'sea_km2': log['sea_km2'], 'land_km2': log['land_km2'], 'by_class': cl, 'by_code': log['by_code'], 'within_50_km_of_the_berbera_piers': log['within_50_km_of_the_berbera_piers'],
                'inland_depressions_turned_back_into_land': log['inland_depressions'], 'land_against_day_15': log['land_against_day_15'], 'km_per_inch': key['km_per_inch'], 'names': log['names']},
    'validation': val,
    'method': 'see the docstrings of prepare_data.py and make_map.py',
    'checks': [
        'every code in the box is one that the description of the file defines (asserted in prepare_data.py)',
        f"placement: six plain-text blocks (121 values each, with latitude and longitude) equal the box in all values; the three edge blocks would differ in {min(x for n, b in val['1_placement_against_the_plain_text_route']['blocks'].items() if 'edges' in n for x in b['values_that_would_differ_if_the_box_were_read_one_cell'].values())} to {max(x for n, b in val['1_placement_against_the_plain_text_route']['blocks'].items() if 'edges' in n for x in b['values_that_would_differ_if_the_box_were_read_one_cell'].values())} values if read one cell off",
        f"{val['2_cells_by_a_second_route']['same_code']} of {val['2_cells_by_a_second_route']['cells_tested']} random cells have the code that longitude, latitude and the box give",
        f"shares by 400,000 area-weighted cells from the box: {val['3_shares_by_area_weighted_cells_from_the_box']['share_of_the_sea_pct_from_the_box_area_weighted']} (grid: {val['3_shares_by_area_weighted_cells_from_the_box']['share_of_the_sea_pct_counted_on_the_equal_area_grid']})",
        f"GEBCO land against Natural Earth land: {val['4_coast_against_natural_earth']['pct_of_cells_where_land_and_sea_differ_with_no_move']}% of cells differ with no move, best fit within one cell of no move",
        f"inland groups closed off ({val['5_inland_basins_closed_off']['cells_of_sea_touching_them']} cells of sea touch them); {val['5_inland_basins_closed_off']['cells_with_code_40_in_the_box']} of {val['5_inland_basins_closed_off']['cells_turned_back_into_land']} of their cells are code 40 in the box",
        'the legend, scale bar and north arrow are asserted over land from their text extents; the three sea-name points are asserted inside their Natural Earth areas',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical measured.npz and prepare_log.json; the Facebook JPEG was made twice with identical bytes',
        'the 300 dpi PNG was looked at whole and in full-size crops, a 600 dpi crop was looked at, and the Facebook JPEG was opened'],
    'interpretation_limits': [
        "blank means no measurement in GEBCO's grid, not that nobody has looked; surveys never sent to GEBCO would not show",
        'the grid says what each cell is based on, not how accurate or how recent the measurement is',
        'measured = GEBCO codes 10 to 17, which include optical sensors (code 16, mostly within about 5 km of land): the thin dark rim along most coasts is mostly optical, not ship surveys',
        f"{log['inland_depressions']['reclassified_as_land']['km2']} km2 of cells GEBCO codes like sea were turned back into land (dry basins below sea level, e.g. the Danakil Depression); {val['5_inland_basins_closed_off']['km2_of_those_other_cells']} km2 of them carried a measurement code",
        'the coast is the edge of GEBCO land cells, not Natural Earth\'s coastline',
        'equal-area projection, north up: the north arrow is about 2 degrees off true north (measured for the Day 15 frame, which is the same)',
        'the Day 7 Berbera map is made from a different model (ETOPO1); the share of unmeasured sea near Berbera says nothing directly about its sources'],
    'not_checked': ['the grid against any survey', 'whether the TID grid needs its own citation', 'the Natural Earth terms', 'the names given to the inland basins from their positions', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_tid.py', 'fetch_tid_check.py', 'prepare_data.py', 'validate_measured.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'post_text': {'Post_Day18_LinkedIn.txt': sha(ROOT / 'Post_Day18_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('sea_floor_measured_linkedin maps', 'sea_floor_measured_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
