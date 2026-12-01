# Hargeisa vs Mogadishu: building footprints at one scale

Day 3: Polygons | #30DayMapChallenge 2026 (comparison map)

The two single-city Day 3 maps side by side: `../Hargeisa_Buildings_Package/` and `../Mogadishu_Buildings_Package/`. This one puts both cities on one page at the same scale, in the same six size classes, so their size, shape and building sizes can be compared directly.

## Versions

- **v1** (`make_map.py`): the map with its numbers: footprint counts, four statistics under each densest square, per-class shares in the legend.
- **v2** (`make_map_v2.py`): v1 with every data number taken off the page. See Version 2 below.
- **v3** (`make_map_v3.py`): v2 on an Esri satellite basemap, in the look of the Hargeisa Day 3 v4 map. See Version 3 below.

## Contents

- `outputs/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v1.png`: v1, 3600 x 4200 px (6.1 MB); `_v1_600dpi.png` at 7200 x 8400 px (15.5 MB); `_v1_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, from the 600 dpi PNG).
- `outputs/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v2.png`: v2, 3600 x 4200 px (6.0 MB); `_v2_600dpi.png` (15.3 MB); `_v2_facebook.jpg` (1.1 MB), made the same way.
- `outputs/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v3.png`: v3, 3600 x 4200 px (15.9 MB); `_v3_600dpi.png` (56.3 MB); `_v3_facebook.jpg` (1.2 MB), made the same way.
- `data/esri_world_imagery_*.jpg` (26 images, 14.5 MB) and `data/esri_imagery_log.json`: the v3 basemap imagery, how it was fetched, and its checksums; `data/esri_imagery_dates_under_footprints.csv` and `data/esri_imagery_dates_summary.json`: which imagery dates lie under each city's footprints.
- `outputs/Hargeisa_vs_Mogadishu_Stats.csv`: buildings and footprint area per size class, per city.
- `outputs/Hargeisa_vs_Mogadishu_Key_numbers.json`: every number quoted below, as written by `make_map.py` (v1). v2 draws none of them and does not rewrite the file; the data are the same.
- `data/`: the footprints and airport points of both cities, copies of the files in the two single-city packages (checksums verified; EPSG:32638).
- `make_map.py` (v1), `make_map_v2.py`, `make_map_v3.py`; `common.py` (frame, classes, loader, shared by the v3 and imagery scripts), `fetch_esri_imagery.py`, `imagery_dates.py`, `package_outputs.py`, `write_metadata.py`; `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day3_linkedin maps/` holds the 300 and 600 dpi PNGs of each version, `../day3_facebook maps/` the JPEGs. The files already in the Day 3 folders and packages were not touched when each version was added (checksums compared before and after: 24 files before v1, 30 before v2, 36 before v3).

## Version 2

`outputs/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v2.png`, built by `make_map_v2.py`. It is v1 without any data number on the page.

- **Removed:** the footprint counts in the subtitle and under each city name; the four statistics under each densest square; the per-class percentages in the legend; the building count on each inset label; the number of Hargeisa footprints beyond its panel (the note now says "a few hundred").
- **Kept:** the scale labels (5 km, 200 m, 1 km x 1 km), the size-class thresholds in the legend (Under 25 m2 and so on), the projection name (UTM zone 38N, EPSG:32638) and "DAY 03". A map without them could not be read. Say if you want any of them off too.
- **Layout change:** with the statistics gone, each city's name moved down to sit just above its square (v1 had it at the top of the panel), so name, label and square read as one unit. The densest square is level with the bottom of its map panel.
- **Unchanged:** data, frame, scale, colours, panel contents and the squares. The figures in the tables below, in the CSV and in the JSON are still correct; they are just not printed on this version. The 343 Hargeisa footprints beyond the panel are still not drawn and still counted in the figures.
- Two consecutive runs of `make_map_v2.py` gave a byte-identical PNG. v1's script, PNGs and tables are untouched.

## Version 3

`outputs/Hargeisa_vs_Mogadishu_Buildings_Day03_Polygons_v3.png`, built by `make_map_v3.py`. It is v2 on a satellite basemap, in the look of the Hargeisa Day 3 v4 map.

- **Basemap.** Esri World Imagery under both map panels and under both densest squares, desaturated and darkened toward the page colour so the size colours stay readable (panels: 85% desaturated, 34% imagery strength; squares: 80% and 55%, footprints 85% opaque; the same settings as Hargeisa v4). Courtyards in the squares are true holes, so the imagery shows through them.
- **Imagery.** Each panel is 12 tiles of 1200 x 1005 px (about 6.77 m per pixel, a 4800 x 3015 px mosaic, enough for the 600 dpi page), fetched on 5 November 2026 by `fetch_esri_imagery.py`. The two 1 km squares use the 0.625 m per pixel images already fetched for the single-city maps (copied after checking their checksums and bounding boxes against those packages' logs).
- **Credit and dates.** The notes now carry the Esri credit text and the imagery dates under each city's footprints (below). They have four lines instead of three.
- **Footprint outline.** On imagery the panels' footprint outline is 0.2 pt (v1 and v2: 0.25 pt on the flat page), so the footprints do not swamp the imagery.
- **Unchanged:** data, frame, scale, colours, the squares and everything that v2 took off the page. `make_map_v3.py` stops if its panels differ from those v1 recorded. The legend sits slightly higher to make room for the fourth note line.
- **The panels now carry imagery of different dates**, which v1 and v2 deliberately avoided (see below).
- Two consecutive runs of `make_map_v3.py` gave a byte-identical PNG. The v1 and v2 scripts and files are untouched.

### Imagery dates

The imagery has no single date, and the footprint files have none at all. `imagery_dates.py` reads Esri's metadata layers for the panels' scale (layers 13 and 14, which list the same polygons in both cities) and counts the drawn footprints under each source polygon:

| | Hargeisa | Mogadishu |
| --- | --- | --- |
| Source polygons over the panel | 33 (6 hold footprints) | 39 (12 hold footprints) |
| Dates under the footprints | 12 February 2022 to 19 April 2024 | 24 March 2023 to 10 January 2026 |
| Footprints under 2022 sources | 1,933 (1.0%) | |
| Footprints under 2023 sources | 186,676 (98.4%) | 2,928 (0.5%) |
| Footprints under 2024 sources | 1,083 (0.6%) | 532,902 (99.2%) |
| Footprints under 2026 sources | | 1,192 (0.2%) |

The map prints "Hargeisa 2022 to 2024, Mogadishu 2023 to 2026". Almost all Hargeisa footprints lie under 2023 imagery and almost all Mogadishu footprints under early 2024 imagery, so the two panels are about a year apart for practical purposes. The Hargeisa range differs from the 2021 to 2024 printed on the Hargeisa v4 map because that map took it from the 60 cm layer over its whole window; this one measures it under the footprints. These are source-footprint metadata: where polygons overlap, the data do not say which source Esri drew. Under the two squares the dates are 1 September 2023 (Hargeisa) and 15 January and 6 February 2024 (Mogadishu), per the single-city packages. A footprint can sit on imagery older or newer than the image it was detected from, and new or demolished buildings may not line up. The imagery is desaturated and darkened, so its colours are not the real colours of the ground or roofs.

## What the map shows (v1; v2 and v3 are the same without the numbers)

- **One scale.** 1 inch of page = 4 km for both cities, so the two 5 km bars are the same length. Each panel is 32.5 x 20.4 km. Both cities are north up.
- **Footprints only (v1 and v2).** No satellite basemap, on a flat charcoal page, so neither panel carries imagery the other does not. v3 adds the basemap (see Version 3).
- **Densest square.** Next to each city, the densest 1 km x 1 km square (boxed on the map) at a common scale, 1 km = 3.08 in. They are the same two squares as on the single-city maps.
- **Same numbers.** Four numbers under each square, computed the same way for both cities.

| | Hargeisa | Mogadishu | Mogadishu / Hargeisa |
| --- | --- | --- | --- |
| Building footprints | 190,035 | 536,960 | 2.83 |
| Footprint area | 16.2 km2 | 39.6 km2 | 2.44 |
| Median footprint | 49.8 m2 | 40.9 m2 | |
| Under 50 m2 | 50.2% | 54.0% | |
| 500 m2 and over (of buildings) | 0.7% | 0.4% | |
| 500 m2 and over (of footprint area) | 6.6% | 4.4% | |
| Densest 1 km square | 4,942 | 9,008 | 1.82 |

Per size class (share of each city's footprints):

| Size class | Hargeisa | Mogadishu |
| --- | --- | --- |
| Under 25 m2 | 30.2% | 38.1% |
| 25-50 m2 | 20.0% | 15.8% |
| 50-100 m2 | 20.1% | 19.2% |
| 100-200 m2 | 19.5% | 20.2% |
| 200-500 m2 | 9.6% | 6.3% |
| 500 m2 and over | 0.7% | 0.4% |

## Frame and figures

- Panel centres (UTM 38N): Hargeisa 396,000 E / 1,055,750 N, Mogadishu 539,200 E / 227,850 N. The Hargeisa centre was chosen to keep the most footprints inside the panel.
- All 536,960 Mogadishu footprints are inside its panel. 343 of Hargeisa's 190,035 (0.18%) lie beyond the panel's southern or northern edge; they are not drawn but are counted in every figure. The map says so.
- All figures use all footprints supplied for each city, not only those in a panel. For Hargeisa this differs slightly from its own package, which reports the 189,703 in its map window: that package shows a median of 49.9 m2 and 50.1% under 50 m2 where this map shows 49.8 m2 and 50.2%. Mogadishu's figures are identical in both packages.
- The two cities are both in UTM zone 38N, so one projection serves both. The UTM scale factor differs between them by about 0.01%, which does not matter at this scale.
- Footprints are drawn with a 0.25 pt outline in their own colour. At 4 km per inch a typical footprint is a fraction of a pixel, so the outline makes the smallest ones visible and the dense cores read as solid. The outline slightly inflates every footprint, in both cities equally.

## Data source and reuse

Same sources as the two single-city packages; see their README and `SOURCE_METADATA.json` for provenance, commands and licence notes. In short: Google Open Buildings footprints from local shapefiles supplied by the project owner (no version, date or licence in the files; Google publishes the dataset under CC BY 4.0 and ODbL 1.0, so check before republishing), and airport points from SWALIM (FAO), whose licence was not in the files and whose layer must not be used for aviation navigation or safety-critical decisions. The map is cartographic only.

Basemap (v3 only): Esri World Imagery. Attribution text from the service, printed on the map: "Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community". The 24 panel tiles were retrieved on 5 November 2026 with `fetch_esri_imagery.py` (service: <https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer>); the two 1 km square images were retrieved on 3 November (Hargeisa) and 5 November (Mogadishu) for the single-city packages and copied. The imagery remains subject to Esri's terms (<https://goto.arcgisonline.com/maps/World_Imagery>). I did not check whether those terms allow redistributing the saved JPEGs; they are bundled only so the map reproduces exactly. If you share this package publicly, check the terms first or remove `data/esri_world_imagery_*.jpg`; the finished PNG carries the required credit. v1 and v2 use no Esri imagery.

## Interpretation limits

- Footprints are machine-detected from satellite imagery, not a cadastre. Small footprints may be sheds, walls or detection errors, and dense areas can have buildings merged or split.
- The two footprint files come from different imagery, and their dates are not recorded (the basemap's dates, in v3, are not the footprints' dates). A difference in median footprint size, or in the share of very small footprints, could come from how the buildings were detected as well as from the buildings themselves. Read the table as a description of these two layers, not a ranking of the cities, and not as a statement about housing quality, formality or crowding.
- Size is footprint area. It says nothing about use, height, floors or floor area.
- Footprint area is not built-up area or land use: it is the ground area of the detected roofs.
- The map uses no administrative boundary. "Hargeisa" and "Mogadishu" are the areas the two footprint files cover; the footprints are not assigned to districts, and the map says nothing about where either city ends administratively.
- The densest squares are the densest on a 250 m grid, not the densest possible 1 km squares. They describe two squares, not the neighbourhoods around them.
- The panels show the cities as the footprint files cover them: a patch with no footprints may be open ground, water or missed detections.
- Overlaps and duplicate footprints (see the Mogadishu README for its 14 identical pairs) were not removed from either city.

## Checks

Done: footprint counts, CRS, closed rings, positive areas and the area-field-versus-geometry ratio for both cities; total footprint area equals each package's own (16.217 and 39.561 km2); each densest square equals the one on its single-city map; panel counts as above (the script stops if any of this is off). Two consecutive runs of each script gave a byte-identical PNG. Looked at in full and in close-up crops of both city cores, a right column, the notes, and (v3) the open-sea part of the Mogadishu panel, brightened to look for tile seams: no seam lines up with the tile grid; the faint tonal bands over the sea sit elsewhere, look like Esri's own source mosaic, and are not visible at normal brightness. The rest of the panels were looked at only at normal brightness. v3 also checks that the imagery tiles cover each panel exactly and that the inset images match their squares.

Not done: a check of how complete each city's detections are; the footprints' dates; the Open Buildings licence for these files.

## Reproduce locally

Use Python 3.10 or later. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 make_map.py                  # v1: 300 dpi PNG and the tables; no downloads
MAP_DPI=600 python3 make_map.py      # v1 at 600 dpi (run the 300 dpi one last if you want the key-numbers file to describe it)
python3 make_map_v2.py               # v2: the same map without numbers (300 dpi); MAP_DPI=600 for the large one
python3 make_map_v3.py               # v3: v2 on the Esri basemap (300 dpi); MAP_DPI=600 for the large one
python3 package_outputs.py v3        # Facebook JPEG and posting copies for a version (v1, v2 or v3); never overwrites
python3 write_metadata.py            # regenerates SOURCE_METADATA.json
```

The three map scripts read the files in `data/` and write to `outputs/`; nothing is downloaded. v3 also reads `outputs/Hargeisa_vs_Mogadishu_Key_numbers.json` (written by v1) to check that its panels equal v1's, so run v1 first on a fresh copy. DejaVu Sans is the specified font. Pillow, installed with matplotlib, reads the JPEGs in v3.

To rebuild the v3 imagery from scratch: `fetch_esri_imagery.py` (downloads the 24 panel tiles; copies the two square images from the single-city packages, so those packages must sit beside this one) and `imagery_dates.py` (queries Esri's metadata), both of which use the network. Running them again fetches whatever Esri serves today, which may differ from the saved files; keep the saved files if you need the identical map.

## Open in QGIS

Run `gunzip -k data/hargeisa_buildings.geojson.gz data/mogadishu_buildings.geojson.gz`, then drag the `.geojson` files in; the CRS is EPSG:32638. Both can sit in one project at the same scale. To restyle by size, categorise or graduate on `area_in_me`.
