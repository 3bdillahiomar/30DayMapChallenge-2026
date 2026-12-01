"""Day 9 (Urban-rural) | Built land: put the GHSL built-up raster and the urban centres on one 100 m grid.

Run from anywhere:   python -I prepare_data.py
Inputs (read only, outside this package; copied into inputs/ and their SHA-256 asserted):
  ../../../ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif      GHS-BUILT-S R2023A, 2025 epoch, 100 m, ESRI:54009 (World Mollweide), UInt16, NoData 65535
  ../../../Somalia_Business_Employment_Cluster/ghsl/som_ghs_2025_urban_centres.(shp|shx|dbf|prj|cst)   41 GHSL urban centres (39 in the country)
Uses the GDAL command-line tools gdalinfo, ogr2ogr, gdal_rasterize and gdal_translate found on PATH (GDAL 3.13.1 was used). No network access.

What it does
  1. Keeps the urban centres whose country field is 'Somalia' (drops one in Kenya and one in Ethiopia) and numbers them 1 to 39 in source order.
  2. Draws distance bands around each centre's EDGE in an azimuthal equidistant projection centred on 46 E, 5 N (distances correct to about 0.4% across the
     country; World Mollweide keeps area but not distance, and is 10 to 20% off in distance here), then moves them to World Mollweide.
  3. Burns onto the raster's own 100 m grid: class (1 = inside an urban centre, 2 = within 5 km of its edge, 3 = 5 to 20 km, 4 = 20 to 50 km, 0 = further)
     and the number of the urban centre.

Writes to data/:
  grid_100m.npz                 built (uint16, m2 of built-up surface per 100 m cell, 65535 = no data), cls (uint8), ucid (uint8), x0, y_top, cell
  urban_centres_mollweide.geojson   the 39 centres in EPSG ESRI:54009, 1 m precision, with uc_id
  prepare_log.json              counts and checks
"""
import hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
SRC_TIF = ROOT.parents[2] / 'ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif'
SRC_SHP = ROOT.parents[2] / 'Somalia_Business_Employment_Cluster' / 'ghsl'
INP, DATA = ROOT / 'inputs', ROOT / 'data'
INP.mkdir(exist_ok=True); DATA.mkdir(exist_ok=True)
SHAS = {
    'ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif': 'be15ec872b7c4a50aff3bbb87599156294548b91d74e9f029a13e9e2827f62e5',
    'som_ghs_2025_urban_centres.shp': 'cac4c99a2839023b5740937b73a2680297c69df5edde5efa7956d271143489b9',
    'som_ghs_2025_urban_centres.shx': '8761a4309281a10a457ca8d7a36eea4a0a0e994fa4c2131c817c42a96e8b7ed3',
    'som_ghs_2025_urban_centres.dbf': '1dcc8da96b081045351e958f7adead7129e5d8d724832d02e6c0076733eaf73c',
    'som_ghs_2025_urban_centres.prj': 'de5c1395a1ffc517ee2112b217c89595d01a7944eb65374c06547d4771b29167',
    'som_ghs_2025_urban_centres.cst': '3ad3031f5503a4404af825262ee8232cc04d4ea6683d42c5dd0a2f2a27ac9824',
}
BANDS = ((50000, 4), (20000, 3), (5000, 2), (0, 1))                       # (buffer in m, class); burned in this order so the nearer band overwrites the further one
AEQD = '+proj=aeqd +lat_0=5 +lon_0=46 +datum=WGS84 +units=m +no_defs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    assert r.returncode == 0, f'{cmd[0]} failed: {r.stderr.strip()[:400]}'
    return r.stdout


for name, want in SHAS.items():                                           # 1. inputs
    dst = INP / name
    if not dst.exists():
        shutil.copyfile((SRC_TIF if name.endswith('.tif') else SRC_SHP / name), dst)
    assert sha(dst) == want, f'{name} is not the file this package was built from'

