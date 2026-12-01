# How hot the ground gets in East Africa

Day 28: Feeling | #30DayMapChallenge 2026 | Version 1 (a second Day 28 map)

The user asked to change Day 28 and chose this idea from a short list: the land surface temperature measured by satellite, "for east africa". The first Day 28 map (people who reported feeling an earthquake) stays untouched in `../Felt_Quakes_Package/`.

## What this is

The temperature of the land's surface (bare soil, rock, leaves, roofs: the ground you would touch, not the air) in each place's hottest month of 2025, at the afternoon pass of NASA's Aqua satellite. The frame, projection and base are those of the Day 24 East Africa maps (23 to 52 E, 12.5 S to 18.8 N; equirectangular, true scale at 3 N; 346 km per inch).

For every cell the map takes the twelve monthly means of 2025 and shows the highest. A monthly mean is the average of the days with a clear sky at the hour the satellite passes. Colours run from 20 °C or less (teal) to 60 °C or more (dark red). No country or area is named or tinted; Natural Earth's lines are drawn as Natural Earth classes them.

**Half of the land in the frame passes 43 °C (median 43.5 °C); 61 per cent reaches 40 °C or more, 24 per cent 50 °C or more, 7 per cent 55 °C or more.** The middle half of the land lies between 36 and 50 °C. The hottest cell is 63.3 °C (April, 13.14 N 41.26 E, in the Danakil); the coolest is 11.8 °C (0.45 N 29.91 E, the Rwenzori). The hottest month is most often February (29 per cent of the land) or March (23 per cent).

At Natural Earth's points: **Berbera 49.5 °C (September), Hargeisa 41.8 °C (April)**, Djibouti 43.0 (May), Mogadishu 39.3 (March), Kampala 38.8, Nairobi 36.3 and Addis Ababa 35.2 (all February). Mount Kenya and Kilimanjaro stay near 20 °C.

**The level depends on the method.** NASA makes a second product from the same instrument on the same satellite with another method (MYD21C3). Over this frame it shows the same pattern (correlation 0.95) but reads higher on 95 per cent of the land: by 4.8 °C at the median (middle half 3.0 to 6.6 °C). Hargeisa is 45.3 °C and Berbera 53.2 °C in it. NASA's own page for that product says the method of the map's product has a known cold bias of 3 to 5 K over dry and half-dry land. So the map is the cooler of two NASA readings, and the note under the map says so.

## Sources used

