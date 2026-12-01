# The climb from the sea to Hargeisa

Day 27: New tool | #30DayMapChallenge 2026 | Version 1, made in QGIS 4.0.3

The user said only "day 27", so the tool and the idea are my choice. Every map of the series so far was drawn with Python and matplotlib; QGIS 4 (4.0.3-Norrköping, Qt 6) is installed on this machine and had not been used, so it is the new tool. The subject is one that suits it: a relief map, where QGIS does the terrain processing, the styling, the labels and the page.

## What this is

The land between the Gulf of Aden and Hargeisa: 240 x 210 km (EPSG:32638, WGS 84 / UTM zone 38N; E 345,000 to 585,000, N 1,000,000 to 1,210,000), at 21.4 km per inch on the series' page of 12 x 14 in. Colour shows height above the sea from 0 to 2,000 m, the shading is QGIS's multidirectional hillshade, thin lines mark every 100 m and stronger ones every 500 m (labelled). Three places are named (Natural Earth's points), each with the height that QGIS reads out of the elevation raster at the point: **Berbera near sea level (14 m in the model), Hargeisa 1,260 m, Burco 1,040 m. Hargeisa is 142 km from Berbera in a straight line** (142.3 km on the WGS 84 ellipsoid). The dark lines are the trunk and primary roads of OpenStreetMap. The highest cell of the frame is 2,001 m; 81 per cent of the frame is land.

No country or area is named or tinted, and no border is drawn.

## What QGIS did (and what it did not)

- **Terrain** (`process_terrain.py`, QGIS's processing algorithms run headless with `qgis_process`; every call and its parameters are in `data/process_log.json`): `gdal:buildvirtualraster` (six tiles as one), `gdal:warpreproject` (to UTM 38N, 30 m, bilinear), `gdal:rastercalculator` (cells at or under 0.5 m become NoData: the sea), `gdal:hillshade` (multidirectional, Horn's formula, z factor 1.5), `gdal:contour` (every 100 m), `native:extractbyexpression`, `native:reprojectlayer`, `native:extractbyextent` (the roads).
- **Map and page** (`make_map_qgis.py`, PyQGIS without a window): an interpolated colour ramp, the hillshade laid over it with the Multiply blend mode at 55 per cent, rule-based contour symbols and curved contour labels, rule-based place labels whose text is the expression `raster_value(...)` rounded to 10 m, and a print layout (title band, map, colour bar, scale bar, north arrow, source band) exported with QGIS's layout exporter at 300 and 600 dpi.
- **Project**: `Relief_QGIS_Day27.qgz` holds the layers, styles and the layout with relative paths (`./data/...`); `check_project.py` opens it again in QGIS 4 and finds six valid layers and the layout.
- Not QGIS: the download (`fetch_dem.py`), the three place points (`ogr2ogr`), the checks (`validate_terrain.py`: numpy and the GDAL/PROJ command-line tools of Homebrew, a different GDAL from the one inside QGIS), the Facebook JPEG (Pillow).
- The QGIS window was never opened: the MCP link to a running QGIS did not answer (QGIS was not running), so everything ran through `qgis_process` and the Python that ships inside the app. Two of the user's plugins (DataPlotly, gee_data_catalogs) print an error when QGIS starts without a window; they are not used and the messages are filtered out of the logs.

## Sources used

- Copernicus GLO-30 Digital Elevation Model, 30 m, six tiles of 1 x 1 degree (N09 and N10 by E043, E044, E045) from the open bucket `https://copernicus-dem-30m.s3.amazonaws.com/`: N09 E043 and N09 E044 are the Day 5 files, read in place; the other four (36.6, 39.7, 19.7 and 31.2 MB) were fetched on 2026-11-23. SHA-256, size and source of each are in `downloads/copernicus_dem/tiles.csv`. Credit on the map: "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". The data were changed here (reprojected, sea masked, shaded, contoured). As on Day 5, the wording of this notice comes from secondary sources; the licence document itself was not opened.
- OpenStreetMap roads: the HOT export `hotosm_som_roads_osm_shp/roads_lines.shp` in the user's Downloads (snapshot of 22 June 2026, 330,365 lines; read only), `highway` = trunk or primary, 172 lines in the frame. © OpenStreetMap contributors, ODbL.
- Natural Earth 1:10m populated places 5.1.2 (public domain; a copy of Day 22's file): the points and names of Hargeisa, Berbera and Burco. Natural Earth lists the three under its code SOL; the code is used only to pick the rows.

## Contents

- `fetch_dem.py` (network), `qgis_env.py`, `process_terrain.py` (QGIS 4, about 25 s), `validate_terrain.py` (numpy, GDAL and PROJ tools; about 6 s), `make_map_qgis.py` and `run_make_map.py` (QGIS 4, about 40 s; `MAP_DPI=600` for the large PNG), `check_project.py`, `check_map.py`, `check_post_numbers.py`, `package_outputs.py`, `repro_test.py`, `write_metadata.py`, `requirements.txt`, `Post_Day27_Relief_QGIS_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `Relief_QGIS_Day27.qgz` (open it in QGIS 4: layers, styles and the layout "Day 27 page").
- `outputs/Relief_QGIS_Day27_NewTool_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Relief_QGIS_Key_numbers.json`.
- `data/`: `dem_utm38n_30m.tif`, `dem_land_utm38n_30m.tif`, `hillshade_multidirectional.tif` (8000 x 7000 cells of 30 m), `contours_100m.gpkg`, `roads_main.gpkg`, `places.gpkg`, the logs and check results. `downloads/` (four tiles, 127 MB; the Natural Earth file). The package is about 420 MB.
- Posting copies: `../relief_qgis_linkedin maps/` (600 dpi PNG and the post text) and `../relief_qgis_facebook maps/` (JPEG).

## Interpretation limits

- Copernicus GLO-30 is a surface model: a cell holds the height of what the radar saw (ground, roof or tree top), as an average over about 30 m. The heights printed at the three places are the model's value at Natural Earth's point, rounded to 10 m; a town is not at one height: within 5 km of the Hargeisa point the model runs from 1,226 to 1,390 m (median 1,297 m), and the point itself, at 1,258 m, lies in the low part. Berbera's 14 m is a harbour town's surface, not the sea.
- The sea is every cell at or under 0.5 m. Land that low is drawn as sea, and water that the model holds above 0.5 m is drawn as land. Against Natural Earth's 1:10m land the mask agrees in 99.4 per cent of 6,000 random cells; the rest lie along the coast, where a 1:10m line and a 30 m model differ.
- 142 km is the straight line. The road is longer; its length was not measured.
- The shading is exaggerated (z factor 1.5) and lit from several sides; it shows form, not sunlight at any hour. The colour ramp stops at 2,000 m; the highest cell is 2,001 m.
- Roads are OpenStreetMap's trunk and primary classes as tagged on 22 June 2026: a class says how mappers tagged a road, not its surface or state.
- The typeface is Helvetica Neue (a macOS system font), not the DejaVu Sans of the other maps: QGIS uses the fonts of the system.

## Checks

Done:

- `validate_terrain.py`, 7 checks, all passed (`data/terrain_validation_log.json`): (1) tiles and the grid of the three rasters; (2) QGIS's warp against bilinear interpolation of the source tiles written for the check, at 3,000 random points: median difference 0.18 m, 99th percentile 11.1 m, largest 19.3 m (steep ground: two interpolations of a 30 m model differ there); (3) the sea mask equals its formula in all 56,000,000 cells, and agrees with Natural Earth land in 99.37 per cent of 6,000 random cells; (4) the hillshade: flat ground (slope under 1 degree, 23.4 million cells) has a mean shade of 180, ground steeper than 30 degrees (625 thousand cells) 135; (5) 1,585 vertices of the 500, 1,000 and 1,500 m contours lie on their height in the DEM (median and 95th percentile difference 0.0 m), and the contour heights run from 100 to 2,000 m in steps of 100; (6) the three places projected by PROJ equal the GeoPackage (0.06 m), the distance Hargeisa to Berbera is 142.31 km (PROJ invgeod, WGS 84), and the heights at the points give the labels "1,260 m", "1,040 m" and "near sea level" by the rule on the map; (7) the 172 road lines are trunk or primary and equal an ogr2ogr count with the same filter.
- `check_project.py`: QGIS 4 opens the saved project: six valid layers, EPSG:32638, relative data sources, the layout of 304.8 x 355.6 mm, no absolute personal path in the file, and no text of the layout names a country or an area.
- `check_map.py`: the PNGs are 3600 x 4200 and 7200 x 8400 px, the JPEG 1755 x 2048, with the page's bands and a map that is not blank.
- `repro_test.py`: two runs of `process_terrain.py` gave the same pixels and features (6 files), and two runs of `make_map_qgis.py` gave byte-identical PNGs at 300 dpi and again at 600 dpi. QGIS writes text chunks into its PNGs, one with the time of the export; the script removes them (the pixels are untouched). The text of the project file is NOT identical between runs (QGIS writes new layer ids each time); the project was checked by opening it instead.
- `check_post_numbers.py` recomputes the numbers of the post. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG and full-size crops (the coast and colour bar, Hargeisa and the plateau, the escarpment) were looked at.

Not done:

- Opening the project in the QGIS window (it was only opened headless); the Copernicus licence document; a second elevation source; the length of the road; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_dem.py                       # network; four tiles, 127 MB (two more are read from the Day 5 package)
python3 -I process_terrain.py                 # QGIS 4.0.3 at /Applications/QGIS-final-4_0_3.app
../../.venv/bin/python -I validate_terrain.py # numpy; GDAL and PROJ command-line tools on PATH
python3 -I run_make_map.py
MAP_DPI=600 python3 -I run_make_map.py
python3 -I check_project.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I check_map.py
python3 -I check_post_numbers.py
../../.venv/bin/python -I repro_test.py       # about 4 minutes
../../.venv/bin/python -I write_metadata.py
```

## Process note

`qgis_process` takes a list of layers only as JSON on standard input, not as `--INPUT=a;b`. The first place filter asked Natural Earth for "Burao"; its name there is "Burco", so the first run had two places. A first subtitle said "about 1,300 m"; the model gives 1,258 m at the point, so it says 1,260 m. A first label said "at sea level" for Berbera; the model gives 14 m there, so it says "near sea level". The first page was 12 x 25.4 mm wide in floating point (304.79999999999995) and came out 3599 px; it is now 304.8 mm. The first layout stored absolute paths (a locked layer list); the map now follows the layer tree and the project stores only relative paths.
