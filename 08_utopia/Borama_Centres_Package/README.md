# The 15 centres of Borama

Day 8: Utopia | #30DayMapChallenge 2026

## The main idea

Imagine Borama had 15 neighbourhood centres (a school, a clinic and a market each), placed so that almost everyone lives close to one. The map splits the town into 15 stained-glass cells, one around each centre, with the glass brightest within a 5-minute walk and dimmer within 10 minutes. **With 15 centres, 98% of the town's buildings would be within a 10-minute walk of a centre** (97.7%), and 62% within 5 minutes. It is a "what if", not a plan: the centres are imaginary.

| Centres | Average walk | Within 5 min (400 m) | Within 10 min (800 m) |
| --- | --- | --- | --- |
| 1 | 1,377 m | 5% | 22% |
| 15 (the map) | 366 m | 61.8% | 97.7% |
| 30 | 251 m | 91.6% | 99.8% |

(The full curve for 1 to 40 centres is in `outputs/Borama_Centres_Curve.csv` and drawn in the chart on the map.) With 15 centres the longest walk is 1,404 m and the 90th percentile is 585 m.

Note on the numbers: when I proposed the idea I quoted 98% within 800 m, 57% within 400 m and a mean of 373 m, from a quick test with one start and centres at the cluster means. The final centres are moved onto buildings and the best of 12 starts is kept, which gives 97.7%, 61.8% and 366 m.

## Contents

- `outputs/Borama_Centres_Day08_Utopia_v1.png`: 3600 x 4200 px (3.1 MB); `_600dpi.png` at 7200 x 8400 px (8.2 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.69 MB).
- `outputs/Borama_Centres_Stats.csv`, `Borama_Centres_Centres.csv` (the 15 centres: buildings served and UTM coordinates), `Borama_Centres_Curve.csv` and `Borama_Centres_Key_numbers.json`.
- `data/`: `borama_buildings.geojson.gz` (the 42,388 footprints of the cut-out, EPSG:32638), `town.npz`, `prepare_log.json`.
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day8_linkedin maps/` and `../day8_facebook maps/`.

## Data source and reuse

Google Open Buildings v3 (Google Research), S2 tile 163, the 328 MB file downloaded on 6 November 2026 for the Berbera package. It is not copied into this package: `prepare_data.py` reads it from `../../06_vintage/Berbera_Plan_Package/downloads/` and checks its SHA-256. Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. The imagery date of the footprints is not in the file. The town is identified by its coordinates (9.937 N, 43.185 E) only.

## Method

1. Cut the footprints around Borama from the tile, find the town (the largest group of footprint centres linked within 150 m: 30,145 buildings; the next group has 274) and keep the other 1,894 footprints in the frame as grey context.
2. Place 15 centres with k-means on the town's building positions (best of 12 starts), then move each centre to the nearest building.
3. Give every building its nearest centre and measure the straight-line walk at 80 m a minute.
4. Draw the cells on an 8 m raster, cut to the built-up area, colour neighbouring cells differently, and dim the glass beyond 400 m and 800 m.

## Interpretation limits

- The centres are imaginary. A real plan would use roads, land ownership, existing facilities and where people live.
- Distances are straight lines: streets, walls, hills and rivers are ignored, so real walks are longer.
- A building counts once whatever its size or use, so the shares are shares of buildings, not of residents.
- Footprints are machine-detected, not a survey; small ones may be sheds.
- k-means gives a good answer, not the best possible one.
- The glass covers only the built-up area; the cell of centre 11 is a thin sliver at the edge of town because its centre is an outlying building.
- The chart and the number box cover 192 town buildings (0.6%), stated on the map.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # needs the GDAL command-line tools and the Berbera package's tile
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG (about 40 s)
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

`make_map.py` reads only `data/` and downloads nothing. Two consecutive runs gave byte-identical outputs; `prepare_data.py` reproduced the footprint file byte for byte.

## Version 1

2026-11-06, the first build.
