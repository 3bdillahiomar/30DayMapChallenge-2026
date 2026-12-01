"""Day 19 (Smell), Where frankincense and myrrh trees have been recorded, version 2 (version 1 plus Somali names): write SOURCE_METADATA.json (checksums of the raw answers, inputs, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import collections, hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, DL, V1, SN = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads' / 'gbif', ROOT / 'v1_snapshot', ROOT / 'downloads' / 'somali_names'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
fetch, rlog, geo, val, key = read(DL / 'fetch_log.json'), read(DATA / 'records_log.json'), read(DATA / 'geometry_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Incense_Trees_Key_numbers_v2.json')
assert val['passed'] and rlog['records'] == sum(fetch['records_fetched'].values()) == key['records'] == 4621 and geo['dots']['places'] == key['places']
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
snames = read(DATA / 'somali_names_check.json')
raw = {f'{d.name}/{p.name}': sha(p) for d in sorted(DL.iterdir()) if d.is_dir() for p in sorted(d.glob('*.json'))}
assert len(raw) == fetch['files_written'] == 16 + 59, (len(raw), fetch['files_written'])             # 16 pages of records (3 + 13) and 59 dataset files
B, Cm = rlog['by_genus']['Boswellia'], rlog['by_genus']['Commiphora']
raw_recs = [r for g in ('Boswellia', 'Commiphora') for f in sorted((DL / g).glob('page_*.json')) for r in read(f)['response']['results']]
title_of = lambda k: read(DL / 'datasets' / f'{k}.json')['response']['title']
living = collections.Counter(title_of(r['datasetKey']) for r in raw_recs if r['basisOfRecord'] == 'LIVING_SPECIMEN')
n_plot = sum(v for k, v in living.items() if k.startswith('Tree Species Occurrence Data')); n_garden = sum(v for k, v in living.items() if 'Living Plant Collections' in k); n_bio = sum(v for k, v in living.items() if 'Collecting Mission' in k)
assert n_plot + n_garden + n_bio == sum(living.values()) == 310, living
rounded = collections.Counter(r['genus'] for r in raw_recs if 'COORDINATE_ROUNDED' in r.get('issues', []))
why = val['5_blurred_25_to_50_km']['by_reason_in_the_raw_record']
lic = {k: B['by_record_licence'].get(k, 0) + Cm['by_record_licence'].get(k, 0) for k in ('CC0 1.0', 'CC BY 4.0', 'CC BY-NC 4.0')}
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 19: Smell ("How do you map things which your nose can sense? What does a smelly map look like?")',
    'title': 'Where frankincense and myrrh trees have been recorded',
    'version': 'v2',
    'what_changed_since_v1': 'The legend carries three Somali words (foox for frankincense; malmal for myrrh; didin for the myrrh tree), the sources line names where they come from, the post has a line with them, and the bottom band is a little taller. The map, the data and every number are unchanged. v1\'s files are kept: outputs/*_v1*, outputs/Incense_Trees_By_Country.csv, outputs/Incense_Trees_Key_numbers.json and v1_snapshot/ (scripts, README, metadata, post text).',
    'what_it_is': f"A dot map of the places where trees of the genus Boswellia (the frankincense trees) and of the genus Commiphora (which includes the myrrh trees; most of its species give no myrrh) were recorded in GBIF, in the box 28 to 62 E, 5 S to 24 N: {rlog['records']:,} records at {rlog['places_in_all']:,} places. It maps where people recorded these trees, not where they grow; nothing is estimated and no range is drawn.",
    'sources': {
        'records': {'service': 'GBIF occurrence search, https://api.gbif.org/v1/occurrence/search (open, no login)', 'fetched': fetch['finished'], 'filters': fetch['filters'], 'genus_keys': fetch['genera'],
                    'count_before_after_paging': {'before': fetch['count_before'], 'after': fetch['count_after'], 'records_fetched': fetch['records_fetched']}, 'requests': fetch['requests'], 'seconds': fetch['seconds'],
                    'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)', 'raw_files_sha256': raw, 'fetch_log': fil(DL / 'fetch_log.json'),
                    'datasets': {'count': rlog['datasets'], 'licences': rlog['dataset_licences'], 'all_have_a_doi': rlog['datasets_with_a_doi'] == rlog['datasets'], 'table': 'data/datasets.csv (title, DOI, licence, records)'},
                    'record_licences': lic,
                    'absences_left_out': 'the same search without the presence filter finds 341 more Commiphora records, all with status ABSENT (non-detections); Boswellia has none (checked 2026-11-18)',
                    'terms': 'NOT READ: gbif.org/terms/data-user and gbif.org/citation-guidelines returned HTTP 403 to the fetch tool on 2026-11-18. What is known is from the records themselves: each record and each dataset carries its licence (CC0 1.0, CC BY 4.0 or CC BY-NC 4.0) and each dataset a DOI. '
                             'The records come from the occurrence search, not a download with its own DOI, so the citation gives the date of the search.'},
        'somali_names': {'table': 'data/somali_names.csv (every Somali name found, what it names, where it is printed, how it was checked)', 'on_the_map': key['somali_words_on_the_map'],
                         'pages_fetched_and_checked_by_script': {n: {'url': v['url'], 'sha256': v['sha256'], 'quoted_names_found': v['quoted_names_found']} for n, v in snames['pages'].items()}, 'gbif_somali_names': snames['gbif_somali_names'], 'checked_at_utc': snames['checked_at_utc'],
                         'word_list_pdf': {'url': 'https://somalilandbiodiversity.org/file_download/inline/b6d6db04-a75c-4ffb-983f-89dd2e2e1478', 'kept_as': 'downloads/somali_names/somaliland_biodiversity_word_list.pdf', **fil(SN / 'somaliland_biodiversity_word_list.pdf'),
                                           'how_read': 'by eye, pages 2, 3 and 5 of 6 (no text layer); the Resins part lists Frankincense (Hanjibeyo/Hanjo), Myrrh (Malmal), Commiphora myrrha (Malmal, Molmol) and Resin of Didin - Commiphora myrrha (Didin habback); the title, author and date of the document were not shown on the pages read'},
                         'not_a_dictionary': 'none of these is a Somali-language dictionary; the spellings are as printed and are not standardised'},
        'natural_earth': {'publisher': 'Natural Earth 1:10m countries, land boundary lines, lakes and populated places (files from Day 12) and marine areas (file from Day 15), read by path', 'sha256': geo['inputs_sha256'],
                          'licence': 'public domain as its terms are generally known; not re-read in this session'}},
    'results': {'records': rlog['records'], 'places': rlog['places_in_all'], 'datasets': rlog['datasets'], 'by_genus': {g: {k: v[k] for k in ('records', 'places', 'only_genus_known', 'no_year', 'year_range')} for g, v in rlog['by_genus'].items()},
                'by_country': {g: v['by_country'] for g, v in rlog['by_genus'].items()}, 'by_kind_of_record': {g: v['by_basis'] for g, v in rlog['by_genus'].items()}, 'uncertainty': rlog['uncertainty'],
                'places_inside_the_frame': key['places_inside_the_frame'], 'places_on_natural_earth_land': key['places_on_natural_earth_land'], 'places_not_on_land': key['places_not_on_land'], 'places_with_a_blurred_record': key['places_with_a_blurred_record'],
                'most_records_at_one_place': geo['dots']['most_records_at_one_place'], 'projection': geo['projection'], 'frame_km': key['frame_km'], 'km_per_inch': key['km_per_inch'], 'names_drawn': key['names_drawn']},
    'validation': val,
    'method': 'see the docstrings of fetch_gbif.py, prepare_data.py, prepare_geometry.py and make_map.py',
    'checks': [
        'every record is of the genus asked for, has a unique key, coordinates inside the box, a presence status, a basis other than fossil and one of three licences (asserted in prepare_data.py); the counts equal GBIF\'s own counts before and after the paging (asserted in fetch_gbif.py)',
        'GBIF\'s server-side tallies by country, kind of record and year equal the tallies from the downloaded records, for both genera (exactly)',
        f"for every dataset and genus GBIF's count of that dataset's records for the same search equals the table's ({val['2_datasets']['queries']} queries, no mismatch); the counts add up to {rlog['records']:,}",
        f"{val['3_spot_check']['records_checked']} records drawn at random (seed 19) fetched one by one equal the table in genus, position, year, country, dataset and kind",
        f"the projected frame has the area of the box on the WGS84 ellipsoid ({val['4_frame']['area_of_the_box_on_the_ellipsoid_km2']:,} km2 against {val['4_frame']['area_of_the_projected_frame_km2']:,} km2)",
        'the hand-placed sea names lie inside their Natural Earth areas and Socotra inside the Yemen unit (asserted in prepare_geometry.py)',
        'make_map.py asserts that the titles fit the page, every name lies inside the frame and no two names overlap',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'every Somali name quoted from a web page was fetched again by script and found on that page (check_somali_names.py, data/somali_names_check.json): the ICRAF page ("Somali (didin)"), English Wikipedia Frankincense (foox), Boswellia frereana (yagcar, yagar, yigaar, yegaar, maydi, fooh, malmal), the Somali Wikipedia titles (Uunsi, Dheddin) and GBIF\'s Somali names for seven species; the three words on the map must be in data/somali_names.csv (asserted in make_map.py)',
        'the whole 300 dpi PNG was looked at; for v1 the 600 dpi PNG at full size in three crops (the Arabian coast and Socotra; Hargeisa and northern Somalia; the legend and sources); for v2 the 300 dpi legend and the 600 dpi legend with the Somali words at full size; the v2 Facebook JPEG was opened'],
    'interpretation_limits': [
        'a dot shows where someone collected or saw a tree, not where it grows: collectors went where they could go, so roads, towns and survey plots shape the pattern, and a blank is a place nobody recorded (or recorded and did not share)',
        f"{rlog['uncertainty']['not_stated']:,} of {rlog['records']:,} records state no coordinate uncertainty; {rlog['uncertainty']['blurred_25_to_50_km']} are blurred by 25 to 50 km on purpose (iNaturalist: {why['threatened taxon']} to protect a threatened taxon, {why['observer request']} at the observer's request, plus {why['no reason given']} other); blurred places are not corrected, and {key['places_not_on_land']['of_which_with_a_blurred_record']} of the {sum(v for k, v in key['places_not_on_land'].items() if k != 'of_which_with_a_blurred_record')} places that fall off Natural Earth's land have a blurred record",
        'Commiphora is a large genus; only some of its species give myrrh (general knowledge, not looked up in this session); the map does not separate them',
        f"{B['only_genus_known'] + Cm['only_genus_known']} records are identified only to the genus; identifications were not checked",
        'duplicate herbarium sheets and many trees of one survey plot share a position (the largest place holds 91 records, a plot in northern Tanzania); the map draws places, the legend counts records and places',
        f'{sum(living.values())} records have the kind "living specimen": {n_plot} are trees of one survey-plot dataset in northern Tanzania, {n_garden} come from a botanic garden\'s living collection and {n_bio} from a collecting-mission database; they were kept',
        f"{B['no_year'] + Cm['no_year']} records have no year; the years run from {rlog['by_genus']['Commiphora']['year_range'][0]} to {rlog['by_genus']['Commiphora']['year_range'][1]} and are not shown on the map",
        f"GBIF flags COORDINATE_ROUNDED on {rounded['Boswellia']} Boswellia and {rounded['Commiphora']} Commiphora records: many positions are rounded, and position accuracy varies from record to record",
        f"{lic['CC BY-NC 4.0']:,} records are under CC BY-NC 4.0 and were kept because this is a personal, non-commercial post; that is a choice made here, and GBIF's terms were not read; the licence of every record is in data/records.csv, and every dataset is credited in data/datasets.csv",
        'equal-area projection: shapes are bent a little away from the centre; the 500 km scale bar is true at the centre only; one record lies exactly on the southern edge of the frame (latitude -5) and is drawn on the edge'],
    'not_checked': ['whether a Somali speaker finds foox, malmal and didin right: the words are the best supported by the sources found, not confirmed by a speaker or a Somali-language dictionary (the Zorc and Osman dictionary was not seen)', 'the word-list PDF\'s title, author and date; its entries were read by eye', 'which of foox, Hanjo/Hanjibeyo and Uunsi is the usual word for frankincense today; Wikipedia gives foox and fooh, the word list Hanjibeyo/Hanjo, Somali Wikipedia titles its article Uunsi', 'malmal: the word list uses it for myrrh and for Commiphora myrrha; English Wikipedia uses it for a paste of Boswellia frereana frankincense', 'didin and Dheddin are probably two spellings of one word (not stated by a source)', 'GBIF terms and citation rules (not read, HTTP 403)', 'whether the species names of the records are right (taxonomy and identification were not reviewed)', 'a comparison with published range maps or IUCN maps', 'the datasets\' own metadata beyond title, licence and DOI', 'which species give frankincense or myrrh (general knowledge, not looked up in this session)',
                    'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_gbif.py', 'prepare_data.py', 'prepare_geometry.py', 'validate_records.py', 'check_somali_names.py', 'prepare_somali_names.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day19_LinkedIn.txt': sha(ROOT / 'Post_Day19_LinkedIn.txt'), 'Post_Day19_LinkedIn_v3_story_long.txt': sha(ROOT / 'Post_Day19_LinkedIn_v3_story_long.txt'), 'Post_Day19_LinkedIn_v2_plain.txt': sha(ROOT / 'Post_Day19_LinkedIn_v2_plain.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'v1_snapshot': {str(p.relative_to(V1)): sha(p) for p in sorted(V1.rglob('*')) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('incense_trees_linkedin maps', 'incense_trees_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
