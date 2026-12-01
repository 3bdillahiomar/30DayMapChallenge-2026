# How green the land was after the rains

Day 29: Raster | #30DayMapChallenge 2026 | Version 1

The user said "go for 29" and gave no idea, so the idea is my choice: one raster, made from measured light, of the land between Borama and Hargeisa.

## What this is

The greenness (NDVI) of every 30 m cell of Sentinel-2 tile 38PLR (109.8 x 109.8 km, UTM zone 38N; Borama at the west edge, Hargeisa near the east edge) on 10 June 2026, at the end of the Gu rains. A small picture under the map shows the same land on 11 January 2026, in the dry season, in the same colours. Cells that the product classes as cloud or cloud shadow are grey. Six towns from OpenStreetMap are named; no border is drawn and no country is named.

NDVI = (near infrared - red) / (near infrared + red), from the surface reflectance of the Level-2A product. Each 30 m value is the mean of nine 10 m pixels. On both days two satellites passed ten minutes apart (Sentinel-2B over most of the tile, Sentinel-2A over the western strip); the wide pass is used where it has data and the other fills the rest.

**On 10 June 19.3 per cent of the land was clearly green (NDVI 0.3 or more): 2,309 km² of the 11,967 km² that are clear on both days. On 11 January it was 1.2 per cent (142 km²).** With other thresholds: NDVI 0.2 or more, 45.6 against 14.7 per cent; 0.4 or more, 8.6 against 0.2 per cent. The median rose from 0.157 to 0.190. 21 per cent of the land greened by 0.1 or more; 0.05 per cent lost as much.

The green is uneven. By quarter of the tile on 10 June: south-west 43.7 per cent green, north-west 16.7, north-east 8.9, south-east 8.0. Within 15 km of Tog Wajaale 23.5 per cent (January 1.0), of Borama 16.8 (2.9; only the part inside the tile), of Gabiley 10.1 (1.4), of Hargeisa 5.0 (1.4).

## Sources used

- **Copernicus Sentinel-2 Level-2A**, tile 38PLR, read without a login from the Earth Search catalogue (Element 84) and its public `sentinel-cogs` files: scenes `S2B_38PLR_20260610_0_L2A` and `S2A_38PLR_20260610_1_L2A` (10 June 2026, 07:37 and 07:47 UTC; cloud 0.5 and 0.6 per cent; processing baseline 05.12) and `S2B_38PLR_20260111_0_L2A` and `S2A_38PLR_20260111_1_L2A` (11 January 2026; cloud 0.01 and 0 per cent; baseline 05.11). Bands B04 (red) and B08 (near infrared) averaged to 30 m on the way down, and the scene classification (SCL) at 20 m. `downloads/sentinel2/files.csv` lists the 16 files with SHA-256. Credit: contains modified Copernicus Sentinel data 2026.
- **OpenStreetMap** (one Overpass request, 25 November 2026): the six town points, for labels only. © OpenStreetMap contributors, ODbL.
- The two days were picked from the catalogue as nearly cloud-free days that have both passes, one at the end of the Gu rains and one in the dry season. Nothing here says they are typical days; no other days were compared.

## Contents

- `fetch_s2.py`, `fetch_places.py` (network), `prepare_ndvi.py`, `validate_ndvi.py` (network), `make_map.py` (`MAP_DPI=600` for the large PNG), `check_post_numbers.py`, `package_outputs.py`, `repro_test.py`, `write_metadata.py`, `requirements.txt`, `Post_Day29_Green_After_Rain_LinkedIn.txt`, `SOURCE_METADATA.json`. The fetch and prepare steps also need the GDAL command-line tools.
- `outputs/Green_After_Rain_Day29_Raster_v1.png` (3600 x 4200 px, 22 MB), `_600dpi.png` (7200 x 8400 px, 71 MB), `_facebook.jpg` (1755 x 2048 px), `Green_After_Rain_Key_numbers.json`.
- `data/ndvi.npz` (both days, masks, which pass each cell comes from), `places.csv`, `ndvi_log.json`, `validation_log.json`, `repro_log.json`; `downloads/` (95 MB).
- Posting copies: `../green_after_rain_linkedin maps/` (the 300 dpi PNG and the post text) and `../green_after_rain_facebook maps/` (JPEG). The LinkedIn folder holds the 300 dpi PNG, not the 600 dpi one as on other days: the 600 dpi file weighs 71 MB and shows no more detail, because the data are 352 cells to the inch on the page.

