"""#30DayMapChallenge 2026 | Day 25: Is this a map? | A strip of ships: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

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
L, V, K = read(DATA / 'strip_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Ship_Strip_Key_numbers.json')
assert V['passed'] and V['checks_done'] == 7
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
v = {k: V[k] for k in ('1_again', '2_server', '3_definition', '4_description', '5_calendar', '6_point', '7_statistics')}
S, BY = L['series'], L['by_year']
req = lambda d: (DL / d / 'request.txt').read_text(encoding='utf-8').splitlines()
meta = {
    'built_on': '2026-11-19',
    'challenge': '#30DayMapChallenge 2026, Day 25: Is this a map?',
    'title': 'A map of one place, drawn in time',
    'version': 'v1 (one of three Day 25 candidates: the others are ../Sky_Above_Hargeisa_Package/ and ../Wikipedia_Dots_Package/)',
    'what_it_is': f"A calendar with a year in each row and a day in each column: the colour of a square is the number of cargo ships and tankers that crossed the Bab el-Mandeb Strait that day (IMF PortWatch, estimated from ship-tracking signals), {S['first_date']} to {S['last_date']} ({S['rows']:,} days). "
                  f"The mean was {BY['2023']['mean']:.1f} a day in 2023 and {BY['2024']['mean']:.1f}, {BY['2025']['mean']:.1f} and {BY['2026']['mean']:.1f} in 2024, 2025 and 2026 (to {S['last_date']}); a small map locates PortWatch's point for the strait.",
    'sources': {
        'portwatch_daily_chokepoints': {'url': req('portwatch_daily_chokepoints')[0], 'requested_at_utc': req('portwatch_daily_chokepoints')[1], 'file': fil(DL / 'portwatch_daily_chokepoints' / 'rows.json')},
        'portwatch_chokepoint_point': {'url': req('portwatch_chokepoint_point')[0], 'requested_at_utc': req('portwatch_chokepoint_point')[1], 'file': fil(DL / 'portwatch_chokepoint_point' / 'row.json')},
        'portwatch_dataset_description': {'url': req('portwatch_dataset_description')[0], 'requested_at_utc': req('portwatch_dataset_description')[1], 'file': fil(DL / 'portwatch_dataset_description' / 'metadata.xml')},
        'natural_earth': {'file': 'downloads/natural_earth/countries/ne_10m_admin_0_countries.zip', 'sha256': sha(DL / 'natural_earth' / 'countries' / 'ne_10m_admin_0_countries.zip'), 'note': 'Natural Earth 1:10m admin_0 countries, public domain ("Made with Natural Earth."), a copy of the file that Days 12 and 24 used'},
        'portwatch_documentation_read_by_a_subagent': "A subagent read PortWatch's pages on 2026-11-19 (the pages need a browser, so it read the ArcGIS items behind them): the dataset description (the file above), the FAQ (portwatch.imf.org/pages/faqs, edited 2026-10-21), the data and methodology page (portwatch.imf.org/pages/data-and-methodology) and the chokepoints database. "
                                                    "It reports: the counts are built from AIS data of the United Nations Global Platform (the description names Spire, the FAQ Kpler); a transit is a ship crossing the chokepoint boundary, a ship is not counted again within 48 hours; five types are counted (container, dry bulk, general cargo, ro-ro, tanker), n_total is their sum; "
                                                    "data revisions may occur and the latest series is recommended; the source had blackouts on 12 May 2022, 14 February 2023 and 9 January 2024; the chokepoint series was revised in August 2026 after checks for AIS spoofing and incomplete transits; the data are updated weekly (Tuesdays); the citation is \"Sources: Kpler; UN Global Platform; IMF PortWatch (portwatch.imf.org)\". "
                                                    "No polygon or gate of the Bab el-Mandeb chokepoint is published, only a point. These were not read by me, only by the subagent.",
        'terms': "The IMF terms page that the dataset description links to (imf.org/external/terms.htm) was not readable by the fetch tool and was not read. The subagent read IMF's general copyright page, which allows downloading and using data with attribution (changes to be stated) and does not allow bulk automated download without permission; "
                 "PortWatch's FAQ points commercial redistribution questions to copyright@imf.org. This package made five requests in all (the whole series in one) and is a personal, non-commercial post that cites PortWatch as it asks."},
    'results': {k: L[k] for k in ('series', 'by_year', 'by_month', 'blackout_days_named_by_portwatch', 'point', 'locator', 'grid')},
    'validation': V,
    'method': 'see the docstrings of fetch_portwatch.py, prepare_strip.py, validate_strip.py and make_map.py',
    'checks': [
        f"the whole series asked for again from the service: {v['1_again']['rows_in_the_file']:,} rows in the file, {v['1_again']['rows_now']:,} now, {v['1_again']['number_of_days_with_other_counts']} days with other counts",
        f"the service's own statistics (count, mean, least, most for each of {v['2_server']['years']} years) equal the numbers computed here (largest difference {v['2_server']['largest_difference_in_mean_count_min_max']:g})",
        f"the service finds {v['3_definition']['rows_where_n_total_differs_from_the_sum']} rows where n_total differs from the sum of the five types; its first and last dates ({v['3_definition']['first_date_on_the_service']}, {v['3_definition']['last_date_on_the_service']}) and its {v['3_definition']['rows_on_the_service']:,} rows are the days from the first to the last",
        'the description says what the README quotes: a transit is a ship crossing the chokepoint boundary, 48 hours before the same ship is counted again, n_total is the sum of the five types (in the file on disk and on the service now)',
        f"{v['5_calendar']['days_checked']} random days found in the calendar again with another method of finding the column: {v['5_calendar']['days_that_differ']} differ; {v['5_calendar']['empty_squares']} empty squares, as expected",
        'the point of the strait asked for again: the same; it lies in the sea (ray casting in Natural Earth, with two sea and three land points as controls) and inside the small map',
        f"the yearly and monthly means computed again with SQLite equal the log's; the three blackout days that PortWatch names have the values {', '.join(str(x) for x in v['7_statistics']['blackout_days'].values())} (no obvious dip)",
        'make_map.py asserts that the title, texts and sources fit the page, that the calendar and the small map do not touch, and that nothing on the page names a country, a sea or a place',
        'two runs of prepare_strip.py gave identical files, and two runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG and the final Facebook JPEG were looked at',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        'the counts are estimates from ship-tracking (AIS) signals: a ship that switches its signal off, or sails where the source does not hear it, is not counted; a ship that crosses twice within 48 hours is counted once',
        'only five kinds of ship are counted (container, dry bulk, general cargo, ro-ro and tanker): "cargo ships and tankers" is the exact phrase; passenger ships, fishing boats and warships are not in the counts',
        'PortWatch publishes the chokepoint as a point only; the strait is where PortWatch puts it, and the small map marks that point, not a gate',
        'the series is revised from time to time (August 2026, after checks for AIS spoofing and incomplete transits, and a backfill in October 2024); the numbers are those of 2026-11-19 and may be different later',
        'the step down in December 2023 and January 2024 is in the data; the map does not say why, and neither does this package',
        'a column is the day of the year in a leap year\'s calendar: 29 February is column 60 and is empty in years that are not leap years, so from March a day is one column to the right of its place in a plain calendar in those years',
        'equirectangular projection of the small map, true scale at 15 N; the 500 km bar is true on that parallel'],
    'not_checked': ["PortWatch's terms of use (the page was not readable) and the subagent's reading of PortWatch's pages", 'whether the counts match any other count of ships (for example the Suez Canal Authority, which was not looked at)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_portwatch.py', 'prepare_strip.py', 'validate_strip.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day25_Ship_Strip_LinkedIn.txt': sha(ROOT / 'Post_Day25_Ship_Strip_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('ship_strip_linkedin maps', 'ship_strip_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
stem = 'Ship_Strip_Day25_IsThisAMap_v1'
for k, d in ((f'{stem}_600dpi.png', 'ship_strip_linkedin maps'), (f'{stem}_facebook.jpg', 'ship_strip_facebook maps')):
    assert meta['posting_copies'][f'{d}/{k}']['sha256'] == meta['outputs'][k]['sha256'], k
assert meta['posting_copies']['ship_strip_linkedin maps/Post_Day25_Ship_Strip_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day25_Ship_Strip_LinkedIn.txt'] and len(meta['posting_copies']) == 3
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
