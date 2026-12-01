# All 30 days in one film

**Two versions.** The full film (all 30 days, in this folder) is for posting and is not published in the repository, because four of its days use an imagery basemap (Days 1, 3, 10 and 14). The repository has `repo_version/`: the same film without those maps (28 of the 30; Day 1 and Day 14 are empty frames marked "not shown", Day 3 and Day 10 show a substitute map without a basemap). Both are made by `make_film.py` (`FILM_MODE=repo` for the repository version), `make_music.py` and `check_audio.py`; the columns `repo_file`, `repo_title` and `repo_note` of `manifest.csv` say what the repository version uses.

`Map_Challenge_2026_30_Days.mp4`: 53.5 s, 1080 x 1350 px, 30 frames a second, H.264, no sound, 34 MB. `Map_Challenge_2026_30_Days.gif`: the same film at 400 px wide and 6 frames a second, 13 MB.

Intro card ("30 days in the world of maps and geospatial data"), then one map a day for 1.5 s (a band under each map shows the day, the theme, a short title and a progress bar of 30 ticks), a contact sheet of all 30 maps filling in, and an end card. Nothing is drawn on the maps themselves; each frame is the posted Facebook image of that day (1,755 x 2,048 px) scaled to the film. All 30 days are in.

## Which map stands for each day

`manifest.csv` lists the map used for every day, with a note. Where a day has several maps, the choice is the one the user chose or approved, or else the latest; five days are my guess and are marked GUESS in the note: 7 (how fast the sea floor falls), 18 (sea floor measured), 24 (telecom towers), 25 (Wikipedia dots), 29 (the dam month by month). To swap a map, change the file in `manifest.csv` and run `../.venv/bin/python -I make_film.py` (about 30 s, one core at low priority). A day whose file is missing is left out.

## Checks

The film was decoded again: 1,605 frames of 1080 x 1350; the last frame of each of the 30 days equals its source map to 3.5 grey levels on average (video compression). Contact sheet and band crops looked at by eye. `film_log.json` holds the SHA-256 of the film and of every image used.

## With piano

`Map_Challenge_2026_30_Days_piano.mp4` is the same film with music under it (35.6 MB, AAC 192 kb/s stereo); the silent film is untouched. `Map_Challenge_2026_30_Days_Piano.wav` is the music alone (53.5 s, 9.4 MB).

The music is made here, not taken from anywhere: an original piece for solo piano, written as a list of 208 notes (`music/piano_notes.csv`) in `make_music.py` and played by an additive piano synthesiser in the same script. No sample, no recording and no melody of anyone else's is used, so there is nothing to license or credit; no claim is made on it either. It follows the film: 80 beats a minute, bars of 3 s on the chords C, Am, F, G four times (the 30 maps, 0 to 48 s) while the playing grows from soft to fuller, a new melody in each round; a C major chord is rolled and left to ring over the contact sheet, a high C like a bell, a fade-out over the last 2.3 s. Loudness -16 LUFS, true peak -2.6 dBTP. `music/piano_roll.png` shows the notes against the film.

Checked (`check_audio.py`, `music/audio_check.txt`, 7 checks, all passed): container (H.264 and AAC, 1,605 frames, 53.5 s); the video packets equal the silent film's; loudness and peak of the decoded file; no click at the start, a quiet end, no dropout; 60 of 60 sampled notes found in the audio at their pitch; all notes in C major; a second run gives the same WAV. **Not checked: how it sounds.** I cannot hear; a synthesised piano sounds plainer than a recorded one.

## Not done

The GIF has no sound and was not checked on every platform.

The text added by the film names no city or country. The maps themselves keep their own headings.
