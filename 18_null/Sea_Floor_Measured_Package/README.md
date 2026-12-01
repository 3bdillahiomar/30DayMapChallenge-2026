# Where the sea floor has been measured

Day 18: NULL | #30DayMapChallenge 2026

## What this is

The theme is "NULL"; its description on the challenge page is left blank (read on 2026-11-15). This map draws the sea floor off the Horn of Africa only where GEBCO's world sea-floor grid rests on a measurement, and leaves the rest blank: the blank is the null. It uses GEBCO's own record of what each cell of its grid is based on (the Type Identifier Grid), nothing of mine. It has the same frame and projection as the Day 15 map (Lambert azimuthal equal-area centred on 49.5 E, 6 N; 2,560 x 2,404.5 km; 500 m cells), so the two can be laid over each other.

Three kinds of sea, with GEBCO's own wording:

- **Measured** (deep teal): GEBCO's direct methods, codes 10 to 17: echo-sounders (single-beam, multibeam), seismic methods, isolated soundings, soundings from navigation charts, lidar, optical sensors, and combinations of these.
- **Between soundings** (pale teal): code 44, "depth value at this location is constrained by bathymetric sounding(s) within a gridded data set where interpolation between sounding points is guided by satellite-derived gravity data".
- **No measurement** (blank): code 40, "Predicted based on satellite-derived gravity data - depth value is an interpolated value guided by satellite-derived gravity data". The grid gives a depth there, but it is an estimate.

Land is GEBCO's own (code 0), plus the dry basins below sea level that GEBCO codes like sea and that were turned back into land (see "Method"). No statistics are printed on the image. Of the 4,014,287 km2 of sea in the window, 18.25% is measured, 1.64% is between soundings and 80.12% has no measurement (`outputs/Sea_Floor_Measured_By_Code.csv`).

## Sources used

