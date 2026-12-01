"""Add a `version_3` block to SOURCE_METADATA.json: a zoom on the Gulf of Aden replaces the zoom on north-western Europe. The version 1 and version 2 content of the file is kept as it is.

Run it after make_map_v3.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v3.py. It re-verifies every checksum recorded for versions 1 and 2 and stops if anything is inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA, DL = ROOT / 'outputs', ROOT / 'data', ROOT / 'downloads'
LINKEDIN, FACEBOOK = ROOT.parent / 'undersea_cables_linkedin maps', ROOT.parent / 'undersea_cables_facebook maps'
STEM = 'Undersea_Cables_Day07_10MinuteMap_v3'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_3', None)
n_old, bad = 0, []
for blk in (meta, meta['version_2']):
    for sec, base in (('scripts', ROOT), ('downloads', DL), ('data_files', DATA), ('outputs', OUT)):
        for name, v in blk.get(sec, {}).items():
            n_old += 1
            if sha(base / name) != (v if isinstance(v, str) else v['sha256']):
                bad.append((sec, name))
    for k, v in blk['posting_copies'].items():
        n_old += 1
        if sha(ROOT.parent / k) != v['sha256']:
            bad.append(('posting', k))
assert not bad, f'an earlier version has changed: {bad}'
key = json.loads((OUT / 'Undersea_Cables_Key_numbers_v3.json').read_text(encoding='utf-8'))
assert key['dpi'] == 300 and key['cable_systems'] == meta['results']['cable_systems'] and key['labelled_landing_point'] == 'Berbera'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
v3_scripts = ('make_map_v3.py', 'package_outputs_v3.py', 'add_version3_metadata.py')
meta['version_3'] = {
    'built_on': BUILT_ON,
    'what_changed': "the user asked for one of the two zooms to be on a different region from north-western Europe. Version 3 replaces the zoom on north-western Europe with a zoom on the Gulf of Aden (window 40.5 to 51.5 E, 7.4 to 13.6 N) and keeps the South-East Asia zoom; one landing point in the window, Berbera, is labelled. Earlier builds of version 3 carried an extra regional outline and a regional name; the user asked for both to be removed, and version 3 was EDITED IN PLACE: those builds' files, and the outline inputs, data files and script they needed, were deleted and the map rebuilt from the version 2 script without them. No region other than the two zoom names is named on the map. Versions 1 and 2 and their posting copies are kept unchanged",
    'licence_decision': meta['licence_decision'],
    'zooms': {z['name']: {'window_lon_lat': z['window_lon_lat'], 'systems_with_a_route_point_inside': z['systems_with_a_route_point_inside'], 'landing_points_inside': z['landing_points_inside']} for z in key['zooms']},
    'typed_labels': "the two zoom names ('Gulf of Aden', 'South-East Asia') and the label 'Berbera', which names the one landing point in the data whose identifier begins with 'berbera' (asserted in make_map_v3.py)",
    'checks': [
        f'all {n_old} checksums recorded for versions 1 and 2 were re-verified unchanged before this block was written',
        'two consecutive runs of MAP_DPI=600 and default make_map_v3.py gave byte-identical v3 PNGs and JSON, and equal the posting copies; the version 1 and 2 outputs were hashed before and after and did not change',
    ],
    'interpretation_limits': ['all version 1 limits apply (stylised routes, non-open non-commercial data, planned cables included)',
                              'the 19 systems that cross the Gulf of Aden window pass through it; they do not necessarily land on its shores',
                              'the window counts are approximate: a system counts if one vertex of its stylised route lies inside the rectangle'],
    'not_checked': ["the user's review of this build", "TeleGeography's licence terms", 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'scripts': {n: sha(ROOT / n) for n in v3_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v3' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_3: {len(meta['version_3']['outputs'])} outputs, {len(posting)} posting copies; {n_old} earlier checksums re-verified")
