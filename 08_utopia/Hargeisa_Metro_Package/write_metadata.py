"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import csv, hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
LINKEDIN, FACEBOOK = ROOT.parent / 'day8_linkedin maps', ROOT.parent / 'day8_facebook maps'
STEM = 'Hargeisa_Metro_Day08_Utopia_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Hargeisa_Metro_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log.json').read_text())
rail = json.loads((DL / 'osm_railway_check' / 'rail.json').read_text())
assert key['dpi'] == 300 and rail['elements'] == [], 'the key numbers must record 300 dpi, and the railway check must be empty'
assert key['city_buildings'] == log['city_footprints'] and key['footprints_outside_city'] == log['outside_the_city']
with open(OUT / 'Hargeisa_Metro_Stations.csv', encoding='utf-8') as fh:
    st = list(csv.DictReader(fh))
assert len(st) == key['stations'] + 3, 'the interchange appears on every line: 40 stations + 3 repeats of it'
by_code = {r['station_code']: int(r['buildings_nearest_to_it']) for r in st}            # the interchange row repeats once per line; count it once
assert len(by_code) == key['stations'] and sum(by_code.values()) == key['city_buildings'], 'the stations csv must account for every city building exactly once'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 8: Utopia',
    'title': 'A metro for Hargeisa',
    'idea': "a thought experiment: if Hargeisa had a metro with four lines crossing at one interchange, where would 40 stations go so that most buildings are within a 10-minute walk of one? The network is imaginary: nothing on the map is a plan, and OpenStreetMap shows no railway in or between Hargeisa and Berbera",
    'source': {
        'footprints': {
            'publisher': 'Google Research, Open Buildings v3',
            'file': f"data/hargeisa_buildings.geojson.gz: a copy of the Day 3 package's file ({log['footprints']:,} footprints, EPSG:32638); prepare_data.py asserts its SHA-256 against the original and does not change it",
            'sha256': log['source_sha256'],
            'origin': "see ../../03_polygons/Hargeisa_Buildings_Package/SOURCE_METADATA.json for the tile, the cut-out command and the changes from the source",
            'licence': 'Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; check https://sites.research.google/gr/open-buildings/ before republishing',
            'imagery_date': 'not in the file; unknown',
        },
        'berbera_point': f"the centre of Berbera's OpenStreetMap piers (44.9694 E, 10.4255 N; Day 7, Berbera_Sea_Package) converted to EPSG:32638 with gdaltransform: E {log['berbera_e_n_m'][0]}, N {log['berbera_e_n_m'][1]}; used only to point the dashed arm",
        'railway_check': {
            'publisher': 'OpenStreetMap contributors via the Overpass API', 'licence': 'ODbL 1.0',
            'file': 'downloads/osm_railway_check/rail.json (query in query.txt beside it)',
            'result': f"0 elements; OSM base timestamp {rail['osm3s']['timestamp_osm_base']}",
            'box': '9.30 to 10.70 N, 43.80 to 45.30 E',
            'tags_searched': 'railway (ways and nodes), disused:railway, abandoned:railway, historic=railway, and relations with route matching train or railway',
        },
    },
    'city': {'definition': f"the largest group of footprint centres linked within 150 m: {log['city_footprints']:,} footprints; the next largest group has {log['next_largest_cluster']:,}; the other {log['outside_the_city']:,} footprints in the file are drawn as grey context and not counted",
             'extent_e_m': log['city_extent_e_m'], 'extent_n_m': log['city_extent_n_m'], 'median_e_n_m': log['city_median_e_n_m']},
    'method': {
        'stations': f"k-means (k = {key['stations']}, k-means++ starts, 25 iterations) on the {key['city_buildings']:,} city building positions (centre of each footprint's bounding box); best of 6 starts by within-cluster sum of squares; seed {key['seed']} + 1000 k + start; each station is then moved to the nearest building, so a station sits at a building. 40 was chosen as four lines of about ten stations; it is not an optimum",
        'walk': 'straight-line distance from each building to its nearest station; 80 m a minute, so 5 minutes = 400 m and 10 minutes = 800 m; streets, walls, hills and land ownership are ignored',
        'curve': 'the same method for 10 to 60 stations in steps of 5, one start each, except 40 which is the final solution (outputs/Hargeisa_Metro_Curve.csv)',
        'lines': f"the interchange is the station nearest the median of the city's building positions. The other 39 stations are split by bearing from the interchange into 8 arms of 45 degrees (the turn of {key['arm_turn_degrees']} degrees leaves the thinnest arm with the most stations: {key['min_stations_on_an_arm']}). Each line is one arm, the interchange and the opposite arm. Within an arm the stations are ordered by trying every order and keeping the shortest path out from the interchange. Lines are drawn between consecutive stations with one bend, at multiples of 45 degrees; a line's length is the sum of straight distances between its stations, not of the drawn path",
        'berbera_arm': f"a dashed line from the station furthest towards Berbera along the bearing from the city's median point to the Berbera point ({key['berbera_bearing_deg']} degrees, {key['berbera_km']} km straight line); it is a direction, not a route",
        'frame': {'crs': 'EPSG:32638', 'e_m': key['frame_e_m'], 'n_m': key['frame_n_m'], 'width_m': 22000, 'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
        'colours': 'buildings white within 400 m of a station, blue-grey within 800 m, coral beyond; the faint amber glow marks the same two distances on a 40 m raster; line colours lilac, teal, amber and green',
        'numbering': 'stations are numbered line.position from one end of the line to the other (3.1 to 3.12 on line 3); C is the interchange, shared by all four lines',
    },
    'results': {k: key[k] for k in ('city_buildings', 'stations', 'lines', 'mean_walk_m', 'p90_walk_m', 'max_walk_m', 'share_within_400m_pct', 'share_within_800m_pct', 'share_beyond_800m_pct',
                                    'stations_per_line', 'line_km_straight', 'mean_hop_m', 'berbera_km', 'berbera_bearing_deg')},
    'checks': [
        'the whole city lies inside the frame (asserted)',
        'every station is on exactly one line, or on all four if it is the interchange (asserted); line lengths add up to the sum of the hops (asserted)',
        'every city building is assigned to its nearest station; the stations csv lists how many',
        f"the chart and the number box cover {key['city_buildings_under_chart'] + key['city_buildings_under_number_box']} city buildings (stated on the map)",
        'the chart point at 40 stations is the final solution, so the chart, the number box and the legend give the same 88.2% and 31.0%',
        'the OSM railway query returned no elements for the whole box between the two cities',
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs, CSVs and JSON',
    ],
    'interpretation_limits': [
        'the network is imaginary and not a plan: no cost, ridership, geology, land, existing roads or real engineering is considered',
        'distances are straight lines and ignore streets, walls, hills and riverbeds; real walks are longer, so 88% is an upper bound for a walk-to-station rule',
        'buildings stand for people: a building is counted once whatever its size or use, so the shares are shares of buildings, not of residents or trips',
        'footprints are machine-detected from satellite imagery, not a survey or a cadastre; small ones may be sheds, and the imagery date is unknown',
        'k-means gives a good answer, not the best possible one; other starts or another k give slightly different stations',
        'the longest straight walk to a station is 2.6 km (a building at the edge of the built-up area); 11.8% of buildings are beyond 800 m',
        'the dashed arm is a direction towards Berbera, 137 km straight line; no route, terrain or cost was assessed',
        'OpenStreetMap having no railway does not show that none was ever planned or built; it shows only what is mapped there',
    ],
    'not_checked': [
        "that the largest cluster is the whole urban area of Hargeisa (it is identified by size and the 150 m link only; not checked against a boundary)",
        'self-intersections and overlaps between footprints (no geometry library available)',
        'the OSM railway result against another source (a railway history, a ministry plan)',
        'playback or display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}, 'font': 'DejaVu Sans',
                    'gdal': 'gdaltransform from GDAL 3.13.1, used by prepare_data.py only',
                    'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs (SHA-256 of all six files compared)',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'downloads': {str(p.relative_to(ROOT)): rec(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(meta['downloads'])} downloads, {len(posting)} posting copies")
