# Distance to water: every mapped building in Somalia

Day 10: Prompting only | #30DayMapChallenge 2026

## What this is

A map made from one written prompt, with no manual drawing or editing: every building in OpenStreetMap in Somalia (1,380,916), coloured by its straight-line distance to the nearest mapped water point (1,836), in five quantile classes (each holds a fifth of the buildings). The class edges are 1.8, 3.1, 5.2, 13.1 km; the median building is 4.0 km from a mapped water point and the farthest is 90 km.

## The prompt

```
Make a finished, publication-quality map entirely on your own. No questions, no manual steps from me.

Topic: every building in Somalia, coloured by distance to the nearest mapped water point.
Data: download buildings and water points from OpenStreetMap with osmnx.
Method: reproject to UTM zone 38N (EPSG:32638), compute nearest-distance per building, classify into 5 quantile classes.
Design: dark background, sequential colour ramp, no basemap, coastline visible, title top-left, compact legend, scale bar, "© OpenStreetMap contributors" attribution, 300 dpi, 4:5 portrait for social media.
Process: write the script, run it, open the PNG and critique it as a cartographer, then fix problems and re-render until it is clean.
Deliver: the PNG, the script, and a two-sentence caption explaining what the map shows and that it was made by prompting only.
```

## Where the run differs from the prompt

- **osmnx was not used.** It is not installed here, it cannot fetch a whole country from the Overpass API, and installing it would change the project's dependencies. The same OpenStreetMap data was read from the Geofabrik extract for Somalia (9 November 2026, ODbL 1.0) with the GDAL command-line tools.
- **Somalia, not Djibouti City:** the prompt text that was run names Somalia.
- **Projection:** UTM zone 38N as asked. Somalia reaches about 6.4 degrees east of that zone, where distances are stretched by about 0.6 per cent.
- **What counts as a water point:** OSM points tagged man_made = water_well, water_tap, borehole or water_point; amenity = drinking_water or water_point; natural = spring; or any pump tag (1,572 water_well, 220 natural=spring, 19 amenity=water_point, 22 amenity=drinking_water, 3 water_tap).

## Contents

- `water_distance_map.py` (run with `python -I`; reads the PBF, needs numpy, matplotlib and the GDAL tools; about 25 seconds), `package_outputs.py`, `requirements.txt`, `caption.txt`, `SOURCE_METADATA.json`.
- `outputs/Somalia_Water_Distance_Day10_Prompting_v1.png` (3600 x 4500 px, 300 dpi, 4:5), `_facebook.jpg` (1600 x 2000 px), `Somalia_Water_Distance_Classes.csv`, `Somalia_Water_Distance_Key_numbers.json`.
- `downloads/geofabrik_somalia/`: the extract (165 MB), the request and the server headers.
- Posting copies: `../water_distance_linkedin maps/` (PNG and caption) and `../water_distance_facebook maps/` (JPEG and caption).

## How the picture is drawn

Each building is one point (the centroid of its footprint). All points go onto one pixel grid (415 m a pixel); each pixel takes the colour of the class most of its buildings belong to, its brightness grows with the number of buildings, and every occupied pixel is drawn 5 x 5 pixels large (about 2 km) so that a lone building shows. At this scale the picture shows where buildings are and which class they fall in, not individual footprints.

## Interpretation limits

- OpenStreetMap is mapped unevenly: an empty area may be unmapped, not empty, and "far from water" may mean that no water point was mapped nearby. Rivers, lakes and untagged water sources are not counted.
- The classes depend on where the mapped buildings are (mostly in and around towns), so "up to 1.8 km" is not a standard of access.
- Not checked: the water points or the building coverage against another source, and display on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I water_distance_map.py     # two consecutive runs gave byte-identical files (SHA-256 compared)
python3 package_outputs.py
```

## Process note

The first render was opened and criticised: the legend, scale bar and attribution overlapped, the building colours were dim and muddy, and the water-point dots outshone the buildings. Buildings were enlarged and brightened, the dots dimmed, the layout fixed and the first colour step lightened, and the map was re-rendered.
