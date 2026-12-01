# The climb from the sea to Hargeisa (3D)

Day 27: New tool | #30DayMapChallenge 2026 | Version 1 of a second Day 27 map, made in R with rayshader; the still map (approved by the user on 2026-11-28) and a film of it (MP4, built 2026-11-28)

The first Day 27 map was made in QGIS. The user asked why QGIS, asked for other tools, and chose "R with rayshader" from the list, knowing that R was not installed. The QGIS map and its posting folders are untouched (`../Relief_QGIS_Package/`).

## What this is

A block of land 110 km wide and 195.3 km long, laid along the straight line from Berbera to Hargeisa, shown as a 3D model. The viewer is above the sea end and looks along the line, towards the south-west (bearing 227 degrees); left in the picture is south-east, right is north-west. Colour shows height above the sea from 0 to 2,000 m (the ramp of the QGIS map), the sea is flat and pale blue. Heights are drawn 5 times too high.

**Berbera is on the coast, near sea level (13 m in the model). Hargeisa is at about 1,260 m (1,257.6 m in the model at Natural Earth's point), 142 km from Berbera in a straight line (142.3 km on the ellipsoid).** The highest cell of the block is 1,999 m; 15.4 per cent of the block is sea.

On the picture: the two towns, the straight line between them, the name of the sea, and a north arrow lying on the sea. No country or area is named and no border is drawn.

## The new tool: what R did

- **Terrain** (`prepare_terrain.R`, package terra): joins the six Copernicus tiles, averages them to 3 arc seconds, lays the strip in UTM zone 38N (cells of 100 m, 1,953 by 1,100), reads the model at every cell centre, sets the sea flat.
- **3D picture** (`render_scene.R`, rayshader 0.41.2): the surface on a solid block, coloured by height, then path traced by rayrender 0.42.0 (128 samples a pixel, one lamp and an even grey sky, transparent background) at 7,200 x 6,280 px. No window is opened (rgl's null device). About 11 minutes on this machine.
- **Where the labels go**: the same scene is rendered twice more in black with small glowing balls at Berbera, Hargeisa and the two ends of the north arrow; the centre of each ball in the picture is where the page puts its mark. Four more balls in the air above the line serve only the checks.
- **Page** (`make_map.R`, package ragg): the series page of 12 x 14 in, the picture placed pixel for pixel, labels, key and sources, in DejaVu Sans (the font files that ship with matplotlib, so the typeface is that of the other maps).
- Not R: the checks (`validate_terrain.py`, `check_scene.py`, `check_post_numbers.py`: Python with numpy, Pillow and Homebrew's GDAL and PROJ tools, on purpose another tool chain) and the Facebook JPEG.

### How R was installed

Nothing was installed system-wide. R lives in one folder inside the series, `../../.r-env` (1.7 GB), made with the conda that was already on the machine:

- R 4.5.3 and the ready-built packages from conda-forge (terra, rgl, ragg, systemfonts, the compilers, CMake): the exact list is `r_env_conda_explicit.txt`. R 4.5 and not 4.6, because conda-forge has no rgl for 4.6 yet.
- rayshader and 13 packages it needs are not on conda-forge; they were compiled from CRAN source inside that folder (`r_packages_from_cran_source.csv`; logs in `install_log.txt` and `install_log_2.txt`; the first try stopped because CMake was missing).
- To remove it all: delete the folder `.r-env`.

## The film (MP4)

The user approved the still map ("VERY GOOD AND approved this") and asked for "another version for mp4 video". `outputs/Relief_Rayshader_Day27_NewTool_film_v1.mp4`: 21 seconds, 30 frames a second, 1080 x 1350 px (4:5, like the Day 22 film), H.264, no sound, 5 MB.

**What it shows.** 2 s from straight above, where the land looks like a flat map; 6 s while the camera tilts down to the view of the still map; 9 s while it swings 15 degrees to one side, back through the middle to 15 degrees on the other side, and back; then 4 s on the still map's view, during which the heights and the distance fade in (the first 17 s carry only the names). The title, key and credits stay still. The same colours, lamp, sky and 5-fold exaggeration as the still map.

**How it is made** (all pictures and frames in R; the checks and the MP4 encoding in Python):

- `render_frames.R`: the same scene as the still map, but the surface built from cells of 200 m (the mean of 2 x 2 cells of 100 m; a film frame is only 1,080 px wide) and pictures of 1,080 x 1,000 px. 451 different camera positions, each path traced with 128 samples (8.5 s each, about 64 minutes in all). For every picture the zoom and the vertical shift are chosen so that the block fills the same part of the frame, then smoothed along the path so that the camera never jerks (largest zoom step 0.0037 and largest change of that step 0.0004 between neighbouring pictures).
- `camera_math.R`: the camera formulas, repeated from the code of rayshader 0.41.2 itself: where a point of the scene falls in a picture. This is what makes the labels follow the towns: their places are calculated from the camera for every picture, not drawn by hand.
- `check_camera.R`: tests those formulas against the path tracer (below).
- `compose_frames.R`: the 630 frames (ragg): picture, dashed line, towns, labels, key, credits. On every frame it stops if two labels overlap, if a label is not wholly on the block (6 px from its edge), if a label comes within 4 px of the dashed line, or if a dot or the north arrow is off the block. Smallest gap between two labels over the whole film: 25 px; smallest gap from the dashed line: 14 px.
- `encode_video.py` (libx264, crf 17, preset medium, yuv420p, +faststart: the settings of the Day 22 film, through the ffmpeg that imageio-ffmpeg bundles), `check_video.py`, `check_film_post.py`, `package_film.py`, `repro_film.py`.

**What differs from the still map.** Cells of 200 m, not 100 m; the surface is drawn at 1,080 px, not 7,200. The two texts under Hargeisa are shorter ("about 1,260 m", "above the sea") and the distance ("142 km in a straight line") stands on the dashed line instead: the long line of the still map would hang off the block on every frame. The north arrow is 9 km long and further from the block's edges, and the name of the sea is nearer the middle of the sea: the still map's positions left the block or touched its base in many frames of the swing (the positions were chosen by trying 6 arrows and, in two rounds, 24 and then 42 places for the name, and keeping ones that stay at least 30 to 40 px inside the block, and the name at least 40 px from the other labels, in all 451 pictures). The last picture of the film is the still map's view (zoom 0.676 against 0.670; mean colour difference 3.9 of 255).

**Checks done on the film.**

- `check_camera.R`, 4 checks, all passed (`video/camera_check.json`): (1) the scene built again gives the table's numbers for all 451 pictures (1e-15); (2) glowing balls sitting on the surface at the five marks, rendered by the path tracer at six moments (straight above, half way down the tilt, the end of the tilt, both ends of the swing, the last picture): the centre of every ball is within 0.14 px of where the formulas put the point (30 comparisons, mean 0.07 px); (3) half-buried balls at the two towns still show 74 per cent or more of their pixels, so nothing hides the towns; (4) in all 451 pictures the block lies inside the box that the formulas give (within 0.5 px), and in the 389 pictures in which the near face of the block can be seen the lowest pixel of the block is where the formulas put the lowest corner of the box (within 0.66 px).
- `check_video.py`, 12 checks, all passed (`outputs/video_check.txt`): H.264, yuv420p, 1080 x 1350, 30 fps, 630 frames, 21.00 s, no sound track; eight decoded frames against the frames R drew (mean difference 1.8 of 255; H.264 is lossy); the largest change between two neighbouring frames is 2.0 (mean 0.48, no spike); the first two seconds and the last three do not move; the last picture matches the still map's view.
- `repro_film.py` (`video/repro_film_log.json`): six pictures rendered again (1, 60, 181 and the two ends of the swing and the last) are byte-identical to the ones made before, the camera table is identical, all 630 frames drawn again are byte-identical, and the MP4 encoded again is byte-identical.
- `check_film_post.py` recomputes the numbers of the film's post.
- Frames of the finished film were decoded from the MP4 and looked at (the first, a tilt frame, both swing frames, the last), also in full-size crops of the arrow and the sea. I did not watch the film play.

**Film limits.** H.264 is lossy. The cells are 200 m. Label positions come from formulas that were tested to 0.14 px against the renderer at six moments and, for the block's edge, on all 451 pictures; the positions of the marks at the other 445 pictures rest on the formulas. No sound.

**Not done on the film.** Autoplay, size and look on LinkedIn and Facebook, and on a phone; a version with music (the Day 22 film has one, made with a synthesised piano; nothing was made here because none was asked for).

## Sources used

- Copernicus GLO-30 Digital Elevation Model, the six tiles of the QGIS package (N09 and N10 by E043, E044, E045), read in place with their SHA-256 asserted; nothing was downloaded for this map. Credit on the map as on the QGIS map: "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". The data were changed here (averaged, cut to a strip, sea set flat, heights exaggerated in the picture).
- Natural Earth 1:10m populated places (public domain): the points of Berbera and Hargeisa, from the QGIS package's `places.gpkg`.

## Contents

- `prepare_terrain.R`, `validate_terrain.py`, `render_scene.R`, `check_scene.py`, `make_map.R` (`MAP_DPI=600` for the large PNG), `check_post_numbers.py`, `package_outputs.py`, `repro_test.py`, `write_metadata.py`, `requirements.txt` (Python), `r_env_conda_explicit.txt` and `r_packages_from_cran_source.csv` (R), `Post_Day27_Relief_Rayshader_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Relief_Rayshader_Day27_NewTool_v1.png` (3600 x 4200 px), `_600dpi.png` (7200 x 8400 px, 25 MB), `_facebook.jpg` (1755 x 2048 px), `Relief_Rayshader_Key_numbers.json`.
- `data/`: `strip_heights.bin`, `strip.json`, `places.csv` (the terrain); `scene.png`, `scene_half.png`, `markers_1.png`, `markers_2.png`, `scene_points.csv` (the picture and the positions found in it); the logs.
- Posting copies: `../relief_rayshader_linkedin maps/` (600 dpi PNG and the post text) and `../relief_rayshader_facebook maps/` (JPEG).
- The film: `camera_math.R`, `render_frames.R`, `check_camera.R`, `compose_frames.R`, `encode_video.py`, `check_video.py`, `check_film_post.py`, `package_film.py`, `repro_film.py`, `Post_Day27_Relief_Rayshader_Film_LinkedIn.txt`; `outputs/Relief_Rayshader_Day27_NewTool_film_v1.mp4` and `_film_v1_keyframes.png`, `outputs/video_check.txt`; `video/` (782 MB: `frames/` the 451 pictures, `composed/` the 630 frames, `camera_path.csv`, the logs and checks). The posting folders also hold the MP4 and `Post_Day27_Relief_Rayshader_Film_LinkedIn.txt` (LinkedIn) and the MP4 (Facebook).

## Interpretation limits

- Heights are drawn 5 times too high. Without that the land would look almost flat at this size: 2,000 m against 195 km.
- The view is in perspective, so there is no single scale and distances cannot be measured on the picture. The block's size (110 by 195 km) and the 142 km line are the guides.
- The light is one lamp 35 degrees up, from the left and a little towards the viewer, plus an even grey sky. It was chosen to show the form of the land. It is not the sun at any hour. (In true bearings the lamp is in the east-south-east by rayshader's convention; only "from the left" was confirmed by looking at the shadows.)
- The colours of the key are the colours before shading; on the picture a lit slope is lighter and a shaded one darker than the key.
- Copernicus GLO-30 is a surface model: a cell holds what the radar saw (ground, roof or tree top). The 100 m cells are averages. The label height is the model at Natural Earth's point, rounded to 10 m; a town is not at one height (see the QGIS package: within 5 km of the Hargeisa point the model runs from 1,226 to 1,390 m).
- The sea is every cell at or under 0.5 m. Land that low is drawn as sea.
- 142 km is the straight line. The road is longer; its length was not measured.
- Burco, the roads and the contour lines of the QGIS map are not on this one: the strip is 55 km to each side of the line.

## Checks

Done:

- `validate_terrain.py`, 5 checks, all passed (`data/validation_log.json`): (1) tiles and the geometry of the strip; (2) the two towns projected by the Krüger series written out in the check equal R's positions (0.0 m), and Vincenty's formula gives 142.31 km; (3) the strip against the QGIS map's 30 m raster at 20,000 random land cells: median difference 0.22 m, 99th percentile 8.0 m, largest 23.6 m; (4) against single cells of the tiles at 400 points: median 0.38 m; (5) the sea rule, and the heights at the two towns read again from the tiles (Hargeisa 1,257.6 m; the QGIS map had 1,257.7 m).
- `check_scene.py`, 5 checks, all passed (`data/scene_check.json`): (1) the picture is 7,200 x 6,280 px, the block lies inside it, and the half-size picture is the 2 x 2 mean; (2) the six marks on the line fall on the vertical middle of the picture (within 0.03 per cent of its width); (3) the cross-ratio of the four balls in the air equals that of their distances (0.007 per cent off): a property that any true perspective picture keeps, tested without knowing the camera; (4) the north arrow points to the lower right, as the geometry says it must, Hargeisa lies above Berbera, ground below air; (5) sea under the arrow and under the name of the sea, land under Hargeisa, both around Berbera.
- The page: `make_map.R` asserts that all texts are inside the margins, that none overlap and that no country is named. The picture area of the 600 dpi page equals `scene.png` laid on the page colour (largest difference under one level of 255 in a clean region).
- `check_post_numbers.py` recomputes the numbers of the post.
- `repro_test.py`: see `data/repro_log.json` (terrain twice, the full render once more, the page twice at 300 and 600 dpi: identical files). The posting copies are byte-identical to the package outputs.
- The whole 300 dpi page at reduced size and full-size crops (Hargeisa's label, Berbera and the arrow, the middle of the block at 600 dpi) were looked at.

Not done:

- The camera was not rebuilt from first principles; the label positions rest on the marker balls and on the checks above. A ball on the ground is half buried, which moves its centre in the picture by a fraction of its 1.2 km radius.
- The Copernicus licence document was not opened (same wording as on the QGIS map, from secondary sources).
- A second elevation source; the length of the road; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
../../.r-env/bin/Rscript --vanilla prepare_terrain.R
../../.venv/bin/python -I validate_terrain.py
../../.r-env/bin/Rscript --vanilla render_scene.R            # about 11 minutes
../../.venv/bin/python -I check_scene.py
../../.r-env/bin/Rscript --vanilla make_map.R
MAP_DPI=600 ../../.r-env/bin/Rscript --vanilla make_map.R
python3 -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py                      # about 15 minutes
../../.venv/bin/python -I write_metadata.py
```

The film (about 64 minutes for the pictures, 3 minutes for the rest; `render_frames.R` can be stopped and started again, it keeps the pictures already made):

```bash
../../.r-env/bin/Rscript --vanilla render_frames.R
../../.r-env/bin/Rscript --vanilla check_camera.R
../../.r-env/bin/Rscript --vanilla compose_frames.R
../../.venv/bin/python -I encode_video.py
../../.venv/bin/python -I check_video.py
python3 -I check_film_post.py
../../.venv/bin/python -I package_film.py
../../.venv/bin/python -I repro_film.py          # about 6 minutes
../../.venv/bin/python -I write_metadata.py
```

A quick draft of the picture: `RENDER_SCALE=0.25 MESH_STEP=2 RENDER_PREFIX=/some/folder/draft ../../.r-env/bin/Rscript --vanilla render_scene.R`.

## Process note

Three things went wrong on the way and were fixed before the final render. (1) The first marker balls were six times too big (rayshader multiplies the point size by the point radius), which would have moved the labels. (2) Glowing balls brighter than 1 lose their colour (orange turned yellow), so two balls were mistaken for one; the markers now use only fully on or off colours, in two passes, so that a ball in the air cannot hide one on the ground. (3) With a bright sky the first test pictures were washed out; the final light is a dimmer lamp with a grey sky, and the background is transparent so the page colour shows through.

### Process note: the film

Four things went wrong on the way and were fixed. (1) The first version of camera check 4 asked that the lowest pixel of the block match the lowest corner of the formulas' box in every picture. It failed on the 62 pictures from nearly straight above, by up to 6 px, and it was the check that was wrong: from straight above the block's near face is not seen, so the lowest pixel is the surface's own edge, a little above the base's corner. The check now applies where the camera stands in front of the near face (a condition worked out from the geometry, not from the result) and the other 62 pictures are only asked to stay inside the box. (2) The first labels, copied from the still map, hung over the edge of the block on every frame ("142 km from Berbera in a straight line" was 63 px too long on the last one) and the north arrow's "N" touched the base. I only saw this by looking at a decoded frame; `compose_frames.R` now checks every label on every frame against the picture's own opacity, and that first check immediately found a third problem. (3) The name of the sea came within 5.5 px of Berbera's label at one frame of the swing, so it was moved after scoring a second round of 42 candidates against the block's edge and the other labels. (4) The camera path was first fitted frame by frame and had corners where another edge of the block started to limit the zoom (the swing passing the middle); the zoom and shift are now smoothed along the path, keeping the first and last pictures as fitted.

One slip outside the package: a scratch file (`tmp_cand.csv`, from a script that built its output path badly) was written to the home folder instead of the scratch folder; I moved it into the scratch folder, nothing was deleted.
