# Hargeisa's streets and their names in OpenStreetMap

Day 21: OpenStreetMap | #30DayMapChallenge 2026 | Version 1

## What this is

The theme is "OpenStreetMap: the awesome data source for mapping. You can also use this day to edit OSM." Day 16 already counted the people who mapped African cities, so this map looks at the data itself, in the city this series keeps returning to: every way tagged `highway` that OpenStreetMap holds in the box 43.95 to 44.17 E, 9.45 to 9.66 N, as it stood on 18 November 2026. A way whose `name` tag is filled is drawn dark; every other way is drawn in terracotta. Thicker lines are main roads (trunk, primary, secondary, tertiary). The 21 longest named streets are labelled.

Nothing is estimated. No name in OpenStreetMap does not mean no name on the ground. **No edit was made to OpenStreetMap**; adding a name needs someone who knows the street (see "Editing" below).

## What the map shows

- 10,342 ways, 273 with a name tag: 2.64 per cent of the ways. By length, 192 km of 2,756 km (6.96 per cent) has a name: the named ways are the long ones.
- Main roads: 114 of 248 ways are named (46 per cent; 128 of 193 km). All other streets, including service roads and tracks: 159 of 10,094 (1.6 per cent; 64 of 2,562 km). 134 main roads, 65.6 km, have no name (list in `outputs/Hargeisa_Unnamed_Main_Roads.csv`).
- Over time (ohsome, same box, on 1 January): ways 3,708 (2012), 3,390 (2018), 6,915 (2019), 9,672 (2026); ways with a name 23 (2012), 52 (2015), 61 (2019), 159 (2022), 226 (2026). On 2026-07-27: 10,030 ways, 227 named. Today (Overpass): 10,342 and 273, which is 46 named ways more than on 27 July.
- 146 different name strings occur; 54 of them on more than one way (one street is usually several ways). Name tags: name 273, name:so 48, name:ar 22, name:en 13; 22 of the 146 strings are written in two languages or scripts (for example "Waddada Dhirsan - Dhirsan Road"). Longest named streets (by name string):

- Road NO.1: 10 ways, 16.0 km
- Hargeisa ByPass: 9 ways, 15.4 km
- Road No. 1: 2 ways, 11.5 km
- Wadada 150 Ka: 6 ways, 9.0 km
- Hargeisa-Ina Guuxaa Highway: 4 ways, 8.2 km
- Hargeisa-Burao Highway: 3 ways, 7.5 km
- Jidka 150ka: 2 ways, 7.0 km
- Hargeisa Bypass: 2 ways, 6.4 km
- Hargeisa-Baligubadle Highway: 2 ways, 5.5 km
- طريق المطار: 8 ways, 5.0 km

## Sources used

