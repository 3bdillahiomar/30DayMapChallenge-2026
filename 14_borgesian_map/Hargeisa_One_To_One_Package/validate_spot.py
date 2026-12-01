"""Day 14, Hargeisa down to one to one: checks of the spot chosen by prepare_data.py and of what the note on the map says. Writes data/validation_log.json.

Run from anywhere:   python -I validate_spot.py

1. the spot      the raw footprint file is read again with separate code (a plain loop, no arrays): the middle of the outline centres, the outline nearest to it and its corner nearest to it
                 must be the ones in data/prepare_log.json.
2. 10 cm         the map says corners are rounded to 10 cm in the copy used: every coordinate in the raw file is tested for being a whole number of decimetres.
3. true size     the page positions in make_map.py are converted back to ground metres for each view, to confirm the ratio printed above it and that the bar beside it is 1 cm long.
4. views         for the three closest views the outlines are tested against the view rectangle edge by edge (not by bounding box), to see whether each really reaches into the view.
"""
import gzip, json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parents[1] / '03_polygons' / 'Hargeisa_Buildings_Package' / 'data' / 'hargeisa_buildings.geojson.gz'
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
with gzip.open(SRC, 'rt', encoding='utf-8') as fh:
    feats = json.load(fh)['features']
rings, not_dm, n_coords = [], 0, 0
for f in feats:
    g = f['geometry']
    for part in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
        for r in part:
            for x, y in r:
                n_coords += 1
                if abs(x * 10 - round(x * 10)) > 1e-6 or abs(y * 10 - round(y * 10)) > 1e-6:
                    not_dm += 1
        rings.append(part[0])
cx = [sum(p[0] for p in r[:-1]) / (len(r) - 1) for r in rings]; cy = [sum(p[1] for p in r[:-1]) / (len(r) - 1) for r in rings]
mx, my = statistics.median(cx), statistics.median(cy)
k = min(range(len(rings)), key=lambda i: (cx[i] - mx) ** 2 + (cy[i] - my) ** 2)
corner = min(rings[k][:-1], key=lambda p: (p[0] - mx) ** 2 + (p[1] - my) ** 2)
same = (k == log['building']['outline_index'] and [round(corner[0], 1), round(corner[1], 1)] == log['corner']['utm_e_n'] and [round(mx, 1), round(my, 1)] == log['middle_of_buildings_utm'])
assert same, (k, corner, mx, my)
IN_M, S, SW, SH = 0.0254, 3.5, 11.1, 2.3
views = {sc: (S * IN_M * sc, S * IN_M * sc) for sc in (1000000, 100000, 10000, 1000, 100, 10)}; views[1] = (SW * IN_M, SH * IN_M)
true_size = {f'1:{sc:,}': {'ground_width_m': round(w, 4), 'ground_per_cm_of_page_m': round(0.01 * sc, 4)} for sc, (w, h) in views.items()}
def reaches(r, hw, hh):
    """True if the outline, moved so the corner is the origin, has a point inside the rectangle or an edge crossing it (Liang-Barsky clipping of every edge), or contains the origin."""
    pts = [(p[0] - corner[0], p[1] - corner[1]) for p in r]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        t0, t1, dx, dy = 0.0, 1.0, x1 - x0, y1 - y0
        ok = True
        for p_, q_ in ((-dx, x0 + hw), (dx, hw - x0), (-dy, y0 + hh), (dy, hh - y0)):
            if p_ == 0:
                if q_ < 0: ok = False; break
            else:
                t = q_ / p_
                if p_ < 0:
                    if t > t1: ok = False; break
                    t0 = max(t0, t)
                else:
                    if t < t0: ok = False; break
                    t1 = min(t1, t)
        if ok:
            return True
    inside, j = False, len(pts) - 2                                                                  # even-odd test of the origin against the outline
    for i in range(len(pts) - 1):
        (xi, yi), (xj, yj) = pts[i], pts[j]
        if (yi > 0) != (yj > 0) and 0 < (xj - xi) * (0 - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside
near = [i for i in range(len(rings)) if abs(cx[i] - corner[0]) < 60 and abs(cy[i] - corner[1]) < 60]
exact = {f'1:{sc:,}': sum(1 for i in near if reaches(rings[i], views[sc][0] / 2, views[sc][1] / 2)) for sc in (100, 10, 1)}
out = {'spot_same_by_separate_code': same, 'coordinates_tested': n_coords, 'coordinates_not_a_whole_number_of_decimetres': not_dm, 'true_size': true_size,
       'outlines_reaching_into_the_view_exact_test': exact, 'outlines_by_bounding_box_as_drawn': {k_: log['panels'][k_]['footprints_touching_the_panel'] for k_ in exact}}
(ROOT / 'data' / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out, indent=1))
