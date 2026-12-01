"""Write SOURCE_METADATA.json for the Day 3 Mogadishu package.

Counts and results are read from the files make_map.py, find_insets.py, fetch_esri_imagery.py and imagery_dates.py wrote; checksums
are computed from the files on disk. Facts that were checked once by hand (source-file checksums, the GEOS validity count, the GDAL
commands) are recorded as literals with the command used. Run last, after package_outputs.py. Needs only the standard library.
"""
import csv, hashlib, json, platform
from importlib.metadata import version
from pathlib import Path
import common as c

ROOT, DATA, OUT = c.ROOT, c.DATA, c.OUTPUT
POST_LI, POST_FB = ROOT.parent / 'day3_linkedin maps', ROOT.parent / 'day3_facebook maps'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def info(p):
    return dict(sha256=sha(p), bytes=Path(p).stat().st_size)


key = json.loads((OUT / 'Mogadishu_Buildings_Key_numbers.json').read_text())
assert key['dpi'] == 300, 'run make_map.py with MAP_DPI unset last, so the key numbers describe the 300 dpi map'
log = json.loads((DATA / 'esri_imagery_log.json').read_text())
dates = json.loads((DATA / 'esri_imagery_dates_summary.json').read_text())
with open(OUT / 'Mogadishu_Buildings_Stats.csv', encoding='utf-8') as fh:
    stats = list(csv.DictReader(fh))
air = json.loads((DATA / 'mogadishu_airport.geojson').read_text())['features'][0]['properties']
sq_img = {e['role'].split()[0]: e for e in log['images'] if e['role'].endswith('inset (1 km square)')}
tile_mb = sum(e['bytes'] for e in log['images']) / 1e6

