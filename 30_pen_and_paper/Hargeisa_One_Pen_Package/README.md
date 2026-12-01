# How many times must the pen leave the paper? Day 30 (Pen and paper), version 1

Built on 1 December 2026. **Drawn by code, not by hand.** It does not imitate a hand: pen and paper is the method. The question is the old puzzle of drawing a network without lifting the pen or going over a line twice, asked of every street of Hargeisa in OpenStreetMap.

## What it shows

Every way tagged `highway` that touches a 24.2 x 23.2 km box round Hargeisa (10,342 ways, 3,079 km, as OpenStreetMap held them on 18 November 2026; the Day 21 data) in black ink, a thicker pen for the 248 main-road ways. The red dots are the 10,992 points where an odd number of streets meet.

- A pen that never retraces a line can only start or stop at a point where an odd number of lines meet, and every such point is the start or end of exactly one stroke. Every stroke has two ends, so the fewest strokes is **10,992 / 2 = 5,496** (for each connected piece of the network: half its odd points, at least one; all 5 pieces have odd points).
- The 10,992 odd points are 9,509 T-junctions (3 streets), 1,468 dead ends (1 street) and 15 others (5 or more, odd): 86.5 % are T-junctions.
- To prove the number can be reached, `prepare_pen.py` builds a plan: it joins every odd point to one extra point, walks an Euler circuit (Hierholzer) and cuts it at the extra point. The result is **5,496 strokes** that cover each of the 78,841 pieces of line exactly once. In this plan the mean stroke is 560 m, the median 200 m, the longest 47.0 km, 1,590 strokes are shorter than 100 m and 71 longer than 5 km (these figures belong to this plan; the number 5,496 does not).
- `outputs/Hargeisa_One_Pen_Plan.svg` holds the plan, one path per stroke (1 unit = 10 m): a drawing a pen plotter could make. No plotter was used.

## Checks

- `validate_pen.py`, 6 checks, all passed (`data/validation_log.json`), by routes different from `prepare_pen.py`: (1) the source file has its SHA-256, the Day 21 checks passed, `ways.csv` has the same 10,342 ids; (2) odd points recounted by sorting the 1 cm positions of all 78,841 pairs of neighbouring points; (3) connected pieces recounted by a search (5 pieces, 67,922 points in the largest); (4) the plan replayed step by step: every step is a real piece of line, every piece drawn exactly once, strokes start and end exactly at the odd points (each once), total length equals the network; (5) network length 3,079.29 km equals the sum of the way lengths in `ways.csv`; (6) the corners of the box through PROJ's Lambert azimuthal equal-area equal the frame of the data to 1 m.
- `make_map.py` refuses to run unless the six checks passed on the data it reads (SHA-256), asserts that every text sits inside the grid width and the page, that no two texts overlap, and that no country is named.
- `check_post_numbers.py` recomputes every number of the post from the tables, counts the 5,496 paths of the SVG, and checks the sizes of the three PNGs.
- `repro_test.py`: `prepare_pen.py` twice (same files), `validate_pen.py` again (6 of 6), `make_map.py` twice at 300, 600 and 1,200 dpi (byte-identical PNGs; `data/repro_log.json`).
- Looked at by eye: the draft, the whole page, a crop of the dense centre and of the key numbers.

## Limits

- The count is for the network as mapped: roads that are not joined where they should be, roads that are not mapped, and ways that are cut at the edge of the box (85 odd points lie outside the box; 10,907 of the 10,992 red points are drawn inside it) change it. Some odd points are data errors.
- Streets and tracks of every kind count (service roads, tracks, footways tagged `highway`).
- 5,496 is a minimum for a pen that never retraces a line; the plan is one of very many.

## What went before

The user asked for Day 30 without an idea. A Kalqoray field sketch was dropped at once ("change kalqoray to another idea"). A sea chart of the Gulf of Aden drawn by code to look like pen was rejected as "clear AI" (`../Gulf_Of_Aden_Chart_Package/`, parked). A blank A4 sheet to draw Hargeisa from memory (`../Hargeisa_Memory_Map_Package/`) was offered and declined ("you make it for me"). This map is what remained honest: code, said so, with pen and paper as the idea.

## Sources and credit

- Streets: © OpenStreetMap contributors (ODbL), fetched for Day 21 (`../../21_openstreetmap/Hargeisa_Street_Names_Package/data/ways.npz`, read in place, not changed).
- Made in Python 3.14 with numpy 2.3.5, matplotlib 3.10.8 and Pillow 13.0.0; PROJ's `gdaltransform` for one check.

## Files

- `outputs/Hargeisa_One_Pen_Day30_Pen_And_Paper_v1.png` (300 dpi), `..._600dpi.png` (7.3 MB), `..._1200dpi.png` (14,400 x 16,800 px, 17.6 MB), `..._facebook.jpg` (1,755 x 2,048 px), `Hargeisa_One_Pen_Plan.svg`, `Hargeisa_One_Pen_Key_numbers.json`.
- `Post_Day30_One_Pen_LinkedIn.txt` (130 words before the credit line).
- Posting copies next to this folder: `../hargeisa_one_pen_linkedin maps/` (600 dpi PNG and the post), `../hargeisa_one_pen_facebook maps/` (JPEG), `../hargeisa_one_pen_highres maps/` (1,200 dpi PNG and the SVG plan).
- `data/`: `pen_plan.npz`, `pen_log.json`, `validation_log.json`, `repro_log.json`. `SOURCE_METADATA.json`: checksums, results, checks, limits.

## Reproduce

```
../../.venv/bin/python -I prepare_pen.py       # under 1 s
../../.venv/bin/python -I validate_pen.py      # a few seconds
../../.venv/bin/python -I make_map.py          # 300 dpi; MAP_DPI=600 or MAP_DPI=1200 for the larger files
../../.venv/bin/python -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py        # about 12 s
../../.venv/bin/python -I write_metadata.py
```

Needs the Day 21 package `../../21_openstreetmap/Hargeisa_Street_Names_Package/` with its `data/`.
