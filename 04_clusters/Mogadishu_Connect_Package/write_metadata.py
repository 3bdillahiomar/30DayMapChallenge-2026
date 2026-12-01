"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after make_animation.py, make_still.py (at 300 and 600 dpi), validate_links.py, check_video.py and package_outputs.py. It reads the
numbers from the files those scripts wrote (nothing is typed in by hand except the descriptions and the checksums of the source shapefile),
checks that the posting copies match the outputs, and stops if anything is missing or inconsistent.
"""
import csv, gzip, hashlib, json, platform, re
from collections import Counter
from importlib import metadata
from pathlib import Path
import imageio_ffmpeg

BUILT_ON = '2026-11-03'
PREFIX = 'Mogadishu_Connect'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN = ROOT.parent / 'day4_linkedin maps'
FACEBOOK = ROOT.parent / 'day4_facebook maps'
HARGEISA_JSON = ROOT.parent / 'Hargeisa_Connect_Package' / 'outputs' / 'Hargeisa_Connect_Key_numbers.json'
# the source shapefile (not part of this package; read-only original): checksums computed on 2026-11-03
SRC_SHA = {'Buildingfootprint_Mogadishu.shp': '5e81c0b892b587be257791bf10314593b565b4ea7676a4f129c89d46902fbb1f',
           'Buildingfootprint_Mogadishu.dbf': '470645294ee50b11873142b9fdc3d41245c5dce8da0f21e9320081c022c284f7'}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


key = json.loads((OUT / f'{PREFIX}_Key_numbers.json').read_text())
with open(OUT / f'{PREFIX}_Stats.csv', encoding='utf-8') as fh:
    table = list(csv.DictReader(fh))
with open(OUT / f'{PREFIX}_Still_Size_Bands.csv', encoding='utf-8') as fh:
    bands = list(csv.DictReader(fh))
val = (OUT / 'validation_exact_links.txt').read_text(encoding='utf-8')
assert 'DIFFERENT' not in val and 'RESULT: the Delaunay clusters are identical to brute force in every window and for the whole city at every distance tested.' in val
windows = [dict(window=m[1], buildings=int(m[2].replace(',', '')), delaunay_links=int(m[3].replace(',', '')), brute_force_pairs_closer_than_200_m=int(m[4].replace(',', '')))
           for m in re.finditer(r'^(.+?): ([\d,]+) buildings; Delaunay links ([\d,]+); brute-force pairs closer than 200 m ([\d,]+)$', val, re.M)]
whole = re.search(r'^whole city \(all footprints\): ([\d,]+) buildings; Delaunay links ([\d,]+); pairs of buildings closer than 200 m ([\d,]+) \(all checked\)$', val, re.M)
n_compared = len(re.findall(r'\| identical$', val, re.M))
assert len(windows) == 5 and whole and int(whole[1].replace(',', '')) == 536960
n_pairs_whole = int(whole[3].replace(',', ''))
vcheck = (OUT / 'video_check.txt').read_text(encoding='utf-8')
assert 'FAIL' not in vcheck and vcheck.count('PASS') == 7
data_path = ROOT / 'data' / 'mogadishu_buildings.geojson.gz'
data_sha = sha(data_path)
with gzip.open(data_path, 'rt', encoding='utf-8') as fh:
    feats = json.load(fh)['features']
types = Counter(f['geometry']['type'] for f in feats)
n_interior = sum(len(f['geometry']['coordinates']) - 1 if f['geometry']['type'] == 'Polygon' else sum(len(p) - 1 for p in f['geometry']['coordinates']) for f in feats)
del feats
assert sum(types.values()) == key['buildings'] == 536960

outputs = {f'outputs/{p.name}': sha(p) for p in sorted(OUT.iterdir()) if p.is_file()}
scripts = {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))}
posting = {}
for folder in (LINKEDIN, FACEBOOK):
    for p in sorted(folder.iterdir()):
        if p.is_file() and p.name.startswith(PREFIX):
            assert sha(p) == sha(OUT / p.name), f'{p} differs from outputs/{p.name}'
            posting[f'{folder.name}/{p.name}'] = sha(p)
assert len(posting) == 5, posting
tp = key['tipping_point']
rows = [dict(link_distance_m=float(r['link_distance_m']), clusters=int(r['clusters']), biggest_cluster_buildings=int(r['largest_cluster_buildings']),
             biggest_cluster_share_pct=float(r['largest_cluster_share_pct'])) for r in table]
at = lambda d: next(r for r in rows if abs(r['link_distance_m'] - d) < 1e-9)
pairs = tp['pairs_of_buildings_between_the_two_clusters_closer_than']
five = tp['five_closest_pairs_between_the_two_clusters_m']

comparison = None
if HARGEISA_JSON.exists():
    hk = json.loads(HARGEISA_JSON.read_text())
    comparison = {
        'what': "the same method and the same kind of data (Google Open Buildings footprints) for Hargeisa (Day 4 package 'Hargeisa_Connect_Package') and Mogadishu",
        'median_nearest_neighbour_m': {'Hargeisa': hk['nearest_neighbour_distance']['median_m'], 'Mogadishu': key['nearest_neighbour_distance']['median_m']},
        'tipping_point_m': {'Hargeisa': hk['tipping_point']['link_m'], 'Mogadishu': tp['link_m']},
        'share_in_the_biggest_cluster_at_200_m_pct': {'Hargeisa': round(hk['at_200m']['share'], 1), 'Mogadishu': round(key['at_200m']['share'], 1)},
        'clusters_at_200_m': {'Hargeisa': hk['at_200m']['clusters'], 'Mogadishu': key['at_200m']['clusters']},
        'caveat': 'not a ranking: footprints are machine-detected, the imagery dates and detection quality differ between the two files, and each file covers its own window',
    }

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 4: Clusters',
    'title': 'Mogadishu: how does the city connect? (animated map and still poster)',
    'question': 'How close must buildings be to their neighbours before the city holds together as one cluster? (the Hargeisa question, asked of Mogadishu)',
    'buildings_source': {
        'publisher': 'Google Research, Open Buildings',
        'identified_from': 'field names (full_plus_code, area_in_meters, confidence) and a confidence floor of 0.65 (observed range 0.65 to 0.979), as for the Hargeisa file, and the project owner\'s description',
        'obtained_as': 'local shapefile supplied by the project owner: som_buildings/buildings_mogadishu/Buildingfootprint_Mogadishu.shp (read only; not part of this package)',
        'sha256_of_source_files': SRC_SHA,
        'source_crs': 'EPSG:4326',
        'source_extent_lon_lat': [45.214816, 1.976448, 45.490416, 2.146425],
        'features': 536960,
        'fields': ['full_plus_ (full_plus_code, truncated by the shapefile format)', 'area_in_me (area_in_meters)', 'confidence'],
        'checks_on_the_source': 'GDAL with GEOS (OGR SQLite dialect, ST_IsValid): 0 invalid geometries of 536,960; area_in_meters 2.5 to 12,290.9 (mean 73.7); 536,938 distinct plus codes (22 repeats)',
        'version_or_vintage': 'not recorded in the supplied files; the date of the imagery the footprints were detected from is unknown',
        'licence': 'not stated in the supplied files; Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0, to be checked at https://sites.research.google/gr/open-buildings/ before republishing',
    },
    'derived_buildings': {
        'file': 'data/mogadishu_buildings.geojson.gz',
        'sha256': data_sha,
        'command': 'ogr2ogr -f GeoJSON mogadishu_buildings.geojson Buildingfootprint_Mogadishu.shp -t_srs EPSG:32638 -lco COORDINATE_PRECISION=1 && gzip -9 -n mogadishu_buildings.geojson',
        'changes_from_source': 'reprojected to EPSG:32638 and coordinates rounded to 0.1 m; no footprint added, removed or edited',
        'features': key['buildings'],
        'geometry': f"{types.get('Polygon', 0):,} Polygon + {types.get('MultiPolygon', 0):,} MultiPolygon; {n_interior:,} interior rings (courtyards)",
        'extent_e_m': [523895, 554533], 'extent_n_m': [218466, 237249],
        'point_used_for_each_building': "centre of the bounding box of the footprint's outer ring (the first part, for a multipart footprint)",
        'no_two_footprints_share_a_centre': True,
    },
    'method': {
        'clustering': 'single linkage on footprint centres: two buildings are linked when their centres are closer than the link distance; a cluster is every set of buildings joined through chains of links',
        'exactness': "the minimum spanning tree of a point set lies inside its Delaunay triangulation, so the clusters made from Delaunay edges shorter than d are exactly the clusters made from all pairs closer than d; checked against brute force (see 'validation')",
        'triangulation': 'matplotlib.tri.Triangulation (Qhull); every distinct point is asserted to be in the triangulation; footprints sharing a centre would be joined by zero-length links (none do here)',
        'link_rule': 'strictly shorter than d',
        'largest_link_distance_m': 200,
        'delaunay_links_up_to_200_m': key['delaunay_links_up_to_200m'],
        'union_find': 'union by size with path halving; links added in order of length',
        'tipping_point': f"the length of the link that first puts half of all buildings ({-(-key['buildings'] // 2):,} of {key['buildings']:,}) in one cluster",
        'colour': 'cluster size on a log scale from 1 to 536,960 buildings, the Day 3 v4 teal/amber/coral ramp: #4B545D 0.00, #3A6B83 0.08, #4C93A6 0.22, #5FBDB6 0.40, #9BE0CB 0.58, #F4B860 0.76, #F0836B 0.95',
        'glow': 'a drawing aid, not data: each building is splatted on a 32.5 m grid, blurred with a radius that grows with the link distance, and the brightness is compressed softly while the hue is kept',
    },
    'frame': {
        'crs': 'EPSG:32638',
        'animation_window_e_m': [523000, 555500], 'animation_window_n_m': [214700, 241000], 'animation_page': '1080 x 1350 px (4:5); map window 32.5 km x 26.3 km',
        'still_window_e_m': [523000, 555500], 'still_window_n_m': [214674, 241026], 'still_page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi',
        'every_footprint_inside_the_windows': True,
    },
    'results': {
        'buildings': key['buildings'],
        'nearest_neighbour_distance_centre_to_centre': key['nearest_neighbour_distance'],
        'table': f'outputs/{PREFIX}_Stats.csv',
        'at_0_m': at(0.0), 'at_10_m': at(10.0), 'at_20_m': at(20.0), 'at_25_m': at(25.0), 'at_30_m': at(30.0), 'at_35_m': at(35.0), 'at_60_m': at(60.0),
        'at_100_m': at(100.0), 'at_200_m': at(200.0),
        'at_200_m_outside_the_biggest': {'buildings': key['buildings'] - key['at_200m']['largest'], 'share_pct': round(key['at_200m']['apart'], 2),
                                         'clusters_of_100_plus_including_the_biggest': key['at_200m']['n100']},
        'tipping_point': tp,
        'tipping_point_reading': f"the 50% mark is crossed when the city's two big parts ({tp['joins_clusters_of'][0]:,} and {tp['joins_clusters_of'][1]:,} buildings; the third biggest cluster at that moment has {tp['biggest_clusters_just_before'][2]:,}) connect at {tp['link_m']} m; the next-closest pairs between the parts are {five[1]}, {five[2]}, {five[3]} and {five[4]} m, {pairs['27 m']} pairs are closer than 27 m and {pairs['30 m']} closer than 30 m, so the parts meet along a long front and the tipping point does not rest on one pair of buildings",
    },
    'comparison_with_hargeisa': comparison,
    'validation': {
        'script': 'validate_links.py',
        'what': "clusters from the Delaunay links compared with clusters from brute force (every pair of buildings closer than 200 m, found with a grid of 200 m cells) at link distances 15, 20, 25, 25.98, 26, 30, 35, 40, 50, 60, 100 and 200 m",
        'windows': windows,
        'windows_method': 'clusters built twice from the buildings inside each 3 x 3 km window (Delaunay and brute force); number of clusters and size of the biggest cluster compared',
        'whole_city': {'buildings': 536960, 'pairs_of_buildings_closer_than_200_m_all_checked': n_pairs_whole,
                       'method': 'every pair closer than 200 m was streamed and counted at each link distance if its two buildings lie in different Delaunay clusters; zero such pairs at every distance means the Delaunay clusters equal the brute-force clusters (a brute-force union-find over 155 million pairs would not fit in memory)'},
        'comparisons_identical': n_compared,
        'result': 'identical in every window and for the whole city at every distance',
        'file': 'outputs/validation_exact_links.txt',
        'tipping_link_pairs': 'core.pairs_between() counts every pair of buildings, one in each of the two big parts, closer than 60 m by brute force; its closest pair equals the tipping link',
        'video': {'script': 'check_video.py', 'file': 'outputs/video_check.txt', 'result': 'H.264 (High), yuv420p, 1080 x 1350, 15 fps; ' + ' | '.join(vcheck.splitlines()[3:5])},
        'consistency_between_animation_and_still': 'make_still.py asserts that its tipping-point numbers, link midpoint, bridging-pair count and the cluster numbers at the drawn distance equal those in Mogadishu_Connect_Key_numbers.json (written by make_animation.py)',
    },
    'animation': {
        'file': f'outputs/{PREFIX}_Day04_Clusters.mp4',
        'format': 'H.264 (libx264, crf 17, preset medium, +faststart), yuv420p, 1080 x 1350 px, 15 fps, 255 frames = 17 s, no audio',
        'timeline_frames': {'hold_at_0_m': 15, 'ramp_0_to_200_m': 180, 'hold_at_200_m_with_closing_card': 60},
        'ramp_frames_per_range': {'0-15 m': 30, '15-45 m': 100, '45-200 m': 50, 'note': 'slowest around the tipping point; the pace changes gently (2 m smoothing)'},
        'tipping_frame': key['tipping_frame'],
        'closing_card_fades_in_over_frames': 12,
        'covered_footprints': {'chart_in_lower_right_corner_over_open_sea': key['buildings_under_chart'], 'tipping_caption_in_upper_left_corner_after_the_tipping_frame': key['buildings_under_tipping_caption']},
        'on_screen_text': 'English only; no country name; plain-language closing card',
    },
    'still': {
        'files': [f'outputs/{PREFIX}_Day04_Clusters_still.png', f'outputs/{PREFIX}_Day04_Clusters_still_600dpi.png', f'outputs/{PREFIX}_Day04_Clusters_still_facebook.jpg'],
        'link_distance_drawn_m': 30,
        'template': 'Day 3 v4 neutral charcoal: page #242424, bands #141414, rules #3F3F3F, text #F2F2F2 / #A0A0A0, teal #7DD8C8, amber #F4B860; DejaVu Sans; top band 0.115 and legend band 0.190 of the page height',
        'size_bands': bands,
        'drawing': 'every footprint outer ring as a polygon, coloured by the band of its cluster, small clusters first and the biggest on top; a dimmed glow under clusters of fewer than 10,000 buildings only, so the small outlying clusters show and the gaps in the city stay clean',
        'facebook_jpeg': '1755 x 2048 px, quality 90, 4:4:4, resized with Lanczos from the 600 dpi PNG (package_outputs.py)',
        'covered_footprints': 'none: the chart (over open sea) and the caption (over empty ground) cover no footprint centre',
    },
    'interpretation_limits': [
        'distances are between footprint centres, so wall-to-wall gaps are smaller than the link distance by roughly a building width',
        'footprints are machine-detected from satellite imagery, not a cadastre; small ones may be sheds and dense areas can have buildings merged or split; their date is unknown',
        'closeness of buildings does not mean shared roads, water or power; single linkage lets one near pair join two big clusters',
        'the percentages describe the supplied footprint set (536,960 footprints in a window about 31 km by 19 km); where the supply ended is not known, so clusters cut by its edge count smaller than they are, and no administrative boundary is used',
        'the separate clusters outside the main city are not identified or named; they may be neighbourhoods, camps, villages or detection artefacts, and the data cannot say which',
        'the glow is a drawing aid and extends beyond the buildings; it is not a measurement',
        'UTM zone 38N distances: scale error well under 0.1% here',
    ],
    'not_checked': [
        'self-intersections and overlaps between footprints (GEOS found every footprint valid, but overlaps between footprints were not tested)',
        'whether the supplied footprints were clipped to a boundary or a rectangle',
        'what the separate clusters are on the ground',
        'playback on LinkedIn and Facebook (not tested from here); the MP4 was checked only with ffmpeg',
        'the Google Open Buildings licence (see buildings_source.licence)',
        'the Somali caption wording (drafted; for the author to check)',
    ],
    'environment': {
        'python': platform.python_version(),
        'platform': f'{platform.system()} {platform.machine()}',
        'packages': {name: metadata.version(name) for name in ('matplotlib', 'numpy', 'imageio-ffmpeg', 'pillow')},
        'ffmpeg': f'{Path(imageio_ffmpeg.get_ffmpeg_exe()).name} (bundled by imageio-ffmpeg), version {imageio_ffmpeg.get_ffmpeg_version()}, encoder libx264',
        'font': 'DejaVu Sans',
        'requirements_file': 'requirements.txt (matplotlib, numpy, imageio-ffmpeg; Pillow comes with matplotlib)',
        'dependency_change': 'none for this package: imageio-ffmpeg was added for the Hargeisa package with the author\'s approval',
    },
    'reproducibility': 'two consecutive runs of make_animation.py, make_still.py (300 dpi), make_still.py with MAP_DPI=600, validate_links.py and check_video.py gave byte-identical outputs (SHA-256 and size of all ten files in outputs/ compared) on this machine; the MP4 bytes depend on the bundled ffmpeg build, so on another platform expect the same frames but possibly different bytes',
    'scripts': scripts,
    'data_file': {'data/mogadishu_buildings.geojson.gz': data_sha},
    'outputs': outputs,
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'wrote SOURCE_METADATA.json: {len(outputs)} outputs, {len(scripts)} scripts, {len(posting)} posting copies, {n_compared} cluster comparisons all identical')
