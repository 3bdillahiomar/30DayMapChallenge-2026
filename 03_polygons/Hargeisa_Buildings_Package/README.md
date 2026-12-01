# Hargeisa: building footprints

Day 3: Polygons | #30DayMapChallenge 2026

## Contents

- `outputs/Hargeisa_Buildings_Day03_Polygons_v1.png`: full-resolution map, 3600 x 4200 pixels.
- `outputs/Hargeisa_Buildings_Stats.csv`: buildings and footprint area per size class.
- `data/hargeisa_buildings.geojson.gz`: the 190,035 footprints used, in EPSG:32638 (10 MB gzipped).
- `data/hargeisa_airport.geojson`: one point, the Egal International runway record from SWALIM.
- `make_map.py`: reproduces the v1 map and the table from the two files above.
- `outputs/Hargeisa_Buildings_Day03_Polygons_v2.png`, `make_map_v2.py` and `outputs/Hargeisa_Buildings_Insets_v2.csv`: version 2, with three insets (see Version 2).
- `outputs/Hargeisa_Buildings_Day03_Polygons_v3.png` and `make_map_v3.py`: version 3, version 2 on an Esri satellite basemap (see Version 3).
- `outputs/Hargeisa_Buildings_Day03_Polygons_v4.png` and `make_map_v4.py`: version 4, version 3 with a neutral charcoal page colour instead of navy (see Version 4).
- `outputs/Hargeisa_Buildings_Day03_Polygons_v4_600dpi.png`: the same v4 map at 600 dpi (7200 x 8400 px, 38 MB), for print or archive. Too large for most social posts; use the 300 dpi file for those.
- `outputs/Hargeisa_Buildings_Day03_Polygons_v4_600dpi_hires-basemap.png` (70 MB) and `outputs/Hargeisa_Buildings_Day03_Polygons_v4_hires-basemap.pdf` (80 MB, vector): v4 on a finer satellite basemap, as a 600 dpi PNG and as a vector PDF.
- `fetch_esri_imagery_hires.py`, `data/esri_world_imagery_map_hires_r*c*.jpg` (36 images, 20.8 MB) and `data/esri_imagery_log_hires.json`: the finer basemap imagery.
- `fetch_esri_imagery.py`, `data/esri_world_imagery_*.jpg` (twelve images, 7.8 MB) and `data/esri_imagery_log.json`: the basemap imagery used by v3, how it was fetched, and its checksums.
- `requirements.txt`: Python dependencies.
- `SOURCE_METADATA.json`: sources, commands, frame, counts, checks and checksums.

## What the map shows

Every building footprint in the Google Open Buildings layer for Hargeisa, coloured by footprint area in six classes. The inset zooms into the densest 1 km square, where individual footprints can be seen. The white dot is Egal International airport.

The map uses the same 27 x 31.5 km frame as Day 2 (Hargeisa roads), so the two line up. Inside the map window:

| Size class | Buildings | Share | Footprint km2 | Share of area |
| --- | --- | --- | --- | --- |
| Under 25 m2 | 57,100 | 30.1% | 0.87 | 5.3% |
| 25-50 m2 | 37,949 | 20.0% | 1.35 | 8.3% |
| 50-100 m2 | 38,232 | 20.2% | 2.62 | 16.2% |
| 100-200 m2 | 36,957 | 19.5% | 5.33 | 32.9% |
| 200-500 m2 | 18,148 | 9.6% | 4.97 | 30.7% |
| 500 m2 and over | 1,317 | 0.7% | 1.06 | 6.6% |
| **In the map window** | **189,703** | **100%** | **16.21** | **100%** |

The median footprint is 49.9 m2, and half of all footprints (50.1%) are under 50 m2. Footprints of 500 m2 and over are 0.7% of buildings but 6.6% of footprint area. The densest 1 km square holds 4,942 footprints, 2.6% of those in the window.

332 outlying footprints (0.17% of the 190,035 supplied) lie beyond the frame edge. They are not drawn and not in the table above; they are listed separately in the CSV.

## Data source and reuse

Building footprints: Google Open Buildings (Google Research), from a local shapefile supplied by the project owner. The shapefile carries no version, date or licence. Its fields (`full_plus_code`, `area_in_meters`, `confidence`) and its 0.65 confidence floor match Google Open Buildings. Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. `data/hargeisa_buildings.geojson.gz` is a modified copy: reprojected to UTM 38N and rounded to 0.1 m, with no footprint added, removed or edited.

Airport location: SWALIM (FAO Somalia Water and Land Information Management), *Somalia Airfields and Airports: Verified Runway Locations and Aviation Codes, 2026*. The licence was not part of the supplied files, so check the SWALIM page before republishing the record. SWALIM states that the layer must not be used for aviation navigation, flight planning, aerodrome certification, operational dispatch or safety-critical decisions. The map is cartographic only and says so.

