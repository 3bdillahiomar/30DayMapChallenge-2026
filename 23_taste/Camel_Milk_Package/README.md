# Where the world's camel milk comes from

Day 23: Taste | #30DayMapChallenge 2026 | Version 1

Theme text (30daymapchallenge.com, read 2026-11-18): "Food, drink or something else which you can taste."

## What this is

The raw camel milk produced in 2024 by each of the 29 countries that FAOSTAT lists, as one circle per country (area = tonnes) on Natural Earth land, in a Lambert azimuthal equal-area projection centred on 45 E, 20 N. The world total is 4,187,669 t. **Kenya (1,098,082 t) and Somalia (999,967 t) made 50.1 per cent of it, and FAO flags both figures I** (value imputed by a receiving agency). Only 6 of the 29 countries have an official figure (flag A: Pakistan, Mali, Niger, Kazakhstan, Turkmenistan, Mongolia); together they are 33.5 per cent of the total. So a solid circle is an official figure and a hollow one a value flagged E (estimated, 6 countries) or I (imputed, 17 countries). Under the map are two bars: the shares of the five largest producers, and the share of the total that is official.

Nothing is estimated by this package; every number is FAO's. The user gave no idea for the day, so the topic is my choice (a drink; the FAO data put Somalia among the two largest producers; the alternative would have been FAO's food balance sheets).

## What the map shows

Raw milk of camel, 2024 (FAOSTAT item 1130). Milk animals are FAO's number of camels milked, with its flag. Where there is a flag, A is an official figure, E an estimated value, I a value imputed by a receiving agency.

| Rank | Country (FAO name) | Tonnes | Share of world (%) | Flag | Milk animals | Drawn |
|---|---|---|---|---|---|---|
| 1 | Kenya | 1,098,082 | 26.22 | I | 1,679,624 I | yes |
| 2 | Somalia | 999,967 | 23.87 | I | 2,509,152 I | yes |
| 3 | Pakistan | 968,000 | 23.11 | A | 431,000 A | yes |
| 4 | Mali | 299,181 | 7.144 | A | 452,161 A | yes |
| 5 | Ethiopia | 229,858 | 5.489 | E | 277,281 I | yes |
| 6 | Saudi Arabia | 136,204 | 3.253 | E | 278,528 E | yes |
| 7 | Niger | 111,170 | 2.655 | A | 248,312 I | yes |
| 8 | United Arab Emirates | 90,684 | 2.165 | E | 353,139 I | yes |
| 9 | Sudan | 61,493 | 1.468 | I | 1,692,098 I | yes |
| 10 | Chad | 36,598 | 0.874 | I | 297,247 I | yes |
| 11 | Mauritania | 26,875 | 0.642 | I | 110,065 I | yes |
| 12 | China, mainland | 22,730 | 0.543 | I | 124,225 I | yes |
| 13 | Qatar | 17,190 | 0.41 | I | 29,371 I | yes |
| 14 | Kazakhstan | 16,313 | 0.39 | A | 90,000 E | yes |
| 15 | Algeria | 15,407 | 0.368 | I | 102,669 I | yes |
| 16 | Eritrea | 12,477 | 0.298 | I | 78,341 I | yes |
| 17 | Morocco | 9,661 | 0.231 | I | 37,548 I | yes |
| 18 | India | 7,976 | 0.19 | E | 47,329 E | yes |
| 19 | Afghanistan | 6,817 | 0.163 | I | 21,644 I | yes |
| 20 | Turkmenistan | 6,201 | 0.148 | A | 125,751 I | yes |
| 21 | Djibouti | 6,141 | 0.147 | I | 30,926 I | yes |
| 22 | Yemen | 3,353 | 0.08 | E | 123,546 I | yes |
| 23 | Libya | 2,246 | 0.054 | I | 10,983 I | yes |
| 24 | Tunisia | 1,109 | 0.026 | I | 3,652 I | yes |
| 25 | Mongolia | 827 | 0.02 | A | 75,568 A | yes |
| 26 | Senegal | 416 | 0.01 | I | 1,118 I | yes |
| 27 | Iraq | 397 | 0.009 | I | 5,919 E | yes |
| 28 | Burkina Faso | 268 | 0.006 | E | 2,533 E | yes |
| 29 | Russian Federation | 28 | 0.001 | I | 182 I | no |

