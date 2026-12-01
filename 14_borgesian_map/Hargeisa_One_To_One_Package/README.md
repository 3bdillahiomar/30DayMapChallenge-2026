# Hargeisa down to one to one

Day 14: Borgesian map | #30DayMapChallenge 2026

## What this is

The theme is "a map so detailed it becomes the territory", after Borges' one-paragraph story *On Exactitude in Science* about a map made at the same scale as the empire it showed. This page shows one spot in Hargeisa seven times, each view ten times closer than the one before: 1:1,000,000, 1:100,000, 1:10,000, 1:1,000, 1:100, 1:10 and, across the bottom, 1:1. Everything drawn is a building outline from Google Open Buildings. As the scale grows the data thins out: 190,036 outlines, then 153,837, 3,059, 66, 3, 2, and at 1:1 a single corner. That corner is all the data has left at that size, which is the point: the map can reach the scale of the ground but has nothing more to say there.

Six versions. v6 (`make_map_v6.py`, the one in the posting folders) is v5 without the Esri credit line in the source band; the user asked for it to be removed. The background line now reads "Satellite images, lightened. The two widest views are Sentinel-2, ...". Esri's terms ask for its credit on or near the image, so that credit now lives only in `Post_Day14_LinkedIn.txt`: **post the image and the video with that text, or with another caption that carries the credit.** v5 (`make_map_v5.py`) is v4 with Esri World Imagery behind the five closest views (1:10,000 to 1:1); the two widest keep the Sentinel-2 image. The Esri picture is sampled at 60 cm, the finest the service has here, so roofs can be seen under the outlines at 1:10,000 and 1:1,000, the samples show as squares at 1:100, and by 1:10 a few samples fill the view. v4 (`make_map_v4.py`) is v3 centred on a different building, one whose outline is topologically clean (see "The spot"). v3 (`make_map_v3.py`) is v2 with the buildings drawn as outlines only, nothing filled in, so the satellite image shows through them; far away the line is hair-thin so the city does not clog. v2 (`make_map_v2.py`) lays a faint Sentinel-2 satellite image of 2 November 2026 behind the outlines: averaged to 40 m in the first view and shown pixel for pixel (10 m) in the others, so the squares that appear from 1:10,000 on are the satellite's own pixels, and by 1:10 the whole view lies inside one pixel. The image runs out of detail two views before the outlines do. v1 (`make_map.py`) has plain paper behind the outlines.

There is also a video, `outputs/Hargeisa_One_To_One_Day14_Borgesian_zoom_v5.mp4` (`make_animation_v5.py`, the same as `..._zoom_v4.mp4` without the Esri credit line at the bottom; v4 by `make_animation_v4.py`: the clean building, outline only, with the pictures handing over from Sentinel-2 at 40 m and 10 m to Esri at 3 m and 60 cm; `..._zoom_v3.mp4`, `..._zoom_v2.mp4` and `..._zoom.mp4` are earlier ones and are kept): the same journey as one continuous zoom, from 88.9 km across (the first view) to 28.2 cm across (the 1:1 view) at about 3.3 seconds for every tenfold, 24.25 seconds in all. It shows how wide the picture is on the ground and a scale bar, not a ratio, because a ratio means nothing on a screen; the closing frame says that printed 28 cm wide it is life size.

A teal frame in each view marks the next one. Beside each ratio a bar exactly 1 cm long says how much ground that centimetre covers. The 1:1 view carries a centimetre ruler and one sentence from Lewis Carroll's *Sylvie and Bruno Concluded* (1893), the idea Borges retold.

## The spot

