"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers around Somalia: write SOURCE_METADATA.json (checksums of the source files, scripts, data, outputs and posting copies, results, checks and limits).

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
L, V, K = read(DATA / 'seismic_log.json'), read(DATA / 'validation_log.json'), read(OUT / 'Seismic_Network_Key_numbers.json')
assert V['passed'] and V['checks_done'] == 9 and K['sites'] == L['sites'] == 2497 and K['sites_in_somalia'] == 0
PATH = '/opt/homebrew/bin:/usr/bin:/bin'
gdal = subprocess.run([shutil.which('ogr2ogr', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
proj = (subprocess.run([shutil.which('invgeod', path=PATH)], capture_output=True, text=True).stderr.splitlines() or [''])[0].strip()
requests = {}
for d in sorted(p for p in DL.iterdir() if p.is_dir() and (p / 'request.txt').exists()):
    r = (d / 'request.txt').read_text(encoding='utf-8').splitlines(); f = [x for x in d.iterdir() if x.name not in ('request.txt', 'headers.txt')][0]
    requests[d.name] = {'url': r[0], 'requested_at_utc': r[1], 'file': f'downloads/{d.name}/{f.name}', 'bytes': f.stat().st_size}
raw = {f'{p.parent.name}/{p.name}': sha(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.suffix in ('.txt', '.html', '.zip', '.geojson') and p.name not in ('request.txt', 'headers.txt', 'source.txt')}
def _b9(): return ', '.join('%s %s km' % (x['site'], x['km_from_the_boundary']) for x in V['9_border']['nearest'][:2])
b9 = _b9()
by = L['by_country']; sd = L['somalia_distance_to_nearest_site']; na, no = L['nearest']['Hargeisa']['any'][0], L['nearest']['Hargeisa']['open'][0]
v = {k: V[k] for k in ('1_federator', '2_reread', '3_country', '4_projection', '5_distances', '6_somalia', '7_totals', '8_isc', '9_border')}
meta = {
    'built_on': '2026-11-18',
    'challenge': '#30DayMapChallenge 2026, Day 24: Network ("Route network, transit network, human network or something completely different."), theme text read on 30daymapchallenge.com 2026-11-18',
    'title': 'The seismometers around Somalia',
    'version': 'v1',
    'what_it_is': f"The {L['sites']:,} seismograph sites (a station code at one place) that four open data centres list in the box 30 to 62 E, 5 S to 24 N, one dot each, sized by the years the site was listed as listening; terracotta if listed as operating on {L['as_of_utc'][:10]} ({L['sites_listed_as_operating']} sites), teal if ended. "
                   f"None is inside Somalia (Natural Earth's polygons SOM and SOL together); the International Seismological Centre's registry, checked for a box that holds Somalia, lists none either. The nearest site ever listed to Hargeisa is {na['km']:.0f} km away ({na['id']}, Ethiopia, {na['first_start']} to {na['last_end']}); "
                   f"the nearest listed as operating is {no['km']:.0f} km away ({no['id']}, Arta, Djibouti, since 1993). Across Somalia the median point is {sd['any']['median_km']:.0f} km from the nearest site ever listed and {sd['open']['median_km']:.0f} km from the nearest listed as operating. "
                   f"{L['share_sites_under_1_year_pct']} per cent of the sites listened for under a year. Nothing is estimated; the table is what the catalogues list.",
    'sources': {
        'requests': requests,
        'data_centres': {'federator': 'EarthScope FDSN federator, https://service.iris.edu/irisws/fedcatalog/1/query (format=request, net=* sta=*): names the data centres that hold stations in the box: IRISDMC (EarthScope), GEOFON (GFZ), EPOSFR (EPOS-France, RESIF), RASPISHAKE (network AM)',
                         'station_services': 'each centre\'s own FDSN station service (level=station, format=text), URLs in requests above', 'client_name_sent': 'personal-map-script/1.0 (generic; no personal details sent)', 'login': 'none',
                         'isc_registry': 'ISC International Registry of Seismograph Stations, search form https://www.isc.ac.uk/cgi-bin/stations_iscb (stnsearch=RECT, 2 S to 12.5 N, 40.5 to 52 E), HTML saved as received; used only as a check'},
        'raw_files_sha256': raw,
        'credit_and_terms_read_2026-11-18': {
            'earthscope': 'How to Cite (https://www.earthscope.org/how-to-cite/): "If you utilized any of our services in conducting your research, please acknowledge us and our sponsors ... Example language: Data were accessed from the NSF NGF data archive operated by EarthScope Consortium (NSF award 2435260)." Terms of Service (https://www.earthscope.org/terms-of-service/): the same duty to acknowledge; "Non-Human Visitors" are those of the Website and must not tax its resources beyond what is typical of a human visitor (the FDSN web services were used for two list requests and 40 small re-reads). The page for network owners\' own licences is the FDSN registry (https://fdsn.org/networks/), not read.',
            'geofon': 'Data citation page (https://geofon.gfz.de/citation/): to acknowledge use of the GE network (FDSN code GE) use the DOI https://doi.org/10.14470/TR560404; other networks hosted at GEOFON have their own DOIs (not individually cited).',
            'epos_france_resif': 'Citation guidelines (https://seismology.resif.fr/en/citation/): each network has a DOI; use it in acknowledgments; example for GEOSCOPE (code G) https://doi.org/10.18715/GEOSCOPE.G; the DOIs of the temporary networks (7C, XF, YP, YR, ZS) were not looked up.',
            'raspberry_shake': 'License page (https://raspberryshake.org/license/): when using the FDSN web services, include the attribution "Data powered by Raspberry Shake, S.A., a citizen-science project ... DOI: https://doi.org/10.7914/SN/AM"; the image carries it in a shorter form; waveform data are not used or redistributed; the positions of citizen stations are rounded to 0.1 degree in every table and on the map.',
            'isc': 'Citing the International Registry (https://www.isc.ac.uk/stations/citing.php): "International Seismological Centre (2026), International Seismograph Station Registry (IR), https://doi.org/10.31905/EL3FQQ40"; the image carries it.',
            'natural_earth': 'Natural Earth terms (https://www.naturalearthdata.com/about/terms-of-use/), read 2026-11-18: public domain; suggested citation "Made with Natural Earth."'},
        'theme_text': 'https://30daymapchallenge.com/ (2026 themes table), read 2026-11-18'},
    'results': {'as_of_utc': L['as_of_utc'], 'box_lon_lat': L['box_lon_lat'], 'lines_read': L['lines_read'], 'synthetic_lines_left_out': L['synthetic_lines_left_out'], 'sites': L['sites'], 'by_country': by, 'country_names': L['country_names'], 'sites_listed_as_operating': L['sites_listed_as_operating'], 'operating_by_country': L['operating_by_country'],
                'station_years_total': L['station_years_total'], 'sites_under_1_year': L['sites_under_1_year'], 'share_sites_under_1_year_pct': L['share_sites_under_1_year_pct'], 'sites_under_1_week': L['sites_under_1_week'], 'network_9B': L['network_9B'], 'raspberry_shake': L['raspberry_shake'],
                'sites_at_sea': L['sites_at_sea'], 'sites_moved_to_nearest_country': L['sites_moved_to_nearest_country'], 'nearest': L['nearest'], 'somalia_distance_to_nearest_site': sd, 'isc_registry_check': L['isc_registry_check'], 'projection': L['projection']},
    'validation': V,
    'method': 'see the docstrings of fetch_stations.py, prepare_data.py, validate_stations.py and make_map.py',
    'checks': [
        'the SHA-256 of the four station lists, the federator answer, the ISC page and the four Natural Earth files are asserted in prepare_data.py; every station position lies in the box asked for (asserted); no site lies in two countries (asserted)',
        f"the federator's own list of stations (one request line each) and the four station lists name the same station codes: {sum(v['1_federator']['in_federator_not_in_the_centres_list'].values())} codes in the federator and not in a centre's list, {v['1_federator']['in_the_lists_not_in_the_federator']} in the lists and not in the federator",
        f"{v['2_reread']['asked']} sites drawn at random (seed {v['2_reread']['seed']}) were asked for again from their own data centre by network and station code: {v['2_reread']['answered']} answered, {len(v['2_reread']['differences'])} differences in position, start or end",
        f"which sites lie inside Somalia was found again with ray casting instead of matplotlib's point-in-polygon: {v['3_country']['sites_inside_somalia_by_ray_casting']}; the countries of all sites inside a polygon are the same by both methods ({v['3_country']['sites_in_a_country_by_both_methods_that_differ']} differences)",
        f"PROJ's own eqc (gdaltransform, same sphere, true scale at 9.5 N) equals the projection written out in the scripts at {v['4_projection']['points']:,} places and at every site within {v['4_projection']['max_difference_m']} m (test: below 1 m)",
        f"the five nearest sites of Hargeisa and of Mogadishu (ever listed and listed as operating) measured again as WGS 84 geodesics: the largest difference from the sphere is {v['5_distances']['max_abs_difference_pct']} per cent (test: below 0.6)",
        f"the distances from the points of Somalia to the nearest site recomputed on two other grids give the same medians ({v['6_somalia']['grid_0.05']['any']['median_km']} and {v['6_somalia']['grid_0.1_shifted']['any']['median_km']} km against {v['6_somalia']['log']['any']['median_km']} km for sites ever listed; {v['6_somalia']['grid_0.05']['open']['median_km']} and {v['6_somalia']['grid_0.1_shifted']['open']['median_km']} against {v['6_somalia']['log']['open']['median_km']} km for sites listed as operating)",
        'the sites, station-years, sites listed as operating and sites under a year are recomputed from data/sites.csv and equal the log; the ISC table is read again with a second method (68 rows, none inside Somalia)',
        f"the distance from every site near Somalia (at the positions the data centres list) to Somalia's boundary: exactly {v['9_border']['sites_within_5_km']} sites lie within 5 km ({b9}) and the third is {v['9_border']['nearest'][2]['km_from_the_boundary']} km away",
        'make_map.py asserts that the titles fit the page, that every text lies inside the page margins, that every label lies inside the frame and no two labels overlap, that the sources band fits, and that the hard-coded phrases (Arta in Djibouti since 1993; Kenya for Mogadishu) match the data',
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, four files each time); the tables are the same at both resolutions; prepare_data.py run twice gave identical files',
        'the posting copies are byte-identical to the package outputs (SHA-256)',
        'the whole 300 dpi PNG was looked at in several versions; crops of the 600 dpi PNG (the Horn with the rings; Kenya, Uganda and South Sudan; the scale bar and the Seychelles) and of the 300 dpi PNG (the bottom of the page); the final Facebook JPEG was opened',
        'the numbers in the post were recomputed from the tables'],
    'interpretation_limits': [
        '"listed" means listed in the station catalogues of EarthScope, GEOFON, EPOS-France and Raspberry Shake (and, for a box that holds Somalia, in the ISC registry). Instruments that are not registered or shared would not appear, and no institution in Somalia was asked whether it runs any',
        'a station list says where and when a station was registered, not whether it recorded or whether its data can be had; "listed as operating" means that one epoch has no end date (or an end after the day of the download), which can be out of date',
        'a site is a station code at one place (epochs within 0.05 degrees); a code that moved farther counts as two sites and two codes at one place count as two sites; station-years add up the years each site was listed as listening (the union of its epochs, to the day of the download at most)',
        f"most sites are short research deployments: {L['sites_under_1_year']:,} of {L['sites']:,} listened for under a year, and {L['network_9B']['sites']:,} of Kenya's {by['KEN']['sites']:,} sites belong to one network (9B) with a median of {L['network_9B']['median_days']} days of listening; so counts of sites say little about listening effort, and station-years are used on the map",
        'the country of a site is that of the Natural Earth 1:10m polygon that holds it (Somalia = SOM and SOL together); two sites lie within 5 km of Somalia\'s border (7C.ATA2, listed in Djibouti, four months in 2010 and 2011, and a Raspberry Shake in Ethiopia, eight months in 2021), which is within the accuracy of the border line; 16 sites outside every polygon (coastal points, islands) were given the nearest country within 60 km and 2 sites at sea stay "sea" (both Raspberry Shakes: one listed for 1 day in 2023 in the Arabian Sea, one for 12 days in 2022 at 3.5 N, 51.1 E, 656 km from Mogadishu; their positions may be wrong or those of a vessel)',
        'the box is 30 to 62 E, 5 S to 24 N: Sudan and South Sudan reach west of it, and Tanzania appears only north of 5 S, so their numbers are for the frame; "none listed" for Sudan and South Sudan means none in the four catalogues inside the frame (the ISC registry was checked only for a box that holds Somalia)',
        'the positions of Raspberry Shake stations (citizen devices) are rounded to 0.1 degree in data/sites.csv and on the map, their site names are not kept, and the table is not for sharing; the raw station lists in downloads/ are kept locally and are not redistributed',
        'distances are great-circle distances on a sphere of 6,371 km (at most 0.5 per cent from the WGS 84 geodesics for the sites checked); Somalia\'s distance statistics use a 0.1 degree grid inside the polygons, weighted by the cosine of the latitude',
        'earthquakes are not mapped: no inference is made about how well earthquakes in Somalia can be recorded or located, only about where listed instruments are'],
    'not_checked': ['whether any institution in Somalia or Somaliland runs seismometers that are not in these catalogues', 'whether the stations listed as operating are streaming data today', 'the licences of the individual networks (FDSN registry) and the DOIs of the temporary networks', 'the ISC registry for Sudan and South Sudan and for the rest of the box', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal, 'proj': proj},
    'scripts': {n: sha(ROOT / n) for n in ('fetch_stations.py', 'prepare_data.py', 'validate_stations.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()},
    'post_text': {'Post_Day24_Seismic_LinkedIn.txt': sha(ROOT / 'Post_Day24_Seismic_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('seismic_network_linkedin maps', 'seismic_network_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
