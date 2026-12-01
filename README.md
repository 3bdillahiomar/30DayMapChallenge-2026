<div align="center">
  <h1>#30DayMapChallenge 2026</h1>
  <p><strong>30 days in the world of maps and geospatial data</strong></p>
  <p>Scripted, checked and reproducible maps: every map is built by code that validates its inputs and recomputes the numbers it prints.</p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.14" />
    <img src="https://img.shields.io/badge/numpy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="numpy" />
    <img src="https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge&logo=python&logoColor=white" alt="Matplotlib" />
    <img src="https://img.shields.io/badge/GDAL-4CAF50?style=for-the-badge" alt="GDAL" />
    <img src="https://img.shields.io/badge/R-rayshader-276DC3?style=for-the-badge&logo=r&logoColor=white" alt="R rayshader" />
    <img src="https://img.shields.io/badge/QGIS-589632?style=for-the-badge&logo=qgis&logoColor=white" alt="QGIS" />
  </p>
</div>

---

## Overview

One map a day for the 30 days of the #30DayMapChallenge in November 2026. The maps combine open data (OpenStreetMap, Copernicus Sentinel-2 and elevation data, NASA, NOAA, USGS, GEBCO, GBIF, Natural Earth and others) with careful, reproducible cartography: viewsheds, bathymetry, remote sensing, network analysis, a 3D relief, a film, and a puzzle from pen and paper.

![The maps of the 30 days](overview/Overview.png)

![The 30 days in one film](film_30_days/repo_version/Map_Challenge_2026_Repo.gif)

The film in full: [film_30_days/repo_version/Map_Challenge_2026_Repo.mp4](film_30_days/repo_version/Map_Challenge_2026_Repo.mp4) (50 s, silent) and [with a small original piano piece](film_30_days/repo_version/Map_Challenge_2026_Repo_piano.mp4) (made from scratch; no sample, no recording, nothing to license).

**28 of the 30 maps are shown here.** Day 1 and Day 14 use an imagery basemap and are not included (their code is); Day 3 and Day 10 show a substitute map without one. The overview and the film follow the same rule.

---

## Tech stack

* **Rendering and analysis:** `numpy`, `matplotlib`, `Pillow`, with `imageio-ffmpeg` for films
* **Raster and vector tools:** the GDAL and PROJ command-line tools (`gdal_translate`, `gdalwarp`, `ogr2ogr`, `gdaltransform`, `invgeod`)
* **3D relief:** R with `rayshader`, and QGIS (Day 27)
* **Data access:** public archives and APIs with no login (Earth Search for Sentinel-2, OSM Overpass and ohsome, USGS, NOAA, GBIF, JRC); each package records what was fetched, when, and its SHA-256

---

## Challenge index

