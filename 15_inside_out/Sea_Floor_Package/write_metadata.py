"""Day 15 (Inside out), The sea floor off the Horn of Africa: write SOURCE_METADATA.json for the still and the film (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run last, after everything else listed under "Reproduce" in README.md:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL, imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
log, val, key = read(ROOT / 'data' / 'prepare_log.json'), read(ROOT / 'data' / 'validation_log.json'), read(OUT / 'Sea_Floor_Key_numbers.json')
zlog, zval, vkey = read(ROOT / 'data' / 'zoom_log.json'), read(ROOT / 'data' / 'zoom_validation_log.json'), read(OUT / 'Sea_Floor_Day15_InsideOut_zoom_v1_Key_numbers.json')
vcheck = (OUT / 'video_check.txt').read_text(encoding='utf-8').splitlines()
assert not any(l.startswith('FAIL') for l in vcheck) and f"file: Sea_Floor_Day15_InsideOut_zoom_v1.mp4 ({(OUT / 'Sea_Floor_Day15_InsideOut_zoom_v1.mp4').stat().st_size} bytes)" in vcheck, 'run check_video.py on the current MP4 first'
assert zval['1_bands_by_a_second_calculation']['passed'] and zval['2_placement_against_values_from_the_opendap_service']['passed'] and zval['3_coast_against_natural_earth']['passed']
frame = zlog['in_the_frame']; berbera = zval['4_reported_only_etopo_2022_against_etopo1_near_berbera']['km_from_the_berbera_piers_to_the_nearest_sea_this_deep']
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
ETOPO_DIR = ROOT / 'downloads' / 'etopo2022'
meta = {
    'built_on': '2026-11-15',
    'challenge': '#30DayMapChallenge 2026, Day 15: Inside out ("Inside out, upside down. Something on this map is not quite right.")',
    'title': 'The sea floor off the Horn of Africa',
    'version': 'still v1; film zoom_v1',
    'what_it_is': 'published depth bands of the sea floor drawn in colour with the land left blank, as a still and as a 15.5 second film that ends on the Gulf of Aden; no estimate of mine and no statistics on the image',
    'sources': {
        'depth': {'publisher': 'Natural Earth 1:10m bathymetry 4.1.0 (ne_10m_bathymetry_all.zip, naciscdn.org, 2026-11-15): nested polygons at 0, 200, 1,000 ... 10,000 m; seven layers reach the window',
                  'sha256': log['inputs_sha256']['ne_10m_bathymetry_all.zip'],
                  'note_from_the_file': 'Created from SRTM Plus. The minus 200 meter bathymetry layer is buffered slightly around all coastlines to avoid coastline overlaps. Isobaths surrounding islands, seamounts, and near other steep slopes received considerable manual generalization to improve legibility.'},
        'sea_names': {'publisher': 'Natural Earth 1:10m marine areas 5.1.0 (ne_10m_geography_marine_polys.zip, same day)', 'sha256': log['inputs_sha256']['ne_10m_geography_marine_polys.zip']},
        'coast': {'publisher': 'Natural Earth 1:10m countries 5.1.1, read from 12_power/East_Africa_Wind_Package/downloads/natural_earth/admin_0_countries/; only the joined outline is drawn', 'sha256': log['inputs_sha256']['ne_10m_admin_0_countries.zip']},
        'close_up_in_the_film': {
            'publisher': 'ETOPO 2022 (NOAA National Centers for Environmental Information), 30 arc-second surface grid, heights in metres relative to the EGM2008 geoid; the box 40.5-53.5 E, 6.5-17.5 N fetched on 2026-11-15 from NOAA THREDDS through its coverage service (WCS 1.0.0, GetCoverage, GeoTIFF_Float); a second request returned the same bytes',
            'request': 'downloads/etopo2022/gulf_of_aden_30s/request.txt', 'file': fil(ETOPO_DIR / 'gulf_of_aden_30s' / 'ETOPO_2022_v1_30s_surface_40.5E_53.5E_6.5N_17.5N.tif'),
            'citation_asked_for_on_the_product_page': 'NOAA National Centers for Environmental Information. 2022: ETOPO 2022 15 Arc-Second Global Relief Model. NOAA National Centers for Environmental Information. DOI: 10.25921/fd45-gt74. Accessed 2026-11-15.',
            'described_on_the_product_page_as': 'integrates topography, bathymetry, and shoreline data from regional and global datasets',
            'terms': 'the product page (https://www.ncei.noaa.gov/products/etopo-global-relief-model, read 2026-11-15) states no terms of use; none were found or read. The same page lists ETOPO1 as deprecated.',
            'placement_samples_from_the_opendap_service': {p.name: fil(p) for p in sorted((ETOPO_DIR / 'opendap_check').iterdir())}},
        'licence': 'Natural Earth is public domain as its terms are generally known; not re-read in this session'},
    'results': {'window_km2': log['window_km2'], 'sea_km2': log['sea_km2'], 'not_sea_km2': log['not_sea_km2'], 'classes': log['classes'], 'km_per_inch': key['km_per_inch']},
    'film': {'file': 'outputs/Sea_Floor_Day15_InsideOut_zoom_v1.mp4', 'key_numbers': vkey, 'close_up': zlog, 'video_check': vcheck},
    'grid': log['grid'], 'projection': log['projection'], 'names': log['names'], 'validation': val, 'validation_of_the_close_up': zval,
    'method': 'see the docstrings of prepare_data.py and make_map.py: seven depth layers clipped, projected to a Lambert azimuthal equal-area grid of 500 m cells (49.5 E, 6 N) and burned by cell centre in order of depth; land is whatever they do not cover. The film: see the docstrings of prepare_zoom.py and make_animation.py.',
    'checks': [
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave an identical grid.npz; the Facebook JPEG was made twice with identical bytes',
        f"band at {val['cells_tested']} random cells by a second route (point-in-polygon against the original, unprojected layers): {val['same_band_by_both_routes']} the same, {len(val['different'])} different",
        f"layers nested: cells of a deeper layer outside the next shallower one: {log['nesting_cells_of_a_deeper_layer_outside_the_next_shallower']}",
        'each name point lies inside the Natural Earth marine area of that name; the legend, scale bar and north arrow are asserted to lie over land when the map is drawn',
        'the PNG was opened: full-size crops of the sea names, the legend, the title and the source lines were looked at; the Facebook JPEG was opened',
        f"film, close-up bands by a second calculation from the raw downloaded values: {zval['1_bands_by_a_second_calculation']['same_band']} of {zval['1_bands_by_a_second_calculation']['cells_tested']} the same",
        'film, placement of the downloaded piece: three blocks of 121 values from the OPeNDAP service (each value with its latitude and longitude) are the same numbers in the same cells, and would not be one cell off; land and sea fit the Natural Earth grid best with no shift',
        'film, words over the map are asserted to lie over land (the depth words in the wide view, the note in the close-up)',
        'film, the MP4: H.264, yuv420p, 1080 x 1350, 24 frames a second, 372 frames, 15.5 s; last decoded frame close to the drawn frame; eight decoded frames looked at as a sheet and three at full size',
        'film, prepare_zoom.py and make_animation.py run a second time gave byte-identical zoom.npz, zoom_log.json, MP4, last frame, key-frame sheet and key numbers (SHA-256, six files)'],
    'interpretation_limits': [
        'drawn depth bands from a global sea-floor model, smoothed by hand; not soundings and not for navigation',
        'the 0 to 200 m band is widened along coasts in the source, so the pale strip along the shore does not show the width of the shelf',
        'seven bands only; detail inside a band is not shown',
        f"depth layers and country outlines are from different Natural Earth versions: {log['coast_check_cells']['km2_both']} km2 is sea in one and land in the other, {log['coast_check_cells']['km2_neither']} km2 is neither",
        'north is at the top; the "upside down" half of the theme was not used',
        "the film's close-up is a second, finer model (ETOPO 2022), not a closer look at the same data; it has not been checked against soundings either",
        f"in the close-up the land is the land of the still: {frame['sea_cells_where_etopo_has_land_km2']} km2 of its sea is land in ETOPO 2022 (drawn in the shallowest band) and {frame['land_cells_where_etopo_is_below_sea_level_km2']} km2 of its land is below sea level in ETOPO 2022 (left blank)",
        f"the sources agree broadly in the close-up ({frame['same_band_in_both_pct']}% of the sea in the same band, {frame['same_or_neighbouring_band_pct']}% in the same or the neighbouring band), but sea-floor models disagree near this coast: from the Berbera piers the sea first reaches 1,000 m after {berbera['etopo1_points_of_day_7']['1000_m']} km in ETOPO1 (the Day 7 map), {berbera['etopo_2022_bands']['1000_m']} km in ETOPO 2022 and {berbera['natural_earth_bands']['1000_m']} km in the Natural Earth bands"],
    'not_checked': [
        'either set of bands against soundings (neither source is a survey); the bands of the still outside the close-up against any other model',
        'the Natural Earth terms; any NOAA terms of use beyond the citation NOAA asks for',
        'the film played as a film: only frames decoded from the MP4 were looked at',
        'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__, 'imageio-ffmpeg': imageio_ffmpeg.__version__}, 'ffmpeg': imageio_ffmpeg.get_ffmpeg_version(), 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'validate_depth.py', 'make_map.py', 'fetch_etopo.py', 'fetch_etopo_check.py', 'prepare_zoom.py', 'validate_zoom.py', 'make_animation.py', 'check_video.py',
                                           'package_outputs.py', 'write_metadata.py')},
    'post_texts': {n: sha(ROOT / n) for n in ('Post_Day15_LinkedIn.txt', 'Post_Day15_LinkedIn_v2.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('sea_floor_linkedin maps', 'sea_floor_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