meta = dict(
    built_on='2026-11-05',
    challenge='#30DayMapChallenge 2026, Day 3: Polygons',
    title='Mogadishu: building footprints (the Mogadishu counterpart of the Hargeisa Day 3 map)',
    buildings_source=dict(
        publisher='Google Research, Open Buildings (identified from field names and the 0.65 confidence floor; not stated in the files)',
        obtained_as='local shapefile supplied by the project owner: som_buildings/buildings_mogadishu/Buildingfootprint_Mogadishu.shp '
                    '(read only; not part of this package)',
        sha256_of_source_files={
            'Buildingfootprint_Mogadishu.shp': '5e81c0b892b587be257791bf10314593b565b4ea7676a4f129c89d46902fbb1f',
            'Buildingfootprint_Mogadishu.dbf': '470645294ee50b11873142b9fdc3d41245c5dce8da0f21e9320081c022c284f7'},
        checksum_note='recomputed on 2026-11-05 and identical to the values recorded in the Day 4 Mogadishu package',
        source_crs='EPSG:4326', source_extent_lon_lat=[45.214816, 1.976448, 45.490416, 2.146425], features=key['footprints_supplied'],
        fields=['full_plus_ (full_plus_code, cut short by the shapefile format)', 'area_in_me (area_in_meters)', 'confidence'],
        version_or_vintage='not recorded in the supplied files; the date of the imagery the footprints were detected from is unknown',
        licence='not stated in the supplied files; Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check '
                'https://sites.research.google/gr/open-buildings/ before republishing'),
    derived_buildings=dict(
        file='data/mogadishu_buildings.geojson.gz', sha256=sha(DATA / 'mogadishu_buildings.geojson.gz'),
        made_by='copied unchanged from 04_clusters/Mogadishu_Connect_Package/data/ (same sha256), which made it from the shapefile with: '
                'ogr2ogr -f GeoJSON mogadishu_buildings.geojson Buildingfootprint_Mogadishu.shp -t_srs EPSG:32638 '
                '-lco COORDINATE_PRECISION=1 && gzip -9 -n mogadishu_buildings.geojson',
        changes_from_source='reprojected to EPSG:32638 and coordinates rounded to 0.1 m; no footprint added, removed or edited',
        geometry=f"{key['footprints_supplied'] - key['multipart']:,} Polygon + {key['multipart']} MultiPolygon; "
                 f"{key['courtyard_holes']} interior rings (courtyards) in {key['footprints_with_courtyards']} footprints",
        point_used_for_each_building='centre of the bounding box of the footprint\'s first outer ring; used for counting, for "in view" '
                                     'and for the inset squares'),
    airport_source=dict(
        publisher='SWALIM (FAO Somalia Water and Land Information Management)',
        title='Somalia Airfields and Airports: Verified Runway Locations and Aviation Codes, 2026',
        obtained_as='01_points/Somalia_Airports_Day01_Package/data/swalim_runways.geojson (byte-identical to the copy in '
                    '01_points/02_runway_reach/Somalia_Runway_Reach_Package/data/ that the Hargeisa package cites)',
        sha256_of_source='bc6cd1ce843198e2c2ca5750f0544cb3845240e4451a7d32be57c446fb0ad0c4',
        record={k: air[k] for k in ('final_id', 'air_name', 'alt_name', 'icao', 'iata', 'rwy_paved', 'rwy_len_m', 'status', 'latitude', 'longitude')},
        derived_file='data/mogadishu_airport.geojson', sha256=sha(DATA / 'mogadishu_airport.geojson'),
        command="ogr2ogr -f GeoJSON mogadishu_airport.geojson swalim_runways.geojson -where \"final_id = 7 AND air_name = 'Aden Adde "
                "International'\" -select final_id,air_name,off_name,alt_name,fac_type,status,icao,iata,rwy_paved,rwy_len_m,latitude,"
                "longitude -t_srs EPSG:32638 -lco COORDINATE_PRECISION=1",
        licence='not stated in the supplied files; check the SWALIM page before republishing the record',
        use_restriction='Must not be used for aviation navigation, flight planning, aerodrome certification, operational dispatch or '
                        'safety-critical decisions (SWALIM, as recorded in the Hargeisa package). The map is cartographic only.'),
    basemap_source=dict(
        publisher='Esri World Imagery (Vantor imagery; Earthstar Geographics TerraColor at small scales)',
        service=log['service'], attribution_text=log['service_copyright_text'], terms=log['terms'], retrieved_utc=log['retrieved_utc'],
        how='fetch_esri_imagery.py calls the MapServer export operation in EPSG:32638; data/esri_imagery_log.json holds every request '
            'URL, bounding box, size and checksum',
        files='data/esri_world_imagery_map_r{0-2}c{0-2}.jpg (nine tiles of 1200 x 1050 px at about 9.03 m per pixel; a 3600 x 3150 px '
              'mosaic of the map window) and data/esri_world_imagery_inset_{densest,north,east}.jpg (1600 x 1600 px, 0.625 m per pixel)',
        total_size_mb=round(tile_mb, 2),
        georeferencing='none in the JPEGs; their EPSG:32638 bounding boxes are in the log',
        licence_note='Esri terms apply to the imagery. Whether the saved JPEGs may be redistributed was not checked; the package bundles '
                    'them only so the map can be reproduced exactly.',
        imagery_vintage=dict(
            under_the_footprints=dict(
                method='imagery_dates.py: Esri metadata layer 14 (9.6 m Resolution Metadata, the layer for the map window\'s scale of '
                       'about 1:34,000; layers 11 to 15 returned the same 43 polygons) queried with geometry over the map window; '
                       'footprints counted by centre inside each polygon',
                summary=dates, polygons_csv='data/esri_imagery_dates_under_footprints.csv',
                note='source-footprint metadata, not a statement of which source Esri draws where polygons overlap; the 2010 polygon '
                     'has no footprints and lies in the lower-right corner of the window, where the map shows open sea'),
            under_the_insets={k: [dict(source_date=v['source_date'], source_res_m=v['source_res_m']) for v in e['imagery_under_square']]
                              for k, e in sq_img.items()},
            insets_method='Esri layer 10 (60 cm Resolution Metadata, the layer for the 0.625 m per pixel insets), from the fetch log',
            warning='the logged "sixty_cm_metadata_layer_10" list for the whole window (2021-2024) is only the 60 cm tier and is NOT '
                    'the date range under the map; use the layer 14 summary above')),
    frame=dict(crs='EPSG:32638 (WGS 84 / UTM zone 38N)', centre_e_n_m=[c.CX, c.CY], width_m=c.W, height_m=c.H,
               easting_range_m=[c.XLIM[0], c.XLIM[1]], map_window_northing_range_m=[round(c.VIEW[2], 2), round(c.VIEW[3], 2)],
               page='3600 x 4200 px at 300 dpi (12 x 14 in)', title_band_fraction=c.TOP, legend_band_fraction=c.BOT,
               note='Easting range and window centre (N 227,850) are those of the Day 4 Mogadishu map, so the two maps line up.'),
    results_in_map_window={r['size_class']: dict(buildings=int(r['buildings']), share_pct=float(r['share_of_in_view_pct'] or 0),
                                                 footprint_km2=float(r['footprint_km2'] or 0)) for r in stats},
    key_numbers={k: v for k, v in key.items() if k != 'insets'},
    insets=key['insets'],
    inset_layout='Densest: upper left; North: upper right; East: lower right (over the sea). The lower-left corner holds the city\'s '
                 'south-west end, so it is not used. Insets are 2.9 in squares.',
    data_checks=dict(
        run_by_script=['feature count equals 536,960', 'GeoJSON CRS is EPSG:32638', 'all rings closed',
                       'every footprint has positive area from its geometry', 'no null area or confidence',
                       'median of geometry area / source area_in_meters is within 0.98-1.02 (observed %s)' % key['computed_over_source_area_ratio_median'],
                       'size-class counts sum to the number of footprints in view', 'every footprint is inside the frame',
                       'each inset square holds the footprint count the grid search reported and does not overlap another',
                       'inset squares equal data/inset_squares.csv (the squares the imagery was fetched for)',
                       'imagery tiles cover the map window exactly; inset images match their squares; airport lies in the window',
                       'every repeated plus code occurs exactly twice'],
        checked_against_the_shapefile=dict(
            method="ogrinfo -dialect SQLite on the source shapefile (area_in_me thresholds; SUM(ST_IsValid(geometry)=1) with GEOS)",
            size_class_counts_and_total_area='identical to the map (204,712 / 85,010 / 103,226 / 108,317 / 33,600 / 2,095; 39.561 km2)',
            valid_geometries='536,960 of 536,960 valid, 0 invalid',
            confidence_range=key['confidence_range']),
        observed_not_asserted=dict(repeated_plus_codes=key['duplicate_plus_codes'],
                                   pairs_with_identical_outline=key['duplicate_pairs_with_identical_outline'],
                                   note='all kept, none removed'),
        not_checked='overlaps between different footprints; the footprints\' own date; the footprint file\'s licence; whether the saved '
                    'Esri JPEGs may be redistributed'),
    environment=dict(python=platform.python_version(), matplotlib=version('matplotlib'), numpy=version('numpy'), pillow=version('pillow'),
                     gdal='GDAL 3.13.1 (ogr2ogr, ogrinfo; used to prepare data and to cross-check, not by the scripts)',
                     font='DejaVu Sans', machine='macOS (Darwin 25.5.0)'),
    reproducibility='make_map.py run twice in a row gave a byte-identical 300 dpi PNG (same sha256 both times), and a later run of the final '
                    'script reproduced both the 300 dpi and the 600 dpi PNG that had already been copied to the posting folders',
    scripts={p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    data_files={p.name: sha(p) for p in sorted(DATA.iterdir()) if p.is_file() and not p.name.startswith('.')},
    outputs={p.name: info(p) for p in sorted(OUT.iterdir()) if p.is_file() and not p.name.startswith('.')},
    posting_copies={str(p.relative_to(ROOT.parent)): info(p) for p in sorted([*POST_LI.glob('Mogadishu*'), *POST_FB.glob('Mogadishu*')])},
)
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding='utf-8')
print('saved', ROOT / 'SOURCE_METADATA.json')
