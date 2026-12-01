"""Day 20 (Hexagons), Earthquakes in the Horn of Africa and Arabia, 1973 to 2025: write SOURCE_METADATA.json (checksums of the raw answers, inputs, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads' / 'usgs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
fetch, elog, geo, val, key = read(DL / 'fetch_log.json'), read(DATA / 'events_log.json'), read(DATA / 'geometry_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Quake_Hexagons_Key_numbers.json')
assert val['passed'] and elog['events'] == fetch['events'] == key['events'] == 3152 and geo['hexagons']['events'] == 3152
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
raw = {p.name: sha(p) for p in sorted(DL.glob('*')) if p.is_file()}
windows = {w['from'][:4] + '-' + w['to'][:4]: {k: w[k] for k in ('from', 'to', 'days', 'events', 'count_before', 'count_after')} for w in fetch['windows']}
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 20: Hexagons ("Hexagons, the good old bestagons.")',
    'title': 'Earthquakes in the Horn of Africa and Arabia, 1973 to 2025',
    'version': 'v1',
    'what_it_is': f"A count of earthquakes of magnitude 4.5 or more, 1 January 1973 to 31 December 2025, from the USGS catalogue, in regular equal-area hexagons ({key['hexagon_area_km2']:,} km2, a side of {key['hexagon_side_km']:.0f} km) laid on a Lambert azimuthal equal-area projection; the colour of a hexagon is the number of earthquakes with their centre inside it. {key['events']:,} earthquakes were counted ({key['events_inside_the_frame']:,} of them inside the frame). Nothing is smoothed, modelled or estimated; it shows where earthquakes were recorded, not how hazardous a place is.",
    'sources': {
        'earthquakes': {'service': 'USGS Earthquake Hazards Program, ComCat catalogue, FDSN event web service, https://earthquake.usgs.gov/fdsnws/event/1/ (open, no login)', 'service_version': fetch['service_version'],
                        'filters': fetch['base_filters'], 'time': '1973-01-01 up to 2026-01-01 in windows of five years (the service documents a limit of 1,830 days for rectangle searches, not enforced yet)', 'windows': windows,
                        'first_window_fetched': fetch['first_window_fetched'], 'last_window_fetched': fetch['last_window_fetched'], 'requests': fetch['requests'], 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)',
                        'raw_files_sha256': raw,
                        'terms': 'NOT READ: https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits answered HTTP 202 with an empty body to my requests and to the fetch tool on 2026-11-18. The FDSN page (read) gives no citation rule; it says automated applications should use the real-time GeoJSON feeds for displaying earthquake information (this map is a one-off analysis of a historical catalogue, not a live display). '
                                 'The credit given is "USGS Earthquake Hazards Program, ComCat catalogue".'},
        'natural_earth': {'publisher': 'Natural Earth 1:10m countries, land boundary lines, lakes and populated places (files from Day 12) and marine areas (file from Day 15), read by path', 'sha256': geo['inputs_sha256'], 'licence': 'public domain as its terms are generally known; not re-read in this session'}},
    'results': {'events': elog['events'], 'events_inside_the_frame': key['events_inside_the_frame'], 'first_event': elog['first_event'], 'last_event': elog['last_event'], 'by_decade': elog['by_decade'], 'by_year': elog['by_year'], 'by_magnitude_band': elog['by_magnitude_band'],
                'by_magnitude_type': elog['by_magnitude_type'], 'by_depth': elog['by_depth'], 'by_status': elog['by_status'], 'largest_ten': elog['largest_ten'],
                'hexagons': {**{k: v for k, v in geo['hexagons'].items() if k != 'count_distribution'}, 'classes': key['classes'], 'count_distribution': geo['hexagons']['count_distribution']}, 'most_earthquakes_in_one_hexagon': key['most_earthquakes_in_one_hexagon'],
                'rings_magnitude_6_5_or_more_inside_the_frame': key['rings'], 'hargeisa': key['hargeisa'], 'projection': geo['projection'], 'frame_km': geo['frame_extent_km'], 'km_per_inch': key['km_per_inch'], 'names_drawn': key['names_drawn']},
    'validation': val,
    'method': 'see the docstrings of fetch_usgs.py, prepare_data.py, prepare_geometry.py and make_map.py',
    'checks': [
        'every event is an earthquake, of magnitude 4.5 or more, within the time and the box asked for, with a unique id; every window has as many rows as the service counted before and after (asserted in fetch_usgs.py and prepare_data.py)',
        f"the service's own count for each of the 53 calendar years equals the table's, exactly (sum {val['1_calendar_years']['sum_of_service_counts']:,}); its counts at or above magnitudes 5.0, 5.5, 6.0 and 6.5 equal the table's; its count for the frame box ({val['3_frame_box']['service']:,}) equals the table's",
        f"{val['4_spot_check']['events_checked']} events drawn at random (seed 20) fetched one by one by id equal the table in time, position, depth and magnitude",
        'every event is assigned to its hexagon by axial coordinates and, independently, to the nearest hexagon centre by brute force; the two assignments are identical for all events (asserted in prepare_geometry.py)',
        f"every cell has the area stated ({key['hexagon_area_km2']:,} km2, asserted in make_map.py); the counts of the hexagons add up to all {key['events']:,} events; the number of hexagons whose centre is in the frame ({val['5_hexagons_and_frame']['cells_in_the_frame_by_centre']:,}) is the frame area over the cell area within 1 per cent; the projected frame has the area of the box on the WGS84 ellipsoid ({val['5_hexagons_and_frame']['area_of_the_box_on_the_ellipsoid_km2']:,} km2 against {val['5_hexagons_and_frame']['area_of_the_projected_frame_km2']:,} km2)",
        'the hand-placed sea names lie inside their Natural Earth areas (asserted in prepare_geometry.py); make_map.py asserts that the titles fit the page, no two names overlap, no name leaves the frame, and no legend text overlaps another',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py and prepare_geometry.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at; the 600 dpi PNG at full size in two crops (around Juba; the legend and sources); the Gulf of Aden crop at 300 dpi; and the Facebook JPEG was opened'],
    'interpretation_limits': [
        'a count of recorded earthquakes, not of hazard or of all earthquakes: smaller ones are missing, and the number recorded rises with better instruments (308 in 1973 to 1979, 749 in 2010 to 2019); below magnitude 4 the catalogue is thin in this region (a probe on 2026-11-18 found 4,117 events at magnitude 4 and above in the frame and only 4,288 at magnitude 3 and above)',
        'a hexagon counts events, not independent earthquakes: swarms and aftershock sequences fill single hexagons (in the darkest hexagon, 125 of 126 events are from 2024 and 2025)',
        f"magnitudes are of mixed types ({', '.join(f'{k} {v:,}' for k, v in list(elog['by_magnitude_type'].items())[:4])}, and others) and are as the catalogue lists them; positions are the catalogue's, with error margins of kilometres that were not kept or drawn; depths are mostly shallow ({elog['by_depth'].get('0-10 km', 0):,} of {elog['events']:,} at 10 km or less)",
        f"the earthquakes were asked for in a box larger than the frame ({fetch['base_filters']['minlongitude']} to {fetch['base_filters']['maxlongitude']} E, {fetch['base_filters']['minlatitude']} to {fetch['base_filters']['maxlatitude']} N) so that every hexagon touching the frame is counted in full: hexagons at the edge of the frame include earthquakes just outside it ({key['events']:,} counted, {key['events_inside_the_frame']:,} inside the frame)",
        'the size (a side of 50 km) and orientation of the hexagons are a choice; another grid would move earthquakes between cells; the sensitivity of the picture to the grid was not tested',
        'the statement that the dark belts follow plate boundaries (the Red Sea, the Gulf of Aden, the Ethiopian rift, the ridge in the Arabian Sea) is general knowledge, not something the data say; the post words it as such',
        'two earthquakes of magnitude 6.5 or more (2000 and 2005, in Tanzania and the Democratic Republic of the Congo) lie south of the frame and have no ring',
        'equal-area projection: cells are equal in area; shapes and distances are bent a little away from the centre of the projection; the 500 km scale bar is true at the centre only; distances from Hargeisa are measured in the projected plane, where Hargeisa is close to the centre'],
    'not_checked': ['the USGS credit and terms page (not read, HTTP 202 with an empty body)', 'the sensitivity of the picture to the hexagon size and orientation', 'the catalogue\'s completeness by magnitude and time (only one probe at magnitudes 3 and 4)', 'which events are aftershocks of others', 'the error margins of the positions',
                    'the plate-boundary explanation (general knowledge)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_usgs.py', 'prepare_data.py', 'prepare_geometry.py', 'validate_events.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day20_LinkedIn.txt': sha(ROOT / 'Post_Day20_LinkedIn.txt'), 'Post_Day20_LinkedIn_v1_long.txt': sha(ROOT / 'Post_Day20_LinkedIn_v1_long.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('quake_hexagons_linkedin maps', 'quake_hexagons_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
