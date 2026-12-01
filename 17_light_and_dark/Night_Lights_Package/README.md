# The Horn of Africa at night

Day 17: Light & dark | #30DayMapChallenge 2026

## What this is

The theme reads "Play with visual effects. What can you map with just light and shadows?" This map is nothing but light on dark: the lights a NASA satellite recorded over the Horn of Africa on six nights around the new moon of November 2026, combined into one picture and drawn in gold on a near-black page. The land is one shade lighter than the sea, the coast and the country boundary lines are drawn dimly, and 23 lights carry the name of their town. No statistics are printed on the image.

## Sources used

- Night pictures: NASA Global Imagery Browse Services (GIBS), layer `VIIRS_NOAA20_DayNightBand_At_Sensor_Radiance`, "At Sensor Radiance (Day/Night Band, VIIRS, NOAA-20)". One picture for each of the six days NASA files as 2026-11-07 to 2026-11-12, fetched on 2026-11-15 on the service's own 500 m grid (0.00439453125 degrees to a pixel, about 490 m here), 3152 x 3651 pixels each. No login.
- What the grey tones mean: NASA's colour map for the layer (`downloads/nasa_gibs/colormap/`). Each of its 180 tones stands for a range of radiance in nW/(cm² sr), from "0 to 0.1" up to "38.2 or more". The scale is top-coded: the middles of the large cities are all "38.2 or more".
- NASA's terms as read on the GIBS documentation page on 2026-11-15: "NASA promotes full and open sharing of data", and it asks users to add this acknowledgment: "We acknowledge the use of imagery provided by services from NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS)." The sentence is in the post text; the image says "NASA (GIBS)".
- Coast, land, boundary lines, town names and the two sea names: Natural Earth 1:10m (countries 5.1.1, boundary lines 5.1.0, populated places 5.1.2, marine areas 5.1.0), the files downloaded for Days 12 and 15, read by path. Natural Earth is public domain as its terms are generally known; they were not re-read.

Checksums are in `SOURCE_METADATA.json`.

## Method

- Each pixel's grey tone is turned back into radiance with NASA's colour map (the middle of the tone's range; 38.2 for the top tone).
- Each pixel then gets the median of its six nights (the mean of the two middle values). A light seen on one or two nights only (a fire, a boat, lightning) drops out, and so does a cloud that hides a town on one or two nights.
- The picture is not reprojected. Its pixels stay on NASA's longitude-latitude grid, stretched so that the scale is true north-south everywhere and east-west at 5.6 N.
- For display only: radiance is drawn on a logarithmic scale from 0.5 (drawn dark; the darkest sea and empty land read 0.1 to 0.35) to 38.2; every light is widened by two pixels (about 1 km) on every side and softened; and a soft glow about 7 pixels (3.5 km) wide is added, strongest around the large cities.
- Town names are Natural Earth's places, printed in their common English spelling. Natural Earth's points lie up to 7 km from the lights, so each name is put beside the middle of the light found within 10 km of its point. A name is drawn only if there is a light.

## Contents

- `fetch_night.py` (the only script that uses the network; it refuses to overwrite its download), `prepare_data.py` (numpy, Pillow and the GDAL command-line tools), `validate_night.py`, `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day17_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Night_Lights_Day17_LightDark_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Night_Lights_Places.csv` (every Natural Earth place in the window with the light found there, night by night), `Night_Lights_Key_numbers.json`.
- `data/` (the combined picture, land, lines, places, logs) and `downloads/nasa_gibs/` (the six pictures, the colour map, one check tile, each with its request).
- Posting copies: `../night_lights_linkedin maps/` (600 dpi PNG and the post text) and `../night_lights_facebook maps/` (JPEG).

## Interpretation limits

- The lights on the map are wider than the lights on the ground (widened, softened, with a glow), and the brightness is stretched. The map shows where it is lit and roughly how brightly, not amounts.
- It is "at-sensor" radiance: what reached the satellite, not corrected for cloud, haze or viewing angle. A town under cloud on three or more of the six nights comes out dimmer than it is. Garowe, for example, read 35, 0.7, 9, 38, 38 and 1 on the six nights and is drawn at 20.
- The scale stops at 38.2: all city centres brighter than that look the same.
- The satellite passes in the small hours, around half past one (known from its orbit, not checked in the data). Many lights are off at that hour, so dark does not mean empty or without electricity.
- A light is anything that shines upward on most of the six nights: mostly towns, but also ports, airports, camps and ships at anchor. Lights without a name on the map were not identified. One of them is about 200 km out at sea near 48.5 E, 3.2 N, bright on five of the six nights: a ship or a platform, not identified.
- NASA files each picture under a day. Whether the picture filed under 7 November is the pass of the small hours of the 7th or of the 8th local time was not checked. The new moon was worked out from the average length of the lunar month (about 9 November, good to half a day).
- The 23 names are my choice of the larger lights; many lit towns carry no name. Two of the twenty most populous Natural Earth places in the window (Jamaame and Assab) show no light of 1 nW/(cm² sr) or more within 10 km.
- Boundary lines are Natural Earth's. Lines it classes as disputed or indefinite are dashed; the image says nothing about them in words.
- East-west distances are drawn up to 2.3% too long at the top of the map (13.5 N) and 0.4% too short at the bottom. North is straight up everywhere.

## Check

`validate_night.py` (results in `data/validation_log.json`) and the asserts inside the scripts:

- Nothing was resampled on the way: every pixel of all six pictures holds one of the 180 tones of NASA's colour map, and one tile of the same layer fetched through the service's tile route holds exactly the same tones in the same 262,144 pixels (one pixel off, only 88% would match).
- The median was worked out a second way (Pillow's getpixel, a colour map parsed again, Python's statistics module) for 700 pixels, 100 of them lit: the largest difference is 0.000003.
- The lights are where the towns are: 18 of the 20 most populous Natural Earth places have a light within 10 km. Mirrored or shifted by 50 km the picture would give 2 to 5.
- The title block is tested to lie over open, dark sea; every name is tested to have a light.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (three files each time); `prepare_data.py` run twice gave identical data; the Facebook JPEG was made twice with identical bytes.
- The 300 dpi PNG was looked at whole and in full-size crops (the north, the title block, the Jijiga area), a 600 dpi crop was looked at, and the Facebook JPEG was opened.

Not checked: the pass time and the dating of the pictures (see above), what the unnamed lights are, NASA's terms beyond the page quoted, and how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_night.py        # network; stops if downloads/nasa_gibs/ exists
python3 -I prepare_data.py
python3 -I validate_night.py
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

Proposed on 15 November 2026 after a test of six nights over Somaliland; the user answered "go day 17 for this ... make it now". Two ways of combining the nights were compared: the median, and the second-brightest night of the six. The second keeps towns that were under cloud on most nights at full brightness, but it also keeps the stripes at the edges of the satellite's swaths, so the median was used. A first try of the test request failed because the service refuses a URL-encoded slash in `FORMAT=image/png`.
