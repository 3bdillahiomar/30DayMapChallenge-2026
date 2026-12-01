# Ceerigaabo: what can you see from Shimbiris?

Day 5: Sight | #30DayMapChallenge 2026

A viewshed map. From the OpenStreetMap point for Shimbiris, the highest peak in the area, it shows which land and which of the town's buildings can be seen by an observer standing 2 m, 20 m and 100 m above the ground at the summit.

## The finding

Ceerigaabo sits on a flat plateau about 650 m below the summit and 18.6 km away. A ridge shadow hides most of the plateau from a person standing on the summit, and the town sits at the edge of it.

| Observer above the summit | Town buildings in sight | Added by this height |
| --- | --- | --- |
| Standing, 2 m | 19.0% (1,707) | 19.0% |
| On a 20 m mast | 33.4% (3,005) | 14.4% (1,298) |
| 100 m up | 87.6% (7,885) | 54.2% (4,880) |
| Never in sight, even from 100 m | 12.4% (1,118) | |

(Of the 9,003 footprints in the town. Land in sight inside the map frame: 174 km2 at 2 m, 313 km2 at 20 m and 706 km2 at 100 m, of 1,336 km2.)

- **Height unlocks the town.** The step from a 20 m mast to 100 m up is the big one: 54 percentage points of the town come into view.
- **The standing-on-the-summit figure is not stable.** The mapped summit point is 324 m from the highest cell of the elevation model, and a 30 m model cannot place the observer more precisely than that. Moving the observer by up to a few hundred metres gives 0% to 19% at 2 m, 29% to 33% at 20 m and 86% to 88% at 100 m (table below). The 100 m result is solid; the 2 m result is not, and the map says so.
- **The profile shows why.** Along the straight line from the summit to the town centre, a rise 2.8 km from the summit blocks the 2 m sight line, a knoll 12.8 km out blocks the 20 m line, and the 100 m line clears both. The profile and the viewshed agree on the town centre for all three heights.

## Contents

- `outputs/Ceerigaabo_Viewshed_Day05_Sight_v1.png`: the map, 3600 x 4200 px (6.4 MB); `_600dpi.png` at 7200 x 8400 px (16.9 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, made from the 600 dpi PNG).
- `outputs/Ceerigaabo_Viewshed_Stats.csv`, `outputs/Ceerigaabo_Viewshed_Key_numbers.json`: the numbers above, as written by `make_map.py`.
- `outputs/Ceerigaabo_Viewshed_Validation.json`: the independent check of the viewsheds (below).
- `data/`: `ceerigaabo_area_buildings.geojson.gz` (17,087 footprints, EPSG:32638), `dem_utm38n_30m.tif` and `.npz` (the elevation model), `viewshed_shimbiris_{2,20,100}m.tif` and `viewshed.npz`, `town.npz` (which footprints are the town), `osm_peaks.csv`, `viewshed_sensitivity.csv`.
- `downloads/`: the three downloaded source files, each in its own folder (83 MB). Read only; `prepare_data.py` is the only script that reads them.
- Scripts: `prepare_data.py`, `make_map.py`, `validate_viewshed.py`, `package_outputs.py`, `write_metadata.py`; `requirements.txt`; `SOURCE_METADATA.json` (sources, commands, parameters, results, checks, checksums of every file).
- Posting copies: `../day5_linkedin maps/` holds the 300 and 600 dpi PNGs, `../day5_facebook maps/` the JPEG.

## How to read the map

- **Land.** The terrain is a hillshade with 100 m contours. Land that can be seen is tinted: mint for what a standing observer sees, mid blue-green for what a 20 m mast adds, dark blue for what 100 m adds. Grey is out of sight. The tints are nested: a higher observer sees everything a lower one does.
- **Buildings.** Each Google Open Buildings footprint is coloured by the lowest height at which it can be seen: coral (standing), amber (20 m), warm white (100 m), slate (never). The map shows all 12,446 footprints in the frame; the percentages are for the 9,003 in the town.
- **Insets.** A 4.6 km zoom on the town, and the terrain profile along the dashed line from the summit to the town centre.
- **Town.** The largest group of footprints linked centre to centre within 150 m. The next largest group has 325 footprints, so the town is unambiguous.

## Method

1. Download Google Open Buildings tile 3d9, the Copernicus GLO-30 tile N10 E047 and the OSM peaks within 45 km (sources below). Cut the footprints to a 75 x 65 km box and reproject to UTM 38N (`ogr2ogr`).
2. Warp the DEM to UTM 38N at 30 m (`gdalwarp`, bilinear). `gdal_viewshed` needs metres in both directions.
3. Observer: the OSM node for Shimbiris (tagged 2,460 m; the DEM reads 2,437 m there). Run `gdal_viewshed` at observer heights of 2, 20 and 100 m above the ground, target height 3 m (a roof), curvature and refraction coefficient 0.85714, to 60 km.
4. Sample the three viewsheds at the centre of each footprint's bounding box and class each footprint by the lowest height that sees it.
5. Draw the hillshade, the tints, the footprints, the profile (terrain sampled along the line, with the same curvature correction) and the legend.

## Sensitivity

Share of the town's 9,003 buildings in sight. The first row is the mapped result.

