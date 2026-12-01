"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py. It reads the numbers
from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-06'
ROOT = Path(__file__).resolve().parent
OUT, DL = ROOT / 'outputs', ROOT / 'downloads'
LINKEDIN, FACEBOOK = ROOT.parent / 'day7_linkedin maps', ROOT.parent / 'day7_facebook maps'
DAY6_OSM = ROOT.parent.parent / '06_vintage' / 'Berbera_Plan_Package' / 'downloads' / 'osm_overpass' / 'berbera_osm.json'
STEM = 'Berbera_Sea_Day07_10MinuteMap_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Berbera_Sea_Key_numbers.json').read_text())
assert key['dpi'] == 300
if DAY6_OSM.exists():
    assert sha(DAY6_OSM) == sha(DL / 'osm_overpass' / 'berbera_osm.json'), 'the OSM file differs from the Day 6 original'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 7: 10-minute map',
    'title': 'The sea of Berbera: how fast does the sea floor fall away from the shore?',
    'why': "Days 3 to 6 were about buildings, and the user did not like the first Day 7 map (place names, ../Place_Names_Package, kept untouched) and asked for something about the sea of Berbera. One data layer, one script, no basemap.",
    'sources': {
        'bathymetry': {
            'dataset': "ETOPO1 Global Relief Model, 1 arc-minute, 'Ice Surface' version (ERDDAP dataset etopo180); WGS 84, vertical datum mean sea level",
            'citation': 'Amante, C. and B. W. Eakins, ETOPO1 1 Arc-Minute Global Relief Model: Procedures, Data Sources and Analysis. NOAA Technical Memorandum NESDIS NGDC-24, 19 pp, March 2009',
            'server': 'https://upwell.pfeg.noaa.gov/erddap/griddap/etopo180 (the same dataset on coastwatch.pfeg.noaa.gov returned HTTP 503 at the time; the finer ETOPO 2022 tiles could not be reached)',
            'request': (DL / 'etopo1_erddap' / 'request_url.txt').read_text().strip(),
            'retrieved': '2026-11-06',
            'window': f"latitude {key['window_lat'][0]} to {key['window_lat'][1]}, longitude {key['window_lon'][0]} to {key['window_lon'][1]}; {key['grid_cells'][0]} x {key['grid_cells'][1]} cells of {key['grid_step_km']} km",
            'licence': "the dataset's own licence text (downloads/erddap_info/info.csv): the data may be used and redistributed for free but is not intended for legal use, since it may contain inaccuracies, and no warranty is given; the credit is printed on the map",
        },
        'piers': {'publisher': 'OpenStreetMap contributors', 'licence': 'ODbL 1.0 (credit printed on the map)',
                  'file': "downloads/osm_overpass/berbera_osm.json: a copy of the Day 6 package's Overpass result (queried 2026-11-06; checksum equal to the original); only the pier nodes are used, to place the point called Berbera",
                  'berbera_point': f"the mean of {key['pier_nodes_used']} OSM pier nodes: {key['berbera_lon_lat'][1]} N, {key['berbera_lon_lat'][0]} E"},
    },
    'method': {
        'map': 'depth shaded light to dark with the Day 3 teal ramp darkened toward deep water (stops at 0, 100, 300, 700, 1,200 and 2,000 m); land grey by height with relief shading (vertical exaggeration 3); contours of depth at 100, 200, 500, 1,000 and 1,500 m (there is no 2,000 m contour: the deepest cell is 1,937 m); the coast is the model zero line',
        'distances': 'great-circle (haversine) distances from the Berbera point to every grid cell; "nearest water at least this deep" is the smallest distance to any cell at least that deep, in any direction',
        'profile': 'bilinear interpolation of the grid along the meridian through the Berbera point, from the point to 80 km north',
        'projection': 'plate carree scaled by cos 10.8 degrees',
        'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template; map on the right, text panel on the left',
    },
    'results': {k: key[k] for k in ('nearest_water_at_least_this_deep_km', 'due_north_first_reaches_depth_km', 'depth_at_80_km_north_m', 'model_value_at_piers_m', 'highest_cell_m',
                                    'highest_cell_lat_lon', 'highest_cell_km_from_berbera', 'deepest_cell_m', 'deepest_cell_lat_lon', 'deepest_cell_km_from_berbera', 'sea_share_of_window_pct')},
    'checks': [
        f"the download is a complete grid: {key['grid_cells'][0] * key['grid_cells'][1]:,} cells, no gaps (asserted in make_map.py)",
        'the headline (33 km to the first 1,000 m of water) and the profile (1,000 m at 35 km due north) agree within the grid size of 1.85 km',
        'two consecutive runs gave byte-identical PNGs, CSV and JSON',
    ],
    'interpretation_limits': [
        'the grid is 1 arc-minute (about 1.85 km), a global model blended from many sources: near the shore, in the harbour and over small features it is rough, and every distance has an error of about two grid cells',
        'this is not a nautical chart and must not be used for navigation; the dataset itself says it may contain inaccuracies',
        'the coast is the model zero line, coarser than the real shoreline, so the point called Berbera (the centre of its piers) sits on the edge of the model coast',
        'the highest land cell (1,913 m) lies at the southern edge of the map, so the land may be higher further inland',
        "'Gulf of Aden' is typed by hand and is not from the data; no other place name is drawn except Berbera",
    ],
    'not_checked': [
        'the depths against a chart or a more detailed bathymetry (the finer ETOPO 2022 grid and GEBCO could not be reached or used quickly)',
        'whether the depth values near the coast are reliable for the harbour area',
        'playback or display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}, 'font': 'DejaVu Sans',
                    'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs, CSV and JSON (SHA-256 and size of all four compared)',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'downloads': {str(p.relative_to(ROOT)): rec(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['downloads'])} downloads, {len(posting)} posting copies")
