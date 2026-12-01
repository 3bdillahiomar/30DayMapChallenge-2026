# Hargeisa's buildings in OpenStreetMap, May and June 2026

Day 21: OpenStreetMap | #30DayMapChallenge 2026 | Version 1 | second of three maps made for the day

The first map of the day is `../Hargeisa_Street_Names_Package/` (the streets and their names); the third is `../Hargeisa_Road_Sessions_Package/` (the roads and the editing sessions that drew them).

## What this is

A look at what happened to the building layer of OpenStreetMap in the box 43.95 to 44.17 E, 9.45 to 9.66 N, which holds Hargeisa. Until 23 May 2026 it held 14,470 buildings. On 24 May 82,734 more were added, in 16 changesets (numbered batches of edits) between 07:58 and 20:03 UTC. 46,542 of the added buildings were deleted, 46,494 of them on 9 and 10 June; 36,192 were still there at the end of the data (27 July). The map puts one square, at its centre, for every building: dark for those already there on 23 May, teal for those added and kept, terracotta for those added and deleted. Under it, the number of buildings in the box from 15 April to 27 July, drawn from the exact times of the edits.

Nothing is estimated and no editor is named. **The data say what was added and deleted and when, not why.** Nothing in this package examines the cause.

## What the map shows

- Buildings in the box: 14,468 on 1 May, 14,470 at the end of 23 May, 97,115 on 25 May (a factor of 6.7), 53,291 on 10 June at 00:00 UTC (in the middle of the deletions), 50,621 on 11 June, 50,619 at the end of the data. These are the replay's numbers and equal ohsome's own counts (see "Checks").
- The additions came in 5 separate hours of 24 May UTC (hours and numbers: 07:00 1,654, 08:00 28,231, 15:00 27,587, 19:00 16,881, 20:00 8,381), the first at 07:58:44 and the last at 20:03:52. Three changesets hold exactly 10,000 buildings.
- The deletions: 05-24 14:00 89, 06-09 19:00 12,604, 06-09 20:00 12,786, 06-09 21:00 2,207, 06-09 22:00 10,725, 06-09 23:00 5,502, 06-10 00:00 2,670, 06-14 16:00 3. The main deletion ran from 2026-06-09 19:22 to 2026-06-10 00:04 UTC, in 408 changesets of between 3 and 148 buildings (median 115). 46,494 of the deleted buildings went on 9 and 10 June; 48 on other days. 44 of the earlier buildings were also deleted after 24 May.
- The batches fall in blocks. Of the 16 changesets that added buildings, 9 were deleted entirely and 7 were almost entirely kept (none had more than 0.4 per cent deleted); none is in between. Table (UTC times of the first and last building added; the changeset numbers are public OpenStreetMap numbers):

| Added | Changeset | Buildings | Deleted | Still there on 27 July |
|---|---|---|---|---|
| 07:58 to 07:59 | 183095269 | 1,654 | 1,654 | 0 |
| 08:00 to 08:03 | 183095349 | 6,690 | 6,690 | 0 |
| 08:04 to 08:06 | 183095474 | 3,896 | 3,896 | 0 |
| 08:35 to 08:35 | 183096563 | 3,204 | 12 | 3,192 |
| 08:35 to 08:35 | 183096585 | 10,000 | 26 | 9,974 |
| 08:35 to 08:36 | 183096609 | 4,441 | 10 | 4,431 |
| 15:02 to 15:02 | 183112403 | 5,209 | 0 | 5,209 |
| 15:02 to 15:02 | 183112422 | 5,005 | 0 | 5,005 |
| 15:31 to 15:31 | 183113732 | 405 | 405 | 0 |
| 15:31 to 15:31 | 183113753 | 10,000 | 10,000 | 0 |
| 15:31 to 15:32 | 183113774 | 6,968 | 6,968 | 0 |
| 19:24 to 19:24 | 183123842 | 2,936 | 2,936 | 0 |
| 19:24 to 19:24 | 183123855 | 10,000 | 10,000 | 0 |
| 19:24 to 19:24 | 183123871 | 3,945 | 3,945 | 0 |
| 20:03 to 20:03 | 183125417 | 4,511 | 0 | 4,511 |
| 20:03 to 20:03 | 183125427 | 3,870 | 0 | 3,870 |

- Overlap, a plain measure and not a test for duplicates: of the 46,542 added and deleted buildings, 6 have the centre of an earlier building within 5 m, and none has the centre of an added and kept building within 5 m; of the 36,192 added and kept, 21 have an earlier building's centre within 5 m. Within 5 m of another building added on 24 May: 311 of the deleted, 159 of the kept. So the added buildings are in other places than the earlier ones, and the deleted ones are in other places than the kept ones.

## Sources used

