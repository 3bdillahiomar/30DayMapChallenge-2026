# The world's sea floor, measured and null

Day 18: NULL | #30DayMapChallenge 2026 | Version 1 (world version)

The theme is "NULL" and its description on the challenge page is blank. This is the world version of Day 18; the Horn-of-Africa Day 18 map (`../Sea_Floor_Measured_Package/`, "Where the sea floor has been measured") is a different map and is not replaced.

## What this is

GEBCO_2026's Type Identifier (TID) grid says what the depth in each 15 arc-second (about 460 m) cell of the world sea-floor grid rests on. A cell is **measured** if its code is 10 to 17 (a direct method: single-beam or multibeam echo-sounder, seismic survey, isolated sounding, sounding from a chart, lidar, optical sensor, or a combination) and **null** otherwise: GEBCO's grid still gives a depth there, but it is predicted from satellite gravity (code 40), interpolated between soundings (44), or comes from other indirect methods. The map is the whole ocean in an equal-area, ocean-interrupted projection (Goode homolosine, PROJ `igh_o`; every pixel is 5.86 km on a side and has the same area): the teal ink in a pixel is the share of its sea cells that are measured (darker is more), the pale tint is the share interpolated between soundings, and a blank pixel is null. Under the map: one bar with what the whole sea floor rests on, and the measured share by latitude.

**Of 362.8 million km2 of sea floor, 30.78 per cent by area (29.92 per cent of the cells) rests on a measurement; 69.22 per cent does not.** By class (per cent of the sea-floor area): single-beam 0.64, multibeam 26.35, other direct methods 3.79, interpolated between soundings (44) 1.40, predicted from satellite gravity (40) 56.43, other indirect 11.39. Nothing is estimated: the classes are GEBCO's own codes, counted.

The user pasted another mapper's post and map of the same data ("make a unique and not same for this person"). Nothing of that map, its wording or its numbers is used: the projection (ocean-interrupted Goode homolosine, not Equal Earth), the colours, the layout, the bar and the latitude chart, the title and the text are mine, and every number was counted here from the grid.

## What the map shows

- The dark ribbons are mostly ship tracks (single-beam and multibeam echo-sounders): they run across basins in straight lines and fan out from ports; the dark blocks are survey areas. A track is 1 or 2 cells wide (about 460 to 900 m), so in a pixel of 5.86 km it is a faint ribbon, not a line: the ink is a share.
- By latitude (area-weighted, bands of 5 degrees): the highest measured share is 55.3 per cent at 55 to 60 degrees, the lowest among bands with at least 2 million km2 of sea is 17.5 per cent at 80 to 85 degrees (negative degrees are south).
- Cells that GEBCO does not code as land (any code other than 0) but that lie outside Natural Earth's ocean polygon are not part of the sea floor here: 13.30 million km2, 3.54 per cent of all non-land cells. Most of it (12.11 million km2, south of 60 degrees S) is the bed under the Antarctic ice sheet: GEBCO gives it a code as well (90 per cent of the cells outside the ocean are coded 70, a pre-generated grid), but it is not sea floor. 0.63 million km2 is the Caspian box (the Caspian Sea and the basins around it) and 0.56 million km2 (0.15 per cent) is other lakes and basins below sea level (the Great Lakes, Lake Baikal, the Dead Sea, the Qattara Depression, Lake Eyre and others). Of the cells outside the ocean, 0.83 million km2 carry a direct-method code (0.78 of them south of 60 degrees S under the ice, 0.046 in lakes): they are not counted in the measured share. The floating ice shelves (Ross, Ronne, Amery) are inside the polygon and count as sea floor.
- Seabed 2030 (the Nippon Foundation-GEBCO project) publishes its own figure: 28.7 per cent of the world's ocean floor mapped (IHO news page of 28 April 2026, read by a web-fetch subagent; the page does not define "mapped"). It is a different measure from this one (this counts the cells whose depth rests on a direct method) and the two are not compared on the image.

By code (the sea floor in blocks that touch the ocean polygon):

