"""Day 21 (OpenStreetMap), second map, Hargeisa's buildings in OpenStreetMap in May and June 2026: write SOURCE_METADATA.json (checksums of the raw answers, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, OH, OA = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads' / 'ohsome', ROOT / 'downloads' / 'osm_api'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
log, val, key, fl = read(DATA / 'buildings_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Hargeisa_Building_Surge_Key_numbers.json'), read(OH / 'fetch_log.json')
assert val['passed'] and log['classes']['added_kept'] + log['classes']['added_deleted'] == key['added'] == 82734
gdal = subprocess.run([shutil.which('gdaltransform'), '--version'], capture_output=True, text=True).stdout.strip()
raw = {f'ohsome/{p.name}': sha(p) for p in sorted(OH.glob('*.json'))}; raw.update({f'osm_api/{p.name}': sha(p) for p in sorted(OA.glob('*.json'))})
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 21: OpenStreetMap ("The awesome data source for mapping. You can also use this day to edit OSM.") (second of three maps made for the day)',
    'title': "Hargeisa's buildings in OpenStreetMap, May and June 2026",
    'version': 'v1',
    'what_it_is': f"One square for every building that OpenStreetMap held, or held for a time, in the box 43.95 to 44.17 E, 9.45 to 9.66 N between 23 May and 27 July 2026, coloured by what happened to it: {log['classes']['earlier_present']:,} were already there on 23 May; {key['added']:,} were added on 24 May in {key['creation_changesets']} changesets between 07:58 and 20:03 UTC; {log['classes']['added_deleted']:,} of those were deleted ({key['deleted_on_9_and_10_june']:,} on 9 and 10 June) and {log['classes']['added_kept']:,} were still there at the end of the data. Under the map, the number of buildings in the box from 15 April to 27 July. Nothing is estimated; no editor is named; the data say what and when, not why. No edit was made to OpenStreetMap.",
    'sources': {
        'history': {'service': 'ohsome API (HeiGIT), https://api.ohsome.org/v1/contributions/centroid, filter building=* and type:way, properties=metadata (open, no login)', 'service_version': fl['service_version'], 'data_until': fl['service_data_until'], 'windows': fl['windows'],
                    'count_of_the_whole_period': fl['count_of_the_whole_period'], 'sum_of_windows': fl['sum_of_windows'], 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)', 'what_was_asked_for': 'OSM id, version, time, changeset number, creation or deletion flag and centroid of every contribution; no editor name',
                    'note': 'a deletion has no position: the position of a building is that of its latest version before deletion'},
        'osm_api_spot_check': {'service': 'OpenStreetMap API 0.6, https://api.openstreetmap.org/api/0.6/way/<id>/history.json, 30 ids, one request every 1.2 s', 'answers_kept': 'downloads/osm_api/', 'api_policy': 'the OpenStreetMap API usage policy was not read; 30 read requests were made, with the generic client name'},
        'raw_files_sha256': raw,
        'licence_and_credit': 'OpenStreetMap copyright page (https://www.openstreetmap.org/copyright) read 2026-11-18: open data under the ODbL; credit OpenStreetMap and its contributors and make clear the data are under the ODbL; a work that alters or builds upon the data may be distributed only under the same licence. The image carries "(c) OpenStreetMap contributors" and the ODbL statement with the address. Whether the image counts as a produced work under the ODbL was not examined.'},
    'results': {'contributions': log['contributions'], 'by_type': log['by_type'], 'building_ids': log['ids'], 'classes': log['classes'], 'buildings_present_at': log['buildings_present_at'], 'creations_on_24_May': log['creations_on_24_May'], 'deletions_from_24_May': log['deletions_from_24_May'],
                'earlier_buildings_deleted_after_24_May': log['earlier_buildings_deleted_after_24_May'], 'ids_restored_after_a_deletion_historical': log['ids_restored_after_a_deletion_historical'], 'creation_changesets_of_the_added': log['creation_changesets_of_the_added'],
                'deletion_changesets': log['deletion_changesets'], 'overlap_within_5m': log['overlap_within_5m'], 'not_drawn_outside_the_frame': key['not_drawn_outside_the_frame'], 'other_class_creations': log['other_class_creations'], 'km_per_inch': key['km_per_inch'], 'projection': '+proj=laea +lat_0=9.56 +lon_0=44.06 +datum=WGS84 +units=m'},
    'validation': val,
    'method': 'see the docstrings of fetch_buildings.py, prepare_data.py and make_map.py',
    'checks': [
        f"the windows add up to the service's count of the whole period ({fl['count_of_the_whole_period']:,} contributions); each window's rows equal its count before and after the download (asserted in fetch_buildings.py and prepare_data.py)",
        'no contribution is repeated; every id begins with a creation; every non-deletion has a position (asserted in prepare_data.py)',
        f"the building layer rebuilt from the edits equals ohsome's own count of buildings (a different question, which does not use the contributions) at ten dates, exactly: {', '.join(f'{d[:10]} {v['replay']:,}' for d, v in val['1_snapshots']['dates'].items())}",
        f"{val['2_database_history']['answered']} building ids drawn at random (seed 21; {val['2_database_history']['by_class']}) were asked for again from the OpenStreetMap API's own history: creation time and changeset, deletion time and changeset, visibility and number of versions all equal the table's",
        f"the service's count of contributions on 24 May ({val['3_contribution_counts']['2026-05-24']['ohsome']:,}) equals the replay's creations plus deletions on that day, and its count for 9 to 10 June ({val['3_contribution_counts']['2026-06-09_to_06-10']['ohsome']:,}) equals the replay's deletions",
        f"the count of added buildings whose centre lies within 5 m of an earlier building's centre, done by brute force over every pair, equals the spatial-hash count (deleted: {val['4_overlap_within_5m_of_an_earlier_building']['added_deleted']['brute_force']}, kept: {val['4_overlap_within_5m_of_an_earlier_building']['added_kept']['brute_force']}); earlier present + added and kept + created later - earlier deleted = buildings present at the end",
        'make_map.py asserts that the titles fit the page and that no legend text overlaps another',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at, the 600 dpi PNG at full size in two crops (the middle of the city; the timeline, legend and sources), and the Facebook JPEG was opened'],
    'interpretation_limits': [
        'the data say what was added and deleted and when; they do not say who or why, and nothing in this package examines the cause (an import, an automated upload, duplicates, a clean-up are all possible readings and none is claimed)',
        'a building is an OpenStreetMap way tagged building=*; its id is its identity: a building deleted and re-uploaded with a new id counts as one deleted and one added',
        f"the squares are the centres of the buildings, drawn about 19 m wide whatever the building's size; {key['not_drawn_outside_the_frame']:,} buildings outside the frame are not drawn; the box 43.95 to 44.17 E, 9.45 to 9.66 N is a box, not the city's boundary",
        'the deleted and the kept additions do not lie on top of each other or on the earlier buildings: only a handful of centres lie within 5 m of another (a plain measure of overlap, not a test for duplicates)',
        'the history ends on 2026-07-27 09:00 UTC, the end of the service\'s data; later changes are not in the picture',
        f"{log['ids_restored_after_a_deletion_historical']} building ids from 2013 to 2020 were deleted and later restored; their first creation sets their class, which is 'earlier' for all of them; they do not touch May to July 2026",
        'a local equal-area projection centred on Hargeisa (distances true at the centre, error below 0.01 per cent across the box); 5 km bar is true at the centre'],
    'not_checked': ['why the buildings were added and deleted', 'whether the deleted or the kept buildings match real buildings on the ground', 'the OpenStreetMap API usage policy beyond the volume (30 requests)', 'whether the image is a produced work under the ODbL', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdaltransform': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_buildings.py', 'prepare_data.py', 'validate_buildings.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day21_Buildings_LinkedIn.txt': sha(ROOT / 'Post_Day21_Buildings_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('hargeisa_building_surge_linkedin maps', 'hargeisa_building_surge_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
