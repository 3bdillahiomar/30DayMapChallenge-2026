# The road hum of Mogadishu

Day 11: Senses: Sound (second map, beside the London noise map) | #30DayMapChallenge 2026

## What this is

An estimate, not noise data. No noise survey or noise model of Mogadishu was used (none was searched for beyond the files on this machine), so the map shows how far the hum of the main roads may reach, as four distance bands around every mapped main road: within 25 m, 25 to 50 m, 50 to 100 m and 100 to 200 m. The bands double in distance because a steady line of traffic is usually put at about 3 dB less sound each time the distance doubles (a textbook rule of thumb, not checked here), so they step down in loudness, but their decibel levels are not known. Of the 535,470 buildings in the frame, 6.0% are within 25 m of a mapped main road, 12.7% within 50 m, 25.3% within 100 m and 45.1% within 200 m. Behind the bands, grey shows the buildings (darker where there are more) and pale lines show the other mapped streets, which make no hum in this estimate. Title only, one headline number, no chart or table.

## Source used

- Roads: OpenStreetMap, an `oex` export of Somalia dated 2026-06-22 (ODbL 1.0, attribution on the map). Main road = OSM highway value trunk, primary, secondary or tertiary (and links): 361 lines in and just around the frame.
- Buildings: the 536,960 Google Open Buildings-style footprints of Mogadishu already used for Days 3 and 4 (read from the Day 3 package by path, checksum asserted, not copied). Their licence is not confirmed in this session.
- Frame: E 524,000 to 548,000 and N 218,500 to 237,500 (EPSG:32638); 1,490 footprints lie outside it. Checksums are in `SOURCE_METADATA.json`.

## Contents

- `prepare_data.py` (run with `python -I`; needs numpy and the GDAL command-line tools incl. `gdal_proximity.py`), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `validate_bands.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day11_Mogadishu_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Mogadishu_Road_Hum_Day11_Sound_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Mogadishu_Road_Hum_Bands.csv`, `Mogadishu_Road_Hum_Key_numbers.json`.
- `data/` (band raster, building density, road lines, logs).
- Posting copies: `../mogadishu_road_hum_linkedin maps/` (600 dpi PNG and the post text) and `../mogadishu_road_hum_facebook maps/` (JPEG).

## Interpretation limits

- Distance to a road is not a sound level. The map shows where the hum is likely to be loudest (nearest the road), not decibels.
- Main roads are as tagged by OSM mappers; no traffic counts were used. Busy streets tagged residential or unclassified are not counted, so the dense centre is under-counted.
- Traffic volume, speed, walls and buildings, other sources (generators, markets, aircraft, the sea) and the time of day are not in it.
- Beyond 200 m is not necessarily quiet.
- Building counts use the bounding-box centre of each footprint.
- Not checked: the OSM road classes against the ground, the 3 dB rule, the licence of the building file, whether a noise survey of Mogadishu exists, and display on LinkedIn and Facebook.

## Check

`validate_bands.py` compares the raster bands with exact point-to-segment distances for 5,000 random buildings: 98.04% fall in the same band, and every mismatch is within 4.8 m of a band limit (less than one 5 m cell).

## Reproduce

```bash
python3 -I prepare_data.py        # writes data/ (a few seconds)
python3 -I make_map.py            # 300 dpi; two consecutive runs gave byte-identical files (SHA-256 compared)
MAP_DPI=600 python3 -I make_map.py
python3 -I validate_bands.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

Two renders were criticised. The first frame (26 x 22.5 km) left the bands thin and the city mass faint, so the frame was tightened to the city, the building shading strengthened and the headline moved off the frame edge. A first run of `prepare_data.py` also gave a wrong distance raster (only the road cells themselves): the newer `gdal raster proximity` command of GDAL 3.13.1 wrote 0 to every cell in range, so the legacy `gdal_proximity.py` is used instead.