The middle of Hargeisa's buildings is taken as the median easting and northing of the outline centres. v1 to v3 simply took the outline nearest to that point (26 m²). That outline overlaps its neighbour in the data, which showed as crossing lines at 1:100, so v4 uses a stricter rule (`prepare_data_v2.py`): the nearest outline to the middle that is a plain rectangle (four corners, angles 85 to 95 degrees, sides of 5 m or more, 40 to 400 m²), has a confidence of 0.80 or more, stands at least 1 m clear of every other outline, and has no crossing or touching outlines among those that reach into its 1:100 view. The 64th outline from the middle is the first that passes: 8.8 by 11.5 m, 101 m², confidence 0.83, 1.78 m from its nearest neighbour, 52 m from the middle and about 50 m from the first spot. Its corner nearest the middle is the centre of every view. It is still a rule, not a landmark: nothing about this building is special, and "clean" describes the outline in the data, not the real walls.

## Sources used

- Buildings: Google Open Buildings, the Hargeisa footprint file made for Day 3 from a shapefile supplied by the project owner (`../../03_polygons/Hargeisa_Buildings_Package/data/hargeisa_buildings.geojson.gz`, read by path). 190,035 footprints, EPSG:32638. The file carries no version, date or licence; the Day 3 README records what is known about them.
- Background (v2): Copernicus Sentinel-2C, L2A true-colour image (TCI), 2 November 2026, tiles 38PLR, 38PMR, 38PLS and 38PMS of one pass (cloud 0.000%, 0.098%, 0.091%, 1.114% in the catalogue). `fetch_sentinel.py` read two windows from the public `sentinel-cogs` bucket on AWS through the Earth Search catalogue on 2026-11-13, with no login: the native 10 m pixels of a 10 km square, and a 92 km square averaged to 40 m. They are in `downloads/sentinel2/` with the catalogue records and the commands used. Credit printed on the map: "contains modified Copernicus Sentinel data 2026". The Copernicus legal notice was not re-read. 28 October was tried first; its north-west tile is not in the catalogue, which left a 2 km gap at the top of the first view.
- Background of the close views (v5): Esri World Imagery, the public map service `server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer`, through its export operation, fetched by `fetch_esri.py` on 2026-11-15 with no login: a 1,008 m square at 0.60 m a pixel and, for the video, a 5,040 m square at 3 m a pixel, both centred on the corner. Credit line given by the service and printed on the map: "Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community". The service's metadata gives the imagery under the spot as Vantor "Vivid", source date 1 September 2023, source resolution 0.31 m; the service itself has real tiles only down to level 18 (0.589 m) here, and its export answered with a server error for anything finer than 0.6 m a pixel. Terms: Esri's page on static maps (read 2026-11-15) lists personal use, reports and academic publications as permitted with attribution on or near the image, and says commercial monetisation and resale need permission; it does not name social media. The pictures are Esri's and its licensors': the saved JPEGs in `downloads/esri_world_imagery/` are kept only so the map reproduces, and should not be passed on.
- The quotation and the dates (Carroll 1893, Borges 1946) are from the English Wikipedia article "On Exactitude in Science", which the project owner pasted into the session. The Borges story itself was not read.

Checksums are in `SOURCE_METADATA.json`.

## Contents

