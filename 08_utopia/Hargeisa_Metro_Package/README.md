# A metro for Hargeisa

Day 8: Utopia | #30DayMapChallenge 2026

## The main idea

Imagine Hargeisa had a metro: four lines crossing at one interchange in the middle of the city, with 40 stations placed where the buildings are. The map colours every building by how far it is from the nearest station. **With 40 stations, 88% of the city's buildings would be within a 10-minute walk of a station** (88.2%), and 31% within 5 minutes. It is a "what if", not a plan: the network is imaginary.

| Stations | Average walk | Within 5 min (400 m) | Within 10 min (800 m) |
| --- | --- | --- | --- |
| 10 | 1,097 m | 7.5% | 27.8% |
| 40 (the map) | 531 m | 31.0% | 88.2% |
| 60 | 437 m | 43.8% | 96.3% |

(The full curve for 10 to 60 stations is in `outputs/Hargeisa_Metro_Curve.csv` and drawn in the chart on the map.) With 40 stations the longest straight walk is 2,594 m (a building at the edge of the built-up area) and the 90th percentile is 827 m. 40 was chosen as four lines of about ten stations; it is not an optimum.

A dashed arm points north-east from the station furthest that way towards Berbera, 137 km away in a straight line. It is a direction only. OpenStreetMap has no railway in the box covering both cities (see below), so nothing real is being redrawn.

## Contents

- `outputs/Hargeisa_Metro_Day08_Utopia_v1.png`: 3600 x 4200 px (3.7 MB); `_600dpi.png` at 7200 x 8400 px (9.9 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.75 MB).
- `outputs/Hargeisa_Metro_Stats.csv`, `Hargeisa_Metro_Stations.csv` (every station with its line, UTM coordinates and the number of buildings nearest to it; the interchange appears once per line, four rows, with `line` = `all`), `Hargeisa_Metro_Curve.csv` and `Hargeisa_Metro_Key_numbers.json`.
- `data/`: `hargeisa_buildings.geojson.gz` (the 190,035 footprints of Days 3 to 5, a copy, EPSG:32638), `city.npz`, `prepare_log.json`.
- `downloads/osm_railway_check/`: the Overpass query and its empty result.
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day8_linkedin maps/` and `../day8_facebook maps/`.

## Data source and reuse

Google Open Buildings v3 (Google Research), the footprints already cut for the Day 3 package (`../../03_polygons/Hargeisa_Buildings_Package/`). `prepare_data.py` copies them and checks the SHA-256 of the original. Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. The imagery date of the footprints is not in the file. Berbera's position is the centre of its OpenStreetMap piers, taken from the Day 7 package.

The railway check queried OpenStreetMap (Overpass API, ODbL 1.0) on 6 November 2026 for any railway way or node, disused, abandoned or historic railway, and train or railway route relations in the box 9.30 to 10.70 N, 43.80 to 45.30 E. It returned 0 elements (OSM base timestamp 2026-11-06T23:45:50Z). That shows what is mapped, not that no line was ever planned or built.

## Method

1. Find the city: the largest group of footprint centres linked within 150 m (177,316 buildings; the next group has 1,549). The other 12,719 footprints in the frame are drawn as grey context and not counted.
2. Place 40 stations with k-means on the city's building positions (best of 6 starts), then move each station to the nearest building.
3. The interchange is the station nearest the middle of the city. The other 39 are split by bearing into eight 45-degree arms; each line is one arm, the interchange and the opposite arm. Within an arm the stations are joined in the order that gives the shortest path out from the interchange.
4. Give every building its nearest station and measure the straight-line walk at 80 m a minute (400 m = 5 minutes, 800 m = 10 minutes).
5. Draw the lines at multiples of 45 degrees with one bend between stations. Line lengths on the map are the sums of straight distances between stations, not of the drawn paths.

## Interpretation limits

- The network is imaginary. It ignores cost, ridership, geology, land and existing roads.
- Distances are straight lines: streets, walls, hills and riverbeds are ignored, so real walks are longer and 88% is an upper bound for a walk-to-station rule.
- A building counts once whatever its size or use, so the shares are shares of buildings, not of residents or trips.
- Footprints are machine-detected, not a survey; small ones may be sheds.
- k-means gives a good answer, not the best possible one.
- 11.8% of buildings are more than 800 m from a station, mostly at the edge of the built-up area.
- The chart and the number box cover no city building (stated on the map).
- Not checked: that the largest cluster is the whole urban area of Hargeisa (no boundary was used), overlaps between footprints, the railway result against another source, and display on LinkedIn and Facebook.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # needs the GDAL command-line tools and the Day 3 package's footprint file
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi (about a minute)
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

`make_map.py` reads only `data/` and downloads nothing. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical PNGs, CSVs and JSON (SHA-256 compared). `prepare_data.py` was run once; its output was not re-run for a byte comparison.

## Version 1

2026-11-07, the first build.

## Version 2 (2026-11-07): the same map in a light palette

The user asked for the map's colours to follow two sample maps from a friend, colours only. Version 2 is the same map, data and numbers (88.2% within 10 minutes, 31.0% within 5) on a cream page. Fonts, layout and wording are unchanged and nothing was taken from the samples except colour. Version 1 (dark) and its files are kept unchanged.

- Files: `outputs/Hargeisa_Metro_Day08_Utopia_v2.png` (3600 x 4200 px), `_v2_600dpi.png` (7200 x 8400 px), `_v2_facebook.jpg` (1755 x 2048 px), `Hargeisa_Metro_Key_numbers_v2.json`; posting copies in `../day8_linkedin maps/` and `../day8_facebook maps/`. Scripts: `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`. The CSVs are not repeated: `make_map_v2.py` recomputes them and stops unless they are byte-identical to version 1's.
- Colours (sampled from the two images): page cream `#FBF8F1`, land cream `#F0E9DF`, navy ink `#182A36`, ochre `#C68A0C`, teal `#1E788A`, terracotta `#C05436`, purple `#5A3696`, stone `#C6C3B4`. Lines 1 to 4 are purple, teal, ochre and terracotta. Buildings: navy within 400 m, pale teal within 800 m, pale terracotta further, stone outside the city.
- Not from the samples: the pale teal and pale terracotta are lighter versions of the sample colours, and the small-note grey `#6F6A5B` is the sample's grey-brown made darker (`#96907E` is only 3.0:1 on the cream page; this one is 5.1:1). The samples have no green, so the fourth line is terracotta.
- Checks done: the 19 checksums of version 1 were re-verified unchanged; the version 2 numbers equal version 1's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the render was looked at in full and in a close crop.
- Not checked: appearance on a phone or in dark mode, colour-blind legibility, and display on LinkedIn and Facebook.

```bash
MAP_DPI=600 python3 -I make_map_v2.py   # then
python3 -I make_map_v2.py               # 300 dpi last
python3 package_outputs_v2.py && python3 add_version2_metadata.py
```
