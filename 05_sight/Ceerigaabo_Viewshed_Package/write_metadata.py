"""Write SOURCE_METADATA.json for the Day 5 Ceerigaabo viewshed package.

Results are read from the files make_map.py, prepare_data.py and validate_viewshed.py wrote; checksums are computed from the files on
disk. Run last, after package_outputs.py, with:   python -I write_metadata.py   (-I because it hashes the downloaded files).
Standard library only.
"""
import csv, hashlib, json, platform
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DL, DATA, OUT = ROOT / 'downloads', ROOT / 'data', ROOT / 'outputs'
POST_LI, POST_FB = ROOT.parent / 'day5_linkedin maps', ROOT.parent / 'day5_facebook maps'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def info(p):
    return dict(sha256=sha(p), bytes=Path(p).stat().st_size)


key = json.loads((OUT / 'Ceerigaabo_Viewshed_Key_numbers.json').read_text())
assert key['dpi'] == 300, 'run make_map.py with MAP_DPI unset last, so the key numbers describe the 300 dpi map'
valid = json.loads((OUT / 'Ceerigaabo_Viewshed_Validation.json').read_text())
sens = list(csv.DictReader(open(DATA / 'viewshed_sensitivity.csv', encoding='utf-8')))
overpass = json.loads((DL / 'osm_overpass' / 'peaks_within_45km.json').read_text())