- 12 countries of 20,000 t or more are labelled (name and thousand tonnes); 16 smaller circles are not. The Russian Federation (28 t) is outside the frame and is not drawn.
- The series from 1961 is not shown: it has breaks that come from FAO's sources and imputation (Kenya's figures jump by several times in 1970, 2007, 2008 and 2019; Pakistan's begin in the 1990s).

## Sources used

- FAOSTAT, Crops and livestock products, bulk file `Production_Crops_Livestock_E_All_Data_(Normalized).zip` from https://bulks-faostat.fao.org/production/ (33,921,825 bytes; the files inside are dated 2025-12-23, the server's last-modified header 2025-12-31; downloaded on 2026-11-18 with curl and the generic client name; `fetch_faostat.py` makes the same request and was run only on its "already fetched" path, to verify the file; SHA-256 `c5835418...6853`). Item 1130 "Raw milk of camel", year 2024, elements 5510 Production (t) and 5318 Milk Animals (head), with FAO's flag.
- FAO database terms of use (https://www.fao.org/contact-us/terms/db-terms-of-use/en/, read 2026-11-18): datasets are licensed CC BY 4.0 with additional terms; attribution must follow "FAO. [year of last update]. [Name of database: Name of dataset]. [Accessed on DD Month YYYY]. [URL] Licence: CC-BY-4.0."; FAO must not be represented as having participated in or endorsed the use; datasets are not to be used in conjunction with the promotion of a commercial enterprise. The image carries "FAO. 2025. FAOSTAT: Crops and livestock products ... Accessed on 18 November 2026. fao.org/faostat. Licence: CC-BY-4.0. FAO has not endorsed this map." The year 2025 is that of the file; the dataset page was not opened to check its "last update" year.
- Natural Earth 1:50m land, 1:10m countries (5.1.1) and 1:10m land boundary lines (5.1.0), copies of the files of Days 7 and 12 (SHA-256 asserted). Public domain; "Made with Natural Earth." (terms read 2026-11-18).
- FAO's live data service (faostatservices.fao.org) answers HTTP 401 without an authorisation header and was not used.
- No other data are used.

## Method

- `fetch_faostat.py` downloads the zip (never twice), records the answer's headers and the request time, and unpacks it into a separate new directory. The zip of this build was downloaded with curl before the script was written.
- `prepare_data.py` takes item 1130 for 2024, leaves out FAO's aggregates (area codes of 5000 and above) and "China" (code 351, the sum of mainland China, Hong Kong, Macao and Taiwan) in favour of "China, mainland" (code 41), and asserts that the 29 countries add up to FAO's own "World" row. It joins each country to Natural Earth by its UN M49 number (no names are matched), puts the circle at the area-weighted centroid of the country's largest polygon (Natural Earth's label point if the centroid lies outside: Somalia), and projects land and borders.
- `make_map.py` draws the circles (largest first, area proportional to tonnes: 1,290,000 t per square inch), the labels, the key and the bars.

## Contents

- `fetch_faostat.py` (network), `prepare_data.py`, `validate_camel.py`, `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day23_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Camel_Milk_Day23_Taste_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Camel_Milk_by_Country_2024.csv` (the 29 countries); `Camel_Milk_Key_numbers.json`.
- `data/camel_milk_2024.csv` (the table with positions), `data/geometry.npz` (projected land and borders), `data/camel_milk_log.json`, `data/validation_log.json`; `downloads/` (the FAO zip and its unpacked files; three Natural Earth files).
- Posting copies: `../camel_milk_linkedin maps/` (600 dpi PNG and the post text) and `../camel_milk_facebook maps/` (JPEG).

