# When Hargeisa's roads were added to OpenStreetMap

Day 21: OpenStreetMap | #30DayMapChallenge 2026 | Version 1 | third of three maps made for the day

The first map of the day is `../Hargeisa_Street_Names_Package/` (the streets and their names); the second is `../Hargeisa_Building_Surge_Package/` (the buildings added and deleted in May and June 2026). This package reads the first one's road table.

## What this is

Every way tagged `highway` that OpenStreetMap holds in the box 43.95 to 44.17 E, 9.45 to 9.66 N on 18 November 2026 (10,342 ways), each joined to the edit that created it, and coloured by the burst of work in which that happened. A day is "busy" if at least 100 of today's roads were created on it; busy days no more than 8 days apart form one burst; a road belongs to a burst if its creation day lies between the burst's first and last busy day. There are 8 bursts. They hold 6,727 roads (65.0 per cent of the 10,342; 1,400.4 km) and cover 41 calendar days. The other 3,284 roads (1,262.2 km) were created on other days, and 331 roads (92.9 km) are newer than the history: they were created after 27 July 2026. Under the map, the roads created in each month from 2011 to 2026.

Nothing is estimated and no editor is named. **The data say when a road was created and in which changeset (the numbered batch of edits), not who made the edit, how, or why.** An import, a survey, tracing from imagery and a clean-up are all possible readings; none is claimed or examined.

## What the map shows

| Burst | Colour | Busy days | Roads today | km in box | Main roads | Changesets | Largest changeset |
|---|---|---|---|---|---|---|---|
| 1 | ochre | 22 August 2011 | 1,656 | 273.7 | 19 | 5 | 9098907 (1,505 roads) |
| 2 | violet | 30 November 2015 | 297 | 121.0 | 1 | 14 | 35671730 (97 roads) |
| 3 | green | 21 April 2016 | 370 | 135.8 | 35 | 14 | 38770400 (76 roads) |
| 4 | teal | 8 May 2018 to 28 May 2018 | 3,162 | 586.4 | 24 | 246 | 58969825 (46 roads) |
| 5 | terracotta | 27 December 2021 to 1 January 2022 | 602 | 96.1 | 0 | 21 | 115627587 (50 roads) |
| 6 | brown | 23 April 2024 to 1 May 2024 | 252 | 68.4 | 0 | 5 | 150747324 (126 roads) |
| 7 | blue | 22 December 2025 | 222 | 67.3 | 0 | 1 | 176285148 (222 roads) |
| 8 | dark navy | 12 April 2026 | 166 | 51.8 | 0 | 1 | 181244069 (166 roads) |

- Burst 1 (22 August 2011): 1,656 of today's roads, 1,505 of them from one changeset. Burst 4 (8 to 28 May 2018) is the largest: 3,162 roads in 246 changesets on 14 busy days. Bursts 7 and 8 are one changeset each.
- Roads still in OpenStreetMap, by year of creation: 2008 1, 2010 1, 2011 1,669, 2013 55, 2014 271, 2015 454, 2016 569, 2017 101, 2018 3,453, 2019 327, 2020 101, 2021 306, 2022 606, 2023 435, 2024 620, 2025 647, 2026 395.
- 978 changesets created today's roads; the five largest hold 1,505, 222, 166, 126, 97 roads.
- 752 roads lie wholly outside the map frame (the box reaches beyond it) and are not drawn; they are in the table.

### How much the headline depends on the rule

The rule (a minimum of 100 roads a day, a gap of 8 days) is mine. `burst_rule_sensitivity.py` repeats it for other values (`data/burst_rule_sensitivity.json`). The share of all 10,342 roads:

| Minimum roads a day | Gap (days) | Bursts | Days covered | Roads in bursts | Share of all roads (%) |
|---|---|---|---|---|---|
| 50 | 3 | 19 | 41 | 7,494 | 72.5 |
| 50 | 8 | 17 | 52 | 7,514 | 72.7 |
| 50 | 14 | 17 | 52 | 7,514 | 72.7 |
| 100 | 3 | 11 | 27 | 6,613 | 63.9 |
| 100 | 8 | 8 | 41 | 6,727 | 65.0 |
| 100 | 14 | 8 | 41 | 6,727 | 65.0 |
| 200 | 3 | 7 | 19 | 5,442 | 52.6 |
| 200 | 8 | 6 | 23 | 5,442 | 52.6 |
| 200 | 14 | 6 | 23 | 5,442 | 52.6 |

