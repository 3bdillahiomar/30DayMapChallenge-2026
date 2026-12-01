# The power in the wind

Day 12: Power | #30DayMapChallenge 2026

## What this is

Mean wind power density at 100 m above the ground over the land (Global Wind Atlas 4.0, a modelled long-term average), in seven classes from under 100 to 800 W/m² and over; the sea is left blank and no borders are drawn. Eight towns are marked for orientation. Two headline numbers: 41% of the land has a power density of 300 W/m² or more (median 267 W/m², 4.9% of the land is at 800 or more), and, from the 2020 national survey, 44% of households use electricity (urban 66.2%, rural 17.2%, nomadic 0.1%). v1 and v2 showed these two numbers beside the map; v3 shows the map, the legend with the share of land per class, and a short source list (the 41% can still be added up from the legend: 14.3 + 14.1 + 7.7 + 4.9).

## Sources used

- Wind: Global Wind Atlas 4.0 (DTU Wind and Energy Systems, funded by the World Bank's ESMAP; the files come from a folder named `country_tifs_v4`, dated 12 June 2025, and 4.0 was released on 18 June 2025; v1 to v3 of this map wrongly credited "v3"), country files for Somalia, `power-density/100` and `wind-speed/100`, downloaded openly on 2026-11-12 (`downloads/global_wind_atlas/`, request and headers saved). EPSG:4326, 0.0025 degree cells, Float32, covers land and sea. The Atlas licence was not re-read: read its terms before republishing.
- Land mask only: the GHS-BUILT-S R2023A 2025-epoch raster already used for Day 9 (European Commission JRC), read from the Day 9 package by path (checksum asserted). A cell is land when it has data; land area at 500 m is 636,102 km² with an Atlas value (not checked against an official figure).
- Electricity: Somali Health and Demographic Survey 2020 (Somalia National Bureau of Statistics), Table 2.7 (report in `../../11_sound/Somali_Radio_Package/downloads/shds_report/`). Lower Shabelle, Middle Juba and the rural and nomadic parts of Bay were left out of the survey for security reasons.

## Contents

- `prepare_data.py` (run with `python -I`; needs numpy and the GDAL command-line tools), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `validate_wind.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day12_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Wind_Power_Day12_Power_v4.png` (3600 x 4200 px, 300 dpi; v4 is v3 with the Atlas credit corrected, and the `_v3` files are kept as well), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Wind_Power_Classes.csv` (area and share of land per class), `Wind_Power_Key_numbers.json`. The `_v1` and `_v2` image files are earlier versions, kept. v2 replaced the long caveat paragraphs by a short source list; v3 removes the 41% and 44% headline numbers, makes the map window larger (the bottom band is thinner and the legend sits in the sea) and drops the electricity source from the image. The caveats removed from the image are kept in this README and in `SOURCE_METADATA.json`.
- `data/` (the 500 m grid and logs) and `downloads/global_wind_atlas/`.
- Posting copies: `../wind_power_linkedin maps/` (600 dpi PNG and the post text) and `../wind_power_facebook maps/` (JPEG).

## Interpretation limits

- A modelled long-term average, not measurements; terrain detail, trees, buildings and turbines change it. Not checked against measured wind.
- Power density is not what a wind farm would produce; it ignores grid, roads, ownership, security, cost and protected land.
- The Atlas has a seam at the Equator (latitude 0.0000): the mean power density of the native row just north is 156 W/m² and just south 98 W/m², against a typical row-to-row step of 0.1. 3.3% of the land (21,176 km²) lies south of it. It is in the source data and was left as it is.
- Shares are of land cells that have an Atlas value; 2,187 land cells (0.14%) do not. The headline uses 500 m averages of the native cells.
- The two headline numbers come from different sources and are not related by this analysis: the survey says who uses electricity, not why.
- Town positions are approximate (typed from general knowledge).

## Check

`validate_wind.py` compares the 500 m grid with the Atlas's own raster at 5,000 random land cells: median relative difference 0.36%, 90th percentile 3.4%; the share at or above 300 W/m² is 41.4% by the grid and 41.5% by the native raster in the sample, against 41.0% for all land. Units were checked in `prepare_data.py`: reported power density is 1.26 times 0.5 x 1.225 x (mean speed)³ at the median, as it must be above 1 (the mean of cubes exceeds the cube of the mean).

## Reproduce

```bash
python3 -I prepare_data.py
python3 -I make_map.py            # 300 dpi; two consecutive runs gave byte-identical files (SHA-256 compared)
MAP_DPI=600 python3 -I make_map.py
python3 -I validate_wind.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

v4 (2026-11-12): while downloading nine more country files for the East Africa map I saw that the download path says `country_tifs_v4`. The credit "Global Wind Atlas v3" on v1 to v3 was my assumption and was wrong; v4 says 4.0. Nothing else on the image changed. `Post_Day12_LinkedIn.txt` was not changed: it still says v3 and still quotes the 41% and 44% that are no longer on the image. The coast zoom (`prepare_zoom_coast.py`, `make_map_coast.py`, `validate_zoom_coast.py`, `check_somaliland_coast.py`, the `Wind_Power_Somaliland_Coast_*` outputs) was rejected by the user, was never packaged for posting, and still carries the old credit.


v3: the 41% / 44% column was removed at the request of the user and the map window made larger (map 8.7 in wide instead of 7.4 in on the same 12 x 14 in page; 147.8 km per inch instead of about 173). The electricity figure is now only in the post text, which was not changed and still quotes it.

v2: the notes block of v1 (four long paragraphs of caveats, down to "Not checked: ... display on LinkedIn") read like a generated disclaimer, so it became a three-line source list with only what a reader needs: who made each layer, that the wind is modelled, what the faint line in the south-west is, and which areas the survey did not cover. The rest stays here.

The first render read well but had "100 m" split across two lines, empty space in the lower right (filled with the electricity figure as a second headline) and a faint horizontal line near the south-west, which turned out to be the Atlas's own seam at the Equator; it is disclosed on the map.