Basemap (version 3 only): Esri World Imagery. Attribution text from the service: "Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community". Retrieved on 3 November 2026 with `fetch_esri_imagery.py` (service: <https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer>). The imagery remains subject to Esri's terms (<https://goto.arcgisonline.com/maps/World_Imagery>). I did not check whether those terms allow redistributing the saved JPEGs; they are bundled only so the map reproduces exactly. If you share this package publicly, check the terms first or remove `data/esri_world_imagery_*.jpg`; the finished PNG carries the required credit. Versions 1 and 2 have no basemap; the background is a flat colour.

## Method

1. Reproject the footprints to WGS 84 / UTM zone 38N (EPSG:32638) with `ogr2ogr`; the commands are in `SOURCE_METADATA.json`.
2. Classify each footprint by the source field `area_in_meters` (lower bound inclusive): under 25, 25-50, 50-100, 100-200, 200-500, 500 and over.
3. Count a footprint as in view if the centre of its bounding box lies inside the map window between the title and legend bands. Counts, shares, areas and the median are for in-view footprints.
4. Find the inset: slide a 1 km square over a 250 m grid of footprint centres and take the square with the most footprints.
5. Draw small classes first and large ones on top. The 100 interior rings (courtyards) are drawn in the background colour.

## Interpretation limits

- Footprints are machine-detected from satellite imagery. This is not a cadastre or a building register. Small footprints may be sheds, walls or detection errors, and dense areas can have buildings merged or split.
- Size is the area of the detected footprint. It says nothing about use, height, floors or floor area, so the large footprints cannot be identified as markets, warehouses or anything else.
- The imagery date is not in the supplied file, so the map does not show when buildings were built or how current the layer is.
- Empty patches inside the city are not necessarily unbuilt land. They may be open ground, watercourses or missed detections; the data cannot tell which.
- The source area field agrees with the geometry (median ratio of UTM area to field area 0.9954). Classes use the source field.
- At city scale each footprint is drawn with a thin outline in its own colour, which makes the smallest ones look slightly larger than they are. In the inset a thin background-coloured outline separates buildings and slightly thins them.
- The densest square is the densest on a 250 m grid, not the densest possible 1 km square.
- 11 plus codes occur twice and two footprints appear to be exact duplicates; all were kept. Self-intersections and overlaps between footprints were not checked.
- "Hargeisa" is the title; the layer's own urban polygon uses the spelling "Hargeysa".
- Version 3 only: the basemap imagery does not have one date. Under the map window Esri's metadata lists 34 imagery polygons with source dates from 30 May 2021 to 19 April 2024 (the most frequent, 26 polygons, is 6 April 2022). Under the three insets the dates are 1 September 2023 (centre and west) and 28 May and 1 September 2023 (east). The footprint file has no date at all, so a footprint can sit on imagery that is older or newer than the image it was detected from, and new or demolished buildings may not line up.
- Version 3 only: the imagery is desaturated and darkened, so its colours are not the real colours of the ground or roofs.

## Reproduce locally