The minimum matters (53 to 73 per cent); the gap hardly does between 8 and 14 days. The post states the rule and gives the range.

## Sources used

- The first map's road table, `../Hargeisa_Street_Names_Package/data/ways.csv` and `ways.npz` (10,342 ways from the Overpass API, 18 November 2026). `prepare_data.py` checks their SHA-256 against that package's `SOURCE_METADATA.json` and copies them to `data/street_ways.*`.
- The ohsome API (HeiGIT, Heidelberg Institute for Geoinformation Technology), `contributions/centroid`, filter `highway=* and type:way`, `properties=metadata`, version 1.10.4, data until 2026-07-27T09:00Z: every contribution (a new version of an object: a creation, a change or a deletion) to a way tagged highway in the box, 2007-10-08 to 2026-07-27 09:00 UTC, 69,631 contributions for 23,876 ids in 12 windows of time (a window holding more than 25,000 is split by time). For each: OSM id, version, time, changeset number, creation or deletion, and the centroid (not used). No editor name is asked for. Raw answers in `downloads/ohsome/`.
- The OpenStreetMap API (https://api.openstreetmap.org/api/0.6/way/ID/1.json), 50 requests for the checks; the answers are in `downloads/osm_api/`. The OpenStreetMap API usage policy was not read.
- The ohsome counts of highway ways at 1 January 2012 to 2026 and on 2026-07-27, fetched for the first map (`../Hargeisa_Street_Names_Package/downloads/ohsome/`), used in the check.
- Licence and credit (the OpenStreetMap copyright page, https://www.openstreetmap.org/copyright, read 2026-11-18): the data are open under the Open Database License (ODbL); users must credit OpenStreetMap and its contributors and make clear that the data are available under the ODbL; a work that alters or builds upon the data may be distributed only under the same licence. The image carries "(c) OpenStreetMap contributors" and the ODbL statement with the address. Whether the image counts as a produced work under the ODbL, and what the share-alike clause then asks, was not examined.
- No other data are used.

## Method

- `fetch_roads.py` downloads the contributions in windows of time, checking each window's rows against the service's count before and after (all rows equal; the windows add up to the count of the whole period, 69,631).
- `prepare_data.py` takes, for each road that exists today, the first creation contribution of its id: its time and changeset. 10,011 of the 10,342 roads have one. The other 331 have no contribution at all; their ids (1,545,050,509 and above) are larger than every id the history holds (1,545,021,957), which is asserted, so they were created after 27 July 2026 09:00 UTC. It then finds the busy days and the bursts, writes the tables, and replays the road layer at the dates of the ohsome history for the check.
- `make_map.py` draws every road as a line in a local equal-area projection (Lambert azimuthal equal-area centred on Hargeisa, 44.06 E, 9.56 N): in the colour of its burst, grey for other days, a pale line for the newer roads; main roads (trunk, primary, secondary, tertiary and their links) are thicker. The monthly chart is stacked by burst; grey is the roads created on other days.

## Contents

- `fetch_roads.py` (network; never fetches a window twice), `prepare_data.py`, `burst_rule_sensitivity.py`, `validate_roads.py` (network), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day21_Roads_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Hargeisa_Road_Sessions_Day21_OpenStreetMap_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Hargeisa_Road_Bursts.csv` (the 8 bursts); `Hargeisa_Road_Sessions_Key_numbers.json`.
- `data/roads.csv` (one row a road: id, highway, group, length in the box, class, creation time and changeset, named), `data/bursts.csv`, `data/monthly.csv`, `data/roads_log.json`, `data/burst_rule_sensitivity.json`, `data/validation_log.json`, `data/street_ways.*` (copies of the first map's table); `downloads/` (raw answers).
- Posting copies: `../hargeisa_road_sessions_linkedin maps/` (600 dpi PNG and the post text) and `../hargeisa_road_sessions_facebook maps/` (JPEG).

## Interpretation limits

- "Created" is the creation of the OpenStreetMap way. Splitting a road makes new ways at the time of the split, so a road can carry the date of a later edit that split an older one. A burst of splitting would show as a burst of creation.
- The history ends on 2026-07-27 09:00 UTC (the end of the service's data); the roads are those of 18 November 2026. A road that was created and deleted before 18 November is not in the picture, and a road changed after its creation shows its creation date.
- The bursts are the result of a rule of mine (see the table above); other rules give other bursts.
- The box is a box, not the city's boundary, and includes countryside tracks. 752 roads outside the frame are not drawn.
- Whether the roads match real roads on the ground, and how they came to be in OpenStreetMap, was not checked.

## Checks

Done (`data/validation_log.json`, 2026-11-18T10:51:34Z):

- The windows add up to the service's count of the whole period; each window's rows equal its count before and after the download (asserted); every road that exists today but has no contribution has an id larger than every id in the history (asserted).
- The road layer rebuilt from the contributions equals ohsome's own count of highway ways (a different question, which does not use the contributions) at 17 dates, exactly: 2012-01-01 3,708, 2013-01-01 3,708, 2014-01-01 3,630, 2015-01-01 3,349, 2016-01-01 3,751, 2017-01-01 3,290, 2018-01-01 3,390, 2019-01-01 6,915, 2020-01-01 7,167, 2021-01-01 7,209, 2022-01-01 7,513, 2023-01-01 8,131, 2024-01-01 8,495, 2025-01-01 9,058, 2026-01-01 9,672, 2026-07-27 10,030, 2026-07-27 10,035. The last date is ohsome's count asked again at 2026-07-27 09:00 UTC; the others are the counts fetched for the first map.
- 40 roads drawn at random (seed 21) were asked for from the OpenStreetMap API (first version of the way): the changeset and the calendar day (UTC) equal the creation record in all 40. The time of the day equals it in 36; in 4 it differs (1 s, 33 s, 1 s, 172 s; the table's time is the later). I first required equal seconds, the check stopped on those four, and I changed the test to changeset and day because the maps use only the day; the cause of the offset was not examined. No road was created in the first five minutes after midnight UTC (0 roads), so such an offset cannot move a road to the day before.
- 10 of the 331 newest roads (those with no contribution), drawn at random, were asked for from the OpenStreetMap API: all 10 were first created after the end of the history (the earliest: 2026-07-28T12:30:25Z).
- The bursts, found again by a second implementation, are the same (8); the roads in bursts (6,727) + on other days (3,284) + newer (331) = 10,342.
- A rough count of the pixels of each burst colour in the 300 dpi map (a tolerance of 24 in summed RGB distance, over an approximate map frame) gave 241 to 254 pixels per kilometre of burst length for bursts 1, 2, 4, 5 and 6, 182 and 191 for bursts 8 and 7, and 416 for burst 3, which has the most main roads (35 of 370; main roads are drawn thicker). It was a look for a wrongly assigned colour and found none; it is not a measurement.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG was looked at, the monthly chart at 300 dpi, the 600 dpi PNG at full size in a crop of the centre of the city, and the Facebook JPEG was opened.
- The numbers in the post (65 per cent; 41 days; 388 days; 8 May to 28 May 2018 with 3,162 roads and 586 km; 22 August 2011 with 1,656 roads and 1,505 in one changeset; 222 and 166 roads in one changeset each; 3,284; 331; 17 dates; 73 and 53 per cent) were recomputed from the tables.

Not done:

- Who made the edits and why; whether the roads match the ground; the OpenStreetMap API usage policy; whether the image is a produced work under the ODbL; how the image displays on LinkedIn and Facebook; the cause of the 1 to 172 second offsets in the creation time.

## Reproduce

```bash
python3 -I fetch_roads.py            # network, about a minute
python3 -I prepare_data.py           # needs ../Hargeisa_Street_Names_Package/
python3 -I burst_rule_sensitivity.py
python3 -I validate_roads.py         # network (ohsome, and 50 requests to the OpenStreetMap API)
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The idea was to colour each road by the editing session that created it, with no editor's name. The first title ("The days that drew Hargeisa's roads") implied hand drawing, which the data cannot show, and became the plain "When Hargeisa's roads were added to OpenStreetMap". The first validation stopped on the time of day (see Checks). I then tested the headline against other thresholds; it moves with the minimum roads a day, so the post states the rule and the range.