- GEBCO_2026 Type Identifier (TID) Grid, GEBCO Bathymetric Compilation Group 2026. Cells of 15 arc-seconds (about 460 m); file dated 2026-04-22 on CEDA's THREDDS server (3.7 GB, held for GEBCO at the British Oceanographic Data Centre), created 2026-04-17 according to its own attributes. Only the box 37 to 62 E, 5.5 S to 17.5 N was fetched, on 2026-11-15, through the server's OPeNDAP service (33 MB; the request is in `downloads/gebco_2026_tid/box/request.txt`). No login. The file's own description lists what every code means, and the legend of the map is read from it.
- GEBCO's terms of use, as read on its website on 2026-11-15: "The GEBCO Grid is placed in the public domain and may be used free of charge." Users must acknowledge the source, must not use the grid in a way that suggests any official status or that GEBCO, the IHO or the IOC endorses an application, and must not mislead others or misrepresent the grid or its source. The grid "should NOT be used for navigation or for any other purpose involving safety at sea." The image says "GEBCO" and "Not for navigation"; the full acknowledgment is in the post text, which must go with the image, together with "This map is not a GEBCO product, and GEBCO does not endorse it".
- The acknowledgment GEBCO gives for the grid: "GEBCO Bathymetric Compilation Group 2026 (2026). The GEBCO_2026 Grid - a continuous terrain model for oceans and land at 15 arc-second intervals. doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa". (The file's own `id` attribute gives the DOI one letter short, ending "...036f"; the GEBCO web page gives the form above.) The TID grid is the companion of that grid; whether it needs a separate citation was not checked.
- Sea names (Gulf of Aden, Arabian Sea, Indian Ocean) and the check of where they are put: Natural Earth 1:10m marine areas 5.1.0, the file downloaded for Day 15, read by path. Natural Earth's land on the Day 15 grid is used only to check the inland basins and the coast. Natural Earth is public domain as its terms are generally known; they were not re-read.

Checksums are in `SOURCE_METADATA.json`.

## Method

- The box is read as it came (5,520 x 6,000 one-byte codes), and every code in it must be one that GEBCO's description defines; any other stops the script.
- Every 500 m cell of the Day 15 grid takes the code of the GEBCO cell under its centre (nearest neighbour, nothing averaged). 15 arc-second cells are about 460 m, so thin tracks one or two cells wide are one or two cells wide here too.
- Inland basins: GEBCO gives a code to every cell below sea level, so dry land below sea level is coded like sea. The Danakil Depression (7,922 km2 around 40.55 E, 13.89 N) was first drawn as sea, which is how the check described below came about. A group of such cells is turned back into land when it is not joined to the open sea (diagonal neighbours count as joined) and at least 90% of its cells are land in Natural Earth. Either test alone would not do: 152.2 km2 near 41.98 E, 16.77 N is not joined to the open sea in this grid, but only 30.9% of it is land in Natural Earth and most of its cells carry the optical-sensor code, so it stays sea. In all 88 groups, 9,176 km2, were turned back into land; Natural Earth has 100% of the five largest as land. They are the Danakil Depression, two more basins in the Afar region (41.17 E 12.89 N and 41.33 E 13.11 N), Lake Assal in Djibouti (42.41 E 11.67 N) and a basin at 40.04 E 14.74 N; the names are my reading of the positions. 12.0 km2 of the cells turned back into land (48 cells) carry a measurement code (optical sensor, chart sounding, between soundings): a few small groups beside the coast.
- The coast drawn is the edge of GEBCO's land cells, not Natural Earth's coastline.
- The sea names are placed at points typed by hand, chosen where few survey tracks lie under the text, and each point is checked to lie inside the Natural Earth marine area of that name.
- The picture is drawn with matplotlib's antialiased resampling, so a track narrower than a pixel is drawn lighter, not thicker.

## Contents

- `fetch_tid.py` and `fetch_tid_check.py` (the only scripts that use the network; each refuses to overwrite its download), `prepare_data.py` (numpy and the GDAL command-line tools), `validate_measured.py`, `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day18_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Sea_Floor_Measured_Day18_Null_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Sea_Floor_Measured_By_Code.csv` (areas by GEBCO code and by class), `Sea_Floor_Measured_Key_numbers.json`.
- `data/` (the code of every cell, the inland mask, the logs) and `downloads/gebco_2026_tid/` (the box, the file's description, six small samples, each with its request).
- Posting copies: `../sea_floor_measured_linkedin maps/` (600 dpi PNG and the post text) and `../sea_floor_measured_facebook maps/` (JPEG).

## Interpretation limits

- Blank means no measurement in GEBCO's grid, not that nobody has ever looked. GEBCO says it does not provide the underlying source data; surveys that were never sent to it would not show.
- The grid says what each cell is based on, not how accurate or how recent the measurement is.
- "Measured" is GEBCO's own grouping, codes 10 to 17. It includes optical sensors (code 16): 6.7% of the measured area, and about two thirds of those cells lie within about 5 km of land. The thin dark rim along most coasts is therefore mostly optical measurement, not ship surveys. Multibeam echo-sounders (code 11) are 88.5% of the measured area; single-beam, chart soundings, lidar and combinations are the rest.
- Within 50 km of the Berbera piers (the point of the Day 7 map), 3,449 km2 of sea: 28.5% measured, 0.58% between soundings, 70.92% no measurement. The Day 7 map is made from a different model (ETOPO1), so this says nothing directly about the sources of its depths.
- The three sea names sit where few tracks lie, but a few thin tracks still pass under the text; the names have a halo.
- Equal-area projection, north up: straight up is true north only near 49.5 E, and the north arrow at the left edge is about 2 degrees off (measured for the Day 15 map, which has the same frame).
- The coast of GEBCO's land and Natural Earth's land differ in 0.1239% of the cells of the window.

## Check

`validate_measured.py` (results in `data/validation_log.json`):

- Placement: six blocks of 11 x 11 codes fetched through the server's plain-text route, which gives every value with its latitude and longitude, are the same codes in the same places as the box the map is made from. Three of those blocks (the first batch) turned out to be useless for this: two hold one code only. The other three were chosen on real edges: read one cell off, they would differ in 55 to 94 of their 121 values.
- 600 random cells of the map's grid (150 land, 150 measured, 100 between soundings, 200 no measurement): the code worked out again through longitude, latitude and the box is the stored code in all 600.
- The shares again, by another route: 400,000 cells drawn at random from the box, each weighted by the real area of a cell at its latitude, give 18.219% measured, 1.629% between soundings and 80.152% no measurement (sampling error about 0.08), against 18.25, 1.64 and 80.12 counted on the equal-area grid.
- Coast against Natural Earth's land, with the grid moved by up to four cells each way: they differ least within one cell of no move (0.1239% with no move, 0.119% at the best, one cell south; 0.1988% to 0.2483% at four cells).
- The inland groups are closed off: no cell of sea touches one; the box gives code 40 under 36,655 of their 36,703 cells and a measurement code under the other 48.
- The legend, scale bar and north arrow are tested, from the size of their text, to lie over land (make_map.py); the sea-name points are tested to lie inside their Natural Earth areas (prepare_data.py).
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (three files each time); `prepare_data.py` run twice gave identical data; the Facebook JPEG was made twice with identical bytes.
- The 300 dpi PNG was looked at whole and in full-size crops (the Red Sea, the Gulf of Aden, the Arabian Sea and Indian Ocean labels, the title, the source lines), a 600 dpi crop was looked at, and the Facebook JPEG was opened.

The first run of `validate_measured.py` itself had a bug (NumPy 2 writes `np.float64(...)` when a number is written as text, so the coordinate tool read garbage), which showed up as 400 of 600 cells "different" and no sample inside the frame; the test that allowed differences at a cell edge hid how wrong it was, so that allowance is now capped at three cells. Fixed before anything was drawn from it.

Not checked: the grid against any survey (neither GEBCO's codes nor the depths were compared with soundings), whether the TID grid needs its own citation, the Natural Earth terms, the names I gave the inland basins from their positions, and how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_tid.py              # network; stops if downloads/gebco_2026_tid/ exists
python3 -I fetch_tid_check.py        # network
python3 -I prepare_data.py
python3 -I validate_measured.py
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user chose this idea from two ("go for option sea floor"). The first drawing showed the Danakil Depression as a cream blob of sea inside the African coast; the inland rule above came from that. Two sea names were moved because they sat over dense survey tracks or too near the page edge. The BODC download address I tried first (a pattern that works for the 2024 grid) gives 404 for the 2025 and 2026 grids; the links on GEBCO's own page point to CEDA, which works and also offers OPeNDAP, which is how only the Horn of Africa was fetched.
