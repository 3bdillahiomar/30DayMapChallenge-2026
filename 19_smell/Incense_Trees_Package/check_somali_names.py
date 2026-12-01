"""Day 19 (Smell) v2 | Somali names for frankincense and myrrh: fetch the pages that give them and check that each name is on the page it is quoted from. Needs the network.   python -I check_somali_names.py

The names on the v2 map and in the README come from these sources (none is a Somali-language dictionary; see README, "Somali names"):
  1  ICRAF Agroforestree Database, Commiphora myrrha species page: "Somali (didin)"
  2  English Wikipedia, Frankincense (raw text): Somali "foox" in the etymology
  3  English Wikipedia, Boswellia frereana (raw text): yagcar / yagar / yigaar / yegaar (the tree), maydi (the resin), fooh (frankincense in general), malmal (a paste of the resin)
  4  Wikipedia language links: the Somali Wikipedia pages for Frankincense ("Uunsi") and Commiphora myrrha ("Dheddin")
  5  GBIF vernacular names (language "som") of seven species, each credited by GBIF to GRIN, the Catalogue of Life or the IUCN Red List
  6  An English-Somali word list on somalilandbiodiversity.org (a PDF of a spreadsheet; the pages with the resins list Frankincense, Myrrh, Commiphora myrrha, Resin of Didin). The PDF is kept in
     downloads/somali_names/ and was read by eye: it has no text layer, so this script does not check it (its lines are copied into data/somali_names.csv with the row numbers of the sheet).
Writes downloads/somali_names/<name>.* (each answer as received, with its request time) and data/somali_names_check.json. Stops if a quoted name is not on its page. Generic User-Agent personal-map-script/1.0.
"""
import hashlib, json, re, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'downloads' / 'somali_names'; OUT.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'personal-map-script/1.0'}
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read().decode('utf-8')
WP = 'https://en.wikipedia.org/w/index.php?title={}&action=raw'
PAGES = {'icraf_commiphora_myrrha.html': 'https://apps.worldagroforestry.org/treedb2/speciesprofile.php?Spid=17990', 'wikipedia_Frankincense.wikitext': WP.format('Frankincense'),
         'wikipedia_Boswellia_frereana.wikitext': WP.format('Boswellia_frereana'), 'wikipedia_langlinks_so.json': 'https://en.wikipedia.org/w/api.php?action=query&titles=Frankincense%7CCommiphora_myrrha&prop=langlinks&lllang=so&format=json'}
SPECIES = {8330171: 'Boswellia sacra', 5421351: 'Boswellia frereana', 5636096: 'Boswellia rivae', 5636105: 'Boswellia ogadensis', 3994108: 'Commiphora alaticaulis', 3993149: 'Commiphora stellatopubescens', 7790236: 'Commiphora staphyleifolia'}
EXPECT = {'icraf_commiphora_myrrha.html': ['Somali (didin)'], 'wikipedia_Frankincense.wikitext': ['foox'], 'wikipedia_Boswellia_frereana.wikitext': ['yagcar', 'yagar', 'yigaar', 'yegaar', 'maydi', 'fooh', 'malmal'],
          'wikipedia_langlinks_so.json': ['"Uunsi"', '"Dheddin"']}
log = {'checked_at_utc': now(), 'pages': {}, 'gbif_somali_names': {}}
for name, url in PAGES.items():
    txt = get(url); (OUT / name).write_text(txt, encoding='utf-8')
    found = {s: (s.lower() in txt.lower()) for s in EXPECT[name]}
    ctx = {s: re.sub(r'\s+', ' ', txt[max(0, txt.lower().index(s.lower()) - 90): txt.lower().index(s.lower()) + 110]) for s in EXPECT[name] if found[s]}
    log['pages'][name] = {'url': url, 'sha256': hashlib.sha256(txt.encode('utf-8')).hexdigest(), 'quoted_names_found': found, 'context': ctx}
    assert all(found.values()), (name, found); time.sleep(0.5)
for k, sp in SPECIES.items():
    url = f'https://api.gbif.org/v1/species/{k}/vernacularNames?limit=200'; r = json.loads(get(url)); (OUT / f'gbif_vernacular_{k}.json').write_text(json.dumps(r, indent=1), encoding='utf-8')
    som = sorted({(v['vernacularName'], v.get('source', '')) for v in r['results'] if v.get('language') == 'som'})
    log['gbif_somali_names'][sp] = {'key': k, 'url': url, 'names_and_sources': [list(x) for x in som]}; assert som, sp; time.sleep(0.3)
(ROOT / 'data' / 'somali_names_check.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({p: v['quoted_names_found'] for p, v in log['pages'].items()}, indent=1)); print({s: [n for n, _ in v['names_and_sources']] for s, v in log['gbif_somali_names'].items()})