info = json.loads(run(['gdalinfo', '-json', INP / 'ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif']))
gt, (W, H) = info['geoTransform'], info['size']
assert (gt[1], gt[5], gt[2], gt[4]) == (100.0, -100.0, 0.0, 0.0) and 'Mollweide' in info['coordinateSystem']['wkt']
b1 = info['bands'][0]
assert b1['type'] == 'UInt16' and b1['noDataValue'] == 65535
x0, y_top = gt[0], gt[3]
te = [x0, y_top - H * 100, x0 + W * 100, y_top]

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    # 2. the urban centres in Somalia, in World Mollweide, with a number
    run(['ogr2ogr', '-f', 'GeoJSON', tmp / 'uc_raw.geojson', INP / 'som_ghs_2025_urban_centres.shp', '-t_srs', 'ESRI:54009', '-where', "gc_cnt_gad='Somalia'",
         '-select', 'id_uc_g0,gc_ucn_mai,gc_cnt_gad,gc_uca_km2,gc_pop_tot,gc_ucb_yob,gc_dev_wig', '-nln', 'urban_centres', '-lco', 'COORDINATE_PRECISION=0'])
    fc = json.loads((tmp / 'uc_raw.geojson').read_text(encoding='utf-8'))
    n_all = int(run(['ogrinfo', '-so', '-al', INP / 'som_ghs_2025_urban_centres.shp']).split('Feature Count:')[1].split()[0])
    for k, f in enumerate(fc['features'], 1):
        f['properties']['uc_id'] = k
    fc['name'] = 'urban_centres'
    (DATA / 'urban_centres_mollweide.geojson').write_text(json.dumps(fc, separators=(',', ':'), ensure_ascii=False) + '\n', encoding='utf-8')
    n_uc = len(fc['features'])
    assert n_uc == 39 and n_all == 41
    names = [f['properties']['gc_ucn_mai'] for f in fc['features']]
    assert len(set(names)) == n_uc and all(f['properties']['gc_cnt_gad'] == 'Somalia' for f in fc['features'])
    # 3. distance bands in azimuthal equidistant, then back to World Mollweide
    run(['ogr2ogr', '-f', 'GPKG', tmp / 'uc_aeqd.gpkg', DATA / 'urban_centres_mollweide.geojson', '-s_srs', 'ESRI:54009', '-t_srs', AEQD, '-nln', 'urban_centres'])
    for r_m, cls in BANDS:
        run(['ogr2ogr', '-f', 'GPKG', '-append', tmp / 'bands_aeqd.gpkg', tmp / 'uc_aeqd.gpkg', '-dialect', 'sqlite', '-sql',
             f'SELECT ST_Buffer(geom, {r_m}) AS geom, {cls} AS cls FROM urban_centres', '-nln', 'bands'])
    run(['ogr2ogr', '-f', 'GPKG', tmp / 'bands_moll.gpkg', tmp / 'bands_aeqd.gpkg', '-t_srs', 'ESRI:54009', '-nln', 'bands'])
    # 4. burn onto the raster's 100 m grid
    for out, attr, layer, src in (('cls.tif', 'cls', 'bands', 'bands_moll.gpkg'), ('ucid.tif', 'uc_id', 'urban_centres', None)):
        cmd = ['gdal_rasterize', '-init', '0', '-a', attr, '-ot', 'Byte', '-tr', '100', '100', '-te', *te, '-l', layer,
               tmp / src if src else DATA / 'urban_centres_mollweide.geojson', tmp / out]
        run(cmd)
        run(['gdal_translate', '-of', 'ENVI', tmp / out, tmp / (out[:-4] + '.raw')])
    run(['gdal_translate', '-of', 'ENVI', INP / 'ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif', tmp / 'built.raw'])
    built = np.fromfile(tmp / 'built.raw', dtype='<u2').reshape(H, W)
    cls = np.fromfile(tmp / 'cls.raw', dtype='u1').reshape(H, W)
    ucid = np.fromfile(tmp / 'ucid.raw', dtype='u1').reshape(H, W)

valid = built != 65535
assert int(built[valid].max()) <= 10000, 'values above one cell in square metres'
assert int(ucid.max()) == n_uc and (cls[ucid > 0] == 1).all(), 'every urban-centre cell must be class 1'
np.savez_compressed(DATA / 'grid_100m.npz', built=built, cls=cls, ucid=ucid, x0=np.float64(x0), y_top=np.float64(y_top), cell=np.float64(100.0))
log = {
    'inputs_sha256': SHAS, 'grid': {'cols': W, 'rows': H, 'cell_m': 100, 'x0': x0, 'y_top': y_top, 'extent': te, 'crs': 'ESRI:54009 (World Mollweide)'},
    'raster': {'type': 'UInt16', 'nodata': 65535, 'valid_cells': int(valid.sum()), 'valid_area_km2': round(int(valid.sum()) * 0.01, 1), 'built_max_m2': int(built[valid].max()),
               'built_total_m2': int(built[valid].sum(dtype=np.uint64)), 'cells_with_any_built': int((valid & (built > 0)).sum())},
    'urban_centres': {'in_source_file': n_all, 'kept_in_country': n_uc, 'dropped': 'the centres whose country field is not Somalia (Mandera, Kenya; Togechane, Ethiopia)',
                      'names': names, 'cells_inside': int((cls == 1).sum()), 'cells_inside_no_data': int(((cls == 1) & ~valid).sum())},
    'bands': {'edges_m': [5000, 20000, 50000], 'projection_for_distances': AEQD,
              'cells_by_class_valid': {str(k): int((valid & (cls == k)).sum()) for k in range(5)}},
}
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('raster', 'urban_centres')}, indent=1)[:1500])
print({k: v for k, v in log['bands']['cells_by_class_valid'].items()}, [p.name for p in sorted(DATA.iterdir())])
