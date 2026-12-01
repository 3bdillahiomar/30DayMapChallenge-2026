"""#30DayMapChallenge 2026 | Day 18: NULL | Where no species has been recorded: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import csv, hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
L, V, K = read(DATA / 'gaps_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Species_Gaps_Key_numbers.json')
assert V['passed'] and V['checks_done'] == 8
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
v = {k: V[k] for k in ('1_tiles', '2_decoder', '3_counts', '4_blanks', '5_frame', '6_grid', '7_units', '8_tables')}
C, T = L['counted'], L['tiles']
tiles = list(csv.DictReader(open(DL / 'gbif_tiles' / 'tiles.csv', newline='', encoding='utf-8')))
meta = {
    'built_on': '2026-11-19',
    'challenge': '#30DayMapChallenge 2026, Day 18: NULL (the description on the challenge page is blank)',
    'title': 'Where no species has been recorded',
    'version': 'v1 (a third Day 18 candidate: the other two are ../Sea_Floor_Measured_Package/ and ../World_Null_Package/, neither is replaced)',
    'what_it_is': f"East Africa (the eleven Natural Earth units of the Day 12 and Day 24 maps) in squares of {T['square_side_degrees']} degree (about 9.8 km). A square is inked if GBIF holds at least one occurrence record with a coordinate in it, blank if it holds none. "
                  f"Of {C['squares']:,} land squares counted ({C['area_km2'] / 1e6:.2f} million km2), {C['blank_squares']:,} ({C['blank_share_of_squares_pct']:.1f} per cent; {C['blank_share_of_area_pct']:.1f} per cent of the area) have no record; the largest blank patch is {L['largest_blank_patch']['area_km2']:,.0f} km2; "
                  f"{L['by_class']['1,000 or more']['squares']:,} squares hold {100 * L['by_class']['1,000 or more']['records'] / C['records']:.0f} per cent of the {C['records']:,} records in the counted squares. GBIF's density tiles were fetched on {T['requested_at_utc']}.",
    'sources': {
        'gbif_tiles': {'url_pattern': (DL / 'gbif_tiles' / 'request.txt').read_text(encoding='utf-8').splitlines()[0], 'first_request_utc': T['requested_at_utc'], 'tiles': tiles},
        'gbif_search_frame': {'request': (DL / 'gbif_search_frame' / 'request.txt').read_text(encoding='utf-8').splitlines(), 'counts': L['search_api_frame']},
        'natural_earth': 'Natural Earth 1:10m admin_0 countries, admin_0 boundary lines (land) and lakes, public domain ("Made with Natural Earth."), copies of the files that Day 12 and Day 24 used, SHA-256 asserted in prepare_cells.py; the terms page was read on 2026-11-18',
        'gbif_terms': "GBIF's data-use and citation pages returned HTTP 403 to the fetch tool on 2026-11-18 and were not read. Every dataset behind the counts has its own licence (CC0, CC BY or CC BY-NC) in GBIF's API; the map shows counts per square only, no record, no name, no coordinate of a record. Cited as GBIF.org with the date of the request."},
    'results': {k: L[k] for k in ('tiles', 'frame_lon_lat', 'frame_squares', 'frame_squares_with_a_record', 'frame_records_from_the_tiles', 'records_in_squares_not_counted_in_the_frame', 'counted', 'by_class', 'units', 'largest_blank_patch', 'projection')},
    'validation': V,
    'method': 'see the docstrings of fetch_gbif_tiles.py, prepare_cells.py, validate_cells.py and make_map.py',
    'checks': [
        f"the {v['1_tiles']['tiles_on_disk']} tiles on disk have the SHA-256 of tiles.csv and {v['1_tiles']['tiles_asked_again']} tiles asked for again give the same {v['1_tiles']['squares_compared']:,} squares and counts",
        f"GDAL's vector tile reader and mvt_reader.py give the same squares and counts in {v['2_decoder']['tiles']} tiles ({v['2_decoder']['squares_compared']:,} squares); the counts are zigzag-encoded integers: the first version of the reader did not decode them and the script halved the raw numbers, believing that the service counts twice; the numbers were right and the reason wrong, until GDAL's reader gave the plain count",
        f"{v['3_counts']['squares_asked']} squares with records (30 of each class) asked from the live search API: {v['3_counts']['exactly_equal']} have exactly the count of the tile, the other {len(v['3_counts']['squares_that_differ'])} differ by at most {v['3_counts']['largest_difference']} records ({v['3_counts']['largest_relative_difference'] * 100:.0f} per cent at most)",
        f"{v['4_blanks']['blank_squares_asked']} blank squares asked from the live search API: {v['4_blanks']['with_a_record_present_no_issue']} hold a record that is present and without a geospatial issue; with no filter {v['4_blanks']['with_a_record_when_no_filter_is_used']} hold {v['4_blanks']['records_in_them_with_no_filter']} records (flagged by GBIF as having a geospatial issue, or absences)",
        f"the records of the squares of the frame ({v['5_frame']['records_from_the_tiles']:,}) are within {abs(v['5_frame']['relative_difference']) * 100:.2f} per cent of the search API's count ({v['5_frame']['records_from_the_search_api']:,}); GBIF's kingdom keys 1 and 6 are {v['5_frame']['kingdom_1']} and {v['5_frame']['kingdom_6']}",
        f"{v['6_grid']['squares_checked']} squares: the position in the tile and the column and row give the same west and north edge, and the same count ({v['6_grid']['squares_that_differ']} differ)",
        f"{v['7_units']['squares_tested']:,} random squares put in the units and lakes again by ray casting: {v['7_units']['unit_differences']} differences of unit, {v['7_units']['lake_differences']} of lake",
        f"the tables were re-summed with other routes: {v['8_tables']['counted_squares']:,} counted squares, {v['8_tables']['blank_squares']:,} blank, areas integrated numerically (Simpson), the largest blank patch and the number of patches found again by union-find",
        'make_map.py asserts that the legend lies over sea and the scale bar and north arrow over land, that nothing else is printed inside the frame (no names, no numbers), that the titles fit the page and that the sources band fits',
        'two consecutive runs of prepare_cells.py gave identical files, and two runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG and the final Facebook JPEG were looked at',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        '"No record" means no occurrence record with a coordinate in GBIF that GBIF has not flagged as having a geospatial issue, in the snapshot behind its density tiles (the frame count of the tiles is within 0.05 per cent of the live search); it does not mean no species, and not that nobody has looked: surveys, herbaria and national databases that were never shared with GBIF are not in it',
        'recording follows access: roads, towns, parks, lakes and where observers can go; the map is partly a map of that. 87 per cent of the records in the frame are animals and 9 per cent plants, so a square is "recorded" mostly by what an observer of animals saw',
        'a count is records, not species: a square with 1,000 records may hold a few species; a record is a record of an organism at a place and a time, and the same observation can be published twice',
        'some positions are deliberately blurred (threatened taxa) or state a large uncertainty, so a record may sit in a neighbouring square; the density tiles take the coordinate as it is',
        'a square is counted if its centre is in one of the eleven units and not in a Natural Earth lake; a coastal square whose centre is at sea is not counted even if part of it is land; the squares with a record are drawn clipped to the land of the units; islands in lakes are counted as land but are hidden under the lake colour in the picture',
        'the neighbouring land, the sea and the lakes are not counted; 2.36 million of the 14.2 million records of the frame lie in squares that are not counted',
        'the units are Natural Earth\'s, drawn as Natural Earth has them: its boundary lines are solid or dashed by its own classes and nothing is named or tinted apart; the per-unit table is in the README and the CSV only',
        'equirectangular projection, true scale at 3 N; squares are 0.0879 degree on each side, so they are 9.8 km at the equator and 9.2 km east to west at 18.8 N'],
    'not_checked': ["GBIF's own terms of use and citation pages (HTTP 403)", 'that the tile snapshot and the live search stay equal after 2026-11-19', 'the quality of the records, their identification or their coordinate precision', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_gbif_tiles.py', 'mvt_reader.py', 'prepare_cells.py', 'validate_cells.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'raw_files_sha256': {f'{p.parent.name}/{p.name}': sha(p) for p in sorted((DL / 'natural_earth').rglob('*.zip'))},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day18_Species_Gaps_LinkedIn.txt': sha(ROOT / 'Post_Day18_Species_Gaps_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('species_gaps_linkedin maps', 'species_gaps_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
stem = 'Species_Gaps_Day18_Null_v1'
for k, d in ((f'{stem}_600dpi.png', 'species_gaps_linkedin maps'), (f'{stem}_facebook.jpg', 'species_gaps_facebook maps')):
    assert meta['posting_copies'][f'{d}/{k}']['sha256'] == meta['outputs'][k]['sha256'], k
assert meta['posting_copies']['species_gaps_linkedin maps/Post_Day18_Species_Gaps_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day18_Species_Gaps_LinkedIn.txt'] and len(meta['posting_copies']) == 3
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
