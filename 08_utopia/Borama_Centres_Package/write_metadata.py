"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-06'
ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
LINKEDIN, FACEBOOK = ROOT.parent / 'day8_linkedin maps', ROOT.parent / 'day8_facebook maps'
STEM = 'Borama_Centres_Day08_Utopia_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Borama_Centres_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log.json').read_text())
assert key['dpi'] == 300
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 8: Utopia',
    'title': 'The 15 centres of Borama',
    'idea': "a thought experiment: if every neighbourhood of Borama had a centre (a school, a clinic and a market), where would 15 centres go so that almost everyone lives close to one? The centres are imaginary; nothing on the map is a real facility or a plan",
    'source': {
        'publisher': 'Google Research, Open Buildings v3',
        'tile': 'S2 level-4 tile 163 (https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/163_buildings.csv.gz, 327.8 MB), the file downloaded on 2026-11-06 for the Day 6 Berbera package; it is not copied here: prepare_data.py reads it from ../../06_vintage/Berbera_Plan_Package/downloads/google_open_buildings_163/ and asserts its SHA-256',
        'tile_sha256': log['tile_sha256'],
        'tile_found_with': 'https://openbuildings-public-dot-gweb-research.uw.r.appspot.com/public/tiles.geojson (tile 163 contains 43.18 E 9.94 N)',
        'command': 'ogr2ogr -f GeoJSON area.geojson /vsigzip/163_buildings.csv.gz -oo GEOM_POSSIBLE_NAMES=geometry -oo KEEP_GEOM_COLUMNS=NO -s_srs EPSG:4326 -t_srs EPSG:32638 -spat 43.05 9.80 43.35 10.05 -select area_in_meters,confidence,full_plus_code -lco COORDINATE_PRECISION=1 -lco WRITE_BBOX=NO; then gzip (mtime 0)',
        'changes_from_source': 'cut to a 33 x 28 km box, reprojected to EPSG:32638, coordinates rounded to 0.1 m; no footprint added, removed or edited',
        'footprints_in_cutout': log['footprints_in_cutout'], 'repeated_plus_codes': log['repeated_plus_codes'],
        'imagery_date': 'not in the file; unknown',
        'licence': 'Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check https://sites.research.google/gr/open-buildings/ before republishing',
        'which_town': f"identified by its coordinates only: the largest group of footprints in the box centres on {log['town_centre_lon_lat'][1]} N, {log['town_centre_lon_lat'][0]} E; not checked against a place list or a boundary",
    },
    'town': {'definition': f"the largest group of footprint centres linked within 150 m: {log['town_footprints']:,} footprints; the next largest group has {log['next_largest_cluster']}",
             'extent_e_m': log['town_extent_e_m'], 'extent_n_m': log['town_extent_n_m'], 'footprints_outside_the_town_in_the_frame': key['footprints_outside_town_in_frame']},
    'method': {
        'centres': f"k-means (k = {key['centres']}, k-means++ starts, 30 iterations) on the {key['town_buildings']:,} town building positions (centre of each footprint's bounding box); best of 12 starts by within-cluster sum of squares; seed {key['seed']} + 1000 k + start; each centre is then moved to the nearest building, so a centre sits at a building",
        'walk': 'straight-line distance from each building to its nearest centre; 80 m a minute, so 5 minutes = 400 m and 10 minutes = 800 m; streets, walls, hills and land ownership are ignored',
        'curve': 'the same method for 1 to 40 centres, best of 3 starts each (outputs/Borama_Centres_Curve.csv)',
        'glass': 'a raster of 8 m cells: each cell belongs to its nearest centre; the glass is cut to the built-up area (cells within about 90 to 150 m of a town building, from a blur of the occupied cells); brightness 1.0 within 400 m, 0.62 within 800 m, 0.30 beyond; neighbouring cells get different colours from a six-colour palette by greedy graph colouring; lead lines are the cell borders',
        'frame': {'crs': 'EPSG:32638', 'e_m': key['frame_e_m'], 'n_m': key['frame_n_m'], 'width_m': 8400, 'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
        'numbering': 'centres are numbered 1 to 15 by the number of buildings they serve, most first',
    },
    'results': {k: key[k] for k in ('town_buildings', 'centres', 'mean_walk_m', 'median_walk_m', 'p90_walk_m', 'max_walk_m', 'share_within_400m_pct', 'share_within_800m_pct', 'share_beyond_800m_pct',
                                    'one_centre_mean_walk_m', 'buildings_per_centre')},
    'earlier_quick_test': 'the numbers quoted when the idea was proposed (98% within 800 m, 57% within 400 m, mean 373 m) came from a quick k-means test with centres at the cluster means and one start; the final centres are moved onto buildings and the best of 12 starts is kept, giving 97.7% within 800 m, 61.8% within 400 m and a mean of 366 m',
    'checks': [
        'the whole town lies inside the frame (asserted)',
        'every town building is assigned to exactly one centre; the buildings per centre add up to the town total',
        f"the chart and the number box cover {key['buildings_under_chart'] + key['buildings_under_number_box']} town buildings (stated on the map)",
        'two consecutive runs gave byte-identical PNGs, CSVs and JSON; prepare_data.py reproduced the footprint file byte for byte',
    ],
    'interpretation_limits': [
        'the centres are imaginary and are not a plan: a real plan would use roads, land ownership, existing facilities and where people actually live',
        'distances are straight lines and ignore streets, walls, hills and rivers; real walks are longer',
        'buildings stand for people: a building is counted once whatever its size or use, so the shares are shares of buildings, not of residents',
        'footprints are machine-detected from satellite imagery, not a survey or a cadastre; small ones may be sheds, and the imagery date is unknown',
        'k-means gives a good answer, not the best possible one; other starts give slightly different centres',
        'the glass is cut to the built-up area, so the empty ground between the neighbourhoods carries no colour; the cell of centre 11 is a thin sliver on the edge of town because its centre is an outlying building',
    ],
    'not_checked': [
        'that the cluster is Borama beyond its coordinates',
        'self-intersections and overlaps between footprints (no geometry library available)',
        'playback or display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}, 'font': 'DejaVu Sans',
                    'gdal': 'ogr2ogr and gdaltransform from GDAL 3.13.1, used by prepare_data.py only',
                    'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs (SHA-256 and size of all six files compared)',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(posting)} posting copies")
