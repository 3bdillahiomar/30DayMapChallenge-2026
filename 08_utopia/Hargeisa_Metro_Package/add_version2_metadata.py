"""Add a `version_2` block to SOURCE_METADATA.json: the same map, recoloured. The version 1 content of the file is kept as it is.

Run it after make_map_v2.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v2.py. It re-verifies every checksum recorded for version 1 (scripts, data files,
downloads, outputs, posting copies), checks that the version 2 numbers equal those of version 1, and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
LINKEDIN, FACEBOOK = ROOT.parent / 'day8_linkedin maps', ROOT.parent / 'day8_facebook maps'
STEM = 'Hargeisa_Metro_Day08_Utopia_v2'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_2', None)                                            # re-running replaces the block
# ---- version 1 is intact
n1, bad = 0, []
for sec, base in (('scripts', ROOT), ('data_files', DATA), ('downloads', ROOT), ('outputs', OUT)):
    for name, v in meta[sec].items():
        n1 += 1
        if sha(base / name) != (v if isinstance(v, str) else v['sha256']):
            bad.append((sec, name))
for k, v in meta['posting_copies'].items():
    n1 += 1
    if sha(ROOT.parent / k) != v['sha256']:
        bad.append(('posting', k))
assert not bad, f'version 1 has changed: {bad}'
# ---- version 2
key = json.loads((OUT / 'Hargeisa_Metro_Key_numbers_v2.json').read_text())
key1 = json.loads((OUT / 'Hargeisa_Metro_Key_numbers.json').read_text())
assert key['dpi'] == 300 and key['png'] == f'{STEM}.png' and key['version'] == 2
assert {k: v for k, v in key.items() if k not in ('dpi', 'png', 'version', 'palette')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}, 'the numbers must be those of version 1'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)
v2_scripts = ('make_map_v2.py', 'package_outputs_v2.py', 'add_version2_metadata.py')
meta['version_2'] = {
    'built_on': BUILT_ON,
    'what_changed': "colours only, at the user's request ('change the map template thematic colour like this ... just use the colour only'): version 2 uses a light cream page with navy, ochre, teal, terracotta and purple, read from two sample maps a friend sent (a lighthouse infographic and a map of Somali place names). Fonts, layout, wording, data, seed, stations, lines and every number are those of version 1; the sample maps' fonts and layouts were not used. Version 1 (dark) and its files are kept unchanged",
    'palette': {
        'sampled_from_the_samples': {'page_cream': '#FBF8F1', 'land_cream': '#F0E9DF', 'navy_ink': '#182A36', 'ochre': '#C68A0C', 'ochre_dark_text': '#AE7200', 'teal': '#1E788A', 'terracotta': '#C05436', 'purple': '#5A369C (used as #5A3696)', 'stone': '#C6C3B4', 'grey_brown_muted': '#96907E'},
        'roles_in_version_2': {'map_window': '#F0E9DF', 'title_and_legend_bands_and_boxes': '#FBF8F1', 'rules': '#D8CFBC', 'text_and_station_outlines_and_scale': '#182A36', 'small_notes': '#6F6A5B',
                               'headings': '#1E788A', 'big_number': '#AE7200', 'glow_and_chart_10min': '#C68A0C', 'chart_5min': '#C05436', 'lines_1_to_4': ['#5A3696', '#1E788A', '#C68A0C', '#C05436'],
                               'buildings_within_400m_800m_further_outside': ['#182A36', '#8DB4BD', '#E08C72', '#C6C3B4']},
        'not_from_the_samples': "the pale teal (#8DB4BD) and pale terracotta (#E08C72) of the 800 m and further-than-800 m buildings are lighter versions of the sample teal and terracotta; the small-note grey #6F6A5B is the sample's grey-brown made darker, because #96907E is only 3.0:1 on the cream page (the darker one is 5.1:1)",
        'contrast_on_page_cream': {'navy_ink': 13.9, 'small_notes': 5.1, 'teal_headings': 4.8, 'big_number': 3.8},
    },
    'results': {k: key[k] for k in ('city_buildings', 'stations', 'mean_walk_m', 'share_within_400m_pct', 'share_within_800m_pct', 'share_beyond_800m_pct')},
    'checks': [
        f'all {n1} checksums recorded for version 1 (scripts, data files, downloads, outputs, posting copies) were re-verified unchanged before this block was written',
        "make_map_v2.py recomputes the three CSVs and the key numbers and stops unless they are byte-identical to version 1's (CSVs) or equal to them (JSON, apart from dpi and file name); it does not rewrite version 1's files",
        'two consecutive runs of MAP_DPI=600 and default make_map_v2.py gave byte-identical v2 PNGs and key-numbers JSON (SHA-256 compared)',
        'the 300 dpi render was looked at in full and in a close crop of the centre: station numbers, line colours and the four building classes can be told apart; the pale-terracotta far buildings are distinct from the terracotta Line 4',
    ],
    'interpretation_limits': [
        'all version 1 limits apply unchanged (imaginary network, straight-line walks, buildings not people, machine-detected footprints)',
        'the navy near-station buildings sit on a faint ochre glow, so at full size they read as dark brown-navy rather than pure navy',
        'four line colours were needed: the samples have only purple, teal, ochre and terracotta as accents (no green), so Line 4 is terracotta and the far buildings use a paler terracotta',
    ],
    'not_checked': ['colour appearance on a phone or in dark mode on LinkedIn and Facebook', 'colour-blind legibility (purple, teal, ochre and terracotta lines were not simulated)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map_v2.py and make_map_v2.py gave byte-identical v2 PNGs and JSON (SHA-256 of all three files compared)',
    'scripts': {n: sha(ROOT / n) for n in v2_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v2' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_2: {len(meta['version_2']['outputs'])} outputs, {len(posting)} posting copies; {n1} version 1 checksums re-verified")
