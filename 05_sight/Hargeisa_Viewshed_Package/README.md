# Hargeisa: what can you see from Naasa Hablood?

Day 5: Sight | #30DayMapChallenge 2026

The Hargeisa counterpart of the Ceerigaabo viewshed map (`../Ceerigaabo_Viewshed_Package/`), in the same template, with the same observer heights, target height, colours and legend. From the OpenStreetMap point for Buur Naaso Hablood Koonfur-Bari, the south-east of the Naasa Hablood hills, it shows which land and which of the city's buildings can be seen by an observer standing 2 m, 20 m and 100 m above the ground at the summit.

## The finding

Naasa Hablood is a good vantage point, and the answer is different from Ceerigaabo's: here height matters little, and position matters a lot.

| Observer above the summit | City buildings in sight | Added by this height |
| --- | --- | --- |
| Standing, 2 m | 71.3% (126,372) | 71.3% |
| On a 20 m mast | 75.2% (133,295) | 3.9% (6,923) |
| 100 m up | 85.0% (150,750) | 9.8% (17,455) |
| Never in sight, even from 100 m | 15.0% (26,566) | |

(Of the 177,316 footprints in the city. Land in sight inside the map frame: 604 km2 at 2 m, 671 km2 at 20 m and 826 km2 at 100 m, of 1,081 km2.)

- **The summit sees most of the city.** The hill is only 137 m above the city centre and 7.0 km from it, and the city spreads out below it. A standing observer already sees 71% of the buildings.
- **Position matters.** The OSM point is 30 m from the elevation model's highest cell, and the two give 71.3% and 72.1%. But the city lies south-west of the hill, so 100 m down the far (east or north) slope the hill itself blocks the view: 0.5% and 0.7% of the city in sight standing, and 10.8% and 41.7% from a 20 m mast. From 100 m up the share stays at 80 to 85% for every observer position tried (table below).
- **The hidden buildings sit in a band through the dense centre.** The city centre itself is hidden at all three heights: along the line from the summit, low rises 0.3 to 0.9 km in front of it block the 2 m, 20 m and 100 m sight lines (at 6.1, 6.1 and 6.7 km of 7.0 km). The zoom inset shows the 4.5 km square with the most buildings hidden when standing: 23,714 of its 48,295 city buildings. The profile and the viewshed agree at the city centre for all three heights.

## Contents

- `outputs/Hargeisa_Viewshed_Day05_Sight_v1.png`: the map, 3600 x 4200 px (9.6 MB); `_600dpi.png` at 7200 x 8400 px (24.9 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, made from the 600 dpi PNG).
- `outputs/Hargeisa_Viewshed_Stats.csv`, `outputs/Hargeisa_Viewshed_Key_numbers.json`: the numbers above, as written by `make_map.py`.
- `outputs/Hargeisa_Viewshed_Validation.json`: the independent check of the viewsheds (below).
- `data/`: `hargeisa_buildings.geojson.gz` (the 190,035 footprints of Days 3 and 4, EPSG:32638), `dem_utm38n_30m.tif` and `.npz`, `viewshed_naasa_hablood_{2,20,100}m.tif` and `viewshed.npz`, `city.npz` (which footprints are the city), `osm_peaks.csv`, `viewshed_sensitivity.csv`.
- `downloads/`: the two elevation tiles and the OSM peaks, each in its own folder (72 MB). Read only; `prepare_data.py` is the only script that reads them.
- Scripts: `prepare_data.py`, `make_map.py`, `validate_viewshed.py`, `package_outputs.py`, `write_metadata.py`; `requirements.txt`; `SOURCE_METADATA.json` (sources, commands, parameters, results, checks, checksums of every file).
- Posting copies: `../day5_linkedin maps/` holds the 300 and 600 dpi PNGs, `../day5_facebook maps/` the JPEG, beside the Ceerigaabo files (untouched; checksums compared before and after).

## How to read the map

- **Land.** A hillshade with 50 m contours. Land that can be seen is tinted: mint for what a standing observer sees, mid blue-green for what a 20 m mast adds, dark blue for what 100 m adds. Grey is out of sight. The tints are nested.
- **Buildings.** Each footprint is coloured by the lowest height at which it can be seen: coral (standing), amber (20 m), warm white (100 m), slate (never). The map shows all 190,035 footprints; the percentages are for the 177,316 in the city.
- **Insets.** A 4.5 km zoom on the stretch of the city where most buildings are hidden from a standing observer, and the terrain profile along the dashed line from the summit to the city centre.
- **City.** The largest group of footprints linked centre to centre within 150 m: 177,316 of 190,035. The next largest group has 1,549, so the city is unambiguous; the other 12,719 footprints are outlying and drawn but not counted.
- **Peaks.** The three labelled triangles are OSM nodes: the vantage, its north-west twin Buur Naaso Hablood Waqooyi-Galbeed (no elevation tag, 0.8 km away) and Buur Abaarso (1,463 m).

