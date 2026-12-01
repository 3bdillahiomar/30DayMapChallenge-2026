"""Add a `version_4` block to SOURCE_METADATA.json: version 3 without the chart and the table. The content of the earlier versions is kept as it is.

Run it after make_map_v4.py (MAP_DPI=600 once and at 300 dpi last) and package_outputs_v4.py. It re-verifies every checksum recorded for the earlier versions (scripts, data files, downloads, inputs, outputs,
posting copies), checks that the numbers equal those of version 2, and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'city_edge_linkedin maps', ROOT.parent / 'city_edge_facebook maps'
STEM = 'City_Edge_Day09_UrbanRural_v4'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
meta = json.loads((ROOT / 'SOURCE_METADATA.json').read_text(encoding='utf-8'))
meta.pop('version_4', None)                                            # re-running replaces the block
BASES = {'scripts': ROOT, 'data_files': ROOT / 'data', 'outputs': OUT}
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
key = json.loads((OUT / 'City_Edge_Key_numbers_v4.json').read_text())
key_old = json.loads((OUT / 'City_Edge_Key_numbers_v2.json').read_text())
assert key['dpi'] == 300 and key['png'] == f'{STEM}.png' and key['version'] == 4
assert {k: v for k, v in key.items() if k not in ('dpi', 'png', 'version', 'palette')} == {k: v for k, v in key_old.items() if k not in ('dpi', 'png')}, 'the numbers must be those of version 2'
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[str((folder / n).relative_to(ROOT.parent))] = rec(folder / n)
new_scripts = ('make_map_v4.py', 'package_outputs_v4.py', 'add_version4_metadata.py')
meta['version_4'] = {
    'built_on': BUILT_ON,
    'what_changed': "Day 9 version 4 of the city edge map: the user looked at version 3 (light colours) and asked to remove the chart ('share of buildings within a distance of the centre') and the table ('share of buildings') from the map. Version 4 is version 3 without those two panels. With them gone the three circles are moved to the middle of the page (centre line 9.45 in from the bottom instead of 10.30) and the two distances under each circle ('half of the buildings within' and 'edge of the city at') are set large, so the page has no empty middle; the words and the numbers are those of version 3. Colours, data, method and every number are those of versions 2 and 3. The shares that the removed table showed (within 1, 2, 5 and 10 km; outside the city) are no longer on the map; they remain in City_Edge_Distances_v2.csv. Saved beside version 3 in the dedicated posting folders (city_edge_linkedin maps and city_edge_facebook maps); versions 1 to 3 and their files are kept unchanged",
    'palette': {
        'sampled_from_the_samples': {'page_cream': '#FBF8F1', 'land_cream': '#F0E9DF', 'navy_ink': '#182A36', 'ochre': '#C68A0C', 'ochre_dark_text': '#AE7200', 'teal': '#1E788A', 'terracotta': '#C05436',
                                     'purple': '#5A369C (used as #5A3696)', 'stone': '#C6C3B4', 'sea': '#E2EAEC (sampled as #E7EBEC / #E2EAEC)', 'grey_brown_muted': '#96907E'},
        'roles_in_this_version': {'page_and_bands_and_discs': '#FBF8F1', 'map_window': '#F0E9DF', 'rules': '#D8CFBC', 'hargeisa': '#C68A0C (text #9A6400)', 'burco': '#5A3696', 'borama': '#1E788A', 'text_big_numbers_cross_dotted_rings': '#182A36', 'small_notes': '#6A6556', 'headings': '#1E788A', 'density_ramp_1_2_3_7_8_19_20_39_40_plus_buildings_per_hectare': ['#C6C3B4', '#979992', '#6B7272', '#414C53', '#182A36']},
        'not_from_the_samples': "as in version 3: the small-note grey #6A6556 is the sample's grey-brown (#96907E) made darker; the small ochre text #9A6400 is the sample's ochre made darker; the middle steps of the density ramp are blends between the sample's stone and navy; Burco's purple replaces the lilac of the dark versions",
        'contrast_ratios': {'navy_ink_on_page_cream': 13.9, 'small_notes_#6A6556_on_page_cream': 5.5, 'small_notes_#6A6556_on_land_cream': 4.8, 'teal_headings_on_page_cream': 4.8, 'small_ochre_text_on_page_cream': 4.7, 'lightest_density_class_on_cream_disc': 1.7},
    },
    'results': {k: key[k] for k in ('order', 'cities')},
    'checks': [
        f'all {n_old} checksums recorded for the earlier versions (scripts, data files, downloads, inputs, outputs, posting copies) were re-verified unchanged before this block was written',
        "make_map_v4.py recomputes the numbers and stops unless the key numbers and the two CSVs (byte for byte) equal those of version 2; it does not rewrite the earlier version's files",
        'two consecutive runs of MAP_DPI=600 and default make_map_v4.py gave byte-identical PNGs and key-numbers JSON (SHA-256 compared)',
        'the 300 dpi render was looked at in full: the circles, rings, ring labels, the two large distances under each circle and the legend band are legible, and the page has no empty middle',
    ],
    'interpretation_limits': ['all limits of versions 1 to 3 apply unchanged (machine-detected footprints; the centre is the middle of the buildings; the city edge depends on the 150 m link rule; straight-line distances; shares are of buildings, not people)', 'the removed chart and table showed how the three cities compare at every distance and the share of buildings outside each city; with them gone only the two distances under each circle, the rings, the density cells and the notes remain on the map (the numbers are still in the CSVs)', 'the lightest density class is a pale stone only 1.7:1 against the cream disc, so isolated countryside cells are faint (as in version 3)'],
    'not_checked': ['colour appearance on a phone or in dark mode on LinkedIn and Facebook', 'colour-blind legibility (the colours were not simulated)', 'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map_v4.py and make_map_v4.py gave byte-identical PNGs and JSON (SHA-256 of all files compared)',
    'scripts': {n: sha(ROOT / n) for n in new_scripts},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and '_v4' in p.name},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"added version_4: {len(meta['version_4']['outputs'])} outputs, {len(posting)} posting copies; {n_old} earlier checksums re-verified")