| Code | Class | Area, million km2 | Per cent of the sea floor |
|---|---|---|---|
| 0 | land | 2.452 |  |
| 10 | single-beam | 2.329 | 0.642 |
| 11 | multibeam | 95.572 | 26.3462 |
| 12 | seismic | 0.552 | 0.1521 |
| 13 | isolated sounding | 0.028 | 0.0076 |
| 14 | sounding from an electronic chart | 0.080 | 0.0221 |
| 15 | lidar | 0.142 | 0.0391 |
| 16 | optical | 1.886 | 0.5199 |
| 17 | combination of direct methods | 11.059 | 3.0486 |
| 40 | predicted from satellite gravity | 204.718 | 56.4345 |
| 41 | computer interpolation | 34.594 | 9.5365 |
| 42 | contours from charts | 0.246 | 0.0679 |
| 43 | contours from electronic charts | 0.056 | 0.0155 |
| 44 | constrained by soundings within a compiled grid | 5.089 | 1.4028 |
| 45 | other indirect 45 | 0.408 | 0.1125 |
| 46 | other indirect 46 | 0.000 | 0.0 |
| 47 | other indirect 47 | 0.000 | 0.0001 |
| 48 | other indirect 48 | 0.005 | 0.0013 |
| 70 | pre-generated grid | 5.984 | 1.6496 |
| 71 | unknown | 0.001 | 0.0003 |
| 72 | steering points | 0.005 | 0.0014 |

By latitude band:

| Band | Sea floor, million km2 | Measured, per cent |
|---|---|---|
| -90 to -85 | 0.00 | 0.097 |
| -85 to -80 | 0.44 | 0.536 |
| -80 to -75 | 1.20 | 21.773 |
| -75 to -70 | 3.15 | 31.479 |
| -70 to -65 | 7.00 | 29.637 |
| -65 to -60 | 10.25 | 25.474 |
| -60 to -55 | 11.94 | 24.142 |
| -55 to -50 | 13.33 | 22.489 |
| -50 to -45 | 14.64 | 20.28 |
| -45 to -40 | 15.80 | 19.457 |
| -40 to -35 | 16.49 | 25.196 |
| -35 to -30 | 15.79 | 27.405 |
| -30 to -25 | 15.45 | 28.775 |
| -25 to -20 | 15.51 | 26.152 |
| -20 to -15 | 16.18 | 27.745 |
| -15 to -10 | 17.29 | 25.714 |
| -10 to -5 | 16.95 | 23.487 |
| -5 to 0 | 16.86 | 23.515 |
| 0 to 5 | 17.47 | 25.333 |
| 5 to 10 | 16.70 | 26.117 |
| 10 to 15 | 16.60 | 32.392 |
| 15 to 20 | 15.04 | 37.066 |
| 20 to 25 | 13.36 | 45.219 |
| 25 to 30 | 11.78 | 50.168 |
| 30 to 35 | 10.80 | 50.4 |
| 35 to 40 | 9.99 | 49.505 |
| 40 to 45 | 8.42 | 47.071 |
| 45 to 50 | 6.61 | 43.104 |
| 50 to 55 | 5.50 | 50.593 |
| 55 to 60 | 5.42 | 55.259 |
| 60 to 65 | 3.06 | 52.145 |
| 65 to 70 | 2.33 | 38.61 |
| 70 to 75 | 4.28 | 29.895 |
| 75 to 80 | 3.65 | 23.511 |
| 80 to 85 | 2.50 | 17.514 |
| 85 to 90 | 0.97 | 18.48 |

## Sources used

- GEBCO_2026 Type Identifier grid (`gebco_2026_tid.nc`, 3,733,523,740 bytes, SHA-256 `1a7f083ca2e7520720247aa3c5afa37a6407cb011bacb8c4cfebc4abdd9af9a4`), from CEDA's THREDDS file server (`https://dap.ceda.ac.uk/thredds/fileServer/bodc/gebco/global/gebco_2026/type_identifier_grid/netcdf/gebco_2026_tid.nc`, fetched on 2026-11-18 in 64 MB pieces by range requests, eight at a time) and the file's own attribute list (`.das`) from the OPeNDAP service. GEBCO Bathymetric Compilation Group 2026 (2026). The GEBCO_2026 Grid - a continuous terrain model for oceans and land at 15 arc-second intervals. doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa (the DOI inside the file is one character short). Terms (gebco.net, read 2026-11-15; the licence text in the file read again): public domain, free of charge, the source must be acknowledged, no suggestion of official status or endorsement, not for navigation.
- Natural Earth 1:10m ocean (the ocean mask) and land (a check only), public domain, from naciscdn.org (version of 2022-05-13): "Made with Natural Earth."
- No other data are used. No login was used. The requests carry the generic User-Agent personal-map-script/1.0.

## Method

