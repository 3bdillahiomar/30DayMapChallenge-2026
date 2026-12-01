# Somalia: Airports & Airfields

Day 1: Points | #30DayMapChallenge

## Contents

- `outputs/Somalia_Airports_Day01_Points.png`: full-resolution map, 3600 x 4200 pixels.
- `data/somalia_airports_mapped.csv`: the 40 records used in the map.
- `data/somalia_airports_mapped.geojson`: the same 40 records as GIS-ready points.
- `data/somalia_airports_all.csv`: all 45 Somalia-coded records before filtering.
- `data/ourairports.csv`: the original worldwide OurAirports download used for this map.
- `data/countries.geojson`: the original worldwide Natural Earth 1:10m country polygons.
- `data/esri_shaded_relief.png`: the georeferenced Esri relief export used behind the points.
- `data/esri_shaded_relief.pgw` and `.prj`: raster georeferencing in WGS 84.
- `data/esri_shaded_relief_export.json` and `esri_service_metadata.json`: export extent, request and service provenance.
- `make_map.py`: Python script to reproduce the map from the included source snapshots.
- `requirements.txt`: Python dependencies.
- `SOURCE_METADATA.json`: source URLs, processing notes, counts and raw-source checksums.

## Data sources and reuse

Airport locations and categories: OurAirports, retrieved 1 November 2026.
Source: https://ourairports.com/data/
Download: https://raw.githubusercontent.com/davidmegginson/ourairports-data/main/airports.csv
OurAirports releases its data to the public domain.

Country polygons: Natural Earth, 1:10m admin-0 countries, retrieved 1 November 2026.
Source: https://www.naturalearthdata.com/about/
Download: https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson
Natural Earth data is in the public domain. Boundaries follow its de facto depiction.

Basemap / Relief: Esri Shaded Relief (World_Shaded_Relief), retrieved 1 November 2026.
Copyright:(c) 2014 Esri. Source elevation: USGS GTOPO30, SRTM and NED.
Service: https://server.arcgisonline.com/ArcGIS/rest/services/World_Shaded_Relief/MapServer
Service information and terms: https://goto.arcgisonline.com/maps/World_Shaded_Relief
The relief image remains subject to Esri service terms; the public-domain statements above apply only to OurAirports and Natural Earth.
The supplied raster is a rendered cartographic image, not an elevation dataset for height measurements.

These are frozen source snapshots, rather than live feeds.

## Processing

Filter airport records to `iso_country == "SO"`, then exclude `type == "closed"`.
The 40 mapped records comprise 3 large, 2 medium and 35 small airports.
The five closed-classified records, including an under-construction entry, are retained only in the all-records CSV.
Airport categories follow the source and do not establish current operating status, passenger service, or runway quality. Selected locations are labelled.

Source coordinates use WGS 84 (EPSG:4326). The map uses an equidistant cylindrical projection with a standard parallel of 7.5 degrees north.

## Open in QGIS

Drag `data/somalia_airports_mapped.geojson` into QGIS. To import the CSV instead, use Add Delimited Text Layer, select longitude_deg as X and latitude_deg as Y, and set EPSG:4326. The boundary GeoJSON can also be opened directly. Drag `data/esri_shaded_relief.png` into QGIS with its `.pgw` and `.prj` sidecars kept in the same folder; use EPSG:4326 if prompted.

## Reproduce locally

Use Python 3.10 or later. From this extracted folder, run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 make_map.py
```

On Windows, activate the virtual environment with `.venv\Scripts\activate`.
The script saves the PNG in `outputs/`. It uses the included datasets and does not download data. DejaVu Sans is the specified font.

## Version 1: rebuilt from SWALIM data

`outputs/Somalia_Airports_Day01_Points_v1.png` redraws this map from the SWALIM verified runway shapefile in `data/airports/` instead of OurAirports. The original map, script and OurAirports files above are unchanged.

- `make_map_v1.py`: builds the v1 map. It reads `data/swalim_runways.geojson`, `data/countries.geojson` and the relief files; it does not read `ourairports.csv`.
- `data/swalim_runways.geojson`: the 73 SWALIM points as GeoJSON, derived from `data/airports/20260729_somalia_airports_finalcpg.shp` with `ogr2ogr`.
- All 73 SWALIM locations are mapped, in the source's four facility classes: Primary airport 1, Airport 10, Airfield 40, Airstrip 22. Operating status is unknown for 44 of them; none are filtered out.
- Labelled places are matched by SWALIM airport name. Garowe's SWALIM record has ICAO code HCGR; the v0 script keyed it as HCMW, which SWALIM assigns to a different strip (No. 50, Lower Shabelle).
- The map names SWALIM only in the DATA credit. Natural Earth (boundaries) and Esri (relief) credits are kept. `Somalia_Airports_Day01_With_Source_Data.zip` still holds the original version and was not rebuilt.
- Facility class is the source's own label and is not a size ranking: for example Bosaso, Galkayo and Garowe are recorded as airfields.

Run it the same way as the original: `python3 make_map_v1.py` from this folder.