- The ohsome API (HeiGIT, Heidelberg Institute for Geoinformation Technology), `contributions/centroid`, filter `building=* and type:way`, `properties=metadata`, version 1.10.4, data until 2026-07-27T09:00Z: every contribution (a new version of an object: a creation, a change or a deletion) to a way tagged building in the box, 2007-10-08 to 2026-07-27 09:00 UTC, 157,205 contributions in 30 windows of time (a window holding more than 25,000 is split by time). For each: OSM id, version, time, changeset number, creation or deletion, and the centroid (a deletion has none). No editor name is asked for. Raw answers in `downloads/ohsome/`.
- The OpenStreetMap API (https://api.openstreetmap.org/api/0.6/way/ID/history.json), 30 requests for the spot check; the answers are in `downloads/osm_api/`. The OpenStreetMap API usage policy was not read.
- Licence and credit (the OpenStreetMap copyright page, https://www.openstreetmap.org/copyright, read 2026-11-18): the data are open under the Open Database License (ODbL); users must credit OpenStreetMap and its contributors and make clear that the data are available under the ODbL; a work that alters or builds upon the data may be distributed only under the same licence. The image carries "(c) OpenStreetMap contributors" and the ODbL statement with the address. Whether the image counts as a produced work under the ODbL, and what the share-alike clause then asks, was not examined.
- No other data are used.

## Method

- `fetch_buildings.py` downloads the contributions in windows of time, checking each window's rows against the service's count before and after.
- `prepare_data.py` replays the contributions in time order, one OSM id at a time: an id is present after a creation or a change and absent after a deletion. 157 ids from 2013 to 2020 were deleted and later restored (ohsome reports the restoration as a second creation); they do not touch May to July 2026. A building's position is the centroid of its latest version before deletion. Classes: earlier (created before 24 May and present on 23 May; 5,786 more were already gone by then and are not drawn), added and kept, added and deleted, other (1 building, created on 27 July, not drawn separately). The positions are projected to a Lambert azimuthal equal-area projection centred on Hargeisa (44.06 E, 9.56 N) and rounded to 0.1 m.
- `make_map.py` draws one square per building (about 19 m wide, whatever the building's size) in the central 17.5 x 11.2 km of the box (146 buildings outside it are not drawn), and the timeline from `data/timeline.csv`.

## Contents

- `fetch_buildings.py` (network; never fetches a window twice), `prepare_data.py`, `validate_buildings.py` (network), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day21_Buildings_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Hargeisa_Building_Surge_Day21_OpenStreetMap_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Hargeisa_Building_Changesets.csv` (the 16 batches); `Hargeisa_Building_Surge_Key_numbers.json`.
- `data/buildings.csv` (one row a building id: class, creation and deletion times and changesets, position), `data/timeline.csv`, `data/daily_counts.csv`, `data/buildings_log.json`, `data/validation_log.json`; `downloads/` (raw answers).
- Posting copies: `../hargeisa_building_surge_linkedin maps/` (600 dpi PNG and the post text) and `../hargeisa_building_surge_facebook maps/` (JPEG).

## Interpretation limits

- The data do not say who added the buildings or why they were deleted. An import, an automated upload, duplicates and a clean-up are all possible readings; none is claimed or examined.
- A building is a way tagged `building`; its id is its identity. A building deleted and re-uploaded with a new id counts as one deleted and one added.
- The squares are centres drawn about 19 m wide; they show where buildings are, not their shapes or sizes. The box is a box, not the city's boundary.
- The history ends on 2026-07-27 09:00 UTC, the end of the service's data. Whether the 36,192 kept buildings are still there today, and whether the deleted ones came back, is not in the picture.
- Whether the added buildings, kept or deleted, match real buildings on the ground was not checked.

## Checks

Done (`data/validation_log.json`, run 2026-11-18T10:33:55Z):

- The windows add up to the service's count of the whole period; each window's rows equal its count before and after the download (asserted); no contribution is repeated; every id begins with a creation; every non-deletion has a position (asserted).
- The building layer rebuilt from the edits equals ohsome's own count of buildings, a different question that does not use the contributions, at ten dates, exactly: 2026-05-01 14,468, 2026-05-23 14,470, 2026-05-24 14,470, 2026-05-25 97,115, 2026-06-01 97,115, 2026-06-09 97,115, 2026-06-10 53,291, 2026-06-11 50,621, 2026-07-01 50,618, 2026-07-27 50,619.
- 30 building ids drawn at random (seed 21; ten added and deleted, ten added and kept, ten earlier) were asked for again from the OpenStreetMap API's own history: creation time and changeset, deletion time and changeset, visibility and number of versions all equal the table's.
- The service's count of contributions on 24 May (82,823) equals the replay's creations plus deletions that day, and its count for 9 to 10 June (46,494) equals the replay's deletions.
- The overlap counts, done again by brute force over every pair, equal the spatial-hash counts; earlier + kept + created later - earlier deleted = buildings present at the end (50,619).
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG was looked at, the 600 dpi PNG at full size in two crops (the middle of the city; the timeline, legend and sources), and the Facebook JPEG was opened.
- The numbers in the post (14,470; 82,734 between 07:58 and 20:03; 16 batches; 46,494; 36,192; 50,619; nine and seven batches; 6.7 times; 47.9 per cent) were recomputed from the tables.

Not done:

- The cause of the additions and the deletions; whether the buildings match the ground; the OpenStreetMap API usage policy; whether the image is a produced work under the ODbL; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_buildings.py     # network, a few minutes
python3 -I prepare_data.py
python3 -I validate_buildings.py  # network (ohsome, and 30 requests to the OpenStreetMap API)
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The idea came from counts on 2026-11-18: 14,468 buildings in the Hargeisa box on 1 May, 97,115 on 1 June and 50,618 on 1 July. A first look at 2 x 2 km showed that every building created on 24 May there was deleted on 9 to 10 June, so the history was fetched in full. The first replay assumed that no id changes after its deletion; 157 old ids do (deleted and restored, 2013 to 2020), so the replay became a sweep through all events in time order. The first validation differed by one building at the last date (the fetch ended at 00:00 UTC on 27 July, the service's data at 09:00) and by one in the overlap count (the table rounds positions to 0.1 m and the first count did not); both were corrected.
