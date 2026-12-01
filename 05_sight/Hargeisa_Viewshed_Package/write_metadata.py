"""Write SOURCE_METADATA.json for the Day 5 Hargeisa (Naasa Hablood) viewshed package.

Results are read from the files make_map.py, prepare_data.py and validate_viewshed.py wrote; checksums are computed from the files on disk. Run last,
after package_outputs.py, with:   python -I write_metadata.py   (-I because it hashes the downloaded files).   Standard library only.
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


key = json.loads((OUT / 'Hargeisa_Viewshed_Key_numbers.json').read_text())
assert key['dpi'] == 300, 'run make_map.py with MAP_DPI unset last, so the key numbers describe the 300 dpi map'
valid = json.loads((OUT / 'Hargeisa_Viewshed_Validation.json').read_text())
sens = list(csv.DictReader(open(DATA / 'viewshed_sensitivity.csv', encoding='utf-8')))
overpass = json.loads((DL / 'osm_overpass' / 'peaks_near_hargeisa.json').read_text())
tile_w, tile_e = [p for p in sorted(DL.glob('copernicus_dem_*/*.tif'))]

meta = dict(
    built_on='2026-11-05',
    challenge='#30DayMapChallenge 2026, Day 5: Sight (the Hargeisa counterpart of ../Ceerigaabo_Viewshed_Package)',
    title='Hargeisa: what can you see from Naasa Hablood?',
    question='Which land, and which of the city\'s buildings, can be seen from the Naasa Hablood hill, for an observer standing 2 m, 20 m and 100 m above the ground at the summit?',
    design=dict(
        vantage='the OpenStreetMap node %s (Buur Naaso Hablood Koonfur-Bari, tagged %s m), E %s N %s (UTM 38N), 7.0 km north-east of the city centre; the DEM reads %s m at that point and %s m at its '
                'highest cell within 500 m, %s m away' % (key['observer_osm_node'], int(key['observer_osm_ele_m']), key['observer_e_n_m'][0], key['observer_e_n_m'][1], key['observer_dem_ground_m'],
                                                          valid['checks']['highest_dem_cell_within_500_m_m'], valid['checks']['highest_cell_distance_from_osm_point_m']),
        other_naasa_hablood_nodes='Buur Naaso Hablood Waqooyi-Galbeed (OSM node 6168739921, no elevation tag, 0.8 km north-west of the vantage, drawn as a marker) and a node named "Naasa Hablood" '
                                  '(13396283404, no natural tag, not used)',
        observer_heights_m=[2, 20, 100], target_height_m=key['target_height_m'], max_distance_m=60000, curvature_refraction_coefficient=0.85714,
        viewshed_tool='gdal_viewshed (GDAL 3.13.1) on the 30 m UTM 38N DEM, -vv 255 -iv 0 -ov 2 -cc 0.85714 -md 60000, observer at the OSM point; the viewsheds are nested (asserted)',
        classes='each footprint is classed by the lowest observer height at which its bounding-box centre cell is in sight: 2 m, 20 m, 100 m, or never',
        city='the largest cluster of footprint centres linked within 150 m (exact single linkage via Delaunay edges): %d of 190,035 footprints (the next largest cluster has 1,549); the other %d '
             'footprints in the frame are drawn but not counted' % (key['city_footprints'], key['other_footprints_in_frame']),
        frame='E %s to %s, N %s to %s (UTM 38N), 36 x 30 km, 1 inch = 3,000 m; page 12 x 14 in, 3600 x 4200 px at 300 dpi; every footprint lies inside it' % (*key['frame_e_m'], *key['frame_n_m']),
        zoom_inset='the 4.5 km square (500 m grid) with the most city buildings not seen standing: origin E %s N %s, %d city buildings of which %d not seen standing'
                   % (key['zoom_box']['origin_e_m'], key['zoom_box']['origin_n_m'], key['zoom_box']['city_buildings'], key['zoom_box']['not_seen_standing']),
        basemap='hillshade of the Copernicus DEM (Horn, sun from the north-west at 40 degrees, vertical exaggeration 4) with 50 m contours; no satellite imagery is used',
        palette='Day 3 v4 neutral charcoal template; same colours and legend as the Ceerigaabo map',
        no_country_name='no country name appears in any drawn text'),
    sources=dict(
        buildings=dict(
            publisher='Google Research, Open Buildings, from a local shapefile supplied by the project owner (version, date and licence not in the file)',
            file='data/hargeisa_buildings.geojson.gz, a copy of ../../03_polygons/Hargeisa_Buildings_Package/data/hargeisa_buildings.geojson.gz (the file used on Days 3 and 4)',
            sha256=sha(DATA / 'hargeisa_buildings.geojson.gz'), footprints=190035,
            provenance='reprojected to EPSG:32638 and rounded to 0.1 m by the Day 3 package; see its SOURCE_METADATA.json for the commands and the source checksums',
            licence='Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check https://sites.research.google/gr/open-buildings/ before republishing',
            note='no footprint was downloaded for this package, so the footprints are identical to Days 3 and 4'),
        elevation=dict(
            publisher='Copernicus DEM GLO-30 (a digital SURFACE model: it includes buildings and tree canopy, at 1 arc-second)',
            files=[dict(file=str(t.relative_to(ROOT)), url='https://copernicus-dem-30m.s3.amazonaws.com/%s/%s' % (t.stem, t.name), **info(t)) for t in (tile_w, tile_e)],
            retrieved='2026-11-05',
            why_two_tiles='the frame crosses 44 E, only about 7 km west of the city centre, so tiles N09 E043 and N09 E044 are mosaicked',
            derived_files='data/dem_utm38n_30m.tif and .npz: gdalwarp -t_srs EPSG:32638 -tr 30 30 -r bilinear -te 374000 1036000 420000 1076000 (a 46 x 40 km window) on the two tiles',
            attribution_printed_on_the_map='Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved',
            attribution_basis='the wording the Copernicus licence gives for adapted or modified data, as reported by several secondary sources; the full licence PDF was not opened, so check it before publishing: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf'),
        peaks=dict(
            publisher='OpenStreetMap contributors (ODbL), via the Overpass API (overpass-api.de)', file='downloads/osm_overpass/peaks_near_hargeisa.json',
            query='[out:json][timeout:60];(node(around:45000,9.56,44.065)["natural"="peak"];node(around:45000,9.56,44.065)["name"~"Naas|Naso|Nasa|Hablood",i];);out body;',
            osm_base_timestamp=overpass['osm3s']['timestamp_osm_base'], retrieved='2026-11-05', sha256=sha(DL / 'osm_overpass' / 'peaks_near_hargeisa.json'),
            result='10 nodes; data/osm_peaks.csv lists them with UTM coordinates',
            note='the query centre (44.065 E, 9.56 N) is an approximate city centre from general knowledge; the map uses the centre of the footprints instead (E %s N %s)' % tuple(key['city_centre_e_n_m']))),
    key_numbers=key,
    sensitivity=dict(table='data/viewshed_sensitivity.csv', rows=sens,
                     reading='the OSM summit point is 30 m from the DEM\'s highest cell and the two give 71.3% and 72.1% at 2 m; but 100 m down the far slope (east or north of the summit) the city is almost '
                             'entirely hidden at 2 m (0.5% and 0.7%) and mostly at 20 m (10.8% and 41.7%), while at 100 m up the share stays at 80 to 85% for every observer position tried; a roof height of 0 m or 6 m '
                             'shifts each figure by 5 to 14 points but not the ranking'),
    validation=dict(file='outputs/Hargeisa_Viewshed_Validation.json', script='validate_viewshed.py', result=valid,
                    summary='600 random cells per height: this independent line-of-sight test agrees with gdal_viewshed on 99.0%, 99.0% and 99.2% of them (2, 20, 100 m); the disagreements are boundary '
                            'cells; the profile on the map reproduces the viewshed at the city centre (blocked at all three heights)'),
    data_checks=dict(
        run_by_script=['footprints equal the Day 3 file (checksum) and number 190,035', 'no DEM no-data cells (the two tiles cover the window)', 'GeoTIFF and ENVI viewsheds are identical',
                       'viewsheds are nested', 'no cell is beyond the maximum distance', 'the map frame lies inside the DEM window and holds every footprint',
                       'the class shares equal the main row of the sensitivity table', 'the observer point is the OSM node for Buur Naaso Hablood Koonfur-Bari'],
        checked_independently=['line-of-sight test on random cells (see validation)', 'the OSM summit point is within 500 m (30 m) of a local DEM maximum'],
        not_checked=['building heights (none are in the data; every footprint is treated as a 3 m target)', 'how well the 30 m surface model represents small rises, trees and buildings (the DEM includes '
                     'them, and the hidden pockets in the dense centre follow such features)', 'the date of the footprints, and whether the detection is complete', 'the Open Buildings licence for the supplied file',
                     'the exact Copernicus licence wording']),
    environment=dict(python=platform.python_version(), matplotlib=version('matplotlib'), numpy=version('numpy'), pillow=version('pillow'),
                     gdal='GDAL 3.13.1 (gdalwarp, gdal_translate, gdaltransform, gdal_viewshed; used by prepare_data.py only)', font='DejaVu Sans', machine='macOS (Darwin 25.5.0)'),
    reproducibility='make_map.py run twice in a row gave a byte-identical 300 dpi PNG (same sha256 both times); prepare_data.py reproduced all ten data files byte for byte when run twice',
    scripts={p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    downloads={str(p.relative_to(ROOT)): info(p) for p in sorted(DL.rglob('*')) if p.is_file()},
    data_files={p.name: sha(p) for p in sorted(DATA.iterdir()) if p.is_file() and not p.name.startswith('.')},
    outputs={p.name: info(p) for p in sorted(OUT.iterdir()) if p.is_file() and not p.name.startswith('.')},
    posting_copies={str(p.relative_to(ROOT.parent)): info(p) for p in sorted([*POST_LI.glob('Hargeisa*'), *POST_FB.glob('Hargeisa*')])},
)
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding='utf-8')
print('saved', ROOT / 'SOURCE_METADATA.json')
