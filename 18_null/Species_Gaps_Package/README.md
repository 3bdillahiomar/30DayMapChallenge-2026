# Where no species has been recorded

Day 18: NULL | #30DayMapChallenge 2026 | Version 1 (a third Day 18 candidate)

The theme is "NULL" and its description on the challenge page is blank. This is the third Day 18 candidate; the other two (`../Sea_Floor_Measured_Package/`, the Horn of Africa sea floor, and `../World_Null_Package/`, the world sea floor) are not replaced. It follows the layout of the first one (title band, legend, scale bar and north arrow, source band, no charts), which the user asked for, and uses other data: the user asked for another idea, and chose this one from four.

## What this is

East Africa, as the eleven Natural Earth units that the Day 12 and Day 24 maps used, in squares of 0.087890625 degree on each side (9.8 km at the equator). A square is inked if GBIF, the Global Biodiversity Information Facility, holds at least one occurrence record with a coordinate in it (five classes: 1 record, 2 to 9, 10 to 99, 100 to 999, 1,000 or more) and is left blank if it holds none: that blank is the null. The neighbouring land is drawn tan and the sea and lakes pale; they are not counted. No country or area is named and none is tinted apart (as on the Day 24 map); Natural Earth's boundary lines are drawn as it classes them.

**Of 45,055 land squares counted (4.27 million km2), 20,732 have no record: 46.0 per cent of the squares and 46.0 per cent of the area (1.96 million km2).** The largest blank patch (squares joined by their sides) is 674,306 km2, 34 per cent of all the blank area; 1,605 blank patches exist, and the 17 that are over 10,000 km2 hold 73 per cent of the blank area. The other end: 1,377 squares (3.1 per cent) hold 86 per cent of the 11,863,073 records in the counted squares.

| Records in the square | Squares | Per cent of squares | Area, thousand km2 | Records |
|---|---|---|---|---|
| none | 20,732 | 46.0 | 1,961 | 0 |
| 1 | 4,339 | 9.6 | 410 | 4,339 |
| 2 to 9 | 7,275 | 16.1 | 689 | 30,826 |
| 10 to 99 | 7,326 | 16.3 | 695 | 264,855 |
| 100 to 999 | 4,006 | 8.9 | 381 | 1,310,707 |
| 1,000 or more | 1,377 | 3.1 | 131 | 10,252,346 |

By unit (here and in `outputs/Species_Gaps_By_Unit.csv` only: the image and the post name no unit, and a unit is not a finding about a country):

| Unit | Squares | Blank | Blank, per cent | Records | Records per 1,000 km2 |
|---|---|---|---|---|---|
| Eritrea | 1,336 | 721 | 54.0 | 13,987 | 114 |
| Djibouti | 234 | 83 | 35.5 | 17,426 | 796 |
| Ethiopia | 11,927 | 5,999 | 50.3 | 956,792 | 850 |
| Somaliland | 1,792 | 1,079 | 60.2 | 19,578 | 116 |
| Somalia | 4,988 | 3,421 | 68.6 | 23,641 | 50 |
| South Sudan | 6,643 | 5,091 | 76.6 | 31,547 | 50 |
| Kenya | 6,036 | 1,647 | 27.3 | 5,382,845 | 9,344 |
| Uganda | 2,172 | 143 | 6.6 | 2,199,024 | 10,607 |
| Rwanda | 257 | 1 | 0.4 | 446,098 | 18,185 |
| Burundi | 263 | 2 | 0.8 | 88,759 | 3,540 |
| Tanzania | 9,407 | 2,545 | 27.1 | 2,683,376 | 3,009 |

Where the records come from (the search API, for the whole frame, 14,228,257 records): 87.3 per cent are of Animalia and 8.7 per cent of Plantae (0.9 per cent state no kingdom); by basis of record 76 per cent are human observations and 14 per cent preserved specimens. 2,358,752 of the 14,221,825 records of the frame lie in squares that are not counted (sea, lakes, neighbouring land).

## Sources used

- GBIF.org occurrence density tiles, `https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}.mvt?srs=EPSG:4326&bin=square&squareSize=64`, zoom 5, tiles x 36 to 41 and y 12 to 18 (42 tiles, 1.7 MB), fetched from 2026-11-19T16:50:49Z; and the search API's counts for the frame (`api.gbif.org/v1/occurrence/search`, used for the check and the numbers above). No login. The requests carry the generic User-Agent personal-map-script/1.0. GBIF's terms and citation pages returned HTTP 403 to the fetch tool and were not read; the map shows counts per square only (no record, name or coordinate of a record), and cites GBIF.org with the date.
- Natural Earth 1:10m admin_0 countries, boundary lines (land) and lakes, public domain, copies of the files of Day 12 and Day 24 (SHA-256 asserted): "Made with Natural Earth."
- No other data are used.

## Method

- `fetch_gbif_tiles.py` downloads the 42 tiles and the search counts. A tile is a Mapbox vector tile; every feature is one square bin with the number of records in it.
- `mvt_reader.py` reads the tiles (protobuf, no library). **The counts are zigzag-encoded signed integers** (vector tile value type sint64), so the raw number in the file is twice the count. The first version of the reader did not decode them and `prepare_cells.py` halved the raw numbers, believing that the service counts every record twice; the numbers were right and the reason was wrong. The search API (exactly the halved count) and GDAL's MVT reader (the plain count) showed it; the reader now decodes the value type and `validate_cells.py` checks the counts against both.
- `prepare_cells.py` puts every square of the frame on one grid (column c has its west edge at 180 W + c x 0.087890625 degree, row r its north edge at 90 N - r x 0.087890625 degree), takes the records from the tiles (a square in no tile has none), puts the centre of every square in the Natural Earth units and lakes (point in polygon), and counts: a square is counted if its centre is in one of the eleven units and not in a lake. Areas are on a sphere of 6,371 km, R^2 x d(lon) x (sin(lat2) - sin(lat1)) for each square.
- `make_map.py` draws the neighbouring land, the units in paper colour (blank), the squares with a record clipped to the units, the lakes over them, then the coast and the boundary lines. The legend lies over the sea, the scale bar and north arrow over land; the script asserts it.

