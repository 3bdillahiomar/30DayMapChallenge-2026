"""Prepare the Hargeisa school data for the Day 1 schools map (a new Day 1, alongside the posted Day 1 maps).

Usage:  python3 prepare_schools.py SCHOOL_LISTS_DIR URBAN_POLYGON.geojson

SCHOOL_LISTS_DIR holds 00_school_list_primary.csv and 00_school_list_secondary.csv (the cleaned school lists).
URBAN_POLYGON.geojson is the Hargeisa urban-area polygon (WGS 84). The raw lists carry school names and are NOT
copied into this package; the outputs below hold no names:

  data/hargeisa_schools_placed.csv        one row per placed school: source row number, level, ownership, rounded
                                          coordinates, cell id (no name)
  data/hargeisa_school_cells.geojson      one 0.01-degree cell (about 1.1 x 1.1 km) per occupied location, in
                                          EPSG:32638, with counts per level and ownership
  data/hargeisa_urban_area.geojson        the urban polygon in EPSG:32638
  data/hargeisa_school_totals.json        listed / placed / excluded counts, Somaliland-wide totals, checksums

Placement rules (written down because the source is coarse):
  * a school is Hargeisa's if its District is "Hargaysa" (the lists' spelling);
  * it is placed only if both coordinates are given with two decimals (0.01 degree, about 1.1 km); coordinates with
    one decimal are about 11 km coarse and are not placed;
  * it is placed only if its rounded coordinate (the centre of its 0.01-degree cell) lies inside the urban polygon;
  * schools in other districts whose coordinate falls inside the polygon are not placed (counted, not drawn).
Uses the standard library and the ogr2ogr command (GDAL) for the projection only.
"""
import csv, hashlib, json, subprocess, sys, tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
CELL = 0.01                                   # degrees; the precision of the source coordinates
LEVELS = ('primary', 'secondary')
DISTRICT = 'hargaysa'                          # the lists' spelling of Hargeisa


