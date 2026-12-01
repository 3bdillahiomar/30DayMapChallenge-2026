# Where frankincense and myrrh trees have been recorded

Day 19: Smell | #30DayMapChallenge 2026 | Version 2

## Versions

- v1 (built 2026-11-18): the map and post without Somali names. Its files are kept: `outputs/Incense_Trees_Day19_Smell_v1*`, `outputs/Incense_Trees_By_Country.csv`, `outputs/Incense_Trees_Key_numbers.json`, and the scripts, README, metadata and post text of that build in `v1_snapshot/`.
- Post text: the first-person story version replaced the plain version on 2026-11-18 (kept as `Post_Day19_LinkedIn_v2_plain.txt`); on 2026-11-19 the user asked for it to be concise, so `Post_Day19_LinkedIn.txt` is now the short version (about 225 words with the credit line and hashtags, down from about 340; same facts, the Somali words kept) and the longer story version is kept as `Post_Day19_LinkedIn_v3_story_long.txt`. The first-person line ("I grew up with frankincense, so I was really glad to see this data and to test it") is the author's own and was written from what the author told me; nothing else about the author's background is claimed.
- v2 (this one, built 2026-11-18): v1 plus three Somali words in the legend (foox for frankincense, malmal for myrrh, didin for the myrrh tree), a source line for them, and a line in the post. The map, the records and every number are unchanged; the bottom band is a little taller. Files: `outputs/*_v2*`.

## What this is

The theme asks how to map the things the nose can sense. A smell has no coordinates, but its sources do. This map shows the places where trees of two genera were recorded: Boswellia (the frankincense trees, amber dots) and Commiphora (the genus that includes the myrrh trees, red dots; most of its species are not myrrh). Records come from GBIF, the Global Biodiversity Information Facility: herbarium sheets, field surveys and observers' photographs, 1824 to 2026. The frame is the box the records were asked for, 28 to 62 E and 5 S to 24 N (the Horn of Africa and southern Arabia); the map shows nothing outside it.

It maps where people recorded these trees, which is not where they grow. No range is drawn and nothing is estimated.

## What the records show

