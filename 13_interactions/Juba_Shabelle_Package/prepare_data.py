"""Day 13 (Interactions) | Where the Juba and Shabelle begin: the drainage lines of the two rivers, each reach tagged with the country it lies in.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted; both were downloaded for earlier days and are read by path)
  ../../10_prompting_only/Africa_Water_Package/downloads/hydrorivers_africa/HydroRIVERS_v10_af_shp.zip   HydroRIVERS v1.0 Africa (HydroSHEDS): 1,527,551 river reaches as lines, EPSG:4326, with
      HYRIV_ID, NEXT_DOWN (the reach it flows into, 0 at an outlet), CATCH_SKM (the area draining straight into the reach), UPLAND_SKM (all the area upstream), ORD_STRA, DIS_AV_CMS (a modelled discharge).
      The lines are drainage paths derived from an elevation model. They show where water would run, not that water runs there all year.
  ../../12_power/East_Africa_Wind_Package/downloads/natural_earth/*/ne_10m_*.zip   Natural Earth 1:10m countries 5.1.1, boundary lines 5.1.0, lakes 5.0.0, populated places 5.1.2 (read straight from the zips)
Tools: ogr2ogr, gdal_rasterize, gdal_translate, gdaltransform from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Which reaches
  In HydroRIVERS the Juba, the Shabelle and the Lagh Dera of Kenya all end in one outlet near Kismayo (reach 10999453, 745,374 km2 upstream). Walking up from that outlet:
    reach 10987440 is the Juba just above the point where the Shabelle joins it (214,441 km2 upstream); everything that flows into it is "Juba"
    reach 10987441 is the Shabelle at the same point (298,253 km2 upstream); everything that flows into it is "Shabelle"
    the 14 reaches (74 km) from that junction down to the sea are the shared lower course, drawn with the Juba
    reach 10993844 is the Lagh Dera (230,634 km2), which is left out: it is neither of the two rivers.
  These numbers are asserted below, so a different file stops the script.

Method
  country  each reach gets the Natural Earth unit under its middle vertex (units burned on a 500 m grid); its CATCH_SKM is counted for that unit. A reach that straddles a border is counted whole on one side.
  grid     Lambert azimuthal equal-area centred on 42.5 E, 4.5 N; the window is chosen in make_map.py's proportions (12 : 11.27) around the two basins.
  lines    coast = outline of all countries joined together; boundary lines with Natural Earth's own class; lake shores; nine towns for orientation.

Writes data/rivers.npz (reach lines in map coordinates with basin, unit, upstream area and order; the land raster; the line work; the towns), data/lines_wide.npz (coast and boundary lines in a wider
box, for the full-page dark version) and data/prepare_log.json.
"""
import csv, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
HR = PROJECT / '10_prompting_only' / 'Africa_Water_Package' / 'downloads' / 'hydrorivers_africa' / 'HydroRIVERS_v10_af_shp.zip'
NE = PROJECT / '12_power' / 'East_Africa_Wind_Package' / 'downloads' / 'natural_earth'
INPUTS = {'rivers': (HR, '63cc615134d8812b73f27ee9dfd9d790c520af96bc609dfc97bcd47811fec125'),
          'countries': (NE / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip', 'ce1ac7036499a0edd641fbc093cd209a98f96a49d2eca8480aaacad35138a7f6'),
          'borders': (NE / 'admin_0_boundary_lines_land' / 'ne_10m_admin_0_boundary_lines_land.zip', '16ead035f539c8b6c23650c5845d86ad3556553e7456bdf9b4730210f26aacbe'),
          'lakes': (NE / 'lakes' / 'ne_10m_lakes.zip', '0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a'),
          'places': (NE / 'populated_places_simple' / 'ne_10m_populated_places_simple.zip', '2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251')}
OUTLET, JUBA, SHABELLE, LAGH_DERA = 10999453, 10987440, 10987441, 10993844
EXPECT_UPLAND = {OUTLET: 745374.0, JUBA: 214441.0, SHABELLE: 298253.0, LAGH_DERA: 230634.0}            # km2, rounded; from the file itself, asserted
UNITS = [('ETH', 'Ethiopia'), ('SOM', 'Somalia'), ('KEN', 'Kenya'), ('SOL', 'Somaliland'), ('DJI', 'Djibouti'), ('ERI', 'Eritrea'), ('SDS', 'South Sudan'), ('UGA', 'Uganda'), ('TZA', 'Tanzania')]   # unit number = position + 1
TOWNS = {'Mogadishu': 'Mogadishu', 'Kismaayo': 'Kismayo', 'Jawhar': 'Jowhar', 'Beledweyne': 'Beledweyne', 'Luuq': 'Luuq', 'Dolo Bay': 'Dolo', 'Gode': 'Gode', 'Goba': 'Goba', 'Addis Ababa': 'Addis Ababa'}   # Natural Earth name -> name drawn
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
PROJ = '+proj=laea +lat_0=4.5 +lon_0=42.5 +datum=WGS84 +units=m'
CELL = 500.0
ASPECT = 12.0 / 11.2713                                                                              # width : height of the map window on the page (see make_map.py)
TE_WIDE = ('-700000', '-900000', '800000', '900000')                                                # map metres: the wider box for the line work of the dark version
BOX = ('36', '-4', '50', '13')                                                                      # lon/lat box for reading rivers and shapes; larger than the window
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for name, (p, h) in INPUTS.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'
vz = lambda key, inner: f'/vsizip/{INPUTS[key][0]}/{inner}'
csv.field_size_limit(10 ** 9)


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def wkt_parts(w):
    return [np.array([[float(v) for v in pt.split()[:2]] for pt in part.split(',')], dtype=np.float64) for part in re.findall(r'\(([^()]+)\)', w)]


def wkt_lines(path, keep=()):
    out = []
    with open(path, newline='', encoding='utf-8') as fh:
        rd = csv.reader(fh); head = next(rd); iw = head.index('WKT') if 'WKT' in head else 0
        for row in rd:
            att = tuple(row[head.index(k)] for k in keep)
            out += [(a, att) for a in wkt_parts(row[iw]) if len(a) >= 2]
    return out


def pack(lines):
    xy = np.concatenate([a for a, _ in lines]).astype(np.float32) if lines else np.zeros((0, 2), np.float32)
    return xy, np.concatenate([[0], np.cumsum([len(a) for a, _ in lines])]).astype(np.int64)


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    # ---- rivers: every reach in the box, already in map coordinates
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'r.csv'), vz('rivers', 'HydroRIVERS_v10_af_shp/HydroRIVERS_v10_af.shp'), '-spat', *BOX, '-t_srs', PROJ, '-lco', 'GEOMETRY=AS_WKT'])
    R = {}
    with open(td / 'r.csv', newline='', encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            R[int(r['HYRIV_ID'])] = (int(r['NEXT_DOWN']), float(r['CATCH_SKM']), float(r['UPLAND_SKM']), int(r['ORD_STRA']), float(r['DIS_AV_CMS']), float(r['LENGTH_KM']), wkt_parts(r['WKT'])[0])
    for k, v in EXPECT_UPLAND.items():
        assert abs(R[k][2] - v) < 1.0, (k, R[k][2])
    assert R[OUTLET][0] == 0 and R[JUBA][0] == R[SHABELLE][0]
    kids = {}
    for i, v in R.items():
        kids.setdefault(v[0], []).append(i)
    def upstream(start):
        out, todo = [], [start]
        while todo:
            c = todo.pop(); out.append(c); todo += kids.get(c, [])
        return out
    juba, shab = upstream(JUBA), upstream(SHABELLE)
    lower, c = [], R[JUBA][0]
    while c != 0:
        lower.append(c); c = R[c][0]
    assert lower[-1] == OUTLET and not (set(juba) & set(shab))
    ids = np.array(juba + lower + shab); basin = np.array([1] * len(juba) + [3] * len(lower) + [2] * len(shab), np.uint8)       # 1 Juba, 2 Shabelle, 3 shared lower course
    # the catchment areas of a basin must add up to the upstream area at its foot (a reach's UPLAND_SKM includes its own catchment)
    sums = {'Juba': sum(R[i][1] for i in juba), 'Shabelle': sum(R[i][1] for i in shab)}
    assert abs(sums['Juba'] - R[JUBA][2]) / R[JUBA][2] < 0.002 and abs(sums['Shabelle'] - R[SHABELLE][2]) / R[SHABELLE][2] < 0.002, sums
    # ---- window: the two basins plus a margin, in the proportions of the page window
    allxy = np.concatenate([R[i][6] for i in ids])
    bx0, by0 = allxy.min(axis=0); bx1, by1 = allxy.max(axis=0)
    H = (by1 - by0) + 150000.0; W = H * ASPECT
    assert W >= (bx1 - bx0) + 60000.0
    Y0 = np.floor((by0 - 75000.0) / CELL) * CELL; NY = int(np.ceil(H / CELL)); Y1 = Y0 + NY * CELL
    NX = int(round(NY * ASPECT)); X0 = np.floor((bx0 - 110000.0) / CELL) * CELL; X1 = X0 + NX * CELL          # the basins sit to the left, the sea and the legend to the right
    assert X1 > bx1 + 30000.0, (X1, bx1)
    TE = (str(X0), str(Y0), str(X1), str(Y1))
    # ---- shapes: Natural Earth units burned by cell centre (0 sea, 1..9 units, 100 other land, 200 lake)
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'c_ll.gpkg'), vz('countries', 'ne_10m_admin_0_countries.shp'), '-clipsrc', *BOX, '-select', 'ADM0_A3,ADMIN', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI'])
    case = ' '.join(f"WHEN '{a}' THEN {i + 1}" for i, (a, _) in enumerate(UNITS))
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'c.gpkg'), str(td / 'c_ll.gpkg'), '-t_srs', PROJ, '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI', '-dialect', 'SQLITE',
         '-sql', f'SELECT geom, ADM0_A3, CAST(CASE ADM0_A3 {case} ELSE 100 END AS INTEGER) AS idx FROM countries'])
    run([tool('gdal_rasterize'), '-q', '-l', 'countries', '-a', 'idx', '-init', '0', '-ot', 'Byte', '-te', *TE, '-tr', str(CELL), str(CELL), '-of', 'GTiff', '-co', 'COMPRESS=DEFLATE', str(td / 'c.gpkg'), str(td / 'unit.tif')])
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'l.gpkg'), vz('lakes', 'ne_10m_lakes.shp'), '-clipsrc', *BOX, '-t_srs', PROJ, '-select', 'name', '-nln', 'lakes', '-nlt', 'PROMOTE_TO_MULTI'])
    run([tool('gdal_rasterize'), '-q', '-l', 'lakes', '-burn', '200', str(td / 'l.gpkg'), str(td / 'unit.tif')])
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', str(td / 'unit.tif'), str(td / 'unit.bin')])
    unit = np.fromfile(td / 'unit.bin', np.uint8).reshape(NY, NX).copy()
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'coast.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-clipdst', *TE, '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'borders.csv'), vz('borders', 'ne_10m_admin_0_boundary_lines_land.shp'), '-clipsrc', *BOX, '-t_srs', PROJ, '-clipdst', *TE,
         '-select', 'FEATURECLA,ADM0_A3_L,ADM0_A3_R', '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'lakes.csv'), str(td / 'l.gpkg'), '-clipdst', *TE, '-lco', 'GEOMETRY=AS_WKT'])
    names = ', '.join(f"'{c}'" for c in TOWNS)
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'towns.csv'), vz('places', 'ne_10m_populated_places_simple.shp'), '-where', f'name IN ({names})', '-t_srs', PROJ, '-select', 'name,adm0_a3', '-lco', 'GEOMETRY=AS_XY'])
    coast = wkt_lines(td / 'coast.csv'); borders = wkt_lines(td / 'borders.csv', keep=('FEATURECLA', 'ADM0_A3_L', 'ADM0_A3_R')); lakes = wkt_lines(td / 'lakes.csv')
    # the same coast and boundary lines once more, clipped to a wider box for the full-page dark version; the box stays inside the lon/lat reading box so its straight edges never show
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'coast_w.csv'), str(td / 'c.gpkg'), '-dialect', 'SQLITE', '-sql', 'SELECT ST_Boundary(ST_Union(geom)) AS geom FROM countries', '-clipdst', *TE_WIDE, '-lco', 'GEOMETRY=AS_WKT'])
    run([tool('ogr2ogr'), '-q', '-f', 'CSV', str(td / 'borders_w.csv'), vz('borders', 'ne_10m_admin_0_boundary_lines_land.shp'), '-clipsrc', *BOX, '-t_srs', PROJ, '-clipdst', *TE_WIDE,
         '-select', 'FEATURECLA,ADM0_A3_L,ADM0_A3_R', '-lco', 'GEOMETRY=AS_WKT'])
    coast_w = wkt_lines(td / 'coast_w.csv'); borders_w = wkt_lines(td / 'borders_w.csv', keep=('FEATURECLA', 'ADM0_A3_L', 'ADM0_A3_R'))
    with open(td / 'towns.csv', newline='', encoding='utf-8') as fh:
        towns = {r['name']: (float(r['X']), float(r['Y'])) for r in csv.DictReader(fh)}
