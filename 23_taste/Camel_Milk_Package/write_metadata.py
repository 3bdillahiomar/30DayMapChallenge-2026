"""#30DayMapChallenge 2026 | Day 23: Taste | Where the world's camel milk comes from: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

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
log, val, key = read(DATA / 'camel_milk_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Camel_Milk_Key_numbers.json')
assert val['passed'] and val['checks_done'] == 4 and key['countries'] == log['countries'] == 29
rows = list(csv.DictReader(open(OUT / 'Camel_Milk_by_Country_2024.csv', newline='', encoding='utf-8')))
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
fz = DL / 'faostat' / 'production_crops_livestock'; fc = DL / 'faostat' / 'extracted_production'
hdr = {l.split(':', 1)[0].strip().lower(): l.split(':', 1)[1].strip() for l in (fz / 'headers.txt').read_text(encoding='utf-8').splitlines() if ':' in l}
req = (fz / 'request.txt').read_text(encoding='utf-8').splitlines()
raw = {f'{p.parent.name}/{p.name}': sha(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.suffix in ('.zip', '.csv', '.geojson')}
v1, v2, v3, v4 = val['1_projection'], val['2_aggregates'], val['3_circles_inside_country'], val['4_headline']
agg_text = ', '.join('%s %s' % (name, format(row['fao_row_t'], ',.0f')) for name, row in v2['rows'].items())
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 23: Senses: Taste ("Food, drink or something else which you can taste."), theme text read on 30daymapchallenge.com 2026-11-18',
    'title': "Where the world's camel milk comes from",
    'version': 'v1',
    'what_it_is': f"The raw camel milk produced by each of the {log['countries']} countries that FAOSTAT lists for 2024 ({log['world_t']:,.0f} tonnes in all), as one circle per country (area = tonnes) on Natural Earth land. Kenya ({float(rows[0]['tonnes_2024']):,.0f} t) and Somalia ({float(rows[1]['tonnes_2024']):,.0f} t) "
                   f"made {log['two_largest_share_pct']} per cent of the total; FAO flags both as I (value imputed by a receiving agency). Only {log['flags']['A']} countries have an official figure (flag A), {log['official_share_pct']} per cent of the total. A solid circle is an official figure, a hollow one a value flagged E (estimated) or I (imputed). "
                   "Under the map: the shares of the five largest producers, and the share of the total that is official. A circle marks a country, not the place of production. Nothing is estimated by this package; every number is FAO's.",
    'sources': {
        'faostat': {'dataset': 'FAOSTAT, Crops and livestock products (bulk file, normalized)', 'url': req[0], 'requested_at_utc': req[1], 'file': 'downloads/faostat/production_crops_livestock/Production_Crops_Livestock_E_All_Data_(Normalized).zip', 'bytes': (fz / 'Production_Crops_Livestock_E_All_Data_(Normalized).zip').stat().st_size,
                    'last_modified_header': hdr.get('last-modified'), 'files_inside_dated': '2025-12-23', 'item': 'Raw milk of camel, item code 1130 (CPC 02293)', 'elements': '5510 Production (tonnes), 5318 Milk Animals (head)', 'year': 2024,
                    'flags': log['faostat_flags'], 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)', 'how_fetched': 'downloaded with curl on 2026-11-18 (request.txt, headers.txt); fetch_faostat.py makes the same request and was run only on its already-fetched path, to verify the file',
                    'licence_and_credit': 'FAO database terms of use (https://www.fao.org/contact-us/terms/db-terms-of-use/en/), read 2026-11-18: datasets are licensed CC BY 4.0 with additional terms; attribution in the format "FAO. [year of last update]. [Name of database: Name of dataset]. [Accessed on DD Month YYYY]. [URL] Licence: CC-BY-4.0."; no representation that FAO has participated in, sponsored or endorsed the use; datasets are not to be used in conjunction with the promotion of a commercial enterprise. '
                                          'The image carries "FAO. 2025. FAOSTAT: Crops and livestock products ... Accessed on 18 November 2026. fao.org/faostat. Licence: CC-BY-4.0. FAO has not endorsed this map." The year 2025 is that of the file (made 2025-12-23, last modified 2025-12-31); the dataset page was not opened to check its "last update" year.',
                    'api': 'FAO\'s live data service (faostatservices.fao.org/api/v1) answers HTTP 401 without an authorisation header, so it was not used as a second source'},
        'natural_earth': {'land': 'ne_50m_land.geojson (GitHub mirror, fetched 2026-11-07 for Day 7)', 'countries': 'ne_10m_admin_0_countries 5.1.1 (naciscdn.org, fetched 2026-11-12 for Day 12)', 'boundary_lines': 'ne_10m_admin_0_boundary_lines_land 5.1.0 (same)', 'copied_here_with_sha256_asserted': True,
                          'licence_and_credit': 'Natural Earth terms of use (https://www.naturalearthdata.com/about/terms-of-use/), read 2026-11-18: public domain; crediting unnecessary; suggested citation "Made with Natural Earth." The image carries it.'},
        'raw_files_sha256': raw,
        'theme_text': 'https://30daymapchallenge.com/ (2026 themes table), read 2026-11-18'},
    'results': {k: log[k] for k in ('countries', 'world_t', 'world_flag', 'sum_of_countries_t', 'flags', 'official_countries', 'official_t', 'official_share_pct', 'two_largest', 'two_largest_t', 'two_largest_share_pct', 'two_largest_flags', 'not_drawn', 'positions_by_label_point', 'projection', 'boundary_line_classes', 'somalia_somaliland_lines_not_drawn')}
               | {'countries_table': rows, 'drawn': key['drawn'], 'labelled': key['labelled'], 'smaller_circles': key['smaller_circles'], 'metres_per_inch': key['metres_per_inch'], 'tonnes_per_square_inch': key['tonnes_per_square_inch']},
    'validation': val,
    'method': 'see the docstrings of fetch_faostat.py, prepare_data.py, validate_camel.py and make_map.py',
    'checks': [
        'the SHA-256 of the FAO zip, of the unpacked CSV and of the three Natural Earth files are asserted in prepare_data.py; the 29 country rows add up to FAO\'s own "World" row (4,187,669.19 t), asserted; "China" (351, the sum of four areas) is left out for "China, mainland" (41); aggregates (codes of 5000 and above) are left out',
        'each FAO country is joined to Natural Earth by its UN M49 number, one polygon each (asserted); no names are matched',
        f"PROJ's own laea (gdaltransform, same sphere and centre) equals the numpy projection at {v1['points']:,} places within {v1['max_difference_m']} m (test: below 1 m)",
        f"FAO's regional rows (Eastern Africa, Southern Asia, Africa, Asia, Europe, World) equal the sums of the country rows that Natural Earth places in those regions, to the hundredth of a tonne: {agg_text}; this tests the join and the choice of rows, not FAO's own numbers",
        f"all {v3['drawn']} circle centres lie inside a polygon of their own country; the shares in the log are recomputed from the CSV ({v4['two_largest_share_pct']} and {v4['official_share_pct']} per cent)",
        'make_map.py asserts that the titles fit the page, that every label of a country fits inside its circle or finds a free place outside, that no two labels overlap, that every label in a bar fits its segment, and that the sources band fits',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, four files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at in several versions; two crops of the 600 dpi PNG (the Horn of Africa; the size key) were looked at on an earlier render that differs from the final one in the width of the key box and the wording of two labels; the final Facebook JPEG was opened',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        'the figures are FAO\'s, and for most countries not official ones: of the 29 values for 2024, 6 are flag A (official), 6 flag E (estimated) and 17 flag I (imputed by a receiving agency); Kenya and Somalia, the two largest, are both I. How FAO made the imputed values was not examined, and the map cannot say how much camel milk is really produced',
        'FAO\'s flag text for I is "Value imputed by a receiving agency"; which agency is not stated in the files, so the image says "imputed" and does not name who imputed',
        'a circle marks a country, not the place of production; it sits at the centroid of the largest polygon of the country, or at Natural Earth\'s label point where the centroid lies outside (Somalia)',
        'FAO reports Somalia as one country (M49 706), so Somalia is drawn from Natural Earth polygons SOM and SOL together and the boundary line between them is not drawn; no name for either is on the image',
        'all Natural Earth land boundary lines are drawn alike (thin, solid), whatever their class (international, disputed, indefinite, line of control, and others)',
        'the table holds the 29 countries FAO lists for 2024; a country that is absent has no FAO value for 2024, which is not the same as no production (not examined); the Russian Federation (28 t) is outside the frame and not drawn',
        'the series from 1961 is not shown: it has breaks (Kenya\'s figures jump by several times in 1970, 2007, 2008 and 2019; Pakistan\'s begin in the 1990s) that come from FAO\'s sources and imputation, not from production',
        'raw milk of camels in tonnes; no conversion to litres, no per-person or per-camel figure, no consumption figure'],
    'not_checked': ['a second source of the FAO numbers (FAO\'s live service needs authorisation)', 'how FAO imputes the values for Kenya and Somalia', 'the "year of last update" shown on FAO\'s dataset page', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_faostat.py', 'prepare_data.py', 'validate_camel.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day23_LinkedIn.txt': sha(ROOT / 'Post_Day23_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('camel_milk_linkedin maps', 'camel_milk_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
