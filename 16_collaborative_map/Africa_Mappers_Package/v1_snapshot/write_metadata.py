"""Day 16 (Collaborative map), The people who mapped Africa's big cities: write SOURCE_METADATA.json (checksums of inputs, raw answers, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads' / 'ohsome'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
mj, sel, geo, val = read(DATA / 'mappers.json'), read(DATA / 'select_log.json'), read(DATA / 'geometry_log.json'), read(DATA / 'validation_log.json')
key, fetch = read(OUT / 'Africa_Mappers_Key_numbers.json'), read(DL / 'fetch_log.json')
rows, svc = mj['cities'], mj['service']
assert val['passed'] and len(rows) == sel['cities_kept'] == 49 and not fetch['failed']
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
raw = {f'{d.name}/{p.name}': sha(p) for d in sorted(DL.iterdir()) if d.is_dir() for p in sorted(d.glob('*.json'))}
assert len(raw) == fetch['queries'] == 3 * len(rows), (len(raw), fetch['queries'])
ck = val['checked_cities']
done = [c for c, v in ck.items() if v['other_service']['done']]
notdone = {c: ck[c]['other_service']['why'] for c in ck if not ck[c]['other_service']['done']}
top = sorted(rows, key=lambda r: -r['mappers_ever'])
waves = [r for r in rows if r['wave']]
meta = {
    'built_on': '2026-11-17',
    'challenge': '#30DayMapChallenge 2026, Day 16: Collaborative map',
    'title': "The people who mapped Africa's big cities",
    'version': 'v1',
    'what_it_is': f"{len(rows)} African cities of a million or more (Natural Earth's own population figure, after merging places closer than 40 km): a circle sized by the number of OpenStreetMap accounts that ever edited a building or a road within 20 km of the city's point, and ten bars for the accounts active in each year 2016 to 2025. Counts come from the ohsome API (HeiGIT); nothing is estimated; no mapper is named.",
    'sources': {
        'counts': {'service': 'ohsome API (HeiGIT), https://api.ohsome.org/v1/ (users/count and elements/count, POST, no login)', 'api_version': svc['api_version'], 'data_until': svc['data_until'], 'fetched': svc['fetched'],
                   'queries_per_city': {'ever': 'users/count, time 2007-10-08,2026-01-01, filter building=* or highway=*',
                                        'yearly': 'users/count, time 2016-01-01/2026-01-01/P1Y, same filter (ten calendar years; accounts active in each year, not new accounts)',
                                        'buildings': 'elements/count, time 2026-01-01, filter building=* and type:way'},
                   'queries': fetch['queries'], 'failed': len(fetch['failed']), 'seconds': fetch['seconds'], 'workers': fetch['workers'], 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)',
                   'raw_answers_sha256': raw, 'metadata_json': fil(DL / 'metadata.json'), 'fetch_log': fil(DL / 'fetch_log.json'),
                   'terms_read_2026-11-17_on_ohsome.org/copyrights': 'data and statistics are based on data by (c) OpenStreetMap contributors; ODbL 1.0; aggregated results can be considered facts; acknowledge the provenance by attributing HeiGIT',
                   'attribution_given': svc['attribution']},
        'natural_earth': {'publisher': 'Natural Earth 1:10m populated places (simple), admin 0 countries, admin 0 boundary lines (land) and lakes, the files downloaded for Day 12 (12_power/East_Africa_Wind_Package/downloads/natural_earth/) and read by path',
                          'sha256': {**sel['inputs_sha256'], **geo['inputs_sha256']}, 'licence': 'public domain as its terms are generally known; not re-read in this session'}},
    'results': {'cities': len(rows), 'places_of_a_million_or_more_in_africa': sel['places_of_a_million_or_more_in_africa'], 'merged_into_larger_neighbour': sel['merged'], 'rule': sel['rule'],
                'largest': [{'city': r['city'], 'mappers_ever': r['mappers_ever']} for r in top[:5]], 'smallest': [{'city': r['city'], 'mappers_ever': r['mappers_ever']} for r in top[-3:]],
                'cities_with_a_wave': {'count': len(waves), 'rule': 'busiest year has at least 50 mappers and at least 2.5 times the median of the other nine years', 'list': key['waves']},
                'inset_cities': key['inset_cities'], 'km_per_inch': {'main': key['km_per_inch_main'], 'inset': key['km_per_inch_inset']}, 'projection': geo['projection'],
                'layout': {'lines_through_another_block': key['lines_through_another_block'], 'lines_crossing_lines': key['lines_crossing_lines'], 'lines_across_another_circle': key['lines_across_another_circle'],
                           'note': "the one line across another circle (main map) is Vereeniging's: its circle lies inside Johannesburg's"}},
    'validation': val,
    'method': 'see the docstrings of select_cities.py, prepare_geometry.py, prepare_data.py and make_map.py',
    'checks': [
        'every answer carries the asked-for time stamps and whole non-negative counts; for every city mappers ever is at least the busiest single year (asserted in prepare_data.py)',
        f"validate_counts.py for {', '.join(ck)}: asking again gave identical answers; a 10 km box inside the 40 km box counted fewer mappers ({', '.join(str(ck[c]['nested']['mappers_ever_in_the_10_km_box']) + ' against ' + str(ck[c]['mappers_ever_stored']) for c in ck)})",
        f"Overpass (second service) found fewer accounts that made the current version of a way in the 10 km box than ohsome counted ever, for {', '.join(done)}; a sanity bound, since the two measure different things",
        'all 49 boxes are 40 km by 40 km within 0.1 km',
        'make_map.py asserts after placement: every label inside its window and clear of the keep-out rectangles, every circle and every other label; the legend, scale bar and inset over sea; the title and subtitle inside the page; the lines through another label (0) and crossing lines (0) are counted',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at; the 600 dpi PNG at full size in two crops (Gulf of Guinea inset; Cameroon to Lake Victoria); a crop around Johannesburg; and the Facebook JPEG was opened'],
    'interpretation_limits': [
        'a mapper is an OpenStreetMap account: one person can have several, and organised drives, imports and bots are accounts too',
        'only edits to objects tagged building or highway are counted',
        '"active in a year" is not "new in that year"; "ever" starts at 2007-10-08',
        'a burst in one year is a fact of the data; its cause is not in the data',
        "each count is for a 40 km box around Natural Earth's point, not the official city; a box can hold neighbouring towns that are not in the list; an account that edited in two boxes counts in each",
        "Natural Earth's pop_max is its own figure; some entries are odd (Ikare); cities it puts below a million are left out",
        'buildings per mapper range widely; where buildings were imported a few accounts can account for many',
        'equal-area projection: shapes bent away from the centre; the 1,000 km bar is true at the centre only'],
    'not_checked': [f"Overpass check for {c}: {why}" for c, why in notdone.items()] + [
        f'a second-route check of the counts for the other {len(rows) - len(ck)} cities', 'a comparison with OpenStreetMap statistics sites', 'which accounts are imports or bots', 'accounts that appear in more than one city',
        'the Natural Earth terms', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('select_cities.py', 'fetch_counts.py', 'prepare_geometry.py', 'prepare_data.py', 'validate_counts.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day16_LinkedIn.txt': sha(ROOT / 'Post_Day16_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('africa_mappers_linkedin maps', 'africa_mappers_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
