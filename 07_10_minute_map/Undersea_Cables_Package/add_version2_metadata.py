"""Add a `version_2` block to SOURCE_METADATA.json: no number boxes, no gate highlight, two zooms (north-western Europe, South-East Asia). The version 1 content of the file is kept as it is.

Run it after make_map_v2.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v2.py. It re-verifies every checksum recorded for version 1 and stops if anything is inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
LINKEDIN, FACEBOOK = ROOT.parent / 'undersea_cables_linkedin maps' / 'older versions', ROOT.parent / 'undersea_cables_facebook maps' / 'older versions'
STEM = 'Undersea_Cables_Day07_10MinuteMap_v2'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_2', None)
n1, bad = 0, []
for sec, base in (('scripts', ROOT), ('downloads', DL), ('data_files', DATA), ('outputs', OUT)):
    for name, v in meta[sec].items():
        n1 += 1
        if sha(base / name) != (v if isinstance(v, str) else v['sha256']):
            bad.append((sec, name))
for k, v in meta['posting_copies'].items():
    n1 += 1
    if sha(ROOT.parent / k) != v['sha256']:
        bad.append(('posting', k))
assert not bad, f'version 1 has changed: {bad}'
key = json.loads((OUT / 'Undersea_Cables_Key_numbers_v2.json').read_text(encoding='utf-8'))
assert key['dpi'] == 300 and key['cable_systems'] == meta['results']['cable_systems'] and key['landing_points'] == meta['results']['landing_points']
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
v2_scripts = ('make_map_v2.py', 'package_outputs_v2.py', 'add_version2_metadata.py')
meta['version_2'] = {
    'built_on': BUILT_ON,
    'what_changed': "the user asked to remove the two number boxes (the 713 / 16 panel) and to zoom another region. Version 2 therefore has no number boxes, no amber highlight of the 16 gate systems (it would have had nothing to explain it), and two zooms instead of the one on the Red Sea: north-western Europe and South-East Asia. The counts 713 and 1,928 moved into the subtitle. Version 1 and its posting copies are kept unchanged",
    'licence_decision': meta['licence_decision'],
    'zooms': {z['name']: {'window_lon_lat': z['window_lon_lat'], 'systems_with_a_route_point_inside': z['systems_with_a_route_point_inside'], 'landing_points_inside': z['landing_points_inside']} for z in key['zooms']},
    'method': "the same data and projections as version 1; each zoom is an equirectangular window true to scale along its centre latitude (north-western Europe centred on 52.5 N, 44 degrees of longitude; South-East Asia on 8 N, 34 degrees), its latitude span set by the panel shape; a system counts in a zoom if at least one vertex of its drawn route lies inside the window; the zoom names are typed by hand",
    'checks': [
        f'all {n1} checksums recorded for version 1 (scripts, downloads, data files, outputs, posting copies) were re-verified unchanged before this block was written',
        'two consecutive runs of MAP_DPI=600 and default make_map_v2.py gave byte-identical v2 PNGs and JSON, and equal the posting copies; the version 1 outputs were hashed before and after the runs and did not change',
    ],
    'interpretation_limits': ['all version 1 limits apply (stylised routes, non-open non-commercial data, planned cables included)', 'the zoom counts are approximate: they count systems by route vertices inside a rectangle, and the routes are stylised'],
    'not_checked': ['the user\'s review of version 2', "TeleGeography's licence terms", 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'scripts': {n: sha(ROOT / n) for n in v2_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v2' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_2: {len(meta['version_2']['outputs'])} outputs, {len(posting)} posting copies; {n1} version 1 checksums re-verified")
