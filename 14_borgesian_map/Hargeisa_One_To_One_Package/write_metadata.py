"""Day 14 (Borgesian map), Hargeisa down to one to one: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run after prepare_data.py, validate_spot.py, make_map.py (300 and 600 dpi) and package_outputs.py:   python -I write_metadata.py
"""
import hashlib, json, platform
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
log = json.loads((ROOT / 'data' / 'prepare_log_clean.json').read_text(encoding='utf-8'))                # the clean building of v4; the first spot is in prepare_log.json
first = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
val = json.loads((ROOT / 'data' / 'validation_log.json').read_text(encoding='utf-8'))
valc = json.loads((ROOT / 'data' / 'validation_log_clean.json').read_text(encoding='utf-8'))
sen = json.loads((ROOT / 'data' / 'sentinel_log.json').read_text(encoding='utf-8'))
esri = json.loads((ROOT / 'data' / 'esri_log.json').read_text(encoding='utf-8'))
key = json.loads((OUT / 'Hargeisa_One_To_One_Key_numbers_v4.json').read_text(encoding='utf-8'))
meta = {
    'built_on': '2026-11-13',
    'challenge': '#30DayMapChallenge 2026, Day 14: Borgesian map ("A map so detailed it becomes the territory. Inspired by Borges\' On Exactitude in Science.")',
    'title': 'Hargeisa down to one to one',
    'version': 'v6 (v5 without the Esri credit line on the image, removed at the user\'s request, drawn by make_map_v6.py; the video is zoom_v5 by make_animation_v5.py, also without that line; the Esri credit is in Post_Day14_LinkedIn.txt, which must accompany both). v5 = (v4 with Esri World Imagery behind the five closest views, drawn by make_map_v5.py; its video is zoom_v4 by make_animation_v4.py). v4 = (v3 centred on a topologically clean building chosen by prepare_data_v2.py, drawn by make_map_v4.py; its video is zoom_v3 by make_animation_v3.py). v3 = (v2 with the buildings drawn as outlines only, no fill, by make_map_v3.py; its video is zoom_v2 by make_animation_v2.py). v2 = (v1 with a faint Sentinel-2 image of 2 November 2026 behind the outlines, drawn by make_map_v2.py; the outlines, the spot and the tables are those of v1, whose files are kept)',
    'what_it_is': 'one spot in Hargeisa at seven scales from 1:1,000,000 to 1:1, drawn only from building outlines; no estimate of mine',
    'sources': {
        'buildings': {'publisher': 'Google Open Buildings, Hargeisa footprints, the Day 3 file read from 03_polygons/Hargeisa_Buildings_Package/data/hargeisa_buildings.geojson.gz', 'sha256': log['input_sha256']['hargeisa_buildings.geojson.gz'],
                      'licence': 'not in the file; see the Day 3 README'},
        'background': {'publisher': 'Copernicus Sentinel-2C, L2A true colour (TCI), 2 November 2026, tiles 38PLR, 38PMR, 38PLS and 38PMS, read as windows from the public sentinel-cogs bucket on AWS through the Earth Search catalogue by fetch_sentinel.py on 2026-11-13',
                       'files': {v['file']: v['sha256'] for k, v in sen.items() if k in ('10', '40')}, 'scenes': sen['scenes'],
                       'licence': 'Copernicus Sentinel data are free to use with the credit printed on the map ("contains modified Copernicus Sentinel data 2026"); the legal notice itself was not re-read in this session'},
        'esri_background_v5': {'publisher': 'Esri World Imagery (map service ' + esri['service'] + '), two pictures fetched by fetch_esri.py on ' + esri['retrieved_utc'] + ' through the export operation: 1,008 m square at 0.60 m a pixel and 5,040 m square at 3.00 m a pixel, centred on the corner',
                               'credit_line_from_the_service': esri['credit_line_from_the_service'], 'source_under_the_spot': esri['source_under_the_spot_60cm_metadata_layer'],
                               'files': {esri[k]['file']: esri[k]['sha256'] for k in ('06', '3')},
                               'resolution_note': '0.60 m is the finest the service gave here: real tiles down to level 18 (0.589 m), empty placeholders at levels 19 and 20, and a server error from the export operation for anything finer',
                               'licence': 'Esri static-map terms (https://doc.esri.com/en/arcgis-online/latest/reference/static-maps.html, read 2026-11-15) list personal use with attribution on or near the image; commercial monetisation and resale need permission; social media is not named. The pictures are Esri\'s and its licensors\': do not pass on the saved JPEGs'},
        'quotation': 'Lewis Carroll, Sylvie and Bruno Concluded (1893), and the dates, as given in the English Wikipedia article "On Exactitude in Science" pasted by the project owner; the Borges story itself was not read'},
    'spot': {'rule': log['rule'], 'selection': log['selection'], 'shift_from_the_first_spot_m': log['shift_from_the_first_spot_m'], 'first_spot_v1_to_v3': {'building': first['building'], 'corner': first['corner']}, 'middle_of_buildings_utm': log['middle_of_buildings_utm'], 'building': log['building'], 'corner': log['corner']},
    'results': {'footprints': log['footprints'], 'outlines': log['outlines'], 'outlines_per_view': key['outlines_per_view'], 'panels': log['panels']},
    'validation': {'clean_building_v4': valc, 'first_spot_and_file': val},
    'animation': json.loads((OUT / 'Hargeisa_One_To_One_Day14_Borgesian_zoom_v5_Key_numbers.json').read_text(encoding='utf-8')),
    'method': 'see the docstrings of prepare_data.py and make_map.py: outlines stored in metres from the corner; six 3.5 inch views and one 11.1 by 2.3 inch strip, each centred on the corner at its ratio; a 1 cm bar beside each ratio',
    'checks': [
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave an identical footprints.npz; the Facebook JPEG was made twice with identical bytes',
        'the middle, the building and the corner were found again with separate code: the same',
        f"all {val['coordinates_tested']:,} coordinates in the raw file are whole numbers of decimetres ({val['coordinates_not_a_whole_number_of_decimetres']} are not)",
        f"outlines reaching into the three closest views, tested edge by edge: {val['outlines_reaching_into_the_view_exact_test']}; drawn: {val['outlines_by_bounding_box_as_drawn']}",
        'v2: two consecutive runs of make_map_v2.py gave a byte-identical PNG at 300 dpi and again at 600 dpi; prepare_sentinel.py run twice gave an identical sentinel.npz; both saved image windows have no empty pixels; the render was opened: the image is faint, its 10 m pixels show as squares from 1:10,000 on, and the three source lines fit',
        'v6: two consecutive runs of make_map_v6.py gave a byte-identical PNG at 300 dpi and again at 600 dpi; the source band of the still and the lower band of the video were opened: no Esri line, the Copernicus credit still there, and the post text still carries the Esri credit',
        'v5: two consecutive runs of make_map_v5.py gave a byte-identical PNG at 300 dpi and again at 600 dpi; prepare_esri.py run twice gave an identical esri.npz; the render was opened at full size: in the 1:1,000 view the outlines sit on the roofs of the Esri picture (looked at, not measured), the source band was made taller for the two-line credit and the attribution under the quotation was changed from grey to ink',
        f"v4: clean building checked by a second method (points 2 cm apart): smallest distance to another outline {valc['smallest_distance_to_another_outline_m_by_points_2_cm_apart']} m, {valc['points_of_one_outline_inside_another']} points inside another outline, corner turns {valc['corner_turns_deg']}; two consecutive runs of make_map_v4.py gave byte-identical PNG, CSV and JSON at 300 dpi and an identical PNG at 600 dpi; prepare_data_v2.py run twice gave an identical footprints_clean.npz",
        'v3 still: two consecutive runs of make_map_v3.py gave a byte-identical PNG at 300 dpi and again at 600 dpi; the render was opened and the far outline was thinned and a wrapped source line shortened',
        'animation (zoom_v5, as zoom_v4 without the Esri credit line; the four earlier videos are kept): ' + ' | '.join(l for l in (ROOT / 'outputs' / 'video_check.txt').read_text(encoding='utf-8').splitlines() if l.startswith(('PASS', 'FAIL', 'stream', 'frames counted', 'last decoded'))) + ' | key frames and six decoded frames were looked at',
        'the PNG was opened and criticised: the Carroll sentence had lost its first word and was corrected; full-size crops of the 1:1 strip and the first view were looked at; the Facebook JPEG was opened'],
    'interpretation_limits': [
        'the ratios are true only when the page is printed 12 inches (30.48 cm) wide',
        'outlines are a model\'s tracing from satellite images, rounded to 10 cm in the copy used; the closest views show the precision of the file, not the wall',
        'the 10 cm rounding belongs to this copy, not to Google\'s original files',
        'UTM grid metres differ from ground distance by about 0.05% at Hargeisa',
        'the building is chosen by a rule (the clean rectangle nearest the median centre), not because it is a landmark; "clean" describes the outlines in the data, not the real walls',
        'v6: the image and the video no longer carry Esri\'s credit; Esri\'s terms ask for it on or near the image, so it must be posted with the post text (or another caption) that has it. Shared on their own, the image and the video would be without the credit Esri requires',
        'v5: the Esri picture is a 2023 satellite image (source date 1 September 2023 in the service\'s metadata) served at 0.6 m; the Sentinel-2 image is from 2 November 2026 and the outlines have no date, so the three do not show the same moment',
        'v2: the background is one satellite pass of one morning, lightened and partly desaturated, so its colours are not the colours of the ground; the outlines and the image come from different years and were not lined up against each other',
        'v2: fetch_sentinel.py reads whatever the public bucket serves on the day it is run; the files used are fixed by their SHA-256'],
    'not_checked': [
        'how far the outlines are from the real walls',
        'the version, date and licence of the footprint file',
        'the Borges story and the Carroll book at source (Wikipedia only)',
        'display on LinkedIn and Facebook, and the true size of a print',
        'how well the Sentinel-2 image, the Esri picture and the outlines line up (only looked at)',
        'whether a post on LinkedIn or Facebook counts as personal use under Esri\'s terms (my reading; the terms do not name social media)',
        'the Copernicus legal notice'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'validate_spot.py', 'make_map.py', 'fetch_sentinel.py', 'prepare_sentinel.py', 'make_map_v2.py', 'make_map_v3.py', 'prepare_data_v2.py', 'validate_spot_v2.py', 'make_map_v4.py', 'fetch_esri.py', 'prepare_esri.py', 'make_map_v5.py', 'make_map_v6.py', 'make_animation.py', 'make_animation_v2.py', 'make_animation_v3.py', 'make_animation_v4.py', 'make_animation_v5.py', 'check_video.py', 'package_outputs.py', 'write_metadata.py')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('hargeisa_one_to_one_linkedin maps', 'hargeisa_one_to_one_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
