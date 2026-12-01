# Where cycle hire stops

Day 7: 10-minute map | #30DayMapChallenge 2026 (a second Day 7 map, for London, beside `../London_Thames_Package/`)

## The main idea

London's public cycle hire has 805 docking stations, and they huddle in the middle of the city. **Only 9% of Greater London's area (8.97%) lies within a 10-minute walk (800 m) of a docking station.** Every one of the 805 stations is within 9.4 km of the middle of the scheme (9 in 10 within 7.0 km), while the London outline reaches 32 km from that middle. The map shows the stations as amber dots, the 10-minute reach in teal, and a dashed ring that holds every station.

| Distance to the nearest station | Share of Greater London's area |
| --- | --- |
| within 300 m | 6.2% |
| within 500 m | 7.6% |
| **within 800 m (10 minutes)** | **9.0%** |
| within 1 km | 9.8% |
| within 2 km | 13.5% |
| within 5 km | 26.5% |

## Contents

- `outputs/London_Cycle_Hire_Day07_10MinuteMap_v1.png`: 3600 x 4200 px (0.8 MB); `_600dpi.png` at 7200 x 8400 px (1.9 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.36 MB).
- `outputs/London_Cycle_Hire_Key_numbers.json`.
- `data/docks_epsg27700.geojson`: the 805 stations as points in British National Grid (with their OpenStreetMap name and capacity tag), openable in QGIS; `docks.npz`; `prepare_log.json`.
- `downloads/osm_overpass/`: the raw OpenStreetMap result, the query and the request record. `inputs/`: a copy of the London outline.
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day7_linkedin maps/` and `../day7_facebook maps/`.

## Data sources and reuse

- **Docking stations:** OpenStreetMap contributors (ODbL 1.0), queried through the Overpass API on 7 November 2026 (OSM base timestamp 2026-11-07T18:13:08Z). The 805 elements tagged `network=tfl_cycle_hire` (operator Serco, brand Santander Cycles in the tags): 783 points and 22 areas placed at their centre. 1,341 bike-rental elements of all kinds were found; Beryl, Brompton, Lime and dockless bays are left out, and so are two points tagged TfL or Transport for London under other network values. The credit is printed on the map.
- **Outline:** the Greater London Authority boundary (same file as the Thames map). Its metadata names Ordnance Survey Boundary-Line (October 2019); the map prints "contains OS data © Crown copyright and database right", which was not read from the file. The file states no licence: check before reuse.

## Method

1. Pick the cycle hire stations from the bike-rental points and convert them to British National Grid.
2. On a 100 m grid over the outline (1,595 km2), give each cell centre its straight-line distance to the nearest station; the share of cells within 800 m is the headline.
3. The middle of the scheme is the median position of the stations; the dashed ring is drawn at the distance of the farthest station from it (9.36 km).

## Interpretation limits

- The walk is a straight line: streets, the river and barriers are ignored, so the 9% is an upper bound.
- The share is of the outline's whole area, parks, water and industrial land included; it is not a share of people or homes.
- The station list is what OpenStreetMap holds on the query date, not the operator's list.
- Capacity is tagged on only 689 of the 805 stations (sum 17,306), so no docking-point total is given.
- The ring depends on the definition of the middle (here the median position).
- Not checked: the station count against Transport for London's own list, the outline's licence, and display on LinkedIn and Facebook.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # needs the GDAL command-line tools; reads downloads/ and inputs/, no network (about 2 seconds)
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

To refresh the stations, run the `curl` command in `downloads/osm_overpass/request.txt` (a plain User-Agent is needed); a later snapshot will differ, so give the result a new version. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical outputs (SHA-256 compared), and `prepare_data.py` reproduced its data files byte for byte.

## Version 1

2026-11-07, the first build.

## Version 2 (2026-11-07): the same map in a light palette

The user asked for the Day 7 maps to use the same light palette as Day 8 version 2, read from two sample maps a friend sent (colours only: fonts, layout and wording are unchanged and nothing else was taken from the samples). Version 2 is the same map, data and numbers as version 1; version 1 (dark) and its files are kept unchanged.

- **Files:** `outputs/London_Cycle_Hire_Day07_10MinuteMap_v2.png` (3600 x 4200 px), `_v2_600dpi.png` (7200 x 8400 px), `_v2_facebook.jpg` (1755 x 2048 px), `London_Cycle_Hire_Key_numbers_v2.json`; posting copies in `../day7_linkedin maps/` and `../day7_facebook maps/`, beside version 1's. Scripts: `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`.
- **Colours:** cream page; the London outline is a slightly darker cream with a grey-brown edge; docking stations are ochre dots with a cream edge; the 10-minute reach is teal; the ring and the labels are navy; the big number is dark ochre. The palette is saved in `../../template_light_palette.json`.
- **Checks done:** the 22 checksums recorded for the earlier versions were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v2.py` stops unless the key numbers equal version 1's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full and in a close crop of the docks.
- **Not checked:** how the colours look on a phone or in dark mode, colour-blind legibility, and display on LinkedIn and Facebook.

```bash
MAP_DPI=600 python3 -I make_map_v2.py   # then
python3 -I make_map_v2.py               # 300 dpi last
python3 package_outputs_v2.py && python3 add_version2_metadata.py
```
