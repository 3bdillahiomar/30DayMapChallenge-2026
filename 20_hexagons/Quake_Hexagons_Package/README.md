# Earthquakes in the Horn of Africa and Arabia, 1973 to 2025

Day 20: Hexagons | #30DayMapChallenge 2026 | Version 1

## What this is

The theme is "Hexagons, the good old bestagons." Every earthquake of magnitude 4.5 or more in the USGS catalogue from 1 January 1973 to 31 December 2025 is put in the regular hexagon that contains its centre, and the hexagon is coloured by how many earthquakes it holds. The hexagons are 6,495.2 km2 each (a side of 50 km) and are laid on a Lambert azimuthal equal-area projection centred on 45 E, 9.5 N, so every cell has the same area. A hexagon with no earthquake is left blank (faint outline). Rings mark the earthquakes of magnitude 6.5 or more inside the frame, with magnitude and year. The frame is the box 28 to 62 E, 5 S to 24 N, the frame of Day 19.

Nothing is smoothed, modelled or estimated: it is a count of recorded earthquakes. It shows where earthquakes were recorded, not how hazardous a place is.

## What the map shows

- 3,152 earthquakes were counted (2,425 of them inside the frame; the rest lie in the margin, so that hexagons on the edge of the frame are counted in full). They fall in 402 hexagons; 273 of the 1,825 hexagons whose centre is in the frame hold at least one (15 per cent).
- The dark belts follow the Red Sea, the Gulf of Aden, the Ethiopian rift and the ridge in the Arabian Sea (and, at the left edge, the western branch of the East African Rift). That these are places where plates are pulling apart is general knowledge, not something the data say.
- The darkest hexagon, centred at 40.22 E, 9.08 N on the Ethiopian rift, holds 126 earthquakes: 125 from 2024 and 2025 (38 and 87) and 1 before. 2025 alone has 160 earthquakes in the table, 108 of them in Ethiopia.
- The two biggest earthquakes of the 53 years are near Juba, South Sudan: M7.2 on 1990-05-20 and M7.1 on 1990-05-24. Four of the 10 ringed earthquakes are the 1990 sequence there.
- Around Hargeisa: 1 earthquake within 100 km (94 km away, 1980, magnitude 4.5), 11 within 200 km, 217 within 300 km; the nearest five are all from 1980. These are straight-line distances in the projected plane from the Natural Earth point for Hargeisa; the projection is not distance-true away from its centre, and Hargeisa is close to it.
- Counts by decade (1970s are 1973 to 1979): 1970s 308, 1980s 371, 1990s 461, 2000s 692, 2010s 749, 2020s 571. By magnitude band: 4.5-4.9 2,242, 5.0-5.4 713, 5.5-5.9 153, 6.0-6.4 32, 6.5+ 12.

Ringed earthquakes (magnitude 6.5 or more, inside the frame):

- 1977-12-28  M6.6  144 km NE of Massawa, Eritrea
- 1983-04-08  M6.7  Owen Fracture Zone region
- 1986-07-07  M6.5  Carlsberg Ridge
- 1989-08-20  M6.5  12 km ENE of Gâlâfi, Djibouti
- 1990-05-20  M7.2  69 km ENE of Juba, South Sudan
- 1990-05-24  M6.5  54 km NNE of Juba, South Sudan
- 1990-05-24  M7.1  63 km NNE of Juba, South Sudan
- 1990-07-09  M6.6  60 km N of Juba, South Sudan
- 1995-05-26  M6.5  Owen Fracture Zone region
- 2006-12-30  M6.6  156 km NW of Kilmia, Yemen

Two more of magnitude 6.5 or more (2000 and 2005, in Tanzania and the Democratic Republic of the Congo) lie south of the frame and have no ring.

Hexagons by colour class:

| Earthquakes in the hexagon | Hexagons | Earthquakes |
|---|---|---|
| 1 | 143 | 143 |
| 2 to 3 | 100 | 242 |
| 4 to 7 | 56 | 300 |
| 8 to 15 | 42 | 453 |
| 16 to 31 | 38 | 816 |
| 32 to 63 | 18 | 736 |
| 64 or more | 5 | 462 |

