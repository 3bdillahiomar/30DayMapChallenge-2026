"""Day 21 (OpenStreetMap), third map, when Hargeisa's roads were added to OpenStreetMap: write SOURCE_METADATA.json (checksums of the raw answers, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, OH, OA = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads' / 'ohsome', ROOT / 'downloads' / 'osm_api'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
log, val, key, fl, sens = read(DATA / 'roads_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Hargeisa_Road_Sessions_Key_numbers.json'), read(OH / 'fetch_log.json'), read(DATA / 'burst_rule_sensitivity.json')
assert val['passed'] and log['roads_today'] == key['roads'] == 10342 and key['roads_in_bursts'] == log['created_in_a_burst']['roads'] == 6727
raw = {f'ohsome/{p.name}': sha(p) for p in sorted(OH.glob('*.json'))}; raw.update({f'osm_api/{p.name}': sha(p) for p in sorted(OA.glob('*.json'))})
h, c2, c3, c4 = val['1_history'], val['2_database_first_versions'], val['3_newest_roads'], val['4_bursts']
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 21: OpenStreetMap ("The awesome data source for mapping. You can also use this day to edit OSM.") (third of three maps made for the day)',
    'title': "When Hargeisa's roads were added to OpenStreetMap",
    'version': 'v1',
    'what_it_is': f"Every way tagged highway that OpenStreetMap holds in the box 43.95 to 44.17 E, 9.45 to 9.66 N on 18 November 2026 ({log['roads_today']:,} ways), coloured by the burst of work in which it was created: a burst is a run of busy days no more than 8 days apart, a busy day being one on which at least 100 of today's roads were created. {len(log['bursts'])} bursts hold {log['created_in_a_burst']['roads']:,} roads ({log['created_in_a_burst']['share_of_all_today_pct']} per cent) and cover 41 calendar days; {log['other_days']['roads']:,} roads were created on other days and {log['created_after_the_history']['roads']} are newer than the history (after 27 July 2026). Under the map, the roads created in each month. Nothing is estimated; no editor is named; the data say when, not who or why. No edit was made to OpenStreetMap.",
    'sources': {
        'road_table': {'what': "the first map's table of the 10,342 highway ways (Overpass API, 18 November 2026): ../Hargeisa_Street_Names_Package/data/ways.csv and ways.npz, copied to data/street_ways.* after their SHA-256 were checked against that package's SOURCE_METADATA.json (asserted in prepare_data.py)"},
        'history': {'service': 'ohsome API (HeiGIT), https://api.ohsome.org/v1/contributions/centroid, filter highway=* and type:way, properties=metadata (open, no login)', 'service_version': fl['service_version'], 'data_until': fl['service_data_until'], 'windows': fl['windows'],
                    'count_of_the_whole_period': fl['count_of_the_whole_period'], 'sum_of_windows': fl['sum_of_windows'], 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)', 'what_was_asked_for': 'OSM id, version, time, changeset number, creation or deletion flag and centroid of every contribution; no editor name',
                    'note': 'the centroids are not used; a road is joined to its first creation contribution by OSM id'},
        'osm_api_checks': {'service': 'OpenStreetMap API 0.6, https://api.openstreetmap.org/api/0.6/way/<id>/1.json (first version of a way), 50 ids, one request every 1.2 s', 'answers_kept': 'downloads/osm_api/', 'api_policy': 'the OpenStreetMap API usage policy was not read; 50 read requests were made, with the generic client name'},
        'ohsome_counts_for_the_check': 'elements/count of highway ways at 1 January 2012 to 2026 and 2026-07-27 00:00, fetched for the first map (../Hargeisa_Street_Names_Package/downloads/ohsome/); and at 2026-07-27 09:00 asked again by validate_roads.py',
        'raw_files_sha256': raw,
        'licence_and_credit': 'OpenStreetMap copyright page (https://www.openstreetmap.org/copyright) read 2026-11-18: open data under the ODbL; credit OpenStreetMap and its contributors and make clear the data are under the ODbL; a work that alters or builds upon the data may be distributed only under the same licence. The image carries "(c) OpenStreetMap contributors" and the ODbL statement with the address. Whether the image counts as a produced work under the ODbL was not examined.'},
    'results': {'roads_today': log['roads_today'], 'with_a_creation_record': log['with_a_creation_record'], 'created_after_the_history': log['created_after_the_history'], 'rule': log['rule'], 'bursts': log['bursts'], 'created_in_a_burst': log['created_in_a_burst'], 'other_days': log['other_days'],
                'changesets_that_created_todays_roads': log['changesets_that_created_todays_roads'], 'largest_changesets': log['largest_changesets'], 'by_year_of_creation': log['by_year_of_creation'], 'ids_in_the_history': log['ids_in_the_history'], 'contributions': log['contributions'],
                'main_roads_by_class': log['main_roads_by_class'], 'not_drawn_outside_the_frame': key['not_drawn_outside_the_frame'], 'km_per_inch': key['km_per_inch'], 'burst_rule_sensitivity': sens, 'projection': '+proj=laea +lat_0=9.56 +lon_0=44.06 +datum=WGS84 +units=m'},
    'validation': val,
    'method': 'see the docstrings of fetch_roads.py, prepare_data.py, burst_rule_sensitivity.py and make_map.py',
    'checks': [
        f"the windows add up to the service's count of the whole period ({fl['count_of_the_whole_period']:,} contributions); each window's rows equal its count before and after the download (asserted in fetch_roads.py and prepare_data.py)",
        f"every road that exists today but has no contribution has an id larger than every id in the history, so it was created after 27 July 2026 09:00 UTC ({log['created_after_the_history']['roads']} roads; asserted in prepare_data.py)",
        f"the road layer rebuilt from the contributions equals ohsome's own count of highway ways (a different question) at {h['dates_compared']} dates, exactly: {', '.join(f'{k[:10]} {v['replay']:,}' for k, v in h['counts'].items())}",
        f"{c2['asked']} roads drawn at random (seed {c2['seed']}) were asked for from the OpenStreetMap API (first version): changeset and calendar day equal the creation record in all {c2['answered']}; the time of the day equals it in {c2['time_of_day_equal']} and differs by 1 to 172 s in {len(c2['time_of_day_differs'])} (the test was first equal seconds and was changed to changeset and day after it stopped on those four; the cause was not examined; no road was created in the first five minutes after midnight UTC, so the offset cannot move a road to the day before)",
        f"{c3['asked']} of the newest roads (no contribution in the history) were asked for from the OpenStreetMap API: all {c3['first_versions_after_the_history_end']} were first created after the end of the history",
        f"the bursts found again by a second implementation are the same ({c4['bursts_by_the_second_implementation']}); roads in bursts + on other days + newer = all roads",
        'a rough pixel count per burst colour in the 300 dpi map looked for a wrongly assigned colour and found none (not a measurement)',
        'make_map.py asserts that the titles fit the page, that no legend or chart label overlaps another, and that the sources band fits',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, four files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at, the monthly chart at 300 dpi, the 600 dpi PNG at full size in a crop of the centre of the city, and the Facebook JPEG was opened',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        'the data say when a road was created and in which changeset; they do not say who made the edit, how, or why; an import, a survey, tracing and a clean-up are all possible readings and none is claimed or examined',
        '"created" is the creation of the OpenStreetMap way: splitting a road makes new ways at the time of the split, so a road can carry the date of a later edit that split an older one',
        'the history ends on 2026-07-27 09:00 UTC and the roads are those of 18 November 2026; a road created and deleted in between is not in the picture, and a road changed after its creation shows its creation date',
        'the bursts are the result of a rule of mine (minimum 100 roads on a day, gap of 8 days); with a minimum of 50 the share is 72.7 per cent and with 200 it is 52.6 per cent; the gap hardly matters between 8 and 14 days (data/burst_rule_sensitivity.json)',
        f"the box is a box, not the city's boundary, and includes countryside tracks; {key['not_drawn_outside_the_frame']} roads lie wholly outside the map frame and are not drawn",
        'whether the roads match real roads on the ground was not checked',
        'a local equal-area projection centred on Hargeisa (distances true at the centre, error below 0.01 per cent across the box); 5 km bar is true at the centre'],
    'not_checked': ['who made the edits and why', 'whether the roads match real roads on the ground', 'the OpenStreetMap API usage policy beyond the volume (50 requests)', 'whether the image is a produced work under the ODbL', 'the cause of the 1 to 172 second offsets in the creation time', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_roads.py', 'prepare_data.py', 'burst_rule_sensitivity.py', 'validate_roads.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day21_Roads_LinkedIn.txt': sha(ROOT / 'Post_Day21_Roads_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('hargeisa_road_sessions_linkedin maps', 'hargeisa_road_sessions_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
