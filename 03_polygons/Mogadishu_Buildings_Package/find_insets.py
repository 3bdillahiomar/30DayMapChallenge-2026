"""Find the three 1 km inset squares and save them to data/inset_squares.csv.

fetch_esri_imagery.py reads that file to know which squares need close-up imagery; make_map.py re-derives the squares from the
footprints and stops if they differ from the file. No network. Needs only numpy.
"""
import csv
import common as c

fp = c.load_footprints()
view = c.in_view_mask(fp.cx, fp.cy)
squares = c.find_squares(fp.cx, fp.cy, view)
for a in range(len(squares)):                                  # the squares must not overlap each other
    for b in range(a + 1, len(squares)):
        A, B = squares[a], squares[b]
        assert A['x'] + c.INSET_M <= B['x'] or B['x'] + c.INSET_M <= A['x'] or \
               A['y'] + c.INSET_M <= B['y'] or B['y'] + c.INSET_M <= A['y'], (A['name'], B['name'])
with open(c.DATA / 'inset_squares.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['inset', 'square_origin_e_m', 'square_origin_n_m', 'size_m', 'footprints_counted', 'rule'])
    for s in squares:
        w.writerow([s['name'], f"{s['x']:.0f}", f"{s['y']:.0f}", f'{c.INSET_M:.0f}', s['n'],
                    s['rule'] + '; 250 m grid, footprints counted by bounding-box centre'])
print(f'footprints: {fp.n:,}; in the map window: {int(view.sum()):,}')
for s in squares:
    print(f"  {s['name']:<8} E {s['x']:,.0f}  N {s['y']:,.0f}  {s['n']:,} footprints  ({s['rule']})")
print('saved', c.DATA / 'inset_squares.csv')
