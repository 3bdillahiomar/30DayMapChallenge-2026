"""#30DayMapChallenge 2026 | Day 23: Taste | How salty the sea is around the Horn of Africa and Arabia: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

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
slog, val, key = read(DATA / 'salinity_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Sea_Salt_Key_numbers.json')
assert val['passed'] and val['checks_done'] == 5 and key['world_mean_analysed'] == slog['world_mean_analysed']
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
requests = {}
for d in sorted((DL / 'woa23').iterdir()):
    r = (d / 'request.txt').read_text(encoding='utf-8').splitlines(); requests[d.name] = {'url': r[0], 'requested_at_utc': r[1], 'file': f'downloads/woa23/{d.name}/{d.name}.tif', 'bytes': (d / f'{d.name}.tif').stat().st_size}
raw = {f'{p.parent.name}/{p.name}': sha(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.suffix in ('.tif', '.zip', '.geojson')}
by, bd, fs = slog['by_sea'], slog['by_salinity_band'], slog['frame_stats']
v1, v2, v3, v4, v5 = (val[k] for k in ('1_dap_squares', '2_world_mean', '3_projection', '4_seas', '5_statistics'))
sea_table = {n: {k: by[n][k] for k in ('squares', 'share_without_a_measurement_pct', 'share_with_3_or_more_pct', 'median_observations', 'observations_total', 'mean_analysed', 'min_analysed', 'max_analysed', 'mean_of_measured_squares')} for n in by}
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 23: Senses: Taste ("Food, drink or something else which you can taste."), theme text read on 30daymapchallenge.com 2026-11-18. Replaces the first Day 23 build (Camel_Milk_Package, dropped by the user: "no need this camel taste"); its files were not deleted',
    'title': 'How salty the sea is around the Horn of Africa and Arabia',
    'version': 'v1',
    'what_it_is': f"The surface salinity of the Red Sea, the Gulf of Aden, the Arabian Sea and the Persian Gulf, as NOAA's World Ocean Atlas 2023 gives it for 1991 to 2020: one square of 0.25 degrees (about 25 km) for each square of sea, coloured by the atlas's analysed mean (s_an). Squares with no measurement of their own in the atlas "
                   f"(s_dd = 0) are hatched. Of the {bd['at_or_above']['squares']} squares of the frame at salinity {bd['threshold']:.0f} or above, {bd['at_or_above']['share_without_a_measurement_pct']} per cent have no measurement ({bd['at_or_above']['observations_total']} observations between them); of the other {bd['below']['squares']:,} squares, {bd['below']['share_without_a_measurement_pct']} per cent. "
                   f"Red Sea: mean {by['Red Sea']['mean_analysed']}, {100 - by['Red Sea']['share_without_a_measurement_pct']:.1f} per cent of squares measured; Persian Gulf {by['Persian Gulf']['mean_analysed']}, {100 - by['Persian Gulf']['share_without_a_measurement_pct']:.1f} per cent; Gulf of Aden {by['Gulf of Aden']['mean_analysed']}, {100 - by['Gulf of Aden']['share_without_a_measurement_pct']:.1f} per cent; world average {slog['world_mean_analysed']}. "
                   "Nothing is estimated by this package; the hatched values are NOAA's analysis, not measurements, and the map says so.",
    'sources': {
        'world_ocean_atlas_2023': {'service': 'NOAA NCEI THREDDS data server, https://www.ncei.noaa.gov/thredds-ocean/ (open, no login): WCS GetCoverage as GeoTIFF of floats, vertical=0 (surface)', 'files': 'woa23/DATA/salinity/netcdf/decav91C0/0.25/woa23_decav91C0_s00_04.nc (950 MB; only a box was asked for) and .../1.00/woa23_decav91C0_s00_01.nc',
                                   'title_in_the_file': 'World Ocean Atlas 2023 : sea_water_practical_salinity Annual 1991-2020 0.25 degree', 'summary_in_the_file': 'Climatological mean salinity for the global ocean from in situ profile data',
                                   'reference_in_the_file': 'Reagan, J.R., D. Seidov, Z. Wang, D. Dukhovskoy, T.P. Boyer, R.A. Locarnini, O.K. Baranova, A.V. Mishonov, H.E. Garcia, C. Bouchard, S.L. Cross, and C.R. Paver (2023). World Ocean Atlas 2023, Volume 2: Salinity. A. Mishonov Technical Editor, NOAA Atlas NESDIS 90, https://doi.org/10.25923/70qt-9574.',
                                   'licence_in_the_file': 'These data are openly available to the public. Please acknowledge the use of these data with the text given in the acknowledgment attribute. (The file has no acknowledgment attribute; the image carries the reference above.)',
                                   'variables': {'s_an': 'objectively analysed mean (NOAA\'s analysis of the measurements: a value for every square of sea)', 's_mn': 'average of the unflagged measurements in the square, only for squares that contain at least one', 's_dd': 'number of observations in the square'},
                                   'units': 'practical salinity (a unitless number); close to, not exactly, grams of salt per kilogram of seawater (the exact relation was not checked)', 'requests': requests, 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)',
                                   'quirk': 'the GeoTIFF writer of the server replaces missing values by a value that it also writes as the NoData tag (s_an 32.243813, s_mn 31.099998); s_dd is -32767 on land while its tag says -32768; handled and asserted in prepare_data.py'},
        'natural_earth': {'land': 'ne_50m_land.geojson (GitHub mirror, fetched 2026-11-07 for Day 7)', 'marine_polygons': 'ne_10m_geography_marine_polys (naciscdn.org, fetched 2026-11-15 for Day 15)', 'populated_places': 'ne_10m_populated_places_simple 5.1.2 (naciscdn.org, fetched 2026-11-12 for Day 12)', 'copied_here_with_sha256_asserted': True,
                          'licence_and_credit': 'Natural Earth terms of use (https://www.naturalearthdata.com/about/terms-of-use/), read 2026-11-18: public domain; crediting unnecessary; suggested citation "Made with Natural Earth." The image carries it.'},
        'raw_files_sha256': raw,
        'theme_text': 'https://30daymapchallenge.com/ (2026 themes table), read 2026-11-18'},
    'results': {'frame_lon_lat': slog['frame_lon_lat'], 'sea_squares_in_the_download': slog['sea_squares_in_the_download'], 'frame_stats': fs, 'by_salinity_band': bd, 'by_sea': sea_table, 'world_mean_analysed': slog['world_mean_analysed'], 'world_sea_squares_1deg': slog['world_sea_squares_1deg'],
                'squares_in_none_of_the_named_seas_in_the_frame': slog['squares_in_none_of_the_named_seas_in_the_frame'], 'sea_priority': slog['priority'], 'places': slog['places'], 'projection': slog['projection'], 'km_per_inch': key['km_per_inch'], 'squares_drawn': key['squares_drawn'], 'squares_hatched': key['squares_hatched']},
    'validation': val,
    'method': 'see the docstrings of fetch_woa.py, prepare_data.py, validate_salinity.py and make_map.py',
    'checks': [
        'the SHA-256 of the four GeoTIFFs and the three Natural Earth files are asserted in prepare_data.py; the missing-value encodings are asserted: the tag value of s_an is held by exactly the land squares, that of s_mn by exactly the land squares and the sea squares without a measurement, and no sea square holds it by chance',
        f"{v1['sea_squares']} sea squares and {v1['land_squares']} land squares drawn at random (seed {v1['seed']}) were read again through NOAA's OPeNDAP service (the same file read in another way, with its own latitude and longitude): s_an, s_mn, s_dd and the coordinates equal the table's (largest difference {v1['max_difference']}); land squares are fill. This is not a second dataset",
        f"the world average {slog['world_mean_analysed']} was computed again from the whole 1 degree surface slice read through OPeNDAP: {v2['mean_by_opendap']} over the same {v2['sea_squares']:,} sea squares",
        f"PROJ's own laea (gdaltransform, same sphere and centre) equals the numpy projection at {v3['points']:,} places within {v3['max_difference_m']} m (test: below 1 m)",
        f"the squares of each named sea found again with ray casting instead of matplotlib's point-in-polygon are the same ({v4['squares_named_differently']} differences in {v4['squares_compared']:,} squares); the shares, means and observation counts in the log, and the shares among squares at or above and below salinity {bd['threshold']:.0f}, are recomputed from data/cells.csv and equal",
        'make_map.py asserts that the frame corners lie inside the downloaded box, that the titles fit the page, that every text lies inside the page margins, that every label lies inside the frame and no two labels overlap, and that the sources band fits',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, four files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at in several versions and in crops (the Red Sea and Persian Gulf, the Gulf of Aden, the labels); two crops of the 600 dpi PNG (the Red Sea and Persian Gulf; the key and sources) were looked at on an earlier render that differs from the final one in the ends of the label leader lines and the subtitle wording; the final Facebook JPEG was opened',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        f"the colours are the atlas's analysed mean: where a square has no measurement of its own (hatched; {key['squares_hatched']:,} of the {key['squares_drawn']:,} squares drawn) the value is NOAA's estimate from measurements nearby, not a measurement",
        '"no measurement" means no unflagged observation in the atlas for that square at the surface level in 1991 to 2020 (s_dd = 0). It does not mean that nobody has ever measured the water there; why the Red Sea and the Persian Gulf have so few observations in the atlas (fewer profiles, quality control, or both) was not examined',
        'the annual climatology averages 30 years and all seasons: no season, no trend, no single year',
        'squares are 0.25 degrees (about 24 to 28 km); averages per sea are weighted by the cosine of the latitude of the square centres, and use the squares whose centres lie in Natural Earth\'s generalised sea polygons (Gulf of Aden, Gulf of Oman, Persian Gulf, Red Sea, Arabian Sea, in that priority); squares in none of them are in no average',
        'the world average is the area-weighted mean of the 1 degree analysed field over all its sea squares, marginal seas and analysed squares included',
        'squares next to the coast have no value in the atlas and show as a thin strip of the frame colour; the coast is Natural Earth 1:50m',
        'Hargeisa, Berbera and Mogadishu are Natural Earth points drawn for orientation; no salinity is attached to them on the image; Natural Earth lists Hargeisa and Berbera with the code SOL, which is not used or shown; no borders and no country names are drawn'],
    'not_checked': ['why the Red Sea and the Persian Gulf have so few observations in the atlas', 'the same salinity from another dataset (satellite salinity, Argo floats)', 'the exact relation of practical salinity to grams of salt per kilogram', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_woa.py', 'prepare_data.py', 'validate_salinity.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day23_Sea_Salt_LinkedIn.txt': sha(ROOT / 'Post_Day23_Sea_Salt_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('sea_salt_linkedin maps', 'sea_salt_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
