# Hargeisa from memory: Day 30 (Pen and paper)

A real pen-and-paper map: you draw Hargeisa from memory on a printed sheet, then it is compared with real streets. Nothing on your drawing is made by code.

## Step 1 (done): the sheet

`sheet/Hargeisa_Memory_Map_Sheet_A4.pdf`, A4 landscape, plainly typeset. A frame of 16.2 x 10.44 km at 1:60,000 centred on 9.5575 N, 44.0600 E, north up, a faint 1 km grid (numbers are km east or north of the centre), a scale bar, and four black squares on the corners of the frame. `sheet/sheet_spec.json` holds the geometry; `check_sheet.py` checks it (A4 page, 1 km = 16.667 mm, squares on the corners, the airport and the independence monument inside the frame). `make_sheet.py` makes it.

## Step 2 (you): draw

Print it (any size; the four squares carry the geometry). Draw with a pen what you know of the city: roads, landmarks, neighbourhoods, the airport, the markets. Do not copy a map. Write names as you know them. Photograph the page flat, in daylight, with the four black squares in view.

## Step 3 (me, after the photo): straighten, compare, package

- Straighten the photo with the four squares (a perspective transform) and cut it to the frame.
- Lay the real streets of OpenStreetMap on it (10,342 ways, fetched 2026-11-18 for Day 21: `../../21_openstreetmap/Hargeisa_Street_Names_Package/data/ways.npz`) in a second picture, and measure how far your landmarks are from the real ones (after removing the shift and scale of the whole drawing, and also as drawn).
- The Day 30 post shows your drawing as it is; the comparison is a second picture. Credit: © OpenStreetMap contributors (ODbL).

Not done yet: steps 2 and 3. Nothing is claimed about the drawing until it exists.

## Parked

`../Gulf_Of_Aden_Chart_Package/`: a Gulf of Aden sea chart drawn by code to imitate pen. Rejected as "clear AI"; not finished, not packaged, no post.