## Method

1. Footprints: the file used on Days 3 and 4, copied and checked against its checksum. Elevation: Copernicus GLO-30 tiles N09 E043 and N09 E044 (the frame crosses 44 E, about 7 km west of the city centre). Peaks: OSM nodes within 45 km, from the Overpass API.
2. Mosaic the two tiles and warp them to UTM 38N at 30 m (`gdalwarp`, bilinear). `gdal_viewshed` needs metres in both directions.
3. Observer: the OSM node for Buur Naaso Hablood Koonfur-Bari (tagged 1,420 m; the DEM reads 1,414 m there). Run `gdal_viewshed` at observer heights of 2, 20 and 100 m above the ground, target height 3 m (a roof), curvature and refraction coefficient 0.85714, to 60 km.
4. Sample the three viewsheds at the centre of each footprint's bounding box and class each footprint by the lowest height that sees it.
5. Find the city (exact single-linkage clusters at 150 m, from Delaunay edges), the zoom square (the 4.5 km square on a 500 m grid with the most city buildings not seen standing), and the profile (terrain sampled along the line, with the same curvature correction).

## Sensitivity

Share of the city's 177,316 buildings in sight. The first row is the mapped result.

| Variant | 2 m | 20 m | 100 m |
| --- | --- | --- | --- |
| Mapped result | 71.3% | 75.2% | 85.0% |
| Target (roof) 0 m | 56.9% | 61.1% | 74.1% |
| Target (roof) 6 m | 78.3% | 81.6% | 89.9% |
| Observer at the DEM's highest cell (30 m away) | 72.1% | 75.5% | 85.2% |
| Observer 100 m west | 60.6% | 67.0% | 81.3% |
| Observer 100 m south | 68.0% | 72.0% | 83.4% |
| Observer 100 m east (far slope) | 0.5% | 10.8% | 80.8% |
| Observer 100 m north (far slope) | 0.7% | 41.7% | 79.7% |

Unlike Ceerigaabo, the mapped point itself is reliable (the highest-cell variant is within 1 point), so these moves are real alternative positions, not uncertainty in the point: the near-summit and city-facing positions give 61 to 72% standing, the far-slope positions almost nothing. A different roof height shifts each figure by 5 to 14 points and does not change the ranking. The map's note quotes the summit and far-slope results.

## Validation

- `validate_viewshed.py` decides visibility for 600 random cells per height with a separate line-of-sight test (bilinear terrain along the straight line, the same curvature correction) and compares with `gdal_viewshed`. They agree on 99.0%, 99.0% and 99.2% of cells at 2, 20 and 100 m; the disagreements are cells at the edge of a visible area.
- The profile on the map reproduces the viewshed at the city centre for all three heights.
- The observer cell is in sight at every height, the viewsheds are nested, and the OSM summit is 30 m from the highest DEM cell within 500 m.
- Two consecutive runs of `make_map.py` gave a byte-identical PNG, and `prepare_data.py` reproduced all ten data files byte for byte.
- Looked at in full and in close-up crops of the zoom inset and the profile.

This checks the viewshed calculation against the same elevation model. It does not check the model against the real ground.

## Data sources and reuse

