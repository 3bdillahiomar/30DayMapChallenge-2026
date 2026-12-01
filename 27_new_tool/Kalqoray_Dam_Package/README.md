# The water behind the Kalqoray dam

An extra film of the Day 27 theme | #30DayMapChallenge 2026 | Version 1 | Sentinel-2, 2024-2026

The user asked for a water-body area of Somaliland "like Dacar Budhuq". The satellite record showed almost no water at any of the three places called Dacar Budhuq (see `../Somaliland_Water_Daalo_Package/`, the finder map and `data/water_bodies.csv`). The user then chose the Kalqoray dam and Sentinel-2. The approved Hargeisa climb (`../Relief_Rayshader_Package/`) and its posting folders are untouched.

## What this is

A film of 19.27 seconds (30 frames a second, 1080 x 1350 px, H.264, no sound, 3.5 MB): the land round the Kalqoray dam, 3 x 3 km, as a 3D model with the Sentinel-2 true-colour picture of each date draped on it, the date and the water area in the picture, and below it a chart of the water area of the dam from September 2024 to November 2026 with a marker at that date. The camera swings slowly from 35 degrees west of south to 35 degrees east of south. 124 dates, each two pictures drawn (at 15 a second; every picture is shown twice), four for the dates of the filling; two dry dates at the start. No country or area is named on the picture or in the post (the user's standing wish); the film names only the dam, Hargeisa and the Hargeisa Water Agency, and `film_frames.R` stops if a text names a country or area.

**The numbers** (zone of 1.5 km round the reservoir, Sentinel-2 pictures with no cloud over the dam):
- **Empty until spring 2025.** 70 clear pictures from 2 January 2024 to 26 April 2025 show an empty basin (largest water area in the zone 0.002 km²).
- **13 May 2025: 0.29 km² of water**, the first picture with water. The Hargeisa Water Agency announced the successful filling on 22 May 2025 (nine days later; its page gives 1.5 million m³). The largest area is 0.30 km² on 16 May 2025.
- **Since then 0.18 to 0.30 km².** The lowest is 0.18 km² on 17 March 2026; on 8 April 2026 it is back to 0.29 km² (22 days later). The last picture, 27 November 2026, shows 0.22 km². The water falls over the dry months and rises with the rains.
- The water is **muddy brown in May 2025 and green from the second half of 2025** (seen in the pictures; the cause was not examined).
- The dam centre is at 44.010 E, 9.776 N (the middle of the pixels that are water in half of the clear pictures), **24.8 km from Hargeisa**; the Agency says "about 25 km north". The Agency calls it the largest dam in Somaliland (this is not written on the picture or in the post) and gives the inauguration as 4 September 2025; the Agency funded it ($4.3 million of $5 million, its inauguration page).

## How it was made (low CPU)

- **Finding the dam**: the OpenStreetMap place search names only a hill called Kalqoray; the data server (Overpass) was down all day. The dam was found in the Day 29 Sentinel-2 data: the scene classification found water on 11 January 2026 in 222 cells in one place 24 km north of Hargeisa.
- `search_s2.py`: the Earth Search catalogue (no login) lists 263 Sentinel-2 Level-2A scenes of tile 38PLR over the dam from 2 January 2024 to 27 November 2026.
- `fetch_s2_windows.py`: of these, the 237 with 40 per cent cloud or less over the whole scene are read as a window of 8 x 8 km (800 x 800 pixels of 10 m; edges on the tile's grid): green (B03), near infrared (B08), the scene classification and, for the film dates, the true-colour picture (TCI). About 250 MB come over the network.
- `fetch_dem.py`: the two Copernicus GLO-30 tiles (N09 E043, N09 E044), cut to the same window and grid at 10 m with `gdalwarp` (bilinear).
- `prepare_water.py`: the water of every scene and the film dates.
  - **Water** = near-infrared reflectance below 0.15 (dry ground there is 0.35 or more) and NDWI = (green - near infrared) / (green + near infrared) above -0.05, inside a square of 1.5 km round the reservoir. The scene classification's own water class is not used: on 6 January 2026 it marks 16 pixels where the rule finds more than 2,000.
  - **Clear** = no more than 5 per cent of the zone is cloud, shadow or thin cirrus in the classification and every pixel is valid: 189 of 237 scenes. **Suspect** = a clear scene whose water is below 0.75 times that of both neighbours (above 0.05 km²): 2 scenes (13 and 20 September 2025: thin cloud that the classification missed, seen in the pictures). Used: 187. Film dates: 124.
- `film_frames.R`: the shadows are computed once and baked into the texture (`ray_shade`, `ambient_shade`); every picture is drawn by the software renderer of rayshader (rayvertex): no ray tracing, no window, one core at low priority. 289 pictures took about 15 minutes. The elevation model and the picture are drawn smoothed to 6.7 m cells (from 30 m and 10 m); heights are drawn 6 times too high. The page (title, date, chart, credits) is drawn in R with ragg. Fonts: DejaVu Sans, as on the other maps.
- `encode_video.py` (libx264, crf 18, yuv420p; every picture twice), `check_video.py`, `package_outputs.py`, `repro_film.py`, `write_metadata.py`.

## Sources used

- **Copernicus Sentinel-2 Level-2A** (tile 38PLR, 237 scenes, `downloads/s2/files.csv` with SHA-256 and address of every file; `downloads/stac/search.json` is the catalogue's answer). Credit: contains modified Copernicus Sentinel data 2024-2026.
- **Copernicus GLO-30 DEM**, tiles N09 E043 and N09 E044 (`downloads/copernicus_dem/tiles.csv`). Credit as on the other Day 27 maps. The model dates from before the dam: it has no dam wall and no bed under the water.
- **Hargeisa Water Agency**, two pages read on 28 November 2026 (`downloads/pages/`): "Largest Dam in Somaliland, Kalqoray, Reaches Full Capacity" (22 May 2025: filled to its maximum, 1.5 million m³) and "The inauguration of the Kalqoray Dam" (inauguration on 4 September 2025; page dated 27 October 2025). The figure of 1.8 million m³ (a later reassessment) and "about 25 km north of Hargeisa" come from search summaries of other agency pages and press reports and are not used on the picture.

## Contents

- Scripts: `search_s2.py`, `fetch_s2_windows.py`, `fetch_dem.py`, `prepare_water.py`, `validate_water.py`, `film_frames.R`, `encode_video.py`, `check_video.py`, `check_post_numbers.py`, `package_outputs.py`, `repro_film.py`, `write_metadata.py`, `requirements.txt`, `Post_Kalqoray_Dam_Film_LinkedIn.txt` (124 words before the credit line), `SOURCE_METADATA.json`.
- `outputs/Kalqoray_Dam_Film_v1.mp4`, `_keyframes.png`, four stills (`Kalqoray_still_*.png`), `video_check.txt`.
- `data/`: `water_timeseries.csv` (every scene: date, platform, cloud, water area in the zone and in the window, clear, suspect, used), `film_dates.csv`, `film_plan.csv`, `water_frequency.npy`, `dem_10m_s2grid.tif`, the logs and checks. `frames/` (the 289 pictures, 137 MB), `downloads/` (756 MB).
- Posting copies: `../kalqoray_dam_linkedin maps/` (the MP4 and the post text) and `../kalqoray_dam_facebook maps/` (the MP4).

## Interpretation limits

- The water area is measured with a rule on 10 m pixels inside a 1.5 km square: edges are uncertain by a pixel, and shallow or muddy margins may be counted or missed. It is an area, not a volume or a depth; the Agency's volumes were not checked. Nothing here is a measurement of the water level.
- A first rule (NDWI above 0.1) missed the reservoir on three dates in July-August 2026, when its water was olive green: the near infrared stays dark but NDWI falls to 0.05-0.12. The rule above replaced it (see the process note). Green or turbid water could still be missed on a date with very different colour; the sensitivity check below shows that the series does not change much with the limits.
- 48 of the 237 scenes have cloud over the dam and are not used; there are gaps of a few weeks in the chart where several pictures in a row were cloudy. Between the dates the chart line is straight.
- The film shows dates, not a continuous record: one picture every 5 to 10 days on average.
- The elevation model is older than the dam; the water appears on a nearly flat part of the valley (the model under the reservoir has a spread of 1.3 m), and the dam wall is only in the draped picture.
- The colours of the satellite pictures are the product's true-colour (TCI) rendering: bright and pale in the desert, with sun and haze differences between dates; the baked light (35 degrees up, one lamp) is chosen to show form and is not the sun of the day.

## Checks

Done:

- `validate_water.py`, 7 checks, all passed (`data/validation_log.json`): (1) 838 files equal their SHA-256 and five catalogue records asked again are unchanged; (2) six scenes read again from the archive (12 windows) are pixel for pixel identical; (3) the water pixels of the zone counted again WITHOUT division (integer arithmetic) equal the series in all 237 scenes; (4) the scene classification's own water pixels in the zone are found by the rule: 12,417 of 12,420; (5) sensitivity on 40 scenes: the area with NDWI above -0.15, above 0.05 or near infrared below 0.25 is within 5 per cent of the rule in the median scene (ratios 1.03, 0.96, 1.02); (6) 70 dry used scenes before May 2025 (each under 0.01 km²), the first wet scene is 13 May 2025, in the same month as the Agency's date; (7) the film plan has 289 pictures with the dates in order and the right number of pictures for each date.
- The pictures: true-colour windows with the water outline were looked at for 13 dates (dry basin, filling, the largest, the smallest, the green water of July-August 2026 and the five suspect or cloudy dates): the outline follows the water, the dry basin has none.
- `check_video.py`, 11 checks, all passed (`outputs/video_check.txt`): H.264, yuv420p, 1080 x 1350, 30 fps, 578 frames, 19.27 s, no sound; six decoded key pictures within 2.1 of 255 of the drawn ones; the two frames of every picture alike; the largest change between pictures is 3.8 (mean 0.7), no jumps; the last frame is the last date.
- `check_post_numbers.py` recomputes every number of the post (70 pictures, 26 April, 13 May, 0.29, nine days, 0.18 to 0.30, March 2026, three weeks, 25 km) from the tables and the Agency page.
- `repro_film.py` (`data/repro_log.json`): two runs of `prepare_water.py` gave identical files; five pictures drawn again (1, 27, 144, 165, 289) and the MP4 encoded again are byte-identical to the first.
- Stills of the film were looked at (key pictures and full-size pictures of 17 March 2026).

Not done:

- No ground or second satellite measurement of the water (Landsat, Sentinel-1 radar); no level, volume or depth.
- The cause of the colour changes (sediment, algae, vegetation) was not examined.
- The film was not watched playing; how it displays on LinkedIn and Facebook or on a phone was not checked.
- The catalogue search used a scene-level cloud limit (80 per cent, then 40 per cent for reading): dates with a clear view over the dam but a cloudy scene are missing.

## Reproduce

```bash
python3 -I search_s2.py                      # network
python3 -I fetch_s2_windows.py green nir scl # network, about 10 minutes
python3 -I fetch_dem.py N09_E043 N09_E044    # network
../../.venv/bin/python -I prepare_water.py
ONLY=1 FRAMES_OUT=/some/folder ../../.r-env/bin/Rscript --vanilla film_frames.R   # writes data/film_plan.csv (a test picture)
python3 -I fetch_s2_windows.py visual        # network: true-colour windows of the film dates
../../.venv/bin/python -I validate_water.py  # network
nice -n 19 ../../.r-env/bin/Rscript --vanilla film_frames.R   # about 15 minutes, one core
../../.venv/bin/python -I encode_video.py
../../.venv/bin/python -I check_video.py
../../.venv/bin/python -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_film.py      # about 3 minutes
../../.venv/bin/python -I write_metadata.py
```

## Process note

- The first water rule (NDWI above 0.1) gave five "dips" in the series. Looking at the true-colour pictures of those dates showed two kinds: thin cloud that the scene classification missed (13 and 20 September 2025), and a reservoir full of olive-green water that the rule did not see (7 and 27 July, 16 August 2026). The rule was changed to a near-infrared limit with a low NDWI limit, the series, the checks and the 50 pictures already drawn were redone (the old pictures were removed), and the film now includes those three dates.
- The scene classification's water class was tried first and dropped: it missed nearly all of the water.
- The first version of the picture said "the largest dam in Somaliland" in its subtitle and the post ended with #Somaliland, against the user's standing wish not to name countries or areas on images and posts. The text, the hashtag and a check for it were changed and all 289 pictures were drawn again (a third time).
- The wording of the post was cut three times to stay near 120 words.