- `prepare_data.py` (the first spot) and `prepare_data_v2.py` (the clean building) (run with `python -I`; numpy only), `validate_spot.py` and `validate_spot_v2.py`, `make_map_v4.py` (v4; writes `Hargeisa_One_To_One_Panels_v4.csv` and `..._Key_numbers_v4.json`), `make_animation_v3.py`, `fetch_esri.py` (uses the network), `prepare_esri.py` (needs Pillow), `make_map_v5.py` (v5), `make_animation_v4.py`, `make_map_v6.py` (v6), `make_animation_v5.py`, `make_map.py` (v1; numpy and matplotlib; `MAP_DPI=600` for the big PNG; also writes the tables), `fetch_sentinel.py` (the only script that uses the network), `prepare_sentinel.py` (needs the GDAL command-line tools), `make_map_v2.py` (v2), `make_map_v3.py` (v3), `make_animation.py` and `make_animation_v2.py` (the zoom videos; also needs imageio-ffmpeg, which bundles the encoder; `PREVIEW=1` draws only the key frames) and `check_video.py`, `validate_spot.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day14_LinkedIn.txt` (with the Sentinel-2 and Esri credits), `Post_Day14_LinkedIn_v2_sentinel_only.txt`, `Post_Day14_LinkedIn_v1.txt`, `SOURCE_METADATA.json`.
- `outputs/Hargeisa_One_To_One_Day14_Borgesian_v6.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), the same three files as `_v5`, `_v4`, `_v3`, `_v2` and `_v1`, `Hargeisa_One_To_One_Panels.csv`, `Hargeisa_One_To_One_Key_numbers.json`; the videos `..._zoom_v5.mp4`, `..._zoom_v4.mp4`, `..._zoom_v3.mp4`, `..._zoom_v2.mp4` and `..._zoom.mp4` (1080 x 1350 px, 24 frames a second, H.264, 582 frames) with its last frame, key-frame sheet, decoded-frame sheet, key numbers and `video_check.txt`.
- `data/` (the outlines re-centred on the corner, the Sentinel-2 and Esri pictures as arrays, and the logs), `downloads/sentinel2/` and `downloads/esri_world_imagery/`.
- Posting copies: `../hargeisa_one_to_one_linkedin maps/` (600 dpi PNG, the video and the post text) and `../hargeisa_one_to_one_facebook maps/` (JPEG and the video).

## Interpretation limits

- The ratios are true only when the page is printed 12 inches (30.48 cm) wide. On a screen they are whatever the screen makes them; the 1 cm bars and the ruler shrink or grow with the image.
- The outlines are a model's tracing from satellite images. In the copy used every corner is rounded to 10 cm (the file header says so, and all 1,049,217 coordinates were tested). So at 1:10 and 1:1 the picture shows the precision of the file, not the wall: the real corner may be somewhere else by more than the width of the 1:1 view. How far the outlines are from the real walls was not measured.
- The 10 cm rounding belongs to this copy of the data, written when the Day 3 file was made. It is not a statement about Google's original files.
- UTM grid metres are used as they are. At Hargeisa they differ from distances on the ground by about 0.05%, which is 0.1 mm across the 1:1 view.
- v1 to v3 only: the outline just below the red one at 1:100 and 1:10 is a second footprint that crosses it; that overlap is in the data. v4 avoids it by choosing another building.
- v5: three things from three moments are laid over each other: outlines with no date, an Esri picture whose source is a satellite image of 1 September 2023, and a Sentinel-2 image of 2 November 2026. A building put up or taken down between them will not line up. In the 1:1,000 view the outlines sit on the roofs to the eye; this was looked at, not measured.
- v5: the Esri picture is lightened less than the Sentinel-2 one, but its colours are still not the colours of the ground. The squares in the close views are 60 cm samples made by Esri's server, not the pixels of the original satellite image.
- v2: the background is one pass on one morning, lightened and partly desaturated, so its colours are not the colours of the ground. The outlines and the image come from different years and were not lined up against each other; where an outline sits on a pixel that does not look like a roof, either may be off.
- At 1:1,000,000 the city is a grey smudge because each building is far smaller than a pixel.
- One footprint is stored in two parts and 99 parts have holes; only outer rings are drawn.

## Check

`validate_spot.py` (results in `data/validation_log.json`):

- The middle, the building and the corner were found again with separate code (a plain loop over the raw file): the same.
- All 1,049,217 coordinates in the raw file are whole numbers of decimetres.
- Each view's ground width follows from its size on the page (3.5 in views, an 11.1 in strip): 88.9 km down to 28.2 cm, and 1 cm of page is 10 km down to 1 cm.
- For the three closest views the outlines were tested against the view edge by edge: 3, 2 and 1 really reach into them, the numbers drawn.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (three files compared each time); `prepare_data.py` run twice gave an identical data file; the Facebook JPEG was made twice with identical bytes.

## Reproduce

```bash
python3 -I prepare_data.py
python3 -I validate_spot.py
python3 -I make_map.py            # v1 and the tables
MAP_DPI=600 python3 -I make_map.py
python3 -I prepare_sentinel.py    # reads the saved windows in downloads/sentinel2/ (fetch_sentinel.py made them and will not replace them)
python3 -I make_map_v2.py         # v2
MAP_DPI=600 python3 -I make_map_v2.py
python3 -I make_map_v3.py         # v3, outline only
MAP_DPI=600 python3 -I make_map_v3.py
python3 -I make_animation_v2.py   # the zoom video on the first spot, outline only, about 50 s
python3 -I prepare_data_v2.py     # the clean building
python3 -I validate_spot_v2.py
python3 -I make_map_v4.py         # v4
MAP_DPI=600 python3 -I make_map_v4.py
python3 -I make_animation_v3.py   # the zoom video on the clean building
python3 -I prepare_esri.py        # reads the saved pictures in downloads/esri_world_imagery/ (fetch_esri.py made them and will not replace them)
python3 -I make_map_v5.py         # v5
MAP_DPI=600 python3 -I make_map_v5.py
python3 -I make_animation_v4.py   # the zoom video with the Esri pictures
python3 -I make_map_v6.py         # v6: no Esri credit line on the image
MAP_DPI=600 python3 -I make_map_v6.py
python3 -I make_animation_v5.py   # the video without that line
python3 -I check_video.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