- **Buildings:** Google Open Buildings, from the shapefile supplied by the project owner, as on Days 3 and 4 (no version, date or licence in the file; Google publishes the dataset under CC BY 4.0 and ODbL 1.0, so check <https://sites.research.google/gr/open-buildings/> before republishing). Nothing was downloaded for the footprints.
- **Elevation:** Copernicus DEM GLO-30 tiles `Copernicus_DSM_COG_10_N09_00_E043_00_DEM.tif` and `..._E044_00_DEM.tif` (<https://copernicus-dem-30m.s3.amazonaws.com/>), downloaded 5 November 2026. They are a surface model. Because the map uses data derived from them, it prints the notice for modified data: "Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". That wording comes from several secondary sources describing the licence; I did not open the licence PDF, so check it before publishing (<https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf>).
- **Peaks:** OpenStreetMap contributors (ODbL), through the Overpass API, snapshot time 2026-11-05T11:39:07Z. The query is in `SOURCE_METADATA.json`.
- No satellite imagery is used, so there is no Esri credit.

## Interpretation limits

- **A surface model, not bare ground.** The Copernicus DEM includes buildings and tree canopy and is smoothed at 30 m, so small rises, trees and the dense city centre itself are approximated. Some of the hidden pockets in the dense centre are probably the surface of the settlement and small mounds, not hills; the data cannot separate them.
- **Footprints have no heights.** Every building is treated as a 3 m target. Taller buildings would be seen from lower; a high wall in front of a house is not modelled.
- **"In sight" is geometric.** It means a line from the observer to a 3 m target clears the surface model. It does not account for haze, light or whether a human eye could tell a building from the ground at 7 km.
- **Observer heights are hypothetical.** Nobody stands 100 m above the summit; 2 m is a person, 20 m a mast, 100 m a balloon or drone. The map is about how much height and position matter, not about a real viewpoint or a real mast.
- **Naasa Hablood is two hills.** The vantage is the south-east one (the node tagged 1,420 m). The north-west twin is 0.8 km away and is not used as an observer; a viewshed from it would differ.
- **The footprints are machine-detected** from satellite imagery, not a cadastre, and their date is not recorded. 12,719 outlying footprints in the frame are drawn but not counted.
- **The map uses no administrative boundary.** "Hargeisa" is the city as the footprints form it; the map says nothing about where it ends administratively.
- The OSM elevation tag (1,420 m) and the DEM (1,414 m at the point) differ by 6 m; the map prints the OSM tag and attributes it.
- The elevation tiles meet at 44 E, inside the frame; no seam is visible in the hillshade.

## Reproduce locally

Use Python 3.10 or later and the GDAL command-line tools (GDAL 3.13.1 was used; `gdalwarp`, `gdal_translate`, `gdaltransform` and `gdal_viewshed` must be on the path). From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py            # data/ from downloads/ (no network); -I: the downloads are untrusted data
python3 validate_viewshed.py          # independent check of the viewsheds
python3 make_map.py                   # 300 dpi PNG and the tables
MAP_DPI=600 python3 make_map.py       # 600 dpi PNG (run the 300 dpi one last so the key-numbers file describes it)
python3 package_outputs.py            # Facebook JPEG and posting copies; never overwrites
python3 -I write_metadata.py          # regenerates SOURCE_METADATA.json
```

To re-download the sources, the URLs are above and in `SOURCE_METADATA.json` (each file goes in its own empty folder under `downloads/`). Running the downloads again fetches whatever the sources serve today, which may differ; keep `downloads/` if you need the identical map. `make_map.py` reads only `data/` and writes to `outputs/`. DejaVu Sans is the specified font.

## Open in QGIS

Add `data/dem_utm38n_30m.tif` and the three `data/viewshed_naasa_hablood_*m.tif` rasters (EPSG:32638; 255 = in sight, 0 = hidden) and `gunzip -k data/hargeisa_buildings.geojson.gz` for the footprints. The viewsheds are nested, so stacking them with different tints reproduces the map.

## Version 2: the simple map

2026-11-06. The same viewshed as v1, with everything but the answer taken out. `make_map_v2.py` (v1's `make_map.py` and all v1 files are untouched) draws one observer, standing on the summit 2 m above the ground, on the same hillshade and frame:

- **Land.** Mint where a standing observer can see the ground, grey where not.
- **Buildings.** Coral if a 3 m roof can be seen, slate if not.
- **One number.** 71% of the city's buildings are in sight (126,372 of the 177,316 in the city); 28.7% (50,944) are not seen standing. 56% of the land in the frame (604 of 1,081 km2) is in sight too.
- **What was left out.** The 20 m and 100 m viewsheds, the two insets (zoom and terrain profile) and the extra peak labels. The viewshed raster, DEM, vantage point, city definition and footprints are v1's, so the numbers equal v1's 2 m row.

Read it with v1's caveats. Position matters: at the summit and at the model's highest cell, 30 m away, 71-72% are in sight; 100 m down the far (east or north) slope it is 0.5-0.7%. "Out of sight" means not seen standing: v1 shows that 3.9% more are seen from a 20 m mast, a further 9.8% from 100 m up, and 15.0% never. The surface model includes buildings, so some hidden pockets in the city are settlement or mounds, not hills. The number box in the lower right covers no footprint.

Files: `outputs/Hargeisa_Viewshed_Day05_Sight_v2.png` (3600 x 4200 px, 7.5 MB), `_v2_600dpi.png` (7200 x 8400 px, 20.3 MB), `_v2_facebook.jpg` (1755 x 2048 px, 0.79 MB), `outputs/Hargeisa_Viewshed_Stats_v2.csv`, `outputs/Hargeisa_Viewshed_Key_numbers_v2.json`, `make_map_v2.py`, `package_outputs_v2.py` and `add_version2_metadata.py`. Posting copies are in `../day5_linkedin maps/` (both PNGs) and `../day5_facebook maps/` beside the v1 files. `SOURCE_METADATA.json` has a `version_2` block with the checksums; before it was written, the checksums of all v1 files in the record (outputs, scripts, data files and posting copies) were re-verified. Two consecutive runs of `make_map_v2.py` gave byte-identical PNGs at 300 and at 600 dpi.

To rebuild: `python3 make_map_v2.py`, `MAP_DPI=600 python3 make_map_v2.py`, `python3 make_map_v2.py` (so the JSON records 300 dpi), `python3 package_outputs_v2.py`, `python3 add_version2_metadata.py`.
