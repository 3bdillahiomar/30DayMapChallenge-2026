# Mogadishu: building footprints

Day 3: Polygons | #30DayMapChallenge 2026

The Mogadishu counterpart of the Hargeisa Day 3 map (`../Hargeisa_Buildings_Package/`, version 4 look). Same layout, size classes, basemap treatment and three-inset design; the data, frame and inset squares are Mogadishu's.

## Contents

- `outputs/Mogadishu_Buildings_Day03_Polygons_v1.png`: the map, 3600 x 4200 px (17.6 MB).
- `outputs/Mogadishu_Buildings_Day03_Polygons_v1_600dpi.png`: the same map at 600 dpi, 7200 x 8400 px (55.8 MB).
- `outputs/Mogadishu_Buildings_Day03_Polygons_v1_facebook.jpg`: 1755 x 2048 px JPEG (quality 90), made from the 600 dpi PNG.
- `outputs/Mogadishu_Buildings_Stats.csv`: buildings and footprint area per size class.
- `outputs/Mogadishu_Buildings_Insets.csv`: the three inset squares (position, count, median size, rule).
- `outputs/Mogadishu_Buildings_Key_numbers.json`: every number quoted below, as written by `make_map.py`.
- `data/mogadishu_buildings.geojson.gz`: the 536,960 footprints, EPSG:32638 (30 MB gzipped).
- `data/mogadishu_airport.geojson`: one point, the Aden Adde International record from SWALIM.
- `data/esri_world_imagery_*.jpg` (twelve images, 8.1 MB) and `data/esri_imagery_log.json`: the basemap imagery, how it was fetched, and its checksums.
- `data/esri_imagery_dates_under_footprints.csv` and `data/esri_imagery_dates_summary.json`: which imagery dates lie under the footprints.
- `data/inset_squares.csv`: the three inset squares the close-up imagery was fetched for.
- Scripts: `common.py` (frame, size classes, loader, inset rules), `find_insets.py`, `fetch_esri_imagery.py`, `imagery_dates.py`, `make_map.py`, `package_outputs.py`, `write_metadata.py`.
- `requirements.txt`, `SOURCE_METADATA.json` (sources, commands, frame, counts, checks, checksums of every file).
- Posting copies: `../day3_linkedin maps/` holds the 300 and 600 dpi PNGs, `../day3_facebook maps/` the JPEG. The Hargeisa files in those folders were not touched (checksums compared before and after).

## What the map shows

Every building footprint in the supplied Google Open Buildings layer for Mogadishu, coloured by footprint area in six classes. Three insets zoom into 1 km squares, where individual footprints can be seen. The white dot is Aden Adde International airport.

The map uses the same 32.5 km wide frame as the Day 4 Mogadishu map (easting 523,000 to 555,500, map window centred on N 227,850), so the two line up. All 536,960 footprints fall inside it.

| Size class | Buildings | Share | Footprint km2 | Share of area |
| --- | --- | --- | --- | --- |
| Under 25 m2 | 204,712 | 38.1% | 2.82 | 7.1% |
| 25-50 m2 | 85,010 | 15.8% | 3.00 | 7.6% |
| 50-100 m2 | 103,226 | 19.2% | 7.54 | 19.1% |
| 100-200 m2 | 108,317 | 20.2% | 15.74 | 39.8% |
| 200-500 m2 | 33,600 | 6.3% | 8.71 | 22.0% |
| 500 m2 and over | 2,095 | 0.4% | 1.76 | 4.4% |
| **All footprints** | **536,960** | **100%** | **39.56** | **100%** |

The median footprint is 40.9 m2, and 54.0% of footprints are under 50 m2. Footprints of 500 m2 and over are 0.4% of buildings but 4.4% of footprint area. The densest 1 km square holds 9,008 footprints, 1.7% of all.

### The three insets

| Inset | Square origin (UTM 38N) | Footprints | Median m2 | 200 m2 and over | 500 m2 and over |
| --- | --- | --- | --- | --- | --- |
| Densest | 531,500 E / 225,750 N | 9,008 | 28.6 | 2.7% | 0.2% |
| North | 540,250 E / 232,500 N | 3,960 | 54.6 | 6.5% | 0.1% |
| East | 545,250 E / 229,500 N | 4,294 | 31.1 | 1.4% | 0.0% |

