"""#30DayMapChallenge 2026 | Day 27 (extra films for two areas of Somaliland) | A FINDER MAP: where the satellites have seen water in Somaliland (JRC Global Surface Water, occurrence 1984-2021).   ../../.venv/bin/python -I map_water_finder.py
Reads data/water_bodies.csv (find_water_bodies.py) and the Day 24 map geometry (Natural Earth, equirectangular, true scale at 3 N). Draws a ring at every water body of at least 0.01 km2 whose centre lies in Natural Earth's unit "Somaliland" (the unit is not drawn apart or tinted).
Ring size is NOT the area: the largest body is 3.5 km2 in a frame of about 300,000 km2, so true sizes cannot be seen; the numbers beside the rings are ranks by area (the table has the areas). Writes samples/Water_finder_map.png (a sample, not a deliverable)."""
import csv, math
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
ROOT = Path(__file__).resolve().parent; z = np.load(ROOT.parent.parent / '24_network' / 'Seismic_Network_East_Africa_Package' / 'data' / 'geometry.npz')
R, LON0, LAT0 = 6371.0, 37.5, 3.0; kx = R * 1000 * math.cos(math.radians(LAT0))
P = lambda lon, lat: (kx * math.radians(np.asarray(lon) - LON0) if False else kx * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat)))
W, E, S, N = 42.4, 49.3, 8.0, 11.6; x0, y0 = P(W, S); x1, y1 = P(E, N)
rings = lambda xy, off: [xy[off[i]:off[i + 1]].astype(float) for i in range(len(off) - 1)]
rows = list(csv.DictReader(open(ROOT / 'data' / 'water_bodies.csv', newline='', encoding='utf-8'))); rows = [r for r in rows if r['centre_in_natural_earth_somaliland'] == '1']
fig, ax = plt.subplots(figsize=(12, 6.8), dpi=110); fig.patch.set_facecolor('#FBF8F1'); ax.set_facecolor('#F0E9DF'); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
ax.add_collection(PolyCollection(rings(z['land_xy'], z['land_off']), facecolors='#E4E0D6', edgecolors='none')); ax.add_collection(LineCollection(rings(z['coast_xy'], z['coast_off']), colors='#8F8872', linewidths=0.6))
bx, bo, bc = z['line_xy'].astype(float), z['line_off'], z['line_class']
for cls, ls in ((0, '-'), (1, (0, (4.5, 2.6)))): ax.add_collection(LineCollection([bx[bo[i]:bo[i + 1]] for i in range(len(bo) - 1) if bc[i] == cls], colors='#4B4640', linewidths=0.6, alpha=0.7, linestyles=ls))
rows.sort(key=lambda r: -float(r['area_km2_occurrence_10_or_more']))
for k, r in enumerate(rows, 1):
    x, y = P(float(r['lon']), float(r['lat'])); a = float(r['area_km2_occurrence_10_or_more']); ax.scatter([x], [y], s=60 + 26 * math.sqrt(a), facecolors='none', edgecolors='#1E788A', linewidths=1.5, zorder=5)
    if k <= 12: ax.annotate(str(k), (x, y), xytext=(8, 6), textcoords='offset points', fontsize=9, color='#1E788A', fontweight='bold', zorder=6)
for nm, lo, la in (('Hargeisa', 44.065, 9.56), ('Berbera', 45.016, 10.436), ('Burco', 45.54, 9.52), ('Ceerigaabo', 47.333, 10.583), ('Dacar Budhuq', 44.527, 9.857)):
    x, y = P(lo, la); ax.plot([x], [y], 'o', ms=5, color='#182A36', zorder=7); ax.annotate(nm, (x, y), xytext=(6, -12), textcoords='offset points', fontsize=9, color='#182A36', fontweight='bold', zorder=8)
x, y = P(47.35, 10.80); ax.plot([x], [y], '^', ms=7, color='#C05436', zorder=7); ax.annotate('Daallo', (x, y), xytext=(6, 6), textcoords='offset points', fontsize=9, color='#C05436', fontweight='bold', zorder=8)
ax.set_title('Where satellites have seen water in Somaliland, 1984-2021 (JRC): rings, numbered by area', fontsize=12, color='#182A36', loc='left')
fig.text(0.01, 0.035, 'Ring size is not the area (the largest body is 3.5 km2; the whole frame is about 300,000 km2). Water = seen in 10 per cent or more of the Landsat observations; bodies of 0.01 km2 or more.', fontsize=8, color='#6A6556'); fig.text(0.01, 0.01, 'Data: EC JRC / Google, Global Surface Water v1.4 (occurrence 1984-2021). Map: Natural Earth.', fontsize=8, color='#6A6556')
(ROOT / 'samples').mkdir(exist_ok=True); fig.savefig(ROOT / 'samples' / 'Water_finder_map.png', dpi=110, facecolor=fig.get_facecolor()); print(len(rows), 'rings drawn')
print('rank   lat      lon     km2(>=10%)  km2(>=50%)  occ%  km from Dacar Budhuq')
for k, r in enumerate(rows[:14], 1): print('%4d %8.3f %8.3f %9.3f %10.3f %6s %7s' % (k, float(r['lat']), float(r['lon']), float(r['area_km2_occurrence_10_or_more']), float(r['area_km2_occurrence_50_or_more']), r['mean_occurrence_pct'], r['km_from_dacar_budhuq_point']))
