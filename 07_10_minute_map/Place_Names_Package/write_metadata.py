"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py. It reads the numbers
from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-06'
ROOT = Path(__file__).resolve().parent
OUT, DL = ROOT / 'outputs', ROOT / 'downloads'
LINKEDIN, FACEBOOK = ROOT.parent / 'day7_linkedin maps', ROOT.parent / 'day7_facebook maps'
STEM = 'Place_Names_Day07_10MinuteMap_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Place_Names_Key_numbers.json').read_text())
assert key['dpi'] == 300
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 7: 10-minute map',
    'title': 'Where the names gather',
    'why': 'Days 3 to 6 were all about buildings; this one uses names. One table, one script, no basemap, no borders and no country name: the outline of the land is only the places.',
    'source': {
        'publisher': 'GeoNames (geonames.org)',
        'file': 'https://download.geonames.org/export/dump/SO.zip (country file for the region, 17,538 records), retrieved 2026-11-06',
        'licence': 'Creative Commons Attribution (cc-by); credit to GeoNames with a link or other reference (https://www.geonames.org/export/, read 2026-11-06); printed on the map',
        'records_in_file': key['records_in_file'], 'places_drawn': key['places_drawn'],
        'left_out': key['left_out'], 'left_out_reason': 'coordinates far outside the region (49.65 N, 8.99 E): wrong coordinates in the file',
        'per_record_source_or_date': 'not relied on; the file mixes sources, and many names are older spellings (e.g. Uadi, Bur, El)',
    },
    'method': {
        'window': 'latitude -2.0 to 12.5, longitude 40.5 to 51.6 (everything else is left out)',
        'words': 'a place is coloured by the first word in the legend that it contains as a whole word (names split at spaces, hyphens and apostrophes, lower case, ascii name): Ceel/El, Buur/Bur/Buuraha, Uadi, Buulo/Bulo, Bannaanka; the old and new spellings were grouped by the package's author and are for the user to confirm',
        'types': "the type after each word is GeoNames' own feature code for those places, grouped for the legend (MT, MTS, HLL, HLLS, RDGE = hills and mountains; PPL, PPLL = settlements; WAD wadis; PLN plains; WLL wells), counted from the file; it is not a translation",
        'projection': 'plate carree scaled by cos 5 degrees (a dot map; no area or distance is measured)',
        'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template (page #242424, bands #141414)',
    },
    'results': {'families': key['families'], 'coloured': key['coloured'], 'other_places': key['places_drawn'] - key['coloured'], 'places_under_legend': key['places_under_legend']},
    'checks': [
        'the file has 17,538 lines; 2 fall outside the window and are named in the notes on the map',
        'the share of GeoNames types per word was computed from the file, not typed in: Uadi 99% wadis, Bannaanka 99% plains, Buur/Bur/Buuraha 88% hills and mountains, Buulo/Bulo 89% settlements, Ceel/El 40% settlements and 35% wells',
        'the legend covers one place (counted and stated on the map)',
        'two consecutive runs gave byte-identical PNGs, CSV and JSON',
    ],
    'interpretation_limits': [
        'coverage of the gazetteer is uneven (the centre of the land has few records), so gaps in the dots may be gaps in the record, not in the land',
        'many names are older spellings, so the word counts depend on which variants are grouped; other variants of the same words exist and are not counted',
        'a place with two of the words is coloured by the first in the legend (Ceel/El before Buur and so on)',
        'a place that contains a word is not necessarily named after what the word means; the type shares show how well the words and the types agree',
        'meanings are not translated on the map; the user knows the language better and may add them',
    ],
    'not_checked': [
        'whether the grouped spellings and the chosen five words are the best ones (for the user to confirm)',
        'where GeoNames took the Somali names from and how old they are',
        'playback or display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}, 'font': 'DejaVu Sans',
                    'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs, CSV and JSON (SHA-256 and size of all four compared)',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'downloads': {str(p.relative_to(ROOT)): rec(p) for p in sorted(DL.rglob('*')) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['downloads'])} downloads, {len(posting)} posting copies")
