# Hargeisa: roads

Day 2: Lines | #30DayMapChallenge 2026

## Contents

- `outputs/Hargeisa_Roads_Day02_Lines_v1.png`: full-resolution map, 3600 x 4200 pixels.
- `outputs/Hargeisa_Roads_Stats.csv`: segments and kilometres per road class inside the map window.
- `data/hargeisa_roads.geojson`: the 11,325 OpenStreetMap road segments used, in EPSG:32638.
- `make_map.py`: reproduces the map and the table from the file above.
- `requirements.txt`: Python dependencies.
- `SOURCE_METADATA.json`: source, extraction command, frame, counts and checksums.

## What the map shows

Every OpenStreetMap road, street and track around Hargeisa, drawn by class: trunk and primary roads, secondary, tertiary, local streets, service roads, and tracks and paths. White dots mark seven junctions where two named roads meet. The dashed line is a planned route for the Hargeysa Bypass Road that OSM records as `highway=construction`; it is drawn but not counted.

Inside the map window (27 x 23.6 km):

| Class | Segments | Km |
| --- | --- | --- |
| Trunk & primary | 47 | 86.8 |
| Secondary | 56 | 27.0 |
| Tertiary | 88 | 81.6 |
| Local streets | 9,372 | 2,442.2 |
| Service roads | 300 | 27.1 |
| Tracks & paths | 254 | 166.0 |
| **Built roads, total** | **10,117** | **2,830.8** |
| Planned bypass (not counted) | 1 | 43.4 |

Local streets are 86% of the length. Only 233 of the 10,117 built segments (2.3%) carry a name, which is why only seven junctions are labelled.

## Data source and reuse

Roads: OpenStreetMap contributors, ODbL 1.0. The file is an `oex` 0.3.0 export of OpenStreetMap for Somalia, snapshot 22 June 2026 (`som_roads/roads_lines.shp`, 330,365 line features nationally). `data/hargeisa_roads.geojson` is a derivative database of that data and may be reused under the ODbL with the credit "© OpenStreetMap contributors". See <https://www.openstreetmap.org/copyright>.

No other data is used. There is no basemap; the background is a flat colour.

## Method

1. Cut the national roads layer to a window around Hargeisa with `ogr2ogr` and reproject to WGS 84 / UTM zone 38N (EPSG:32638). The exact command is in `SOURCE_METADATA.json`.
2. Group the OSM `highway` values into six classes plus the planned route. The mapping is the `CLASSES` list at the top of `make_map.py`; every value present is assigned, and the script stops if one is not.
3. Frame the map on a 27 x 31.5 km window centred near the middle of the urban polygon, in 6:7 portrait proportions.
4. Measure length per class in projected metres, after clipping each segment to the map window between the title and legend bands.
5. Find junctions as vertices shared by two differently named trunk-to-tertiary ways, and label seven of them with the two OSM names.
6. Draw classes from thin to thick, with a dark casing on the three main classes so they stay readable over the street grid.

## Interpretation limits

- Lengths are of OSM segments as mapped. They are not an official road inventory, and completeness varies by area and by road type. Nothing here says a road is passable or paved.
- Classes follow OSM tags. "Trunk" and "secondary" are OSM classes, not national road designations.
- The planned bypass is one OSM way (`way/1208349473`, 43.4 km) with few vertices, so its alignment is whatever the mapper drew. It is shown for context, not as a surveyed route.
- Junction names are OSM names. OSM spells some roads several ways, so "Road NO.1", "Road Number 1" and "Road No. 1" are shown as "Road No. 1", and "Road No 2" as "Road No. 2". Nothing else is altered. Road names in Arabic script are not used.
- Projected lengths in UTM 38N are about 0.03% shorter than ellipsoidal lengths at this longitude.
- The labelled junctions were chosen from the data to spread across the city. They are not a ranking of the most important junctions.
- "Hargeisa" is the title; OSM and some sources write "Hargeysa". The planned route keeps its OSM spelling.

## Reproduce locally

Use Python 3.10 or later. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 make_map.py
```

The script reads only `data/hargeisa_roads.geojson`, writes the PNG and CSV to `outputs/`, and does not download anything. DejaVu Sans is the specified font. Re-running it in a fresh environment gave a byte-identical PNG.

## Open in QGIS

Drag `data/hargeisa_roads.geojson` in; the CRS is EPSG:32638. Categorise on `highway` to restyle. `highway = construction` is the planned route.

## Version 1

First version. Any later change will be saved as v2 and the original left in place.
