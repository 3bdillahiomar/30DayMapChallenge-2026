# Where the water changed

Day 26: Water | #30DayMapChallenge 2026 | Version 1

The theme: water. I chose the idea myself (the user said only "go for 26"); the layout is the one of the first Day 18 map and of the Day 25 maps (title band, one big picture, legend in the sea, scale bar and north arrow on empty land, source band, no chart panels). Other water maps of the series: Day 13 (rivers), Day 15 and 18 (sea floor), Day 23 (salinity), Day 25 (ships through a strait).

## What this is

Landsat satellites have looked at the same places since 1984. The Joint Research Centre of the European Commission (JRC) turned 4.7 million Landsat images into a record of where there was open water in each month, and a layer that compares how often water was present in 2000-2021 with 1984-1999. This map draws that layer for the frame of the Day 19, 20 and 25 maps: 28 to 62 E, 5 S to 24 N, in a Lambert azimuthal equal-area projection centred on 45 E, 9.5 N (338 km per inch). Teal: water seen more often in the later period. Terracotta: seen less often. Grey-blue: water whose frequency did not change. The colour is stronger where more of a 1.1 km square changed. Land and coast are Natural Earth's; no borders, no country or area is named (only the Red Sea, the Gulf of Aden and the Arabian Sea).

**Water seen at least 50 percentage points more often: 19,100 km2. At least 50 points less often: 3,600 km2 (more than five to one).** Counting every square by how much its frequency changed (a change of 100 points is a whole square, of 30 points is 0.3 of a square), the gain is 21,351 km2 and the loss 4,034 km2, a net gain of 17,317 km2. Water that was seen as often as before covers 64,997 km2; in all, 141,413 km2 of the inland land and lake area has had water in at least one of the two periods.

The largest patches of gain match, by their coordinates, the lakes of a desert depression in the north-west corner of the frame (the Toshka lakes, about 1,030 km2 weighted), the reservoir on the Nile at Merowe (32.19 E, 18.88 N), the reservoirs on the Blue Nile (35.18 E, 10.98 N and 34.46 E, 11.62 N) and lakes of the rift and of the northern Tanzania plateau. These names are my reading of the coordinates (`outputs/Water_Change_Largest_Patches.csv`), not something the data say. The largest patch of loss is 79 km2.

Why this data: the question of the map is where open water appeared or disappeared in the past 38 years, and a satellite record is the only source that covers the whole frame in the same way. What it cannot say is why (see the limits).

## Sources used

- JRC Global Surface Water v1.4, 2021 edition, layer "water occurrence change intensity", 20 tiles of 10 x 10 degrees (40,000 x 40,000 pixels of 0.00025 degree, about 28 m; 408,323,584 bytes), `https://storage.googleapis.com/global-surface-water/downloads2021/change/change_<lon>_<lat>v1_4_2021.tif`, fetched on 2026-11-21 (`downloads/gsw_change/tiles.csv` holds the SHA-256, size and Last-Modified of every tile; the server dates are 29 September 2022). Landsat 5, 7 and 8, 16 March 1984 to 31 December 2021. The byte codes: 0 to 200 = the change in how often water was present, 100 = no change, below 100 = less often in 2000-2021 than in 1984-1999 (0 = a loss of 100 percentage points), above = more often (200 = a gain of 100 points); 253 = not water; 254 = no value (no homologous months); 255 = no data. The value is the average of the differences of the month-by-month occurrences of the homologous months of the two periods. The colour table of the tiles, the Earth Engine catalogue page for `JRC/GSW1_4/GlobalSurfaceWater` and the Sentinel Hub readme agree on these codes; the JRC's own Data Users Guide was not found and not read.
- Credit and terms: "Source: EC JRC/Google". Citation: Pekel, J.-F., Cottam, A., Gorelick, N., Belward, A. S. (2016) High-resolution mapping of global surface water and its long-term changes. Nature 540, 418-422, doi:10.1038/nature20584. Terms as printed on the Earth Engine catalogue page (read 2026-11-21): all data produced under the Copernicus Programme and provided free of charge, without restriction of use. The Copernicus Regulation itself was not opened.
- Natural Earth 1:10m land and lakes (public domain), copies of the files of Day 18 (world) and Day 18 (species gaps): land and coast are drawn from the land file; the land and lake files make the sea mask. "Made with Natural Earth."
- A note on the page of the transitions layer (not used here): it compares only the first and the last year. The change layer used here compares the two periods 1984-1999 and 2000-2021, which is less sensitive to one clear or cloudy year.

