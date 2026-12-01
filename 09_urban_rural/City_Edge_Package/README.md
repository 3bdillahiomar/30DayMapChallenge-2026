# Where does the city end?

Day 9: Urban-rural | #30DayMapChallenge 2026 (second Day 9 map; the first is `../Built_Land_Package/`)

## The main idea

Three cities at one scale: how far from the middle of the city do the buildings reach? Each circle is 12 km in radius, and the cells show how many buildings stand in each hectare. **Half of Hargeisa's buildings are within 3.1 km of the centre; in Borama the distance is 1.6 km and in Berbera 1.1 km.** Borama and Berbera are compact: 64% and 76% of their buildings lie within 2 km, against 23% in Hargeisa. Outside the main group of buildings stand 6.8% of the buildings within 12 km in Hargeisa, 20.9% in Borama and 16.2% in Berbera.

| | Hargeisa | Borama | Berbera |
| --- | --- | --- | --- |
| Buildings within 12 km | 190,333 | 38,112 | 18,131 |
| Half of them within | 3.13 km | 1.62 km | 1.15 km (1.1 on the map) |
| Edge of the city (99 in 100 of its buildings inside) | 6.76 km | 3.05 km | 3.61 km |
| Within 1 km of the centre | 6% | 26% | 41% |
| Within 2 km | 23% | 64% | 76% |
| Within 5 km | 81% | 85% | 96% |
| Within 10 km | 98% | 96% | 99% |
| Outside the city (not in the main group) | 6.8% | 20.9% | 16.2% |

The centre is the median position of the city's buildings, not an official centre. The city is the largest group of buildings linked by gaps shorter than 150 m (177,306, 30,145 and 15,185 buildings).

## Contents

