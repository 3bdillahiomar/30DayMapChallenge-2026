"""Day 21 (OpenStreetMap), Hargeisa's streets and their names in OpenStreetMap: write SOURCE_METADATA.json (checksums of the raw answers, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, OP, OH = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads' / 'overpass', ROOT / 'downloads' / 'ohsome'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
slog, val, key, req = read(DATA / 'streets_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Hargeisa_Street_Names_Key_numbers.json'), read(OP / 'highways.request.json')
assert val['passed'] and slog['ways'] == key['ways'] == 10342
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
raw = {f'{d.name}/{p.name}': sha(p) for d in (OP, OH) for p in sorted(d.glob('*.json'))}
by = slog['by_group']
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 21: OpenStreetMap ("The awesome data source for mapping. You can also use this day to edit OSM.")',
    'title': "Hargeisa's streets and their names in OpenStreetMap",
    'version': 'v1',
    'what_it_is': f"Every way tagged highway that OpenStreetMap holds in the box 43.95 to 44.17 E, 9.45 to 9.66 N on 18 November 2026 ({slog['ways']:,} ways), drawn dark if its name tag is filled ({slog['ways_with_a_name']} ways, {slog['share_named_by_ways_pct']} per cent of the ways, {slog['share_named_by_length_pct']} per cent of the length) and terracotta if not; main roads drawn thicker. Nothing is estimated. No name in OpenStreetMap does not mean no name on the ground. No edit was made to OpenStreetMap.",
    'sources': {
        'streets': {'service': 'Overpass API, https://overpass-api.de/api/interpreter (open, no login), one request: way["highway"](9.45,43.95,9.66,44.17); out geom tags;', 'request': req, 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)',
                    'count_after_the_download': read(OP / 'count_after.json'), 'raw_files_sha256': raw,
                    'server_notice': 'the public Overpass server answered HTTP 502 several times with a notice that it is intended for browser-based and human-operated tools and asks automated users to back off, to keep volume low and to run a local instance for heavy use; fewer than thirty successful Overpass requests were made in the course of this work (the download, counts, and the checks run twice), with waits and retries after each 502',
                    'licence_and_credit': 'OpenStreetMap copyright page (https://www.openstreetmap.org/copyright) read 2026-11-18: open data under the Open Database License (ODbL) by the OpenStreetMap Foundation; users must credit OpenStreetMap and its contributors and make clear that the data are available under the ODbL; a work that alters or builds upon the data may be distributed only under the same licence. The image carries "(c) OpenStreetMap contributors" and the ODbL statement with the address openstreetmap.org/copyright. Whether the image counts as a produced work under the ODbL was not examined.'},
        'history': {'service': 'ohsome API (HeiGIT), https://api.ohsome.org/v1/elements/count, same box; counts of highway ways and of highway ways with a name tag on 1 January of 2012 to 2026 and on 2026-07-27; data until 2026-07-27', 'by_year_on_1_january': slog['history_by_year_on_1_january'], 'last_day_2026_07_27': slog['last_day_2026_07_27'],
                    'note': 'the ohsome and Overpass numbers come from different services and dates; the history is used for the sentence about change over time'}},
    'results': {'ways': slog['ways'], 'ways_with_a_name': slog['ways_with_a_name'], 'share_named_by_ways_pct': slog['share_named_by_ways_pct'], 'length_in_box_km': slog['length_in_box_km'], 'named_length_km': slog['named_length_km'], 'share_named_by_length_pct': slog['share_named_by_length_pct'],
                'by_group': by, 'by_highway': slog['by_highway'], 'distinct_name_strings': slog['distinct_names'], 'names_on_more_than_one_way': slog['names_on_more_than_one_way'], 'longest_names': slog['longest_names'], 'name_tags': slog['name_tags'],
                'ways_with_only_a_language_name_tag_not_counted_as_named': slog['ways_with_only_a_language_name_tag_not_counted_as_named'], 'unnamed_main_roads': slog['unnamed_main_roads'], 'projection': slog['projection'], 'km_per_inch': key['km_per_inch'], 'labels_drawn': key['labels_drawn']},
    'validation': val,
    'method': 'see the docstrings of fetch_osm.py, prepare_data.py and make_map.py',
    'checks': [
        'every element is a way with a highway tag, a unique id and at least two points; the way count and the count of ways with a name tag equal the counts the server gave right after the download (asserted in prepare_data.py)',
        f"Overpass at the date of the ohsome history's last day (2026-07-27 00:00 UTC) and ohsome give the same numbers of highway ways and of highway ways with a name tag ({val['1_same_day_2026_07_27']['ohsome']['ways']:,} and {val['1_same_day_2026_07_27']['ohsome']['ways_with_name']}); see validation for the exact result of each",
        f"a fresh Overpass count equals the table's ({val['2_now']['overpass_ways']:,} and {val['2_now']['overpass_ways_with_name']}); {val['3_spot_check']['ways_checked']} ways drawn at random (seed 21) and asked for again by id equal the table in highway and name tags, number of nodes, first and last node",
        f"the total length computed a second way (haversine with the local radius {val['4_lengths']['local_radius_m']:,} m) agrees with the projected length within {abs(val['4_lengths']['difference_pct'])} per cent; no length inside the box exceeds a way's full length ({val['4_lengths']['ways_partly_outside_the_box']} ways extend beyond the box)",
        'make_map.py asserts that the titles fit the page, no two street labels overlap or leave the frame, and no legend text overlaps another',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, four files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at, a 300 dpi crop of the centre, the 600 dpi PNG at full size in two crops, and the Facebook JPEG was opened'],
    'interpretation_limits': [
        'a way is a segment, not a street: one street is usually several ways, so the counts of ways are counts of segments; by length the named share is higher than by ways',
        'has a name means a filled `name` tag; two ways carry only a name:en tag and are not counted (counting them would give 275); no way is tagged noname=yes, so none is recorded as having no name on the ground',
        f"{slog['distinct_names']} name strings occur, {slog['names_on_more_than_one_way']} of them on more than one way; the same street can appear under spelling variants (for example 'Road NO.1' and 'Road No. 1', 'Hargeisa ByPass' and 'Hargeisa Bypass'), so the number of streets with a name is smaller than the number of name strings",
        'the box is larger than the built-up city and includes countryside tracks and roads that leave the city; "the Hargeisa area" is a box, not a boundary; ways that only partly lie in the box are counted whole in the counts and by their inside length in the lengths',
        'main road means highway = trunk, primary, secondary, tertiary (and links) as tagged; the classes are mappers\' choices (the longest unnamed "main road", 9.4 km, is an unpaved tertiary road whose attribution tag reads "Mart Roumen; FAO-SWALIM; Madmappers-SOM-2008-01")',
        'no name in OpenStreetMap does not mean no name on the ground, and a name in OpenStreetMap is as good as the mapper who added it; the data cannot say how many streets truly have no name',
        'the number of ways rises from 3,390 (1 January 2018) to 6,915 (1 January 2019) in the ohsome history; the cause (an import or a mapping drive) was not examined',
        'street labels: names in Arabic script are drawn as the way\'s name:en tag when there is one, otherwise as their Latin part, because the plotting library does not shape Arabic text; the lines of those streets are drawn dark like all named streets; only the 21 longest names fit as labels',
        'a local equal-area projection (Lambert azimuthal equal-area centred on Hargeisa): distances are true at the centre and the error across the box is below 0.01 per cent'],
    'not_checked': ['whether the image is a produced work under the ODbL and what the share-alike clause then asks', 'the Overpass usage policy beyond the notice on its busy page', 'how many of the unnamed streets have a name on the ground', 'the cause of the jump in ways between 2018 and 2019', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_osm.py', 'prepare_data.py', 'validate_osm.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day21_LinkedIn.txt': sha(ROOT / 'Post_Day21_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('hargeisa_street_names_linkedin maps', 'hargeisa_street_names_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