- `fetch_tid_global.py` downloads the grid; `fetch_natural_earth.py` the polygons.
- `prepare_world.py` reads the classic netCDF header (the `tid` variable starts at byte 1,043,740; rows run from 90 S to 90 N, columns from 180 W), maps the grid in place with numpy and counts it in strips of 240 rows: for each block of 12 x 12 cells (0.05 degree) the cells of each of six classes, and for each row and code the cells (all, and those in blocks that touch the ocean polygon). The ocean mask is Natural Earth's ocean polygon rasterized at 0.05 degree with all touched pixels; the Caspian Sea, which that polygon contains, is taken out with a box (36 to 48 N, 46 to 55.5 E). Cell areas are exact on a sphere of 6,371 km, R^2 x (2 pi / 86,400) x (sin(lat2) - sin(lat1)), and shares are area-weighted. The block layers are projected with `gdalwarp -r average` to PROJ's `igh_o` at 5,859 m per pixel, every pixel transformed exactly (`-et 0`) with a sampled source window (`SAMPLE_GRID=YES`, `SAMPLE_STEPS=100`); a pixel belongs to the map only if its centre comes back to itself after the inverse and the forward projection (see the process note). The same shares are also counted with the zones of the WGS 84 ellipsoid as a sensitivity check.
- `make_map.py` colours each pixel: the share of its sea cells that are measured sets the ink (square root, so that single tracks show), the share interpolated between soundings sets the pale tint, a pixel that is mostly land is land. The sea-floor bar and the latitude chart come from the tables.

## Contents

- `fetch_tid_global.py` and `fetch_natural_earth.py` (network), `prepare_world.py`, `validate_world.py` (network and GDAL), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day18_World_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/World_Null_Day18_Null_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `World_Null_By_Class.csv`; `World_Null_Key_numbers.json`.
- `data/blocks.npz` (the seven class layers and the masks at 0.05 degree), `data/rows_by_code.npz`, `data/warped.npz` (the projected raster), `data/world_by_code.csv`, `data/latitude_bands.csv`, `data/world_log.json`, `data/validation_log.json`; `downloads/` (the 3.7 GB grid is kept locally, not redistributed).
- Posting copies: `../world_null_linkedin maps/` (600 dpi PNG and the post text) and `../world_null_facebook maps/` (JPEG).

## Interpretation limits

- "Measured" means coded 10 to 17 in GEBCO's grid, that is a direct method whose data were shared with GEBCO. Soundings kept private, by navies or companies, are null here. Null does not mean that nobody has ever looked.
- The Type Identifier grid says what a cell rests on, not how good it is: a single-beam track, a multibeam swath and a lidar survey all count as measured, and a measured cell may be old or coarse.
- Cells are counted in blocks of 0.05 degree and projected with area averaging, so the picture shows shares of a pixel, not individual cells.
- The sea is the set of cells GEBCO does not code as land, in blocks that touch Natural Earth's ocean polygon (a coastal block counts in full, so a few cells just inland of the polygon's edge count as sea); the non-land cells outside the polygon (the bed under the Antarctic ice sheet, the Caspian box, other lakes and basins) are left out.
- Areas are exact on a sphere of 6,371 km. On the WGS 84 ellipsoid (the area of every cell integrated numerically) the measured share is 30.779 per cent instead of 30.778, a difference of 0.0014 points, so the sphere does not change a share at the precision given.
- The picture is equal-area on the sphere of PROJ's `igh_o` (radius 6,378 km, the ellipsoid's semi-major axis; PROJ's Goode homolosine is spherical), a pixel is 5.86 km on a side there. 70,961 pixels beyond the edge of a lobe, where PROJ's inverse projection extrapolates, were removed. The sea area of the raster is within 0.06 per cent of the blocks' in total and within 0.9 per cent in every band of 10 degrees of latitude with more than 1 million km2 of sea (the largest difference is in the polar band 80 to 90 N); at the edge of a lobe and of the coast a pixel averages what lies in its footprint.
- Not a GEBCO product; GEBCO, the IHO and the IOC do not endorse it. Not for navigation.

## Checks

Done (`data/validation_log.json`, 2026-11-18T15:57:04Z; 8 checks, all passed):

