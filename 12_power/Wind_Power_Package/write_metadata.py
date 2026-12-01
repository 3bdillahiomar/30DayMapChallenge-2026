"""Day 12 (Power), The power in the wind: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run after prepare_data.py, make_map.py (300 and 600 dpi), validate_wind.py and package_outputs.py:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
DL = ROOT / 'downloads' / 'global_wind_atlas'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
val = json.loads((ROOT / 'data' / 'validation_log.json').read_text(encoding='utf-8'))
key = json.loads((OUT / 'Wind_Power_Key_numbers.json').read_text(encoding='utf-8'))
gdal = subprocess.run([shutil.which('gdalwarp'), '--version'], capture_output=True, text=True).stdout.strip()
meta = {
    'built_on': '2026-11-12',
    'challenge': '#30DayMapChallenge 2026, Day 12: Power',
    'title': 'The power in the wind',
    'version': 'v4 (the picture is v3 with the Atlas credit corrected from "v3" to "4.0"; nothing else changed; v3 = same wind data and classes as v1 and v2; v3 drops the two headline numbers, makes the map window larger and moves the legend into the sea; v1 and v2 files kept in outputs/)',
    'what_it_is': 'a published wind-resource atlas (a model, stated as such on the map) over the land; no estimate of mine. v1 and v2 also showed a survey figure on electricity beside the map; v3 does not',
    'sources': {
        'wind_power_density': {'publisher': 'Global Wind Atlas 4.0 (DTU Wind and Energy Systems; released 18 June 2025 with funding from the World Bank\'s ESMAP), country file SOM, power-density at 100 m (W/m2)', 'version_evidence': 'served from a folder named country_tifs_v4 and dated 12 June 2025 (saved headers); v1 to v3 of the map credited "v3", which was wrong; the Atlas\'s own release notes would not load, so the version is inferred', 'file': 'downloads/global_wind_atlas/SOM_power-density_100m.tif (56,493,883 bytes)',
                               'sha256': sha(DL / 'SOM_power-density_100m.tif'), 'request': 'downloads/global_wind_atlas/request.txt', 'licence': 'not re-read in this session; read the Atlas terms before republishing'},
        'wind_speed': {'publisher': 'the same, wind-speed at 100 m (m/s); used only for the unit check', 'file': 'downloads/global_wind_atlas/SOM_wind-speed_100m.tif (54,469,571 bytes)', 'sha256': sha(DL / 'SOM_wind-speed_100m.tif')},
        'land_mask': {'publisher': 'GHS-BUILT-S R2023A, 2025 epoch, 100 m (European Commission JRC), read from 09_urban_rural/Built_Land_Package/inputs/; used only to say which cells are land',
                      'sha256': log['inputs_sha256']['ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif'], 'licence': 'not confirmed in this session'},
        'electricity_not_on_v3_map': {'note': 'shown on v1 and v2 only; kept here because the post text still quotes it', 'publisher':'Somali Health and Demographic Survey 2020, Somalia National Bureau of Statistics, Table 2.7 (SoNADA catalog 50, public-use)', 'file': '11_sound/Somali_Radio_Package/downloads/shds_report/SHDS_Report_2020.pdf',
                        'sha256': '8606b0f4b564e883b2f2bac06a54afa0e426bccddb06f5bdc78e0782165a91c7', 'values': 'households using electricity: total 44.3%, urban 66.2%, rural 17.2%, nomadic 0.1%'}},
    'results': {k: key[k] for k in ('land_km2_with_wind_value', 'share_of_land_pct_at_or_above_300_w_m2', 'class_shares_pct', 'power_density_land_w_m2', 'wind_speed_land_m_s', 'share_of_land_above_w_m2_pct', 'km_per_inch')},
    'grid': log['grid'],
    'land_cells_without_wind_value': log['land_cells_without_wind_value'],
    'units_check_median_ratio_reported_power_density_to_half_rho_v_cubed': log['units_check_median_ratio_reported_power_density_to_half_rho_v_cubed'],
    'validation': val,
    'method': 'see the docstrings of prepare_data.py and make_map.py: Atlas rasters warped to a 500 m Lambert azimuthal equal-area grid (6 N, 47 E) by cell averaging; land by nearest neighbour from the GHS-BUILT-S raster; seven classes by np.digitize; shares of land cells with an Atlas value',
    'checks': [
        'two consecutive runs gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256 compared); two runs of prepare_data.py gave identical arrays',
        f"grid against the native Atlas raster at {val['sample']:,} random land cells: median relative difference {val['relative_difference_median'] * 100:.2f}%, 90th percentile {val['relative_difference_p90'] * 100:.1f}%; share at or above 300 W/m2 {val['share_at_or_above_300_pct_grid_value']}% by the grid and {val['share_at_or_above_300_pct_native_value']}% by the native raster in the sample, {val['share_at_or_above_300_pct_map_all_land']}% for all land",
        f"units: the median ratio of reported power density to 0.5 x 1.225 x (mean speed)^3 is {log['units_check_median_ratio_reported_power_density_to_half_rho_v_cubed']} (it must exceed 1), consistent with W/m2 and m/s",
        'the PNG was opened and criticised twice: "100 m" was split across two lines (fixed with no-break spaces), the lower right was empty (filled with the electricity figure as a second headline) and a faint horizontal line near the south-west was traced to the Atlas data itself and disclosed',
        'v4: two consecutive runs of make_map.py gave byte-identical PNG at 300 dpi and at 600 dpi, and the class table and key-numbers JSON are byte-identical to v3',
        'v3: two consecutive runs of make_map.py gave byte-identical PNG at 300 dpi and at 600 dpi; the class table is byte-identical to v1 and v2 (same SHA-256); the key-numbers JSON differs from v1 and v2 in two entries only: the electricity entry, which v3 no longer writes, and km_per_inch (147.78, because the map window is larger; all wind numbers are unchanged); the render was checked for overflow and overlap (legend, scale bar, town labels, source lines)',
        f"Equator seam: in the native raster the mean of the row at latitude {val['equator_seam']['lat_above']} is {val['equator_seam']['row_mean_above_w_m2']} W/m2 and of the row just south {val['equator_seam']['row_mean_below_w_m2']} W/m2 (median row step {val['equator_seam']['median_row_step_w_m2']}); 3.3% of the land (21,176 km2) lies south of it; left as it is and stated on the map"],
    'interpretation_limits': [
        'a modelled long-term average, not measurements; not checked against measured wind',
        'power density is not what a wind farm would produce; it ignores grid, roads, ownership, security, cost and protected land',
        'the Atlas has a seam at the Equator (values drop by about a third just south of it), in the source data',
        'shares are of land cells that have an Atlas value; 2,187 land cells (0.14%) do not; land area comes from the GHS-BUILT-S mask and was not checked against an official figure',
        'v1 and v2 showed the survey electricity figure (44.3% of households; the survey left out Lower Shabelle, Middle Juba and the rural and nomadic parts of Bay); it came from a different source and was not related to the wind by this analysis. v3 does not show it',
        'town positions are approximate (typed from general knowledge)'],
    'not_checked': [
        'the Atlas against measured wind',
        'the land mask against an official coastline',
        'the Atlas licence terms',
        'the GHS-BUILT-S licence terms',
        'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'make_map.py', 'validate_wind.py', 'package_outputs.py', 'write_metadata.py')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('wind_power_linkedin maps', 'wind_power_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
