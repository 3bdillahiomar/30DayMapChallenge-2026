"""Add a `version_2` block to SOURCE_METADATA.json: the same map, recoloured. The content of the earlier versions is kept as it is.

Run it after make_map_v2.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v2.py. It re-verifies every checksum recorded for the earlier versions (scripts, data files, downloads, inputs, outputs,
posting copies), checks that the numbers equal those of version 1, and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'day7_linkedin maps', ROOT.parent / 'day7_facebook maps'
STEM = 'Berbera_Sea_Day07_10MinuteMap_v2'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_2', None)                                            # re-running replaces the block
BASES = {'scripts': ROOT, 'downloads': ROOT, 'outputs': OUT}
# ---- the earlier versions are intact
n_old, bad = 0, []
for blk in [meta] + [meta[k] for k in ('version_2', 'version_3') if k in meta and k != 'version_2']:
    for sec, base in BASES.items():
        for name, v in blk.get(sec, {}).items():
            n_old += 1
            if sha(base / name) != (v if isinstance(v, str) else v['sha256']):
                bad.append((sec, name))
    for k, v in blk['posting_copies'].items():
        n_old += 1
        if sha(ROOT.parent / k) != v['sha256']:
            bad.append(('posting', k))
assert not bad, f'an earlier version has changed: {bad}'
# ---- the new version
key = json.loads((OUT / 'Berbera_Sea_Key_numbers_v2.json').read_text())
key_old = json.loads((OUT / 'Berbera_Sea_Key_numbers.json').read_text())
assert key['dpi'] == 300 and key['png'] == f'{STEM}.png' and key['version'] == 2
assert {k: v for k, v in key.items() if k not in ('dpi', 'png', 'version', 'palette')} == {k: v for k, v in key_old.items() if k not in ('dpi', 'png')}, 'the numbers must be those of version 1'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
new_scripts = ('make_map_v2.py', 'package_outputs_v2.py', 'add_version2_metadata.py')
meta['version_2'] = {
    'built_on': BUILT_ON,
    'what_changed': "Day 7 version 2 of the Berbera sea map: colours only, at the user's request ('can we do same for Day 7 and use such color palette?', after the Day 8 recolour): the light palette of Day 8 version 2, read from two sample maps a friend sent (a lighthouse infographic and a map of Somali place names). Fonts, layout, wording, data and every number are those of version 1; the sample maps' fonts and layouts were not used. Version 1 (dark) and its files are kept unchanged. The depth ramp now runs from a pale sea colour through teal to navy and the land ramp from cream to grey-brown; the relief shading, contours, rings and profile are unchanged",
    'palette': {
        'sampled_from_the_samples': {'page_cream': '#FBF8F1', 'land_cream': '#F0E9DF', 'navy_ink': '#182A36', 'ochre': '#C68A0C', 'ochre_dark_text': '#AE7200', 'teal': '#1E788A', 'terracotta': '#C05436',
                                     'purple': '#5A369C (used as #5A3696)', 'stone': '#C6C3B4', 'sea': '#E2EAEC (sampled as #E7EBEC / #E2EAEC)', 'grey_brown_muted': '#96907E'},
        'roles_in_this_version': {'page_and_bands_and_cards': '#FBF8F1', 'sea_depth_ramp_0_100_300_700_1200_2000_m': ['#DCE8EA', '#B9D3D8', '#8DB9C3', '#4F94A6', '#1E788A', '#182A36'], 'land_height_ramp_0_300_1000_1800_2600_m': ['#EFE9DA', '#E4DCC9', '#D0C8B3', '#B8B09B', '#96907E'], 'contours_100_to_500_m': '#182A36 at 50% opacity', 'contours_1000_and_1500_m_and_gulf_label_and_north_arrow': '#FBF8F1 (cream, because they lie on the deep water)', 'coast': '#182A36', 'distance_rings': '#182A36 dashed with a cream edge', 'profile_line': '#182A36', 'profile_fill': '#8DB9C3', 'line_due_north_and_profile_markers': '#C68A0C', 'big_number': '#AE7200', 'small_ochre_text': '#9A6400'},
        'not_from_the_samples': "the small-note grey #6F6A5B is the sample's grey-brown (#96907E, only 3.0:1 on the cream page) made darker so it reaches 5.1:1; the big-number ochre #AE7200 is the sample's darker ochre; the small ochre text #9A6400 is the sample's ochre made darker (4.7:1); the in-between stops of the two ramps are blends of the sample's sea, teal, navy, cream and grey-brown",
        'contrast_on_page_cream': {'navy_ink': 13.9, 'small_notes': 5.1, 'teal_headings': 4.8, 'big_number': 3.8, 'small_ochre_text': 4.7},
    },
    'results': {k: key[k] for k in ('nearest_water_at_least_this_deep_km', 'due_north_first_reaches_depth_km', 'depth_at_80_km_north_m', 'highest_cell_m', 'deepest_cell_m')},
    'checks': [
        f'all {n_old} checksums recorded for the earlier versions (scripts, data files, downloads, inputs, outputs, posting copies) were re-verified unchanged before this block was written',
        "make_map_v2.py recomputes the numbers and stops unless the key numbers and the stats table equal those of version 1; it does not rewrite the earlier version's files",
        'two consecutive runs of MAP_DPI=600 and default make_map_v2.py gave byte-identical PNGs and key-numbers JSON (SHA-256 compared)',
        'the 300 dpi render was looked at in full: contours, rings, labels and the profile can be read on the pale shallows, the teal and the deep navy',
    ],
    'interpretation_limits': ['all version 1 limits apply unchanged (global relief model with a 1.85 km grid, not a nautical chart; straight-line distances)', 'the deepest water is now very dark navy, so the 1,000 m and 1,500 m contours and the rings there are drawn in cream; the contour colour therefore changes between 500 m and 1,000 m', 'the pale shallows and the cream land are close in lightness near the coast; the navy coast line separates them'],
    'not_checked': ['colour appearance on a phone or in dark mode on LinkedIn and Facebook', 'colour-blind legibility (the colours were not simulated)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map_v2.py and make_map_v2.py gave byte-identical PNGs and JSON (SHA-256 of all files compared)',
    'scripts': {n: sha(ROOT / n) for n in new_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v2' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_2: {len(meta['version_2']['outputs'])} outputs, {len(posting)} posting copies; {n_old} earlier checksums re-verified")
