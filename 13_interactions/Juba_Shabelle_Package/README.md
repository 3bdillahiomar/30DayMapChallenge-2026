# Where the Juba and Shabelle begin

Day 13: Interactions | #30DayMapChallenge 2026

## What this is

Every drainage line of the Juba and the Shabelle in HydroRIVERS v1.0 (23,065 reaches), coloured by the country the reach lies in and drawn thicker where more land drains through it. The interaction is between two countries and one water system: both rivers start in the Ethiopian highlands and end in Somalia. No statistics on the image.

Four versions. v4 (`make_map_v4.py`, the one in the posting folders) is v3 with one sentence removed from the credit on the image: it no longer says that dashed lines are boundaries Natural Earth classes as disputed or indefinite. The lines are still drawn dashed, and this README still says why. v3 (`make_map_v3.py`) is v2 plus the Natural Earth coast and country boundary lines in a quiet grey-blue under the rivers (plain international lines solid, lines Natural Earth classes as disputed or indefinite dashed), fading out above the title block. v2 (`make_map_v2.py`) uses the dark theme of the Day 10 Africa water map: a near-black page with nothing but the rivers, blue in Ethiopia, gold in Somalia, violet in Kenya, brighter and thicker where more land drains through; no coastline and no boundary lines, so the change of colour is the only sign of the border. v1 (`make_map.py`) is the cream version with coast, Natural Earth boundary lines and a legend in the sea; its files are kept.

Numbers behind it (in `outputs/Juba_Shabelle_By_Country.csv`): the two basins together cover 513,010 km²; 65.5% of that area is in Ethiopia, 32.6% in Somalia and 2.0% in Kenya. Juba: 214,759 km², 68.0% in Ethiopia. Shabelle: 298,251 km², 63.6% in Ethiopia.

## How the two rivers were picked

In HydroRIVERS the Juba, the Shabelle and the Lagh Dera of Kenya all end in one outlet near Kismayo. Walking up from that outlet, reach 10987440 is the Juba just above the point where the Shabelle joins it and reach 10987441 is the Shabelle at the same point; everything flowing into each is that river. The 14 reaches (74 km) from the junction to the sea are drawn with the Juba. The Lagh Dera (9,889 reaches, 230,634 km²) is left out.

## Sources used

- Rivers: HydroRIVERS v1.0, Africa (Lehner and Grill, 2013; HydroSHEDS), the zip downloaded for the Day 10 Africa water map and read by path. Its technical note (inside the zip, read this session) says the data are free for non-commercial and commercial use under the HydroSHEDS licence and asks for the Lehner and Grill (2013) citation. The licence text itself on hydrosheds.org was not opened.
- Map: Natural Earth 1:10m countries, boundary lines, lakes and populated places, the zips downloaded for the Day 12 East Africa map and read by path. Public domain as its terms are generally known; not re-read.
- The note that the Shabelle dries up before reaching the Juba in most years is from the English Wikipedia article "Shebelle River" (read on 2026-11-13: "During most years, the river dries up near the mouth of the Jubba River"). It is not in the river data.

Checksums are in `SOURCE_METADATA.json`.

## Contents

