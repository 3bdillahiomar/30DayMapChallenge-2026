# The sea floor off the Horn of Africa

Day 15: Inside out | #30DayMapChallenge 2026

## What this is

The theme reads "Inside out, upside down. Something on this map is not quite right." Most maps of this series coloured the land and left the sea blank. This one does the opposite: the sea carries the colour, in seven depth bands from the shore to 5,000 m and deeper, and the land is left as the blank window colour with only its coastline. The legend, the scale bar and the north arrow sit on the empty land, and the only names on the map are names of the sea. North is still at the top; the "upside down" half of the theme was not used.

No statistics are printed on the image. The area of each band is in `outputs/Sea_Floor_Depth_Bands.csv`: of the 4.01 million km² of sea in the window, 40.5% is in the 4,000 to 5,000 m band and 11.9% is 5,000 m or deeper.

There is also a short film of the same map (15.5 seconds, MP4) that ends on the Gulf of Aden: see "The film".

## Sources used

- Depth: Natural Earth 1:10m bathymetry 4.1.0 (`ne_10m_bathymetry_all.zip`, downloaded on 2026-11-15 from naciscdn.org): twelve layers of nested polygons, one per depth (0, 200, 1,000, 2,000 ... 10,000 m). Seven reach this window; nothing here is 6,000 m deep in this data. Natural Earth's own note (read from the file): "Created from SRTM Plus. The minus 200 meter bathymetry layer is buffered slightly around all coastlines to avoid coastline overlaps. Isobaths surrounding islands, seamounts, and near other steep slopes received considerable manual generalization to improve legibility."
- Sea names: Natural Earth 1:10m marine areas 5.1.0 (`ne_10m_geography_marine_polys.zip`, same day). The three names drawn (Gulf of Aden, Arabian Sea, Indian Ocean) are Natural Earth's; the points where they sit were typed by hand and checked to lie inside the area of that name.
- Coast: the outline of Natural Earth 1:10m countries 5.1.1, the file downloaded for the Day 12 East Africa map and read by path. Only the coastline is drawn; no boundary between countries appears.
- Close-up in the film only: ETOPO 2022 (NOAA National Centers for Environmental Information), the 30 arc-second "surface" grid, heights in metres relative to the EGM2008 geoid, about 0.9 km between values here. The box 40.5 to 53.5 E, 6.5 to 17.5 N was fetched on 2026-11-15 from NOAA's THREDDS server through its coverage service (the request is in `downloads/etopo2022/gulf_of_aden_30s/request.txt`; a second request returned the same bytes). NOAA's product page (read the same day) describes ETOPO as a model that "integrates topography, bathymetry, and shoreline data from regional and global datasets" and asks for this citation: NOAA National Centers for Environmental Information. 2022: ETOPO 2022 15 Arc-Second Global Relief Model. NOAA National Centers for Environmental Information. DOI: 10.25921/fd45-gt74. Accessed 15 November 2026. No terms of use are stated on that page and none were found.
- Natural Earth is public domain as its terms are generally known; they were not re-read in this session.

