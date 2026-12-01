"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
LINKEDIN, FACEBOOK = ROOT.parent / 'undersea_cables_linkedin maps' / 'older versions', ROOT.parent / 'undersea_cables_facebook maps' / 'older versions'
STEM = 'Undersea_Cables_Day07_10MinuteMap_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Undersea_Cables_Key_numbers.json').read_text(encoding='utf-8'))
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
assert key['dpi'] == 300 and key['cable_systems'] == log['cable_systems'] and key['gate_systems'] == log['systems_with_a_route_point_inside_box']['gate']
for name, want in log['inputs_sha256'].items():
    assert sha((DL / 'natural_earth' / name) if name.startswith('ne_') else (DL / 'telegeography' / name)) == want, name
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 7: 10-minute map (a global map after the London maps)',
    'title': 'Undersea cables',
    'idea': "the world's undersea cable systems and landing points, and one narrow gate (the southern end of the Red Sea) that 16 of the systems share, with a zoom on it",
    'licence_decision': "THE CABLE DATA IS NOT OPEN. The user asked for open data; a search found no dataset of undersea cables under CC BY, ODbL or CC0 (OpenStreetMap holds only 195 submarine-cable ways, Wikidata has 179 cable items of which one has a coordinate, and TeleGeography's data is non-commercial). Asked to choose, the user decided to use TeleGeography's data anyway, for a personal, non-commercial post, with credit. That is what this map does; the licence terms were not found in the files and were not confirmed.",
    'sources': {
        'cables_and_landing_points': {
            'publisher': "TeleGeography, Submarine Cable Map (https://www.submarinecablemap.com/)", 'licence': 'non-commercial use only; terms not confirmed (no licence text in the files or on the pages fetched); NOT open data',
            'files': 'downloads/telegeography/cable-geo.json, landing-point-geo.json and all.json, fetched 2026-11-07 from the site\'s public api/v3 endpoints (see request.txt there; the files were last modified on the server 2026-11-05)',
            'sha256': {k: v for k, v in log['inputs_sha256'].items() if not k.startswith('ne_')},
            'content': f"{log['cable_systems']} cable systems as {log['cable_line_features']} line features ({log['cable_line_parts']} parts, {log['route_vertices']:,} vertices) and {log['landing_points']:,} landing points ({log['landing_points_to_be_determined']} marked to be determined); the routes are stylised and the data includes cables not yet in service (the files carry no in-service status)",
            'redistribution': 'do not redistribute downloads/telegeography/ or the data/ arrays derived from it'},
        'land': {'publisher': 'Natural Earth', 'licence': 'public domain (from general knowledge; the terms page was not fetched)', 'file': 'downloads/natural_earth/ne_50m_land.geojson', 'sha256': log['inputs_sha256']['ne_50m_land.geojson'],
                 'source': 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson, fetched 2026-11-07'},
    },
    'method': {
        'projection': 'Equal Earth (Savric, Patterson and Jenny 2018; formula implemented in make_map.py), cropped to 58 degrees south to 84 degrees north; the zoom is an equirectangular window (27 to 71 E, 4 to 26.4 N) true to scale along 15.2 degrees north',
        'gate': f"a cable system counts as passing through the gate if at least one vertex of its drawn route lies inside the box {key['gate_box_lon_lat']} (lon_min, lat_min, lon_max, lat_max); {key['gate_systems']} systems do; no landing point lies inside the box",
        'gate_systems': key['gate_system_names'],
        'boxes_checked': key['systems_with_a_route_point_inside_box'],
        'frame': {'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
        'labels': "the only typed labels are the sea names 'Red Sea', 'Gulf of Aden' and 'Arabian Sea' in the zoom; no country or place names are drawn; no borders are drawn",
    },
    'results': {'cable_systems': key['cable_systems'], 'landing_points': key['landing_points'], 'gate_systems': key['gate_systems'], 'gate_system_names': key['gate_system_names'],
                'systems_with_a_route_point_inside_box': key['systems_with_a_route_point_inside_box']},
    'checks': [
        'the geometry and the list hold the same 713 cable ids (asserted); no line jumps across the antimeridian (asserted)',
        'the 16 gate systems are well-known Red Sea routes by their names (2Africa, SeaMeWe-4/5/6, EIG, AAE-1, FALCON, IMEWE, EASSy, SEACOM and others); no landing point lies inside the gate box (open sea)',
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs and JSON, and equal the posting copies; prepare_data.py reproduced its four data files byte for byte',
    ],
    'interpretation_limits': [
        "the routes are stylised: they show which seas a cable crosses, not its exact path; the gate count is therefore 'about 16'",
        'the data includes planned and under-construction cables; 713 is not a count of cables in service',
        'a cable system is counted once however many line parts it has; systems differ greatly in length and capacity, so counts say nothing about traffic',
        "16 of 713 is about 2% of systems: the gate is notable for being narrow and shared, not for holding most cables",
    ],
    'not_checked': ["the cable list against the operators' lists or another map", "TeleGeography's licence terms", 'the Natural Earth terms', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')},
                    'font': 'DejaVu Sans', 'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib); prepare_data.py needs only numpy and no GDAL'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs (SHA-256 compared); prepare_data.py reproduced its data files byte for byte',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'downloads': {str(p.relative_to(DL)): rec(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.name != '.DS_Store'},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store' and '_v2' not in p.name and '_v3' not in p.name},      # version 1's own files only
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(meta['downloads'])} downloads, {len(posting)} posting copies")