| Day | Theme | Map | Core stack | Code |
| :-- | :-- | :-- | :-- | :-- |
| **01** | **Points** | *Not shown here: the map uses an imagery basemap.*<br>**Schools**<br>Schools as points, public and private, with the densest cells enlarged | `numpy`, `matplotlib`, `GDAL` | [`01_points/day1_school_map`](./01_points/day1_school_map) |
| **02** | **Lines** | <a href="02_lines/day2_facebook%20maps/Hargeisa_Roads_Day02_Lines_v1_facebook.jpg"><img src="02_lines/day2_facebook%20maps/Hargeisa_Roads_Day02_Lines_v1_facebook.jpg" width="150" alt="Roads"></a><br>**Roads**<br>Every OpenStreetMap road of a city, drawn as lines | `numpy`, `matplotlib` | [`02_lines/Hargeisa_Roads_Package`](./02_lines/Hargeisa_Roads_Package) |
| **03** | **Polygons** | <a href="03_polygons/day3_facebook%20maps/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v2_facebook.jpg"><img src="03_polygons/day3_facebook%20maps/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v2_facebook.jpg" width="150" alt="Buildings compared"></a><br>**Buildings compared**<br>Building footprints as polygons, with the densest squares enlarged | `numpy`, `matplotlib`, `Pillow` | [`03_polygons/Hargeisa_vs_Mogadishu_Package`](./03_polygons/Hargeisa_vs_Mogadishu_Package) |
| **04** | **Clusters** | <a href="04_clusters/day4_facebook%20maps/Hargeisa_Connect_Day04_Clusters_still_facebook.jpg"><img src="04_clusters/day4_facebook%20maps/Hargeisa_Connect_Day04_Clusters_still_facebook.jpg" width="150" alt="Connections"></a><br>**Connections**<br>How a city connects, as clusters | `numpy`, `matplotlib`, `Pillow`, `imageio-ffmpeg`, `GDAL` | [`04_clusters/Hargeisa_Connect_Package`](./04_clusters/Hargeisa_Connect_Package) |
| **05** | **Sight** | <a href="05_sight/day5_facebook%20maps/Hargeisa_Viewshed_Day05_Sight_v2_facebook.jpg"><img src="05_sight/day5_facebook%20maps/Hargeisa_Viewshed_Day05_Sight_v2_facebook.jpg" width="150" alt="Viewshed"></a><br>**Viewshed**<br>What can be seen from a hill: a viewshed on a Copernicus elevation model | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`05_sight/Hargeisa_Viewshed_Package`](./05_sight/Hargeisa_Viewshed_Package) |
| **06** | **Vintage** | <a href="06_vintage/day6_facebook%20maps/Berbera_Plan_Day06_Vintage_v1_facebook.jpg"><img src="06_vintage/day6_facebook%20maps/Berbera_Plan_Day06_Vintage_v1_facebook.jpg" width="150" alt="Town plan"></a><br>**Town plan**<br>A plan of a coastal town in the style of an old survey | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`06_vintage/Berbera_Plan_Package`](./06_vintage/Berbera_Plan_Package) |
| **07** | **10-minute map** | <a href="07_10_minute_map/day7_facebook%20maps/Berbera_Sea_Day07_10MinuteMap_v2_facebook.jpg"><img src="07_10_minute_map/day7_facebook%20maps/Berbera_Sea_Day07_10MinuteMap_v2_facebook.jpg" width="150" alt="How fast the sea floor falls"></a><br>**How fast the sea floor falls**<br>How fast the sea floor falls away from the shore (NOAA bathymetry) | `numpy`, `matplotlib`, `Pillow` | [`07_10_minute_map/Berbera_Sea_Package`](./07_10_minute_map/Berbera_Sea_Package) |
| **08** | **Utopia** | <a href="08_utopia/day8_facebook%20maps/Hargeisa_Metro_Day08_Utopia_v2_facebook.jpg"><img src="08_utopia/day8_facebook%20maps/Hargeisa_Metro_Day08_Utopia_v2_facebook.jpg" width="150" alt="Metro"></a><br>**Metro**<br>An imagined metro for a city that has none | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`08_utopia/Hargeisa_Metro_Package`](./08_utopia/Hargeisa_Metro_Package) |
| **09** | **Urban / rural** | <a href="09_urban_rural/city_edge_facebook%20maps/City_Edge_Day09_UrbanRural_v5_facebook.jpg"><img src="09_urban_rural/city_edge_facebook%20maps/City_Edge_Day09_UrbanRural_v5_facebook.jpg" width="150" alt="City edge"></a><br>**City edge**<br>Where does the city end? Built land seen from its centre outwards | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`09_urban_rural/City_Edge_Package`](./09_urban_rural/City_Edge_Package) |
| **10** | **Prompting only** | <a href="10_prompting_only/africa_water_facebook%20maps/Africa_Water_Day10_Prompting_v1_facebook.jpg"><img src="10_prompting_only/africa_water_facebook%20maps/Africa_Water_Day10_Prompting_v1_facebook.jpg" width="150" alt="Water across a continent"></a><br>**Water across a continent**<br>A map of the series, made only by describing it in words | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`10_prompting_only/Africa_Water_Package`](./10_prompting_only/Africa_Water_Package) |
| **11** | **Sound** | <a href="11_sound/london_noise_facebook%20maps/London_Noise_Day11_Sound_v3_facebook.jpg"><img src="11_sound/london_noise_facebook%20maps/London_Noise_Day11_Sound_v3_facebook.jpg" width="150" alt="Noise"></a><br>**Noise**<br>Road and rail noise of a big city | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`11_sound/London_Noise_Package`](./11_sound/London_Noise_Package) |
| **12** | **Power** | <a href="12_power/wind_power_facebook%20maps/Wind_Power_Day12_Power_v4_facebook.jpg"><img src="12_power/wind_power_facebook%20maps/Wind_Power_Day12_Power_v4_facebook.jpg" width="150" alt="Wind power"></a><br>**Wind power**<br>Wind power density from the Global Wind Atlas | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`12_power/Wind_Power_Package`](./12_power/Wind_Power_Package) |
| **13** | **Interactions** | <a href="13_interactions/juba_shabelle_facebook%20maps/Juba_Shabelle_Day13_Interactions_v4_facebook.jpg"><img src="13_interactions/juba_shabelle_facebook%20maps/Juba_Shabelle_Day13_Interactions_v4_facebook.jpg" width="150" alt="Two rivers"></a><br>**Two rivers**<br>Where two rivers begin: a drainage network | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`13_interactions/Juba_Shabelle_Package`](./13_interactions/Juba_Shabelle_Package) |
| **14** | **Borgesian map** | *Not shown here: the map uses an imagery basemap.*<br>**One to one**<br>The same place at scales from 1:1,000,000 down to one to one | `numpy`, `matplotlib`, `Pillow`, `imageio-ffmpeg`, `GDAL` | [`14_borgesian_map/Hargeisa_One_To_One_Package`](./14_borgesian_map/Hargeisa_One_To_One_Package) |
| **15** | **Inside / out** | <a href="15_inside_out/sea_floor_facebook%20maps/Sea_Floor_Day15_InsideOut_v1_facebook.jpg"><img src="15_inside_out/sea_floor_facebook%20maps/Sea_Floor_Day15_InsideOut_v1_facebook.jpg" width="150" alt="Sea floor"></a><br>**Sea floor**<br>The sea floor seen from below (ETOPO 2022) | `numpy`, `matplotlib`, `Pillow`, `imageio-ffmpeg`, `GDAL` | [`15_inside_out/Sea_Floor_Package`](./15_inside_out/Sea_Floor_Package) |
| **16** | **Collaborative map** | <a href="16_collaborative_map/africa_mappers_facebook%20maps/Africa_Mappers_Day16_Collaborative_v2_facebook.jpg"><img src="16_collaborative_map/africa_mappers_facebook%20maps/Africa_Mappers_Day16_Collaborative_v2_facebook.jpg" width="150" alt="Who mapped the cities"></a><br>**Who mapped the cities**<br>Who mapped the big cities: OpenStreetMap contributors per city | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`16_collaborative_map/Africa_Mappers_Package`](./16_collaborative_map/Africa_Mappers_Package) |
| **17** | **Light and dark** | <a href="17_light_and_dark/night_lights_facebook%20maps/Night_Lights_Day17_LightDark_v1_facebook.jpg"><img src="17_light_and_dark/night_lights_facebook%20maps/Night_Lights_Day17_LightDark_v1_facebook.jpg" width="150" alt="The land at night"></a><br>**The land at night**<br>A region at night, from NASA VIIRS night pictures | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`17_light_and_dark/Night_Lights_Package`](./17_light_and_dark/Night_Lights_Package) |
| **18** | **Null** | <a href="18_null/sea_floor_measured_facebook%20maps/Sea_Floor_Measured_Day18_Null_v1_facebook.jpg"><img src="18_null/sea_floor_measured_facebook%20maps/Sea_Floor_Measured_Day18_Null_v1_facebook.jpg" width="150" alt="Sea floor measured"></a><br>**Sea floor measured**<br>Where the sea floor has been measured (GEBCO type-identifier grid) | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`18_null/Sea_Floor_Measured_Package`](./18_null/Sea_Floor_Measured_Package) |
| **19** | **Smell** | <a href="19_smell/incense_trees_facebook%20maps/Incense_Trees_Day19_Smell_v2_facebook.jpg"><img src="19_smell/incense_trees_facebook%20maps/Incense_Trees_Day19_Smell_v2_facebook.jpg" width="150" alt="Incense trees"></a><br>**Incense trees**<br>Where frankincense and myrrh trees have been recorded (GBIF) | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`19_smell/Incense_Trees_Package`](./19_smell/Incense_Trees_Package) |
| **20** | **Hexagons** | <a href="20_hexagons/quake_hexagons_facebook%20maps/Quake_Hexagons_Day20_Hexagons_v1_facebook.jpg"><img src="20_hexagons/quake_hexagons_facebook%20maps/Quake_Hexagons_Day20_Hexagons_v1_facebook.jpg" width="150" alt="Earthquakes"></a><br>**Earthquakes**<br>Earthquakes 1973 to 2025 in 50 km equal-area hexagons (USGS) | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`20_hexagons/Quake_Hexagons_Package`](./20_hexagons/Quake_Hexagons_Package) |
| **21** | **OpenStreetMap** | <a href="21_openstreetmap/hargeisa_road_sessions_facebook%20maps/Hargeisa_Road_Sessions_Day21_OpenStreetMap_v1_facebook.jpg"><img src="21_openstreetmap/hargeisa_road_sessions_facebook%20maps/Hargeisa_Road_Sessions_Day21_OpenStreetMap_v1_facebook.jpg" width="150" alt="Road bursts"></a><br>**Road bursts**<br>When roads were added to OpenStreetMap: bursts of mapping | `numpy`, `matplotlib`, `Pillow` | [`21_openstreetmap/Hargeisa_Road_Sessions_Package`](./21_openstreetmap/Hargeisa_Road_Sessions_Package) |
| **22** | **Projections** | <a href="22_projections/hargeisa_world_distances_facebook%20maps/Hargeisa_World_Distances_Day22_Projections_v1_facebook.jpg"><img src="22_projections/hargeisa_world_distances_facebook%20maps/Hargeisa_World_Distances_Day22_Projections_v1_facebook.jpg" width="150" alt="The world from one point"></a><br>**The world from one point**<br>The world measured from one point: an azimuthal equidistant projection | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`22_projections/World_From_Hargeisa_Package`](./22_projections/World_From_Hargeisa_Package) |
| **23** | **Taste** | <a href="23_taste/sea_salt_facebook%20maps/Sea_Salt_Day23_Taste_v1_facebook.jpg"><img src="23_taste/sea_salt_facebook%20maps/Sea_Salt_Day23_Taste_v1_facebook.jpg" width="150" alt="Sea salt"></a><br>**Sea salt**<br>How salty the sea is (NOAA World Ocean Atlas) | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`23_taste/Sea_Salt_Package`](./23_taste/Sea_Salt_Package) |
| **24** | **Network** | <a href="24_network/telecom_towers_facebook%20maps/Telecom_Towers_East_Africa_Day24_Network_v1_facebook.jpg"><img src="24_network/telecom_towers_facebook%20maps/Telecom_Towers_East_Africa_Day24_Network_v1_facebook.jpg" width="150" alt="Telecom towers"></a><br>**Telecom towers**<br>Communication towers as OpenStreetMap has them | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`24_network/Telecom_Towers_East_Africa_Package`](./24_network/Telecom_Towers_East_Africa_Package) |
| **25** | **Is this a map?** | <a href="25_is_this_a_map/wikipedia_dots_facebook%20maps/Wikipedia_Dots_Day25_IsThisAMap_v1_facebook.jpg"><img src="25_is_this_a_map/wikipedia_dots_facebook%20maps/Wikipedia_Dots_Day25_IsThisAMap_v1_facebook.jpg" width="150" alt="Wikipedia dots"></a><br>**Wikipedia dots**<br>A map made only of dots: Wikipedia articles with coordinates | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`25_is_this_a_map/Wikipedia_Dots_Package`](./25_is_this_a_map/Wikipedia_Dots_Package) |
| **26** | **Water** | <a href="26_water/water_change_facebook%20maps/Water_Change_Day26_Water_v1_facebook.jpg"><img src="26_water/water_change_facebook%20maps/Water_Change_Day26_Water_v1_facebook.jpg" width="150" alt="Where the water changed"></a><br>**Where the water changed**<br>Where inland water was seen more or less often (JRC Global Surface Water) | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`26_water/Water_Change_Package`](./26_water/Water_Change_Package) |
| **27** | **New tool** | <a href="27_new_tool/relief_rayshader_facebook%20maps/Relief_Rayshader_Day27_NewTool_v1_facebook.jpg"><img src="27_new_tool/relief_rayshader_facebook%20maps/Relief_Rayshader_Day27_NewTool_v1_facebook.jpg" width="150" alt="Relief in R"></a><br>**Relief in R**<br>A 3D relief from the sea to the highlands, made in R with rayshader (Copernicus DEM) | `numpy`, `matplotlib`, `Pillow`, `imageio-ffmpeg`, `GDAL` | [`27_new_tool/Relief_Rayshader_Package`](./27_new_tool/Relief_Rayshader_Package) |
| **28** | **Feeling** | <a href="28_feeling/hot_ground_facebook%20maps/Hot_Ground_Day28_Feeling_v1_facebook.jpg"><img src="28_feeling/hot_ground_facebook%20maps/Hot_Ground_Day28_Feeling_v1_facebook.jpg" width="150" alt="Hot ground"></a><br>**Hot ground**<br>How hot the ground gets: NASA MODIS land surface temperature | `numpy`, `matplotlib`, `Pillow` | [`28_feeling/Hot_Ground_Package`](./28_feeling/Hot_Ground_Package) |
| **29** | **Raster** | <a href="29_raster/kalqoray_trend_facebook%20maps/Kalqoray_Dam_Trend_Day29_Raster_v1_facebook.jpg"><img src="29_raster/kalqoray_trend_facebook%20maps/Kalqoray_Dam_Trend_Day29_Raster_v1_facebook.jpg" width="150" alt="The dam month by month"></a><br>**The dam month by month**<br>One reservoir in 20 Sentinel-2 pictures, one a month, and how often each pixel was water | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`29_raster/Kalqoray_Dam_Trend_Package`](./29_raster/Kalqoray_Dam_Trend_Package) |
| **30** | **Pen and paper** | <a href="30_pen_and_paper/hargeisa_one_pen_facebook%20maps/Hargeisa_One_Pen_Day30_Pen_And_Paper_v1_facebook.jpg"><img src="30_pen_and_paper/hargeisa_one_pen_facebook%20maps/Hargeisa_One_Pen_Day30_Pen_And_Paper_v1_facebook.jpg" width="150" alt="One pen"></a><br>**One pen**<br>How many times must a pen leave the paper to draw every street? An Euler count (OpenStreetMap) | `numpy`, `matplotlib`, `Pillow`, `GDAL` | [`30_pen_and_paper/Hargeisa_One_Pen_Package`](./30_pen_and_paper/Hargeisa_One_Pen_Package) |