- `outputs/City_Edge_Day09_UrbanRural_v1.png`: 3600 x 4200 px (1.0 MB); `_600dpi.png` at 7200 x 8400 px (2.3 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.57 MB).
- `outputs/City_Edge_Distances.csv` (the table above with more percentiles), `City_Edge_Sensitivity.csv` (what changes with the centre, the counting radius and the 150 m rule) and `City_Edge_Key_numbers.json`.
- `data/`: for each city `<city>_buildings.geojson.gz` (the footprints in a 28 km square, EPSG:32638, openable in QGIS) and `<city>.npz` (building positions, city masks, centre), plus `prepare_log.json`.
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day9_linkedin maps/` and `../day9_facebook maps/` (shared with the Built_Land map).

## Data source and reuse

Google Open Buildings v3 (Google Research), tiles 163 and 3d9, the files downloaded on 6 November 2026 for the Day 6 Berbera package. They are not copied here: `prepare_data.py` reads them from `../../06_vintage/Berbera_Plan_Package/downloads/` and checks their SHA-256. Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. The imagery dates are not in the file.

Why not the footprint files of earlier days: they were cut for other purposes. The Berbera cut-out reaches only about 7 km from its centre, and the Hargeisa file has 190,035 footprints against 194,484 in the same-rule cut here (the reason was not investigated). All three cities are cut the same way: a 28 km square (+-14 km) around a seed point, from the raw tiles. The new centres came out exactly where the earlier packages put them (shift 0 m), and the city counts match Day 6 (15,185) and Day 8 (30,145); Hargeisa is 10 lower than before (177,306 against 177,316) because 11 footprints with a repeated plus code were dropped.

## Method

1. Cut each city's square from the tiles; give each footprint a position (the centre of its bounding box).
2. Find the city: the largest group of positions linked within 150 m. The centre is the median easting and northing of that group.
3. Measure the straight-line distance from the centre to every building within 12 km. Half-way distance = the median; city edge = the 99th percentile of the city's buildings.
4. Count buildings per 100 m cell for the circles; draw the share of buildings within each distance for the chart.

## Interpretation limits

- **The centre.** It is the middle of the buildings, not downtown. Hargeisa's densest 500 m square is 2.8 km from it; measured from there the half-way distance would be 4.0 km instead of 3.1 (Borama 1.7 against 1.6, Berbera 1.3 against 1.15).
- **The city edge depends on the 150 m rule.** With 250 m it would be 8.8, 4.4 and 3.9 km; with 100 m, 6.6, 2.9 and 2.4 km (Hargeisa, Borama, Berbera). The half-way distance does not depend on it.
- **The counting radius.** The half-way distance moves by at most 0.17 km when the radius goes from 8 to 14 km. The distance holding 9 in 10 buildings does not stay put (Borama 4.1 km at 8 km, 7.0 km at 12 km), which is why it is not used.
- A building counts once whatever its size or use: shares are of buildings, not of people.
- Footprints are machine-detected from imagery of unknown date; detection may differ between cities, so the 7%, 21% and 16% outside the city may partly reflect that.
- Berbera is on the coast, so half of its circle is sea. The shares are not affected, but the circle looks emptier.
- Distances are straight lines.
- Not checked: the footprints against a survey or the ground, the centres against local views of where the centre is, the Google licence terms, and display on LinkedIn and Facebook.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # needs the GDAL command-line tools and the Day 6 package's tiles (about 2 minutes)
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

`make_map.py` reads only `data/` and downloads nothing. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical PNGs, CSVs and JSON (SHA-256 compared). `prepare_data.py` was run three times while the package was built (the first two before a bug in a logged coordinate conversion was fixed); its final outputs were not re-run for a byte comparison.

## Version 1

2026-11-07, the first build. Chosen by the user from three ideas after the first Day 9 map (`../Built_Land_Package/`, left in place).

## Version 2 (2026-11-07): Burco instead of Berbera

The user asked to change Berbera to Burco. Version 2 shows **Hargeisa, Burco and Borama**; version 1 (Berbera) and its files are kept unchanged. The map says "Burco" as the user wrote it; the GHSL layer and the data files spell it "Burao".

| | Hargeisa | Burco | Borama |
| --- | --- | --- | --- |
| Buildings within 12 km | 190,333 | 75,804 | 38,112 |
| Half of them within | 3.13 km | 1.94 km | 1.62 km |
| Edge of the city (99 in 100 of its buildings inside) | 6.76 km | 4.43 km | 3.05 km |
| Within 1 km of the centre | 6% | 19% | 26% |
| Within 2 km | 23% | 52% | 64% |
| Within 5 km | 81% | 87% | 85% |
| Within 10 km | 98% | 99% | 96% |
| Outside the city (not in the main group) | 6.8% | 16% | 20.9% |

Burco's city has 63,401 buildings (the next-largest group has 2,051). Hargeisa's and Borama's numbers are identical to version 1 (checked in `add_version2_metadata.py`).

- **Files:** `outputs/City_Edge_Day09_UrbanRural_v2.png` (3600 x 4200 px), `_v2_600dpi.png`, `_v2_facebook.jpg`, `City_Edge_Distances_v2.csv`, `City_Edge_Sensitivity_v2.csv`, `City_Edge_Key_numbers_v2.json`; `data/burao.npz`, `data/burao_buildings.geojson.gz`, `data/prepare_log_v2.json`; scripts `prepare_data_v2.py`, `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`. Posting copies sit beside the version 1 ones in `../day9_linkedin maps/` and `../day9_facebook maps/`.
- **Burco's data:** tile 3d9 of Google Open Buildings v3 (the file already in the Day 6 package's downloads; checksum asserted), cut by the same rule as the others: a 28 km square around a seed point. The seed is the vertex mean of the GHSL polygon "Burao" from the first Day 9 map, rounded to 10 m; the centre on the map is the median position of the city's buildings (631 m west and 737 m south of the seed).
- **Burco's limits:** the city edge depends on the 150 m rule (5.08 km with 250 m, 3.82 km with 100 m); the half-way distance does not (the densest 500 m square is 91 m from the centre, and the half-way distance is 1.94 km from either). Separate groups of buildings can be seen 5 to 8 km north and south of the centre; what they are was not checked. Burco's footprints come from a different tile than Hargeisa's and Borama's, so imagery date and detection quality may differ. All version 1 limits apply.
- **What changed on the map:** cities are ordered from the widest to the tightest (Burco is in the middle); each city keeps its version 1 colour (Burco takes Berbera's lilac); the subtitle names all three; the coast note is gone because Burco is inland.
- **Checks:** the 20 checksums recorded for version 1 were re-verified unchanged before the version 2 block was added to `SOURCE_METADATA.json`; two consecutive 600 dpi and 300 dpi runs of `make_map_v2.py` gave byte-identical outputs; the version 1 outputs did not change.

## Version 3 (2026-11-07): version 2 in a light palette

The user asked for the same light template as Day 7 and Day 8 version 2 (colours read from two sample maps a friend sent; fonts, layout and wording unchanged) on the version 2 map, and for it to be saved in its own folders. Version 3 is the same map, data and numbers as version 2 (Hargeisa, Burco and Borama); versions 1 and 2 (dark) and their files are kept unchanged.

- **Files:** `outputs/City_Edge_Day09_UrbanRural_v3.png` (3600 x 4200 px), `_v3_600dpi.png` (7200 x 8400 px), `_v3_facebook.jpg` (1755 x 2048 px), `City_Edge_Key_numbers_v3.json`; scripts `make_map_v3.py`, `package_outputs_v3.py`, `add_version3_metadata.py`. The two CSVs are not repeated: `make_map_v3.py` recomputes them and stops unless they are byte-identical to version 2's.
- **Posting folders (dedicated):** `../city_edge_linkedin maps/` (the 300 and 600 dpi PNGs) and `../city_edge_facebook maps/` (the JPEG). Version 2's copies stay in `../day9_linkedin maps/` and `../day9_facebook maps/`.
- **Colours:** cream page; the three cities keep their hue families (Hargeisa ochre, Burco purple, Borama teal); text, the centre cross and the dotted rings are navy. Density now runs from pale stone to navy, the denser the darker (version 2 ran dark to white), in five classes evenly spaced in lightness. The palette is saved in `../../template_light_palette.json`.
- **Not from the samples:** the small-note grey and the small ochre text are the samples' colours made darker for contrast; the three middle steps of the density ramp are blends between the sample's stone and navy; the samples have no lilac, so Burco's lilac became purple.
- **Limits of the new look:** the lightest class (1 to 2 buildings per hectare) is a pale stone only 1.7:1 against the cream disc, so isolated countryside cells are fainter than in version 2; the two darkest classes are close in colour.
- **Checks done:** the 36 checksums recorded for versions 1 and 2 were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v3.py` stops unless the key numbers and both CSVs equal version 2's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full.
- **Not checked:** how the colours look on a phone or in dark mode, colour-blind legibility (ochre, purple and teal rings), and display on LinkedIn and Facebook.

