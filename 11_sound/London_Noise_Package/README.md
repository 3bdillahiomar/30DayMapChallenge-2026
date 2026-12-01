# Road and rail noise in London

(Titled "The hum of London" in v1 and v2; v3 renamed it, see the process note.)

Day 11: Senses: Sound | #30DayMapChallenge 2026

## What this is

Road and rail noise across Greater London, as annual-average sound levels (Lden: 24 hours, evening weighted +5 dB, night +10 dB). At every 10 m cell the map shows the louder of road and rail, in five bands from 55 dB (pale yellow) to 75 dB and over (navy). Below 55 dB, or not mapped, is left as paper. Inside the Greater London outline, 31.1% of the area is at 55 dB or more from road or rail (road 27.1%, rail 6.0%) and 10.7% is at 65 dB or more. v1 also carried a headline number (31% of London's area at 55 dB or more, 11% at 65 dB) and five paragraphs of notes; v2 has only the title, the map, the legend with each band's share of London, and a short source list. The 31.1% and 10.7% figures are still in `London_Noise_Key_numbers.json`.

## Source used

GLA London Datastore, "Noise Pollution in London", the Road and Rail Lden files, downloaded directly from data.london.gov.uk (no login). The files carry a metadata date of 29 March 2018 and appear to be the London cut of Defra's 2017 strategic noise map; that origin was not confirmed against Defra's own files. The catalogue shows no licence for them, so reuse is not confirmed: read Defra's terms before republishing. The outline is the GLA boundary already used for the Day 7 London maps (made from OS Boundary-Line, October 2019; its licence is not stated in the file). Newer Defra Round 4 (2022) data were not used. Checksums are in `SOURCE_METADATA.json`.

## Contents

- `prepare_data.py` (turns the two noise layers into one 10 m grid; run with `python -I`; needs numpy and the GDAL command-line tools), `make_map.py` (draws the map; needs numpy and matplotlib), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day11_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/London_Noise_Day11_Sound_v3.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px, made with `MAP_DPI=600`), `_facebook.jpg` (1755 x 2048 px); the `_v1` and `_v2` image files are earlier versions, kept, `London_Noise_Classes.csv` (km2 by band for road, rail and the louder of the two), `London_Noise_Key_numbers.json`.
- `data/` (the 10 m grid and the log of `prepare_data.py`), `downloads/gla_noise/` (six GLA zips with requests and server headers; only the road and rail Lden files are used), `previews/` (a rough first look at the data).
- Posting copies: `../london_noise_linkedin maps/` (600 dpi PNG and the post text) and `../london_noise_facebook maps/` (JPEG).

## Interpretation limits

- Modelled annual averages, not measurements.
- Road and rail only: aircraft (Heathrow is in the west of the map), nightlife, building work and neighbours are not in it.
- Bands start at 55 dB, so white means below 55 dB or not mapped, not quiet. The WHO 2018 guideline for road traffic noise is 53 dB Lden (from search summaries; the WHO report was not opened). v1 printed this on the image; v2 does not.
- Shares are of the outline's area, which includes the Thames and other water.
- About 1.66 km2 (0.10%) of the outline lies beyond the extent of the noise files and shows as white.
- Where road and rail overlap the louder band is drawn; they are not added together.
- The files are dated 2018, so later roads and traffic changes are not in them.
- Not checked: the polygons against Defra's own files, how many small streets the model covers, the licence terms, the WHO value against the WHO report, and display on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I prepare_data.py        # writes data/
python3 -I make_map.py            # 300 dpi; two consecutive runs gave byte-identical files (SHA-256 compared)
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

v3 (2026-11-12, the user asked what "hum" means and to be critical): "The hum of London" was a loose metaphor. A hum is a steady low tone; the map shows modelled annual-average road and rail noise levels in decibels, says nothing about how London sounds, and leaves out aircraft, nightlife and building work. "The Hum" is also the name of a reported low-frequency noise phenomenon, so the word invites a wrong reading. The title is now "Road and rail noise in London"; nothing else on the image changed. `Post_Day11_LinkedIn.txt` was not changed and still opens with "The hum of London."

v2 (2026-11-12, after the user said the notes looked generated and asked for the headline percentage to be removed): the five note paragraphs became a two-line source list. Kept: who made the noise data, that the files are dated 2018, that it is modelled and not measured, that only road and rail are in it, and the Ordnance Survey attribution for the outline. Left off the image and kept here and in `SOURCE_METADATA.json`: the unconfirmed licences, the guess that the files are Defra's 2017 map, the WHO figure that was never checked at source, cell size, and the "Not checked" list. The map was already almost the full page width, so it could only grow about 6% (5.09 instead of 5.39 km per inch) by trimming the margins and the bottom band. `Post_Day11_LinkedIn.txt` was not changed and still quotes the 31% and 11%.


Three renders were criticised. The first was upside down: the raster's first row is the northern edge and the picture had been flipped, which showed up as the outline not matching the filled area. After the fix, the raster and the outline polygon agree at 99.97% of 400,000 random points. The headline number then overlapped the south-west of London and was moved to the empty north-east corner, and the bottom band was made taller so the notes no longer touch the legend.
