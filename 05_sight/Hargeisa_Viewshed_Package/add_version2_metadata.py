"""Add a 'version_2' block to SOURCE_METADATA.json (the v1 record is kept as it is) with the sources, numbers, checks and SHA-256 checksums of the v2 files.

Run it after make_map_v2.py (at 300 dpi last, and once with MAP_DPI=600) and package_outputs_v2.py. It first checks that every v1 checksum recorded in the file
still matches the file on disk, so it proves v1 was not touched, and it stops if anything is missing or inconsistent.
"""
import hashlib, json
from pathlib import Path

BUILT_ON = '2026-11-06'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'day5_linkedin maps', ROOT.parent / 'day5_facebook maps'
STEM = 'Hargeisa_Viewshed_Day05_Sight_v2'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
rec = lambda v: v['sha256'] if isinstance(v, dict) else v

# v1 must be exactly as recorded
bad = [n for n, v in meta['outputs'].items() if sha(OUT / n) != rec(v)]
bad += [n for n, v in meta['scripts'].items() if sha(ROOT / n) != rec(v)]
bad += [n for n, v in meta['data_files'].items() if sha(ROOT / 'data' / n) != rec(v)]
bad += [n for n, v in meta['posting_copies'].items() if sha(ROOT.parent / n) != rec(v)]
assert not bad, f'v1 files changed: {bad}'
n_v1 = len(meta['outputs']) + len(meta['scripts']) + len(meta['data_files']) + len(meta['posting_copies'])

key = json.loads((OUT / 'Hargeisa_Viewshed_Key_numbers_v2.json').read_text())
assert key['dpi'] == 300 and key['footprints_under_number_box'] == 0
v1key = json.loads((OUT / 'Hargeisa_Viewshed_Key_numbers.json').read_text())
assert abs(v1key['city_class_share_pct'][0] - key['city_in_sight_pct']) < 0.051, 'v2 share in sight differs from v1'
outputs = {f'outputs/{n}': {'sha256': sha(OUT / n), 'bytes': (OUT / n).stat().st_size}
           for n in (f'{STEM}.png', f'{STEM}_600dpi.png', f'{STEM}_facebook.jpg', 'Hargeisa_Viewshed_Stats_v2.csv', 'Hargeisa_Viewshed_Key_numbers_v2.json')}
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = {'sha256': sha(folder / n), 'bytes': (folder / n).stat().st_size}
meta['version_2'] = {
    'built_on': BUILT_ON,
    'change': 'the simple version: one observer (standing on the summit, 2 m above the ground), land in sight mint and out of sight grey, buildings coral (in sight) or slate (out of sight), one big number; the 20 m and 100 m viewsheds, both insets (zoom and terrain profile) and the extra peak labels of v1 are left out',
    'same_as_v1': 'data, frame, hillshade, vantage point (OSM node 1401898289), 3 m roof target, curvature and refraction, city definition and viewshed raster (viewshed.npz, the 2 m layer); no new download and no new analysis',
    'script': 'make_map_v2.py (make_map.py and every v1 output are untouched; the checksums of all %d v1 files recorded above were re-verified before this block was written)' % n_v1,
    'results': {k: key[k] for k in ('city_footprints', 'city_in_sight', 'city_in_sight_pct', 'city_out_of_sight', 'city_out_of_sight_pct', 'other_footprints_in_frame',
                                    'land_in_sight_km2_in_frame', 'frame_km2', 'land_in_sight_pct_of_frame', 'highest_dem_cell_variant_pct', 'far_slope_variants_pct')},
    'out_of_sight_reading': "'out of sight' means not seen when standing on the summit; v1 shows that 3.9% of the city's buildings are added from a 20 m mast, 9.8% more from 100 m up, and 15.0% are never in sight",
    'checks': ["the share in sight equals the main run of the v1 sensitivity table (asserted in make_map_v2.py) and v1's class share",
               'the number box covers no footprint centre (counted in make_map_v2.py and printed in the map notes)',
               "the viewshed is v1's, which was checked against an independent line-of-sight test (99.0% agreement on 600 random cells at 2 m; see 'validation')"],
    'reproducibility': 'two consecutive runs of make_map_v2.py (300 dpi) and of MAP_DPI=600 make_map_v2.py gave byte-identical PNGs; the key-numbers JSON records the resolution of the last run (300 dpi here)',
    'scripts': {n: sha(ROOT / n) for n in ('make_map_v2.py', 'package_outputs_v2.py', 'add_version2_metadata.py')},
    'outputs': outputs,
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'added version_2: {len(outputs)} outputs, {len(posting)} posting copies; {n_v1} v1 checksums re-verified')
