"""Day 12 (Power) | The power in the wind: Global Wind Atlas mean wind power density at 100 m over the land, on one 500 m equal-area grid.

Run from anywhere:   python -I prepare_data.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted):
  downloads/global_wind_atlas/SOM_power-density_100m.tif   Global Wind Atlas 4.0 (DTU Wind and Energy Systems; wrongly called v3 here until 2026-11-12, see the README), country file for Somalia, mean power density at 100 m above ground,
                                                           W/m2, EPSG:4326, 0.0025 degree cells (about 280 m), Float32, NaN = no data, covers land and the sea out to 54.5 E
  downloads/global_wind_atlas/SOM_wind-speed_100m.tif      the same grid: mean wind speed at 100 m, m/s
  ../../09_urban_rural/Built_Land_Package/inputs/ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif   GHS-BUILT-S R2023A 2025 epoch, 100 m, World Mollweide, UInt16, NoData 65535: used ONLY as the land mask
                                                           (a cell is land when it has data); the same mask and land area (about 640,800 km2) as the Day 9 map, not checked against an official figure
Tools: gdalwarp and gdaltransform from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Method
  grid       Lambert azimuthal equal-area centred on 6 N, 47 E (+proj=laea +lat_0=6 +lon_0=47 +datum=WGS84), 500 m cells, E -720 to 560 km and N -900 to 730 km (2,560 x 3,260 cells).
  wind       the two Atlas rasters are warped to that grid by cell averaging (average of the source cells that fall in each 500 m cell).
  land       the land raster is warped by nearest neighbour (the 100 m cell at the centre of each 500 m cell decides). Statistics use land cells that also have an Atlas value.
  units      reported power density is checked against 0.5 x 1.225 x (mean speed)^3 (it must be larger, because the mean of cubes exceeds the cube of the mean): the median ratio is printed.

Writes data/grid.npz (pd, ws as float32 with NaN, land as bool, the frame, the town positions) and data/prepare_log.json.
"""
import hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
DL = ROOT / 'downloads' / 'global_wind_atlas'
LAND = PROJECT / '09_urban_rural' / 'Built_Land_Package' / 'inputs' / 'ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif'
SHAS = {DL / 'SOM_power-density_100m.tif': 'ca82f6a528b5cf13e7fb53bd93029432ca1e610a68231f0df070efafd7d0962b',
        DL / 'SOM_wind-speed_100m.tif': '9d2dd6013ab0e2da38d420f861b83ca8b26a34150b86bbb6193c011766fc98de',
        LAND: 'be15ec872b7c4a50aff3bbb87599156294548b91d74e9f029a13e9e2827f62e5'}
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
PROJ = '+proj=laea +lat_0=6 +lon_0=47 +datum=WGS84 +units=m'
X0, X1, Y0, Y1, CELL = -720000.0, 560000.0, -900000.0, 730000.0, 500.0
NX, NY = int(round((X1 - X0) / CELL)), int(round((Y1 - Y0) / CELL))
TOWNS = {'Mogadishu': (45.3419, 2.0392), 'Hargeisa': (44.0606, 9.5656), 'Berbera': (45.0131, 10.4395), 'Bosaso': (49.1816, 11.2842), 'Garowe': (48.4833, 8.4000),
         'Baidoa': (43.6500, 3.1167), 'Kismayo': (42.5489, -0.3603), 'Beledweyne': (45.2040, 4.7360)}
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHAS.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:2], r.stderr[:400])
    return r


