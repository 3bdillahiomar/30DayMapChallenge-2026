"""Day 12 (Power), Wind power in East Africa: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run after prepare_data.py, validate_wind.py, make_map.py (300 and 600 dpi) and package_outputs.py:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
val = json.loads((ROOT / 'data' / 'validation_log.json').read_text(encoding='utf-8'))
key = json.loads((OUT / 'East_Africa_Wind_Key_numbers.json').read_text(encoding='utf-8'))
gdal = subprocess.run([shutil.which('gdalwarp'), '--version'], capture_output=True, text=True).stdout.strip()
g, j, e = val['grid_against_native'], val['joins_between_units'], val['equator']['all_three']
ov = val['overlaps_between_country_files']
meta = {
    'built_on': '2026-11-12',
    'challenge': '#30DayMapChallenge 2026, Day 12: Power',
    'title': 'Wind power in East Africa',
    'version': 'v1',
    'what_it_is': 'a published wind-resource atlas (a model, stated as such on the map) over the land of ten countries, with Natural Earth shapes; no estimate of mine and no statistics on the image',
    'countries': 'Eritrea, Djibouti, Ethiopia, Somalia, South Sudan, Kenya, Uganda, Rwanda, Burundi, Tanzania (the Horn and the core of the East African Community; a choice, not a standard). Natural Earth has Somaliland as a unit of its own, so tables have eleven units',
    'sources': {
        'wind_power_density': {
            'publisher': 'Global Wind Atlas (DTU Wind and Energy Systems; version 4.0 was released on 18 June 2025 with funding from the World Bank\'s ESMAP), country files, mean power density at 100 m (W/m2)',
            'version_evidence': 'the files are served from a folder named country_tifs_v4 and are dated 12 and 13 June 2025 (see the saved server headers); the Atlas\'s own release notes would not load, so the version is inferred, not read from the Atlas',
            'files': {p: h for p, h in log['inputs_sha256'].items() if p.endswith('.tif')},
            'request': 'downloads/global_wind_atlas/<ISO3>/request.txt and headers.txt; the Somalia file is read from ../Wind_Power_Package/downloads/global_wind_atlas/',
            'licence': 'not read: the terms page would not load. Secondary catalogues list CC BY 4.0. Read the terms on globalwindatlas.info before republishing'},
        'natural_earth': {
            'publisher': 'Natural Earth 1:10m, from naciscdn.org on 2026-11-12: admin_0_countries 5.1.1, admin_0_boundary_lines_land 5.1.0, lakes 5.0.0, populated_places_simple 5.1.2',
            'files': {p: h for p, h in log['inputs_sha256'].items() if p.endswith('.zip')},
            'licence': 'public domain as its terms are generally known; not re-read in this session'}},
    'boundaries': {'rule': 'drawn as Natural Earth classes them: international solid; disputed and indefinite dashed; no country names on the image', 'classes_in_window': log['boundary_classes_in_window'],
                   'not_plain_international': log['boundaries_not_plain_international']},
    'results': {'region_land_km2': log['region_land_km2'], 'region_land_km2_without_wind_value': log['region_land_km2_without_wind_value'], 'region': log['region'], 'classes_w_m2': key['classes'], 'units': log['units'],
                'km_per_inch': key['km_per_inch']},
    'grid': log['grid'], 'projection': log['projection'],
    'validation': val,
    'method': 'see the docstrings of prepare_data.py and make_map.py: ten Atlas files joined on their common lattice and warped to a 500 m Lambert azimuthal equal-area grid (3 N, 37.5 E) by cell averaging; Natural Earth countries and lakes burned by cell centre; seven classes by np.digitize; wind kept only on the land of the eleven units',
    'checks': [
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256 compared); the tables are the same at both resolutions; the Facebook JPEG was made twice with identical bytes',
        f"grid against the native Atlas at {g['sample']:,} random land cells: median relative difference {g['relative_difference_median'] * 100:.1f}%, 90th percentile {g['relative_difference_p90'] * 100:.1f}%; {g['share_in_same_class_pct']}% in the same class; share at or above 300 W/m2 {g['share_at_or_above_300_pct_grid']}% by the grid and {g['share_at_or_above_300_pct_native']}% by the native cells",
        f"joins: neighbouring cells across two units differ by {j['relative_step_median_across'] * 100:.1f}% at the median ({j['pairs_across_two_units']:,} pairs), against {j['relative_step_median_inside'] * 100:.1f}% inside one unit, so no jump at any border",
        f"overlaps: {len(ov)} pairs of country files share native cells with a value; every one of them is identical in both files (largest difference {max(v['largest_difference_w_m2'] for v in ov.values())} W/m2)",
        f"Equator: over the land of Somalia, Kenya and Uganda the native row mean falls from {e['row_mean_north_of_step_w_m2']} to {e['row_mean_south_of_step_w_m2']} W/m2 ({e['step_pct']}%) between latitude {e['largest_row_to_row_step_between_lat'][0]} and {e['largest_row_to_row_step_between_lat'][1]} (median row step {e['median_row_to_row_step_w_m2']}); 0.05 degrees away the means are {e['row_mean_0.05_deg_north_w_m2']} north and {e['row_mean_0.05_deg_south_w_m2']} south; stated on the map and left as it is",
        'land areas of the eleven units from the grid were compared by eye with published country areas and are of the right size (for example Kenya 574,188 km2 and Tanzania 888,040 km2 without lakes)',
        'the PNG was opened and criticised: the palest class was too close to the water colour (made a little yellower) and the Aldabra atolls sat under the last legend row (legend moved up); full-resolution crops of the Horn, the lakes and the Equator were looked at; the Facebook JPEG was opened'],
    'interpretation_limits': [
        'a modelled long-term average, not measurements; not checked against measured wind',
        'power density is not what a wind farm would produce; it ignores grid, roads, ownership, security, cost and protected land',
        'the Atlas has an artefact at the Equator, visible as a thin line through Uganda, Kenya and Somalia',
        f"{log['region_land_km2_without_wind_value']:,} km2 of the mapped countries (0.10%) have no Atlas value and show as not mapped, mostly the strip Natural Earth gives to Kenya at the Ilemi Triangle and slivers along the South Sudan-Sudan line",
        'which countries count as East Africa is a choice; boundaries, the separate Somaliland unit and the disputed or indefinite classes are Natural Earth\'s, not mine',
        'half the mapped land is in the lowest class, so the map says little about differences below 100 W/m2',
        'small lakes and reservoirs narrower than a 500 m cell keep the wind colour'],
    'not_checked': [
        'the Atlas against measured wind',
        'the Atlas version against the Atlas\'s own release notes (inferred from the download path and file dates)',
        'the Atlas licence terms and the Natural Earth terms',
        'Natural Earth boundaries against any official source',
        'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'validate_wind.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('east_africa_wind_linkedin maps', 'east_africa_wind_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
