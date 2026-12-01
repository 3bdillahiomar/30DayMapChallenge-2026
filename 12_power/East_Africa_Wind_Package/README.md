# Wind power in East Africa

Day 12: Power | #30DayMapChallenge 2026

## What this is

Mean wind power density at 100 m above the ground (Global Wind Atlas 4.0, a modelled long-term average) over the land of ten East African countries, in seven classes from under 100 to 800 W/m² and over. Country shapes, boundary lines, lakes and twelve cities come from Natural Earth 1:10m. The map fills the window: the mapped countries carry the wind colours, other land is a flat neutral tone, the sea and the lakes stay the window colour. No country names and no statistics are printed on the image.

Half of the mapped land is under 100 W/m² (median 99.5). 10.75% is at 300 W/m² or more (about 456,000 km²): 82% of that land is in the five Horn units (Somalia, Somaliland, Ethiopia, Eritrea, Djibouti), 10.5% in Kenya and 6.5% in Tanzania. Figures per country are in `outputs/East_Africa_Wind_By_Country.csv`.

## Which countries

"East Africa" here is the Horn and the core of the East African Community: Eritrea, Djibouti, Ethiopia, Somalia, South Sudan, Kenya, Uganda, Rwanda, Burundi and Tanzania. This is a choice, not a standard. Natural Earth's own "Eastern Africa" label (the UN list) would add Malawi, Mozambique, Zambia, Zimbabwe, Madagascar and the island states; Sudan and the DR Congo are in neither list. To map another set, change `REGION` and `WIND` in `prepare_data.py` and download the extra Atlas files.

## Boundaries

Lines are drawn as Natural Earth classes them, with no change of mine:

- Natural Earth has Somaliland as a unit of its own, so the tables have eleven units. The Atlas's Somalia file covers both.
- Solid: "International boundary". Dashed: "Disputed" (Somaliland-Somalia, South Sudan-Kenya, South Sudan-Sudan, South Sudan-Ethiopia, Tanzania-Malawi) and "Indefinite" (Somalia-Ethiopia).
- No country is named on the map. Twelve cities are marked for orientation only; the map does not say which is a capital.

## Sources used

- Wind: Global Wind Atlas, country files of mean power density at 100 m for DJI, RWA, BDI, ERI, UGA, SSD, KEN, TZA and ETH, downloaded openly on 2026-11-12 from `https://globalwindatlas.info/api/gis/country/<ISO3>/power-density/100` (each in its own folder under `downloads/global_wind_atlas/`, with request and server headers), plus the Somalia file already in `../Wind_Power_Package/`. EPSG:4326, 0.0025 degree cells on one common lattice, Float32.
- Version: the files are served from a folder named `country_tifs_v4` and dated 12 and 13 June 2025; DTU Wind and Energy Systems released Global Wind Atlas 4.0 on 18 June 2025 (DTU news item), with funding from the World Bank's ESMAP. They are therefore credited as version 4.0. The Atlas's own release notes and terms of use would not load (the site is a JavaScript application), so neither was read.
- Licence of the Atlas: not read. Secondary catalogues list CC BY 4.0. Read the terms on globalwindatlas.info before republishing.
- Map: Natural Earth 1:10m, downloaded on 2026-11-12 from naciscdn.org: `ne_10m_admin_0_countries` 5.1.1, `ne_10m_admin_0_boundary_lines_land` 5.1.0, `ne_10m_lakes` 5.0.0, `ne_10m_populated_places_simple` 5.1.2. Natural Earth is public domain as I know its terms; they were not re-read in this session. The scripts read the zips directly; the `extracted/` folders are only for looking.

Checksums are in `SOURCE_METADATA.json`.

## Contents

- `prepare_data.py` (run with `python -I`; needs numpy and the GDAL command-line tools), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `validate_wind.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day12_East_Africa.txt`, `SOURCE_METADATA.json`.
- `outputs/East_Africa_Wind_Day12_Power_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `East_Africa_Wind_By_Country.csv`, `East_Africa_Wind_Key_numbers.json`.
- `data/` (the 500 m grid, line work and logs) and `downloads/`.
- Posting copies: `../east_africa_wind_linkedin maps/` (600 dpi PNG and the post text) and `../east_africa_wind_facebook maps/` (JPEG).

## Interpretation limits

- A modelled long-term average, not measurements. Not checked against measured wind.
- Power density is not what a wind farm would produce; it ignores grid, roads, ownership, security, cost and protected land.
- The Atlas has an artefact at the Equator, visible as a thin line through Uganda, Kenya and Somalia. Averaged over the land of those three, the row mean falls from 134.6 to 87.2 W/m² (35% lower) between latitude 0.0000 and -0.0025, where the typical row-to-row change is 0.23. Five kilometres away the means are 112.0 (north) and 96.4 (south), so the disturbance is concentrated within a few kilometres of the line. Over the first quarter degree the north is still higher (118.0 against 99.3); I cannot say whether that part is real. It is in the source data and was left as it is.
- 4,367.5 km² of the mapped countries (0.10%) have no Atlas value and show as "not mapped": 2,515.8 km² in the strip Natural Earth gives to Kenya at the Ilemi Triangle (about 34.7-35.5 E, 4.6-4.9 N), 1,139.8 km² along the South Sudan-Sudan line, and slivers elsewhere. The Atlas's country files stop at different lines from Natural Earth there.
- "Land" is a Natural Earth country cell that is not a Natural Earth lake. Small lakes and reservoirs narrower than a 500 m cell keep the wind colour.
- The seven classes are those of the Somalia map. Half the region falls in the lowest one, so the map says little about differences below 100 W/m².
- The projection is equal-area (Lambert azimuthal, centred 3 N, 37.5 E). Shapes far from the centre are slightly sheared and straight up is true north only near 37.5 E or the latitude of the centre, which is where the north arrow is placed.

## Check

`validate_wind.py` (results in `data/validation_log.json`):

- Grid against the source at 6,000 random land cells: median relative difference 1.0%, 90th percentile 10.1%; 96.6% of the sample falls in the same class; the share at or above 300 W/m² is 10.73% by the grid and 10.85% by the native cells.
- Joins between countries: neighbouring cells across two units differ by 2.5% at the median, against 2.3% inside one unit, so there is no jump at any border.
- Overlaps: 17 pairs of country files have a value for the same native cell (5,986 to 94,910 cells each); every value is identical. Together with the unit check of the Somalia file in the Somalia package, this says the ten files are one model in one unit.
- The Equator step, as above.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the Facebook JPEG was made twice with identical bytes.

## Reproduce

```bash
python3 -I prepare_data.py
python3 -I validate_wind.py
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

This map replaced a zoom on the coast from Zeila to Berbera, which the user rejected: with only one country's wind file the neighbouring countries were blank and the land looked cut out. The same problem is avoided here by mapping ten countries and drawing the rest of the land in a neutral tone.

While fetching the nine extra files I noticed the download path says `country_tifs_v4`. The Somalia map had credited "Global Wind Atlas v3"; that was wrong and is corrected there too.

Two renders were criticised. The palest class and the water were almost the same colour, which matters here because half the land is in that class, so the palest class was made a little yellower. The Aldabra atolls sat directly under the last legend row, so the legend was moved up.