def point_in_ring(x, y, ring):
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][:2]; xj, yj = ring[j][:2]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def in_polygon(x, y, geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    for p in polys:
        if point_in_ring(x, y, p[0]) and not any(point_in_ring(x, y, h) for h in p[1:]):
            return True
    return False


def decimals(s):
    s = s.strip()
    return len(s.split('.')[1]) if '.' in s else 0


def main(lists_dir, urban_path):
    lists_dir, urban_path = Path(lists_dir), Path(urban_path)
    urban = json.loads(urban_path.read_text())['features'][0]['geometry']
    placed, totals = [], {}
    sha = {}
    for level in LEVELS:
        f = lists_dir / f'00_school_list_{level}.csv'
        sha[f.name] = hashlib.sha256(f.read_bytes()).hexdigest()
        with open(f, encoding='utf-8-sig', newline='') as fh:
            rows = list(csv.DictReader(fh))
        valid = [r for r in rows if r['Level'].strip().lower() == level and r['Ownership'].strip() in ('Public', 'Private')]
        somaliland = Counter(r['Ownership'].strip() for r in valid)
        harg = [(i + 2, r) for i, r in enumerate(rows)
                if r['District'].strip().lower() == DISTRICT and r['Level'].strip().lower() == level]
        t = dict(rows_in_list=len(rows), rows_with_level_and_ownership=len(valid), somaliland_ownership=dict(somaliland),
                 hargeisa_listed=len(harg), hargeisa_ownership=dict(Counter(r['Ownership'].strip() for _, r in harg)),
                 not_placed=Counter(), placed=0, placed_ownership=Counter())
        outside_other_district = 0
        for rownum, r in harg:
            la, lo = r['latitude'].strip(), r['longitude'].strip()
            if not la or not lo:
                t['not_placed']['no coordinates'] += 1; continue
            try:
                lat, lon = float(la), float(lo)
            except ValueError:
                t['not_placed']['unreadable coordinates'] += 1; continue
            if decimals(la) < 2 or decimals(lo) < 2:
                t['not_placed']['coarse coordinates (fewer than two decimals)'] += 1; continue
            lat, lon = round(lat, 2), round(lon, 2)
            if not in_polygon(lon, lat, urban):
                t['not_placed']['cell centre outside the urban polygon'] += 1; continue
            own = r['Ownership'].strip()
            if own not in ('Public', 'Private'):
                t['not_placed']['ownership not recorded'] += 1; continue
            placed.append(dict(source_row=rownum, level=level, ownership=own, lon=f'{lon:.2f}', lat=f'{lat:.2f}',
                               cell_id=f'{lon:.2f}_{lat:.2f}'))
            t['placed'] += 1; t['placed_ownership'][own] += 1
        for r in rows:                                          # other districts that land inside the polygon
            if r['District'].strip().lower() != DISTRICT and r['Level'].strip().lower() == level:
                la, lo = r['latitude'].strip(), r['longitude'].strip()
                try:
                    if la and lo and decimals(la) >= 2 and decimals(lo) >= 2 and in_polygon(round(float(lo), 2), round(float(la), 2), urban):
                        outside_other_district += 1
                except ValueError:
                    pass
        t['other_district_inside_polygon_not_placed'] = outside_other_district
        t['not_placed'], t['placed_ownership'] = dict(t['not_placed']), dict(t['placed_ownership'])
        totals[level] = t

    DATA.mkdir(exist_ok=True)
    with open(DATA / 'hargeisa_schools_placed.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['source_row', 'level', 'ownership', 'lon', 'lat', 'cell_id'])
        w.writeheader(); w.writerows(placed)

    cells = defaultdict(Counter)
    for p in placed:
        cells[(float(p['lon']), float(p['lat']))][(p['level'], p['ownership'])] += 1
    feats = []
    for (lon, lat), c in sorted(cells.items()):
        h = CELL / 2
        ring = [[lon - h, lat - h], [lon + h, lat - h], [lon + h, lat + h], [lon - h, lat + h], [lon - h, lat - h]]
        props = dict(cell_id=f'{lon:.2f}_{lat:.2f}', lon=lon, lat=lat, schools=sum(c.values()))
        for lv in LEVELS:
            for ow in ('Public', 'Private'):
                props[f'{lv}_{ow.lower()}'] = c.get((lv, ow), 0)
        feats.append(dict(type='Feature', properties=props, geometry=dict(type='Polygon', coordinates=[ring])))
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / 'cells.geojson'
        src.write_text(json.dumps(dict(type='FeatureCollection', features=feats)))
        out = DATA / 'hargeisa_school_cells.geojson'
        out.unlink(missing_ok=True)
        subprocess.run(['ogr2ogr', '-f', 'GeoJSON', str(out), str(src), '-t_srs', 'EPSG:32638', '-lco', 'COORDINATE_PRECISION=1'], check=True)
    out = DATA / 'hargeisa_urban_area.geojson'
    out.unlink(missing_ok=True)
    subprocess.run(['ogr2ogr', '-f', 'GeoJSON', str(out), str(urban_path), '-t_srs', 'EPSG:32638', '-select', 'admin2Name,UrbanName',
                    '-lco', 'COORDINATE_PRECISION=1'], check=True)
    (DATA / 'hargeisa_school_totals.json').write_text(json.dumps(dict(
        rules='see the docstring of prepare_schools.py', cell_degrees=CELL, occupied_cells=len(feats), placed_schools=len(placed),
        levels=totals, source_checksums_sha256=sha, urban_polygon_sha256=hashlib.sha256(urban_path.read_bytes()).hexdigest()), indent=2))
    print(f'placed {len(placed)} schools in {len(feats)} cells')
    for lv, t in totals.items():
        print(f'  {lv}: listed {t["hargeisa_listed"]}, ownership {t["hargeisa_ownership"]}; placed {t["placed"]} {t["placed_ownership"]}; not placed {t["not_placed"]}; '
              f'other-district schools inside the polygon (not placed): {t["other_district_inside_polygon_not_placed"]}')
        print(f'    Somaliland-wide: {t["somaliland_ownership"]}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
