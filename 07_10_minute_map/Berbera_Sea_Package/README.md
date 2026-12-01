# The sea of Berbera

Day 7: 10-minute map | #30DayMapChallenge 2026

## What it shows

How fast the sea floor falls away from Berbera's shore. One data layer (the ETOPO1 global relief model, 1 arc-minute) and one script, no basemap. Depth is shaded from light (shallow) to dark (deep), the land is grey, contours mark 100 to 1,500 m, dashed rings show the distance from Berbera's piers, and a profile runs due north from the piers out to sea. It replaces the first Day 7 map (place names, `../Place_Names_Package/`), which you did not like; that package is untouched.

| Water at least this deep | Nearest, from the piers, any direction | First reached due north |
| --- | --- | --- |
| 100 m | 10 km | 9 km |
| 200 m | 12 km | 11 km |
| 500 m | 21 km | 22 km |
| 1,000 m | **33 km** | 35 km |
| 1,500 m | 75 km | not within 80 km |

The sea gets 1,000 m deep about 33 km from the piers, and the deepest cell in the window is 1,937 m, 132 km away. Inland, the land reaches 1,913 m at the southern edge of the map, 51 km away.

## Contents

- `outputs/Berbera_Sea_Day07_10MinuteMap_v1.png`: 3600 x 4200 px (1.8 MB); `_600dpi.png` at 7200 x 8400 px (4.4 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.41 MB).
- `outputs/Berbera_Sea_Stats.csv`, `outputs/Berbera_Sea_Key_numbers.json`: the numbers above.
- `downloads/`: the 109 x 97 cell grid (`etopo1_erddap/`, with the request URL), the dataset's metadata (`erddap_info/`) and a copy of the Day 6 OpenStreetMap result (`osm_overpass/`, used only to place the pier point). Read only.
- `make_map.py` (run with `python -I`), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day7_linkedin maps/` and `../day7_facebook maps/`, beside the place-names files.

## Data source and reuse

ETOPO1 Global Relief Model (Amante and Eakins 2009, NOAA NGDC), from NOAA's ERDDAP server `upwell.pfeg.noaa.gov`, retrieved on 6 November 2026. The dataset's licence text says the data may be used and redistributed for free but may contain inaccuracies and is not intended for legal use. Piers: OpenStreetMap contributors (ODbL). Both credits are printed on the map.

## Interpretation limits

- **Rough.** The grid is 1.85 km and the model is a global blend, so every distance is good to about two grid cells, and the harbour and the shore are not resolved. This is not a nautical chart and must not be used for navigation.
- **Not checked.** I did not compare the depths with a chart or a finer grid; the finer ETOPO 2022 tiles could not be reached.
- **Coast.** The coast is the model's zero line, coarser than the real shoreline, so the point called Berbera (the centre of its piers) sits at the edge of the model coast.
- **Land.** The highest land cell lies at the southern edge of the map, so the land may be higher further inland.
- The only labels are Berbera and "Gulf of Aden", which is typed by hand.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

`make_map.py` reads only `downloads/` and downloads nothing. Two consecutive runs gave byte-identical PNGs, CSV and JSON.

## Version 1

2026-11-06, the first build.

## Version 2 (2026-11-07): the same map in a light palette

The user asked for the Day 7 maps to use the same light palette as Day 8 version 2, read from two sample maps a friend sent (colours only: fonts, layout and wording are unchanged and nothing else was taken from the samples). Version 2 is the same map, data and numbers as version 1; version 1 (dark) and its files are kept unchanged.

- **Files:** `outputs/Berbera_Sea_Day07_10MinuteMap_v2.png` (3600 x 4200 px), `_v2_600dpi.png` (7200 x 8400 px), `_v2_facebook.jpg` (1755 x 2048 px), `Berbera_Sea_Key_numbers_v2.json`; posting copies in `../day7_linkedin maps/` and `../day7_facebook maps/`, beside version 1's. Scripts: `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`.
- **Colours:** the depth ramp runs from a pale sea colour through teal to navy and the land ramp from cream to grey-brown (relief shading as before); contours down to 500 m and the distance rings are navy, while the 1,000 and 1,500 m contours, the gulf name and the north arrow are cream because they lie on the deep water; the profile and its fill are navy and pale teal; the line due north and the profile markers are ochre. The CSV is not repeated: `make_map_v2.py` recomputes it and stops unless it is byte-identical to version 1's. The palette is saved in `../../template_light_palette.json`.
- **Checks done:** the 15 checksums recorded for the earlier versions were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v2.py` stops unless the key numbers and the stats table equal version 1's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full.
- **Not checked:** how the colours look on a phone or in dark mode, colour-blind legibility, and display on LinkedIn and Facebook.

```bash
MAP_DPI=600 python3 -I make_map_v2.py   # then
python3 -I make_map_v2.py               # 300 dpi last
python3 package_outputs_v2.py && python3 add_version2_metadata.py
```
