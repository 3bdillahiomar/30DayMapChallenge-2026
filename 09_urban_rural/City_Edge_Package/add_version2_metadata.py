"""Add a `version_2` block to SOURCE_METADATA.json: Burco (Burao) replaces Berbera. The version 1 content of the file is kept as it is.

Run it after prepare_data_v2.py, make_map_v2.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v2.py. It re-verifies every checksum recorded for version 1, checks that the
numbers of Hargeisa and Borama are the same in both versions, and stops if anything is missing or inconsistent.
"""
import csv, hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
LINKEDIN, FACEBOOK = ROOT.parent / 'day9_linkedin maps', ROOT.parent / 'day9_facebook maps'
STEM = 'City_Edge_Day09_UrbanRural_v2'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_2', None)                                            # re-running replaces the block
# ---- version 1 is intact
n1, bad = 0, []
for sec, base in (('scripts', ROOT), ('data_files', DATA), ('outputs', OUT)):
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
key = json.loads((OUT / 'City_Edge_Key_numbers_v2.json').read_text())
key1 = json.loads((OUT / 'City_Edge_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log_v2.json').read_text())
assert key['dpi'] == 300 and sorted(key['order']) == ['Borama', 'Burco', 'Hargeisa'] and log['shift_from_seed_m'] and key['cities']['Burco']['city_buildings'] == log['city_footprints']
for c in ('Hargeisa', 'Borama'):                                       # the cities that stay are exactly the same in both versions
    assert key['cities'][c] == key1['cities'][c], c
with open(OUT / 'City_Edge_Sensitivity_v2.csv', encoding='utf-8') as fh:
    sens = {r['city']: r for r in csv.DictReader(fh)}
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)
v2_scripts = ('prepare_data_v2.py', 'make_map_v2.py', 'package_outputs_v2.py', 'add_version2_metadata.py')
c = key['cities']
meta['version_2'] = {
    'built_on': BUILT_ON,
    'what_changed': "the user asked to change Berbera to Burco: the three cities are now Hargeisa, Burco (Burao) and Borama. Berbera, its data and the version 1 map and posting copies are kept unchanged. The map says 'Burco' as the user wrote it; the GHSL layer and the data files spell it 'Burao'. Each city keeps its colour from version 1 (Burco takes Berbera's lilac); the cities are ordered from the widest to the tightest, so Burco now sits in the middle; the subtitle names all three; the coast note was dropped because Burco is inland",
    'source': {
        'tile': "Google Open Buildings v3 tile 3d9 only (the tile index shows that the Burco box touches no other tile): the file already in the Day 6 package's downloads, sha256 " + log['tile_sha256']['3d9'] + ', asserted',
        'seed': log['seed_from'] + f": E {log['seed_e_n_m'][0]}, N {log['seed_e_n_m'][1]} (EPSG:32638), lon/lat {log['seed_lon_lat']}; it only fixes where the +-14 km square is cut",
        'licence': 'as for version 1: Google publishes Open Buildings under CC BY 4.0 and ODbL 1.0; not confirmed by the user',
    },
    'city': {k: v for k, v in log.items() if k not in ('tile_sha256',)},
    'results': {n: {k: c[n][k] for k in ('buildings_within_12km', 'city_buildings', 'half_way_km', 'city_edge_km', 'outside_city_pct', 'share_pct', 'densest_square_half_way_km')} for n in key['order']},
    'sensitivity': {n: dict(sens[n]) for n in key['order']},
    'checks': [
        f'all {n1} checksums recorded for version 1 (scripts, data files, outputs, posting copies) were re-verified unchanged before this block was written',
        'the numbers of Hargeisa and Borama in the version 2 key-numbers file equal those of version 1 (asserted)',
        'the tile index lists only tile 3d9 for the Burco box and the +-14 km square lies inside the lon/lat box (asserted); no building of the Burco city lies beyond 12 km (asserted in make_map_v2.py)',
        f"the Burco centre came out {abs(log['shift_from_seed_m'][0])} m east-west and {abs(log['shift_from_seed_m'][1])} m north-south from its seed (limit 2,000 m); the densest 500 m square is {sens['Burco']['densest_square_offset_m']} m from the centre, so the half-way distance does not change with the choice of centre ({sens['Burco']['half_way_km_median_centre']} and {sens['Burco']['half_way_km_densest_500m_square_centre']} km)",
        'two consecutive runs of MAP_DPI=600 and default make_map_v2.py gave byte-identical v2 PNGs, CSVs and JSON; the version 1 outputs were hashed before and after the runs and did not change',
    ],
    'interpretation_limits': [
        f"the Burco city edge depends on the 150 m rule: with 250 m it would be {sens['Burco']['city_edge_km_link250']} km and with 100 m {sens['Burco']['city_edge_km_link100']} km (against {sens['Burco']['city_edge_km_link150']} km); the half-way distance does not depend on it",
        "separate groups of buildings can be seen north and south of Burco, roughly 5 to 8 km from the centre; what they are (villages, camps, farms) was not checked",
        'the Burco footprints come from a different tile and imagery than Hargeisa and Borama, so the imagery date and detection quality may differ; all version 1 limits apply as well (buildings, not people; machine-detected footprints; the centre is the middle of the buildings; straight-line distances)',
    ],
    'not_checked': ['the Burco footprints against a survey or the ground', "the Burco centre against local views of where the centre is", 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map_v2.py and make_map_v2.py gave byte-identical v2 outputs (SHA-256 of all five files compared); prepare_data_v2.py was run once and its outputs were not re-run for a byte comparison',
    'scripts': {n: sha(ROOT / n) for n in v2_scripts},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and (p.name.startswith('burao') or p.name == 'prepare_log_v2.json')},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v2' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_2: {len(meta['version_2']['outputs'])} outputs, {len(meta['version_2']['data_files'])} data files, {len(posting)} posting copies; {n1} version 1 checksums re-verified")