Use Python 3.10 or later. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 make_map.py
```

`make_map.py` (v1) reads only the two data files in `data/`, writes the PNG and CSV to `outputs/`, and does not download anything. DejaVu Sans is the specified font. Two consecutive runs gave a byte-identical PNG.

For version 2 run `python3 make_map_v2.py`. For version 3 run `python3 make_map_v3.py`; it also reads the saved Esri images in `data/` and does not download anything. `fetch_esri_imagery.py` is the only script that uses the network. Running it again fetches whatever imagery Esri serves today, which may differ from the saved files, and it needs `outputs/Hargeisa_Buildings_Insets_v2.csv` to find the inset squares. Reading JPEGs uses Pillow, which is installed with matplotlib.

## Open in QGIS

Run `gunzip -k data/hargeisa_buildings.geojson.gz`, then drag the `.geojson` in; the CRS is EPSG:32638. To restyle by size, categorise or graduate on `area_in_me`.

## Version 1

`outputs/Hargeisa_Buildings_Day03_Polygons_v1.png`, built by `make_map.py`. One inset, on the densest 1 km square.

## Version 2

`outputs/Hargeisa_Buildings_Day03_Polygons_v2.png`, built by `make_map_v2.py`. It is v1 with two more insets, so there are three: centre, west and east. The data, frame, size classes, legend and the central inset are unchanged. `make_map.py`, the v1 PNG and the stats CSV are untouched and still match the checksums in `SOURCE_METADATA.json`. The script reads the v1 stats table and stops if the class counts differ from it. `outputs/Hargeisa_Buildings_Insets_v2.csv` lists the three squares.

| Inset | Square origin (UTM 38N) | Footprints | Median m2 | 200 m2 and over | 500 m2 and over |
| --- | --- | --- | --- | --- | --- |
| Centre | 397,250 E / 1,057,500 N | 4,942 | 66.0 | 6.6% | 0.2% |
| West | 390,750 E / 1,059,250 N | 1,278 | 42.2 | 11.5% | 1.3% |
| East | 402,250 E / 1,056,750 N | 1,579 | 49.2 | 12.7% | 1.6% |

- **How the squares were chosen.** Each is the densest 1 km square on a 250 m grid, counting footprints by bounding-box centre. The centre inset is the densest overall (the same square as v1). The west inset is the densest wholly west of E 392,000, and the east inset the densest wholly east of E 402,000. The centre square sits at the centre of the footprint distribution (median footprint centre 397,304 E / 1,057,558 N), so west and east give a cross-section along the city's long axis.
- **Other sides.** The densest squares wholly south of N 1,053,500 (1,889 footprints) and wholly north of N 1,060,500 (1,498 footprints, median 13 m2) were found in a scratch analysis and not drawn. The south square lies about 1.5 km from the airport, which would have crowded the layout. Swapping either in means changing the masks in the `SQUARES` loop of `make_map_v2.py`, which currently select by easting only.
- **Layout.** Each inset sits in the page corner nearest its square: centre lower left, west upper left, east upper right. Insets are now 2.9 in squares (v1: 3.5 in). The north arrow moved to the top to clear the upper insets.
- **Reading the squares.** The west and east squares have a higher share of larger footprints (200 m2 and over) than the centre, and lower density. This describes the three squares only; it does not show that the west or east of the city differ in general.
- Two consecutive runs of `make_map_v2.py` gave a byte-identical PNG.

## Version 3

`outputs/Hargeisa_Buildings_Day03_Polygons_v3.png`, built by `make_map_v3.py`. It is v2 on an Esri World Imagery basemap, under the main map and under each of the three insets. The footprints, frame, size classes, insets and legend are unchanged. The v1 and v2 scripts and outputs are untouched and still match the checksums in `SOURCE_METADATA.json`. The script stops if the class counts differ from the v1 table or the insets differ from the v2 table.

- **Basemap tone.** The imagery is mostly desaturated and darkened toward the page colour (main map: 85% desaturated, 34% imagery strength; insets: 80% and 55%, with footprints 85% opaque), so the size colours stay readable. A stronger main-map setting (42%) was tried first and rejected because the smallest teal footprints blended into the land.
- **Imagery.** The map window is nine tiles of 1200 x 1050 px (7.5 m per pixel); each inset is one 1600 x 1600 px image (0.625 m per pixel). The tiling is because Esri timed out on a single 3600 x 3150 px request. The JPEGs carry no georeferencing; their EPSG:32638 bounding boxes are in `data/esri_imagery_log.json`.
- **Courtyards.** The 100 courtyard rings (in 99 footprints) are now true holes, so the imagery shows through them. In v1 and v2 they were painted in the page colour, which would have shown as navy patches on imagery.
- **Layout.** The notes band has three lines instead of two, to carry the Esri credit, and the legend rows sit slightly higher.
- Two consecutive runs of `make_map_v3.py` gave a byte-identical PNG.

## Version 4

`outputs/Hargeisa_Buildings_Day03_Polygons_v4.png`, built by `make_map_v4.py`. It is v3 with a neutral charcoal page colour in place of the dark navy. The data, footprint colours, frame, insets and wording are unchanged. The v1, v2 and v3 scripts and outputs are untouched and still match the checksums in `SOURCE_METADATA.json`.

- **Why.** Saturated blue reads as water on a land map, and the navy tinted the satellite imagery blue. A neutral grey is the convention of standard dark basemaps and leaves the size classes as the only colour on the page.
- **What changed.**

| Part | v3 (navy) | v4 (neutral) |
| --- | --- | --- |
| Map background, and the colour the imagery is toned toward | `#0B2436` | `#242424` |
| Title and legend bands | `#06141E` | `#141414` |
| Thin rules | `#2A4557` | `#3F3F3F` |
| Title text | `#F2F5EF` | `#F2F2F2` |
| Secondary text | `#8FA8B8` | `#A0A0A0` |
| Teal accent line | `#7DD8C8` | `#7DD8C8` (unchanged) |

