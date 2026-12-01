# The Kalqoray dam, month by month: Day 29 (Raster), version 1

Built on 28 November 2026 as a second candidate for Day 29. The first candidate, "How green the land was after the rains", is in `../Green_After_Rain_Package/` and was not touched.

## What it is

One page of 12 x 14 inches (3,600 x 4,200 px at 300 dpi, 7,200 x 8,400 px at 600 dpi, 14,400 x 16,800 px at 1,200 dpi) about the reservoir behind the Kalqoray dam, about 25 km north of Hargeisa, in the same 2 x 2 km square all the way through:

- **20 small pictures**, one for each month from April 2025 to November 2026: the Sentinel-2 true-colour picture of one clear day of that month, every square a 10 m pixel, drawn without smoothing, with the water of that day outlined in red along the pixel edges. Each has its number, date and water area.
- **1 large picture**: how often each pixel was water in the 117 clear pictures from 13 May 2025 to 27 November 2026 (pale = seldom, deep = every time), on the grey dry basin of 23 April 2025.
- A key, and a chart of the water area of every clear picture (122 points from April 2025) with the 20 pictures marked by their numbers and the date on which the Hargeisa Water Agency said the dam was full (22 May 2025).

No country or area is named. The dam is named only as "Kalqoray".

## Numbers

- 23 April 2025: no water. 16 May 2025: **0.30 km2** (0.3001, the largest of the 20). 17 March 2026: **0.18 km2** (0.1765, the smallest of all 117 clear pictures since 13 May 2025). 16 April 2026, 30 days later: **0.29 km2**. 14 November 2026 (the last of the 20): 0.23 km2.
- In the 117 clear pictures from 13 May 2025: **0.33 km2** (3,308 pixels) was water at least once; **0.17 km2** (1,679 pixels) every time; 0.19 km2 in at least 95 % of the pictures; 0.25 km2 in at least half; 0.14 km2 between 1 % and 94 % (the margin that comes and goes).
- The dam centre, the middle of the pixels that are water in half of the clear pictures, is at 44.010 E, 9.776 N (as in the film package).

| Picture | Date | Satellite | Clear pictures that month | Water, km2 |
|---|---|---|---|---|
| 1 | 23 Apr 2025 | 2A | 5 | 0.0000 |
| 2 | 16 May 2025 | 2B | 5 | 0.3001 |
| 3 | 10 Jun 2025 | 2C | 7 | 0.2692 |
| 4 | 15 Jul 2025 | 2B | 9 | 0.2378 |
| 5 | 11 Aug 2025 | 2A | 4 | 0.2032 |
| 6 | 18 Sep 2025 | 2C | 5 | 0.2535 |
| 7 | 13 Oct 2025 | 2B | 7 | 0.2910 |
| 8 | 17 Nov 2025 | 2C | 8 | 0.2627 |
| 9 | 17 Dec 2025 | 2C | 7 | 0.2432 |
| 10 | 16 Jan 2026 | 2C | 6 | 0.2236 |
| 11 | 15 Feb 2026 | 2C | 5 | 0.1961 |
| 12 | 17 Mar 2026 | 2C | 2 | 0.1765 |
| 13 | 16 Apr 2026 | 2C | 3 | 0.2940 |
| 14 | 16 May 2026 | 2C | 7 | 0.2853 |
| 15 | 15 Jun 2026 | 2C | 8 | 0.2666 |
| 16 | 15 Jul 2026 | 2C | 9 | 0.2287 |
| 17 | 16 Aug 2026 | 2A | 8 | 0.2417 |
| 18 | 13 Sep 2026 | 2C | 6 | 0.2419 |
| 19 | 15 Oct 2026 | 2A | 4 | 0.2350 |
| 20 | 14 Nov 2026 | 2A | 7 | 0.2278 |

## Method

