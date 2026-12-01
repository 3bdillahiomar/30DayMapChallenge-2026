# Nine days, six places

Day 10: Prompting only | #30DayMapChallenge 2026

## The main idea

Every map in this series was made only by describing it in words. This map shows **where each of the first nine days went.** A borderless canvas carries a numbered badge for each day at the place it looked (Hargeisa, Borama, Burco, Berbera and Ceerigaabo); Mogadishu lies about 850 km south of Hargeisa, off the main map, and is marked with an arrow and a small overview. Dotted rings show 100, 200 and 300 km from Hargeisa. Below, the nine maps are shown as thumbnails, plus a dashed cell for this map.

It is a showcase, not an analysis. The official description of the theme was not read; "Prompting only" is taken here to mean the maps were made only by prompting.

## Contents

- `outputs/Series_Map_Day10_PromptingOnly_v2.png`: 3600 x 4200 px (3.9 MB); `_v2_600dpi.png` at 7200 x 8400 px (12.8 MB); `_v2_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.62 MB).
- `outputs/Series_Map_Places_v2.csv` (each place, its position and the days it carries) and `Series_Map_Key_numbers_v2.json`.
- `series.csv`: the editable list behind the map (day, theme, short title, places, image path).
- `data/`: `thumbs/day01.png` to `day09.png` (1200 x 1400 px), `places.json`, `prepare_log.json` (the SHA-256 of every source poster).
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day10_linkedin maps/` and `../day10_facebook maps/`.

## Sources and method

- **Thumbnails:** the nine final LinkedIn PNGs of Days 1 to 9 (Day 1 schools v4, Day 2 roads v1, Day 3 buildings v4, Day 4 Mogadishu still, Day 5 Ceerigaabo v1, Day 6 Berbera plan, Day 7 sea of Berbera, Day 8 Hargeisa metro, Day 9 city edge v2), resized with Lanczos. Not shown: the Day 1 airports and runway maps, the Hargeisa-and-Mogadishu comparison, the Hargeisa viewshed, the Borama centres map, the built-land map and the place-names map.
- **Places:** the vertex mean of each place's GHSL urban-centre polygon (from the Day 9 built-land package), converted to longitude and latitude; the layer spells Burco "Burao" and Ceerigaabo "Erigavo". Positions are approximate.
- **Map:** no borders, no basemap; a dotted graticule every degree; true to scale along 10 degrees north at 49 km per inch.

## Interpretation limits

- One map per day is shown, chosen in `series.csv`; some days have several maps.
- A place used on several days carries several badges, so badges are not counts of maps.
- Not checked: the user's review of this version and of the choice of maps, the official wording of the theme, and display on LinkedIn and Facebook.

## Change the maps

1. Edit `series.csv` (keep nine rows; `places` are separated by `;`, and each must be one of Hargeisa, Borama, Burco, Berbera, Ceerigaabo, Mogadishu, or a new place added to the dictionary in `prepare_data.py`).
2. `python3 -I prepare_data.py` rebuilds the thumbnails and places.
3. `MAP_DPI=600 python3 -I make_map.py`, then `python3 -I make_map.py`, then `python3 package_outputs.py` and `python3 write_metadata.py`. Give a changed map a new version rather than overwriting a reviewed one.

`make_map.py` reads only `series.csv` and `data/` and downloads nothing. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical outputs, and `prepare_data.py` rebuilt the thumbnails byte for byte (SHA-256 compared).

## Version history

- **Version 2 (2026-11-07):** this version, with larger thumbnails and no sentences.
- **Version 1 (2026-11-07):** also showed, on each card, the sentence that asked for that day's map. The user said the sentences were not needed and asked for the map to be recreated and the Day 10 maps deleted; version 1 was deleted the same day.
- **2026-11-07, path only:** the Day 9 thumbnail source in `series.csv` now points at `09_urban_rural/City_Edge_Package/outputs/City_Edge_Day09_UrbanRural_v2.png`, which is byte-identical to the copy that was in `day9_linkedin maps` (that folder was deleted when the user asked to keep only two Day 9 photos). The data, thumbnails, map and posting copies are unchanged (SHA-256 compared); only `series.csv`, `data/prepare_log.json`, `outputs/Series_Map_Key_numbers_v2.json` and `SOURCE_METADATA.json` were rewritten, with the new path.
