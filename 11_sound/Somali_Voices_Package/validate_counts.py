"""Day 11, Somali voices: recount the people from the raw Wikidata answer in a second, independent way and compare with data/people.json.

Run from anywhere:   python -I validate_counts.py
Reads downloads/wikidata/wikidata_musicians_raw.csv with plain set operations (no code shared with prepare_data.py except the lists of towns and sound occupations, which are the decisions being checked) and checks that
  - the number of distinct people, the people per mapped town, the sound / poet split and the numbers not mapped equal those in people.json;
  - every mapped person appears once and under one birthplace;
  - the total of mapped, unnamed and not-mapped people equals the people with a birthplace.
Writes data/validation_log.json.
"""
import csv, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(ROOT / 'downloads' / 'wikidata' / 'wikidata_musicians_raw.csv', encoding='utf-8')))
pj = json.loads((ROOT / 'data' / 'people.json').read_text(encoding='utf-8'))
towns = {p['place'] for p in pj['places']}
sound = {'singer', 'musician', 'composer', 'singer-songwriter', 'rapper', 'record producer', 'songwriter', 'qāriʾ'}
people = {r['p'] for r in rows}
place_of = {}
occ = {}
for r in rows:
    assert place_of.setdefault(r['p'], r['placeLabel']) == r['placeLabel']
    occ.setdefault(r['p'], set()).add(r['occLabel'])
name = {r['p']: r['pLabel'] for r in rows}
named = {p for p in people if not re.fullmatch(r'Q\d+', name[p])}
mapped = {p for p in named if place_of[p] in towns}
per_town = {t: sum(1 for p in mapped if place_of[p] == t) for t in towns}
n_sound = sum(1 for p in mapped if occ[p] & sound)
res = {'people_with_birthplace': len(people), 'people_mapped': len(mapped), 'sound': n_sound, 'poet_only': len(mapped) - n_sound,
       'per_town_equal': per_town == {p['place']: len(p['people']) for p in pj['places']},
       'totals_equal': (len(people), len(mapped), n_sound, len(mapped) - n_sound) == (pj['people_with_birthplace'], pj['people_mapped'], pj['classes']['sound'], pj['classes']['poet']),
       'not_mapped_total': len(people) - len(mapped), 'not_mapped_in_json': sum(pj['not_mapped'].values()) + pj['unnamed_on_wikidata'],
       'mapped_names_unique': len({name[p] for p in mapped}) == len(mapped)}
assert res['per_town_equal'] and res['totals_equal'] and res['not_mapped_total'] == res['not_mapped_in_json'] and res['mapped_names_unique'], res
(ROOT / 'data' / 'validation_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8')
print(json.dumps(res, indent=1))
