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
STEM = 'London_Thames_Day07_10MinuteMap_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'London_Thames_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log.json').read_text())
tl = log['through_london']
assert key['dpi'] == 300 and key['river_km'] == tl['length_km'] and log['connected_parts'] == 1
for name, want in log['inputs_sha256'].items():
    p = DL / 'osm_overpass' / name if name == 'thames.json' else INP / name
    assert sha(p) == want, name
published_km = round(42 * 1.609344, 2)
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 7: 10-minute map (a second Day 7 map, made for London after the Berbera sea map)',
    'title': 'The Thames',
    'idea': "one layer: the River Thames alone, inside the Greater London outline; the user picked it from a short list of London ideas (the Thames, as the simplest and safest)",
    'sources': {
        'river': {'publisher': 'OpenStreetMap contributors via the Overpass API', 'licence': 'ODbL 1.0 (credit printed on the map)', 'file': 'downloads/osm_overpass/thames.json', 'sha256': log['inputs_sha256']['thames.json'],
                  'request': 'downloads/osm_overpass/request.txt and query.txt: all ways with a waterway tag and the name "River Thames" in a box around the outline (south 51.259, west -0.536, north 51.718, east 0.361); server overpass-api.de',
                  'result': f"{log['ways']} ways, all waterway=river, {log['vertices']} vertices; OSM base timestamp {log['osm_base_timestamp']}"},
        'outline': {'publisher': 'Greater London Authority', 'files': 'inputs/London_GLA_Boundary.(shp|shx|dbf|prj), a copy of Downloads/London GIS (not changed); one polygon in EPSG:27700, 10,921 vertices, extent E 503,568 to 561,958, N 155,851 to 200,934',
                    'sha256': {k: v for k, v in log['inputs_sha256'].items() if k.startswith('London')},
                    'origin': 'the file metadata names the working path of a GLA team and Ordnance Survey Boundary-Line, October 2019; the credit printed on the map ("contains OS data © Crown copyright and database right") is the usual one for that product but was not read from the file',
                    'licence': 'not stated in the file; Ordnance Survey Boundary-Line is published under the Open Government Licence, to be checked before reuse'},
    },
    'method': {
        'projection': 'all vertices were converted from lon/lat to British National Grid (EPSG:27700) with gdaltransform',
        'graph': 'the 149 ways were joined into one graph by their OpenStreetMap node ids (one connected network, asserted)',
        'main_channel': 'the shortest path from the westmost to the eastmost vertex; where the river splits around islands only the shorter channel is kept',
        'through_london': "the part of the main channel between the first and the last vertex that lies inside the outline (point-in-polygon test on vertices); the river lies within a few tens of metres of the outline boundary in places, so the strict inside-only length (66.5 km) is not used",
        'numbers': 'the length is the sum of straight segments between vertices; the straight line is between the entry and exit vertices',
        'frame': {'crs': 'EPSG:27700', 'km_per_inch': key['km_per_inch'], 'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
    },
    'results': {'river_km_through_london': tl['length_km'], 'straight_line_km': tl['straight_line_km'], 'ratio': tl['ratio'], 'entry': log['entry_leave']['entry_lon_lat'], 'exit': log['entry_leave']['exit_lon_lat'],
                'max_m_outside_the_polygon': tl['max_m_outside_the_polygon'], 'km_with_an_end_outside_the_polygon': tl['km_with_an_end_outside_the_polygon'],
                'strict_inside_only_main_channel_km': 66.5, 'all_ways_inside_outline_km_incl_side_channels': log['all_ways_length_inside_outline_km']},
    'comparison': {'figure': f"about 42 miles (= {published_km} km, my conversion) through Greater London from Hampton to Dartford Creek, from a web search on 2026-11-07 that returned a London Biodiversity Partnership tidal Thames document (https://www.lbp.org.uk/02audit_pdfs/11_tidalthames.pdf); the document itself was not opened",
                   'difference': f"the map's {tl['length_km']} km is {100 * (tl['length_km'] / published_km - 1):.1f}% higher",
                   'other_figure': 'an older Britannica kids article gave 25 miles (40 km); it is not used because its stretch is not defined'},
    'checks': [
        'the river is one connected network and the drawn line has the logged length (asserted)',
        f"between entry and exit the river lies at most {tl['max_m_outside_the_polygon']} m outside the outline polygon, and {tl['km_with_an_end_outside_the_polygon']} km of the path has a vertex outside it",
        "the entry (-0.378 E, 51.408 N) and exit (0.224 E, 51.482 N) were read as being near Hampton and Dartford Creek from their coordinates only; not checked on a map",
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs and JSON, and equal the posting copies; prepare_data.py reproduced its three data files byte for byte',
    ],
    'interpretation_limits': [
        'the length is the centreline of OpenStreetMap lines, which generalise curves; it is not the navigable channel or an official measurement',
        'the entry and exit depend on a vertex test against the outline, which follows the river closely',
        'side channels around islands are left out; the shortest path may pick a side channel in places',
        'the river outside the outline (upstream of the entry, downstream of the exit) is not drawn',
        'OpenStreetMap is edited continuously: a later query may give a slightly different length',
    ],
    'not_checked': ['the length against an official source (one web-found figure only, not opened)', 'the licence of the outline file', 'display on LinkedIn and Facebook'],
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
