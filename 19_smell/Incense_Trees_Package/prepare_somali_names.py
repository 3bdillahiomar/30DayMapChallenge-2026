"""Day 19 (Smell) v2 | Somali names: write data/somali_names.csv, the table of every Somali name found, with what it names, where it is printed and how it was checked. No network.   python -I prepare_somali_names.py

Run after check_somali_names.py. Rows marked "read by eye" come from the PDF word list on somalilandbiodiversity.org (downloads/somali_names/somaliland_biodiversity_word_list.pdf, pages 2 and 3
of the 6 read: the "Resins" part, rows 95 to 113 of the sheet, and page 5 for row 233; the recorder initials printed beside each row are kept as printed: Dr.Br., Glov., FS, Hunt, Peck, Chiov.; the pages read do not expand them). That PDF has no text layer, so those
rows were not machine-checked. Rows marked "found by script" were checked against the page as fetched (data/somali_names_check.json). The spellings are as printed; they are not standardised.
The names printed on the map are listed in LEGEND at the foot of this file and each must be in the table.
"""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
chk = json.loads((ROOT / 'data' / 'somali_names_check.json').read_text(encoding='utf-8'))
PDF = 'downloads/somali_names/somaliland_biodiversity_word_list.pdf'
WL = f'English-Somali word list on somalilandbiodiversity.org, {PDF}, Resins part'
EYE = 'read by eye (no text layer)'
SCRIPT = 'found by script on the page as fetched'
gb = lambda sp: [n for n, _ in chk['gbif_somali_names'][sp]['names_and_sources']]
gbs = lambda sp: sorted({s for _, s in chk['gbif_somali_names'][sp]['names_and_sources']})
ROWS = [  # name, names what, applies to, source, where, how checked
    ('foox (fooḥ)', 'frankincense (the resin in general)', 'Boswellia', 'English Wikipedia, Frankincense, list of names in other languages', 'wikitext "{{langx|so|foox}} (fooḥ)"', SCRIPT),
    ('fooh', 'frankincense in general ("the common name for all frankincense")', 'Boswellia', 'English Wikipedia, Boswellia frereana (cites Gopalan 2011)', 'text of the page', SCRIPT),
    ('Foox', 'a name of the tree', 'Boswellia rivae', 'GBIF vernacular names (' + ', '.join(gbs('Boswellia rivae')) + ')', 'api.gbif.org/v1/species/5636096/vernacularNames', SCRIPT),
    ('Hanjibeyo / Hanjo', 'Frankincense', 'frankincense in general', WL + ', row 108 (Dr.Br.)', 'PDF page 3', EYE),
    ('Uunsi', 'title of the Somali Wikipedia article on frankincense (a language link, not text of an article)', 'frankincense', 'Wikipedia language links (en to so)', 'api.php prop=langlinks', SCRIPT),
    ('yagcar, yagar, yigaar, yegaar', 'the tree', 'Boswellia frereana', 'English Wikipedia, Boswellia frereana (cites Tucker 1986); GBIF vernacular names give "yagar" (' + ', '.join(gbs('Boswellia frereana')) + ')', 'text of the page; GBIF', SCRIPT),
    ('maydi (meydi, meyti, maidi, maieti, mayeti)', 'its frankincense, "called by the locals"', 'Boswellia frereana', 'English Wikipedia, Boswellia frereana', 'text of the page', SCRIPT),
    ('moxor', 'a name of the tree', 'Boswellia sacra', 'GBIF vernacular names (' + ', '.join(gbs('Boswellia sacra')) + ')', 'api.gbif.org/v1/species/8330171/vernacularNames', SCRIPT),
    ('Baye medow; Merafur; Mirafur; Murken', 'names of the tree', 'Boswellia rivae', 'GBIF vernacular names (' + ', '.join(gbs('Boswellia rivae')) + ')', 'api.gbif.org/v1/species/5636096/vernacularNames', SCRIPT),
    ('Milafu', 'a name of the tree', 'Boswellia ogadensis', 'GBIF vernacular names (' + ', '.join(gbs('Boswellia ogadensis')) + ')', 'api.gbif.org/v1/species/5636105/vernacularNames', SCRIPT),
    ('Malmal', 'Myrrh', 'myrrh in general', WL + ', row 111 (Dr.Br.)', 'PDF page 3', EYE),
    ('Malmal; Molmol', 'Commiphora myrrha', 'Commiphora myrrha', WL + ', rows 103 and 104 (FS)', 'PDF page 3', EYE),
    ('Ogo malmal', 'Commiphora myrrha, powdery leaf surface', 'Commiphora myrrha', WL + ', row 105 (Dr.Br.)', 'PDF page 3', EYE),
    ('Guban malmal', 'Commiphora myrrha from small oily inferior trees', 'Commiphora myrrha', WL + ', row 106 (Dr.Br.)', 'PDF page 3', EYE),
    ('didin', 'the tree', 'Commiphora myrrha', 'ICRAF Agroforestree Database, Commiphora myrrha: "Somali (didin)"', 'species page, local names', SCRIPT),
    ('Didin habback', 'Resin of Didin - Commiphora myrrha', 'Commiphora myrrha', WL + ', row 112 (Dr.Br.)', 'PDF page 3', EYE),
    ('Dheddin', 'title of the Somali Wikipedia article on Commiphora myrrha (a language link)', 'Commiphora myrrha', 'Wikipedia language links (en to so)', 'api.php prop=langlinks', SCRIPT),
    ('malmal', 'a paste made from the frankincense of the tree, used on joints (CONFLICT: the word list uses Malmal for myrrh)', 'Boswellia frereana', 'English Wikipedia, Boswellia frereana', 'text of the page', SCRIPT),
    ('Habak hadi; Habbak Daseino; Habbak Hagar; Habbak Haddi', 'gum or resin names', 'Commiphora guidottii; C. gileadensis; C. hildebrandtii (coastal region); C. kataf', WL + ', rows 100 to 102 and 99', 'PDF page 3', EYE),
    ('Habbak', 'Gum from any tree', 'gum or resin in general', WL + ', row 110 (Dr.Br.)', 'PDF page 3', EYE),
    ('Malmal cadde', 'a name of the tree', 'Commiphora stellatopubescens', 'GBIF vernacular names (' + ', '.join(gbs('Commiphora stellatopubescens')) + ')', 'api.gbif.org/v1/species/3993149/vernacularNames', SCRIPT),
    ('Maron saneh', 'a name of the tree', 'Commiphora alaticaulis', 'GBIF vernacular names (' + ', '.join(gbs('Commiphora alaticaulis')) + ')', 'api.gbif.org/v1/species/3994108/vernacularNames', SCRIPT),
    ('Bacaroor', 'a name of the tree', 'Commiphora staphyleifolia', 'GBIF vernacular names (' + ', '.join(gbs('Commiphora staphyleifolia')) + ')', 'api.gbif.org/v1/species/7790236/vernacularNames', SCRIPT),
    ('Savei-saili', 'Burseraceae (the family of both genera)', 'Burseraceae', WL.replace('Resins part', 'Unidentified part') + ', row 233 (Chiov.)', 'PDF page 5', EYE),
]
LEGEND = {'frankincense': 'foox', 'myrrh': 'malmal', 'myrrh tree': 'didin'}                 # the words printed on the map
for k, w in LEGEND.items():
    assert any(w.lower() in r[0].lower() for r in ROWS), (k, w)
# consistency with what the script found: every GBIF name listed here is in GBIF's answer
for r in ROWS:
    for sp, names in (('Boswellia rivae', ['Foox', 'Baye medow', 'Merafur', 'Mirafur', 'Murken']), ('Boswellia sacra', ['moxor']), ('Boswellia frereana', ['yagar']), ('Boswellia ogadensis', ['Milafu']),
                      ('Commiphora stellatopubescens', ['Malmal cadde']), ('Commiphora alaticaulis', ['Maron saneh']), ('Commiphora staphyleifolia', ['Bacaroor'])):
        for nm in names: assert nm in gb(sp), (sp, nm)
with open(ROOT / 'data' / 'somali_names.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['somali_name_as_printed', 'what_it_names', 'applies_to', 'source', 'where_in_the_source', 'how_checked'])
    w.writerows(ROWS)
print(len(ROWS), 'rows; on the map:', LEGEND)
