# Zooming out from Hargeisa

Day 22: Projections | #30DayMapChallenge 2026 | Video version 1 (a film of the Day 22 map, `../World_From_Hargeisa_Package/`)

The user pasted a LinkedIn link to another mapper's Day 22 post and asked: "for the projections can you make such mp4 for hargeisa". The page text (the video itself could not be seen) describes an azimuthal equidistant map centred on the author's home town that zooms out to the whole planet, with distance rings and distortion circles. I took that as a zoom-out film of the Hargeisa map and made it in the series' own look (cream page, teal rings, terracotta routes, the Day 22 land and cities); nothing of the other post's layout, colours or wording was copied. If a different film was meant (another projection, a rotating globe, the projection morphing from one to another), say so.

## What this is

A 26-second film, 1080 x 1350 px (4:5), 30 frames per second, H.264, 7.7 MB, silent (version 1; version 2 with piano is described below). The projection is fixed (azimuthal equidistant on a sphere of radius 6,371.007 km, centred on Natural Earth's point for Hargeisa, 9.560022 N, 44.065310 E) and only the view changes: it starts 800 km wide (2 s hold), zooms out for 18 s with a slow start and end, until the view holds the whole Earth (20,015 km from Hargeisa to the edge), and holds for 6 s.

On the way:
- rings of true distance from Hargeisa; their spacing follows the view (50, 100, 200, 500, 1,000, 2,000, 5,000 km; never more than two spacings are seen together, a ring that two share is drawn once);
- the 14 cities of Day 22 (my selection, not a ranking) with the shortest route from Hargeisa and the distance rounded to 100 km, each fading in when it and its label fit inside the view; the two poles;
- seven circles that are all the same size on the Earth (a radius of 500 km), at 2,500, 5,000, ... 17,500 km from Hargeisa, in bearings that turn by 137.5 degrees from 20 degrees. The projection keeps distances along a radius true and stretches the distance round the centre by c / sin(c), where c is the angular distance: the circles become ellipses, and the last one, 17,500 km out, is 7.07 times longer than wide (theory 7.14);
- the edge of the circle, one point: the opposite side of the Earth, 9.56 S, 135.93 W, in the Pacific.

Text on screen: the kicker, the title, one line (the width of the view, in round numbers, then "The whole Earth around Hargeisa"), one of five short captions (the timings are in `outputs/Hargeisa_Zoom_Out_Key_numbers.json`), and the sources. No country is named or tinted; only cities, the two poles and Hargeisa carry names.

## Version 2: with piano (2026-11-22)

The user asked for "simple free music piano" and then "with nocopy rights". The music is therefore made here and not taken from anywhere: an original piece of 26.0 seconds for solo piano, written as a list of 72 notes (`data/piano_notes.csv`) in `make_music.py` and played by an additive piano synthesiser in the same script (12 partials with a slight stretch, strings in detuned pairs, a hammer thump, a pedal tail, a room made of damped noise). No sample, no recording and no melody of anyone else's is used, so there is nothing to license or credit; I make no claim on it either. The film `outputs/Hargeisa_Zoom_Out_Day22_Projections_piano.mp4` is the silent film with this music under it; the silent film (version 1) is untouched, and both are in the posting folders. The video stream of the piano version is copied, not encoded again (same MD5 of the video packets); the audio is AAC 192 kb/s, 44.1 kHz, stereo.

The piece follows the film: 60 beats a minute, bars of four seconds on the chords C - Am - F - G - C while the view zooms out (0-20 s), all in C major; a low bass note on the first beat, soft eighth-note arpeggios, a few long melody notes above; it grows from soft to fuller over the zoom, then a rolled C major chord rings out over the hold on the whole Earth, with a high C like a bell, a fade-in of 0.3 s and a fade-out over the last 2.3 s. Loudness: -16.0 LUFS integrated (EBU R128), true peak -1.1 dBTP.

What was checked (`check_audio.py`, `outputs/audio_check.txt`, 6 checks, all passed): the container (H.264 + AAC stereo 44.1 kHz, 26.00 s, 780 frames); the video packets equal those of the silent film; loudness and true peak of the finished file after decoding; no click at the start (first sample under 0.005), a quiet end (-65 dBFS in the last 0.3 s) and no dropout; 91 of 91 notes of the score looked for in 60 moments are in the spectrum of the synthesised audio at their fundamental (12 dB or more over the median around it); the score (72 notes, C major, bars C A F G C). Two runs of `make_music.py` and `add_music.py` gave byte-identical WAV, note table and MP4 (`data/repro_music_log.json`).

NOT checked: how it sounds. I cannot hear; the checks above show that the notes, the loudness and the timing are as written, not that the piece is pleasant. A synthesised piano sounds plainer than a recorded one. Platforms match audio automatically (LinkedIn and Facebook libraries, Content ID); a match with a recording is not expected for an original piece but cannot be ruled out, and nothing was tried on the platforms. If the user prefers a real piano recording, a public-domain or CC0 one (Musopen, Internet Archive, Wikimedia Commons) has to be chosen by ear and its licence read first.

## Sources used

- The Day 22 package's data, copied into `inputs/` with SHA-256 asserted (the original files are untouched): `land.npz` (Natural Earth 1:50m land, projected, 70,708 vertices), `cities.csv` (14 Natural Earth populated places, version 5.1.2, with their projected positions), `projection_log.json`, `validation_log.json` (read for one number, the difference to the WGS 84 ellipsoid: at most 0.4 per cent). Natural Earth is public domain: "Made with Natural Earth."
- Nothing new was downloaded. The circles are computed (`prepare_video_data.py`).

## Contents

- `prepare_video_data.py` (numpy), `validate_video_data.py` (numpy and the PROJ tool gdaltransform), `make_video.py` (numpy, matplotlib, imageio-ffmpeg; about 30 s), `check_video.py`, `check_post_numbers.py`, `package_outputs.py`, `repro_test.py`, `make_music.py`, `add_music.py`, `check_audio.py`, `repro_test_music.py`, `write_metadata.py`, `requirements.txt` (imageio-ffmpeg 0.8.1 was added to the venv for the Day 4 films), `Post_Day22_Zoom_Out_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Hargeisa_Zoom_Out_Day22_Projections.mp4`, `_keyframes.png` (nine frames), `_last_frame.png`, `Hargeisa_Zoom_Out_Camera.csv` (the width of the view at every second), `Hargeisa_Zoom_Out_Key_numbers.json`, `video_check.txt`.
- `outputs/Hargeisa_Zoom_Out_Day22_Projections_piano.mp4`, `Hargeisa_Zoom_Out_Piano_26s.wav`, `audio_check.txt`; `data/piano_notes.csv`, `piano_log.json`, `piano_check.json`, `repro_music_log.json`.
- `data/circles.npz`, `circles.csv`, `video_data_log.json`, `video_validation_log.json`, `check_frames.npz`, `repro_log.json`; `inputs/`.
- Posting copies: `../hargeisa_zoom_out_linkedin maps/` (both MP4 files and the post text) and `../hargeisa_zoom_out_facebook maps/` (both MP4 files). The Day 22 still and its folders were not touched.

## Interpretation limits

- Only distances and directions from Hargeisa are true. Shapes and sizes stretch towards the edge (the point of the film). A straight line from the centre is a great circle; any other straight line is not a route.
- The sphere has radius 6,371.007 km (the authalic radius of WGS 84). Distances are along great circles on that sphere, rounded to 100 km on screen; on the WGS 84 ellipsoid they differ by at most 0.4 per cent (Day 22's check).
- Natural Earth 1:50m is a generalised coast: at the start of the film (800 km across) its straight edges can be seen.
- The 14 cities are my selection. The circles' places (distances and bearings) are mine too; each is a circle on the sphere, not a feature of the Earth.
- North is up only on the line through Hargeisa; the poles are marked where the projection puts them (8,945 km above and 11,071 km below the centre).
- The text is small on a phone; the film has not been tried in the LinkedIn or Facebook players (sound or no sound).

## Checks

Done:

- `validate_video_data.py` (5 checks, all passed, `data/video_validation_log.json`): the 14 cities against PROJ's aeqd (largest difference 0.05 m); the 7 x 361 circle points against PROJ (0.00 m); the circles are circles on the Earth (great-circle distance from the centre to each point 500 km, largest error 0.6 m; centres at 2,500 ... 17,500 km within 0.5 m); the measured stretch (tangential over radial extent) is within 1.0 per cent of c / sin(c) and the radial extent is 1,000 km within 1.2 per cent; the land lies inside the rim (farthest vertex 19,703.9 km of 20,015.1 km).
- `make_video.py` checks every one of the 780 frames: every printed label inside the view with a margin, no two labels touching, title and bottom lines inside the page margins. The positions of the city labels are chosen once at the final scale (no overlap with each other, the rings' labels, the poles or the routes) and kept; a ring label that would touch another label is left out of that frame.
- `check_video.py` (`outputs/video_check.txt`): H.264, yuv420p, 1080 x 1350, 30 fps, 780 frames, 26.00 s; nine key frames decoded from the MP4 differ from the frames drawn by 1.9 to 2.3 of 255 on average (the encoder is lossy); the largest change between two neighbouring frames is 2.7 of 255 (mean over 270 x 338 grey pixels): nothing jumps. The limit of 3 is mine.
- `repro_test.py`: two runs of `prepare_video_data.py` gave identical files and two runs of `make_video.py` gave byte-identical MP4, key-frame sheet, last frame, camera table and key numbers (SHA-256 of the MP4 in `data/repro_log.json`). The posting copies are byte-identical to the MP4.
- `check_post_numbers.py` recomputes the numbers of the post.
- Frames pulled out of the finished MP4 (at 4, 5, 11, 13.3, 15 and 18 s) and the sheet of nine drawn key frames (0.5 s to the end) were looked at.

Not done:

- How the film plays and reads on LinkedIn and Facebook; a check of the land's coast against another source (Day 22's checks stand); whether a rotating-globe or a morphing-projection film was what the user meant.

## Reproduce

```bash
python3 -I prepare_video_data.py
python3 -I validate_video_data.py                # needs gdaltransform (GDAL command-line tools)
../../.venv/bin/python -I make_video.py          # about 30 s; MAP_PREVIEW=1 MAP_PREVIEW_OUT=keys.png draws only nine key frames
../../.venv/bin/python -I check_video.py
python3 -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py
../../.venv/bin/python -I make_music.py          # version 2: the piano
../../.venv/bin/python -I add_music.py
../../.venv/bin/python -I check_audio.py
../../.venv/bin/python -I repro_test_music.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I write_metadata.py
```

## Process note

The first draft cross-faded three or four ring spacings at once (250 and 100 and 500 km), which gave irregular labels (200, 250, 300 km); the spacings are now 50, 100, 200, 500, 1,000, 2,000 and 5,000 km with at most two together. The first draft also let a ring at 20,000 km and the rim's own label (20,015 km) appear together at the end; no ring is drawn within 500 km of the rim now. City labels first faded in by the position of the dot only, and one ("12,200 km") crossed the edge of the view at 10.76 in; they now fade by the extent of dot and label together.
