# Where people said they felt an earthquake

Day 28: Feeling | #30DayMapChallenge 2026 | Version 1

The user said "go for 28" and gave no idea, so the idea is my choice. Day 20 mapped the earthquakes that instruments recorded and Day 24 the instruments; this map is the people: who told the USGS that they felt the ground move.

## What this is

"Did You Feel It?" (DYFI) is the web form of the U.S. Geological Survey where anybody can say what an earthquake felt like. The USGS turns the answers into a community intensity (CDI, on the Modified Mercalli scale) and publishes them added up in squares of 10 km and by city; no single answer is published.

The map uses the frame, projection and base of the Day 20 earthquake map (28 to 62 E, 5 S to 24 N; Lambert azimuthal equal-area centred on 45 E, 9.5 N; 345 km per inch). One dot for every 10 km square with an answer: the size is the number of answers (all earthquakes added up), the colour the strongest shaking anybody there reported; a hollow grey dot is a square where the only answers were "not felt". Small crosses are the centres of the earthquakes that drew an answer in the frame (those centred inside it).

**3,530 answers in 479 squares, after 335 earthquakes (295 of them centred in the frame), 2005 to 2026.** 269 squares hold a single answer and 38 hold ten or more. **Half of all answers come from 7 squares** in six cities (Addis Ababa twice, Nairobi, Kampala, Kigali, Arusha, Djibouti); the fullest square (Addis Ababa) holds 441. By strongest shaking: 241 squares weak (II-III), 125 light (IV), 78 moderate (V), 14 strong (VI), 15 very strong (VII or more), 6 with only "not felt". The strongest value is 8.2, east of Addis Ababa, in the earthquake swarm of early 2025; 2025 is also the year with the most earthquakes answered (75).