Checksums are in `SOURCE_METADATA.json`. The grid used for the Day 7 Berbera map (NOAA ETOPO1, from NOAA's ERDDAP servers) could not be fetched: those servers did not answer on 12 or 15 November. NOAA's product page now lists ETOPO1 as deprecated. Its current model, ETOPO 2022, is on another NOAA server and is what the film's close-up uses. The still is unchanged and uses Natural Earth only.

## The film

`outputs/Sea_Floor_Day15_InsideOut_zoom_v1.mp4`: 1080 x 1350 px, 24 frames a second, 372 frames (15.5 s), H.264, 1.6 MB. Four parts:

1. An ordinary map for one second: the land shaded in one flat tone (it shows no data), the sea empty.
2. Inside out: the land empties while the whole sea takes the palest colour; then everything deeper than 200 m turns a shade darker, then everything deeper than 1,000 m, and so on to 5,000 m. The Natural Earth layers are nested in exactly this way, so every moment of the filling is a true picture of them. Words on the empty land say how deep the filling has got.
3. The picture moves in on the Gulf of Aden, from 2,560 km across to 1,050 km (2.4 times closer), towards one fixed point.
4. In the close-up the same seven bands are redrawn from ETOPO 2022, which fades in over the Natural Earth bands. A note on the empty land says so, and the source lines say it from the first frame.

The close-up is centred east-west on Natural Earth's "Gulf of Aden" area (954 km wide). North-south it could not be centred, because the grid of the still ends 184 km north of that area; the top edge of the close-up is the top of the grid. About two thirds of the close-up is land, left blank.

How the two sources compare inside the close-up (`data/zoom_log.json`): 83.7% of the sea is in the same band in both and 99.8% in the same or the neighbouring band. Where they differ, ETOPO 2022 is nearly always the deeper one.

## Contents

- For the still: `prepare_data.py` (run with `python -I`; needs numpy and the GDAL command-line tools), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `validate_depth.py`.
- For the film: `fetch_etopo.py` and `fetch_etopo_check.py` (the only scripts that use the network; each refuses to overwrite its download), `prepare_zoom.py`, `validate_zoom.py`, `make_animation.py` (needs Pillow and imageio-ffmpeg as well), `check_video.py`.
- For both: `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`, `Post_Day15_LinkedIn_v2.txt` (the current post text, which covers the film) and `Post_Day15_LinkedIn.txt` (the first one, for the image alone).
- `outputs/`: `Sea_Floor_Day15_InsideOut_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Sea_Floor_Depth_Bands.csv`, `Sea_Floor_Key_numbers.json`; the MP4 with its last frame, a sheet of key frames, a sheet of frames decoded back from the MP4, `video_check.txt` and `..._zoom_v1_Key_numbers.json`.
- `data/` (the 500 m grid of depth bands, the coast line, the close-up grid and the logs), `downloads/natural_earth/` and `downloads/etopo2022/`.
- Posting copies: `../sea_floor_linkedin maps/` (600 dpi PNG, the MP4 and the post text) and `../sea_floor_facebook maps/` (JPEG and the MP4).

## Interpretation limits

- These are drawn depth bands, not soundings: made from a global sea-floor model and smoothed by hand, by Natural Earth's own description. Much of the deep-sea detail in such models comes from satellite measurements of the sea surface, not from ships. Not for navigation.
- The 0 to 200 m band is widened slightly along every coast in the source, so the width of the pale strip along the shore says nothing reliable about how wide the shallow shelf is.
- Seven bands only: 4,000 to 5,000 m is one colour, however the floor varies inside it. Small seamounts and ridges are generalised away or exaggerated.
- The depth layers and the country outlines come from different Natural Earth versions: 97 km² of the window is sea in one and land in the other, and 74 km² is neither. The coast line drawn is the countries' one.
- "Land, left blank" is everything the depth layers do not cover, including islands.
- The projection is equal-area (Lambert azimuthal, centred 49.5 E, 6 N); straight up is true north only near 49.5 E, and the north arrow at the left edge is about 2 degrees off.
- The film's close-up is a second model, not a closer look at the same data. It is finer and newer, but it has not been checked against soundings either.
- In the close-up the land is still the land of the still. 2,373 km² of its sea is land in ETOPO 2022 (drawn in the shallowest band) and 2,009 km² of its land is below sea level in ETOPO 2022 (left blank).
- Sea-floor models disagree with each other near this coast. From the Berbera piers the sea first reaches 1,000 m after 33 km in ETOPO1 (the model behind the Day 7 map), after 21 km in ETOPO 2022 and after 36 km in the Natural Earth bands (`data/zoom_validation_log.json`). The figure on the Day 7 map is the older model's, not a measured distance.

## Check

The still, `validate_depth.py` (results in `data/validation_log.json`):

- 600 random cells were tested by another route: each cell centre was converted back to longitude and latitude and the original Natural Earth layers (not clipped, not projected) were asked which of them contain the point. All 600 give the same band as the grid (219 of them land).
- The layers are nested as Natural Earth says: no cell of a deeper layer lies outside the next shallower one.
- Each of the three name points lies inside the Natural Earth marine area of that name; the legend, scale bar and north arrow are tested to lie over land when the map is drawn.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (three files compared each time); `prepare_data.py` run twice gave an identical data file; the Facebook JPEG was made twice with identical bytes.

The film, `validate_zoom.py` (`data/zoom_validation_log.json`) and `check_video.py` (`outputs/video_check.txt`):

- 600 random sea cells of the close-up: the band worked out again from the raw downloaded values, with an interpolation written separately, is the stored band in all 600.
- The downloaded piece is in the right place. Three blocks of 121 values fetched through the server's other service (OPeNDAP), which gives every value with its latitude and longitude, are the same numbers in the same cells; one cell off in any direction they would differ by 9 m to 451 m. And ETOPO's land and sea fit the Natural Earth grid best with no shift at all (they differ in 0.40% of 307,125 cells compared).
- The words drawn over the map are tested to lie over land (the depth words in the wide view, the note in the close-up).
- The MP4 is H.264, yuv420p, 1080 x 1350 px, 24 frames a second, 372 frames, 15.5 s; its last decoded frame matches the frame the script drew (mean difference 1.6 of 255). Eight frames decoded from the file were looked at as a sheet and three at full size.
- `prepare_zoom.py` and `make_animation.py` run a second time gave byte-identical files, the MP4 included.
- The film was not played here: it was checked as decoded frames only.

## Reproduce

```bash
python3 -I prepare_data.py
python3 -I validate_depth.py
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
# the film; the two fetch scripts need the network and stop if their download folder exists
python3 -I fetch_etopo.py
python3 -I fetch_etopo_check.py
python3 -I prepare_zoom.py
python3 -I validate_zoom.py
python3 -I make_animation.py
python3 -I check_video.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user approved the plan and chose the cream theme. The first draft of the post said the shelf along the coast is narrow; that was cut when the source note showed the 200 m band is widened along coasts, so the data cannot support it. It also said every map of the series left the sea blank, which is not true of the Day 7 Berbera sea map; it now says "maps usually".

Later the same day the user asked for "a good animation" that zooms to the Gulf of Aden. The first version of the film filled the sea one band at a time, which left the deepest area as a pale hole in a dark sea for half a second; it was changed to colour the whole sea first and deepen it layer by layer. A comparison of ETOPO 2022 with the ETOPO1 values of Day 7 first looked like a misplaced file (the two fit best about 9 km apart); the two placement tests above showed the file is placed correctly and the two models simply differ near Berbera.
