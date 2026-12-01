# The people who mapped Africa's big cities

Day 16: Collaborative map | #30DayMapChallenge 2026 | Version 2

## Versions

- v1 (built 2026-11-17): the 49 cities of a million or more. Its files are kept: `outputs/Africa_Mappers_Day16_Collaborative_v1*.png` and `_facebook.jpg`, `outputs/Africa_Mappers_By_City.csv`, `outputs/Africa_Mappers_Key_numbers.json`, and the scripts, data, README, metadata and post text of that build in `v1_snapshot/`.
- v2 (this one, built 2026-11-17): v1 plus Hargeisa, added by choice as city number 50: Natural Earth's own population figure for it is 477,876, below the cutoff. The map says so in its subtitle and source line. The 49 other cities, their ids, boxes and counts are identical to v1 (compared in code); four label blocks near the Horn of Africa (Addis Ababa, Nairobi, Kampala, Mogadishu) were placed again because the search for free places runs over all labels. The Gulf of Guinea inset is unchanged. Files: `outputs/*_v2*`, `Africa_Mappers_By_City_v2.csv`, `Africa_Mappers_Key_numbers_v2.json`.

## What this is

Day 16 of the challenge is "Collaborative map". OpenStreetMap is a map made by strangers, so this map shows them. For each of 49 African cities of a million or more, and for Hargeisa, a circle gives the number of different mappers (OpenStreetMap accounts) who ever edited a building or a road within 20 km of the city's point (circle area in proportion to the count), and ten small bars give the number active in each year from 2016 to 2025. Each city's bars are scaled to its own busiest year, drawn in orange, so the bars show the shape of its history (steady, or a burst of people at once) and the circle shows its size. No mapper is named. The full table is `outputs/Africa_Mappers_By_City_v2.csv`.

Largest circles: Durban (4,370), Kampala (4,169), Nairobi (3,918), Dar es Salaam (3,412), Lagos (3,111). Smallest: Ikare (114), Mbuji-Mayi (178), Hargeisa (377). Hargeisa has 377 mappers; its busiest year is 2024 with 73 (2.43 times the median of its other nine years, 30), just under the 2.5 used for a burst, so no year is written under its bars. 24 of the 50 cities have a clear burst (busiest year with at least 50 mappers and at least 2.5 times the median of the other nine years); the year is written under their bars, for example Lagos 2021, Khartoum 2025, Alexandria 2023, Abidjan 2020, Kano 2021, Durban 2022, Ibadan 2025, Tripoli 2022; the rest are in the table. The data show when, not why: nothing here says what caused a burst (a mapping drive, a disaster response, an import).

## Sources used

- Counts: the ohsome API (HeiGIT, Heidelberg Institute for Geoinformation Technology), which answers questions about the full history of OpenStreetMap; version 1.10.4, data until 2026-07-27T09:00Z; no login. Three questions for each city's box (`fetch_counts.py`): mappers ever (2007-10-08 to 2026-01-01), mappers active in each year 2016 to 2025, and buildings drawn as areas on 2026-01-01 (a size measure only; it does not separate hand-drawn from imported). Filter for the mappers: `building=* or highway=*`. All 150 raw answers are kept in `downloads/ohsome/` with their request, time and duration. Two fetch runs, no failures: fetch_log.json: 147 queries, 2303 s, finished 2026-11-17T17:58:23Z; fetch_log_20261117T184252Z.json: 3 queries, 11 s, finished 2026-11-17T18:42:52Z. The first run fetched the 49 cities of v1; the second added Hargeisa about 80 minutes later. The service's data date and version were unchanged when checked after the second run.
- Terms (the ohsome copyrights page, read 2026-11-17): the data and statistics are based on data by (c) OpenStreetMap contributors; the database is licensed under ODbL 1.0; aggregated results can be considered facts, and the provenance should be acknowledged by crediting HeiGIT. The image and the post carry "(c) OpenStreetMap contributors (ODbL)" and "ohsome API (HeiGIT)".
- Cities, coast, borders, lakes: Natural Earth 1:10m (populated places, countries, land boundary lines, lakes), the files downloaded for Day 12 (`12_power/East_Africa_Wind_Package/downloads/natural_earth/`) and read by path; SHA-256 checksums in `data/select_log.json`, `data/geometry_log.json` and `SOURCE_METADATA.json`. Hargeisa is the place named "Hargeisa" in the populated-places file (its ASCII spelling there is Hargeysa), listed under the unit Somaliland. The Natural Earth terms were not re-read for this map.

