"""Write SOURCE_METADATA.json for the Day 3 Hargeisa vs Mogadishu package.

Results are read from the files make_map.py wrote; checksums are computed from the files on disk. Facts that were checked once by
hand (the source and sibling-package checksums) are recorded as literals. Run last, after package_outputs.py. Standard library only.
"""
import csv, hashlib, json, platform
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / 'data', ROOT / 'outputs'
POST_LI, POST_FB = ROOT.parent / 'day3_linkedin maps', ROOT.parent / 'day3_facebook maps'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def info(p):
    return dict(sha256=sha(p), bytes=Path(p).stat().st_size)


key = json.loads((OUT / 'Hargeisa_vs_Mogadishu_Key_numbers.json').read_text())
assert key['dpi'] == 300, 'run make_map.py with MAP_DPI unset last, so the key numbers describe the 300 dpi map'
log = json.loads((DATA / 'esri_imagery_log.json').read_text())
meta = dict(
    built_on='2026-11-05',
    challenge='#30DayMapChallenge 2026, Day 3: Polygons (comparison map; the single-city maps are in ../Hargeisa_Buildings_Package and ../Mogadishu_Buildings_Package)',
    title='Hargeisa vs Mogadishu: building footprints at one scale',
    versions=dict(
        v1='make_map.py: footprint counts, four statistics under each densest square, per-class shares in the legend. Writes the stats CSV and '
           'the key-numbers JSON.',
        v2='make_map_v2.py: v1 with every data number taken off the page (no counts, percentages, areas or medians; no building count on the '
           'insets; the caveat about footprints beyond the Hargeisa panel says "a few hundred" and no longer gives the count). Scale labels '
           '(5 km, 200 m, 1 km x 1 km), size-class thresholds and the projection name stay. The city name now sits just above its square. '
           'Frame, scale, colours, insets and data are unchanged. v2 does not rewrite the CSV or JSON: the key numbers below are v1\'s and '
           'still describe the data in both versions. v1 files are untouched.',
        v3='make_map_v3.py: v2 on an Esri World Imagery basemap (toned down) under both map panels and both densest-square insets, in the '
           'look of the Hargeisa Day 3 v4 map; courtyards in the insets are true holes; the notes carry the Esri credit and the imagery '
           'dates under each city\'s footprints. Frame, scale, colours, squares and data are unchanged; make_map_v3.py asserts that its '
           'panels equal those recorded by v1. v1 and v2 files are untouched.'),
    design=dict(
        scale='1 inch of page = 4,000 m for both cities, so the 5 km bars are the same length; each map panel is 8.12 x 5.10 in '
              '(32,480 x 20,400 m) on a 12 x 14 in page (3600 x 4200 px at 300 dpi)',
        basemap='v1 and v2: none (flat charcoal page colour), so the panels carry no imagery of different dates; v3: Esri World Imagery '
                'under both panels and both insets (see basemap_source)',
        right_column='per city: name, footprint count, the densest 1 km x 1 km square drawn at one scale for both (1 km = 3.08 in), and four numbers',
        colours='Day 3 v4 neutral charcoal template; the same six size-class colours as both single-city maps',
        statistics_basis='ALL footprints supplied for each city (190,035 and 536,960), not only those inside a panel; the Hargeisa package '
                         'reports its in-view 189,703 and therefore shows 49.9 m2 median and 50.1% under 50 m2 where this map shows 49.8 m2 and 50.2%'),
    sources=dict(
        buildings='Google Open Buildings footprints, EPSG:32638, from the two Day 3 packages; checksums and provenance in their SOURCE_METADATA.json',
        data_checksums_verified_against_the_sibling_packages={
            'hargeisa_buildings.geojson.gz': '46df0e487e8481c5d9d5dd95827b2d3467684245d186eb58f38856e1fb2a2359',
            'mogadishu_buildings.geojson.gz': 'f910e5034a5da6b5b45e180f0705ec0d7f72f0eab057a6c49eafe6e1827f6355',
            'hargeisa_airport.geojson': '8ffe8a49bf8ee1d9ce90d3166fe883b14065b9d5aa6c444a6bafe8492bfb59f8',
            'mogadishu_airport.geojson': '553d0194d12b5fa46cd1ea40d0ba2c569173d41936347a5c52188c8363c7d7a3'},
        airports='SWALIM (FAO Somalia Water and Land Information Management); the licence is not stated in the supplied files, and SWALIM '
                 'says the layer must not be used for aviation navigation or safety-critical decisions; the map is cartographic only',
        footprint_licence='not stated in the supplied files; Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check before republishing',
        footprint_dates='not in the files; the two cities may have been detected from imagery of different dates'),
    basemap_source=dict(
        used_in='v3 only',
        publisher='Esri World Imagery (Vantor imagery; Earthstar Geographics TerraColor at small scales)',
        service=log['service'], attribution_text=log['service_copyright_text'], terms=log['terms'],
        retrieved_utc_of_the_panel_tiles=log['retrieved_utc'],
        how='fetch_esri_imagery.py calls the MapServer export operation in EPSG:32638; data/esri_imagery_log.json holds every request '
            'URL, bounding box, size and checksum',
        files='data/esri_world_imagery_{hargeisa,mogadishu}_r{0-2}c{0-3}.jpg (24 tiles of 1200 x 1005 px at about 6.77 m per pixel; each '
              'panel is a 4800 x 3015 px mosaic) and data/esri_world_imagery_inset_{hargeisa,mogadishu}.jpg (1600 x 1600 px, 0.625 m per '
              'pixel, 1 km squares). The two insets were NOT fetched again: they are copies of the images in the single-city packages, '
              'checked against those packages\' logs (checksums and bounding boxes).',
        total_size_mb=round(sum(e['bytes'] for e in log['images']) / 1e6, 1),
        tone='main panels: 85% desaturated, 34% imagery strength; insets: 80% and 55%, footprints 85% opaque (as Hargeisa v4)',
        georeferencing='none in the JPEGs; their EPSG:32638 bounding boxes are in the log',
        licence_note='Esri terms apply to the imagery. Whether the saved JPEGs may be redistributed was not checked; the package bundles them '
                     'only so the map can be reproduced exactly.',
        imagery_vintage=dict(
            method='imagery_dates.py: Esri metadata layers 13 (4.8 m) and 14 (9.6 m Resolution Metadata, the layers for the panels\' scale; '
                   'they list the same polygons in both cities) queried with geometry over each panel; drawn footprints counted by centre '
                   'inside each polygon',
            summary=json.loads((DATA / 'esri_imagery_dates_summary.json').read_text()), polygons_csv='data/esri_imagery_dates_under_footprints.csv',
            note='source-footprint metadata, not a statement of which source Esri draws where polygons overlap; the footprint files have no '
                 'date of their own',
            insets_in_the_source_logs='Hargeisa square: 1 September 2023 (per the Hargeisa package); Mogadishu square: 15 January and 6 February 2024'),
        why_the_hargeisa_range_differs_from_the_Hargeisa_v4_map='that map printed 2021-2024 from the 60 cm metadata layer (10) over its map window; '
                                                                 'this one measures the dates under the footprints with layers 13 and 14 and gets 2022-2024'),
    key_numbers=key,
    data_checks=dict(
        run_by_script=['feature counts equal 190,035 and 536,960', 'GeoJSON CRS is EPSG:32638 for both', 'all rings closed',
                       'every footprint has positive area from its geometry', 'no null area',
                       'median of geometry area / source area_in_meters is within 0.98-1.02 for both',
                       'total footprint area equals the area in each city\'s own package (16.217 and 39.561 km2)',
                       'the densest square of each city equals the one on its Day 3 map (4,942 at 397,250 E / 1,057,500 N; 9,008 at 531,500 E / 225,750 N)',
                       'footprints inside each panel: Hargeisa 189,692, Mogadishu 536,960', 'each densest square and airport lie inside their panel'],
        scale_distortion='both cities are in UTM zone 38N; the UTM scale factor differs between them by about 0.01% (Hargeisa is about 0.9 degrees '
                         'from the central meridian, Mogadishu about 0.3), so the common scale is exact for this purpose',
        not_checked=['overlaps and duplicates between footprints (see the Mogadishu package for its counts)', 'the footprints\' own dates',
                     'whether the two cities\' detections are equally complete']),
    environment=dict(python=platform.python_version(), matplotlib=version('matplotlib'), numpy=version('numpy'), pillow=version('pillow'),
                     font='DejaVu Sans', machine='macOS (Darwin 25.5.0)'),
    reproducibility='make_map.py, make_map_v2.py and make_map_v3.py were each run twice in a row and gave a byte-identical 300 dpi PNG (same sha256 both times)',
    scripts={p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    data_files={p.name: sha(p) for p in sorted(DATA.iterdir()) if p.is_file() and not p.name.startswith('.')},
    outputs={p.name: info(p) for p in sorted(OUT.iterdir()) if p.is_file() and not p.name.startswith('.')},
    posting_copies={str(p.relative_to(ROOT.parent)): info(p)
                    for p in sorted([*POST_LI.glob('Hargeisa_vs_Mogadishu*'), *POST_FB.glob('Hargeisa_vs_Mogadishu*')])},
)
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding='utf-8')
print('saved', ROOT / 'SOURCE_METADATA.json')
