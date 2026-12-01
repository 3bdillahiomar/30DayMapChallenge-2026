"""Write SOURCE_METADATA.json: sources, commands, parameters, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote (nothing is typed in by hand except the descriptions) and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform, subprocess
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-06'
ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
LINKEDIN, FACEBOOK = ROOT.parent / 'day6_linkedin maps', ROOT.parent / 'day6_facebook maps'
STEM = 'Berbera_Plan_Day06_Vintage_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Berbera_Plan_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log.json').read_text())
assert key['dpi'] == 300
for n in (f'{STEM}.png', f'{STEM}_600dpi.png', f'{STEM}_facebook.jpg'):
    assert (OUT / n).exists(), n
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)
ogr = subprocess.run(['ogr2ogr', '--version'], capture_output=True, text=True).stdout.strip()
downloads = {str(p.relative_to(ROOT)): rec(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.name != '.DS_Store'}
tile_sha = {'3d9': 'a7fbbbf0ffd1b18846e92372711397ad131af1a3f416bf2a9ac21774efaeb7c4'}      # the Ceerigaabo package's recorded checksum of the same file
assert downloads['downloads/google_open_buildings/3d9_buildings.csv.gz']['sha256'] == tile_sha['3d9']

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 6: Vintage',
    'title': 'Berbera: a plan of the town in the manner of an old engraved plan',
    'design': {
        'idea': 'old look, current data: parchment, sepia ink, double-rule border, compass rose, scale of metres and water-lining along the shore; every footprint in the frame is a block of ink (figure-ground plan), streets are thin sepia lines, piers and the breakwater are heavy strokes',
        'honesty': "the page says 'The style is old; the data is not.'; nothing on it claims to be historical or surveyed",
        'frame': {'crs': 'EPSG:32638', 'e_m': key['frame_e_m'], 'n_m': key['frame_n_m'], 'width_m': 9000, 'm_per_inch': key['scale_m_per_inch'],
                  'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi', 'plan_window_in': '10.70 x 9.45 inches, lower left at (0.65, 1.55)'},
        'template': 'not the Day 3 v4 charcoal template, on purpose: the Vintage theme asks for another look; page size, 300 and 600 dpi exports, credits and the checksum-backed package follow the series',
        'colours': {'paper': '#E8DCBE', 'ink': '#2A2017', 'ink_mid': '#6B573F', 'ink_light': '#A08B6B', 'red': '#9A3B28', 'sea_wash': '#B7C3BB', 'water_lining': '#4D6670'},
        'fonts': 'DejaVu Serif (bundled with matplotlib)',
        'paper_texture': 'low-frequency noise, vignette and foxing spots from a fixed random seed (20261106), so the file is reproducible',
        'sea': 'the OSM coastline is rasterised at 10 m, the open water north of the spit is flood-filled (4-neighbour) from a seed point at E 497,000 N 1,157,000, and the water-lining is the contours (0.56 to 0.95) of that sea mask blurred by 280 m, drawn only in the sea',
        'hand_typed_label': "'GULF OF ADEN' is typed by hand, not taken from the data",
    },
    'sources': {
        'buildings': {
            'publisher': 'Google Research, Open Buildings v3',
            'tiles': {'3d9': {'url': 'https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/3d9_buildings.csv.gz', 'bytes': downloads['downloads/google_open_buildings/3d9_buildings.csv.gz']['bytes'],
                              'note': "the same file as in 05_sight/Ceerigaabo_Viewshed_Package/downloads (copied, checksum equal to the one recorded there); the town lies east of 45.0 E in it"},
                      '163': {'url': 'https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/163_buildings.csv.gz', 'bytes': downloads['downloads/google_open_buildings_163/163_buildings.csv.gz']['bytes'],
                              'note': 'downloaded 2026-11-06 because the town straddles the 45.0 E tile edge; gzip integrity checked with gzip -t; it adds 898 town footprints that tile 3d9 alone would have cut off at a straight line'}},
            'tile_index': 'https://openbuildings-public-dot-gweb-research.uw.r.appspot.com/public/tiles.geojson (used to find the tiles: 3d9 contains 45.01 E 10.44 N, 163 contains 44.95 E 10.44 N)',
            'command': "ogr2ogr -f GeoJSON <tile>.geojson /vsigzip/<tile>_buildings.csv.gz -oo GEOM_POSSIBLE_NAMES=geometry -oo KEEP_GEOM_COLUMNS=NO -s_srs EPSG:4326 -t_srs EPSG:32638 -spat 44.88 10.37 45.12 10.52 -select area_in_meters,confidence,full_plus_code -lco COORDINATE_PRECISION=1 -lco WRITE_BBOX=NO; the two parts are joined in prepare_data.py",
            'changes_from_source': 'cut to a 24 x 17 km box, reprojected to EPSG:32638, coordinates rounded to 0.1 m; no footprint added, removed or edited',
            'footprints_in_cutout': log['footprints'], 'from_tile_3d9': log['footprints_from_tile_3d9'], 'from_tile_163': log['footprints_from_tile_163'], 'repeated_plus_codes': log['repeated_plus_codes'],
            'imagery_date': 'not in the file; unknown',
            'licence': 'Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check https://sites.research.google/gr/open-buildings/ before republishing',
        },
        'osm': {
            'publisher': 'OpenStreetMap contributors',
            'licence': 'ODbL 1.0 (credit printed on the map)',
            'service': 'Overpass API, server overpass-api.de (the main server was at capacity on the first try and a mirror timed out; the third attempt worked)',
            'queried': log['osm_timestamp'],
            'query': '[out:json][timeout:120];(way["natural"="coastline"](10.34,44.86,10.54,45.14);way["highway"](10.34,44.86,10.54,45.14);way["man_made"~"pier|breakwater|groyne|quay"](10.34,44.86,10.54,45.14);way["harbour"](10.34,44.86,10.54,45.14););out geom;',
            'user_agent': '30DayMapChallenge-personal-script/1.0 (a browser-style user agent gets HTTP 406)',
            'ways_drawn': log['osm_ways'],
        },
        'gdal': ogr,
    },
    'results': {k: key[k] for k in ('footprints_in_cutout', 'footprints_in_frame', 'footprints_beyond_frame', 'town_footprints', 'town_footprints_in_frame', 'footprint_area_km2_in_frame',
                                    'median_footprint_m2_in_frame', 'sea_share_of_frame_pct', 'footprint_centres_in_sea', 'footprints_under_compass_rose')},
    'town': {'definition': 'the largest group of footprint centres linked within 150 m; next largest group has %d footprints' % log['next_largest_cluster'], 'centre_e_n_m': log['town_centre_e_n_m'],
             'extent_e_m': log['town_extent_e_m'], 'extent_n_m': log['town_extent_n_m'], 'note': 'used only for the counts; every footprint in the frame is drawn the same way'},
    'checks': [
        'both tiles were cut and joined; no plus code occurs twice in the joined cut-out',
        'tile 163 is a complete gzip (gzip -t); tile 3d9 equals the checksum recorded in the Ceerigaabo package',
        f"the sea mask was checked against the footprints: {key['footprint_centres_in_sea']} footprint centres in the frame (of {key['footprints_in_frame']:,}) fall in the sea, a median {key['sea_footprints_distance_to_coast_pier_or_breakwater_m']['median']:g} m and at most {key['sea_footprints_distance_to_coast_pier_or_breakwater_m']['max']:g} m from the nearest coastline, pier or breakwater, so they are in open water, not a shoreline mismatch; vessels or detection errors are plausible but were not checked",
        'the compass rose covers no footprint centre',
        'the plan window and the frame have the same scale in both directions (asserted)',
        'prepare_data.py reproduced berbera_buildings.geojson.gz and osm_utm38n.json.gz byte for byte and town.npz in content when run twice',
    ],
    'interpretation_limits': [
        'footprints are machine-detected from satellite imagery, not a survey or a cadastre; small ones may be sheds, and the date of the imagery is unknown',
        'the plan shows what exists in the data now; the vintage look should not be read as a historical map',
        "streets are drawn as OpenStreetMap lines (743 residential, 115 unclassified, 107 service, 79 track, 71 tertiary, 10 trunk ways in the box); OSM may lack streets or show planned ones, e.g. the grids of unbuilt streets north and south of the town are in OSM but have few or no footprints",
        'about 20 footprints (0.1% of those drawn) lie in open water, up to 0.7 km offshore; they are drawn as detected (probably vessels or detection errors, not checked)',
        'the frame is 9 x 7.9 km; the town and its harbour are inside it, scattered footprints further out are not drawn',
        'no place names are drawn; the only label is the sea, typed by hand',
    ],
    'not_checked': [
        'self-intersections and overlaps between footprints (no geometry library; the repeated-plus-code check found none)',
        'whether the Berbera footprints are complete: the source gives no coverage statement',
        'the Google Open Buildings licence text beyond the dataset page statement above',
        'playback or display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}, 'font': 'DejaVu Serif',
                    'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib; prepare_data.py also needs the GDAL command-line tools)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical PNGs, CSV and JSON (SHA-256 and size of all four compared); prepare_data.py reproduced the two derived data files byte for byte',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'downloads': downloads,
    'data_files': {str(p.relative_to(DATA)): rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(meta['downloads'])} downloads, {len(posting)} posting copies")
