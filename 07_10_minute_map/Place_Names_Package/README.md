# Where the names gather

Day 7: 10-minute map | #30DayMapChallenge 2026

## What it shows

Days 3 to 6 were all about buildings, so Day 7 is about names. Every place in the GeoNames gazetteer for the region (17,536 places) is a dot, so the outline of the land appears from the places alone: no basemap, no borders and no country name. Five words that recur in the names are picked out in colour, and the type next to each word is GeoNames' own label for those places, counted from the file (not a translation).

| Word family | Places | Types GeoNames gives them | Where they gather (median) |
| --- | --- | --- | --- |
| Ceel / El | 455 | 40% settlements, 35% wells | 4.2 N, 45.5 E (south and centre) |
| Buur / Bur / Buuraha | 754 | 88% hills and mountains, 4% settlements | 9.0 N, 45.7 E (the north) |
| Uadi | 173 | 99% wadis, 1% streams | 10.9 N, 49.9 E (the far north-east) |
| Buulo / Bulo | 120 | 89% settlements, 4% localities | 2.9 N, 44.2 E (the south) |
| Bannaanka | 172 | 99% plains, 1% areas | 9.2 N, 45.9 E (the north) |
| Other places (grey) | 15,862 | | |

The words agree with the types: the 173 "Uadi" places are almost all wadis, and the 172 "Bannaanka" places are almost all plains. Each word also gathers in its own part of the land.

## Contents

- `outputs/Place_Names_Day07_10MinuteMap_v1.png`: 3600 x 4200 px (1.1 MB); `_600dpi.png` at 7200 x 8400 px (2.7 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.51 MB).
- `outputs/Place_Names_Stats.csv`, `outputs/Place_Names_Key_numbers.json`: the numbers above.
- `downloads/geonames_zip/SO.zip` and `downloads/geonames_txt/SO.txt` (read only): the GeoNames file, each in its own folder.
- `make_map.py` (run with `python -I`, because the download is untrusted data), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json` (source, method, numbers, checks and checksums).
- Posting copies: `../day7_linkedin maps/` (300 and 600 dpi PNGs) and `../day7_facebook maps/` (the JPEG).

## Data source and reuse

GeoNames (geonames.org), `SO.zip`, retrieved on 6 November 2026. GeoNames data is licensed under Creative Commons Attribution (cc-by): credit GeoNames with a link or other reference, as the map does. Two records have coordinates in another continent (49.65 N, 8.99 E) and are left out; the notes on the map say so.

## Interpretation limits

- Coverage is uneven: the centre of the land has few records, so gaps in the dots may be gaps in the record, not in the land.
- Many names are older spellings, so the counts depend on which variants are grouped. I grouped Ceel with El, Buur with Bur and Buuraha, and Buulo with Bulo. Other variants exist and are not counted. Please check the five words and the groupings; I can change them.
- A place that contains two of the words is coloured by the first one in the legend.
- A place with a word in its name is not necessarily about what the word means; the type shares show how well they agree.
- Meanings are not translated on the map. You know the language better than I do, and may want to add them.
- I do not know where GeoNames took these names from or how old they are.
- The legend covers one place.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

`make_map.py` reads only `downloads/geonames_txt/SO.txt` and downloads nothing; it takes about a second. Two consecutive runs gave byte-identical PNGs, CSV and JSON.

## Version 1

2026-11-06. The first build. The idea was first tried as a quick preview on 5 November (a rougher version of the same dot map), and was moved to Day 7 when the user asked for a map that is not about buildings.

## Version 2 (2026-11-07): the same map in a light palette

The user asked for the Day 7 maps to use the same light palette as Day 8 version 2, read from two sample maps a friend sent (colours only: fonts, layout and wording are unchanged and nothing else was taken from the samples). Version 2 is the same map, data and numbers as version 1; version 1 (dark) and its files are kept unchanged.

- **Files:** `outputs/Place_Names_Day07_10MinuteMap_v2.png` (3600 x 4200 px), `_v2_600dpi.png` (7200 x 8400 px), `_v2_facebook.jpg` (1755 x 2048 px), `Place_Names_Key_numbers_v2.json`; posting copies in `../day7_linkedin maps/` and `../day7_facebook maps/`, beside version 1's. Scripts: `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`.
- **Colours:** Ceel / El teal, Buur / Bur / Buuraha ochre, Uadi terracotta, Buulo / Bulo purple, Bannaanka navy (version 1: teal, amber, coral, pale green, pale blue); the other places are stone-coloured dots. The samples have no green, so the two pale families became purple and navy. The CSV is not repeated: `make_map_v2.py` recomputes it and stops unless it is byte-identical to version 1's. The palette is saved in `../../template_light_palette.json`.
- **Checks done:** the 14 checksums recorded for the earlier versions were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v2.py` stops unless the key numbers and the stats table equal version 1's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full.
- **Not checked:** how the colours look on a phone or in dark mode, colour-blind legibility, and display on LinkedIn and Facebook.

```bash
MAP_DPI=600 python3 -I make_map_v2.py   # then
python3 -I make_map_v2.py               # 300 dpi last
python3 package_outputs_v2.py && python3 add_version2_metadata.py
```
