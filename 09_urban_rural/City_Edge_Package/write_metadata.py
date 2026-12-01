"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import csv, hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
LINKEDIN, FACEBOOK = ROOT.parent / 'day9_linkedin maps', ROOT.parent / 'day9_facebook maps'
STEM = 'City_Edge_Day09_UrbanRural_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'City_Edge_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log.json').read_text())
assert key['dpi'] == 300 and key['order'] == ['Hargeisa', 'Borama', 'Berbera']
with open(OUT / 'City_Edge_Sensitivity.csv', encoding='utf-8') as fh:
    sens = {r['city']: r for r in csv.DictReader(fh)}
for c in key['order']:                                                      # the logged and the mapped city agree
    assert log['cities'][c]['city_footprints'] == key['cities'][c]['city_buildings']
    assert log['cities'][c]['shift_from_seed_m'] == [0, 0], c
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)
cities = key['cities']

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 9: Urban-rural (second map; the first is ../Built_Land_Package)',
    'title': 'Where does the city end?',
    'idea': 'three cities at one scale: how far from the middle of the city do the buildings reach, and how many stand outside the city altogether? The user chose this idea (option 2) after asking for something other than the built-land map',
    'sources': {
        'footprints': {
            'publisher': 'Google Research, Open Buildings v3',
            'tiles': {
                '163': {'url': 'https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/163_buildings.csv.gz', 'bytes': 327760975, 'sha256': log['tiles_sha256']['163']},
                '3d9': {'url': 'https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/3d9_buildings.csv.gz', 'bytes': 47728534, 'sha256': log['tiles_sha256']['3d9']},
            },
            'where': "the files downloaded on 2026-11-06 for the Day 6 Berbera package; they are not copied here: prepare_data.py reads them from ../../06_vintage/Berbera_Plan_Package/downloads/ and asserts their SHA-256 (the same checksums are recorded in that package)",
            'tile_index': 'the tile index in the same downloads folder (sha256 asserted) shows that the boxes of Hargeisa and Borama touch only tile 163 and the box of Berbera touches tiles 163 and 3d9',
            'command': "ogr2ogr -f GeoJSON out.geojson /vsigzip/<tile>.csv.gz -oo GEOM_POSSIBLE_NAMES=geometry -oo KEEP_GEOM_COLUMNS=NO -s_srs EPSG:4326 -t_srs EPSG:32638 -spat <lon_min> <lat_min> <lon_max> <lat_max> -select area_in_meters,confidence,full_plus_code -lco COORDINATE_PRECISION=1 -lco WRITE_BBOX=NO; tile 163 once with the union of the three boxes (lon "
                       f"{log['tile_163_union_box'][0]} to {log['tile_163_union_box'][2]}, lat {log['tile_163_union_box'][1]} to {log['tile_163_union_box'][3]}), tile 3d9 once with the Berbera box",
            'changes_from_source': "cut to a square of +-14 km around a seed point per city (EPSG:32638); reprojected; coordinates rounded to 0.1 m; the 11 footprints in Hargeisa whose plus code was repeated were dropped after the first; nothing else added, removed or edited",
            'imagery_date': 'not in the file; unknown',
            'licence': 'Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check https://sites.research.google/gr/open-buildings/ before republishing (not confirmed by the user)',
        },
    },
    'cities': {c: {k: v for k, v in log['cities'][c].items()} for c in key['order']},
    'method': {
        'why_not_the_earlier_files': "the Day 3 to 8 files were cut for other purposes: the Berbera cut-out reaches only about 7 km from its centre, and the Hargeisa file (190,035 footprints) has fewer footprints than the same-rule cut (194,484 in the +-14 km square); the reason was not investigated. Cutting all three cities from the raw tiles with one rule makes the comparison fair",
        'seeds': 'the seed points are the centres already found for Days 6, 8 and 8b (the median of each city\'s building positions); after the new cut the centres came out at the same coordinates (shift 0 m for all three)',
        'position': "each building is its footprint's bounding-box centre",
        'city': 'the largest group of building positions linked by chains of gaps shorter than 150 m (union-find on a grid); counts 177,306 / 30,145 / 15,185 (Hargeisa, Borama, Berbera); the next-largest groups have 1,549 / 274 / 946. 100 m and 250 m are used only as a sensitivity test',
        'centre': "the median easting and northing of the city's building positions; it is the middle of the buildings, not an official centre",
        'distance': 'straight line in EPSG:32638 from the centre to each building position; only buildings within 12 km are counted (all three +-14 km squares contain the whole 12 km circle; asserted)',
        'half_way': 'the median distance of those buildings (P50)',
        'city_edge': "the 99th percentile of the distances of the city's buildings (the largest group): 99 in 100 of them are inside that ring",
        'outside_the_city': 'buildings within 12 km that are not in the largest group: villages, scattered homes and neighbourhoods separated by gaps of 150 m or more',
        'discs': f"each circle is {key['radius_km']:.0f} km in radius at {key['km_per_inch']} km per inch (the same for all three); cells are {key['cell_m']:.0f} m (one hectare) and show the number of building positions in the cell; classes 1-2, 3-7, 8-19, 20-39, 40+; rings at 2, 5 and 10 km are dotted",
        'chart': 'the share of buildings within a distance of the centre, from 0 to 12 km in 50 m steps; the dot is the half-way distance, the diamond the city edge',
        'frame': {'crs': 'EPSG:32638', 'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
    },
    'results': {c: {k: cities[c][k] for k in ('buildings_within_12km', 'city_buildings', 'half_way_km', 'city_edge_km', 'outside_city_pct', 'share_pct', 'densest_square_half_way_km')} for c in key['order']},
    'sensitivity': {c: dict(sens[c]) for c in key['order']},
    'checks': [
        "the tile index lists only the expected tiles for each box (asserted); the +-14 km square of each city lies inside its lon/lat box (asserted); the new centres equal the seeds",
        'the city counts for Borama (30,145) and Berbera (15,185) equal those of the Day 8 and Day 6 packages, and the Hargeisa count is 10 lower (177,306 against 177,316) only because 11 footprints with repeated plus codes were dropped',
        'no building of the city lies beyond 12 km from its centre (asserted), so the 12 km circle holds the whole city',
        'the half-way distance changes by at most 0.17 km when the counting radius is moved between 8 and 14 km (Hargeisa 3.04 to 3.16, Borama 1.50 to 1.67, Berbera 1.13 to 1.15)',
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs, CSVs and JSON',
    ],
    'interpretation_limits': [
        "the centre is the middle of the buildings, not downtown: Hargeisa's densest 500 m square is 2.8 km from it, and measured from there the half-way distance would be 4.0 km instead of 3.1 km (Borama 1.7 against 1.6, Berbera 1.3 against 1.15)",
        'the city edge depends on the 150 m rule: with 250 m it would be 8.8, 4.4 and 3.9 km, with 100 m 6.6, 2.9 and 2.4 km (Hargeisa, Borama, Berbera); the half-way distance does not depend on it',
        'shares are of buildings within 12 km, so they depend on the counting radius; the half-way distance hardly does, but the distance holding 9 in 10 buildings does (Borama 4.1 km at 8 km, 7.0 km at 12 km), which is why it is not used',
        'a building is counted once whatever its size or use, so shares are of buildings, not of people, floor space or economic activity',
        'footprints are machine-detected from imagery of unknown date and may be missed, merged or invented differently in different cities; the 7%, 21% and 16% outside the city may partly reflect that (for example farm structures around Borama)',
        'Berbera lies on the coast: about half of its circle is sea, which has no buildings; the shares are not affected but the circle looks emptier than a land city would',
        'distances are straight lines; walls, hills, streets and the coast are ignored',
    ],
    'not_checked': [
        'the footprints against a survey, a second dataset or the ground',
        'the centres against local views of where each city centre is',
        'why the Day 3 Hargeisa file has fewer footprints than the same-rule cut',
        'the Google Open Buildings licence terms',
        'playback or display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}, 'font': 'DejaVu Sans',
                    'gdal': 'ogr2ogr and gdaltransform from GDAL 3.13.1, used by prepare_data.py only',
                    'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs (SHA-256 of all five files compared); prepare_data.py was run three times during the work (the first two before a coordinate-conversion bug in the log was fixed) and its final outputs were not re-run for a byte comparison',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(posting)} posting copies")