- **How the squares were chosen.** Each is the densest 1 km square on a 250 m grid, counting footprints by bounding-box centre. Densest has no restriction. North is the densest square wholly north of N 232,000, East the densest wholly east of E 544,000. The names describe the rule, not the neighbourhood: "North" is the densest square in the northern part of the frame, not a portrait of the north of the city.
- **Why these rules and not Hargeisa's centre / west / east.** The city runs south-west to north-east along the coast, and the lower-left page corner is occupied by its south-west end, so insets can only sit in the upper-left, upper-right and lower-right corners (the last is over the sea). A west square (densest wholly west of E 530,000: 7,906 footprints at 526,500 E / 227,500 N) was found in a scratch analysis and not drawn; it is about 5 km from the Densest square and would have shown similar tissue.
- **Layout.** Densest upper left (4.7 km from its square), North upper right, East lower right. The insets cover 3,323 footprints (0.62%) of the main map, mostly the sparse north-eastern edge and part of the north-western fringe. The map's last note line says so.
- **Reading the squares.** The Densest and East squares are mostly small footprints (median 29 and 31 m2); North has larger ones. This describes the three squares only, not the districts they sit in.

## Data source and reuse

Building footprints: Google Open Buildings (Google Research), from a local shapefile supplied by the project owner. The shapefile carries no version, date or licence. Its fields (`full_plus_code`, `area_in_meters`, `confidence`) and its 0.65 confidence floor (observed 0.65 to 0.979) match Google Open Buildings. Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. `data/mogadishu_buildings.geojson.gz` is a modified copy, identical to the one in the Day 4 Mogadishu package: reprojected to UTM 38N and rounded to 0.1 m, with no footprint added, removed or edited.

Airport location: SWALIM (FAO Somalia Water and Land Information Management), *Somalia Airfields and Airports: Verified Runway Locations and Aviation Codes, 2026* (record 7, Aden Adde International, ICAO HCMM, 3,100 m paved runway). The licence was not part of the supplied files, so check the SWALIM page before republishing the record. SWALIM states that the layer must not be used for aviation navigation, flight planning, aerodrome certification, operational dispatch or safety-critical decisions. The map is cartographic only and says so.

Basemap: Esri World Imagery. Attribution text from the service, printed on the map: "Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community". Retrieved on 5 November 2026 with `fetch_esri_imagery.py` (service: <https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer>). The imagery remains subject to Esri's terms (<https://goto.arcgisonline.com/maps/World_Imagery>). I did not check whether those terms allow redistributing the saved JPEGs; they are bundled only so the map reproduces exactly. If you share this package publicly, check the terms first or remove `data/esri_world_imagery_*.jpg`; the finished PNG carries the required credit.

## Basemap imagery and its dates

The map window is nine tiles of 1200 x 1050 px (about 9.03 m per pixel); each inset is one 1600 x 1600 px image (0.625 m per pixel). The tiling is because Esri times out on one large request. The imagery is desaturated and darkened toward the page colour (main map: 85% desaturated, 34% imagery strength; insets: 80% and 55%, footprints 85% opaque), so the colours are not the real colours of the ground or roofs.

The imagery has no single date. The fetch log (`data/esri_imagery_log.json`) lists Esri's 60 cm metadata layer for the whole window, which suggests 2021 to 2024, but that layer only describes sources at the insets' scale, so do not read the window's dates from it. For the map window, `imagery_dates.py` reads the layer that matches its scale (9.6 m metadata, layer 14; layers 11 to 15 returned the same 43 polygons) and counts the footprints under each source polygon:

- 43 source polygons overlap the window, dated 29 December 2010 to 2 February 2026; 12 of them hold footprints.
- Under the footprints the sources date from 24 March 2023 to 10 January 2026. 532,902 footprints (99.2%) lie under a polygon dated January or February 2024, 2,928 (0.5%) under March 2023, and 1,192 (0.2%) under January 2026. Every footprint is under at least one polygon; overlaps are counted in each.
- The single 2010 polygon holds no footprints; it lies in the lower-right corner of the window, where the map shows open sea.
- Under the insets: Densest 15 January and 6 February 2024; North and East 6 February 2024.
- These are source-footprint metadata. Where polygons overlap, the data do not say which source Esri drew. The footprint file has no date at all, so a footprint can sit on imagery that is older or newer than the image it was detected from.

## Method

