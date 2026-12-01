"""Add a `version_2` block to SOURCE_METADATA.json: the big village in the zoom is named. The version 1 content of the file is kept as it is.

Run it after name_village.py, make_map_v2.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v2.py. It re-verifies every checksum recorded for version 1, moves version 1's posting copies to
`posting_copies_removed` (version 2 replaces them in the two posting folders; the originals stay in outputs/), checks that the numbers equal version 1's, and stops if anything is inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-09'
ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
LINKEDIN, FACEBOOK = ROOT.parent / 'road_villages_linkedin maps', ROOT.parent / 'road_villages_facebook maps'
STEM = 'Road_Villages_Day09_UrbanRural_v2'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_2', None)
bad, n1 = [], 0
for sec, base in (('scripts', ROOT), ('data_files', DATA), ('outputs', OUT)):
    for name, v in meta[sec].items():
        n1 += 1
        if sha(base / name) != (v if isinstance(v, str) else v['sha256']):
            bad.append((sec, name))
assert not bad, f'version 1 has changed: {bad}'
for k, v in list(meta['posting_copies'].items()):                              # version 2 replaces version 1 in the posting folders
    p = ROOT.parent / k
    if p.exists():
        assert sha(p) == v['sha256'] == sha(OUT / p.name), k
        p.unlink()
    else:
        assert sha(OUT / Path(k).name) == v['sha256'], k
    meta.setdefault('posting_copies_removed', {})[k] = v
    del meta['posting_copies'][k]
key = json.loads((OUT / 'Road_Villages_Key_numbers_v2.json').read_text(encoding='utf-8'))
key1 = json.loads((OUT / 'Road_Villages_Key_numbers.json').read_text(encoding='utf-8'))
vl = json.loads((DATA / 'village_label.json').read_text(encoding='utf-8'))
assert key['dpi'] == 300 and key['version'] == 2 and {k: v for k, v in key.items() if k not in ('dpi', 'png', 'version', 'village_label')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}_600dpi.png',)), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
meta['version_2'] = {
    'built_on': BUILT_ON,
    'what_changed': f"the user asked whether the village in the zoom has a name and then to add it to the map. Version 2 is version 1 with the label '{vl['name']}' next to the big village in the zoom, and one sentence in the notes saying where the name comes from. Everything else, and every number, is as in version 1 (the script stops unless the two CSVs and the key numbers are identical). Version 2 replaces version 1 in the two posting folders (the user keeps two photos per map); version 1's posting copies were deleted and its originals stay in outputs/",
    'village_name': {'name': vl['name'], 'alternate_names': vl['alternate_names'], 'geonameid': vl['geonameid'], 'distance_to_cluster_centre_km': vl['distance_to_cluster_centre_km'], 'population_in_geonames': vl['population_in_geonames'],
                     'cluster': vl['cluster'], 'rule': 'the nearest GeoNames record of feature class P (populated place) within 3 km of the centre of the densest cluster of buildings in the zoom (name_village.py)',
                     'source': {'publisher': 'GeoNames (geonames.org)', 'licence': 'CC BY 4.0, credit to GeoNames', 'file': '../../07_10_minute_map/Place_Names_Package/downloads/geonames_txt/SO.txt', 'sha256': vl['geonames_file_sha256']},
                     'limit': 'matched by position only; the spelling is GeoNames\' (it also lists Daarbuduq); not checked against another source, a local spelling or the ground; GeoNames gives no population for it'},
    'checks': [f'all {n1} checksums recorded for version 1 (scripts, data files, outputs) were re-verified unchanged before this block was written',
               'make_map_v2.py stops unless Road_Villages_Shares.csv, Road_Villages_Sensitivity.csv and the key numbers equal version 1\'s; it does not rewrite version 1\'s files',
               'two consecutive runs of MAP_DPI=600 and default make_map_v2.py gave byte-identical v2 PNGs and key-numbers JSON',
               'the zoom was looked at in a crop: the label is readable and sits in free space left of the village'],
    'interpretation_limits': ['all version 1 limits apply unchanged', 'the name is a position match to a gazetteer record, not a confirmed local name'],
    'not_checked': ['the name against a local source', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'scripts': {n: sha(ROOT / n) for n in ('name_village.py', 'make_map_v2.py', 'package_outputs_v2.py', 'add_version2_metadata.py')},
    'data_files': {'village_label.json': rec(DATA / 'village_label.json')},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v2' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_2: {len(meta['version_2']['outputs'])} outputs, {len(posting)} posting copies; {n1} version 1 checksums re-verified; version 1 posting copies removed")