## Sources used

- Earthquakes: the USGS Earthquake Hazards Program's ComCat catalogue through its FDSN event web service, https://earthquake.usgs.gov/fdsnws/event/1/ (version 2.8.4; open, no login), fetched 2026-11-18T09:14:29Z to 2026-11-18T09:15:14Z. Filters: event type earthquake; magnitude 4.5 and above; 1973-01-01 up to 2026-01-01 in eleven windows of five years (the service documents a limit of 1,830 days for rectangle searches, "not enforced yet", and the windows keep to it); box 25 to 65 E, 8 S to 27 N (the frame plus a margin of one hexagon). Each window's row count equals the service's own count before and after the request. 33 requests, 26.2 seconds. All raw answers are in `downloads/usgs/`.
- Terms NOT read: the USGS credit and copyright page (https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits) answered HTTP 202 with an empty body to my request and to the fetch tool on 2026-11-18. The FDSN page, which was read, gives no citation rule; it says that automated applications should use the real-time GeoJSON feeds for displaying earthquake information (this map is a one-off analysis of a historical catalogue, not a live display). The credit on the map is "USGS Earthquake Hazards Program, ComCat catalogue". If USGS asks for more, add it before posting.
- Base map: Natural Earth 1:10m countries, land boundary lines, lakes and populated places (files from Day 12) and marine areas (file from Day 15), read by path; SHA-256 checksums in `data/geometry_log.json`. Natural Earth's terms were not re-read for this map.

## Method

- `fetch_usgs.py` fetches the windows and stores each answer with its request and time. `prepare_data.py` checks every event (an earthquake, magnitude 4.5 or more, inside the time and the box, unique id) and writes `data/events.csv` and `data/events_log.json`; nothing is dropped.
- `prepare_geometry.py` builds the base (the frame of Day 19, land, coast, borders with the lines Natural Earth marks otherwise dashed and no words, lakes, names) and the hexagons: a grid of regular hexagons (flat side up) on the projected plane with a cell centre at the origin; each event is projected and put in the hexagon that contains it (axial coordinates, cube rounding). As an independent check every event is also given to the nearest hexagon centre by brute force; the two assignments are identical.
- `make_map.py` draws the frame, the base, a faint outline for every hexagon of the grid that touches the frame, and the coloured hexagons (seven classes: 1; 2 to 3; 4 to 7; 8 to 15; 16 to 31; 32 to 63; 64 or more), then the rings and names. It asserts that every cell has the stated area, that titles fit the page, that no two names overlap or leave the frame, and that no legend text overlaps another.
- The colour classes are my choice (roughly doubling steps); the sequence runs from pale ochre through terracotta to a dark plum.

## Contents