- 4,621 records at 2,643 distinct places from 59 datasets: Boswellia 788 records at 596 places; Commiphora 3,833 records at 2,047 places.
- Boswellia by country (code and records): YE 396, ET 140, OM 111, SO 71, KE 52, TZ 8. 346 of the 396 Yemeni records lie on or beside the island of Socotra (box 53.2 to 54.6 E, 12.1 to 12.8 N).
- Commiphora by country: KE 1,043, SO 905, ET 695, TZ 665, YE 287, OM 86.
- Records by decade, Boswellia: 1830s 2, 1840s 7, 1870s 3, 1880s 3, 1910s 1, 1920s 2, 1930s 7, 1950s 17, 1960s 58, 1970s 83, 1980s 59, 1990s 94, 2000s 80, 2010s 43, 2020s 299. Commiphora: 1820s 1, 1830s 3, 1870s 1, 1880s 3, 1890s 1, 1900s 5, 1910s 1, 1920s 4, 1930s 46, 1940s 34, 1950s 250, 1960s 233, 1970s 679, 1980s 889, 1990s 311, 2000s 342, 2010s 516, 2020s 268. (276 records have no year.)
- Near Hargeisa (28 records within 100 km of Natural Earth's point for the city): a Boswellia herbarium sheet from 1980 (identified to the genus only, Kew herbarium) lies 9.1 km west-south-west of the point; the ring on the map marks the city.
- The University of Hargeisa Herbarium (dataset DOI 10.15468/qvbvdp, CC0) contributes 21 records, all preserved specimens in Somalia (country code SO), dated 2017 to 2026 (1 without a year): 6 Boswellia (Boswellia frereana 2, Boswellia globosa 2, Boswellia sacra 1, genus only 1) and 15 Commiphora; 7 are dated 2026; they lie 27 to 382 km from Natural Earth's point for Hargeisa.
- The place with most records, 91, is a survey plot in northern Tanzania.

## Somali names

The question was whether there are Somali names for these trees. There are several, and the sources do not agree on everything. None of them is a Somali-language dictionary (the Zorc and Osman dictionary was not seen), the spellings below are as printed, and **no Somali speaker has confirmed the three words on the map**.

On the map and in the post:

- **foox**: frankincense. English Wikipedia's article Frankincense lists Somali *foox* (fooḥ) among its names in other languages; the article on Boswellia frereana calls *fooh* "the common name for all frankincense"; GBIF (from the IUCN Red List and the Catalogue of Life) also lists *Foox* as a name of Boswellia rivae. The word list on somalilandbiodiversity.org gives a different word for frankincense, *Hanjibeyo / Hanjo* (the recorder initials printed beside the row are "Dr. Br."; the pages read do not say who that is or when it was recorded), and Somali Wikipedia titles its frankincense article *Uunsi*. I chose *foox*, which three places give (the two Wikipedia articles, and GBIF/IUCN for one species); whether it is the usual everyday word is for a Somali speaker to say.
- **malmal**: myrrh. The word list gives *Myrrh: Malmal* and *Commiphora myrrha: Malmal, Molmol*. One conflict: English Wikipedia uses *malmal* for a paste made from the frankincense of Boswellia frereana.
- **didin**: the myrrh tree (Commiphora myrrha). ICRAF's species page gives "Somali (didin)"; the word list has *Resin of Didin - Commiphora myrrha: Didin habback*; Somali Wikipedia titles its article on the tree *Dheddin*, probably a second spelling of the same word (no source says so).

Other names found (species level): Boswellia frereana *yagcar / yagar / yigaar / yegaar* (the tree) and *maydi* (its resin); Boswellia sacra *moxor*; Boswellia rivae *Baye medow, Foox, Merafur, Mirafur, Murken*; Boswellia ogadensis *Milafu*; Commiphora stellatopubescens *Malmal cadde*; Commiphora alaticaulis *Maron saneh*; Commiphora staphyleifolia *Bacaroor*. GBIF has no Somali name for the genera Boswellia or Commiphora. The seven species with a Somali name in GBIF cover 235 of the 4,621 records.

The full table (24 rows; `data/somali_names.csv`):

| Somali (as printed) | What it names | Applies to | Source (where) | How checked |
|---|---|---|---|---|
| foox (fooḥ) | frankincense (the resin in general) | Boswellia | English Wikipedia, Frankincense, list of names in other languages (wikitext "{{langx|so|foox}} (fooḥ)") | found by script on the page as fetched |
| fooh | frankincense in general ("the common name for all frankincense") | Boswellia | English Wikipedia, Boswellia frereana (cites Gopalan 2011) (text of the page) | found by script on the page as fetched |
| Foox | a name of the tree | Boswellia rivae | GBIF vernacular names (Catalogue of Life, The IUCN Red List of Threatened Species) (api.gbif.org/v1/species/5636096/vernacularNames) | found by script on the page as fetched |
| Hanjibeyo / Hanjo | Frankincense | frankincense in general | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, row 108 (Dr.Br.) (PDF page 3) | read by eye (no text layer) |
| Uunsi | title of the Somali Wikipedia article on frankincense (a language link, not text of an article) | frankincense | Wikipedia language links (en to so) (api.php prop=langlinks) | found by script on the page as fetched |
| yagcar, yagar, yigaar, yegaar | the tree | Boswellia frereana | English Wikipedia, Boswellia frereana (cites Tucker 1986); GBIF vernacular names give "yagar" (Catalogue of Life, GRIN Taxonomy) (text of the page; GBIF) | found by script on the page as fetched |
| maydi (meydi, meyti, maidi, maieti, mayeti) | its frankincense, "called by the locals" | Boswellia frereana | English Wikipedia, Boswellia frereana (text of the page) | found by script on the page as fetched |
| moxor | a name of the tree | Boswellia sacra | GBIF vernacular names (Catalogue of Life, GRIN Taxonomy) (api.gbif.org/v1/species/8330171/vernacularNames) | found by script on the page as fetched |
| Baye medow; Merafur; Mirafur; Murken | names of the tree | Boswellia rivae | GBIF vernacular names (Catalogue of Life, The IUCN Red List of Threatened Species) (api.gbif.org/v1/species/5636096/vernacularNames) | found by script on the page as fetched |
| Milafu | a name of the tree | Boswellia ogadensis | GBIF vernacular names (Catalogue of Life, The IUCN Red List of Threatened Species) (api.gbif.org/v1/species/5636105/vernacularNames) | found by script on the page as fetched |
| Malmal | Myrrh | myrrh in general | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, row 111 (Dr.Br.) (PDF page 3) | read by eye (no text layer) |
| Malmal; Molmol | Commiphora myrrha | Commiphora myrrha | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, rows 103 and 104 (FS) (PDF page 3) | read by eye (no text layer) |
| Ogo malmal | Commiphora myrrha, powdery leaf surface | Commiphora myrrha | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, row 105 (Dr.Br.) (PDF page 3) | read by eye (no text layer) |
| Guban malmal | Commiphora myrrha from small oily inferior trees | Commiphora myrrha | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, row 106 (Dr.Br.) (PDF page 3) | read by eye (no text layer) |
| didin | the tree | Commiphora myrrha | ICRAF Agroforestree Database, Commiphora myrrha: "Somali (didin)" (species page, local names) | found by script on the page as fetched |
| Didin habback | Resin of Didin - Commiphora myrrha | Commiphora myrrha | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, row 112 (Dr.Br.) (PDF page 3) | read by eye (no text layer) |
| Dheddin | title of the Somali Wikipedia article on Commiphora myrrha (a language link) | Commiphora myrrha | Wikipedia language links (en to so) (api.php prop=langlinks) | found by script on the page as fetched |
| malmal | a paste made from the frankincense of the tree, used on joints (CONFLICT: the word list uses Malmal for myrrh) | Boswellia frereana | English Wikipedia, Boswellia frereana (text of the page) | found by script on the page as fetched |
| Habak hadi; Habbak Daseino; Habbak Hagar; Habbak Haddi | gum or resin names | Commiphora guidottii; C. gileadensis; C. hildebrandtii (coastal region); C. kataf | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, rows 100 to 102 and 99 (PDF page 3) | read by eye (no text layer) |
| Habbak | Gum from any tree | gum or resin in general | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Resins part, row 110 (Dr.Br.) (PDF page 3) | read by eye (no text layer) |
| Malmal cadde | a name of the tree | Commiphora stellatopubescens | GBIF vernacular names (Catalogue of Life, The IUCN Red List of Threatened Species) (api.gbif.org/v1/species/3993149/vernacularNames) | found by script on the page as fetched |
| Maron saneh | a name of the tree | Commiphora alaticaulis | GBIF vernacular names (Catalogue of Life, The IUCN Red List of Threatened Species) (api.gbif.org/v1/species/3994108/vernacularNames) | found by script on the page as fetched |
| Bacaroor | a name of the tree | Commiphora staphyleifolia | GBIF vernacular names (The IUCN Red List of Threatened Species) (api.gbif.org/v1/species/7790236/vernacularNames) | found by script on the page as fetched |
| Savei-saili | Burseraceae (the family of both genera) | Burseraceae | English-Somali word list on somalilandbiodiversity.org, downloads/somali_names/somaliland_biodiversity_word_list.pdf, Unidentified part, row 233 (Chiov.) (PDF page 5) | read by eye (no text layer) |

The word-list PDF (`downloads/somali_names/somaliland_biodiversity_word_list.pdf`, https://somalilandbiodiversity.org/file_download/inline/b6d6db04-a75c-4ffb-983f-89dd2e2e1478) is a spreadsheet printed to PDF with no text layer, so its rows were read by eye (pages 2, 3 and 5 of 6) and not machine-checked; its title, author and date were not on the pages read. The web pages were fetched again by `check_somali_names.py` and every quoted name was found on its page; the raw pages are in `downloads/somali_names/`.

## Sources used

- Records: GBIF occurrence search, https://api.gbif.org/v1/occurrence/search (open, no login), fetched 2026-11-18T08:31:20Z. Filters: genus Boswellia (GBIF key 3190439) and genus Commiphora (key 2972896); `hasCoordinate=true`; `hasGeospatialIssue=false` (GBIF's own coordinate checks); `occurrenceStatus=PRESENT`; latitude -5 to 24, longitude 28 to 62. GBIF's counts for the same search were 788 and 3,833 before the paging and the same after. Without the presence filter the Commiphora count is 4,174: the 341 others are recorded absences (non-detections), which a map of presences leaves out. 75 requests, 46 seconds, none failed. All raw answers (16 pages of records, 59 dataset descriptions) are kept in `downloads/gbif/`.
- Licences: every record carries one: CC0 1.0 (1,020), CC BY 4.0 (3,278) or CC BY-NC 4.0 (323); the 13 datasets under CC BY-NC were kept because this is a personal, non-commercial post. That is a choice made here.
- Terms NOT read: GBIF's data-user agreement and citation guidelines (gbif.org/terms/data-user, gbif.org/citation-guidelines) returned HTTP 403 to my fetch tool on 2026-11-18. The credits below rest on what the API gives (each dataset's title, licence and DOI). The records come from the occurrence search and not from a download with its own DOI, so the citation gives the date of the search. If GBIF's rules ask for more, add it before posting.
- Somali names: see "Somali names" above: ICRAF Agroforestree Database, English Wikipedia (Frankincense; Boswellia frereana) and its language links, GBIF vernacular names (credited by GBIF to GRIN, the Catalogue of Life and the IUCN Red List) and the Somaliland word list. Their terms were not read.
- Base map: Natural Earth 1:10m countries, land boundary lines, lakes and populated places (files from Day 12) and marine areas (file from Day 15), read by path; SHA-256 checksums in `data/geometry_log.json`. Natural Earth's terms were not re-read for this map.

## Method

- `fetch_gbif.py` pages through the search (300 records a page) and stores every answer with its request and time.
- `prepare_data.py` checks every record (right genus, unique key, coordinates inside the box, a presence, not a fossil, one of three licences, counts equal to GBIF's) and writes `data/records.csv` (no collector or identifier names), `data/datasets.csv` and `data/records_log.json`. No record is dropped. A "place" is a distinct position of one genus, latitude and longitude rounded to 0.0001 degrees (about 11 m): many records share a position (duplicate herbarium sheets, trees of one survey plot), so the map draws places and the legend counts both.
- `prepare_geometry.py` builds the base: Lambert azimuthal equal-area centred on 45 E, 9.5 N; the frame is the true box (its edges densified and projected), so the map shows nothing outside the area that was asked for; land, coast, borders (international lines solid; the lines Natural Earth marks otherwise dashed, with no words), lakes; seven names and four sea names (the sea names asserted inside their Natural Earth areas). It also projects the places.
- `make_map.py` draws the frame, the base and the dots: myrrh-genus places first (0.052 in, red, 55% opaque), then frankincense places (0.078 in, amber, thin dark outline) so that the fewer, larger frankincense dots stay visible. At 345 km to the inch, one dot is about 18 km (Commiphora) or 27 km (Boswellia) across. It asserts that the titles fit the page and that no two names overlap or leave the frame.
- Hargeisa is ringed because it is the city this series keeps returning to; the other names are larger cities of the frame.

## Contents

- `fetch_gbif.py` (network; never fetches a file twice), `prepare_data.py`, `prepare_geometry.py`, `validate_records.py` (network), `check_somali_names.py` (network), `prepare_somali_names.py`, `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day19_LinkedIn.txt`, `Post_Day19_LinkedIn_v2_plain.txt`, `SOURCE_METADATA.json`.
- `outputs/Incense_Trees_Day19_Smell_v2.png` (3600 x 4200 px, 300 dpi), `_v2_600dpi.png` (7200 x 8400 px), `_v2_facebook.jpg` (1755 x 2048 px), `Incense_Trees_By_Country_v2.csv`, `Incense_Trees_Key_numbers_v2.json`; the v1 files beside them.
- `data/records.csv` (one row a record: GBIF id, genus, species, rank, position, stated uncertainty, year, kind, country, dataset, licence), `data/datasets.csv` (the credits), `data/records_log.json`, `data/geometry_log.json`, `data/validation_log.json`, `data/somali_names.csv`, `data/somali_names_check.json`, `data/base.npz`; `downloads/gbif/` and `downloads/somali_names/` (raw answers); `v1_snapshot/` (the v1 build).
- Posting copies: `../incense_trees_linkedin maps/` (600 dpi PNG and the post text) and `../incense_trees_facebook maps/` (JPEG).

## Interpretation limits

- A dot shows where someone collected or saw a tree. Collectors went where they could go, so roads, towns and survey plots shape the pattern; a blank is a place nobody recorded, or recorded and did not share. It is not evidence that no tree grows there.
- 4,014 of 4,621 records state no coordinate uncertainty. 360 are blurred by 25 to 50 km on purpose: 309 iNaturalist records to protect a threatened taxon, 50 at the observer's request, and 1 other. They are drawn where they are published, not corrected; 87 of the 128 places that fall off Natural Earth's land carry a blurred record. GBIF also flags rounded coordinates (COORDINATE_ROUNDED) on many records.
- Commiphora is a large genus and the map does not separate its species; only some give myrrh. Likewise only some Boswellia species are the commercial frankincense. These statements are general knowledge and were not looked up in this session.
- 393 records are identified only to the genus. Identifications were not reviewed.
- 310 records are "living specimens": 305 trees of one survey-plot dataset in northern Tanzania, 2 from a botanic garden's living collection, 3 from a collecting-mission database. They were kept.
- Years run from 1824 to 2026 and are not shown on the map: a dot from 1890 and one from 2024 look the same.
- Both genera have many more records outside the frame: a worldwide search the same morning, without the presence filter, found 1,685 Boswellia and 17,916 Commiphora records with coordinates, against 788 and 3,833 presences inside the box. The frame cuts the genera off; it does not mark their limits.
- Equal-area projection: shapes are bent a little away from the centre; the 500 km bar is true at the centre only. One record lies exactly on the southern edge of the frame (latitude -5, Tanzania) and is drawn on the edge.

## Checks

Done:

- Every record is of the genus asked for, unique, inside the box, a presence, not a fossil, with one of three licences; the record counts equal GBIF's counts before and after the paging (asserted).
- `validate_records.py` (`data/validation_log.json`, run 2026-11-18T08:40:03Z): GBIF's own tallies of the same search by country, kind of record and year equal the tallies from the downloaded records, for both genera, exactly. For every dataset and genus GBIF's count equals the table's (90 queries, no mismatch), and they add up to 4,621. 40 records drawn at random (seed 19) and fetched one by one equal the table in genus, position, year, country, dataset and kind.
- The projected frame has the area that the box has on the WGS84 ellipsoid (11,850,210 km2 against 11,850,208 km2; the projection is equal-area, so they must agree).
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files.
- The posting copies are byte-identical to the package outputs (SHA-256).
- The whole 300 dpi PNG was looked at; for v1 the 600 dpi PNG at full size in three crops (the Arabian coast and Socotra; Hargeisa and northern Somalia; the legend and sources). For v2 the 300 dpi legend and the 600 dpi legend with the Somali words were looked at at full size, the whole v2 image was viewed, and the v2 Facebook JPEG was opened.
- Every Somali name quoted from a web page was found on that page by `check_somali_names.py` (see "Somali names"); `make_map.py` asserts that the three words on the map are in `data/somali_names.csv` and that no legend text overlaps another.
- v2's records, places and numbers equal v1's (the by-country CSV is byte-identical); the v1 files are unchanged (SHA-256 against v1's own metadata).
- The numbers in the post (records and places, Socotra 346 of 396, the Hargeisa sheet 9 km west, the University of Hargeisa Herbarium's 21 records, 6 Boswellia, 7 dated 2026, 27 to 382 km from the city) were recomputed from `data/records.csv`.

Not done:

- GBIF's terms and citation rules (not read; see above).
- Whether a Somali speaker finds foox, malmal and didin right; a Somali-language dictionary was not consulted; the word-list PDF's title, author and date; which word is the usual one for frankincense today (foox, Hanjo or Uunsi).
- Whether the species names are right; a comparison with published range maps or IUCN maps.
- Which records sit at the centre of a place name rather than at the tree.
- How the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_gbif.py          # network, under a minute; GBIF gains records over time, so a later run can give more
python3 -I prepare_data.py
python3 -I prepare_geometry.py
python3 -I validate_records.py    # network
python3 -I check_somali_names.py  # network
python3 -I prepare_somali_names.py
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The series avoids estimates, so no smell-intensity or odour layer was used: the map shows the trees that give two of the best-known scents, from recorded observations only. A first probe on 2026-11-18 counted the records before anything was drawn; the box was chosen to take in Yemen, Oman, Somalia, Ethiopia, Kenya and their neighbours. The first version of the on-image caution blamed iNaturalist for the blurring; the raw records say that it is done for threatened taxa and at observers' request, so the image now says only that some places are blurred on purpose. The first draft of the post said "Yemen (including Socotra)"; the data show that nearly all of Yemen's Boswellia records are on Socotra, and the post says so. v2 was made after the question "do we have Somali names for these?": GBIF holds Somali names for seven species only, so I searched, read the pages, found a Somaliland word list with entries for frankincense and myrrh, and put the three best-supported words in the legend, with the doubts listed above. A search summary and a fetch summary disagreed with the pages in places (one said no Somali word for frankincense appears on the English Wikipedia page, which prints *foox*), so every name was checked against the page itself.

## Credits: the 59 datasets

Records from these datasets (title, licence, DOI, records used) are in the map; GBIF.org (occurrence search, 2026-11-18).

- Royal Botanic Gardens, Kew - Herbarium Specimens. CC BY 4.0. https://doi.org/10.15468/ly60bx (1,684 records)
- Tropicos MO Specimen Data. CC BY 4.0. https://doi.org/10.15468/hja69f (456 records)
- iNaturalist Research-grade Observations. CC BY-NC 4.0. https://doi.org/10.15468/ab3s5x (412 records)
- Naturalis Biodiversity Center (NL) - Botany. CC0 1.0. https://doi.org/10.15468/ib5ypt (360 records)
- Tree Species Occurrence Data of Accacia Commiphora Woodland of Tanzania.. CC BY 4.0. https://doi.org/10.15468/mi3taw (305 records)
- Botany (UPS). CC0 1.0. https://doi.org/10.15468/ufmslw (216 records)
- Tropicos Specimens Non-MO. CC BY 4.0. https://doi.org/10.15468/rxbp4w (209 records)
- Herbarium Berolinense, Berlin (B). CC0 1.0. https://doi.org/10.15468/dlwwhz (116 records)
- Pl@ntNet observations. CC BY 4.0. https://doi.org/10.15468/gtebaa (104 records)
- Edinburgh (E) Herbarium Specimens. CC0 1.0. https://doi.org/10.15468/ypoair (102 records)
- FLOTROP, a massive contribution to plant diversity data for open ecosystems in Tropical Africa.. CC BY 4.0. https://doi.org/10.15468/oxunf1 (85 records)
- Plant species occurrence in the upper to mid Tana River Basin based on specimen records at the East African Herbarium (EA), Nairobi, Kenya. CC0 1.0. https://doi.org/10.15468/5g8b2c (78 records)
- Diversity and composition of preserved angiosperm specimens at Tanzania Forestry Research Institute (TAFORI) Herbarium. CC BY 4.0. https://doi.org/10.15468/sktqsa (52 records)
- Natural History Museum, Vienna - Herbarium W. CC BY 4.0. https://doi.org/10.15468/5sl7sh (47 records)
- Meise Botanic Garden Herbarium (BR). CC BY 4.0. https://doi.org/10.15468/wrthhx (38 records)
- Carnegie Museum of Natural History Herbarium. CC0 1.0. https://doi.org/10.15468/d51v1f (33 records)
- Phanerogamic Botanical Collections (S). CC BY 4.0. https://doi.org/10.15468/yo3mmu (29 records)
- NMNH Extant Specimen Records (USNM, US). CC0 1.0. https://doi.org/10.15468/hnhrg3 (29 records)
- The vascular plants collection (P) at the Herbarium of the Muséum national d'Histoire Naturelle (MNHN - Paris). CC BY 4.0. https://doi.org/10.15468/nc6rxy (28 records)
- Plants Diversity and Structure Under different Land Uses of Bale Mountains National Park and its surroundings, South Western Ethiopia. CC0 1.0. https://doi.org/10.15468/245m9v (24 records)
- University of Hargeisa Herbarium. CC0 1.0. https://doi.org/10.15468/qvbvdp (21 records)
- International Barcode of Life project (iBOL). CC BY 4.0. https://doi.org/10.15468/inygc6 (16 records)
- CSIC-Real Jardín Botánico-Colección de Plantas Vasculares (MA). CC BY-NC 4.0. https://doi.org/10.15468/mug7kr (15 records)
- Plant species occurrences recorded from selected sites in the upper Tana River Basin, Kenya. CC BY-NC 4.0. https://doi.org/10.15468/a5iokr (12 records)
- Occurrence of plant species along Loduare - Golini Road, Ngorongoro Conservation Area, Arusha, Tanzania. CC BY-NC 4.0. https://doi.org/10.15468/dup5d7 (12 records)
- Plant species occurrences recorded from selected sites in the lower Tana River Basin, Kenya. CC0 1.0. https://doi.org/10.15468/fgnkgn (11 records)
- The AAU Herbarium Database. CC BY 4.0. https://doi.org/10.15468/7uigwo (11 records)
- Moscow University Herbarium (MW). CC BY 4.0. https://doi.org/10.15468/cpnhcc (9 records)
- Plant species occurrences recorded from selected sites in the mid Tana River Basin, Kenya. CC0 1.0. https://doi.org/10.15468/u8qbdj (9 records)
- Tracheophyte records by Alexey P. Seregin from iNaturalist (needs id level). CC BY 4.0. https://doi.org/10.15468/kmpe92 (8 records)
- NABU|naturgucker. CC BY 4.0. https://doi.org/10.15468/uc1apo (6 records)
- Pl@ntNet automatically identified occurrences. CC BY 4.0. https://doi.org/10.15468/mma2ec (6 records)
- Institut Botanic de Barcelona (IBB), CSIC-CMCNB – BC-Plantae. CC BY-NC 4.0. https://doi.org/10.15470/kpzouc (6 records)
- INSDC Sequences. CC BY 4.0. https://doi.org/10.15468/sbmztx (6 records)
- Ecological and floristic study of Hirmi woodland vegetation in Tigray Region, Northern Ethiopia. CC BY 4.0. https://doi.org/10.15468/c3xwdh (5 records)
- Herbarium Senckenbergianum (FR). CC BY 4.0. https://doi.org/10.15468/ucmdjy (5 records)
- Natural History Museum (London) Collection Specimens. CC0 1.0. https://doi.org/10.5519/qd.pyi4qz2z (5 records)
- KSA Flora Survey 2013. CC0 1.0. https://doi.org/10.15468/jqm83d (5 records)
- The New York Botanical Garden Herbarium (NY). CC0 1.0. https://doi.org/10.15468/6e8nje (5 records)
- African Plants - a photo guide. CC BY 4.0. https://doi.org/10.15468/r9azth (4 records)
- University of Vienna, Institute for Botany - Herbarium WU. CC BY 4.0. https://doi.org/10.15468/tnj8wm (4 records)
- NHMD Vascular Plants Collection. CC BY 4.0. https://doi.org/10.15468/4zygkn (4 records)
- Data from CRSN herbarium digitization initiative under BID-funded project. CC BY 4.0. https://doi.org/10.15468/ra9vp0 (4 records)
- Bioversity Collecting Mission Database. CC BY-NC 4.0. https://doi.org/10.15468/ulk1iz (3 records)
- United Herbaria of the University and ETH Zurich. CC BY 4.0. https://doi.org/10.15468/tjvqci (3 records)
- Royal Botanic Garden Edinburgh Living Plant Collections (E). CC BY-NC 4.0. https://doi.org/10.15468/bkzv1l (2 records)
- Botanical Research Institute of Texas, Philecology Herbarium. CC0 1.0. https://doi.org/10.15468/7nd66f (2 records)
- Mound building termites contribute to savanna vegetation heterogeneity- woody plants, forbs and graminoids. CC BY 4.0. https://doi.org/10.15468/jgqm7v (2 records)
- Lund University Biological Museum - Botanical collection (LD). CC BY-NC 4.0. https://doi.org/10.15468/c4w4co (2 records)
- Some Angiosperm Data of the Forest Herbarium Ibadan (FHI) Nigeria. CC BY-NC 4.0. https://doi.org/10.15468/uhnd5n (2 records)
- Palacký University Olomouc - Herbarium OL. CC BY 4.0. https://doi.org/10.15468/bxms8d (1 records)
- Observation.org, Nature data from around the World. CC BY-NC 4.0. https://doi.org/10.15468/5nilie (1 records)
- CAS Botany (BOT). CC0 1.0. https://doi.org/10.15468/7gudyo (1 records)
- Botanical Database of Southern Africa (BODATSA): Botanical Collections. CC BY 4.0. https://doi.org/10.15468/2aki0q (1 records)
- DAV - University of California, Davis Center for Plant Diversity - Vascular Plants. CC BY-NC 4.0. https://doi.org/10.15468/on4axg (1 records)
- University of Georgia Herbarium. CC BY-NC 4.0. https://doi.org/10.15468/weknsr (1 records)
- General Herbarium – Cryptogamy & Phanerogamy (CJBG-G) of Jardin botanique de Genève. CC BY 4.0. https://doi.org/10.15468/rvjdu1 (1 records)
- Royal Botanic Gardens, Kew - Economic Botany Collection Specimens. CC BY 4.0. https://doi.org/10.15468/c3dx8a (1 records)
- University of North Carolina at Chapel Hill Herbarium: Vascular Plants. CC BY-NC 4.0. https://doi.org/10.15468/63vxjd (1 records)