def warp(src, dst, resample, ot, srcnodata, dstnodata, s_srs=None):
    cmd = [tool('gdalwarp'), '-q', '-overwrite', '-t_srs', PROJ, '-te', str(X0), str(Y0), str(X1), str(Y1), '-tr', str(CELL), str(CELL), '-r', resample, '-ot', ot,
           '-srcnodata', srcnodata, '-dstnodata', dstnodata, '-of', 'ENVI']
    if s_srs:
        cmd += ['-s_srs', s_srs]
    run(cmd + [str(src), str(dst)])
    dt = {'Float32': '<f4', 'UInt16': '<u2'}[ot]
    hdr = Path(str(dst) + '.hdr')
    if not hdr.exists():
        hdr = Path(str(dst).rsplit('.', 1)[0] + '.hdr')
    h = {a.strip(): b.strip() for a, b in (l.split('=', 1) for l in hdr.read_text().splitlines() if '=' in l)}
    assert int(h['samples']) == NX and int(h['lines']) == NY, h
    return np.fromfile(dst, dtype=dt).reshape(NY, NX)                                              # row 0 = the northern edge


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pd = warp(DL / 'SOM_power-density_100m.tif', td / 'pd.bin', 'average', 'Float32', 'nan', 'nan', 'EPSG:4326')
    ws = warp(DL / 'SOM_wind-speed_100m.tif', td / 'ws.bin', 'average', 'Float32', 'nan', 'nan', 'EPSG:4326')
    lm = warp(LAND, td / 'land.bin', 'near', 'UInt16', '65535', '65535')
    inp = '\n'.join(f'{lo} {la}' for lo, la in TOWNS.values()) + '\n'
    r = run([tool('gdaltransform'), '-s_srs', '+proj=longlat +datum=WGS84', '-t_srs', PROJ], input=inp)
    xy = np.array([[float(v) for v in l.split()[:2]] for l in r.stdout.strip().splitlines()])
land = lm != 65535
ok = land & np.isfinite(pd) & np.isfinite(ws)
assert np.array_equal(np.isfinite(pd), np.isfinite(ws))
cell_km2 = CELL * CELL / 1e6
v = pd[ok]; s = ws[ok]
ratio = np.median(v / (0.5 * 1.225 * s ** 3))
assert ratio > 1.0, ratio
TH = [100, 200, 300, 400, 500, 600, 800, 1000]
log = {'inputs_sha256': {p.name: h for p, h in SHAS.items()}, 'projection': PROJ, 'grid': {'x_m': [X0, X1], 'y_m': [Y0, Y1], 'cell_m': CELL, 'size': [NX, NY]},
       'land_cells': int(land.sum()), 'land_km2': round(float(land.sum()) * cell_km2, 1), 'land_cells_with_wind_value': int(ok.sum()), 'land_cells_without_wind_value': int((land & ~ok).sum()),
       'wind_cells_on_sea_or_outside_land': int((np.isfinite(pd) & ~land).sum()),
       'units_check_median_ratio_reported_power_density_to_half_rho_v_cubed': round(float(ratio), 3),
       'power_density_land_w_m2': {'min': round(float(v.min()), 1), 'mean': round(float(v.mean()), 1), 'median': round(float(np.median(v)), 1), 'p10': round(float(np.percentile(v, 10)), 1), 'p90': round(float(np.percentile(v, 90)), 1), 'max': round(float(v.max()), 1)},
       'wind_speed_land_m_s': {'median': round(float(np.median(s)), 2), 'p10': round(float(np.percentile(s, 10)), 2), 'p90': round(float(np.percentile(s, 90)), 2), 'max': round(float(s.max()), 2)},
       'share_of_land_above_w_m2_pct': {str(t): round(100 * float((v >= t).mean()), 2) for t in TH},
       'land_area_km2_above_w_m2': {str(t): round(float((v >= t).sum()) * cell_km2, 1) for t in TH}}
np.savez_compressed(DATA / 'grid.npz', pd=pd, ws=ws, land=land, frame=np.array([X0, X1, Y0, Y1, CELL]), towns_xy=xy, towns=np.array(list(TOWNS)))
(DATA / 'prepare_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('land_km2', 'land_cells_without_wind_value', 'units_check_median_ratio_reported_power_density_to_half_rho_v_cubed', 'power_density_land_w_m2', 'wind_speed_land_m_s', 'share_of_land_above_w_m2_pct')}, indent=1))
