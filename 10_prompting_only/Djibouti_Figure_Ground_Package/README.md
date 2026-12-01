# Djibouti City: a figure-ground map

Day 10: Prompting only | #30DayMapChallenge 2026

## What this is

A map made from one written prompt, with no manual drawing: every building footprint mapped in OpenStreetMap in Djibouti City in black on white, the port in one accent colour (orange-red), the sea in very light grey, the coastline derived from the OSM coastline ways. 129,573 buildings are inside the page (118,172 of them within 8 km of the city centre); 1,055 are inside port areas and take the accent colour.

## The prompt

```
Make a finished, publication-quality map entirely on your own. No questions, no manual steps from me.

Topic: a figure-ground map of Djibouti City, Djibouti. Every building footprint is solid black on a white background, and only the port infrastructure is highlighted in a single accent colour.

Data: download everything from OpenStreetMap with osmnx.
- Buildings: all features tagged building=* within about 8 km of the city centre, so the old port, the Doraleh terminals and the main urban area are all included.
- Port infrastructure: landuse=harbour, landuse=industrial with industrial=port, man_made=pier, man_made=quay, man_made=breakwater, man_made=crane, waterway=dock, amenity=ferry_terminal, and any buildings that fall inside those port areas.
- Coastline: derive the land/sea boundary so the shape of the peninsula is readable.

Method: reproject to UTM zone 38N (EPSG:32638). Flag buildings that intersect port polygons so they take the accent colour instead of black. Print how many buildings and port features were found, and widen the tag list if the port comes back nearly empty.

Design: white land, black buildings, sea in very light grey, port features in one accent colour (a strong orange-red). No roads, no basemap, no labels on the map except "Port of Djibouti" and "Doraleh" in small text. Title bottom-left in a clean sans-serif, a one-line subtitle, a scale bar, and "© OpenStreetMap contributors". Portrait 4:5, 300 dpi.

Process: write the script, run it, open the PNG and critique it as a cartographer (balance, cropping, whether the port stands out, label collisions), then fix and re-render until it is clean.

Deliver: the PNG, the script, and a two-sentence caption saying what the map shows and that it was made by prompting only.
```

## What was found, and what the run changed

- **Counts printed by the script:** 130,281 building footprints in the read box; 2 harbour areas, 2 industrial=port areas, 15 pier areas, 2 breakwater areas, 29 pier, quay and breakwater lines, 17 cranes, 2 ferry terminal points, no docks, and 122 landuse=industrial areas.
- **The tag list was widened,** because the tagged areas cover only part of the port: landuse=industrial land whose edge lies within 250 m of the coastline, a pier, a quay or a breakwater, or within 150 m of a crane or a ferry terminal, counts as port, and so does industrial land within 100 m of land already counted (24 industrial areas). In all 45 port areas; 1,055 buildings flagged. The rule is a judgement.
- **osmnx was not used:** it is not installed here and installing it would change the project's dependencies. The same OpenStreetMap data was read from the Geofabrik extract for Djibouti (9 November 2026, ODbL 1.0) with the GDAL command-line tools.
- **The frame** is 16 km wide and 20 km high, centred south-west of the city centre, because the Doraleh terminals lie 9 to 10 km west of it.
- **Names on the map:** only "Djibouti", "Port of Djibouti" and "Doraleh".

## Contents

- `djibouti_figure_ground.py` (run with `python -I`; reads the PBF; needs numpy, matplotlib and the GDAL tools; about 10 seconds), `package_outputs.py`, `requirements.txt`, `caption.txt`, `SOURCE_METADATA.json`.
- `outputs/Djibouti_Figure_Ground_Day10_Prompting_v1.png` (3600 x 4500 px, 300 dpi, 4:5), `_facebook.jpg` (1600 x 2000 px), `Djibouti_Figure_Ground_Counts.csv`, `Djibouti_Figure_Ground_Key_numbers.json`.
- `downloads/geofabrik_djibouti/`: the extract (7 MB), the request and the server headers.
- Posting copies: `../djibouti_figure_ground_linkedin maps/` (PNG and caption) and `../djibouti_figure_ground_facebook maps/` (JPEG and caption).

## Interpretation limits

- OpenStreetMap coverage is uneven: blank areas may be unmapped, and the scattered buildings at the edges are only what has been mapped.
- The port outline is partly a judgement (the widened rule may include industrial land that is not port or miss port land that is not tagged). The large orange-red block in the east of the peninsula is port-tagged in OSM and was not checked on the ground. Port buildings are found by their corners and centres, not by exact intersection.
- The sea is a 12 m raster made from the coastline ways with the coastline drawn over it; the shoreline was not checked against imagery.
- Not checked: the port areas and the shoreline against imagery, and display on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I djibouti_figure_ground.py     # two consecutive runs gave byte-identical files (SHA-256 compared)
python3 package_outputs.py
```

## Process note

Two renders were criticised. The first had too much empty sea at the top, so the frame was moved south; the labels and the title had no collisions. Before that, the first sea fill leaked: its seeds on the water side of the coastline also landed on land, and 99.94% of building centres ended up in the sea mask. It was replaced by labelling the regions the coastline leaves and letting points on both sides of the coastline vote on which are sea; the script now stops if more than 2% of building centres fall in the sea mask (0.00% in the final run).