- The local file has the server's size and 40 pieces of 64 KB asked for again by range request are byte-identical.
- 48 windows of 6 x 6 cells asked for again from the OPeNDAP service (another route and format) have the same codes (0 of 1728 cells differ) and the service's latitudes and longitudes are the cell centres.
- Every code in the grid (0, 10, 11, 12, 13, 14, 15, 16, 17, 40, 41, 42, 43, 44, 45, 46, 47, 48, 70, 71, 72) is one of the file's own flag values and is described in its comment; the fill value 127 does not occur.
- 600 blocks were counted again from the raw grid with another routine and 12 whole strips by code: 0 and 0 differences.
- A cell area integrated numerically (Simpson) equals the exact formula (largest relative difference 2.0e-11); the sphere adds up; land (code 0) is 134.0 and the non-land area 376.1 million km2; the sea floor (362.8) and the land plus the non-land cells outside the ocean (147.3) are each within 3 per cent of the Earth's ocean (361 million km2) and land (149 million km2).
- The ocean mask against Natural Earth's polygon read with ray casting: 0 of 2,162 random points inside the polygon are missed by the mask; the masked blocks outside the polygon all lie within 0.1 degree of it; six lakes and depressions (the Caspian Sea, Lake Superior, Lake Baikal, the Dead Sea, the Qattara Depression, Lake Eyre) and three points on the Antarctic ice sheet have a non-land code but are outside the mask, three ice shelves (Ross, Ronne, Amery) and 8 points of the open ocean are inside it; the three parts of the non-land area outside the mask (south of 60 degrees S, the Caspian box, the rest) were added up again from the blocks and equal the log's.
- The projection: PROJ's `igh_o` has equal area on a sphere of 6,378 km (largest deviation of the areal scale from that sphere's area element 0.00002 at 300 places); the domain of the map is 99.93 per cent of the sphere's area; in 200,000 fresh random pixels there are 120 holes and 0 strays (a pixel inside the projection's domain, found by projecting its centre back and forth, that the raster calls outside, or the reverse; 0.06 per cent, and 0 of them are not on the edge of a lobe, that is not within 2 pixels of a change between inside and outside); the sea area of the raster is within 0.06 per cent of the blocks' and within 0.9 per cent in every band of 10 degrees of latitude with more than 1 million km2 of sea; 99.4 per cent of 3,000 sea blocks agree with their pixel on "more sea than land".
- The same shares counted with the zones of the WGS 84 ellipsoid (cell areas integrated numerically, a route that differs from the closed form in `prepare_world.py` by less than 1e-9 of the largest cell): 30.7791 per cent measured against 30.7777 on the sphere.
- The shares were summed again with `math.fsum`: the same to 1e-9; the classes add up to 100 per cent.
- `make_map.py` asserts that the titles fit the page, that every text lies inside the page margins, that the ocean names do not overlap and that the sources band fits.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; `prepare_world.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG, crops of it and the final Facebook JPEG were looked at; crops of the 600 dpi PNG were looked at.
- The numbers in the post were recomputed from the tables.

Not done:

- The quality or age of the measurements; private soundings; how Seabed 2030's own coverage figure is computed; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_tid_global.py   # network; 3.7 GB; resumes
python3 -I fetch_natural_earth.py
python3 -I prepare_world.py      # a few minutes; reads the whole grid
python3 -I validate_world.py     # network (CEDA) and GDAL
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user said "can you make like this for day 18 NULL" and pasted another mapper's map and post of GEBCO's source-type grid, then "make a unique and not same for this person". Day 18 already had my Horn-of-Africa map of the same grid, so this is a second, world-wide map. To be different in substance and not only in colour: an equal-area projection that is interrupted through the continents (so the oceans, which are the subject, stay whole), teal ink with a separate tint for the interpolated cells, a bar that says what the null is made of, and a latitude chart, all counted from the whole 3.7 GB grid rather than a thumbnail. The grid came by range requests because the server's file is uncompressed (3.7 GB) and supports them.

What went wrong on the way, and what was changed. The first projected raster looked right but was not: comparing the sea area of the raster with the blocks by band of latitude showed about 5 per cent too little sea between 0 and 20 N and 2 to 2.6 per cent too much between 40 and 70 S. Two faults with this interrupted projection. With `gdalwarp`'s default approximate transformation the raster had two holes: a patch in the interior of South America read as outside the map (about 2.4 million km2) and a region of the Arabian Sea, southern India and the Bay of Bengal (60 to 90 E, 0 to 20 N) read as no sea (about 3.3 million km2). And PROJ's inverse for `igh_o` extrapolates a little beyond the edge of some lobes (in the south, 90 to 100 E), so a sector of the Southern Ocean was drawn twice (about 2.4 million km2). The first check of the projection (a 2 per cent tolerance on one total) saw neither. It was replaced by checks that do: the sea area by band of latitude, holes and strays in fresh random pixels, and the domain of the map against the area of the sphere; and the warp now uses exact transformation and a round-trip domain test. A first expectation was also wrong and was corrected with the data in hand: 3.5 per cent of the non-land cells lie outside the ocean polygon, not under 1 per cent as first assumed; 91 per cent of them are the bed under the Antarctic ice sheet, not lakes, and the text, the log and the checks say so now. The check of the areas of land and sea was rewritten against the Earth's known areas (149 and 361 million km2) for the same reason.