- `prepare_data.py` (run with `python -I`; needs numpy and the GDAL command-line tools), `make_map.py` (v1, cream; also writes the tables), `make_map_v2.py` (v2, dark), `make_map_v3.py` (v3, dark with boundaries) and `make_map_v4.py` (v4, the same with a shorter credit) (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `validate_rivers.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day13_LinkedIn.txt` (v2 wording: blue and gold), `Post_Day13_LinkedIn_v1_cream.txt` (v1 wording: teal and red), `SOURCE_METADATA.json`.
- `outputs/Juba_Shabelle_Day13_Interactions_v4.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), the same three files as `_v3`, `_v2` and `_v1`, `Juba_Shabelle_By_Country.csv`, `Juba_Shabelle_Key_numbers.json`.
- `data/` (`rivers.npz` with the reaches and the v1 line work, `lines_wide.npz` with coast and boundary lines for the full dark page, and the logs).
- Posting copies: `../juba_shabelle_linkedin maps/` (600 dpi PNG and the post text) and `../juba_shabelle_facebook maps/` (JPEG).

## Interpretation limits

- The lines are drainage paths traced from an elevation model at 15 arc-seconds. They show where water would run, not that water runs there all year. Many of these lines carry water only after rain; the map cannot tell which.
- The Shabelle is drawn joining the Juba because the data has it so. In most years it dries up before that.
- Line width is the area of land upstream of the reach, not the amount of water. HydroRIVERS also carries a modelled long-term discharge, which is not drawn: it has the Shabelle falling from 219 m³/s where it enters Somalia to 71 m³/s at its foot, a model result I did not check.
- A reach is counted for the country under its middle vertex, so a reach that straddles a border is counted whole on one side. Using the first or the last vertex instead moves Ethiopia's share by less than 0.1 points.
- Countries and boundaries are Natural Earth's. The Somalia-Ethiopia line is one it classes "indefinite", so it is dashed in v3 and v1; v2 shows the border only by the change of colour. No reach of either river lies in the Somaliland unit.
- The Dawa runs along the Ethiopia-Kenya border, so its reaches alternate between the two colours.
- "Begin" in the title means where the streams that feed the rivers start. It is not a claim about how much of the water comes from each country.

## Check

`validate_rivers.py` (results in `data/validation_log.json`):

- The reaches were selected again with separate code, following every reach downstream one step at a time: the same 9,869 Juba, 13,182 Shabelle and 14 shared reaches, and none of the Lagh Dera.
- The catchment areas of each river add up to the upstream area HydroRIVERS gives at its foot (Juba 214,441.1 against 214,441.4 km²; Shabelle 298,250.7 against 298,252.8 km²).
- Country shares by middle, first and last vertex: Ethiopia 65.45%, 65.41% and 65.51%.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; `prepare_data.py` run twice gave an identical data file; the Facebook JPEG was made twice with identical bytes.
- The Shabelle's basin area here (298,253 km²) is the same figure Wikipedia's infobox gives, which also cites HydroSHEDS, so that is not an independent check. No basin area was compared with a hydrological agency's figure.

## Reproduce

```bash
python3 -I prepare_data.py
python3 -I validate_rivers.py
python3 -I make_map.py            # v1 and the tables
MAP_DPI=600 python3 -I make_map.py
python3 -I make_map_v2.py         # v2, dark
MAP_DPI=600 python3 -I make_map_v2.py
python3 -I make_map_v3.py         # v3, dark with boundaries
MAP_DPI=600 python3 -I make_map_v3.py
python3 -I make_map_v4.py         # v4, the same with a shorter credit
MAP_DPI=600 python3 -I make_map_v4.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

v4 (2026-11-13): the user asked for the words about disputed or indefinite boundaries to be taken out of the writing on the map. Only that sentence went; the dashed line stays, because drawing it solid would show a line Natural Earth calls indefinite as a settled one.

v3 (2026-11-13): the user asked for the Natural Earth country boundaries on the dark version. They are drawn under the rivers so the rivers stay the subject. The coast and the Kenya-Somalia boundary would have run through the title block, so the line work fades to the page colour just above it. The line work for the full page is written to a second data file, so the data that v1 and v2 read did not change.

v2 (2026-11-13): the user asked for the background theme of "Africa, drawn by water". The palette, line formula and title layout were taken from that script; the single blue ramp became three ramps, one per country, with tops that stay coloured so the two main rivers do not both turn white. Coast and boundary lines were dropped, as on the Africa map. The post text's colour words were changed to match and the v1 wording kept in its own file.

The user chose this over a map of refugee flows. One render was criticised: the last legend row ran into the scale-bar label, so the legend heading was shortened and the rows tightened. My first two-run comparison compared nothing because of a shell quoting slip; it was redone with explicit file names before being recorded here.