**Hargeisa has 4 answers, all after one earthquake: magnitude 5.0 on 2 August 2011, 111 km away (the USGS's distance), felt as weak (3.4).** The same earthquake drew 3 answers from Borama (6.7) and 2 from Djibouti. Mogadishu has one answer in all, "not felt", in 2021.

The city tables, which hold every answer (also those the USGS could not place to an address), give 3,675 answers in the frame at 284 city points: the squares hold 96 per cent of them. By city table within 30 km: Addis Ababa 838 answers after 91 earthquakes, Nairobi 561 after 33.

## Sources used

- USGS ComCat catalogue (FDSN event service, version 2.8.4): the 690 events with a DYFI product and at least one felt report whose centre lies in 20 to 67 E, 15 S to 29 N (the frame plus at least 5 degrees), 1990-01-01 to 2026-11-25; the first is from 2005. Fetched on 25 November 2026 (`downloads/usgs_dyfi/list.geojson`, `request.txt`).
- For each event, from its DYFI product: `dyfi_geo_10km.geojson` (676 events; length and SHA-256 checked against the product's own listing), `cdi_zip.txt` (the city table; 682 events), and `cdi_geo.txt` for the one event that has squares but no GeoJSON yet (5 November 2026). `events.csv` and `city.csv` list every file with its SHA-256.
- Thirteen events of 2011-2012 have only the city table. Their rows (a city, its point, the answers, the intensity) are put in the 10 km UTM square that holds the city's point (the square's name is computed; the routine reproduces the USGS's own names, see the checks): 42 answers in 16 squares, 9 of which no other event has, so their dot sits on the city's point. Hargeisa and Borama are among them. They are flagged in `data/cells.csv`.
- Credit: U.S. Geological Survey, "Did You Feel It?"; the method is described in Wald, D. J., Quitoriano, V., Worden, C. B., Hopper, M., Dewey, J. W. (2011), USGS "Did You Feel It?" Internet-based macroseismic intensity maps, Annals of Geophysics 54(6). USGS data are in the public domain; the USGS credits page could not be read (it answers with an empty page to scripts), so the credit line is the usual one, not one the USGS prescribes.
- Base map: `inputs/base.npz`, a copy of Day 20's (Natural Earth 1:10m; public domain), SHA-256 asserted.

## Contents

- `fetch_dyfi.py`, `fetch_dyfi_city.py` (network; about 25 and 12 minutes at one request at a time), `prepare_felt.py` (GDAL/PROJ tool for the projection and the UTM squares), `validate_felt.py` (network), `make_map.py` (`MAP_DPI=600` for the large PNG), `check_post_numbers.py`, `package_outputs.py`, `repro_test.py`, `write_metadata.py`, `requirements.txt`, `Post_Day28_Felt_Quakes_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Felt_Quakes_Day28_Feeling_v1.png` (3600 x 4200 px), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Felt_Quakes_Squares.csv` (every square), `Felt_Quakes_Events.csv` (every earthquake with an answer in the frame), `Felt_Quakes_Key_numbers.json`.
- `data/cells.csv`, `cities.csv` (the city tables added up; the USGS's place strings, some with broken letters as the USGS serves them), `events_in_frame.csv`, `felt.npz`, the logs; `downloads/usgs_dyfi/` (6 MB).
- Posting copies: `../felt_quakes_linkedin maps/` (600 dpi PNG and the post text) and `../felt_quakes_facebook maps/` (JPEG).

## Interpretation limits

- The map shows who answered a web form, not who felt an earthquake. The form needs the internet and is offered in a few languages; answers come mostly from big cities and from recent years (17 or fewer earthquakes a year were answered before 2021, 75 in 2025). A blank area can mean no shaking, or nobody who answered.
- More than half of the squares (269 of 479) rest on one answer, and an intensity from one or two answers is rough: Borama's 6.7 comes from 3 answers.
- Only events centred in 20-67 E, 15 S-29 N were asked for. An answer in the frame to an earthquake centred farther away is missing (none is known; the farthest answer found lies 1,456 km from its earthquake).
- The squares hold the answers the USGS could place to an address (96 per cent of the frame's answers); the rest exist only in the city tables and are not drawn, except for the 13 events that have nothing else.
- A dot is the centre of a 10 km square (or a city point for 9 squares), not a place where somebody stood. No country or area is named or tinted on the image; the eight city names are those of Day 20.
- Lambert azimuthal equal-area: areas are true, shapes bend away from the centre.

## Checks

Done (`data/validation_log.json`, 6 checks, all passed):

1. Every downloaded file has the SHA-256 of its list (676 GeoJSON files, 682 city tables, 1 square table); the count service, asked again, gives 690 events.
2. 25 events read again from the USGS: 25 of 25 files byte-identical.
3. The USGS's own text table (`cdi_geo.txt`) for 25 other events: 65 squares with the same number of answers and the same intensity as the GeoJSON; square centres within 13 m of the centres the table gives.
4. All 2,782 polygons are squares of 10 km (largest deviation of a side 0.6 per cent); the square names computed here equal the USGS's names for 392 of 400 squares chosen at random, and the other 8 straddle the edge of a UTM zone (the USGS names a square by the zone of the answer); `cells.csv` rebuilt from the three kinds of file with a second routine is equal.
5. The projection by Snyder's formulas for the ellipsoidal Lambert azimuthal equal-area projection, written out in the check, against PROJ: largest difference 0.8 m (the centres are stored to 5 decimals of a degree, about 1 m).
6. The numbers: answers in the frame add up over events (3,530), classes and the 7 squares for half recounted; the city tables add up to 3,675; the answers within 30 km of Hargeisa (4), Addis Ababa (838), Mogadishu (1) and Nairobi (561) recounted with great-circle distances.
- `make_map.py` asserts the layout (names inside the frame and clear of each other, legend inside the margins, no country named on the page). `check_post_numbers.py` recomputes every number of the post, the six cities and the Hargeisa sentence from the tables and the USGS file.
- `repro_test.py`: two runs of `prepare_felt.py` gave identical files and two runs of `make_map.py` gave byte-identical PNGs and tables at 300 and at 600 dpi. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG at reduced size and a full-size crop of the Horn were looked at.

Not done:

- The USGS credits page (not readable by script); the DYFI method paper was not read (cited from memory of its title, authors and journal: check before quoting it elsewhere); whether any answer is a mistake or a test (the USGS flags suspect answers; its "Suspect?" column was not used); how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_dyfi.py                         # network, about 25 minutes
python3 -I fetch_dyfi_city.py                    # network, about 12 minutes
../../.venv/bin/python -I prepare_felt.py
../../.venv/bin/python -I validate_felt.py       # network
../../.venv/bin/python -I make_map.py
MAP_DPI=600 ../../.venv/bin/python -I make_map.py
python3 -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py
../../.venv/bin/python -I write_metadata.py
```

## Process note

The first version read only the 10 km GeoJSON files and showed Hargeisa with no answer; it was about to say so. Fourteen events had no such file, and looking at one of them (2 August 2011, near Baki) showed 4 answers from Hargeisa and 3 from Borama in a city table. The city tables of all events were then fetched, the 13 city-only events were placed in their squares, and the totals near named places are taken from the city tables. My first fetch of the city tables stopped at that same event because an optional file answered with an error other than 404; the script now treats that as "not there".