## Method

- Cities (`select_cities.py`): the 53 Natural Earth places in African country units with `pop_max` of 1,000,000 or more (Natural Earth's own figure). Two places closer than 40 km would have overlapping boxes and count the same mappers twice, so the smaller is folded into the larger: Benoni into Johannesburg, El Giza into Cairo, Omdurman into Khartoum, Brazzaville into Kinshasa. That leaves 49. (Omdurman is inside the Khartoum circle; Brazzaville inside Kinshasa.) Then the named extra, Hargeisa, is added: it must be in an African unit, below the cutoff and at least 40 km from every kept city (asserted). Extras get the next ids, so the ids of the 49 do not change.
- Box: 40 km by 40 km on the ground, centred on the Natural Earth point, which is not always the middle of the city. A count is for the box, not for the official city.
- Base map (`prepare_geometry.py`): Lambert azimuthal equal-area centred on 20 E, 2 N; land from the African units; coast as their outline; borders where both sides are African, with the lines Natural Earth flags as something other than a plain boundary drawn dashed and no words; lakes as exterior rings only.
- Drawing (`make_map.py`): circle area in proportion to the count; bars per city; 15 cities on the Gulf of Guinea coast (Abidjan, Abuja, Accra, Benin City, and others) are labelled in an enlarged inset (439 km an inch against 790 on the main map) because they are too close for labels beside their circles; elsewhere a label is moved off its city when neighbours crowd it and joined by a thin line. Labels are placed by a deterministic search over placement orders (fixed seed; 24 directions, eight distances). In the final layout there are 0 lines through another label and 0 crossing lines on the main map, and 0 and 0 in the inset; 0 lines cross another city's circle in the inset and 1 on the main map (Vereeniging's circle lies inside Johannesburg's, so its line cannot avoid it).

## Contents

- `select_cities.py`, `fetch_counts.py` (network; resumable, never fetches a file twice, one log per run), `prepare_geometry.py`, `prepare_data.py`, `validate_counts.py` (network), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day16_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Africa_Mappers_Day16_Collaborative_v2.png` (3600 x 4200 px, 300 dpi), `_v2_600dpi.png` (7200 x 8400 px), `_v2_facebook.jpg` (1755 x 2048 px), `Africa_Mappers_By_City_v2.csv`, `Africa_Mappers_Key_numbers_v2.json`; the v1 files beside them.
- `data/` (cities, tidy counts, base geometry, logs), `downloads/ohsome/` (raw answers and fetch logs), `v1_snapshot/` (the v1 build).
- Posting copies: `../africa_mappers_linkedin maps/` (600 dpi PNG and the post text) and `../africa_mappers_facebook maps/` (JPEG): v2 only.

## Interpretation limits

- A mapper is an OpenStreetMap account. One person can have several; organised mapping drives, imports and bots are accounts too. A count of accounts is not a count of residents or local people.
- Only edits to objects tagged `building` or `highway` are counted: not water, land use, shops or other features. A city mapped mainly for those would look smaller.
- "Active in a year" means the account edited something there in that year; it is not "new in that year". The ten years 2016 to 2025 are whole calendar years; "ever" starts at 2007-10-08, the start of the data.
- A burst of people in one year is a fact of the data. Its cause is not in the data.
- Each count is for a 40 km box around Natural Earth's point. A box can hold neighbouring towns that are not in the list. An account that edited in two boxes counts in each. Natural Earth's `pop_max` is its own figure and some entries are odd: Ikare is listed as a city of a million yet has 114 mappers in its box; cities Natural Earth puts below a million are left out, except Hargeisa, which was added by choice. Other population estimates for Hargeisa were not looked at.
- Buildings per mapper range widely (Ibadan 861 to Fez 8 in the table; Hargeisa 39): where buildings were imported, a few accounts can account for many of them.
- Equal-area projection: shapes are bent a little away from the centre; the 1,000 km scale bar is true at the centre of the map only.

## Checks

Done:

- Every answer has the time stamps that were asked for and whole, non-negative counts; for every city the number of mappers ever is at least its busiest single year (asserted in `prepare_data.py`; `data/mappers.json`, "checks").
- The first 49 cities of v2 are identical to v1 in id, name, box, counts and projected point (compared in code).
- `validate_counts.py` (`data/validation_log.json`, v2 run), for Port Elizabeth, Huambo, Luanda, Hargeisa: asking the service again gave identical answers (ever and all ten years); a 10 km box inside the 40 km box counted fewer mappers (Port Elizabeth 501 against 764, Huambo 353 against 543, Luanda 494 against 897, Hargeisa 328 against 377). The three cities of v1 were checked the same way in the v1 run (`v1_snapshot/data/validation_log.json`) with the same results.
- A second service, Overpass (the live OpenStreetMap database), finds fewer accounts that made the current version of a building or road way in the 10 km box than ohsome counted ever for the same box. The two figures measure different things, so they are not expected to be equal; this is a sanity bound, not a match. Overpass answered HTTP 502 for Huambo in the v1 run and for Port Elizabeth, Luanda in the v2 run, so each city has the bound from the run in which it answered: v1 run: Port Elizabeth 305 against 501, Luanda 328 against 494; v2 run: Huambo 310 against 353, Hargeisa 217 against 328.
- The 50 boxes are 40 km by 40 km within 0.1 km.
- The layout is checked after placement in `make_map.py`: every label lies inside its window and clear of the legend, the scale bar, the inset, every circle and every other label; the legend, scale bar and inset lie over sea; the title and subtitle fit the page.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. (Label widths are measured at a fixed 300 dpi: measured at the output resolution, the layout differed slightly between 300 and 600 dpi.)
- The whole 300 dpi PNG was looked at and the Facebook JPEG was opened; the 600 dpi PNG at full size in a crop of the Horn of Africa and a crop of the source lines; the Gulf of Guinea inset is in the same positions as in v1 (compared in code), and v1's inset was looked at in full-size crops.
- The posting copies are byte-identical to the package outputs (SHA-256).

Not done:

- A second-route check of the counts for the other 46 cities.
- A comparison with OpenStreetMap statistics sites; any attempt to tell imports and bots from people; a count of accounts that appear in more than one city.
- Other population figures for Hargeisa.
- A look at how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I select_cities.py
python3 -I fetch_counts.py        # network; fetches only answers not on disk; about 38 minutes for all 150
python3 -I prepare_geometry.py
python3 -I prepare_data.py
python3 -I validate_counts.py     # network
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The plan named 53 cities, circles by mappers and bars by year. Four pairs of places are closer than 40 km, so v1 had 49. The first drawing placed labels beside their circles and crossed lines and boxes in West Africa; a stricter rule pushed labels far from their circles and made it unclear which belonged to which, so the crowded Gulf of Guinea coast got its own enlarged inset. A later pass counted lines that cross another city's circle (three at first) and raised their cost in the placement search; the inset now has none. Requests for whole countries and for all of Africa at once timed out, so the counts are per city box, which the service answers in seconds to minutes. In the plan Omdurman was expected to peak in 2025; here it sits inside Khartoum, which peaks in 2025. After v1, Hargeisa was missed on the map because Natural Earth's figure for it is under a million; it was added as v2, with the reason printed on the map.