assert sorted(towns) == sorted(TOWNS), sorted(towns)
KNOWN = {'International boundary (verify)': 0, 'Disputed (please verify)': 1, 'Indefinite (please verify)': 2}
assert {att[0] for _, att in borders} <= set(KNOWN)
bcode = np.array([KNOWN[att[0]] for _, att in borders], np.uint8)
special = sorted({f'{att[0]}: {att[1]}-{att[2]}' for _, att in borders if KNOWN[att[0]]})

# ---- the unit under the middle vertex of every reach
geom = [R[i][6] for i in ids]
mid = np.array([g[len(g) // 2] for g in geom])
col = np.floor((mid[:, 0] - X0) / CELL).astype(int); row = np.floor((Y1 - mid[:, 1]) / CELL).astype(int)
assert col.min() >= 0 and col.max() < NX and row.min() >= 0 and row.max() < NY
ru = unit[row, col]
catch = np.array([R[i][1] for i in ids]); upland = np.array([R[i][2] for i in ids]); order = np.array([R[i][3] for i in ids], np.uint8); length = np.array([R[i][5] for i in ids])
name_of = {i + 1: n for i, (_, n) in enumerate(UNITS)}; name_of.update({0: 'sea cell', 100: 'other land', 200: 'lake cell'})
def by_unit(sel):
    tot = float(catch[sel].sum()); out = {}
    for u in sorted(set(ru[sel].tolist()), key=lambda u: -float(catch[sel & (ru == u)].sum())):
        a = float(catch[sel & (ru == u)].sum()); out[name_of[int(u)]] = {'reaches': int((sel & (ru == u)).sum()), 'catchment_km2': round(a, 1), 'share_pct': round(100 * a / tot, 2), 'river_km': round(float(length[sel & (ru == u)].sum()), 1)}
    return {'catchment_km2': round(tot, 1), 'reaches': int(sel.sum()), 'by_unit': out}
JU, SH = (basin == 1) | (basin == 3), basin == 2
def at_border(foot_first, home='Somalia'):
    """Main stem = from the foot upwards, always the tributary with the larger upstream area. Reports the first main-stem reach whose unit is `home` (its upstream area includes whatever joins at the border)."""
    pos = {int(i): k for k, i in enumerate(ids)}
    c = foot_first; chain = []
    while True:                                                                                      # main stem upwards: always the tributary with the larger upstream area
        chain.append(c); ch = [k for k in kids.get(c, []) if k in pos]
        if not ch:
            break
        c = max(ch, key=lambda k: R[k][2])
    chain = chain[::-1]                                                                              # source first
    us = [name_of[int(ru[pos[k]])] for k in chain]
    first_home = next(k for k, u in enumerate(us) if u == home)
    return {'main_stem_reaches': len(chain), 'main_stem_km': round(sum(R[k][5] for k in chain), 1), 'source_xy_m': [round(float(v), 1) for v in R[chain[0]][6][0]],
            'upstream_km2_at_the_first_main_stem_reach_in_' + home: round(R[chain[first_home]][2], 1), 'upstream_km2_at_the_foot': round(R[foot_first][2], 1),
            'modelled_discharge_m3_s_there_and_at_the_foot': [R[chain[first_home]][4], R[foot_first][4]], 'chain': chain, 'units_along_the_main_stem': [u for k, u in enumerate(us) if k == 0 or u != us[k - 1]]}
log = {'inputs_sha256': {p.name: h for p, h in INPUTS.values()}, 'projection': PROJ, 'grid': {'x_m': [float(X0), float(X1)], 'y_m': [float(Y0), float(Y1)], 'cell_m': CELL, 'size': [NX, NY]},
       'reaches_read_in_box': len(R), 'key_reaches': {'outlet': OUTLET, 'juba_above_the_junction': JUBA, 'shabelle_above_the_junction': SHABELLE, 'lagh_dera_left_out': LAGH_DERA, 'upland_km2': {str(k): R[k][2] for k in EXPECT_UPLAND}},
       'shared_lower_course': {'reaches': len(lower), 'km': round(sum(R[i][5] for i in lower), 1)},
       'catchment_sum_check_km2': {k: [round(v, 1), R[JUBA if k == 'Juba' else SHABELLE][2]] for k, v in sums.items()},
       'juba': by_unit(JU), 'shabelle': by_unit(SH), 'both': by_unit(JU | SH), 'juba_main_stem': at_border(JUBA), 'shabelle_main_stem': at_border(SHABELLE),
       'boundary_classes_in_window': {c: int((bcode == KNOWN[c]).sum()) for c in KNOWN}, 'boundaries_not_plain_international': special, 'towns': {TOWNS[k]: [round(v[0], 1), round(v[1], 1)] for k, v in towns.items()}}
stems = {}
for k in ('juba_main_stem', 'shabelle_main_stem'):
    ch = log[k].pop('chain')                                                                         # source first; each reach is stored source end first, so the pieces join in order
    stems[k] = np.concatenate([R[i][6] for i in ch]).astype(np.float32)
rxy, roff = pack([(g, ()) for g in geom]); cxy, coff = pack(coast); bxy, boff = pack(borders); lxy, loff = pack(lakes)
np.savez_compressed(DATA / 'rivers.npz', reach_xy=rxy, reach_off=roff, reach_id=ids, reach_basin=basin, reach_unit=ru, reach_upland=upland.astype(np.float32), reach_order=order,
                    unit=unit, frame=np.array([X0, X1, Y0, Y1, CELL]), coast_xy=cxy, coast_off=coff, border_xy=bxy, border_off=boff, border_class=bcode, lake_xy=lxy, lake_off=loff,
                    juba_stem_xy=stems['juba_main_stem'], shabelle_stem_xy=stems['shabelle_main_stem'], town_names=np.array([TOWNS[k] for k in TOWNS]), town_xy=np.array([towns[k] for k in TOWNS], dtype=np.float64))
assert {att[0] for _, att in borders_w} <= set(KNOWN)
wxy, woff = pack(coast_w); vxy, voff = pack(borders_w)
np.savez_compressed(DATA / 'lines_wide.npz', coast_xy=wxy, coast_off=woff, border_xy=vxy, border_off=voff, border_class=np.array([KNOWN[att[0]] for _, att in borders_w], np.uint8), box=np.array([float(v) for v in TE_WIDE]))
log['wide_line_work'] = {'box_m': [float(v) for v in TE_WIDE], 'coast_lines': len(coast_w), 'boundary_lines': len(borders_w),
                         'not_plain_international': sorted({f'{att[0]}: {att[1]}-{att[2]}' for _, att in borders_w if KNOWN[att[0]]})}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('grid', 'reaches_read_in_box', 'shared_lower_course', 'catchment_sum_check_km2', 'juba', 'shabelle', 'both', 'juba_main_stem', 'shabelle_main_stem', 'boundaries_not_plain_international')}, indent=1, ensure_ascii=False))
