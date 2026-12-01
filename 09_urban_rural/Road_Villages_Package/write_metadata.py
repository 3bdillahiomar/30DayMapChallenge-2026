"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import csv, hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-09'
ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
LINKEDIN, FACEBOOK = ROOT.parent / 'road_villages_linkedin maps', ROOT.parent / 'road_villages_facebook maps'
STEM = 'Road_Villages_Day09_UrbanRural_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Road_Villages_Key_numbers.json').read_text(encoding='utf-8'))
log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
assert key['dpi'] == 300 and key['buildings_outside_cities'] == log['outside_the_cities'] and key['land_sample'] == log['land_sample']
assert abs(key['buildings_pct_near_main_road'] + key['buildings_pct_near_other_road_only'] + key['buildings_pct_far_from_every_road'] - 100) < 0.01
with open(OUT / 'Road_Villages_Sensitivity.csv', encoding='utf-8') as fh:
    sens = list(csv.DictReader(fh))
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}_600dpi.png',)), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)
ce = ROOT.parent / 'City_Edge_Package' / 'data'
ratios = [float(r['ratio']) for r in sens if r['near_m'] == '400']
meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 9: Urban-rural',
    'title': 'Villages follow the road',
    'idea': 'in the corridor between Hargeisa and Berbera, how many buildings stand within a short walk (400 m) of the main road, compared with how much of the land does? Roads that join places are compared the same way.',
    'sources': {
        'buildings': {'publisher': 'Google Research, Open Buildings v3', 'tiles': {k: {'sha256': v} for k, v in log['tiles_sha256'].items()},
                      'files': 'the two raw tiles kept in ../../06_vintage/Berbera_Plan_Package/downloads/ (163 for Hargeisa and the west of Berbera, 3d9 for the east of Berbera; the boundary is 45.0 E)',
                      'licence': 'Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; the user has not confirmed the licence; check https://sites.research.google/gr/open-buildings/ before republishing'},
        'roads': {'publisher': 'OpenStreetMap contributors', 'licence': 'ODbL 1.0', 'file': log['roads_file'], 'sha256': log['roads_sha256'],
                  'note': 'the file is outside the package (a folder beside the project folder; override with SOM_ROADS) and is not copied here'},
        'city_centres_and_radii': {'files': '../City_Edge_Package/data/hargeisa.npz and berbera.npz (version 1 of the city-edge map)', 'sha256': {n: sha(ce / n) for n in ('hargeisa.npz', 'berbera.npz')},
                                   'rule': 'centre = median position of the city footprints; radius = the distance that holds 99 in 100 of them'},
    },
    'method': {
        'corridor': f"the rectangle whose long side joins the two city centres ({key['corridor_km'][0]} km) with a half-width of 25 km; the map is drawn turned so that the corridor runs left to right (north points up and to the right, bearing {key['corridor_bearing_deg']} degrees)",
        'excluded': f"the two cities: every footprint within {log['corridor']['city_edge_radius_m']['Hargeisa'] / 1000:.1f} km of the Hargeisa centre and {log['corridor']['city_edge_radius_m']['Berbera'] / 1000:.1f} km of the Berbera centre; {key['buildings_in_cities_not_counted']:,} footprints are drawn in stone colour and not counted, {key['buildings_outside_cities']:,} are counted",
        'buildings': "Google's own latitude and longitude of each footprint converted to EPSG:32638; a footprint repeated in the two tiles (same plus code) is kept once",
        'roads': 'main roads = OSM highway trunk, primary, secondary, tertiary and their links; roads joining places = the main roads plus unclassified, track and road; streets (residential, service, living_street) are kept apart and NOT counted as roads in the headline because mappers draw them where the buildings already are; paths, steps, footways and planned roads are in no group',
        'distance': 'each road line is cut into points 25 m apart; a building\'s distance is to the nearest such point (right to about 12 m); distances beyond 4 km are recorded as 4 km',
        'land': f"{key['land_sample']:,} random points over the corridor outside the two cities (seed {log['seed']}) give the share of the land within each distance; standard error of the headline land share {key['main_road']['land_pct_standard_error']} points",
        'near': '400 m = 5 minutes on foot at 80 m a minute (the Day 8 rule), a straight line',
        'zoom': key['zoom']['rule'],
        'frame': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; light palette of Day 7 and Day 8 version 2',
    },
    'results': {k: key[k] for k in ('buildings_outside_cities', 'buildings_pct_near_main_road', 'buildings_pct_near_other_road_only', 'buildings_pct_far_from_every_road', 'main_road', 'roads_joining_places', 'with_village_streets',
                                    'buildings_pct_2km_or_more_from_a_main_road', 'median_distance_to_main_road_m', 'zoom')},
    'sensitivity': {'file': 'outputs/Road_Villages_Sensitivity.csv (corridor half-width 10, 15, 20, 25 km; near = 200, 400, 800 m)', 'main_road_ratio_at_400m_across_half_widths': ratios,
                    'shares_by_distance': 'outputs/Road_Villages_Shares.csv'},
    'checks': [
        'the binned nearest-road distance was compared with a brute-force calculation for 400 random buildings on the earlier Hargeisa to Burco run: the largest difference was 0.13 m',
        'the three building classes (near the main road, near another road or track only, far from every road) add to 100% (asserted)',
        'the number of buildings counted equals the number in prepare_log.json (asserted)',
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs, CSVs and JSON (SHA-256 compared)',
        'the 300 dpi render was looked at in full',
    ],
    'interpretation_limits': [
        'a road that is not in OpenStreetMap looks like empty land, and roads are often mapped from the buildings seen in imagery, so part of the link between buildings and roads is built into the data',
        'a building far from a mapped road may stand on an unmapped track; a mapped track may no longer be used',
        'village streets are excluded from the headline on purpose; with them counted the share near a road is higher (see with_village_streets), which shows how much the choice matters',
        'the comparison is with random spots in the corridor, which is not the same as asking where a village could have been built (water, slopes and land use are not considered)',
        'footprints are machine-detected, not a survey; the imagery date is unknown; small buildings may be missing or may be sheds',
        'the answer is for this one corridor and these roads; another corridor would give other numbers (the earlier Hargeisa to Burco run gave a smaller ratio for the main road)',
        'distances are straight lines, not walking routes',
    ],
    'not_checked': ['the roads against another source or the ground', 'the footprints against a survey', 'whether the tertiary roads that count as main roads are really main roads on the ground', 'colour-blind legibility of the teal, ochre and terracotta dots', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')},
                    'gdal': 'ogr2ogr and gdaltransform from GDAL 3.13.1, used by prepare_data.py only', 'font': 'DejaVu Sans'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs; prepare_data.py was run more than once on the same inputs, but its outputs were not compared byte for byte',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(posting)} posting copies")
