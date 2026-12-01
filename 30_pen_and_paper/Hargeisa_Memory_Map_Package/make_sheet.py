"""#30DayMapChallenge 2026 | Day 30: Pen and paper | Hargeisa from memory. Step 1: the blank sheet to print and draw on.   ../../.venv/bin/python -I make_sheet.py   (matplotlib only, no data, no network)

A4 landscape. A frame of 270 x 174 mm at 1:60,000 (16.2 x 10.44 km) centred on 9.5575 N, 44.0600 E, north up, with a faint 1 km grid, four solid black squares on the corners of the frame (so that a photo of the drawn page can be straightened and laid on real streets later),
a scale bar and a short instruction. The sheet is plainly typeset: nothing on it imitates handwriting. Writes sheet/Hargeisa_Memory_Map_Sheet_A4.pdf (vector, print at 100 %), a PNG preview and sheet/sheet_spec.json (the geometry)."""
import json, math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'sheet'; OUT.mkdir(exist_ok=True)
PW, PH = 297.0, 210.0; FX0, FY0, FW, FH = 13.5, 19.0, 270.0, 174.0; SCALE = 60000; KM = 1e6 / SCALE                    # page and frame in mm; 1 km on the sheet in mm (16.667)
CEN = (9.5575, 44.0600); FID = 8.0; INK, GREY, TEAL = '#1B1B1B', '#B9B9B9', '#1E788A'
fig = plt.figure(figsize=(PW / 25.4, PH / 25.4), dpi=100, facecolor='white'); plt.rcParams['font.family'] = 'DejaVu Sans'
A = fig.add_axes([0, 0, 1, 1]); A.set_xlim(0, PW); A.set_ylim(PH, 0); A.set_axis_off()
cx, cy = FX0 + FW / 2, FY0 + FH / 2
for k in range(-8, 9): A.plot([cx + k * KM] * 2, [FY0, FY0 + FH], color=GREY, lw=0.3, zorder=1)
for k in range(-5, 6): A.plot([FX0, FX0 + FW], [cy + k * KM] * 2, color=GREY, lw=0.3, zorder=1)
A.add_patch(Rectangle((FX0, FY0), FW, FH, fill=False, edgecolor=INK, lw=0.8, zorder=3))
for x, y in ((FX0, FY0), (FX0 + FW, FY0), (FX0, FY0 + FH), (FX0 + FW, FY0 + FH)): A.add_patch(Rectangle((x - FID / 2, y - FID / 2), FID, FID, facecolor=INK, edgecolor='none', zorder=4))
A.plot([cx - 3, cx + 3], [cy, cy], color=INK, lw=0.5, zorder=3); A.plot([cx, cx], [cy - 3, cy + 3], color=INK, lw=0.5, zorder=3)
for k in range(-6, 7, 2): A.text(cx + k * KM, FY0 + FH + 3.6, f'{k:+d}' if k else '0', fontsize=5.5, ha='center', va='center', color='#777777')
for k in range(-4, 5, 1): A.text(FX0 - 3.2, cy - k * KM, f'{k:+d}' if k else '0', fontsize=5.5, ha='right', va='center', color='#777777')
A.text(FX0, 6.2, 'Hargeisa from memory', fontsize=17, fontweight='bold', ha='left', va='center', color=INK)
A.text(FX0, 12.6, 'Draw with a pen what you know of the city: roads, landmarks, neighbourhoods, the airport, the markets. Do not copy a map. Write names as you know them.', fontsize=7.6, ha='left', va='center', color='#333333')
A.text(FX0 + FW, 5.0, '#30DayMapChallenge 2026  ·  Day 30  ·  Pen and paper', fontsize=7, ha='right', va='center', color=TEAL, fontweight='bold')
A.annotate('', xy=(FX0 + FW - 18, 7.0), xytext=(FX0 + FW - 18, 16.5), arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.0, mutation_scale=9)); A.text(FX0 + FW - 22.5, 11.8, 'N', fontsize=9, fontweight='bold', ha='center', va='center', color=INK)
y0 = FY0 + FH + 6.4                                                                                              # scale bar of 5 km below the frame
for k in range(5): A.add_patch(Rectangle((FX0 + k * KM, y0), KM, 1.6, facecolor=INK if k % 2 == 0 else 'white', edgecolor=INK, lw=0.4, zorder=3))
for k in range(6): A.text(FX0 + k * KM, y0 + 4.4, f'{k}' + (' km' if k == 5 else ''), fontsize=6, ha='center', va='center')
A.text(FX0 + FW, y0 + 0.8, 'Scale 1:60,000 at 100 %  ·  grid squares 1 km  ·  centre 9.5575°N 44.0600°E  ·  north is up', fontsize=6.3, ha='right', va='center', color='#555555')
A.text(FX0 + FW, y0 + 4.6, 'Photograph the page flat, in daylight, with the four black squares in view.', fontsize=6.3, ha='right', va='center', color='#555555')
fig.savefig(OUT / 'Hargeisa_Memory_Map_Sheet_A4.pdf', facecolor='white'); fig.savefig(OUT / 'Hargeisa_Memory_Map_Sheet_A4_preview.png', dpi=150, facecolor='white')
spec = {'page_mm': [PW, PH], 'frame_mm': {'x0': FX0, 'y0_from_top': FY0, 'w': FW, 'h': FH}, 'scale': SCALE, 'km_on_sheet_mm': round(KM, 4), 'centre_lat_lon': list(CEN), 'frame_km': [FW / KM, FH / KM], 'half_frame_km': [FW / KM / 2, FH / KM / 2],
        'fiducials_mm': {'size': FID, 'centres': {'top_left': [FX0, FY0], 'top_right': [FX0 + FW, FY0], 'bottom_left': [FX0, FY0 + FH], 'bottom_right': [FX0 + FW, FY0 + FH]}},
        'extent_lon_lat_approx': {'west': round(CEN[1] - FW / KM / 2 / (111.32 * math.cos(math.radians(CEN[0]))), 4), 'east': round(CEN[1] + FW / KM / 2 / (111.32 * math.cos(math.radians(CEN[0]))), 4), 'south': round(CEN[0] - FH / KM / 2 / 110.57, 4), 'north': round(CEN[0] + FH / KM / 2 / 110.57, 4)},
        'projection_for_the_overlay': '+proj=laea +lat_0=9.5575 +lon_0=44.06 +datum=WGS84 +units=m (sheet centre at the origin, 1 km = 16.667 mm)', 'grid': 'faint lines every 1 km from the centre; numbers are km east/north of the centre'}
(OUT / 'sheet_spec.json').write_text(json.dumps(spec, indent=1) + '\n', encoding='utf-8'); print(json.dumps({k: spec[k] for k in ('frame_km', 'extent_lon_lat_approx')}))