v6 and video v5 (2026-11-15): the user asked for the Esri line at the bottom to be removed. It was removed from the image and the video. So that the source list does not say the close views are Sentinel-2, the background line now says "satellite images" and names Sentinel-2 only for the two widest views. The Esri credit stays in the post text, and the user was told it has to go with the image.

v5 and video v4 (2026-11-15): the user asked whether an Esri basemap is allowed and then to add it. The first requests, at 30 cm a pixel, all came back as server errors; probing showed the service has nothing finer than level 18 (about 0.6 m) at Hargeisa, so the pictures were fetched at 0.6 m and 3 m. Sentinel-2 was kept for the two widest views as agreed.

v4 and video v3 (2026-11-15): the user asked why this area was chosen and for a polygon that is topologically correct. The first building was simply the nearest to the middle and happened to overlap its neighbour. The first stricter rule (rectangle, confidence, 1 m clear) picked a clean building whose neighbours still crossed each other in the 1:100 view, so a rule about the neighbours in that view was added. The user also asked whether an Esri basemap may be used; see the reply in the session (Esri's static-map terms list personal use with attribution; not added here).

v3 and video v2 (2026-11-15): the user asked for the building polygons with no brush (QGIS's name for no fill). Outlines only; the line is thinner the further away. In the first view the city is now a dark knot of overlapping hair lines instead of a grey smudge.

Video (2026-11-15): the user asked for an animation like the Day 4 one. It reuses the still's data, colours and closing sentence. The image behind switches from the 40 m average to the 10 m pixels between 9.8 and 8 km across with a cross-fade, and the outlines change from solid ink to pale shapes with an edge between 2 km and 200 m across, so nothing pops. The MP4 was not compared byte for byte over two runs; the check is that its last decoded frame matches the frame the script drew (mean difference 1.85 of 255).

v2 (2026-11-13): the user asked for a small Sentinel background. The image is kept faint so the outlines stay the subject, and it is shown without smoothing because its pixels turning into squares is the same story as the outlines thinning out. The first fetch used 28 October and left a gap at the top of the first view; those files were removed and 2 November, which has all four tiles, was fetched instead.

The user chose the cream theme and pasted the Wikipedia article on the Borges story. The Carroll sentence on the 1:1 view was first written without its opening "So"; it was corrected to the sentence as printed. The first run stopped because one footprint is a MultiPolygon; the reader now takes one outline per part.
