"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A map made only of dots: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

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
L, V, K = read(DATA / 'dots_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Wikipedia_Dots_Key_numbers.json')
assert V['passed'] and V['checks_done'] == 7
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
v = {k: V[k] for k in ('1_dump', '2_parser', '3_api', '4_dots', '5_projection', '6_land', '7_numbers')}
req = lambda d: (DL / d / 'request.txt').read_text(encoding='utf-8').splitlines()
batches = list(csv.DictReader(open(DL / 'enwiki_pages' / 'requests.csv', newline='', encoding='utf-8')))
meta = {
    'built_on': '2026-11-19',
    'challenge': '#30DayMapChallenge 2026, Day 25: Is this a map?',
    'title': 'A map made only of dots',
    'version': 'v1 (one of three Day 25 candidates: the others are ../Sky_Above_Hargeisa_Package/ and ../Ship_Strip_Package/)',
    'what_it_is': f"One dot for every English Wikipedia article that has a primary coordinate on Earth in the frame 28 to 62 E, 5 S to 24 N (the frame of the Day 19 and Day 20 maps): {L['dots']:,} dots, from the table geo_tags of the dump of 1 November 2026. No coast, no borders, no names, no grid; a frame, a scale bar and a north arrow. "
                  f"{L['dots_on_land_pct']:.1f} per cent of the dots lie on land (Natural Earth 1:10m countries); {L['squares_of_one_degree']['with_a_dot']} of the {L['squares_of_one_degree']['total']} squares of one degree hold a dot, the most dots in one is {L['squares_of_one_degree']['most_dots_in_one']}. Lambert azimuthal equal-area centred on 45 E, 9.5 N.",
    'sources': {
        'enwiki_geo_tags': {'url': req('enwiki_geo_tags')[0], 'dated_address': 'https://dumps.wikimedia.org/enwiki/20261101/enwiki-20261101-geo_tags.sql.gz (same size, same date: checked)', 'requested_at_utc': req('enwiki_geo_tags')[1], 'file': fil(DL / 'enwiki_geo_tags' / 'enwiki-latest-geo_tags.sql.gz'), 'last_modified': L['dump']['last_modified']},
        'enwiki_api': {'url_pattern': req('enwiki_pages')[0], 'first_request_utc': req('enwiki_pages')[1], 'batches': len(batches), 'pages_asked': L['api']['pages_asked'], 'batch_sha256': {b['batch']: b['sha256'] for b in batches}},
        'natural_earth': {'file': 'downloads/natural_earth/countries/ne_10m_admin_0_countries.zip', 'sha256': sha(DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip'), 'note': 'Natural Earth 1:10m admin_0 countries, public domain ("Made with Natural Earth."), a copy of the file that Days 12 and 24 used; used for one number (dots on land), not drawn'},
        'terms': "Wikipedia's text is under CC BY-SA 4.0 (and the GFDL) and its database dumps are published by the Wikimedia Foundation for reuse; the map uses positions only, no text, title or name of any page, and credits Wikipedia contributors with the licence. The Wikimedia pages on dump terms and on the User-Agent policy were not read. "
                 "Wikimedia asks automated clients to name a contact in the User-Agent; the generic client name personal-map-script/1.0 was sent instead (no personal details) and every request was answered. The API was asked in 220 batches of 50 page ids, one at a time with a pause of 0.25 s."},
    'results': {k: L[k] for k in ('dump', 'api', 'frame_lon_lat', 'projection', 'frame_extent_km', 'dots', 'excluded', 'distinct_coordinates', 'dots_on_land', 'dots_on_land_pct', 'live_coordinate', 'squares_of_one_degree', 'lat_range', 'lon_range')},
    'validation': V,
    'method': 'see the docstrings of fetch_geotags.py, fetch_pages.py, prepare_dots.py, validate_dots.py and make_map.py',
    'checks': [
        f"the local dump has the size and date of the dated address and {v['1_dump']['pieces_asked_again']} pieces of 64 KB asked for again by range request are byte-identical ({v['1_dump']['pieces_that_differ']} differ)",
        f"another parser (split on commas) finds the same {v['2_parser']['primary_rows_in_the_frame_second_parser']:,} primary coordinates in the frame; every dot has the same position",
        f"the {v['3_api']['batches']} stored API answers have the SHA-256 of requests.csv; {v['3_api']['pages_asked_again']} pages asked for again: {v['3_api']['pages_with_another_existence_or_namespace']} with another existence or namespace, {v['3_api']['pages_with_another_coordinate']} with another coordinate",
        f"the dots built again from the raw answers are the same {v['4_dots']['dots_rebuilt']:,} pages; the excluded pages by reason are the same ({', '.join(f'{k}: {n}' for k, n in v['4_dots']['excluded_in_the_log'].items())})",
        f"projection: dots projected back give their longitude and latitude (largest difference {v['5_projection']['largest_round_trip_difference_degrees']:.0e} degree); the areal scale against the WGS 84 ellipsoid is 1 within {v['5_projection']['largest_areal_scale_deviation']:.0e} at 300 places; the frame's corners are where the projection puts them",
        f"dots on land counted again with ray casting written here: {v['6_land']['dots_on_land_here']:,}, the same dots ({v['6_land']['dots_that_differ']} differ); two sea points and three land points as controls are right",
        'squares of one degree with a dot, the most dots in one, the distinct coordinates and the share of dots on land counted again with plain Python',
        'make_map.py asserts that the key lies inside the frame and under no dot, that nothing else is printed inside the frame, that nothing on the page names a country, a sea or a place, and that the title and sources fit the page',
        'two runs of prepare_dots.py gave identical files, and two runs of make_map.py gave byte-identical PNG and JSON at 300 dpi and again at 600 dpi',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG and the final Facebook JPEG were looked at',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        'the map shows where the English Wikipedia has articles with a coordinate, not where places are: editors write about what they write about, and the density follows their interests, the sources they use and how easy a place is to find in them',
        'an article is a page of namespace 0 that exists on 2026-11-19 and has a primary coordinate on Earth in the dump of 1 November 2026; pages of other namespaces (user pages, files, project pages, drafts) and pages deleted since are left out; an article may be about something that is not a place (an event, a ship, a person) and carry a coordinate',
        "the coordinate is the dump's; the API's coordinate, asked for later, is the same for nearly every page (the log counts the few that are not); coordinates in Wikipedia are of very different precision, and many places that share a coordinate are drawn as one dot on top of another",
        'only primary coordinates are used: an article with several coordinates is one dot; an article whose coordinates are all secondary is not drawn',
        '97 per cent of the dots lie on land as Natural Earth 1:10m draws it; the rest were not looked at one by one (small islands, ports and features at sea are likely, and so are wrong coordinates)',
        'Lambert azimuthal equal-area centred on 45 E, 9.5 N: areas are true, shapes bend away from the centre; the north arrow is true at the centre only'],
    'not_checked': ["Wikimedia's own pages on dump terms and the User-Agent policy", 'whether the coordinates are right (a wrong coordinate puts a dot in the wrong place; no article was checked by hand)', 'the other language editions of Wikipedia', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_geotags.py', 'fetch_pages.py', 'prepare_dots.py', 'validate_dots.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day25_Wikipedia_Dots_LinkedIn.txt': sha(ROOT / 'Post_Day25_Wikipedia_Dots_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('wikipedia_dots_linkedin maps', 'wikipedia_dots_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
stem = 'Wikipedia_Dots_Day25_IsThisAMap_v1'
for k, d in ((f'{stem}_600dpi.png', 'wikipedia_dots_linkedin maps'), (f'{stem}_facebook.jpg', 'wikipedia_dots_facebook maps')):
    assert meta['posting_copies'][f'{d}/{k}']['sha256'] == meta['outputs'][k]['sha256'], k
assert meta['posting_copies']['wikipedia_dots_linkedin maps/Post_Day25_Wikipedia_Dots_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day25_Wikipedia_Dots_LinkedIn.txt'] and len(meta['posting_copies']) == 3
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
