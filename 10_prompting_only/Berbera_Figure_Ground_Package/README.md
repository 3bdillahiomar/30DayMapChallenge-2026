# Berbera: a figure-ground map

Day 10: Prompting only | #30DayMapChallenge 2026

## What this is

A map made from one written prompt, with no manual drawing: every building footprint mapped in OpenStreetMap near Berbera in black on white, the port in one accent colour (orange-red), the sea in very light grey, the coastline derived from the OSM coastline ways. 736 buildings lie within 5 km of the town centre; 59 of them are inside port areas and take the accent colour.

## The prompt

```
Make a finished, publication-quality map entirely on your own. No questions, no manual steps from me.

Topic: a figure-ground map of Berbera, Somaliland. Every building footprint is solid black on a white background, and only the port infrastructure is highlighted in a single accent colour.

Data: download everything from OpenStreetMap with osmnx.
- Buildings: all features tagged building=* within about 5 km of the town centre (approx. 10.44°N, 45.01°E), so the old town, the newer districts and the full port and container terminal are all included.
- Port infrastructure: landuse=harbour, landuse=industrial with industrial=port, man_made=pier, man_made=quay, man_made=breakwater, man_made=crane, waterway=dock, amenity=ferry_terminal, and any buildings that fall inside those port areas.
- Coastline: derive the land/sea boundary so the sand spit sheltering the harbour and the Gulf of Aden shoreline are readable.

Method: reproject to UTM zone 38N (EPSG:32638). Flag buildings that intersect port polygons so they take the accent colour instead of black. Print how many buildings and port features were found, and widen the tag list or search radius if the port comes back nearly empty.

Design: white land, black buildings, sea in very light grey, port features in one accent colour (a strong orange-red). No roads, no basemap, no labels on the map except "Port of Berbera" and "Gulf of Aden" in small text. Title bottom-left in a clean sans-serif ("Berbera"), a one-line subtitle, a scale bar, and "© OpenStreetMap contributors". Portrait 4:5, 300 dpi.

Process: write the script, run it, open the PNG and critique it as a cartographer (balance, cropping, whether the port stands out, label collisions), then fix and re-render until it is clean.

Deliver: the PNG, the script, and a two-sentence caption saying what the map shows and that it was made by prompting only.
```

## What was found, and what the run changed

- **Counts printed by the script:** 798 building footprints in the read box, 736 within 5 km of the centre; 23 landuse=industrial areas, 2 pier areas, 4 pier lines, 1 breakwater area, 1 ferry terminal point; no landuse=harbour, no industrial=port, no docks, no cranes.
- **The port came back nearly empty, so the tag list was widened:** landuse=industrial land whose edge lies within 250 m of the coastline, a pier, a quay, a breakwater or the ferry terminal counts as port, and so does industrial land within 100 m of land already counted. That gives 9 port areas from the rule and 3 tagged areas, and 59 buildings flagged. The rule is a judgement.
- **osmnx was not used:** it is not installed here and installing it would change the project's dependencies. The same OpenStreetMap data was read from the Geofabrik extract for Somalia (9 November 2026, ODbL 1.0), already downloaded for the water-distance map, with the GDAL command-line tools.
- **Names on the map:** only "Berbera", "Port of Berbera" and "Gulf of Aden" (no country name).

## Contents

- `berbera_figure_ground.py` (run with `python -I`; reads the PBF; needs numpy, matplotlib and the GDAL tools; about 12 seconds), `package_outputs.py`, `requirements.txt`, `caption.txt`, `SOURCE_METADATA.json`.
- `outputs/Berbera_Figure_Ground_Day10_Prompting_v1.png` (3600 x 4500 px, 300 dpi, 4:5), `_facebook.jpg` (1600 x 2000 px), `Berbera_Figure_Ground_Counts.csv`, `Berbera_Figure_Ground_Key_numbers.json`.
- Posting copies: `../berbera_figure_ground_linkedin maps/` (PNG and caption) and `../berbera_figure_ground_facebook maps/` (JPEG and caption).

## Interpretation limits

- OpenStreetMap holds only 736 buildings within 5 km of the town centre, a small share of the real town (Google Open Buildings lists about 15,000 footprints for Berbera), so the town looks much emptier than it is.
- The port is not tagged as a port in this extract; the widened rule may include industrial land that is not port or miss port land that is not tagged industrial.
- Port buildings are found by their corners and centres, not by exact intersection. The sea is a 6 m raster filled from the coastline ways with the coastline drawn over it; the coastline was not checked against imagery.
- Not checked: the coastline and port areas against imagery, and display on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I berbera_figure_ground.py     # two consecutive runs gave byte-identical files (SHA-256 compared)
python3 package_outputs.py
```

## Process note

Three renders were criticised. The first had a long leader line for the port label crossing the sand spit and a frame that left most of the page empty. The second clipped "Gulf of Aden" at the left edge and let stray buildings touch the title. Each was fixed and re-rendered. One re-run did not re-render because its output was cut short by a shell pipe; the next run caught that the sea fill started outside the tighter grid, and the leak check was replaced by one that also tests that no building centre falls in the sea mask.