- **Imagery.** The toning settings are unchanged. Because the target colour is now grey, the imagery loses its blue cast.
- **Other palettes.** A cool charcoal (`cool`, `#262A2E`) and a warm charcoal (`warm`, `#2B2927`) were compared with neutral on the same crops. Cool is nearly identical to neutral with a faint blue; warm pulls the ground toward the amber size class. Change `PALETTE` near the top of `make_map_v4.py` to switch; `navy` is also kept.
- **Check.** Running `make_map_v4.py` with `PALETTE = 'navy'` reproduces the v3 PNG byte for byte, so the palette is the only difference.
- **Legibility.** Contrast of the secondary text on the band is 7.0:1 (v3: 7.5:1), title text 16.5:1, teal accent 11.0:1, all above the 4.5:1 guideline for normal text.
- Two consecutive runs of `make_map_v4.py` gave a byte-identical PNG.
- **Export resolution.** The page is 12 x 14 in, so the default 300 dpi gives 3600 x 4200 px. Set the environment variable `MAP_DPI` to change it: `MAP_DPI=600 python3 make_map_v4.py` writes `outputs/Hargeisa_Buildings_Day03_Polygons_v4_600dpi.png` (7200 x 8400 px, tagged 600 dpi, about 30 x 36 cm at print size). Layout, type sizes and line widths are in points, so the map is identical at any resolution. With `MAP_DPI` unset the script reproduces the reviewed v4 PNG byte for byte (checked when the setting was added), and two consecutive 600 dpi runs gave a byte-identical PNG.
- **What 600 dpi adds, and what it does not.** Text, lines, scale bars and footprint edges are redrawn at the higher resolution, so they are visibly smoother. The satellite imagery is not sharper: each inset image is 0.625 m per pixel (close to native at 600 dpi), and the main-map imagery is 7.5 m per pixel, enlarged about 2x as a soft backdrop. A finer main-map basemap is available as an option (next two bullets).
- **Finer satellite basemap (optional).** `fetch_esri_imagery_hires.py` fetches the map window again as 6 x 6 tiles of 1200 x 1050 px at 3.75 m per pixel (36 JPEGs, 20.8 MB, retrieved on 3 November 2026), which matches a 600 dpi page pixel for pixel (a 7200 x 6300 px mosaic). It writes separate files (`data/esri_world_imagery_map_hires_r*c*.jpg` and `data/esri_imagery_log_hires.json`) and leaves the standard imagery untouched, so v3 and the standard v4 still reproduce. `MAP_DPI=600 MAP_BASEMAP=hires python3 make_map_v4.py` makes `outputs/Hargeisa_Buildings_Day03_Polygons_v4_600dpi_hires-basemap.png` (7200 x 8400 px, 70 MB). Compared with the standard 600 dpi file, the title and legend bands are pixel-identical and only the map window changes: runway, track and terrain detail in the backdrop is crisper. The three inset images (0.625 m per pixel) were not re-fetched. The imagery dates were only queried for the standard fetch; the finer tiles come from the same service and area, so the dates are expected to match, but this was not checked.
- **Vector PDF.** `MAP_PDF=1` also writes a one-page PDF (12 x 14 in, 80 MB), named `..._v4_hires-basemap.pdf` when used with the finer basemap. `MAP_DPI=600 MAP_BASEMAP=hires MAP_PDF=1 python3 make_map_v4.py` makes the 600 dpi PNG and the PDF together. The footprints (about 198,000 closed paths), lines, boxes and all text are vector, and the text is embedded TrueType (DejaVu Sans), so it stays sharp and selectable at any zoom. The satellite basemap and the three insets are raster images inside the PDF: the basemap is one 7200 x 6300 px image (the tiles are merged so viewers show no seams between them) and each inset is 1740 x 1740 px. No creation date is stored, so the file is reproducible. It was checked in macOS QuickLook; other viewers were not tested.
- **Cost.** The 600 dpi run with the finer basemap and the PDF needs about 5 GB of free memory and takes under 20 seconds. With the new files the package is about 280 MB.
- Both new files were rendered twice and were byte-identical. With none of the new options set, the script still reproduces the reviewed 300 dpi and 600 dpi v4 PNGs byte for byte (checked).
- **LinkedIn copy.** `../day3_linkedin maps/Hargeisa_Buildings_Day03_Polygons_v4_hires-basemap_linkedin.jpg` is a 3000 x 3500 px JPEG (3.88 MB, quality 92, full-colour chroma) downsampled from the 600 dpi finer-basemap PNG. It is a derived copy for posting, not a new map version. It was made on the assumption that LinkedIn would reject the 70 MB, 60-million-pixel 600 dpi PNG (third-party guides report limits of about 5 MB and 36 million pixels). That assumption was wrong: LinkedIn accepted the 600 dpi PNG when it was tried on 3 November 2026, so the JPEG is only a lighter fallback. LinkedIn's help page gives 100 MB and 300 pages for document (PDF) posts.

Any later change will be saved as v5 and the earlier versions left in place.