- Streets: the Overpass API, https://overpass-api.de/api/interpreter (open, no login): `way["highway"](9.45,43.95,9.66,44.17); out geom tags;`, database time 2026-11-18T09:41:26Z, requested 2026-11-18T09:42:15Z, 42.6 seconds, 3 attempts (2 answered HTTP 502 because the server was busy). A count asked right after the download gave 10,342 ways and 273 with a name. Raw answers in `downloads/overpass/`. The public server answered 502 with a notice that it is meant for browser-based and human-operated tools and asks automated users to back off and keep volume low; fewer than thirty successful requests were made in the course of this work, each after a wait and with exponential back-off.
- History and an independent check: the ohsome API (HeiGIT), https://api.ohsome.org/v1/elements/count, data until 2026-07-27. Raw answers in `downloads/ohsome/`.
- Licence and credit (the OpenStreetMap copyright page, https://www.openstreetmap.org/copyright, read 2026-11-18): the data are open under the Open Database License (ODbL); users must credit OpenStreetMap and its contributors and make clear that the data are available under the ODbL; a work that alters or builds upon the data may be distributed only under the same licence. The image carries "(c) OpenStreetMap contributors" and the ODbL statement with the address. Whether the image counts as a produced work under the ODbL, and what the share-alike clause then asks, was not examined.
- No other data are used: there is no basemap and no outline of any boundary.

## Method

- `fetch_osm.py` downloads the ways and the history. `prepare_data.py` checks them (every element a way with a highway tag, a unique id and at least two points; counts equal the server's), projects the points to a Lambert azimuthal equal-area projection centred on Hargeisa (44.06 E, 9.56 N; distances true at the centre, error below 0.01 per cent across the box), measures each way's length inside the box (each segment of a line is clipped to the box), classifies it and writes `data/ways.csv`, `data/ways.npz` and `data/streets_log.json`.
- Rules: a way "has a name" if its `name` tag is not empty (two ways have only a `name:en` tag and are not counted; counting them would give 275). A "main road" is highway = trunk, primary, secondary or tertiary (and links), "streets" are residential, living_street and unclassified, "other" are service, track, path, construction and the rest. Legend and subtitle count "main roads" against "all other streets".
- `make_map.py` draws the ways (unnamed streets thin, terracotta, 50 per cent opaque; unnamed main roads thick terracotta; named streets dark, thin; named main roads dark, thick) and labels the longest named streets along their lines (a name once; spelling variants count as one; a label is dropped if it would overlap another or leave the frame). Names in Arabic script are not drawn (the plotting library does not shape Arabic text): they are drawn as the way's `name:en` tag when there is one ("Airport Road" for the Arabic name on eight ways) and otherwise as their Latin part.

## Contents

- `fetch_osm.py` (network; never fetches a file twice), `prepare_data.py`, `validate_osm.py` (network), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day21_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Hargeisa_Street_Names_Day21_OpenStreetMap_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Hargeisa_Unnamed_Main_Roads.csv` (every main road without a name: OSM way id, class, length, position, link); `Hargeisa_Street_Names.csv` (every name string with its ways, length and tags); `Hargeisa_Street_Names_Key_numbers.json`.
- `data/ways.csv` (one row a way), `data/ways.npz`, `data/streets_log.json`, `data/validation_log.json`; `downloads/` (raw answers).
- Posting copies: `../hargeisa_street_names_linkedin maps/` (600 dpi PNG and the post text) and `../hargeisa_street_names_facebook maps/` (JPEG).

## Editing

The theme invites editing OpenStreetMap, and this package makes no edit. A name has to come from someone who knows the street or has surveyed it; `outputs/Hargeisa_Unnamed_Main_Roads.csv` lists the 134 main roads without a name, longest first, with a link to each way, as a starting list for a local mapper. The longest, 9384 m, is way 127276443 (a tertiary road). Whether a way really has no name on the ground, and what to do where several ways share a street, is for the editor to judge. Names should not be copied from sources whose licence does not allow it (general OpenStreetMap practice; not looked up in this session).

## Interpretation limits

- A way is a segment, not a street: one street is usually several ways. The counts of ways are counts of segments, and by length the named share is higher (6.96 per cent) than by ways (2.64 per cent).
- The same street can appear under spelling variants ("Road NO.1" and "Road No. 1"; "Hargeisa ByPass" and "Hargeisa Bypass"), so the number of named streets is smaller than 146. No way is tagged `noname=yes`, so none is recorded as having no name on the ground.
- The box is larger than the built-up city and includes countryside tracks and roads that leave the city: "the Hargeisa area" is a box, not a boundary. 92 ways extend beyond the box; they are counted whole in the counts and by their length inside the box in the lengths.
- "Main road" is what the mapper tagged: the longest unnamed one (9384 m) is an unpaved tertiary road whose attribution tag reads "Mart Roumen; FAO-SWALIM; Madmappers-SOM-2008-01".
- The number of ways rises from 3,390 (1 January 2018) to 6,915 (1 January 2019) in the history; the cause (an import or a mapping drive) was not examined.
- Only the 21 longest names are labelled. The database changes minute by minute: the picture is the state at 2026-11-18T09:41:26Z.

## Checks

Done:

- Every element is a way with a highway tag, a unique id and at least two points; the way count and the count of ways with a name tag equal the counts the server gave right after the download (asserted).
- `validate_osm.py` (`data/validation_log.json`, run 2026-11-18T09:54:02Z), 5 checks done: Overpass at 2026-07-27 00:00 UTC, the date the ohsome history ends: 10,030 highway ways and 227 with a name tag, against ohsome's 10,030 and 227 (equal). A fresh Overpass count (database times 2026-11-18T09:56:41Z, 2026-11-18T10:08:51Z) gave 10,342 ways and 273 with a name, equal to the table. 40 ways drawn at random (seed 21) and asked for again by id equal the table in highway and name tags, number of nodes, first and last node. The total length computed a second way (haversine with the local radius 6,357,926 m) is 3,079.08 km against 3,079.29 km projected (-0.007 per cent).
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files.
- The posting copies are byte-identical to the package outputs (SHA-256).
- The whole 300 dpi PNG was looked at, a 300 dpi crop of the centre, the 600 dpi PNG at full size in two crops, and the Facebook JPEG was opened.
- The numbers in the post (10,342 and 273, 114 of 248, 159 of 10,094, 61 in 2019, 226 in 2026, 46 more than on 27 July) were recomputed from the tables.

Not done:

- Whether the image is a produced work under the ODbL and what the share-alike clause then asks; the Overpass usage policy beyond the notice on its busy page.
- How many of the unnamed streets have a name on the ground; the cause of the jump in ways between 2018 and 2019.
- How the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_osm.py           # network; the shared Overpass server is often busy and the script waits and retries
python3 -I prepare_data.py
python3 -I validate_osm.py        # network
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

OpenStreetMap changes all the time, so a later run gives different numbers; the raw answers of this run are kept in `downloads/`.

## Process note

Chosen on 2026-11-18. The idea comes from 2026-11-15, when a count showed that only 2.6 per cent of Hargeisa's road ways carried a name; it fits the OpenStreetMap day, uses the city this series keeps returning to, and does not repeat Day 16. The first drawing printed an Arabic label as separate, reversed letters (the plotting library does not shape Arabic text); the labels now use the `name:en` tag or the Latin part of the name. The first run of the same-day check compared Overpass at 09:00 UTC with an ohsome value for 00:00 UTC and differed by five ways; the date was corrected to 00:00, which is the date ohsome reports. The first length check used a sphere of mean radius and was 0.2 per cent out, which is the known sphere-versus-ellipsoid difference at this latitude; it now uses the local radius.
