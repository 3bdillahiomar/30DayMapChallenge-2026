"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA, DL, INP = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads', ROOT / 'inputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'day7_linkedin maps', ROOT.parent / 'day7_facebook maps'
STEM = 'London_Cycle_Hire_Day07_10MinuteMap_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'London_Cycle_Hire_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log.json').read_text())
assert key['dpi'] == 300 and key['docking_stations'] == log['docking_stations'] and log['outside_the_outline'] == 0
for name, want in log['inputs_sha256'].items():
    assert sha((DL / 'osm_overpass' / name) if name == 'bikes.json' else (INP / name)) == want, name
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)
sh = log['share_of_outline_area_within_m']

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 7: 10-minute map (a second Day 7 map for London, made after the Thames map; the user picked this idea from the London list)',
    'title': 'Where cycle hire stops',
    'idea': "the docking stations of London's public cycle hire as dots, how much of Greater London lies within a 10-minute walk (800 m) of one, and a ring that holds every station",
    'sources': {
        'docking_stations': {'publisher': 'OpenStreetMap contributors via the Overpass API', 'licence': 'ODbL 1.0 (credit printed on the map)', 'file': 'downloads/osm_overpass/bikes.json', 'sha256': log['inputs_sha256']['bikes.json'],
                             'request': 'downloads/osm_overpass/request.txt and query.txt: nodes and ways with amenity=bicycle_rental in a box around London (south 51.259, west -0.536, north 51.718, east 0.361); server overpass-api.de',
                             'result': f"{log['bike_rental_elements_all_schemes']} bike-rental elements of all schemes; OSM base timestamp {log['osm_base_timestamp']}",
                             'selection': f"the {log['docking_stations']} elements tagged network=tfl_cycle_hire (operator Serco, brand Santander Cycles in the tags; all bicycle_rental=docking_station): {log['as_nodes']} nodes and {log['as_ways_placed_at_their_centre']} ways placed at their centre. Left out: {log['other_elements_left_out']}"},
        'outline': {'publisher': 'Greater London Authority', 'files': 'inputs/London_GLA_Boundary.(shp|shx|dbf|prj), a copy of Downloads/London GIS (not changed); the same file as in ../London_Thames_Package',
                    'sha256': {k: v for k, v in log['inputs_sha256'].items() if k.startswith('London')},
                    'origin': 'the file metadata names Ordnance Survey Boundary-Line, October 2019; the credit printed on the map is the usual one for that product but was not read from the file',
                    'licence': 'not stated in the file; Ordnance Survey Boundary-Line is published under the Open Government Licence, to be checked before reuse'},
    },
    'method': {
        'projection': 'positions converted from lon/lat to British National Grid (EPSG:27700) with gdaltransform',
        'coverage': f"a 100 m grid over the outline; each cell centre inside the outline takes its straight-line distance to the nearest station; the share is of cells (area {log['outline_area_km2_on_the_grid']} km2); 800 m = 10 minutes at 80 m a minute",
        'middle_and_ring': "the middle of the scheme is the median easting and northing of the stations; the dashed ring is drawn at the distance of the farthest station from it",
        'frame': {'crs': 'EPSG:27700', 'km_per_inch': key['km_per_inch'], 'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
    },
    'results': {'docking_stations': log['docking_stations'], 'share_of_outline_area_within_m_pct': sh, 'middle_e_n_m': log['centre_of_docks_e_n_m'], 'radius_from_middle_km': log['radius_from_centre_km'],
                'share_of_docks_within_5km_of_middle_pct': log['share_of_docks_within_5km_of_centre_pct'], 'outline_reaches_km_from_middle': log['outline_farthest_vertex_from_centre_km'],
                'capacity_tag': log['capacity_tag']},
    'checks': [
        'all 805 stations lie inside the outline (0 outside); the ring radius equals the farthest station from the middle (asserted in make_map.py)',
        'only one pair of stations shares a position within 10 m; kept as in the data',
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs and JSON, and equal the posting copies; prepare_data.py reproduced its three data files byte for byte',
    ],
    'interpretation_limits': [
        'the walk is a straight line: streets, the river and barriers are ignored, so real walks are longer and the 9% is an upper bound',
        "the share is of the outline's whole area, parks, water and industrial land included; it is not a share of people or homes",
        "the station list is what OpenStreetMap holds on the query date, not the operator's list; it can lag changes (new, moved or closed docks)",
        'other hire schemes (Beryl, Brompton, Lime and dockless bays) are left out on purpose; two points tagged TfL or Transport for London under other network values were also left out',
        "capacity is tagged on only 689 of 805 stations (sum 17,306), so docking-point totals are not given",
        'the ring is centred on the median of the stations; another definition of the middle would move it',
    ],
    'not_checked': ["the station count against the operator's or Transport for London's own list", 'the licence of the outline file', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')},
                    'font': 'DejaVu Sans', 'gdal': 'gdaltransform and ogr2ogr from GDAL 3.13.1, used by prepare_data.py only', 'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs (SHA-256 compared); prepare_data.py reproduced its data files byte for byte',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'inputs': {p.name: rec(p) for p in sorted(INP.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'downloads': {str(p.relative_to(DL)): rec(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.name != '.DS_Store'},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(meta['downloads'])} downloads, {len(posting)} posting copies")
