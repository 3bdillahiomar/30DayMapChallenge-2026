# The Thames

Day 7: 10-minute map | #30DayMapChallenge 2026 (a second Day 7 map, for London; the first is `../Berbera_Sea_Package/`)

## The main idea

One layer: the River Thames alone, drawn inside the Greater London outline. **70 km of Thames run through London** (70.13 km), from where the river enters the outline to where it leaves. In a straight line those two points are 43 km apart (42.64 km), so the river is 1.6 times as long (1.645). A dashed line on the map shows the straight way across.

A web search found one figure of about 42 miles (68 km) for the Thames through Greater London, Hampton to Dartford Creek ([London Biodiversity Partnership, tidal Thames](https://www.lbp.org.uk/02audit_pdfs/11_tidalthames.pdf); the document was not opened). This map's 70 km is about 4% higher.

## Contents

- `outputs/London_Thames_Day07_10MinuteMap_v1.png`: 3600 x 4200 px (0.6 MB); `_600dpi.png` at 7200 x 8400 px (1.5 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.28 MB).
- `outputs/London_Thames_Key_numbers.json`.
- `data/thames_london_epsg27700.geojson`: the river from entry to exit as one line in British National Grid, openable in QGIS; `thames_main_channel.npz`; `prepare_log.json`.
- `downloads/osm_overpass/`: the raw OpenStreetMap result, the query and the request record. `inputs/`: a copy of the London outline.
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day7_linkedin maps/` and `../day7_facebook maps/` (beside the Berbera sea and place-names maps).

## Data sources and reuse

- **River:** OpenStreetMap contributors (ODbL 1.0), the 149 ways named "River Thames" (all `waterway=river`), queried through the Overpass API on 7 November 2026 (OSM base timestamp 2026-11-07T18:07:06Z). The credit is printed on the map.
- **Outline:** the Greater London Authority boundary (one polygon, EPSG:27700), copied from `Downloads/London GIS` (not changed). Its metadata names Ordnance Survey Boundary-Line (October 2019); the map prints "contains OS data © Crown copyright and database right", the usual credit for that product, which was not read from the file. The file states no licence: check before reuse.

## Method

1. Convert the river's vertices to British National Grid and join the ways into one graph by their node ids.
2. Take the main channel: the shortest path from the westmost to the eastmost vertex (side channels around islands are left out).
3. Cut it between the first and the last vertex inside the outline. The outline follows the river closely (at most 66 m of the river lies outside it), so a strict inside-only cut would give 66.5 km and several gaps; entry-to-exit is used instead.
4. Length = sum of the segments; straight line = entry to exit.

## Interpretation limits

- The length is the centreline of OpenStreetMap lines, which generalise curves; it is not the navigable channel or an official measurement.
- The entry and exit come from a vertex test against an outline that hugs the river; they are near Hampton and Dartford Creek by their coordinates only (not checked on a map).
- Side channels are not drawn; the river outside the outline is not drawn.
- OpenStreetMap changes continuously: a later query may give a slightly different length.
- Not checked: the length against an official source, the outline's licence, and display on LinkedIn and Facebook.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # needs the GDAL command-line tools; reads downloads/ and inputs/, no network
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

To refresh the river, run the `curl` command in `downloads/osm_overpass/request.txt` (a plain User-Agent is needed); a later snapshot may differ slightly, so give the result a new version. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical outputs (SHA-256 compared), and `prepare_data.py` reproduced its data files byte for byte.

## Version 1

2026-11-07, the first build.

## Version 2 (2026-11-07): the same map in a light palette

The user asked for the Day 7 maps to use the same light palette as Day 8 version 2, read from two sample maps a friend sent (colours only: fonts, layout and wording are unchanged and nothing else was taken from the samples). Version 2 is the same map, data and numbers as version 1; version 1 (dark) and its files are kept unchanged.

- **Files:** `outputs/London_Thames_Day07_10MinuteMap_v2.png` (3600 x 4200 px), `_v2_600dpi.png` (7200 x 8400 px), `_v2_facebook.jpg` (1755 x 2048 px), `London_Thames_Key_numbers_v2.json`; posting copies in `../day7_linkedin maps/` and `../day7_facebook maps/`, beside version 1's. Scripts: `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`.
- **Colours:** cream page; the London outline is a slightly darker cream with a grey-brown edge; the river is teal; the labels, the dashed line and the entry and exit markers are navy; the big number is dark ochre. The palette is saved in `../../template_light_palette.json`.
- **Checks done:** the 22 checksums recorded for the earlier versions were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v2.py` stops unless the key numbers equal version 1's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full.
- **Not checked:** how the colours look on a phone or in dark mode, colour-blind legibility, and display on LinkedIn and Facebook.

```bash
MAP_DPI=600 python3 -I make_map_v2.py   # then
python3 -I make_map_v2.py               # 300 dpi last
python3 package_outputs_v2.py && python3 add_version2_metadata.py
```