## Interpretation limits

- NDVI measures how green the surface looks from above, not rainfall, crops or grazing. The rains themselves were not measured here: "after the rains" rests on the calendar (the Gu season, April to June) and on the greening the two pictures show. No rainfall data was read.
- "Green" at NDVI 0.3 is a rule of thumb for clearly vegetated ground; the shares at 0.2 and 0.4 are given beside it and differ a lot.
- Two single days. Greenness changes week by week, and 10 June is not the peak or the mean of the season. One year only.
- The sun stood higher on 10 June (65 to 67 degrees) than on 11 January (51 to 52 degrees), and the two days have different processing baselines. NDVI is a ratio and is little affected, but small differences between the days (a few hundredths) should not be read as change.
- Where the two passes of a day overlap they differ by 0.011 (June) and 0.005 (January) on average; that is the noise floor of the picture.
- Cloud and shadow are masked by the product's own classes (0.7 per cent of the cells in June, 0.06 per cent in January). Thin cloud or haze the product missed would lower the greenness there; the mask was not checked against the true-colour picture.
- The tile's southern part lies across an international border. No border is drawn and no country is named; the numbers are for the whole tile.
- A 30 m cell mixes trees, crops, soil and buildings. Town centres read as bare ground.

## Checks

Done (`data/validation_log.json`, 6 checks, all passed):

1. The 16 downloaded files have the SHA-256 of their list; the four catalogue records, asked again, still point to the same files with the same times.
2. For every scene and both bands, a window of 300 x 300 pixels of the 10 m data read straight from the archive and averaged here in blocks of 3 x 3 equals the downloaded 30 m values (largest difference 0.44, the rounding to whole numbers).
3. The share of cloud classes counted here in each SCL file equals the cloud cover the catalogue states (the same to four decimals of a per cent).
4. Where both passes of a day saw clear ground, the greenness differs by 0.011 (June) and 0.005 (January) on average; every value lies between -1 and 1; no cell is without data.
5. The UTM positions of the six towns by the Krüger series, written out without PROJ, equal `places.csv` within 1 mm; all lie inside the tile.
6. The shares, medians and green areas recounted from the stored whole numbers agree with the log (largest difference of a share 0.006 percentage points).

- `make_map.py` asserts the layout (town names inside the map and apart, texts inside the margins and clear of the January picture, no country named). `check_post_numbers.py` recomputes every number of the post, checks that the south-west quarter is the greenest, and that no country is named.
- `repro_test.py`: two runs of `prepare_ndvi.py` gave identical files and two runs of `make_map.py` gave byte-identical PNGs at 300 and at 600 dpi. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG at reduced size and full-size crops (Hargeisa, the bottom band) were looked at.

Not done:

- No rainfall data, no field data, no comparison with another greenness product (MODIS, Landsat).
- The cloud mask was not checked by eye against the true-colour picture. The long grey streak in the south is what the product classes as cloud or shadow; it was not examined.
- The Copernicus legal notice was not re-read; the credit line is the usual one. The OpenStreetMap town names are used as OpenStreetMap's own English names.
- How the image displays on LinkedIn and Facebook; whether LinkedIn accepts a 22 MB PNG.

## Reproduce

```bash
python3 -I fetch_s2.py                           # network, GDAL tools
python3 -I fetch_places.py                       # network
../../.venv/bin/python -I prepare_ndvi.py
../../.venv/bin/python -I validate_ndvi.py       # network
../../.venv/bin/python -I make_map.py
MAP_DPI=600 ../../.venv/bin/python -I make_map.py
../../.venv/bin/python -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py
../../.venv/bin/python -I write_metadata.py
```

## Process note

The first download was wrong. `gdalwarp` took the archive's ready-made 20 m overview instead of the 10 m pixels, so a 30 m value was not the mean of nine 10 m pixels. Check 2 found it (differences up to 125 in reflectance units). The download now passes `-ovr NONE`, the eight band files were fetched again, and everything after was rerun; the numbers above are from the corrected files (the first, wrong run gave 19.05 per cent green in June and 1.03 in January).
