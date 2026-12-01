# Undersea cables

Day 7: 10-minute map | #30DayMapChallenge 2026 (a global Day 7 map, beside the Berbera sea, London and place-names maps)

> **Licence warning.** The cable data is **not open data**. TeleGeography's Submarine Cable Map data is for non-commercial use only, and its licence terms were not confirmed. You asked for open data; I searched and found no undersea-cable dataset under CC BY, ODbL or CC0 (OpenStreetMap has only 195 submarine-cable ways worldwide; Wikidata has 179 cable items but only one coordinate). You then chose to use TeleGeography's data anyway, for a personal, non-commercial post, with credit. The map prints that credit and warning. **Do not share `downloads/telegeography/` or the `data/` arrays, and do not use the map commercially.**

## The main idea

The world's undersea cable systems on a dark world map, with one narrow place picked out: **16 of the 713 cable systems have a route through the gate at the southern end of the Red Sea** (the box 42.5 to 44 E, 12 to 13.5 N). They are drawn in amber on the world map and in a zoom on the Red Sea and the Gulf of Aden, and they trace the cables that link Europe, East Africa and Asia. 1,928 landing points are shown as dots. No borders are drawn.

## Contents

- `outputs/Undersea_Cables_Day07_10MinuteMap_v1.png`: 3600 x 4200 px (2.5 MB); `_600dpi.png` at 7200 x 8400 px (6.1 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.63 MB).
- `outputs/Undersea_Cables_Key_numbers.json`.
- `data/`: `cables.npz`, `landing.npz`, `land.npz` (compact arrays made by `prepare_data.py`) and `prepare_log.json` (counts, the names of the 16 gate systems and the counts for other seas).
- `downloads/telegeography/` (third-party, non-commercial: see `NOTICE.txt` and `request.txt`) and `downloads/natural_earth/`.
- `prepare_data.py` (run with `python -I`; needs only numpy), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../undersea_cables_linkedin maps/` and `../undersea_cables_facebook maps/` (the current version, 3, at the top; versions 1 and 2 in their `older versions` subfolders).

## Data sources

- **Cables and landing points:** TeleGeography, Submarine Cable Map (<https://www.submarinecablemap.com/>), the public `api/v3` files fetched on 7 November 2026 (last modified on the server 5 November): 713 cable systems as 734 line features, and 1,928 landing points (2 marked to be determined). The routes are stylised, and the data includes cables not yet in service. Non-commercial only; licence terms not confirmed.
- **Land:** Natural Earth 1:50 million land, public domain (from general knowledge; the terms page was not fetched).

## Method

1. Join the line parts to their cable ids and save compact arrays; keep the land rings.
2. Project to Equal Earth for the world panel (cropped to 58 S to 84 N) and to an equirectangular window for the zoom.
3. A system passes through the gate if at least one vertex of its drawn route lies inside the gate box. 16 do; counts for other boxes are in `data/prepare_log.json` (Red Sea 28, Gulf of Aden 19, Mediterranean 94, English Channel 34, Strait of Malacca 60), to show the gate is not special in count but in being narrow.

## Interpretation limits

- Routes are stylised: they show which seas a cable crosses, not its exact path, so the gate count is "about 16".
- 713 includes planned and under-construction cables; it is not a count of cables in service.
- A system counts once however long it is or how much traffic it carries.
- 16 of 713 is about 2%: the gate is notable for being narrow and shared, not for holding most cables.
- The three sea names in the zoom are typed by hand. Not checked: the cable list against the operators' lists or another map, the licence terms of both datasets, and display on LinkedIn and Facebook.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # reads downloads/, needs only numpy, no network
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

To refresh the cables, fetch the three URLs in `downloads/telegeography/request.txt` (a plain User-Agent is needed); the data changes, so give the result a new version. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical outputs (SHA-256 compared), and `prepare_data.py` reproduced its data files byte for byte.

## Version 1

2026-11-07, the first build.

## Version 2 (2026-11-07): no number boxes, two other zooms

The user asked to remove the two number boxes (713 and 16) and to zoom another region. Version 2 shows the same world map with **two zooms: north-western Europe and South-East Asia**. There are no number boxes and no amber highlight (the 16 gate systems had no box left to explain them); the counts 713 and 1,928 moved into the subtitle. Version 1 and its files are kept unchanged.

| Zoom | Window (lon, lat) | Cable systems with a route point inside | Landing points inside |
| --- | --- | --- | --- |
| North-western Europe | -28 to 16 E, 44.8 to 60.2 N | 115 | 232 |
| South-East Asia | 93 to 127 E, -1.7 to 17.7 N | 98 | 154 |

- **Files:** `outputs/Undersea_Cables_Day07_10MinuteMap_v2.png` (3.0 MB), `_v2_600dpi.png` (7.2 MB), `_v2_facebook.jpg` (0.70 MB), `Undersea_Cables_Key_numbers_v2.json`; scripts `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`. Posting copies sit beside the version 1 ones in `../undersea_cables_linkedin maps/` and `../undersea_cables_facebook maps/`.
- **Counts are approximate:** a system counts if at least one vertex of its stylised route lies inside the window. The zoom names are typed by hand. All version 1 limits and the licence warning above still apply.
- **Checks:** the 22 checksums recorded for version 1 were re-verified unchanged; two consecutive 600 dpi and 300 dpi runs of `make_map_v2.py` gave byte-identical outputs; the version 1 outputs did not change.

## Version 3 (2026-11-07): a zoom on the Gulf of Aden

Version 3 replaces the zoom on north-western Europe with a zoom on **the Gulf of Aden** and keeps South-East Asia. Versions 1 and 2 and their files are kept unchanged.

- **The zoom:** window 40.5 to 51.5 E, 7.4 to 13.6 N. 19 cable systems have a route point inside it (they pass through the gulf); 5 landing points are inside the window, and one, Berbera, is labelled in amber. No region other than the two zoom names is named on the map.
- **Edited in place, 2026-11-07:** earlier builds of version 3 carried an extra regional outline and a regional name. You asked for both to be removed, so version 3 was rebuilt from the version 2 script without them, and the files those builds needed (the outline inputs, data files and script) were deleted from this package. The originals in your own folders were not touched.
- **Files:** `outputs/Undersea_Cables_Day07_10MinuteMap_v3.png` (2.8 MB), `_v3_600dpi.png` (6.9 MB), `_v3_facebook.jpg` (0.68 MB), `Undersea_Cables_Key_numbers_v3.json`; scripts `make_map_v3.py`, `package_outputs_v3.py`, `add_version3_metadata.py`. Posting copies sit beside the earlier ones in `../undersea_cables_linkedin maps/` and `../undersea_cables_facebook maps/`.
- **Checks:** the checksums recorded for versions 1 and 2 were re-verified unchanged; two consecutive 600 dpi and 300 dpi runs of `make_map_v3.py` gave byte-identical outputs; the version 1 and 2 outputs did not change. All version 1 limits and the licence warning above still apply.

## Version 4 (2026-11-07): version 3 in a light palette

The user asked for the Day 7 maps to use the same light palette as Day 8 version 2, read from two sample maps a friend sent (colours only: fonts, layout and wording are unchanged and nothing else was taken from the samples). Version 4 is the same map, data and numbers as version 3; version 3 (dark) and its files are kept unchanged.

- **Files:** `outputs/Undersea_Cables_Day07_10MinuteMap_v4.png` (3600 x 4200 px), `_v4_600dpi.png` (7200 x 8400 px), `_v4_facebook.jpg` (1755 x 2048 px), `Undersea_Cables_Key_numbers_v4.json`; scripts `make_map_v4.py`, `package_outputs_v4.py`, `add_version4_metadata.py`. Posting copies sit at the top level of `../undersea_cables_linkedin maps/` and `../undersea_cables_facebook maps/`, beside version 3's; versions 1 and 2 stay in `older versions`.
- **Colours:** the sea is pale blue-grey and the land tan; cable systems are teal, landing points navy, the Berbera point ochre; zoom outlines, text and scale bars are navy. The land tan is a blend of the sample's land cream and stone, made a little darker than the sample's land so the coast shows against the pale sea; land and sea are close in lightness (about 1.3:1) and differ mostly in hue, so the coast is clearer on screen than in greyscale. The palette is saved in `../../template_light_palette.json`.
- **Checks done:** the 48 checksums recorded for the earlier versions were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v4.py` stops unless the key numbers equal version 3's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full and in the zooms.
- **Not checked:** how the colours look on a phone or in dark mode, colour-blind legibility, and display on LinkedIn and Facebook.
- **Licence reminder:** the cable data is TeleGeography's, for non-commercial use only (see above); that applies to this version too.

```bash
MAP_DPI=600 python3 -I make_map_v4.py   # then
python3 -I make_map_v4.py               # 300 dpi last
python3 package_outputs_v4.py && python3 add_version4_metadata.py
```
