"""#30DayMapChallenge 2026 | Day 25: Is this a map? | The sky above Hargeisa: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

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
L, V, K = read(DATA / 'sky_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Sky_Above_Hargeisa_Key_numbers.json')
assert V['passed'] and V['checks_done'] >= 9 and K['stars_above_horizon'] == L['stars_above_horizon'] == 2453
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
proj = (subprocess.run([shutil.which('invgeod', path=PATH)], capture_output=True, text=True).stderr.splitlines() or [''])[0].strip()
requests = {}
for d in sorted(p for p in DL.iterdir() if p.is_dir() and (p / 'request.txt').exists()):
    r = (d / 'request.txt').read_text(encoding='utf-8').splitlines(); f = [x for x in d.iterdir() if x.name not in ('request.txt', 'headers.txt', 'source.txt')][0]
    requests[d.name] = {'url': r[0], 'requested_at_utc': r[1] if len(r) > 1 else None, 'file': f'downloads/{d.name}/{f.name}', 'bytes': f.stat().st_size}
raw = {f'{p.parent.name}/{p.name}': sha(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.name not in ('request.txt', 'headers.txt', 'source.txt')}
v = {k: V[k] for k in ('1_files', '2_textbook', '3_independent', '4_projection', '5_hyg', '6_boundaries', '7_culmination', '8_sun', '9_geometry', '10_vizier')}
bright = ', '.join(f"{b['name']} {b['altitude_deg']:.0f}° up in the {('N NE E SE S SW W NW'.split())[int(((b['azimuth_deg'] + 22.5) % 360) // 45)]}" for b in L['brightest_above_horizon'][:9] if b['name'])
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 25: Is this a map? ("Stretch the limits of maps and blend your map with an artwork or some creative data visualization. When does something become a map and when does it stop being one?"), theme text read on 30daymapchallenge.com 2026-11-18 (by a web-fetch subagent)',
    'title': 'The sky above Hargeisa',
    'version': 'v1',
    'what_it_is': f"A chart of the {L['stars_above_horizon']:,} stars brighter than magnitude 6 (of {L['stars_in_file']:,} in the file) that are above the horizon of Hargeisa (Natural Earth's point, {L['place']['lat']:.4f} N, {L['place']['lon']:.4f} E) on {L['moment_local']} = {L['moment_utc']}, with the constellation lines, boundaries and names, the celestial equator and the ecliptic. "
                   f"Azimuthal equidistant on the zenith (distance from the centre = angle from straight up, edge = geometric horizon), north up, east left. Brightest above the horizon: {bright}. The zenith is at right ascension {L['lst_hours']:.3f} h, declination {L['place']['lat']:.2f} degrees. Nothing is estimated: positions are computed, magnitudes are the catalogue's.",
    'why_a_map': 'the theme asks when something stops being a map; this has a north, a scale (altitude rings), a coordinate grid, a legend and named regions with boundaries, but nothing on it is on the ground',
    'sources': {
        'requests': requests,
        'raw_files_sha256': raw,
        'pinned_commits': {'ofrohn/d3-celestial': '7e720a3de062059d4c5400a379146a601d9010e0 (2022-07-05, BSD 3-clause)', 'astronexus/HYG-Database': 'c7f7f883fe678cc7680169a50ccd7dcc49b060ce (2025-02-14, CC BY-SA 4.0; used only to check the stars, not drawn)'},
        'primary_sources_named_by_the_repository': 'stars: XHIP, An Extended Hipparcos Compilation, Anderson & Francis 2012 (VizieR V/137D); boundaries: Catalogue of Constellation Boundary Data, Davenhall & Leggett 1989 (VizieR VI/49); constellation names and lines: IAU constellation page, name positions and some line changes by the repository author; star names: Kostjuk cross-index (IV/27A), Smith 1996 (IV/22) and others',
        'vizier': 'the CDS VizieR service (Strasbourg and the Harvard mirror) answered on 2026-11-18 with "Page unavailable" and "The database is not currently reachable", so the primary catalogues could not be read; check 10 (a re-read of 40 stars from VizieR I/239) is therefore NOT done',
        'terms_read_2026-11-18': {'d3_celestial': 'LICENSE (BSD 3-clause, Copyright 2015 Olaf Frohn): redistribution of source or binary must keep the copyright notice and the disclaimer; a copy of the licence is kept next to the data in downloads/d3_celestial_licence/; the data files are not redistributed outside this package',
                                  'hyg': 'LICENSE: CC BY-SA 4.0; the database was used only to check the d3-celestial stars and is not in the image; it is kept in downloads/ locally and not redistributed',
                                  'natural_earth': 'public domain (terms read on 2026-11-18 for Day 24); only the position of Hargeisa is used'},
        'terms_not_read': 'ESA Hipparcos acknowledgement wording, the CDS/VizieR acknowledgement text (the service was down), the terms of the XHIP and Davenhall & Leggett data; the image cites Hipparcos (ESA 1997), XHIP (Anderson & Francis 2012) and Davenhall & Leggett (1989) in the usual way',
        'theme_text': 'https://30daymapchallenge.com/ (2026 themes table), read 2026-11-18'},
    'results': {k: L[k] for k in ('place', 'moment_utc', 'moment_local', 'jd_utc', 'jd_tt', 'gmst_deg', 'lst_deg', 'lst_hours', 'precession_zeta_z_theta_deg', 'obliquity_deg', 'stars_in_file', 'stars_above_horizon', 'stars_below_horizon', 'stars_above_horizon_by_magnitude', 'brightest_above_horizon', 'zenith', 'lines', 'bounds', 'constellation_labels_above_horizon')}
               | {'labels_on_the_chart': K['labels'], 'sun_altitude_at_the_moment_deg': V['8_sun']['sun_altitude_at_the_moment_deg'], 'sun_altitude_three_hours_earlier_deg': V['8_sun']['sun_altitude_three_hours_earlier_deg']},
    'validation': V,
    'method': 'see the docstrings of fetch_sky_data.py, prepare_sky.py, validate_sky.py and make_map.py',
    'checks': [
        f"the SHA-256 of {v['1_files']['files_checked']} downloaded files is the pinned one; 5,044 stars, 89 constellation records for 88 constellations, 89 boundary polygons, J2000 stated in the readme",
        f"the formulas of prepare_sky.py reproduce four worked examples of Meeus, Astronomical Algorithms (7.a, 12.b, 13.b, 21.b; example values written from memory, the book was not open); the largest difference is {max(abs(x) for x in v['2_textbook']['differences_from_the_published_values'].values()):.1e} degree",
        f"all 5,044 stars placed again with other models (Julian day from Python's calendar, IAU 2006 sidereal time, IAU 2006 Fukushima-Williams precession, a rotation-matrix horizon transform): the same {v['3_independent']['stars_above_horizon_csv']:,} stars are above the horizon, altitude and azimuth agree within {v['3_independent']['max_altitude_difference_deg']} and {v['3_independent']['max_azimuth_difference_deg_times_cos_altitude']} degree",
        f"PROJ's azimuthal equidistant projection (gdaltransform) gives the same chart coordinates for every star and {v['4_projection']['points'] - 2453:,} random directions (difference {v['4_projection']['max_difference_formula_vs_proj']:.1e} horizon radii)",
        f"the HYG database (a second compilation) agrees: {v['5_hyg']['stars_matched']:,} stars joined by HIP number within {v['5_hyg']['max_separation_deg']} degree and {v['5_hyg']['max_magnitude_difference']} magnitude; 3 close pairs that HYG lists as separate components agree in combined light",
        f"with spherical winding numbers each star is in exactly one constellation polygon (0 in none, 0 in two); {v['6_boundaries']['agree_with_hyg']:,} of {v['6_boundaries']['compared_with_hyg']:,} agree with HYG's constellation, the other {v['6_boundaries']['compared_with_hyg'] - v['6_boundaries']['agree_with_hyg']} lie within {v['6_boundaries']['largest_distance_of_a_disagreeing_star_from_a_boundary_deg']} degree of a boundary and mostly carry a name from the neighbouring constellation (the limits 99.5 per cent and 0.5 degree of the first run were not met by the data and were set to 99 per cent and 1 degree after the 36 stars were listed)",
        f"culmination altitudes of the 40 brightest stars equal 90 - |latitude - declination| within {v['7_culmination']['max_difference_deg']} degree; Polaris stays within {v['7_culmination']['polaris_altitude_range_deg']} degrees",
        f"a low-precision Sun (other code) is at altitude {v['8_sun']['sun_altitude_at_the_moment_deg']} degrees at the moment (so the sky is dark) and {v['8_sun']['sun_altitude_three_hours_earlier_deg']} degrees three hours earlier, lies {v['8_sun']['sun_distance_from_the_ecliptic_deg']} degree from the drawn ecliptic, and the mean obliquity equals the IAU 2006 one",
        'every point of every drawn line is above the horizon, no gap is larger than the step, and every run that was cut ends at altitude 0',
        'make_map.py asserts that the titles fit the page, that every text lies inside the page margins, that no label crosses the horizon ring and no two labels overlap, and that the sources band fits; looking at the chart found labels over constellation lines (the placer now counts lines under a label) and star names that were not beside their stars (thin ticks added)',
        'two consecutive runs of make_map.py gave byte-identical PNG and JSON at 300 dpi and again at 600 dpi; prepare_sky.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG, crops of it (the centre, Orion, the north-east) and the final Facebook JPEG were looked at; crops of the 600 dpi PNG were looked at',
        'the numbers in the post (2,453; Orion rising in the east; the Great Square high overhead; Polaris 10 degrees up; Sirius below the horizon) were recomputed from data/stars_above_horizon.csv'],
    'interpretation_limits': [
        'an ideal dark sky: stars brighter than magnitude 6 only, no Moon, planets, clouds, haze or light pollution; from a city the naked eye sees far fewer',
        'the horizon is the geometric horizon (altitude 0); refraction (about half a degree at the horizon), nutation (under 20 arcseconds) and aberration (under 21 arcseconds) are not applied; proper motion since J2000 is not applied (at most about 0.02 degree for these stars)',
        'the moment is 17:00:00 UTC; UT1 is taken as UTC (under 0.9 s); East Africa Time is UTC+3 all year',
        'constellation lines are a convention, not an IAU product (the repository gives them from the IAU page with its author\'s changes); the boundaries are the IAU boundaries as digitised by Davenhall and Leggett; where a star sits close to a boundary the constellation of its traditional name can differ from the polygon it lies in',
        'the stars come from the d3-celestial packaging of XHIP; the primary catalogues on VizieR could not be read, so the check against HYG (a second compilation) and the independent models stands in for a re-read of the primary source',
        'magnitudes are the catalogue\'s visual magnitudes; the size of a dot is a drawing choice (radius 0.45 + 0.52 x (6.2 - magnitude) points)',
        'the position of Hargeisa is Natural Earth\'s point (the same as Days 22 and 24); a position 10 km away changes altitudes by less than 0.1 degree'],
    'not_checked': ['a re-read of the stars from the primary catalogue on VizieR (the service was down)', 'the acknowledgement and terms of ESA Hipparcos, CDS VizieR, XHIP and Davenhall & Leggett', 'what the naked eye sees from Hargeisa under city lights', 'the Moon, planets, satellites and the Milky Way (not drawn)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal, 'proj': proj},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_sky_data.py', 'prepare_sky.py', 'validate_sky.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day25_Sky_LinkedIn.txt': sha(ROOT / 'Post_Day25_Sky_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('sky_above_hargeisa_linkedin maps', 'sky_above_hargeisa_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
stem = 'Sky_Above_Hargeisa_Day25_IsThisAMap_v1'
for k, d in ((f'{stem}_600dpi.png', 'sky_above_hargeisa_linkedin maps'), (f'{stem}_facebook.jpg', 'sky_above_hargeisa_facebook maps')):
    assert meta['posting_copies'][f'{d}/{k}']['sha256'] == meta['outputs'][k]['sha256'], k
assert meta['posting_copies']['sky_above_hargeisa_linkedin maps/Post_Day25_Sky_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day25_Sky_LinkedIn.txt'] and len(meta['posting_copies']) == 3
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
