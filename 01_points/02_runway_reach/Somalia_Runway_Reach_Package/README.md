# Somalia: How far is the nearest runway?

#30DayMapChallenge | map 02 | SWALIM verified runway locations

## Contents

- `outputs/Somalia_Runway_Reach.png`: full-resolution map, 3600 x 4200 pixels.
- `outputs/Somalia_Runway_Reach_Stats.csv`: share of land within 10 to 300 km of any runway and of a paved runway.
- `data/airports/`: the SWALIM shapefile exactly as supplied (`20260729_somalia_airports_finalcpg.*`, 73 points, WGS 84).
- `data/swalim_runways.geojson`: the same 73 points and all 36 attributes as GeoJSON (derived with `ogr2ogr`).
- `data/countries_map_extent.geojson`: Natural Earth 1:10m countries that touch the map extent (derived from the worldwide file in the Day 01 package with `ogr2ogr -spat 39.4 -1.9 52.4 13`).
- `data/esri_shaded_relief.png`, `.pgw`, `.prj`, `esri_shaded_relief_export.json`, `esri_service_metadata.json`: the Esri relief used behind the map. Byte-identical to the Day 01 file.
- `make_map.py`: reproduces the map and the statistics from the files above.
- `requirements.txt`: Python dependencies.
- `SOURCE_METADATA.json`: sources, counts, results and checksums.

## What the map shows

Each land point in Somalia and Somaliland is coloured by its straight-line distance to the nearest of the 73 SWALIM runway locations, in five classes (0-25, 25-50, 50-75, 75-100, 100+ km). The 9 runways recorded as paved are highlighted and labelled. The chart compares the cumulative share of land within reach of any runway with the share within reach of a paved runway only.

Results, area-weighted over land inside the Natural Earth Somalia and Somaliland polygons:

| Within | Any runway (73) | Paved runway (9) |
|---|---|---|
| 25 km | 16.7% | 2.2% |
| 50 km | 50.4% | 8.8% |
| 100 km | 93.4% | 29.2% |
| 150 km | 99.7% | 54.5% |

The most remote land point is about 177 km from any runway (south-west tip, near 41.5 E, 1.7 S) and about 318 km from a paved one (near 47.5 E, 3.9 N). Both are read from a 0.02 degree grid, so they are good to a few kilometres; the map rounds them to the nearest 5 km.

## Data source and reuse

Runway locations: SWALIM (FAO Somalia Water and Land Information Management), *Somalia Airfields and Airports: Verified Runway Locations and Aviation Codes, 2026*. 73 points positioned at the approximate centre of each runway after manual comparison with satellite imagery and/or OpenStreetMap.
Contact: swalim@fao.org. Web: faoswalim.org. The licence was not part of the supplied files, so check the SWALIM page before republishing the data itself.

SWALIM states that the layer must not be used for aviation navigation, flight planning, aerodrome certification, operational dispatch or safety-critical decisions. This map is cartographic only and says so in its notes.

Country polygons: Natural Earth 1:10m admin-0 countries (public domain), de facto boundaries. Somalia and Somaliland are separate polygons; the dashed line on the map is the line between them in that file.

Basemap / relief: Esri Shaded Relief, (c) 2014 Esri, source elevation USGS GTOPO30, SRTM and NED. Esri service terms apply to the image.

## Method

1. Load the 73 points. Paved = `rwy_paved == "Yes"` (9 points). Every other runway is "not recorded as paved"; the field has only Yes and No values, so it cannot separate "unpaved" from "unknown".
2. Build a regular longitude/latitude grid at 0.02 degrees over 39.4-52.4 E, 1.9 S-13.0 N.
3. At each node, compute the great-circle (haversine, R = 6371.0088 km) distance to every runway and keep the minimum. Repeat for the 9 paved runways.
4. Mark nodes that fall inside the Somalia or Somaliland polygon as land. Weight each land node by its cell area (cosine of latitude) when computing shares.
5. Draw the classes with filled contours clipped to the polygons, so the coastline stays a vector edge.
6. Plot in an equidistant cylindrical projection with a 7.5 N standard parallel, as in Day 01.

Checks run by the script: 73 points, 9 paved, unique `final_id`, attribute latitude/longitude equal to the point geometry, all points inside the map extent, class shares sum to 100%. The gridded land area is 642,070 km2, about 0.7% above the commonly cited ~638,000 km2 for Somalia including Somaliland, consistent with a coarse grid and a generalised coastline.

## Interpretation limits

- Distance is straight-line, from land to a runway centre point. It is not travel time, road access, or a statement that a runway can be used.
- All 73 locations are included. Operating status is "Unknown" for 44, "Open" for 26, "Closed to fixed wing" for 2 and "Open to 12AM, closed MWF" for 1. Dropping the 2 closed-to-fixed-wing runways changes no class share by more than 0.4 percentage points (checked during analysis; not part of the script).
- Runway length is available for all 73 records, but elevation is stored as 0 for 67 of them. That looks like a missing-value placeholder, so elevation is not mapped.
- Distances use a sphere, which differs from the WGS 84 ellipsoid by up to about 0.3%.
- The Natural Earth coastline is generalised. The two Hafun runways at the north-east tip fall just outside the drawn land.
- Each polygon's land share depends on those polygons and on Somaliland being drawn separately; the distance surface itself ignores borders.

## Notes on the supplied shapefile

- The encoding sidecar is named `.cst`; GDAL expects `.cpg`. The text still reads correctly as UTF-8 (for example `GARA’AD`), so nothing was changed.
- The DBF header date is invalid (reads as 1926-11-01). It does not affect the data.
- Nine records were added after the manual review and have `region` = "Unknown".
- "Bulo Burti" (HCBB) and "Bulo-Burto" are both retained as separate runways.
- The folder `01_points/Somalia_Airports_Day01_Package/data/airports/` holds the same shapefile (identical checksum). Day 01 was built from OurAirports; its README does not list this folder. It was not modified.

## Open in QGIS

Drag `data/swalim_runways.geojson` (or the `.shp` in `data/airports/`) into QGIS; the CRS is EPSG:4326. To style by surface, categorise on `rwy_paved`. Drag `data/esri_shaded_relief.png` in with its `.pgw` and `.prj` sidecars alongside.

## Reproduce locally

Use Python 3.10 or later. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 make_map.py
```

The script reads only the files in `data/`, writes the PNG and the stats CSV to `outputs/`, and does not download anything. DejaVu Sans is the specified font. The header shows `02` and `DISTANCE`; change `DAY` and `PROMPT` at the top of `make_map.py` if this map belongs under a different day or prompt.

## Version 1

`outputs/Somalia_Runway_Reach_v1.png` is the same map with one text change: SWALIM is now named only in the DATA credit, and the bottom note reads "the 73 verified runway locations". `make_map_v1.py` builds it; `make_map.py` and `outputs/Somalia_Runway_Reach.png` are unchanged. Data, method and figures are identical.

## Version 2

`outputs/Somalia_Runway_Reach_v2.png` is v1 with the header changed from `02 / DISTANCE` to `01 / POINTS`, so it sits with the Day 01 map. `make_map_v2.py` builds it (`DAY, PROMPT = '01', 'POINTS'`). A pixel comparison against v1 shows the only differences are inside that header block. v1, the original and their scripts are unchanged.