## Contents

- `fetch_gbif_tiles.py` (network), `mvt_reader.py`, `prepare_cells.py`, `validate_cells.py` (network and GDAL), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day18_Species_Gaps_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Species_Gaps_Day18_Null_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Species_Gaps_By_Class.csv`, `Species_Gaps_By_Unit.csv`, `Species_Gaps_Key_numbers.json`.
- `data/cells.csv` (every counted square: column, row, centre, unit, records, class; counts only, nothing identifies a record), `data/units.csv`, `data/grid.npz`, `data/geometry.npz`, `data/gaps_log.json`, `data/validation_log.json`; `downloads/` (the tiles and Natural Earth files).
- Posting copies: `../species_gaps_linkedin maps/` (600 dpi PNG and the post text) and `../species_gaps_facebook maps/` (JPEG).

## Interpretation limits

- "No record" means no occurrence record with a coordinate in GBIF that GBIF has not flagged as having a geospatial issue, in the snapshot behind its density tiles. It does not mean no species, and not that nobody has looked: surveys, herbaria and national databases that were never shared with GBIF are not in it.
- Recording follows access (roads, towns, parks, lakes, where observers can go): the map is partly a map of that. Most records are animals (87 per cent) and few are plants (9 per cent).
- A count is records, not species: a square with 1,000 records may hold a few species, and one observation can be published twice.
- Some positions are blurred on purpose (threatened taxa) or state a large uncertainty, so a record may sit in a neighbouring square; the density tiles take the coordinate as it is.
- The density tile service takes no filter for geospatial issues (the parameter changes nothing), yet its counts equal the search API's counts for records without such an issue: 0.05 per cent apart for the frame, and none of 150 blank squares holds such a record in the live search (8 of them hold 15 records when no filter is used: records GBIF flags or absences).
- A square is counted if its centre is in a unit and not in a lake: a coastal square whose centre is at sea is not counted even if part of it is land; islands in lakes are counted as land but are hidden under the lake colour in the picture.
- Equirectangular projection, true scale at 3 N; a square is 9.8 km at the equator and 9.2 km east to west at 18.8 N.
- GBIF counts change every day; the numbers are those of 2026-11-19T16:50:49Z.

## Checks

Done (`data/validation_log.json`, 2026-11-19T17:13:01Z; 8 checks, all passed):

- The 42 tiles on disk have the SHA-256 that `tiles.csv` holds; 8 tiles asked for again give the same 12,415 squares and counts.
- GDAL's vector tile reader (ogr2ogr to CSV) gives the same squares and counts as `mvt_reader.py` in 8 tiles (15,308 squares).
- 150 squares with records (30 of each class) asked from the live search API: 146 have exactly the count of the tile, the other 4 differ by at most 7 records (15 per cent at most); the tiles are a snapshot that GBIF rebuilds from time to time and the search is live. The tolerance (95 per cent exact, none over 20 per cent) was set after the first run, when one square differed by 7 records of 51 and a first, stricter rule (3 records or 3 per cent) failed it.
- 150 blank squares asked from the live search API: 0 hold a record that is present and without a geospatial issue.
- The records of the squares of the frame (14,221,825) are 0.05 per cent from the search API's count (14,228,257); GBIF's kingdom keys 1 and 6 are Animalia and Plantae.
- 60 squares: the position in the tile and the column and row give the same west and north edge and the same count.
- 2,920 random squares were put in the units and lakes again by ray casting (another method than matplotlib's): 0 differences of unit and 0 of lake.
- The tables were re-summed: 45,055 counted squares, 20,732 blank (46.01 per cent); the area of a square integrated numerically (Simpson) equals the formula (largest relative difference 4e-14); the largest blank patch (674,306 km2) and the number of patches (1,605) were found again by union-find, another algorithm.
- `make_map.py` asserts the layout (legend over sea, scale bar and arrow over land, nothing else printed in the frame, titles and sources inside the page).
- Two runs of `prepare_cells.py` gave identical files; two runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG and the final Facebook JPEG were looked at.
- The numbers in the post were recomputed from the tables.

Not done:

- GBIF's own terms and citation pages (HTTP 403); that the tile snapshot and the live search stay equal after the date above; the quality, identification and coordinate precision of the records; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_gbif_tiles.py   # network; 42 tiles
python3 -I prepare_cells.py
python3 -I validate_cells.py     # network (GBIF) and GDAL
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user did not like the style of the world sea-floor map ("use the previous style, and no need all that charts at the bottom") and asked why that data: it had been chosen because the user pasted another mapper's map of the same grid. Four other ideas were offered; this one was chosen ("Where no species has been recorded ... I'd have to check how many cells are really empty"). It turned out that 46 per cent of the land squares are empty at 10 km.

Things that went wrong on the way: the tile reader returned twice the count and the first version of the script halved it for a wrong reason (see Method); a search with a coordinate near the equator failed with HTTP 400 because a number was written as 8.7e-08; the first test of the counts was too strict for a snapshot compared with a live index and was reasoned again; the legend title first overlapped the coast and was moved into the open sea.
