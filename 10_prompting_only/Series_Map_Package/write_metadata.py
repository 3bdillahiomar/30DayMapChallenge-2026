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
LINKEDIN, FACEBOOK = ROOT.parent / 'day10_linkedin maps', ROOT.parent / 'day10_facebook maps'
STEM = 'Series_Map_Day10_PromptingOnly_v2'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Series_Map_Key_numbers_v2.json').read_text(encoding='utf-8'))
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
with open(ROOT / 'series.csv', encoding='utf-8', newline='') as fh:
    series = list(csv.DictReader(fh))
assert key['dpi'] == 300 and len(series) == 9 and len(log['thumbnails']) == 9
for r in series:                                                       # the thumbnails on record are the ones in data/
    t = log['thumbnails'][f"day{int(r['day']):02d}.png"]
    assert t['source'] == r['image_path_from_project_root'] and sha(DATA / 'thumbs' / f"day{int(r['day']):02d}.png") == t['thumbnail_sha256']
    assert t['source_size_px'] == [3600, 4200], r['day']
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 10: Prompting only',
    'title': 'Nine days, six places',
    'idea': "a map of the places the series visited (Days 1 to 9) with a thumbnail of each day's map; the user chose 'a map of this series' from a list of Day 10 options. Only the folder name 'Prompting only' was known; the official description of the theme was not read",
    'version_history': "version 1 (built 2026-11-07) also printed, on each card, the sentence that asked for that day's map; the user said the sentences were not needed, asked for the map to be recreated and the Day 10 maps deleted, and version 1 (its images, posting copies and two tables) was deleted the same day. Version 2 has no sentences",
    'sources': {
        'series_csv': {'file': 'series.csv', 'sha256': sha(ROOT / 'series.csv'), 'what': "one row per day: theme, a short title, the places and the final LinkedIn PNG (edit it to change what the map shows)"},
        'thumbnails': {'what': 'the nine final LinkedIn PNGs (3600 x 4200 px) resized to 1200 x 1400 px with Lanczos', 'sources': {k: {'source': v['source'], 'source_sha256': v['source_sha256']} for k, v in log['thumbnails'].items()}},
        'places': {'file': '../09_urban_rural/Built_Land_Package/data/urban_centres_mollweide.geojson', 'sha256': log['urban_centres_file_sha256'],
                   'method': "a place is the vertex mean of its GHSL urban-centre polygon (ESRI:54009), converted to lon/lat with gdaltransform; the layer spells Burco 'Burao' and Ceerigaabo 'Erigavo'; positions are approximate (about 1 to 2 km against the centres used in earlier packages)",
                   'positions': log['places']},
    },
    'method': {
        'map': f"no borders and no basemap: a dotted graticule every degree; equirectangular, true to scale along 10 degrees north, {key['km_per_inch']} km per inch, centred on {key['main_map_centre_lon_lat']} (lon, lat); badges are the day numbers on a ring around each place; dotted rings at 100, 200 and 300 km from Hargeisa; Mogadishu lies off the map to the south (great-circle {key['mogadishu_km_from_hargeisa']} km from Hargeisa) and is marked by an arrow and in a small overview of 12 x 12 degrees",
        'cells': 'two rows of five: the nine thumbnails (2.0 x 2.33 in each), each with its day badge, theme and a one-line title, and a tenth dashed cell for this map',
        'frame': {'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
        'choice_of_maps': "one map per day, chosen: Day 1 the Hargeisa schools map (version 4), Day 2 the Hargeisa roads map, Day 3 the Hargeisa buildings map (version 4), Day 4 the Mogadishu clusters still, Day 5 the Ceerigaabo viewshed, Day 6 the Berbera plan, Day 7 the sea of Berbera, Day 8 the Hargeisa metro, Day 9 the city-edge map version 2. Not shown: the Day 1 airports and runway maps, the Hargeisa and Mogadishu comparison, the Hargeisa viewshed, the Borama centres map, the built-land map and the place-names map",
    },
    'results': {'places': key['places'], 'places_and_days': key['days_at'], 'mogadishu_km_from_hargeisa': key['mogadishu_km_from_hargeisa']},
    'checks': [
        'every source PNG is 6:7 and 3600 x 4200 px (asserted) and its SHA-256 is recorded; the thumbnails rebuilt byte for byte',
        'make_map.py asserts that no map title contains a country name; the notes and labels were read: none does',
        'every cell title fits on one line (asserted); the notes fit inside the page (asserted)',
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs, CSV and JSON; the 300 dpi PNG was also identical after the thumbnails were rebuilt',
    ],
    'interpretation_limits': [
        'one map per day is shown although some days have several (see method.choice_of_maps)',
        'a place used on several days carries several badges, so the badges are not counts of maps',
        'place positions are approximate',
        'the thumbnails are the final LinkedIn versions of 2026-11-07; if a poster is changed later, run prepare_data.py again',
    ],
    'not_checked': [
        "the user's review of version 2 and of the choice of one map per day",
        'the official wording of the Day 10 theme',
        'display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')},
                    'font': 'DejaVu Sans', 'gdal': 'gdaltransform from GDAL 3.13.1, used by prepare_data.py only', 'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs (SHA-256 of all four files compared); prepare_data.py was re-run and rebuilt the nine thumbnails byte for byte',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'inputs': {'series.csv': rec(ROOT / 'series.csv')},
    'data_files': {str(p.relative_to(DATA)): rec(p) for p in sorted(DATA.rglob('*')) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(posting)} posting copies")