## Method

- `fetch_gsw.py` downloads the 20 tiles that cover the frame (network, 408 MB).
- `prepare_water.py` cuts every tile to the frame and counts it in blocks of 40 x 40 pixels (0.01 degree, about 1.1 km) with look-up tables: pixels with no change (100), gain (101 to 200), loss (0 to 99), the sum of the gain and loss points, gain or loss of 50 points or more, not water (253) and no value (254, 255). The six exclusive classes must add up to 1,600 pixels in every one of the 9,860,000 blocks, and no other byte value may occur (asserted). Block areas are exact on the WGS 84 ellipsoid (authalic latitude). The 11.85 million km2 frame holds 6.94 million km2 of inland land and lake blocks.
- The sea mask: a block is land if Natural Earth's land or lakes touch it (gdal_rasterize, all touched). Then every block within 3 blocks (about 3 km) of a block whose centre is neither land nor lake is left out ("inland"; 49,074 land blocks). Reason: a first version drew a strip of 265 blocks along the Somali coast near 4 N as 185 km2 of "loss", and every one of them lay within 2 km of the sea; the shore strip is tide, surf and moving sand bars, not what this map is about. Everything in this README is counted after that rule.
- The share layers (gain, loss, unchanged water) are projected to a 1,000 m grid with `gdalwarp -r average` (equal area; checked). `make_map.py` colours them by opacity (opacity rises with the share of the square, so that rivers narrower than a square stay visible) and draws land and coast from Natural Earth.
- Patches: 8-neighbour groups of blocks whose gain or loss share is 0.2 or more, with their weighted area and centre (`outputs/Water_Change_Largest_Patches.csv`: 298 patches of gain and 49 of loss of 5 km2 or more).

## Contents

- `fetch_gsw.py` (network), `prepare_water.py` (GDAL command-line tools and numpy; about 25 s), `validate_water.py` (network and GDAL; about 5 minutes, mostly the live-server windows), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `check_post_numbers.py`, `write_metadata.py`, `requirements.txt`, `Post_Day26_Water_Change_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Water_Change_Day26_Water_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Water_Change_Key_numbers.json`, `Water_Change_Largest_Patches.csv`.
- `data/blocks.npz` (counts per block), `data/map_layers.npz` (projected layers, frame, projected land), `data/patches.csv`, `data/water_log.json`, `data/validation_log.json`; `downloads/` (the 20 tiles and the Natural Earth files).
- Posting copies: `../water_change_linkedin maps/` (600 dpi PNG and the post text) and `../water_change_facebook maps/` (JPEG).

## Interpretation limits

- The map shows a change in how often Landsat saw water, not a change in water. A square's value depends on how many clear images each period has for it: the early period has fewer images than the later one in many places, clouds and haze hide the ground, and Landsat 7's scan gaps leave holes after 2003. Counts of images were not examined here (they are in other JRC layers that were not used), so the size of this effect is not known.
- Many causes make a change: dams and their filling, lake levels, wet and dry years (an early period of dry years against a later of wet ones makes gains), irrigation, flood plains, mining ponds. Naming a cause on a patch is outside what the data say.
- Gain is much larger than loss in this frame. Part of it is real (new reservoirs are the largest patches); part of it may come from the difference in observation counts. The two cannot be separated with the layer used.
- The sea and a 3 km shore strip are not drawn; changes at the coast (tide, sand bars, new ports, reclaimed land) are outside the map. Lakes that touch the sea within 3 km lose their shore.
- Resolution: the 30 m pixels are counted in blocks of about 1.1 km and drawn on a 1 km grid at 338 km per inch, so rivers and ponds narrower than a block show only as faint lines or specks. The Lake Victoria area shows a mottled texture: squares where some pixels have no value or a small change.
- 1.5 thousand km2 of land has no value (254, 255) and is not counted as change.
- Lambert azimuthal equal-area: areas are true, shapes bend away from the centre, and the north arrow is true at the centre only.