| Variant | 2 m | 20 m | 100 m |
| --- | --- | --- | --- |
| Mapped result | 19.0% | 33.4% | 87.6% |
| Target (roof) 0 m | 13.7% | 29.2% | 84.3% |
| Target (roof) 6 m | 22.7% | 37.6% | 89.6% |
| Observer at the DEM's highest cell (324 m away) | 0.0% | 29.9% | 86.1% |
| Observer 100 m west | 0.9% | 32.8% | 86.8% |
| Observer 100 m east | 12.4% | 28.7% | 86.0% |
| Observer 100 m south | 5.0% | 33.4% | 87.2% |
| Observer 100 m north | 16.3% | 31.6% | 86.8% |

The map's note quotes the observer-position range only (0 to 19%, 29 to 33%, 86 to 88%). A different roof height shifts each figure by a few points and does not change the ranking.

## Validation

- `validate_viewshed.py` decides visibility for 600 random cells per height with a separate line-of-sight test (bilinear terrain along the straight line, the same curvature correction) and compares with `gdal_viewshed`. They agree on 99.0%, 99.0% and 99.5% of cells at 2, 20 and 100 m; the disagreements are cells at the edge of a visible area.
- The profile on the map reproduces the viewshed at the town centre for all three heights.
- The observer cell is in sight at every height, and the viewsheds are nested. The highest cell of the 51 x 46 km elevation window is 0.32 km from the OSM summit, and Shimbiris is the highest-tagged OSM peak within 45 km, so "the highest peak around" is supported by the data in this window.
- Two consecutive runs of `make_map.py` gave a byte-identical PNG, and `prepare_data.py` reproduced all ten data files byte for byte.
- Looked at in full and in close-up crops of the town inset and the profile.

## Data sources and reuse

- **Buildings:** Google Open Buildings v3 (Google Research), tile 3d9 from the public bucket, downloaded 5 November 2026 (<https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_4_gzip/3d9_buildings.csv.gz>). Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. This is a different download from the shapefiles used for Days 3 and 4, and its imagery date is not in the file. `data/ceerigaabo_area_buildings.geojson.gz` is a modified copy: cut to a box and reprojected, with no footprint added, removed or edited.
- **Elevation:** Copernicus DEM GLO-30 (<https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N10_00_E047_00_DEM/Copernicus_DSM_COG_10_N10_00_E047_00_DEM.tif>), a surface model. Because the map uses data derived from it, it prints the notice for modified data: "Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". That wording comes from several secondary sources describing the licence; I did not open the licence PDF, so check it before publishing (<https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf>).
- **Peaks:** OpenStreetMap contributors (ODbL), through the Overpass API, snapshot time 2026-11-05T11:17:46Z. The query is in `SOURCE_METADATA.json`.
- No satellite imagery is used, so there is no Esri credit.

## Interpretation limits

- **A surface model, not bare ground.** The Copernicus DEM includes buildings and tree canopy and is smoothed at 30 m, so ridges, trees and the town itself are approximated. It cannot see a wall or a single tree.
- **Footprints have no heights.** Every building is treated as a 3 m target, a typical roof. Taller buildings would be seen from lower; a high wall in front of a house is not modelled.
- **"In sight" is geometric.** It means a line from the observer to a 3 m target clears the terrain. It does not account for haze, light, or whether a human eye could tell a building from the ground at 18 km.
- **Observer heights are hypothetical.** Nobody stands 100 m above the summit; 2 m is a person, 20 m a mast, 100 m a balloon or drone. The map is about how much height matters, not about a real vantage point.
- **The summit position is approximate.** The OSM point and the DEM's highest cell are 324 m apart, and the 2 m result depends on which you take (0% or 19%). The mapped point is the one in the data.
- **The footprints are machine-detected** from satellite imagery, not a cadastre. Small footprints may be sheds, and the detection may be incomplete. 3,443 further footprints in the frame (outside the town) are drawn but not counted.
- **The map uses no administrative boundary.** "Ceerigaabo" is the town as the footprints form it; the map says nothing about where it ends administratively.
- The OSM elevation tag (2,460 m) and the DEM (2,437 m at the point, 2,445 m at its highest cell) differ; the map prints the OSM tag and attributes it. Other sources give other figures for this peak.

## Reproduce locally

Use Python 3.10 or later and the GDAL command-line tools (GDAL 3.13.1 was used; `ogr2ogr`, `gdalwarp`, `gdal_translate`, `gdaltransform` and `gdal_viewshed` must be on the path). From this folder:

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

To re-download the three files, the URLs are above (each goes in its own empty folder under `downloads/`). Running the downloads again fetches whatever the sources serve today, which may differ; keep `downloads/` if you need the identical map. `make_map.py` reads only `data/` and writes to `outputs/`. DejaVu Sans is the specified font.

## Open in QGIS

Add `data/dem_utm38n_30m.tif` and the three `data/viewshed_shimbiris_*m.tif` rasters (EPSG:32638; 255 = in sight, 0 = hidden) and `gunzip -k data/ceerigaabo_area_buildings.geojson.gz` for the footprints. The viewsheds are nested, so stacking them with different tints reproduces the map.
