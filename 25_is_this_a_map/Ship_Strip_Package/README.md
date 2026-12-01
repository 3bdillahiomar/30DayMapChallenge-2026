# A map of one place, drawn in time

Day 25: Is this a map? | #30DayMapChallenge 2026 | Version 1 (one of three Day 25 candidates)

The theme asks: "Stretch the limits of maps and blend your map with an artwork or some creative data visualization. When does something become a map and when does it stop being one?" The first candidate was a star chart (`../Sky_Above_Hargeisa_Package/`); the user asked for another idea and then chose two (a dots-only map and a strip of ships): the other is `../Wikipedia_Dots_Package/`. This one follows the layout of the first Day 18 map (title band, legend, source band, no chart panels at the bottom).

## What this is

A calendar: a year in each row (2019 to 2026), a day in each column. The colour of a square is the number of cargo ships and tankers that crossed the Bab el-Mandeb Strait on that day, from IMF PortWatch, which estimates it from ship-tracking (AIS) signals. A small map in the corner marks the place (PortWatch's point for the strait). The question of the theme is the picture itself: the place is on the small map; on the big picture east and north have been replaced by the day of the year and the year. Nothing is named on the page (the strait is named in the subtitle only), no country is tinted, no event is marked.

**2,876 days, 2019-01-01 to 2026-11-15: the strait averaged 74.0 a day in 2023 and 32.5, 33.5 and 32.7 in 2024, 2025 and 2026 (to 2026-11-15).** The step is in the data between December 2023 (65.2 a day) and January 2024 (39.4); the least day is 13 (2025-12-09) and the most 99 (2023-06-02). The map does not say why and neither does this package.

| Year | Days in the data | Mean a day | Median | Least | Most |
|---|---|---|---|---|---|
| 2019 | 365 | 53.5 | 53 | 33 | 77 |
| 2020 | 366 | 54.5 | 54 | 33 | 81 |
| 2021 | 365 | 58.8 | 59 | 29 | 83 |
| 2022 | 365 | 67.1 | 67 | 47 | 91 |
| 2023 | 365 | 74.0 | 74 | 44 | 99 |
| 2024 | 366 | 32.5 | 32 | 17 | 55 |
| 2025 | 365 | 33.5 | 33 | 13 | 55 |
| 2026 | 319 | 32.7 | 32 | 14 | 52 |

| Month | Mean a day |
|---|---|
| 2023-09 | 75.4 |
| 2023-10 | 78.6 |
| 2023-11 | 77.3 |
| 2023-12 | 65.2 |
| 2024-01 | 39.4 |
| 2024-02 | 34.9 |
| 2024-03 | 32.6 |

PortWatch names three days on which its ship-tracking source had a blackout. The count on those days and on the two days before and after:

| Day | Count | Counts, two days before to two days after |
|---|---|---|
| 2022-05-12 | 76 | 58, 71, 76, 61, 55 |
| 2023-02-14 | 69 | 64, 68, 69, 72, 73 |
| 2024-01-09 | 53 | 43, 51, 53, 43, 55 |

No dip is obvious on those days.

## Sources used

- IMF PortWatch, ArcGIS REST service `Daily_Chokepoints_Data` (no login): the whole daily series of the chokepoint `chokepoint4`, Bab el-Mandeb Strait, in one request on 2026-11-19T22:17:41Z (2,876 rows); the chokepoint's row in `PortWatch_chokepoints_database` (the point, 12.78860 N, 43.34954 E); and the service's description of the data (the definitions). The requests carry the generic User-Agent personal-map-script/1.0.
- Citation, as PortWatch gives it: "Sources: Kpler; UN Global Platform; IMF PortWatch (portwatch.imf.org)."
- Natural Earth 1:10m admin_0 countries (public domain), a copy of the file that Days 12 and 24 used, joined as one shape for the small map: "Made with Natural Earth."
- What PortWatch's documentation says was read by a subagent, not by me, from the ArcGIS items behind PortWatch's pages: the counts are built from AIS data of the United Nations Global Platform (the description names Spire, the FAQ names Kpler); a transit is a ship crossing the chokepoint boundary; a ship is not counted again within 48 hours; five kinds of ship are counted (container, dry bulk, general cargo, ro-ro, tanker) and n_total is their sum (checked here for every day); data may be revised and the latest series is recommended (the chokepoint series was revised in August 2026 after checks for AIS spoofing and incomplete transits); the data are updated weekly; no polygon or gate of the chokepoint is published, only the point. The IMF terms page that the description links to could not be read: the subagent read IMF's general copyright page (use with attribution, changes to be stated, no bulk automated download without permission) and PortWatch's FAQ (commercial redistribution: ask the IMF). This package asked for the series in one request and is a personal, non-commercial post.

## Method

- `fetch_portwatch.py` makes the three requests. `prepare_strip.py` checks that the dates run without a gap or a repeat, that every count is a whole number and that n_total is the sum of the five types in every row; puts every day in the calendar (row = year, column = the day of the year in a leap year's calendar, so 29 February is column 60 and is empty in other years); and makes the small map (Natural Earth's land joined as one shape in the box 32 to 54 E, 6 to 24 N, equirectangular, true scale at 15 N, with PortWatch's point).
- `make_map.py` colours each square with a ramp from pale (10 ships) to deep (100); the least day is 13 and the most 99, so nothing is clipped. Days without data are paper-coloured: 29 February in years that are not leap years and the days after 2026-11-15.

## Contents

- `fetch_portwatch.py` (network), `prepare_strip.py`, `validate_strip.py` (network), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day25_Ship_Strip_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Ship_Strip_Day25_IsThisAMap_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Ship_Strip_By_Year.csv`; `Ship_Strip_Key_numbers.json`.
- `data/daily.csv` (date and counts for every day), `data/grid.npz`, `data/locator.npz`, `data/strip_log.json`, `data/validation_log.json`; `downloads/` (the three PortWatch answers and the Natural Earth file).
- Posting copies: `../ship_strip_linkedin maps/` (600 dpi PNG and the post text) and `../ship_strip_facebook maps/` (JPEG).

## Interpretation limits

- The counts are estimates from ship-tracking signals: a ship that switches its signal off, or sails where the source does not hear it, is not counted; a ship that crosses twice within 48 hours is counted once.
- Only five kinds of ship are counted (container, dry bulk, general cargo, ro-ro and tanker): "cargo ships and tankers" is the exact phrase. Passenger ships, fishing boats and warships are not in the counts.
- PortWatch publishes the chokepoint as a point; the small map marks that point, not a gate.
- The series is revised from time to time; the numbers are those of 2026-11-19T22:17:41Z and may be different later.
- From March, in years that are not leap years, a day is one column to the right of its place in a plain calendar, because column 60 stays empty.
- The small map is equirectangular, true scale at 15 N; its 500 km bar is true on that parallel.

## Checks

Done (`data/validation_log.json`, 2026-11-19T22:21:37Z; 7 checks, all passed):

- The whole series asked for again from the service: 2,876 rows in the file, 2,876 now, 0 days with other counts.
- The service's own statistics (count, mean, least and most of n_total for each year, `outStatistics`) equal the numbers computed here (largest difference 0).
- The service finds 0 rows where n_total differs from the sum of the five types (a `where` clause with the sum); its first and last dates (2019-01-01, 2026-11-15) and its 2,876 rows are the 2,876 days from the first to the last.
- The description of the data, asked for again, says what is quoted above (a transit, the 48 hours, n_total as the sum): in the file on disk and on the service now; the file is the same as on disk.
- 300 random days were found in the calendar again with another way of finding the column: 0 differ; the number of empty squares is 52, as expected.
- The point of the strait, asked for again from the service, is the same; it lies in the sea (ray casting in Natural Earth's land; two points of the sea and three of the land were tested as controls and came out right) and inside the small map.
- The yearly and monthly means were computed again with SQLite and equal the log's; the three blackout days have the values 76, 69, 53.
- `make_map.py` asserts the layout and that nothing on the page names a country, a sea or a place.
- Two runs of `prepare_strip.py` gave identical files; two runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG and the final Facebook JPEG were looked at.
- The numbers in the post were recomputed from the tables.

Not done:

- PortWatch's terms of use (the page was not readable) and a check of the subagent's reading of PortWatch's pages; whether the counts match another count of ships (for example the Suez Canal Authority's); how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_portwatch.py   # network; three requests
python3 -I prepare_strip.py
python3 -I validate_strip.py    # network
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The idea was offered on 2026-11-19 among four (lines of height, rain in space and time, a map of dots only, a strip of ships) when the user asked for another idea for Day 25, and the user chose this one and the dots-only map. PortWatch's series had been looked at on 2026-11-15 for the Somaliland sea notes; the numbers here are recomputed from a new request. Things changed on the way: the first wording said "ships"; PortWatch counts only five kinds (cargo ships and tankers), so the map says that; the sea test of the point first had no controls and now has five.