- `fetch_usgs.py` (network; never fetches a window twice), `prepare_data.py`, `prepare_geometry.py`, `validate_events.py` (network), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day20_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Quake_Hexagons_Day20_Hexagons_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Quake_Hexagons_Cells.csv` (one row a hexagon with earthquakes: cell, centre longitude and latitude, count, largest magnitude, first and last year, colour class), `Quake_Hexagons_Key_numbers.json`.
- `data/events.csv` (one row an earthquake: id, time, position, depth, magnitude and type, status, place text, network), `data/events_log.json`, `data/geometry_log.json`, `data/validation_log.json`, `data/base.npz`; `downloads/usgs/` (raw answers).
- Posting copies: `../quake_hexagons_linkedin maps/` (600 dpi PNG and the post text) and `../quake_hexagons_facebook maps/` (JPEG).

## Interpretation limits

- A count of recorded earthquakes, not of hazard and not of all earthquakes. Smaller ones are missing, and the number recorded rises with better instruments (1970s 308, 1980s 371, 1990s 461, 2000s 692, 2010s 749, 2020s 571). Below magnitude 4 the catalogue is thin in this region: a probe on 2026-11-18 found 4,117 events at magnitude 4 and above in the frame and only 4,288 at magnitude 3 and above. The completeness of the catalogue by magnitude and time was not checked further.
- A hexagon counts events, not independent earthquakes: swarms and aftershock sequences fill single hexagons (see the darkest hexagon above). Which events are aftershocks was not examined.
- Magnitudes are of mixed types and are as the catalogue lists them (mb 2,508, mwc 290, mww 123, mw 102, ms 75, mwb 39, and others). Positions are the catalogue's; their error margins (kilometres) were not kept or drawn. Depths are mostly shallow (2,528 of 3,152 at 10 km or less).
- Hexagons on the edge of the frame include earthquakes just outside it (see "What the map shows").
- The size (50 km side) and orientation of the hexagons are a choice. Another grid would move earthquakes between cells; the sensitivity of the picture to the grid was not tested.
- Equal-area projection: cells are equal in area, shapes and distances are bent a little away from the centre; the 500 km bar is true at the centre only; Hargeisa is close to the centre, so distances from it are close to true.

## Checks

Done:

- Every event is of the type, magnitude, time and box asked for, with a unique id; every window has as many rows as the service counted before and after (asserted).
- `validate_events.py` (`data/validation_log.json`, run 2026-11-18T09:20:02Z): the service's own count for each of the 53 calendar years equals the table's, exactly (sum 3,152); its counts at or above magnitudes 5.0, 5.5, 6.0 and 6.5 equal the table's (5.0: 910, 5.5: 197, 6.0: 44, 6.5: 12); its count for the frame box (2,425) equals the table's. 40 events drawn at random (seed 20) and fetched one by one by id equal the table in time, position, depth and magnitude.
- The hexagon counts add up to all 3,152 events; the independent nearest-centre assignment is identical; the number of hexagons whose centre is in the frame (1,825) is the frame area over the cell area (1,824.5) within 1 per cent; the projected frame has the area that the box has on the WGS84 ellipsoid (11,850,210 km2 against 11,850,208 km2).
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` and `prepare_geometry.py` run twice gave identical files.
- The posting copies are byte-identical to the package outputs (SHA-256).
- The whole 300 dpi PNG was looked at; the 600 dpi PNG at full size in two crops (around Juba; the legend and sources); a 300 dpi crop of the Gulf of Aden; the Facebook JPEG was opened.
- The numbers in the post (126 and 125 in the darkest hexagon, M7.2 and M7.1 near Juba four days apart, the Hargeisa distances, the decade counts, 3,152 and 2,425, 6,495 km2) were recomputed from the tables.

Not done:

- The USGS credit and terms page (not read; see above).
- The sensitivity of the picture to the hexagon size and orientation; the catalogue's completeness by magnitude and time; which events are aftershocks; the error margins of the positions.
- The plate-boundary explanation (general knowledge, not checked in this session).
- How the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_usgs.py          # network, under a minute; the catalogue is revised over time, so a later run can differ slightly
python3 -I prepare_data.py
python3 -I prepare_geometry.py
python3 -I validate_events.py     # network
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

Chosen on 2026-11-18 after a probe that counted the events and checked the fields before anything was drawn: a catalogue of recorded events (no estimate), open, small enough for one session, and with a pattern a hexagon count can show. The first drawing showed only the occupied hexagons; a faint outline for every cell of the grid was added so that the empty cells are visible too and the hexagon grid itself reads as the subject. The sea names were given a pale halo because they sat on top of coloured cells. The Juba label first listed the 1990 magnitudes in time order and now lists them largest first.

- Post text: on 2026-11-21 the user asked for a shorter post, so `Post_Day20_LinkedIn.txt` is now the short version (about 170 words with the credit line and hashtags, down from about 260; same facts, the Hargeisa distances kept, the 1980 earthquake's 94 km, the 1990 date and the explanation of the dark belts shortened); the first version is kept as `Post_Day20_LinkedIn_v1_long.txt`.
