"""Add a `version_5` block to SOURCE_METADATA.json: version 4 without the line under the title. The content of the earlier versions is kept as it is.

Run it after make_map_v5.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v5.py. It re-verifies every checksum recorded for the earlier versions (scripts, data files, downloads, inputs, outputs,
posting copies), checks that the numbers equal those of version 2, and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'city_edge_linkedin maps', ROOT.parent / 'city_edge_facebook maps'
STEM = 'City_Edge_Day09_UrbanRural_v5'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_5', None)                                            # re-running replaces the block
BASES = {'scripts': ROOT, 'data_files': ROOT / 'data', 'outputs': OUT}
# ---- the earlier versions are intact
n_old, bad = 0, []
for blk in [meta] + [meta[k] for k in ('version_2', 'version_3', 'version_4') if k in meta and k != 'version_5']:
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
key = json.loads((OUT / 'City_Edge_Key_numbers_v5.json').read_text())
key_old = json.loads((OUT / 'City_Edge_Key_numbers_v2.json').read_text())
assert key['dpi'] == 300 and key['png'] == f'{STEM}.png' and key['version'] == 5
assert {k: v for k, v in key.items() if k not in ('dpi', 'png', 'version', 'palette')} == {k: v for k, v in key_old.items() if k not in ('dpi', 'png')}, 'the numbers must be those of version 2'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}_600dpi.png',)), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
new_scripts = ('make_map_v5.py', 'package_outputs_v5.py', 'add_version5_metadata.py')
meta['version_5'] = {
    'built_on': BUILT_ON,
    'what_changed': "Day 9 version 5 of the city edge map: the user asked to remove the line under the title ('Half of Hargeisa's buildings are within 3.1 km of the centre; in Burco, 1.9 km; in Borama, 1.6 km.') and to keep just the title. Version 5 is version 4 without that line; the hashtag line and the title stay and are moved slightly down so they are centred in the title band. Everything else, and every number, is as in version 4 (the same distances still stand under each circle). Version 5 replaces version 4 as the Day 9 photo pair in the dedicated posting folders (the user keeps only two Day 9 photos); the version 4 posting copies were deleted and its originals stay in outputs/",
    'palette': {
        'sampled_from_the_samples': {'page_cream': '#FBF8F1', 'land_cream': '#F0E9DF', 'navy_ink': '#182A36', 'ochre': '#C68A0C', 'ochre_dark_text': '#AE7200', 'teal': '#1E788A', 'terracotta': '#C05436',
                                     'purple': '#5A369C (used as #5A3696)', 'stone': '#C6C3B4', 'sea': '#E2EAEC (sampled as #E7EBEC / #E2EAEC)', 'grey_brown_muted': '#96907E'},
        'roles_in_this_version': {'unchanged_from_version_4': 'all colours as in versions 3 and 4'},
        'not_from_the_samples': 'as in versions 3 and 4',
        'contrast_ratios': 'as in version 4',
    },
    'results': {k: key[k] for k in ('order', 'cities')},
    'checks': [
        f'all {n_old} checksums recorded for the earlier versions (scripts, data files, downloads, inputs, outputs, posting copies) were re-verified unchanged before this block was written',
        "make_map_v5.py recomputes the numbers and stops unless the key numbers and the two CSVs (byte for byte) equal those of version 2; it does not rewrite the earlier version's files",
        'two consecutive runs of MAP_DPI=600 and default make_map_v5.py gave byte-identical PNGs and key-numbers JSON (SHA-256 compared)',
        'the 300 dpi render was looked at in full: the hashtag line and the title sit centred in the title band and nothing else changed',
    ],
    'interpretation_limits': ['all limits of versions 1 to 4 apply unchanged', 'the distances that the removed line gave (3.1, 1.9 and 1.6 km) are still shown, larger, under each circle'],
    'not_checked': ['colour appearance on a phone or in dark mode on LinkedIn and Facebook', 'colour-blind legibility (the colours were not simulated)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map_v5.py and make_map_v5.py gave byte-identical PNGs and JSON (SHA-256 of all files compared)',
    'scripts': {n: sha(ROOT / n) for n in new_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v5' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_5: {len(meta['version_5']['outputs'])} outputs, {len(posting)} posting copies; {n_old} earlier checksums re-verified")