## Interpretation limits

- The figures are FAO's and for most countries not official: of the 29 values, 6 are flag A, 6 flag E and 17 flag I. Kenya and Somalia are both I. How FAO made the imputed values was not examined, and the map cannot say how much camel milk is really produced. FAO's flag text for I is "Value imputed by a receiving agency"; which agency is not stated in the files, so the image says "imputed" and does not say who imputed.
- A circle marks a country, not the place of production.
- FAO reports Somalia as one country (M49 706), so Somalia is drawn from Natural Earth's polygons SOM and SOL together and the boundary line between the two is not drawn; no name for either appears on the image. All other Natural Earth land boundary lines are drawn alike (thin, solid), whatever their class (international, disputed, indefinite, line of control, and others).
- The table holds the 29 countries FAO lists for 2024. A country that is absent has no FAO value for 2024; that is not the same as no production, and was not examined.
- Raw milk in tonnes only: no litres, no per-person or per-camel figure, no consumption.

## Checks

Done (`data/validation_log.json`, 2026-11-18T11:29:12Z):

- The SHA-256 of every source file is asserted; the 29 country rows add up to FAO's "World" row (4,187,669.19 t); each country joins to exactly one Natural Earth polygon by M49 number (asserted).
- PROJ's own `laea` (gdaltransform, same sphere and centre) equals the numpy projection at 3,000 places within 0.0 m (test: below 1 m).
- FAO's own regional rows in the same file equal the sums of the country rows that Natural Earth places in those regions (this tests the join and the choice of rows, not FAO's numbers):
  - World: FAO row 4,187,669.19 t, sum of country rows 4,187,669.19 t
  - Africa: FAO row 2,910,949.18 t, sum of country rows 2,910,949.18 t
  - Eastern Africa: FAO row 2,346,524.66 t, sum of country rows 2,346,524.66 t
  - Asia: FAO row 1,276,691.68 t, sum of country rows 1,276,691.68 t
  - Southern Asia: FAO row 982,793.03 t, sum of country rows 982,793.03 t
  - Europe: FAO row 28.33 t, sum of country rows 28.33 t
- All 28 circle centres lie inside a polygon of their own country. The shares in the log (50.1 and 33.5 per cent) are recomputed from the CSV.
- `make_map.py` asserts that the titles fit the page, that each country label fits inside its circle or finds a free place outside, that no two labels overlap, that every label in a bar fits its segment, and that the sources band fits. The first run stopped because "Ethiopia 5.5%" did not fit its segment; the bar labels now have two lines.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG was looked at in several versions; two crops of the 600 dpi PNG (the Horn of Africa, where no boundary line is drawn between the two Natural Earth polygons that make up Somalia; the size key) were looked at on an earlier render that differs from the final one in the width of the key box and the wording of two labels; the final Facebook JPEG was opened.
- The numbers in the post (4.19 million; 1.10 and 1.00 million; 50.1 per cent; 0.97 and 0.30 million; 6 of 29; a third; both flagged as imputed; the two biggest circles hollow) were recomputed from the tables.

Not done:

- A second source for FAO's numbers (the live service needs authorisation); how FAO imputes the values for Kenya and Somalia; the "year of last update" on FAO's dataset page; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_faostat.py          # network; skips what is already there
python3 -I prepare_data.py
python3 -I validate_camel.py
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

I first checked that FAO's open files hold the data: the food balance sheet file and the production file both exist, and the live API needs authorisation. The production file shows that the headline countries are imputed, which became the point of the map: the symbol shows the flag. A first render had the size key too large for its row and the bracket label on top of the bar title; the key moved into the frame and the bars were re-spaced. The legend and bar labels first said "by FAO"; the flag text does not say who imputed, so the words were removed.
