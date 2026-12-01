# Africa, drawn by water

Prompting only (kept with Day 10) | #30DayMapChallenge 2026

## What this is

Africa drawn only with its rivers and lakes, from one written prompt and no manual drawing: 819,709 river reaches from HydroRIVERS (388,733 of stream order 3 and above, plus 430,976 smaller ones in the Sahara and the dry south-west so that they do not leave a hole) and 530 HydroLAKES lakes of 10 km2 or more. No coastline, borders, land fill, basemap or graticule: the continent, Madagascar included, emerges from the water network. Line width and brightness follow mean discharge (largest reach 39,637 m3/s, the Congo); lakes take the brightest colour.

## The prompt

```
Make a finished, publication-quality map entirely on your own. No questions, no manual steps from me.

Topic: Africa drawn only with its rivers and lakes. No borders, no coastline, no land fill. The shape of the continent should emerge from the water network alone.

Data: download the HydroRIVERS Africa shapefile and HydroLAKES from hydrosheds.org. If that download fails, fall back to Natural Earth 1:10m rivers_lake_centerlines and lakes, and tell me which source you used.

Method: reproject to a Lambert azimuthal equal-area projection centred on Africa (lat 5, lon 20). Keep rivers of stream order 3 and above so the map is dense but readable. Scale line width and brightness by river size (discharge or stream order), so the Nile, Congo, Niger and Zambezi read as bright trunks and small tributaries as faint threads. Fill lakes in the same colour as the brightest rivers. Include Madagascar.

Design: near-black background (#0b0f14), rivers in a single cool hue running from dim blue-grey for small streams to bright cyan-white for main stems, with slight transparency so dense basins glow. No basemap, no graticule, no borders. Label only the Nile, Congo, Niger, Zambezi, Orange, Lake Victoria, Lake Tanganyika and Lake Chad in small, light, letter-spaced italics that follow or sit beside the feature. Title bottom-left: "Africa, drawn by water". One-line subtitle stating how many river segments are drawn. Small credit line: "Data: HydroSHEDS (HydroRIVERS, HydroLAKES)". Portrait 4:5, 300 dpi.

Process: write the script, run it, open the PNG and critique it as a cartographer. Check that the Sahara is not a blank hole that breaks the outline (lower the stream-order cut-off there if needed), that the main rivers stand out from tributaries, that labels do not collide, and that nothing is clipped. Fix and re-render until it is clean.

Deliver: the PNG, the script, and a two-sentence caption saying what the map shows and that it was made by prompting only.
```

## Source used

HydroRIVERS v1.0 Africa and HydroLAKES v1.0, both downloaded from data.hydrosheds.org, so the Natural Earth fall-back was not needed. The lakes file (820 MB) was cut off once by a connection reset and resumed; the finished file has the announced size and passes `unzip -t`. Checksums are in `SOURCE_METADATA.json`. Read the HydroSHEDS terms before republishing (attribution is printed on the map).

## Contents

- `africa_water_map.py` (run with `python -I`; reads the two zips through GDAL; needs numpy, matplotlib and the GDAL tools; about 25 seconds), `package_outputs.py`, `requirements.txt`, `caption.txt`, `SOURCE_METADATA.json`.
- `outputs/Africa_Water_Day10_Prompting_v1.png` (3600 x 4500 px, 300 dpi, 4:5), `_facebook.jpg` (1600 x 2000 px), `Africa_Water_Counts.csv`, `Africa_Water_Key_numbers.json`.
- `downloads/`: the two zips (108 MB and 820 MB), the requests and the server headers.
- Posting copies: `../africa_water_linkedin maps/` (PNG and caption) and `../africa_water_facebook maps/` (JPEG and caption). The prompt gave no day, so the map is kept with the Day 10 (prompting only) maps.

## Interpretation limits

- Stream order and discharge are HydroSHEDS model values, not gauged flows; small streams in dry areas are where the network is least reliable.
- The coast of Libya and Egypt has almost no streams, so the outline there is implied by the neighbouring basins and the Nile; the dark arc is emptiness in the data.
- The two arid boxes and the 10 km2 lake cut-off are design judgements. River labels sit beside the highest-discharge reach near a point chosen by hand; lake labels use the HydroLAKES polygon of that name.
- Thin tributaries are about one pixel wide at 300 dpi and fade on a phone.
- Not checked: the label points against a gazetteer, colour-blind legibility, and display on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I africa_water_map.py     # two consecutive runs gave byte-identical files (SHA-256 compared)
python3 package_outputs.py
```

## Process note

Two renders were criticised. The first showed lakes from Turkey and Iraq at the top right (the lake box reached beyond Africa) and a Lake Tanganyika label that cut across the lake. Lakes are now filtered by the Continent field and the long-lake label runs along the lake; the Lake Victoria label was moved away from it.