1. Reproject the footprints to WGS 84 / UTM zone 38N (EPSG:32638) with `ogr2ogr` (done once for the Day 4 package; commands in `SOURCE_METADATA.json`).
2. Classify each footprint by the source field `area_in_meters` (lower bound inclusive): under 25, 25-50, 50-100, 100-200, 200-500, 500 and over.
3. Count a footprint as in view if the centre of its bounding box lies inside the map window between the title and legend bands. All 536,960 are.
4. Find each inset square: slide a 1 km square over a 250 m grid of footprint centres and take the densest that satisfies the square's rule.
5. Draw small classes first and large ones on top. The 151 courtyard rings (in 150 footprints) are true holes, so the imagery shows through.

## Checks

Done, and how:

- The class counts and the total area in the table equal an independent query of the source shapefile (`ogrinfo` with the SQLite dialect on `area_in_me`): 204,712 / 85,010 / 103,226 / 108,317 / 33,600 / 2,095 and 39.561 km2.
- GEOS validity of the source shapefile: 536,960 of 536,960 valid, 0 invalid.
- The footprint file matches the checksum recorded by the Day 4 package, and the shapefile checksums match too.
- The source area field agrees with the geometry (median ratio of UTM area to field area 0.9948). Classes use the source field.
- `make_map.py` stops if the footprint count, CRS, ring closure, areas, class totals, inset squares, imagery coverage or airport position are off (list in `SOURCE_METADATA.json`).
- Two consecutive runs of `make_map.py` gave a byte-identical PNG, and a later run of the final script reproduced both PNGs that were already copied to the posting folders.
- Looked at in full and in close-up crops of the legend, the dense core with the airport, and an inset.

Not checked: overlaps between different footprints; the footprints' own date; the Open Buildings licence for this file; whether Esri allows the saved JPEGs to be redistributed.

## Interpretation limits

- Footprints are machine-detected from satellite imagery. This is not a cadastre or a building register. Small footprints may be sheds, walls or detection errors, and dense areas can have buildings merged or split.
- Size is the area of the detected footprint. It says nothing about use, height, floors or floor area, so large footprints cannot be identified as markets, warehouses or anything else.
- The map uses no administrative boundary. "Mogadishu" is the area the supplied footprint file covers (about 45.215 to 45.490 E, 1.976 to 2.146 N); the map says nothing about where the city ends administratively, and the footprints are not assigned to districts.
- Empty patches inside the city are not necessarily unbuilt land. They may be open ground, watercourses or missed detections; the data cannot tell which.
- 22 plus codes occur twice, and in 14 of those pairs the two outlines are identical; all were kept and drawn. Self-intersection was checked (none), overlaps between different footprints were not.
- At city scale each footprint is drawn with a thin outline in its own colour, which makes the smallest ones look slightly larger than they are. In the insets a thin background-coloured outline separates buildings and slightly thins them.
- The densest squares are the densest on a 250 m grid, not the densest possible 1 km squares.
- The insets cover 3,323 footprints on the main map (0.62%); they are all counted in the figures above.

### Compared with Hargeisa

The Hargeisa Day 3 map has a median footprint of 49.9 m2, 50.1% of footprints under 50 m2 and a densest 1 km square of 4,942; Mogadishu has 40.9 m2, 54.0% and 9,008. These are two different cities from the same kind of layer, and imagery vintage and detection quality may differ between the two, so read this as a description of the two maps, not a ranking or a statement about housing.

## Reproduce locally

Use Python 3.10 or later. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 make_map.py                  # 300 dpi PNG and the tables; no downloads
MAP_DPI=600 python3 make_map.py      # 600 dpi PNG (run the 300 dpi one last if you want the key-numbers file to describe it)
```

`make_map.py` reads only files in `data/` and writes to `outputs/`. DejaVu Sans is the specified font. Reading JPEGs uses Pillow, which is installed with matplotlib.

To rebuild the data from scratch: `find_insets.py` writes `data/inset_squares.csv`; `fetch_esri_imagery.py` is the only script that downloads imagery, and `imagery_dates.py` also queries Esri's metadata (both use the network). Running them again fetches whatever Esri serves today, which may differ from the saved files; keep the saved files if you need the identical map. `package_outputs.py` makes the Facebook JPEG and copies the posting files without overwriting; `write_metadata.py` regenerates `SOURCE_METADATA.json`. Order: `find_insets.py`, `fetch_esri_imagery.py`, `imagery_dates.py`, `make_map.py` (both resolutions), `package_outputs.py`, `write_metadata.py`.

## Open in QGIS

Run `gunzip -k data/mogadishu_buildings.geojson.gz`, then drag the `.geojson` in; the CRS is EPSG:32638. To restyle by size, categorise or graduate on `area_in_me`.