- **NASA GIBS** (Global Imagery Browse Services), layer `MODIS_Aqua_L3_Land_Surface_Temp_Monthly_Day`: product MYD11C3 (MODIS/Aqua Land Surface Temperature/Emissivity Monthly L3 Global 0.05 Deg CMG; the service names versions 006 and 061), twelve months of 2025, fetched on 27 November 2026 without a login (`downloads/gibs_lst/`, `files.csv` with SHA-256 and the request of every file). 2025 is the last full year; the service lists the layer up to October 2026.
- The service gives pictures, not numbers. Each of 250 colours stands for a step of 0.6 K between 200 and 350 K (`colormap.xml`, the service's own colour map). The temperature of a pixel is the middle of its step, so it is known to 0.3 K on top of the product's own error. The picture grid (0.0176 degree) is finer than the data cell (0.05 degree, about 5.6 km): about three picture pixels show one cell.
- For the comparison only: layer `MODIS_Aqua_L3_Land_Surface_Temp_Monthly_CMG_Day_TES` (product MYD21C3 V061), the same months (`downloads/gibs_tes/`).
- Acknowledgment asked for by GIBS: "We acknowledge the use of imagery provided by services from NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS)." The source line on the map carries it in short form.
- Base map: `inputs/geometry.npz`, a copy of the Day 24 geometry (Natural Earth 1:10m; public domain), SHA-256 asserted.

## Contents

- `fetch_lst.py`, `fetch_tes.py` (network, 14 and 13 requests), `prepare_lst.py`, `validate_lst.py` (network, about 65 small requests), `make_map.py` (`MAP_DPI=600` for the large PNG), `check_post_numbers.py`, `package_outputs.py`, `repro_test.py`, `write_metadata.py`, `requirements.txt`, `Post_Day28_Hot_Ground_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Hot_Ground_Day28_Feeling_v1.png` (3600 x 4200 px), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Hot_Ground_Key_numbers.json`.
- `data/lst.npz` (hottest-month temperature, its month, months with a value, the twelve months, the lake pixels), `lst_log.json`, `validation_log.json`, `repro_log.json`; `downloads/` (10 MB).
- Posting copies: `../hot_ground_linkedin maps/` (600 dpi PNG and the post text) and `../hot_ground_facebook maps/` (JPEG).

## Interpretation limits

- Surface temperature, not air temperature. Bare ground in the sun is far hotter than the air a weather station measures at 2 m; the two must not be compared.
- The cooler of two NASA readings (see above). Which is nearer the truth on a given cell was not tested here; NASA says the map's method reads 3 to 5 K too cold over dry land, and also that the second product keeps some dust-affected values that read too hot (its highest monthly value in the frame is 76.6 °C).
- Clear days only, one hour of the day. A cloudy month rests on few days, and thin cloud that the product misses makes a cell read too cold; this matters most on the wet mountains and in the forest of the west. The number of days behind each monthly value is not in the pictures and was not looked at.
- The hour is not fixed. Aqua used to pass at about 1:30 pm local time; it stopped holding its orbit in December 2021 and passes later each year (NASA's A-Train page: 50 minutes later by January 2025). So 2025 cannot be compared with earlier years from this map, and "afternoon" here means roughly 2:30 pm or later.
- One year. 2025 is not an average of years; a wet or dry season moves a cell by several degrees.
- "Hottest month" is the highest of twelve monthly means, not the hottest day. Single days are hotter.
- The product also has values over lakes. The map draws Natural Earth's lakes over them, and the numbers leave out the 41,716 lake pixels (158,519 km²). Water bodies Natural Earth does not have (new reservoirs) show as cool patches and are counted as land. Along the coast the product's cells reach a little past Natural Earth's coastline; they are kept.
- Position: the pictures sit on Natural Earth to within one picture pixel (about 2 km), less than half a data cell.
- Equirectangular: distances east-west are true at 3 N and stretched by up to 5 per cent at the top edge. Shares of land are weighted by true area.

## Checks

Done (`data/validation_log.json`, 6 checks, all passed):

1. Every downloaded file has the SHA-256 of its list (27 files); the colour map and the layer description fetched again are byte-identical; the service's list of layers names both layers with months through 2025, the "2km" grid and the colour map used.
2. The pictures from the map service against the tile service: 60 tiles (five per month), 9.7 million pixels, 8.0 million with a value: no pixel differs.
3. Colours to temperatures by a second routine: every colour is in the colour map, 250 steps of 0.6 K, no pixel in an open end step, the same temperatures as `prepare_lst.py`.
4. The second NASA product (MYD21C3): correlation 0.95 for the hottest-month map and 0.90 to 0.97 for the single months. The level differs and is reported: +4.8 °C at the median. The two agree on which month is hottest for 56 per cent of the land.
5. Natural Earth's land drawn on the picture grid: 100 per cent of the land more than three pixels inside the coast has a value; 0.39 per cent of the sea more than three pixels off the coast has one. Position by the lakes (cooler than their shores by 5.7 °C in the yearly mean): the best of 49 shifts is one pixel off (rows +1, columns -1; 5.8 °C), inside the limit of one pixel. The lake pixels of `prepare_lst.py` and lakes drawn by another routine differ in 3,584 of 41,746 pixels, 78 of them away from a shoreline pixel.
6. The numbers by another route (exact pixel areas on the sphere, percentiles from a count per step): the same percentiles, shares, months, hottest and coolest cell and the seven places.

- `make_map.py` asserts the layout (texts inside the margins, the key over open sea and its texts apart, nothing else printed inside the frame, no country named on the page). `check_post_numbers.py` recomputes every number of the post and checks that it names no country.
- `repro_test.py`: two runs of `prepare_lst.py` gave identical files and two runs of `make_map.py` gave byte-identical PNGs at 300 and at 600 dpi. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG at reduced size and full-size crops (Horn, highlands of the south, the key) were looked at.

Not done:

- The numbers were not compared with the product's own files (they need an Earthdata login); they rest on the service's colours and colour map.
- No ground measurement was compared. Nothing here says which of the two NASA products is right on a given cell.
- The product's quality flags and the count of clear days are not in the pictures.
- The LP DAAC citation and licence pages for MYD11C3 were not read; the GIBS acknowledgment was read on 15 November 2026 (Day 17). The cold-bias statement was read in a search summary of NASA's MOD21 page, not on the page itself. The Aqua drift statement was read on NASA's A-Train page on 27 November 2026.
- How the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_lst.py                          # network
python3 -I fetch_tes.py                          # network
../../.venv/bin/python -I prepare_lst.py
../../.venv/bin/python -I validate_lst.py        # network
../../.venv/bin/python -I make_map.py
MAP_DPI=600 ../../.venv/bin/python -I make_map.py
../../.venv/bin/python -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py
../../.venv/bin/python -I write_metadata.py
```

## Process note

Two things changed after the first draft. (1) The position check showed that the product has values over lakes, so my first "land" numbers had counted lake water (median 43.0 °C; with lakes left out 43.5 °C), and the note on the draft that said "water has no value" was wrong. (2) The comparison with NASA's second product showed a steady difference of about 5 °C, which is now stated on the map and in the post. In the position check, my first two tests failed for reasons of the test, not of the data: the coast is no use for finding a shift because the product's cells reach past the coastline, and two drawing routines differ on shoreline pixels; both tests were replaced (lakes for position, differences away from the shoreline for the lake pixels) and the numbers of both are in the log.
