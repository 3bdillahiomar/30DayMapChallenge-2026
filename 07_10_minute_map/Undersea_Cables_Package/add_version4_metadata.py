"""Add a `version_4` block to SOURCE_METADATA.json: version 3, recoloured. The content of the earlier versions is kept as it is.

Run it after make_map_v4.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v4.py. It re-verifies every checksum recorded for the earlier versions (scripts, data files, downloads, inputs, outputs,
posting copies), checks that the numbers equal those of version 3, and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'undersea_cables_linkedin maps', ROOT.parent / 'undersea_cables_facebook maps'
STEM = 'Undersea_Cables_Day07_10MinuteMap_v4'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_4', None)                                            # re-running replaces the block
BASES = {'scripts': ROOT, 'downloads': ROOT / 'downloads', 'data_files': ROOT / 'data', 'outputs': OUT}
# ---- the earlier versions are intact
n_old, bad = 0, []
for blk in [meta] + [meta[k] for k in ('version_2', 'version_3') if k in meta and k != 'version_4']:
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
key = json.loads((OUT / 'Undersea_Cables_Key_numbers_v4.json').read_text())
key_old = json.loads((OUT / 'Undersea_Cables_Key_numbers_v3.json').read_text())
assert key['dpi'] == 300 and key['png'] == f'{STEM}.png' and key['version'] == 4
assert {k: v for k, v in key.items() if k not in ('dpi', 'png', 'version', 'palette')} == {k: v for k, v in key_old.items() if k not in ('dpi', 'png')}, 'the numbers must be those of version 3'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
new_scripts = ('make_map_v4.py', 'package_outputs_v4.py', 'add_version4_metadata.py')
meta['version_4'] = {
    'built_on': BUILT_ON,
    'what_changed': "Day 7 version 4 of the undersea cables map, which is version 3 recoloured: colours only, at the user's request ('can we do same for Day 7 and use such color palette?', after the Day 8 recolour): the light palette of Day 8 version 2, read from two sample maps a friend sent (a lighthouse infographic and a map of Somali place names). Fonts, layout, wording, data and every number are those of version 3; the sample maps' fonts and layouts were not used. Version 3 (dark) and its files are kept unchanged. Same two zooms (Gulf of Aden, South-East Asia), same typed labels, no borders and no region names beyond the two zoom names",
    'palette': {
        'sampled_from_the_samples': {'page_cream': '#FBF8F1', 'land_cream': '#F0E9DF', 'navy_ink': '#182A36', 'ochre': '#C68A0C', 'ochre_dark_text': '#AE7200', 'teal': '#1E788A', 'terracotta': '#C05436',
                                     'purple': '#5A369C (used as #5A3696)', 'stone': '#C6C3B4', 'sea': '#E2EAEC (sampled as #E7EBEC / #E2EAEC)', 'grey_brown_muted': '#96907E'},
        'roles_in_this_version': {'page_and_bands': '#FBF8F1', 'sea': '#E2EAEC', 'land': '#D6D0BE', 'cable_systems': '#1E788A at 60 to 75% opacity', 'landing_points': '#182A36', 'berbera_point': '#C68A0C', 'zoom_outlines_text_scale_bars': '#182A36', 'graticule': '#182A36 at 15% opacity', 'small_notes': '#6F6A5B', 'headings': '#1E788A', 'rules': '#D8CFBC'},
        'not_from_the_samples': "the small-note grey #6F6A5B is the sample's grey-brown (#96907E, only 3.0:1 on the cream page) made darker so it reaches 5.1:1; the big-number ochre #AE7200 is the sample's darker ochre; the land colour #D6D0BE is a blend of the sample's land cream (#EDE7D7) and stone (#C6C3B4), made darker than the sample's land so the coast shows against the pale sea",
        'contrast_on_page_cream': {'navy_ink': 13.9, 'small_notes': 5.1, 'teal_headings': 4.8, 'big_number': 3.8},
    },
    'results': {k: key[k] for k in ('cable_systems', 'landing_points')},
    'checks': [
        f'all {n_old} checksums recorded for the earlier versions (scripts, data files, downloads, inputs, outputs, posting copies) were re-verified unchanged before this block was written',
        "make_map_v4.py recomputes the numbers and stops unless the key numbers equal those of version 3; it does not rewrite the earlier version's files",
        'two consecutive runs of MAP_DPI=600 and default make_map_v4.py gave byte-identical PNGs and key-numbers JSON (SHA-256 compared)',
        'the 300 dpi render was looked at in full and in the zooms: cables, landing points, the Berbera point and the zoom outlines can be seen on the pale sea and the tan land',
    ],
    'interpretation_limits': ['all version 1 to 3 limits apply unchanged (TeleGeography data: stylised routes, non-open, non-commercial use only, planned cables included)', 'land and sea are both light and differ mostly in hue (tan against pale blue-grey; a luminance contrast of only about 1.3:1), so the coast is clearer in colour than it would be in greyscale or print', 'the licence reminder of the earlier versions applies: do not use this map commercially'],
    'not_checked': ['colour appearance on a phone or in dark mode on LinkedIn and Facebook', 'colour-blind legibility (the colours were not simulated)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map_v4.py and make_map_v4.py gave byte-identical PNGs and JSON (SHA-256 of all files compared)',
    'scripts': {n: sha(ROOT / n) for n in new_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v4' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_4: {len(meta['version_4']['outputs'])} outputs, {len(posting)} posting copies; {n_old} earlier checksums re-verified")