meta = dict(
    built_on='2026-11-05',
    challenge='#30DayMapChallenge 2026, Day 5: Sight',
    title='Ceerigaabo: what can you see from Shimbiris?',
    question='Which land, and which of the town\'s buildings, can be seen from the Shimbiris summit, for an observer standing 2 m, 20 m and 100 m above the ground there?',
    design=dict(
        vantage='the OpenStreetMap node %s (Shimbiris, tagged %s m), E %s N %s (UTM 38N), 18.6 km north-west of the town centre; the DEM reads %s m at that point and %s m at its highest cell within 500 m (324 m away)'
                % (key['observer_osm_node'], int(key['observer_osm_ele_m']), key['observer_e_n_m'][0], key['observer_e_n_m'][1], key['observer_dem_ground_m'], valid['checks']['dem_window_highest_m']),
        observer_heights_m=[2, 20, 100], target_height_m=key['target_height_m'], max_distance_m=60000,
        curvature_refraction_coefficient=0.85714,
        viewshed_tool='gdal_viewshed (GDAL 3.13.1) on the 30 m UTM 38N DEM, -vv 255 -iv 0 -ov 2 -cc 0.85714 -md 60000, observer at the OSM point; the viewsheds are nested (asserted)',
        classes='each footprint is classed by the lowest observer height at which its bounding-box centre cell is in sight: 2 m, 20 m, 100 m, or never',
        town='the largest cluster of footprint centres linked within 150 m: %d footprints (the next largest has 325); %d other footprints in the frame are drawn but not counted'
             % (key['town_footprints'], key['other_footprints_in_frame']),
        frame='E %s to %s, N %s to %s (UTM 38N), 40 x 33.3 km, 1 inch = 3,333 m; page 12 x 14 in, 3600 x 4200 px at 300 dpi' % (*key['frame_e_m'], *key['frame_n_m']),
        basemap='hillshade of the Copernicus DEM (Horn, sun from the north-west at 40 degrees, vertical exaggeration 1.5) with 100 m contours; no satellite imagery is used',
        palette='Day 3 v4 neutral charcoal template',
        no_country_name='no country name appears in any drawn text'),
    sources=dict(
        buildings=dict(
            publisher='Google Research, Open Buildings v3', file='downloads/google_open_buildings/3d9_buildings.csv.gz (S2 level-4 tile 3d9)',
            url='https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/3d9_buildings.csv.gz',
            tile_found_with='https://openbuildings-public-dot-gweb-research.uw.r.appspot.com/public/tiles.geojson (tile 3d9 contains 47.367 E, 10.617 N; listed size 47.7 MB)',
            retrieved='2026-11-05', **{'sha256': sha(DL / 'google_open_buildings' / '3d9_buildings.csv.gz')}, bytes=(DL / 'google_open_buildings' / '3d9_buildings.csv.gz').stat().st_size,
            derived_file='data/ceerigaabo_area_buildings.geojson.gz',
            command='ogr2ogr -f GeoJSON area.geojson /vsigzip/3d9_buildings.csv.gz -oo GEOM_POSSIBLE_NAMES=geometry -oo KEEP_GEOM_COLUMNS=NO -s_srs EPSG:4326 -t_srs EPSG:32638 '
                    '-spat 47.00 10.35 47.75 11.00 -select area_in_meters,confidence,full_plus_code -lco COORDINATE_PRECISION=1 -lco WRITE_BBOX=NO; then gzip (mtime 0)',
            changes_from_source='cut to a 75 x 65 km box, reprojected to EPSG:32638, coordinates rounded to 0.1 m; no footprint added, removed or edited; fields are text in the GeoJSON and converted by the scripts',
            footprints_in_cutout=key['footprints_in_cutout'],
            licence='Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check https://sites.research.google/gr/open-buildings/ before republishing',
            note='a different download from the shapefiles used for Days 3 and 4 (those were supplied locally, version not recorded); the imagery date of the footprints is not in the file'),
        elevation=dict(
            publisher='Copernicus DEM GLO-30 (a digital SURFACE model: it includes buildings and tree canopy, at 1 arc-second)',
            file='downloads/copernicus_dem/Copernicus_DSM_COG_10_N10_00_E047_00_DEM.tif',
            url='https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N10_00_E047_00_DEM/Copernicus_DSM_COG_10_N10_00_E047_00_DEM.tif',
            retrieved='2026-11-05', sha256=sha(DL / 'copernicus_dem' / 'Copernicus_DSM_COG_10_N10_00_E047_00_DEM.tif'),
            bytes=(DL / 'copernicus_dem' / 'Copernicus_DSM_COG_10_N10_00_E047_00_DEM.tif').stat().st_size,
            derived_files='data/dem_utm38n_30m.tif and .npz: gdalwarp -t_srs EPSG:32638 -tr 30 30 -r bilinear -te 727000 1158000 778000 1204000 (a 51 x 46 km window), then the viewsheds',
            attribution_printed_on_the_map='Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved',
            attribution_basis='the wording the Copernicus licence gives for adapted or modified data, as reported by several secondary sources; the full licence PDF was not opened, so check it before publishing: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf'),
        peaks=dict(
            publisher='OpenStreetMap contributors (ODbL), via the Overpass API (overpass-api.de)', file='downloads/osm_overpass/peaks_within_45km.json',
            query='[out:json][timeout:60];node(around:45000,10.617,47.367)["natural"="peak"];out body;',
            osm_base_timestamp=overpass['osm3s']['timestamp_osm_base'], retrieved='2026-11-05', sha256=sha(DL / 'osm_overpass' / 'peaks_within_45km.json'),
            result='28 peaks; Shimbiris (2,460 m) is the highest tagged, then Surud Cad (2,370 m); data/osm_peaks.csv lists them with UTM coordinates',
            note='the query centre (47.367 E, 10.617 N) is an approximate town centre from general knowledge; the map uses the centre of the footprints instead (E 758919, N 1174470)')),
    key_numbers=key,
    sensitivity=dict(table='data/viewshed_sensitivity.csv', rows=sens,
                     reading='at 2 m the share of the town in sight is unstable (0 to 19% across observer positions within 324 m); at 20 m 29 to 33%; at 100 m 86 to 88%; '
                             'a lower roof (0 m) or higher roof (6 m) shifts each figure by a few points but not the ranking'),
    validation=dict(file='outputs/Ceerigaabo_Viewshed_Validation.json', script='validate_viewshed.py', result=valid,
                    summary='600 random cells per height: this independent line-of-sight test agrees with gdal_viewshed on 99.0%, 99.0% and 99.5% of them (2, 20, 100 m); '
                            'the disagreements are boundary cells; the profile on the map reproduces the viewshed at the town centre for all three heights'),
    data_checks=dict(
        run_by_script=['footprint cut-out is non-empty and in EPSG:32638', 'no DEM no-data cells', 'GeoTIFF and ENVI viewsheds are identical', 'viewsheds are nested',
                       'no cell is beyond the maximum distance', 'the map frame lies inside the DEM window', 'all town footprints lie inside the frame and the DEM',
                       'the class shares equal the main row of the sensitivity table', 'the observer point is the OSM Shimbiris node'],
        checked_independently=['line-of-sight test on random cells (see validation)', 'the highest DEM cell in the 51 x 46 km window is 0.32 km from the OSM summit and Shimbiris is the highest-tagged OSM peak within 45 km'],
        not_checked=['building heights (none are in the data; every footprint is treated as a 3 m target)', 'how well the 30 m surface model represents ridges, trees and buildings',
                     'the date of the footprints, and whether the detection is complete', 'the Open Buildings licence for this download', 'the exact Copernicus licence wording',
                     'whether the OSM point is the true summit (the DEM puts the highest cell 324 m away)']),
    environment=dict(python=platform.python_version(), matplotlib=version('matplotlib'), numpy=version('numpy'), pillow=version('pillow'),
                     gdal='GDAL 3.13.1 (ogr2ogr, gdalwarp, gdal_translate, gdaltransform, gdal_viewshed; used by prepare_data.py only)', font='DejaVu Sans', machine='macOS (Darwin 25.5.0)'),
    reproducibility='make_map.py run twice in a row gave a byte-identical 300 dpi PNG (same sha256 both times); prepare_data.py reproduced the same data files when run twice',
    scripts={p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    downloads={str(p.relative_to(ROOT)): info(p) for p in sorted(DL.rglob('*')) if p.is_file()},
    data_files={p.name: sha(p) for p in sorted(DATA.iterdir()) if p.is_file() and not p.name.startswith('.')},
    outputs={p.name: info(p) for p in sorted(OUT.iterdir()) if p.is_file() and not p.name.startswith('.')},
    posting_copies={str(p.relative_to(ROOT.parent)): info(p) for p in sorted([*POST_LI.glob('Ceerigaabo*'), *POST_FB.glob('Ceerigaabo*')])},
)
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding='utf-8')
print('saved', ROOT / 'SOURCE_METADATA.json')