```bash
MAP_DPI=600 python3 -I make_map_v3.py   # then
python3 -I make_map_v3.py               # 300 dpi last
python3 package_outputs_v3.py && python3 add_version3_metadata.py
```

## Version 4 (2026-11-07): version 3 without the chart and the table

The user looked at version 3 and asked to remove the chart ("share of buildings within a distance of the centre") and the table ("share of buildings") from the map. Version 4 is version 3 without those two panels. Colours, data, method and every number are the same; versions 1 to 3 and their files are kept unchanged.

- **What moved:** with the two panels gone, the three circles sit in the middle of the page and the two distances under each circle ("half of the buildings within", "edge of the city at") are set large, so the page has no empty middle. The words and numbers are those of version 3.
- **What is no longer on the map:** the cumulative curves and the table (shares within 1, 2, 5 and 10 km; share outside the city). The numbers are still in `outputs/City_Edge_Distances_v2.csv`.
- **Files:** `outputs/City_Edge_Day09_UrbanRural_v4.png` (3600 x 4200 px), `_v4_600dpi.png` (7200 x 8400 px), `_v4_facebook.jpg` (1755 x 2048 px), `City_Edge_Key_numbers_v4.json`; scripts `make_map_v4.py`, `package_outputs_v4.py`, `add_version4_metadata.py`. Posting copies sit beside version 3's in `../city_edge_linkedin maps/` and `../city_edge_facebook maps/`.
- **Checks done:** the 46 checksums recorded for versions 1 to 3 were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v4.py` stops unless the key numbers and both CSVs equal version 2's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full.
- **Not checked:** how the colours look on a phone or in dark mode, colour-blind legibility, and display on LinkedIn and Facebook.
- **Note on the version 3 metadata block:** its contrast figures were corrected on 2026-11-07 (they had been copied from the Day 7 values); nothing else in that block changed.

```bash
MAP_DPI=600 python3 -I make_map_v4.py   # then
python3 -I make_map_v4.py               # 300 dpi last
python3 package_outputs_v4.py && python3 add_version4_metadata.py
```

## Clean-up of the Day 9 posting folders (2026-11-07)

The user asked to keep only two Day 9 photos and delete the rest, because there were many duplicates. Kept: `../city_edge_linkedin maps/City_Edge_Day09_UrbanRural_v4_600dpi.png` (LinkedIn) and `../city_edge_facebook maps/City_Edge_Day09_UrbanRural_v4_facebook.jpg` (Facebook). Deleted: every other posting copy (the Built Land map, City Edge versions 1 to 3, the 300 dpi copies), and the two emptied folders `day9_linkedin maps` and `day9_facebook maps`.

- Nothing unique was lost: before deleting, each file was checked to be byte-identical to the original in a package `outputs/` folder, and the originals are all still there (City Edge versions 1 to 4 in `City_Edge_Package/outputs/`, the Built Land map in `Built_Land_Package/outputs/`). The package folders were not touched.
- `SOURCE_METADATA.json` lists the deleted copies under `posting_copies_removed` (their checksums still match the originals in `outputs/`) and keeps only the two remaining files under `posting_copies`.
- Statements above that name the posting folders describe how the package was first built. Running a `package_outputs` script again would copy files back into the posting folders.
- The Day 10 series map used the version 2 PNG from `day9_linkedin maps` as its Day 9 thumbnail; `../../10_prompting_only/Series_Map_Package/series.csv` now points at the identical original in `City_Edge_Package/outputs/` (the map is unchanged).

## Version 5 (2026-11-09): version 4 without the line under the title

The user asked to remove the line under the title ("Half of Hargeisa's buildings are within 3.1 km of the centre; in Burco, 1.9 km; in Borama, 1.6 km.") and keep just the title. Version 5 is version 4 without that line. The hashtag line and the title stay and are moved slightly down so they sit centred in the title band. Everything else, and every number, is as in version 4; the three distances are still shown, larger, under the circles.

- **Files:** `outputs/City_Edge_Day09_UrbanRural_v5.png` (3600 x 4200 px), `_v5_600dpi.png`, `_v5_facebook.jpg`, `City_Edge_Key_numbers_v5.json`; scripts `make_map_v5.py`, `package_outputs_v5.py`, `add_version5_metadata.py`.
- **Posting photos:** only two are kept for Day 9, as the user asked: `../city_edge_linkedin maps/City_Edge_Day09_UrbanRural_v5_600dpi.png` and `../city_edge_facebook maps/City_Edge_Day09_UrbanRural_v5_facebook.jpg`. Version 5 replaced version 4 there; version 4's posting copies were deleted (they were byte-identical to the originals in `outputs/`, which remain).
- **Checks done:** the 44 checksums recorded for versions 1 to 4 were re-verified unchanged before the new block was added to `SOURCE_METADATA.json`; `make_map_v5.py` stops unless the key numbers and both CSVs equal version 2's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the 300 dpi render was looked at in full.
- **Not checked:** how it looks on a phone or in dark mode, and display on LinkedIn and Facebook.
