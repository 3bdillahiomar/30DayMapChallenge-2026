# Berbera: a plan of the town

Day 6: Vintage | #30DayMapChallenge 2026

## What it shows

Berbera drawn in the manner of an old engraved town plan: parchment paper, sepia ink, a double-rule border, a compass rose, a scale of metres and water-lining along the shore. **The look is old; the data is not.** Every building footprint inside the frame is a block of ink (as on a figure-ground plan), streets are thin sepia lines, and the piers and the breakwater are heavy strokes. The page says so: "The style is old; the data is not."

What stands out: the long sand spit that shelters the harbour, the piers at the heart of the town, the dense street grid behind the harbour, and, north and south of the town, grids of streets that exist in OpenStreetMap but have few or no buildings on them yet.

| | |
| --- | --- |
| Footprints drawn | 17,524 (of 18,006 in the cut-out; 482 lie beyond the frame) |
| The town | 15,185 footprints (the largest group linked within 150 m; the next group has 946) |
| Footprint area in the frame | 1.50 km2; median footprint 39.9 m2 |
| Streets and structures drawn | 1,128 OSM street ways, 9 coastline ways, 6 piers, 1 breakwater (queried 6 November 2026) |
| Frame | 9.0 x 7.9 km, centre E 500,000 N 1,153,300 (EPSG:32638); 841 m per inch on the page |
| Sea in the frame | 35.2% |

## Contents

- `outputs/Berbera_Plan_Day06_Vintage_v1.png`: the plan, 3600 x 4200 px (8.0 MB); `_600dpi.png` at 7200 x 8400 px (19.9 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, from the 600 dpi PNG, 0.76 MB).
- `outputs/Berbera_Plan_Stats.csv`, `outputs/Berbera_Plan_Key_numbers.json`: the numbers above, as written by `make_map.py`.
- `data/`: `berbera_buildings.geojson.gz` (the 18,006 footprints of the cut-out, EPSG:32638), `osm_utm38n.json.gz` (the OSM lines in EPSG:32638), `town.npz`, `prepare_log.json`.
- `downloads/`: the source files, each in its own folder (about 370 MB): two Google Open Buildings tiles, the OSM query result and the Google tile index. Read only. `prepare_data.py` is the only script that reads them, so `make_map.py` runs without them.
- Scripts: `prepare_data.py` (run with `python -I`, because the downloads are untrusted data), `make_map.py`, `package_outputs.py`, `write_metadata.py`; `requirements.txt`; `SOURCE_METADATA.json` (sources, commands, parameters, numbers, checks, checksums of every file).
- Posting copies: `../day6_linkedin maps/` (300 and 600 dpi PNGs) and `../day6_facebook maps/` (the JPEG).

## Data source and reuse

- **Buildings:** Google Open Buildings v3 (Google Research), S2 tiles 3d9 and 163. Berbera straddles the 45.0 E edge between the two tiles: tile 3d9 alone would have cut the town off in a straight line, and tile 163 adds 898 town footprints. Tile 3d9 is the same file as in the Ceerigaabo package (checksum equal); tile 163 (328 MB) was downloaded on 6 November 2026. Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. The imagery date of the footprints is not in the file.
- **Streets, piers, breakwater and shore:** OpenStreetMap contributors, ODbL, queried through the Overpass API on 6 November 2026 (the credit is printed on the map).
- Nothing else is used: no basemap and no place names. The only label on the water, "Gulf of Aden", is typed by hand and is not from the data.

## Method

1. `prepare_data.py` cuts both tiles to a 24 x 17 km box with `ogr2ogr`, reprojects to UTM 38N and joins them (no plus code occurs twice), converts the OSM lines to UTM 38N, and finds the town as the largest group of footprint centres linked within 150 m.
2. `make_map.py` rasterises the OSM coastline at 10 m, flood-fills the open water from a seed north of the spit, blurs that sea mask by 280 m and draws its contours (0.56 to 0.95) in the sea as the water-lining. The paper, its vignette and its foxing spots are noise from a fixed seed, so the file is reproducible.
3. Footprints are drawn as ink, streets as sepia lines, the coastline, piers and breakwater on top, then the borders, title, compass rose and scale.

## Interpretation limits

- Footprints are machine-detected from satellite imagery. This is not a survey or a cadastre. Small footprints may be sheds, and I do not know how complete the layer is for Berbera.
- The vintage look must not be read as a historical map: it shows what is in today's data.
- About 20 footprints (0.1% of those drawn) lie in open water, a median 122 m and up to 0.7 km from the shore. They are drawn as detected. Vessels at anchor or detection errors are plausible, but I did not check.
- OpenStreetMap streets may be missing or may be planned rather than built; the grids north and south of the town are in OSM but have few or no footprints.
- The frame is 9 x 7.9 km. The town and the harbour are inside; scattered footprints further out are not drawn.
- The template is not the charcoal one of Days 3 to 5, on purpose: Vintage asks for another look. Page size, exports and package follow the series.

## Reproduce locally

Use Python 3.10 or later and the GDAL command-line tools. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py              # optional; needs downloads/ (about 13 s)
MAP_DPI=600 python3 make_map.py         # the 600 dpi PNG
python3 make_map.py                     # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py              # the Facebook JPEG and the posting copies
python3 write_metadata.py               # SOURCE_METADATA.json
```

`make_map.py` reads only `data/` and does not download anything. DejaVu Serif is the specified font. Two consecutive runs gave byte-identical PNGs, CSV and JSON; `prepare_data.py` reproduced the two derived data files byte for byte.

## Version 1

2026-11-06, the first complete build. Berbera was chosen after the user asked for cities other than Hargeisa and Mogadishu; footprints for it were not on this machine, so the tiles were downloaded.
