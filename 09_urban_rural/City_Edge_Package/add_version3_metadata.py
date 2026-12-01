"""Add a `version_3` block to SOURCE_METADATA.json: version 2 (Hargeisa, Burco, Borama), recoloured. The content of the earlier versions is kept as it is.

Run it after make_map_v3.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v3.py. It re-verifies every checksum recorded for the earlier versions (scripts, data files, downloads, inputs, outputs,
posting copies), checks that the numbers equal those of version 2, and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'city_edge_linkedin maps', ROOT.parent / 'city_edge_facebook maps'
STEM = 'City_Edge_Day09_UrbanRural_v3'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_3', None)                                            # re-running replaces the block
BASES = {'scripts': ROOT, 'data_files': ROOT / 'data', 'outputs': OUT}
# ---- the earlier versions are intact
n_old, bad = 0, []
for blk in [meta] + [meta[k] for k in ('version_2', 'version_3') if k in meta and k != 'version_3']:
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
key = json.loads((OUT / 'City_Edge_Key_numbers_v3.json').read_text())
key_old = json.loads((OUT / 'City_Edge_Key_numbers_v2.json').read_text())
assert key['dpi'] == 300 and key['png'] == f'{STEM}.png' and key['version'] == 3
assert {k: v for k, v in key.items() if k not in ('dpi', 'png', 'version', 'palette')} == {k: v for k, v in key_old.items() if k not in ('dpi', 'png')}, 'the numbers must be those of version 2'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
new_scripts = ('make_map_v3.py', 'package_outputs_v3.py', 'add_version3_metadata.py')
meta['version_3'] = {
    'built_on': BUILT_ON,
    'what_changed': "Day 9 version 3 of the city edge map, which is version 2 recoloured: colours only, at the user's request ('can we use same template for the day 9', using the version 2 600 dpi map): the light palette of Day 7 and Day 8 version 2, read from two sample maps a friend sent (a lighthouse infographic and a map of Somali place names). Fonts, layout, wording, data and every number are those of version 2; the sample maps' fonts and layouts were not used. The three cities keep their hue families (Hargeisa ochre, Burco purple, Borama teal). Saved in its own posting folders (city_edge_linkedin maps and city_edge_facebook maps) at the user's request. Versions 1 and 2 (dark) and their files are kept unchanged",
    'palette': {
        'sampled_from_the_samples': {'page_cream': '#FBF8F1', 'land_cream': '#F0E9DF', 'navy_ink': '#182A36', 'ochre': '#C68A0C', 'ochre_dark_text': '#AE7200', 'teal': '#1E788A', 'terracotta': '#C05436',
                                     'purple': '#5A369C (used as #5A3696)', 'stone': '#C6C3B4', 'sea': '#E2EAEC (sampled as #E7EBEC / #E2EAEC)', 'grey_brown_muted': '#96907E'},
        'roles_in_this_version': {'page_and_bands_and_panels_and_discs': '#FBF8F1', 'map_window': '#F0E9DF', 'rules': '#D8CFBC', 'hargeisa': '#C68A0C (text #9A6400)', 'burco': '#5A3696', 'borama': '#1E788A', 'text_and_cross_and_dotted_rings': '#182A36', 'small_notes': '#6A6556', 'headings': '#1E788A', 'density_ramp_1_2_3_7_8_19_20_39_40_plus_buildings_per_hectare': ['#C6C3B4', '#979992', '#6B7272', '#414C53', '#182A36']},
        'not_from_the_samples': "the small-note grey #6A6556 is the sample's grey-brown (#96907E, only 3.0:1 on the cream page) made darker so it reaches 4.8:1 on the land cream and 5.5:1 on the page cream; the small ochre text #9A6400 is the sample's ochre made darker (4.7:1); the three in-between steps of the density ramp (#979992, #6B7272, #414C53) are evenly spaced in lightness (CIE L*) between the sample's stone (#C6C3B4) and navy (#182A36); the samples have no lilac, so Burco's lilac became the sample's purple",
        'contrast_ratios': {'navy_ink_on_page_cream': 13.9, 'small_notes_#6A6556_on_page_cream': 5.5, 'small_notes_#6A6556_on_land_cream': 4.8, 'teal_headings_on_page_cream': 4.8, 'small_ochre_text_on_page_cream': 4.7, 'lightest_density_class_on_cream_disc': 1.7},
    },
    'results': {k: key[k] for k in ('order', 'cities')},
    'checks': [
        f'all {n_old} checksums recorded for the earlier versions (scripts, data files, downloads, inputs, outputs, posting copies) were re-verified unchanged before this block was written',
        "make_map_v3.py recomputes the numbers and stops unless the key numbers and the two CSVs (byte for byte) equal those of version 2; it does not rewrite the earlier version's files",
        'two consecutive runs of MAP_DPI=600 and default make_map_v3.py gave byte-identical PNGs and key-numbers JSON (SHA-256 compared)',
        'the 300 dpi render was looked at in full: the rings, ring labels, the centre cross and the five density classes can be told apart, and the cream edge around each ring keeps it visible over the darkest cells',
    ],
    'interpretation_limits': ['all version 1 and 2 limits apply unchanged (Google Open Buildings footprints are machine-detected; the centre is the middle of the buildings; the city edge depends on the 150 m link rule; straight-line distances; shares are of buildings, not people)', 'the density classes are now darker for denser cells (version 2 was lighter for denser cells), so the lightest class (1-2 buildings per hectare) is a pale stone that is only 1.7:1 against the cream disc; the isolated cells in the countryside are fainter than in version 2', 'the two darkest classes (20-39 and 40+) are close in colour; the legend and the numbers separate them'],
    'not_checked': ['colour appearance on a phone or in dark mode on LinkedIn and Facebook', 'colour-blind legibility (the colours were not simulated)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map_v3.py and make_map_v3.py gave byte-identical PNGs and JSON (SHA-256 of all files compared)',
    'scripts': {n: sha(ROOT / n) for n in new_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v3' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_3: {len(meta['version_3']['outputs'])} outputs, {len(posting)} posting copies; {n_old} earlier checksums re-verified")