- **Pictures**: Sentinel-2 Level-2A scenes of tile 38PLR from the public archive, read in place from the windows that the film package fetched (`../../27_new_tool/Kalqoray_Dam_Package/downloads/s2/`: bands B03 green and B08 near infrared at 10 m, scene classification SCL at 20 m, true colour TCI at 10 m; each window 800 x 800 pixels, E 387,400-395,400, N 1,076,800-1,084,800, EPSG:32638). This map uses the square of 200 x 200 pixels (2 x 2 km) whose corner is E 390,460, N 1,081,800. Nothing is downloaded again.
- **Water**: the rule of the film package: near-infrared reflectance below 0.15 and NDWI = (green - near infrared) / (green + near infrared) above -0.05, inside a zone of 1.5 x 1.5 km round the reservoir (the scene classification's water class misses most of this small desert water, and NDWI above 0.1 misses olive-green water: both were tested for the film). The area is the number of pixels x 100 m2.
- **Which picture of a month**: among the clear pictures of the film package's series ("used": clear over the dam, not suspect), the one with the smallest share of cloud, cloud shadow and thin cirrus (classes 3, 8, 9, 10) in the 2 x 2 km square; ties go to the day nearest to the 15th, then to the scene name. All 20 have no cloud in the square.
- **How often**: for each pixel of the zone, the number of the 117 clear pictures from 13 May 2025 (the first clear picture with water) in which it was water, divided by the number of those pictures that have a value at that pixel (three pictures have 3 or 4 single pixels with no value in the square; the other pictures count for those pixels).
- **Red line**: the edges between water pixels and other pixels; no smoothing.
- **Resolution**: the data are 10 m pixels. At 300 dpi a pixel is 3 screen pixels wide in the small pictures and 6 in the large one; at 600 dpi 6 and 12; at 1,200 dpi 12 and 24. A higher dpi makes the text and the red lines sharper and the pixels bigger; it adds no detail of the land. At 1,200 dpi every pixel was tested (on clear areas) to be an exact block with the colour of its satellite pixel.

## Checks

- `validate_trend.py`, 7 checks, all passed (`data/validation_log.json`), by a different route than `prepare_trend.py` (PNG read with Pillow instead of ENVI read with numpy; the water rule in whole numbers, 21 g > 19 n instead of NDWI in floating point): (1) 378 files equal their SHA-256 and size in the film package's list, and that package's own 7 checks passed; (2) the pick of each of the 20 months recomputed; (3) the 20 water masks equal the file pixel for pixel and the pixel counts equal the series (largest difference 0); (4) the pixel edges of the 20 red lines counted two ways (4 x water pixels - 2 x neighbouring pairs); (5) the counts of the 117 pictures recomputed, the areas of the margin and the core recomputed, every clear picture before 13 May 2025 has less than 0.01 km2; (6) grid, corner, true-colour squares of all 20 pictures, and the middle of the half-pictures pixels at 44.0102 E, 9.7760 N; (7) the chart series holds the 20 pictures, and the saved Agency page says "May 22, 2025" and "successful filling".
- `make_map.py` refuses to run unless the seven checks passed on the very data it reads (SHA-256 of `panels.npz`, `picks.csv`, `trend_log.json`); it asserts that every text sits inside its picture or inside the grid width, that no two texts overlap, that the small pictures are exactly 600 px and the large one exactly 1,200 px at 300 dpi (3 x and 6 x the satellite pixel; scaled at the other resolutions), and that no country is named.
- `check_post_numbers.py` recomputes every number of the post from the tables (20 pictures, 23 April, 16 May 2025 0.30, 17 March 2026 0.18 and the lowest of 117, 16 April 2026 0.29, 30 days later, 117, 0.33 and 0.17) and the outline counts of the image.
- `repro_test.py`: `prepare_trend.py` twice (same files), `validate_trend.py` again (7 of 7), `make_map.py` twice at 300, twice at 600 and twice at 1,200 dpi (byte-identical PNGs; `data/repro_log.json`).
- Looked at by eye: the whole page at 100 and 300 dpi, crops of the large picture, the key, a row of small pictures and the chart, a panel at 600 dpi, and crops of the label strip, the water outline and the large picture at 1,200 dpi.

## What went wrong on the way, and what was changed

- The first draft showed rainbow stripes instead of the land: the true-colour files are pixel-interleaved, and the ENVI copy was read as band-sequential. Seen at once in the draft; fixed with `-co INTERLEAVE=BSQ`, and check 6 now compares the true-colour squares of all 20 pictures with a second read.
- Check 5 failed on its first run: three of the 117 pictures (30 September 2025, 23 October 2025, 18 April 2026) have 3 or 4 single pixels with no value in the square. Those pixels had counted as "not water", which understated the share there. The share is now taken over the pictures that have a value; the number of pixels that were water every time went from 1,669 to 1,679.

## Limits

- The water is a rule on two bands at 10 m, not a measurement: edges are uncertain by a pixel; muddy, shallow or vegetated margins can be counted or missed (the small red islands and holes inside the water in some pictures show it). It is an area, not a depth or a volume.
- One picture a month hides what happens between. The series has day-to-day changes of up to 0.02 km2 (5 to 7 July 2026) and a rise of 0.07 km2 between 30 July and 4 August 2026; whether they are changes of the water or of how the rule sees it was not examined. No rainfall or water-level data was read, so no cause is given for the rise between March and April 2026.
- The first water date is the first clear picture: a cloudy picture of 11 May 2025 (12 % cloud in the zone, not used) already shows 0.31 km2.
- "Every time" means every one of the pictures that have a value at the pixel.
- The Agency's date (22 May 2025: filled, 1.5 million m3) is as written on its page; its volumes were not checked.

## Sources and credit

- Sentinel-2 Level-2A: "Contains modified Copernicus Sentinel data 2025-2026", through the Earth Search catalogue (https://earth-search.aws.element84.com/v1, collection sentinel-2-l2a) and the public sentinel-cogs archive, no login (details, URLs and SHA-256 of every file in the film package: `../../27_new_tool/Kalqoray_Dam_Package/downloads/s2/files.csv`).
- Hargeisa Water Agency, page "Largest Dam in Somaliland, Kalqoray, Reaches Full Capacity" (22 May 2025), saved in the film package (`downloads/pages/`). The title is quoted only here; the image and the post name no country or area.
- Made in Python 3.14 with numpy 2.3.5, matplotlib 3.10.8 and Pillow 13.0.0; GDAL 3.13.1 command-line tools (`gdal_translate`, `gdalinfo`, `gdaltransform`).

## Files

- `outputs/Kalqoray_Dam_Trend_Day29_Raster_v1.png` (300 dpi), `..._600dpi.png` (4.3 MB), `..._1200dpi.png` (14,400 x 16,800 px, 6.5 MB), `..._facebook.jpg` (1,755 x 2,048 px, quality 90), `Kalqoray_Dam_Trend_Key_numbers.json`.
- `Post_Day29_Kalqoray_Month_by_Month_LinkedIn.txt` (126 words before the credit line).
- Posting copies next to this folder: `../kalqoray_trend_linkedin maps/` (600 dpi PNG and the post) `../kalqoray_trend_facebook maps/` (JPEG) and `../kalqoray_trend_highres maps/` (the 1,200 dpi PNG, for print and zooming).
- `data/`: `panels.npz` (true-colour squares, water masks, counts of water and of pictures with a value), `picks.csv`, `trend_log.json`, `validation_log.json`, `repro_log.json`.
- `SOURCE_METADATA.json`: checksums, results, checks, limits.

## Reproduce

From this folder, with the series' Python (`../../.venv/bin/python`):

```
../../.venv/bin/python -I prepare_trend.py       # about 40 s, reads the film package's windows in place
../../.venv/bin/python -I validate_trend.py      # 40 s, 7 checks
../../.venv/bin/python -I make_map.py            # 300 dpi;  MAP_DPI=600 or MAP_DPI=1200 for the larger files (1200: about 3 s, 1.2 GB of memory)
../../.venv/bin/python -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py          # about 2 minutes
../../.venv/bin/python -I write_metadata.py
```

This needs the film package `../../27_new_tool/Kalqoray_Dam_Package/` with its `downloads/s2/` windows and `data/water_timeseries.csv`.

## Not done

- No second water product (Landsat, Sentinel-1 radar) and no comparison with the Agency's water levels.
- Display on LinkedIn and Facebook was not tried.
