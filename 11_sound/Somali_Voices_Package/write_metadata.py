"""Day 11 (Senses: Sound), Where Somali voices were born: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run after prepare_data.py, make_map.py (300 and 600 dpi), validate_counts.py and package_outputs.py:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
val = json.loads((ROOT / 'data' / 'validation_log.json').read_text(encoding='utf-8'))
key = json.loads((OUT / 'Somali_Voices_Key_numbers.json').read_text(encoding='utf-8'))
gdal = subprocess.run([shutil.which('gdaltransform'), '--version'], capture_output=True, text=True).stdout.strip()
meta = {
    'built_on': '2026-11-11',
    'challenge': '#30DayMapChallenge 2026, Day 11: Senses: Sound (third map; London noise and the Mogadishu road-hum estimate came first)',
    'title': 'Where Somali voices were born',
    'version': 'v1',
    'what_it_is': 'a map of recorded facts: the birthplaces of people described on Wikidata as singers, musicians, composers, reciters or poets with Somali or Somaliland citizenship; not an estimate or a model',
    'sources': {
        'people': {'publisher': 'Wikidata (query.wikidata.org), query in downloads/wikidata/query.rq, answer saved as downloads/wikidata/wikidata_musicians_raw.csv, fetched 2026-11-11',
                   'sha256': log['inputs_sha256']['wikidata_musicians_raw.csv'], 'query_sha256': log['inputs_sha256']['query.rq'], 'request': 'downloads/wikidata/request.txt',
                   'licence': 'Wikidata structured data is released under CC0 (stated from memory of Wikidata\'s terms, not re-read this session)'},
        'coastline': {'publisher': 'OpenStreetMap contributors, Geofabrik extract of Somalia (somalia-261109.osm.pbf, read from the Day 10 Water_Distance package), ways tagged natural=coastline only',
                      'sha256': log['inputs_sha256']['somalia-261109.osm.pbf'], 'licence': 'ODbL 1.0 (attribution printed on the map)'}},
    'query_definition': 'people with citizenship (P27) Somalia (Q1045) or Somaliland (Q34754) and an occupation (P106) that is, or is a subclass of, musician (Q639669), singer (Q177220), composer (Q36834), singer-songwriter (Q488205), conductor (Q158852), poet (Q49757) or rapper (Q2252262), with a place of birth (P19) that has coordinates (P625)',
    'results': {k: key[k] for k in ('people_with_birthplace', 'people_mapped', 'towns', 'sound', 'poet_only', 'mapped_by_town', 'not_mapped', 'unnamed_on_wikidata')},
    'decisions': 'listed in the docstring of prepare_data.py: which birthplaces count as a mapped town, which are left out and why, and how the two classes are set',
    'validation': val,
    'method': 'see the docstrings of prepare_data.py and make_map.py: Lambert azimuthal equal-area (6 N, 47 E) by gdaltransform and ogr2ogr; one dot per birthplace sized by the number of people; names listed beside each dot; coastline only, no borders',
    'checks': [
        'two consecutive runs gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256 compared); two runs of prepare_data.py gave identical data',
        'the counts (62 with a birthplace, 36 mapped, 19 sound, 17 poet only, per town) were recomputed from the raw Wikidata answer by validate_counts.py with separate code and agree',
        'the Wikidata item numbers used in the query were checked against their English labels: this caught that the item first used for "Somali people" (Q2086) is the racing driver Alberto Ascari, so the clause was removed and the query re-run; the answer was identical (same 244 rows, same 62 people), so no result changed',
        'the PNG was opened and criticised twice: the Berbera names sat on the coastline, the Garowe block touched it and the leaders of left-hand blocks ended in empty space; all three were fixed, and an unverified remark about who is on Wikidata was replaced by what the data show'],
    'interpretation_limits': [
        'this shows who has a Wikidata entry, not a count of all Somali singers, musicians or poets; who gets an entry depends on who is written about online',
        'the place is the birthplace recorded on Wikidata, not where the person worked or lived',
        'only citizens of Somalia or Somaliland are included; people of Somali origin with another citizenship are not',
        '26 of the 62 people with a recorded birthplace are not mapped: 11 with only "Somalia", 4 with only a state or region, 2 with "Gobalka Gabiley" (a region whose point is not the town), 1 with a plain, 7 born abroad, 1 with no English name on Wikidata',
        'the split into "sound" and "poet only" follows the occupations listed on Wikidata; a poet may also sing without Wikidata saying so',
        'occupations, birthplaces and spellings are as Wikidata gives them; none was checked against another source'],
    'not_checked': [
        'the occupations and birthplaces against other sources',
        'the spelling of names',
        'the number of people of Somali origin with another citizenship, who are excluded',
        'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'make_map.py', 'validate_counts.py', 'package_outputs.py', 'write_metadata.py')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('somali_voices_linkedin maps', 'somali_voices_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