## Checks

Done (`data/validation_log.json`; 8 checks, all passed):

1. The 20 tiles equal `tiles.csv` (SHA-256) and the server still reports the same size and Last-Modified.
2. 60 blocks (30 with water, 30 at random) cut as 40 x 40 windows from the local tiles and counted with `np.bincount` (not the look-up tables of `prepare_water.py`), and 12 of them also cut straight from the live server: every count (10 per block) equals `blocks.npz`. The server was very slow on 2026-11-22 (the first version of this check, with 60 live windows, did not finish in 30 minutes), so the live part is small; the tiles themselves are proved identical to the server by check 1.
3. Two whole tiles (40E_10N, 50E_10N, wholly inside the frame) counted by another tool, `gdalinfo -hist`, against the sums of their 1,000 x 1,000 blocks: 10 sums equal (classes and change points).
4. The sum of the block areas against the area of the frame polygon in the Lambert equal-area projection (11,850,209.8 km2 both ways; relative difference 1.5e-09).
5. The projected 1 km layers hold the same water areas as the block layers (gain 1.0006, loss 1.0009, unchanged 1.0004: equal area).
6. The sea mask by ray casting through Natural Earth's land and lakes (written for the check, not gdal_rasterize): 4,000 random blocks, 100% agree; six lakes lie inside the mask and four sea points outside; 600 land blocks tested for the 3 km rule by ray casting the 49 block centres around each.
7. Where the picture should show a gain or a lasting lake, from published places: the reservoir on the Blue Nile, the reservoir on the Nile at Merowe, the reservoir raised in 2013, the lakes of the desert depression (all have a whole square of gain within a few kilometres) and the largest lake and a big rift lake (a whole square of unchanged water). One more place, a lake that has dried up, was looked at for information only: it shows both loss (0.89 of a square) and gain (0.80) within 0.08 degree, so no statement is made about it.
8. Every share is between 0 and 1, the classes of every block add up to 1,600 pixels, the threshold counts are parts of the gain and loss counts.
- `make_map.py` asserts the layout: legend and sea names inside the frame, over the sea and over no drawn water; scale bar and arrow over empty land; nothing else printed inside the frame; no country or area named on the page.
- `check_post_numbers.py` recomputes the numbers of the post from the tables.
- Two runs of `prepare_water.py` gave identical data files and two runs of `make_map.py` gave byte-identical PNG and JSON at 300 dpi and again at 600 dpi (see SOURCE_METADATA.json). The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG, crops of it at full size and the final Facebook JPEG were looked at.

Not done:

- The JRC Data Users Guide and the Copernicus Regulation (the terms rest on the Earth Engine catalogue page); the number of valid observations per period (so how much of the gain comes from observation counts is unknown); a second source of water change (for example Sentinel-2 or national lake records); whether the patch names I read from coordinates are right beyond their position; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_gsw.py                          # network; 408 MB
../../.venv/bin/python -I prepare_water.py       # GDAL command-line tools on PATH; about 25 s
../../.venv/bin/python -I validate_water.py      # network and GDAL
../../.venv/bin/python -I make_map.py
MAP_DPI=600 ../../.venv/bin/python -I make_map.py
../../.venv/bin/python -I package_outputs.py
python3 -I check_post_numbers.py
../../.venv/bin/python -I write_metadata.py
```

## Process note

The user said "go for 26" and gave no idea, so I chose. Water is already well covered in the series (rivers, sea floor, salt, ships), so the map asks where water on land changed, which the series has not shown. A first draft included the coast, and a strip along the Somali coast near 4 N drew the eye as the largest "loss"; looking at it showed that it lay at the shore, so the shore strip was left out. A first draft of the source line said that early Landsat coverage here is thin; the data used here cannot show that, so the line now says only that a change depends on the clear images of each period.
