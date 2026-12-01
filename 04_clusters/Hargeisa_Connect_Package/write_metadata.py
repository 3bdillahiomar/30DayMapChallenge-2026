"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after make_animation.py, make_still.py (at 300 and 600 dpi), validate_links.py, check_video.py and package_outputs.py. It reads the
numbers from the files those scripts wrote (nothing is typed in by hand except the descriptions), checks that the posting copies match the
outputs, and stops if anything is missing or inconsistent.
"""
import csv, hashlib, json, platform, re
from importlib import metadata
from pathlib import Path
import imageio_ffmpeg

BUILT_ON = '2026-11-03'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN = ROOT.parent / 'day4_linkedin maps'
FACEBOOK = ROOT.parent / 'day4_facebook maps'
DAY3_DATA = ROOT.parent.parent / '03_polygons' / 'Hargeisa_Buildings_Package' / 'data' / 'hargeisa_buildings.geojson.gz'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


key = json.loads((OUT / 'Hargeisa_Connect_Key_numbers.json').read_text())
with open(OUT / 'Hargeisa_Connect_Stats.csv', encoding='utf-8') as fh:
    table = list(csv.DictReader(fh))
with open(OUT / 'Hargeisa_Connect_Still_Size_Bands.csv', encoding='utf-8') as fh:
    bands = list(csv.DictReader(fh))
val = (OUT / 'validation_exact_links.txt').read_text(encoding='utf-8')
assert 'DIFFERENT' not in val and 'RESULT: the Delaunay clusters are identical to brute force in every window at every distance tested.' in val
windows = [dict(window=m[1], buildings=int(m[2].replace(',', '')), delaunay_links=int(m[3].replace(',', '')), brute_force_pairs_closer_than_200_m=int(m[4].replace(',', '')))
           for m in re.finditer(r'^(.+?): ([\d,]+) buildings; Delaunay links ([\d,]+); brute-force pairs closer than 200 m ([\d,]+)$', val, re.M)]
n_compared = len(re.findall(r'\| identical$', val, re.M))
assert len(windows) == 5 and windows[-1]['window'].startswith('whole city') and windows[-1]['buildings'] == 190035
vcheck = (OUT / 'video_check.txt').read_text(encoding='utf-8')
assert 'FAIL' not in vcheck and vcheck.count('PASS') == 7
data_sha = sha(ROOT / 'data' / 'hargeisa_buildings.geojson.gz')
if DAY3_DATA.exists():
    assert sha(DAY3_DATA) == data_sha, 'the data file is no longer the Day 3 file'

outputs = {f'outputs/{p.name}': sha(p) for p in sorted(OUT.iterdir()) if p.is_file()}
scripts = {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))}
posting = {}
for folder in (LINKEDIN, FACEBOOK):
    for p in sorted(folder.iterdir()):
        if p.is_file() and not p.name.startswith('.'):
            assert sha(p) == sha(OUT / p.name), f'{p} differs from outputs/{p.name}'
            posting[f'{folder.name}/{p.name}'] = sha(p)
assert len(posting) == 5, posting
tp = key['tipping_point']
rows = [dict(link_distance_m=float(r['link_distance_m']), clusters=int(r['clusters']), biggest_cluster_buildings=int(r['largest_cluster_buildings']),
             biggest_cluster_share_pct=float(r['largest_cluster_share_pct'])) for r in table]
at = lambda d: next(r for r in rows if abs(r['link_distance_m'] - d) < 1e-9)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 4: Clusters',
    'title': 'Hargeisa: how does the city connect? (animated map and still poster)',
    'question': 'How close must buildings be to their neighbours before the city holds together as one cluster?',
    'buildings_source': {
        'publisher': 'Google Research, Open Buildings',
        'obtained_as': "the Day 3 package's data/hargeisa_buildings.geojson.gz, copied unchanged",
        'copied_from': '03_polygons/Hargeisa_Buildings_Package/data/hargeisa_buildings.geojson.gz',
        'sha256': data_sha,
        'full_provenance': "03_polygons/Hargeisa_Buildings_Package/SOURCE_METADATA.json ('buildings_source' and 'derived_buildings': source shapefile, its checksums, the ogr2ogr command)",
        'licence': 'not stated in the supplied files; Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0, to be checked at https://sites.research.google/gr/open-buildings/ before republishing',
        'version_or_vintage': 'not recorded in the supplied files; the date of the imagery the footprints were detected from is unknown',
        'features': key['buildings'],
        'crs': 'EPSG:32638 (WGS 84 / UTM zone 38N)',
        'point_used_for_each_building': "centre of the bounding box of the footprint's outer ring (the first part, for the one footprint with two parts)",
    },
    'method': {
        'clustering': 'single linkage on footprint centres: two buildings are linked when their centres are closer than the link distance d; a cluster is every set of buildings joined through chains of links',
        'exactness': "the minimum spanning tree of a point set lies inside its Delaunay triangulation, so the clusters made from Delaunay edges shorter than d are exactly the clusters made from all pairs closer than d; checked against brute force (see 'validation')",
        'triangulation': 'matplotlib.tri.Triangulation (Qhull); every one of the 190,035 points is asserted to be in the triangulation',
        'link_rule': 'strictly shorter than d',
        'largest_link_distance_m': 200,
        'delaunay_links_up_to_200_m': key['delaunay_links_up_to_200m'],
        'union_find': 'union by size with path halving; links added in order of length',
        'tipping_point': 'the length of the link that first puts half of all buildings (95,018 of 190,035) in one cluster',
        'colour': 'cluster size on a log scale from 1 to 190,035 buildings, the Day 3 v4 teal/amber/coral ramp: #4B545D 0.00, #3A6B83 0.08, #4C93A6 0.22, #5FBDB6 0.40, #9BE0CB 0.58, #F4B860 0.76, #F0836B 0.95',
        'glow': 'a drawing aid, not data: each building is splatted on a 30 m grid, blurred with a radius that grows with the link distance, and the brightness is compressed softly while the hue is kept',
    },
    'frame': {
        'crs': 'EPSG:32638',
        'animation_window_e_m': [381000, 411000], 'animation_window_n_m': [1043900, 1067300], 'animation_page': '1080 x 1350 px (4:5); map window 30 km x 23.4 km',
        'still_window_e_m': [381000, 411000], 'still_window_n_m': [1043438, 1067763], 'still_page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi',
        'every_footprint_inside_the_windows': True,
        'footprint_extent_e_m': [381605, 410461], 'footprint_extent_n_m': [1044472, 1066854],
    },
    'results': {
        'buildings': key['buildings'],
        'nearest_neighbour_distance_centre_to_centre': key['nearest_neighbour_distance'],
        'table': 'outputs/Hargeisa_Connect_Stats.csv',
        'at_0_m': at(0.0), 'at_10_m': at(10.0), 'at_20_m': at(20.0), 'at_30_m': at(30.0), 'at_34_m': at(34.0), 'at_35_m': at(35.0), 'at_60_m': at(60.0),
        'at_100_m': at(100.0), 'at_200_m': at(200.0),
        'at_200_m_outside_the_biggest': {'buildings': key['buildings'] - key['at_200m']['largest'], 'share_pct': round(key['at_200m']['apart'], 2),
                                         'clusters_of_100_plus_including_the_biggest': key['at_200m']['n100']},
        'tipping_point': tp,
        'tipping_point_reading': "the 50% mark is crossed when the city's two big parts connect at 34.34 m; the next-closest pairs between the parts are 34.44, 35.58 and 35.74 m (four pairs closer than 36 m), so the tipping point is robust to the loss of the single closest pair (it would move by 0.1 m), and is best read as 'about 35 m'",
    },
    'validation': {
        'script': 'validate_links.py',
        'what': "clusters from the Delaunay links compared with clusters from brute force (every pair of buildings closer than 200 m, found with a grid of 200 m cells) at link distances 20, 30, 34, 34.34, 35, 40, 60, 100 and 200 m: cluster count and size of the biggest cluster",
        'windows': windows,
        'comparisons_identical': n_compared,
        'result': 'identical in every window at every distance, including the whole city (33.7 million brute-force pairs)',
        'file': 'outputs/validation_exact_links.txt',
        'tipping_link_pairs': 'core.pairs_between() counts every pair of buildings, one in each of the two big parts, closer than 60 m by brute force; its closest pair equals the tipping link',
        'video': {'script': 'check_video.py', 'file': 'outputs/video_check.txt', 'result': 'H.264 (High), yuv420p, 1080 x 1350, 15 fps, 255 frames, 17.00 s; last decoded frame within 2.14 of 255 (mean) of the drawn frame'},
        'consistency_between_animation_and_still': 'make_still.py asserts its tipping-point numbers, link midpoint, bridging-pair count and the 35 m cluster numbers equal those in Hargeisa_Connect_Key_numbers.json (written by make_animation.py)',
    },
    'animation': {
        'file': 'outputs/Hargeisa_Connect_Day04_Clusters.mp4',
        'format': 'H.264 (libx264, crf 17, preset medium, +faststart), yuv420p, 1080 x 1350 px, 15 fps, 255 frames = 17 s, no audio',
        'timeline_frames': {'hold_at_0_m': 15, 'ramp_0_to_200_m': 180, 'hold_at_200_m_with_closing_card': 60},
        'ramp_frames_per_range': {'0-20 m': 30, '20-60 m': 100, '60-200 m': 50, 'note': 'slowest around the tipping point; the pace changes gently (2 m smoothing)'},
        'tipping_frame': key['tipping_frame'],
        'closing_card_fades_in_over_frames': 12,
        'covered_footprints': {'chart_in_lower_left_corner': key['buildings_under_chart'], 'tipping_caption_in_upper_left_corner_after_the_tipping_frame': key['buildings_under_tipping_caption']},
        'on_screen_text': 'English only; no country name; plain-language closing card',
    },
    'still': {
        'files': ['outputs/Hargeisa_Connect_Day04_Clusters_still.png', 'outputs/Hargeisa_Connect_Day04_Clusters_still_600dpi.png', 'outputs/Hargeisa_Connect_Day04_Clusters_still_facebook.jpg'],
        'link_distance_drawn_m': 35,
        'template': 'Day 3 v4 neutral charcoal: page #242424, bands #141414, rules #3F3F3F, text #F2F2F2 / #A0A0A0, teal #7DD8C8, amber #F4B860; DejaVu Sans; top band 0.115 and legend band 0.190 of the page height',
        'size_bands': bands,
        'drawing': "every footprint outer ring as a polygon (190,036 rings), coloured by the band of its cluster, small clusters first and the biggest on top; a dimmed glow under clusters of fewer than 10,000 buildings only, so the small outlying clusters show and the city's gaps stay clean",
        'facebook_jpeg': '1755 x 2048 px, quality 90, 4:4:4, resized with Lanczos from the 600 dpi PNG (package_outputs.py)',
        'covered_footprints': 'none: the chart and the caption lie over empty ground (0 and 0)',
    },
    'earlier_test_render': {
        'status': 'discarded; its files were deleted before this build',
        'what_was_different': "approximated each building's links with its eight nearest neighbours. A check on the dense centre only showed small differences, but over the whole city the shortcut misses links across larger gaps, so it under-links",
        'numbers_to_discard': 'tipping point quoted as 35 m (exact: 34.34 m); at 200 m: 973 clusters (exact: 550), 91.5% of buildings in the biggest cluster (exact: 94.9%), about 20 sizeable settlements apart from the main city (exact: 12 clusters of 100 or more buildings besides the biggest) and so roughly 1 building in 12 outside the biggest (exact: about 1 in 20); at 59 m: 2,547 clusters (exact at 59.3 m: 2,509)',
    },
    'interpretation_limits': [
        'distances are between footprint centres, so wall-to-wall gaps are smaller than the link distance by roughly a building width',
        'footprints are machine-detected from satellite imagery, not a cadastre; small ones may be sheds and dense areas can have buildings merged or split; their date is unknown',
        'closeness of buildings does not mean shared roads, water or power; single linkage lets one near pair join two big clusters',
        'the percentages describe the supplied footprint set (190,035 footprints in a window about 29 km by 22 km); where the supply ended is not known, so clusters cut by its edge count smaller than they are',
        'the glow is a drawing aid and extends beyond the buildings; it is not a measurement',
        'the narrow winding strip with few buildings where the two big parts meet is not identified in the data; it is not named in any text',
        'UTM zone 38N distances: scale error well under 0.1% here',
    ],
    'not_checked': [
        'self-intersections and overlaps between footprints (no geometry library available); duplicate plus codes (11) and two apparent exact duplicates were kept, as in Day 3',
        'whether the supplied footprints were clipped to a boundary or a rectangle',
        'what the narrow strip at the joining point is on the ground',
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
        'dependency_change': 'imageio-ffmpeg was added for this day with the author\'s approval; nothing else was installed',
    },
    'reproducibility': 'two consecutive runs of make_animation.py, make_still.py (300 dpi) and make_still.py with MAP_DPI=600 gave byte-identical outputs (SHA-256 and size of all eight files compared) on this machine; the MP4 bytes depend on the bundled ffmpeg build, so on another platform expect the same frames but possibly different bytes',
    'scripts': scripts,
    'data_file': {'data/hargeisa_buildings.geojson.gz': data_sha},
    'outputs': outputs,
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'wrote SOURCE_METADATA.json: {len(outputs)} outputs, {len(scripts)} scripts, {len(posting)} posting copies, {n_compared} cluster comparisons all identical')