Where a day has several maps, the table shows the one used in the film (see `film_30_days/manifest.csv`); the other maps are in the same day folder, except those that use an imagery basemap.

---

## How each package is organised

`fetch_*.py` (network, with a generic client name) &rarr; `prepare_*.py` &rarr; `validate_*.py` (independent checks; the map refuses to draw unless they passed) &rarr; `make_map.py` (the layout is asserted: texts inside their boxes, no overlaps) &rarr; `check_post_numbers.py` (every number of the post recomputed) &rarr; `package_outputs.py` &rarr; `repro_test.py` (a second run gives byte-identical files) &rarr; `write_metadata.py` (`SOURCE_METADATA.json`: checksums, results, limits). Each package also has a `README.md` that says what the map shows, the numbers, the checks, the limits and the sources.

* `*facebook maps/` hold the posted images, `*linkedin maps/` the post texts.
* `film_30_days/`: the film (`repo_version/`), the piano music and the scripts that make them. `overview/`: the figure above and the script of this README.

---

## What is not here

Maps that use an imagery basemap (Days 1, 3, 10 and 14), and anything made from them; downloaded source data, film frames, the Python and R environments, raw and large data files, and the 600 and 1200 dpi PNGs are left out to keep the repository small. Each package's `README.md` says where its data came from and how to fetch it again; sources and credits are also printed on each map. Licences differ by source (for example OpenStreetMap contributors, ODbL; Copernicus Sentinel and DEM data; Natural Earth, public domain): check them before reusing a dataset.

---

## Getting started

1. **Set up Python:**
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Install GDAL** (command-line tools), for example `brew install gdal`. Day 27 also needs R with `rayshader` (see its package README).
3. **Run a package** (every package README lists its steps; most use `python -I`):
   ```bash
   cd <day folder>/<package>
   python -I fetch_*.py        # only where data must be downloaded
   python -I prepare_*.py && python -I validate_*.py && python -I make_map.py
   ```

---

## Licence

The code is released under the [MIT licence](./LICENSE). The maps, data and credits keep the licences of their sources (see "What is not here" and the credits on each map); the MIT licence does not change them.

<div align="center">
  <p><strong>Author:</strong> 3bdillahiomar</p>
</div>
