"""Day 13 (Interactions), Where the Juba and Shabelle begin: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run after prepare_data.py, validate_rivers.py, make_map.py (300 and 600 dpi) and package_outputs.py:   python -I write_metadata.py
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
key = json.loads((OUT / 'Juba_Shabelle_Key_numbers.json').read_text(encoding='utf-8'))
gdal = subprocess.run([shutil.which('ogr2ogr'), '--version'], capture_output=True, text=True).stdout.strip()
sh = val['country_share_of_both_basins_pct']
meta = {
    'built_on': '2026-11-13',
    'challenge': '#30DayMapChallenge 2026, Day 13: Interactions',
    'title': 'Where the Juba and Shabelle begin',
    'version': 'v4 (v3 with one sentence removed from the credit on the image, at the user\'s request: it no longer explains the dashed lines; the picture is otherwise identical and the lines are still dashed where Natural Earth classes them so; drawn by make_map_v4.py). v3 = (the dark theme with Natural Earth coast and country boundary lines, drawn by make_map_v3.py; v2, by make_map_v2.py, is the same without coast and boundaries: near-black page, rivers only, title block at the bottom left; same reaches, country tags and numbers as v1, the cream version by make_map.py, whose files are kept)',
    'what_it_is': 'the drainage lines of two rivers from a published hydrography dataset, coloured by the country each reach lies in; no estimate of mine and no statistics on the image',
    'sources': {
        'rivers': {'publisher': 'HydroRIVERS v1.0 Africa (Lehner and Grill, 2013; HydroSHEDS), read from 10_prompting_only/Africa_Water_Package/downloads/hydrorivers_africa/', 'sha256': log['inputs_sha256']['HydroRIVERS_v10_af_shp.zip'],
                   'licence': 'the technical note inside the zip says the data are free for non-commercial and commercial use under the HydroSHEDS licence and asks for the Lehner and Grill (2013) citation; the licence text on hydrosheds.org was not opened'},
        'natural_earth': {'publisher': 'Natural Earth 1:10m countries 5.1.1, boundary lines 5.1.0, lakes 5.0.0, populated places 5.1.2, read from 12_power/East_Africa_Wind_Package/downloads/natural_earth/',
                          'files': {p: h for p, h in log['inputs_sha256'].items() if p.startswith('ne_')}, 'licence': 'public domain as its terms are generally known; not re-read'},
        'shabelle_note': 'English Wikipedia, "Shebelle River", read 2026-11-13: "During most years, the river dries up near the mouth of the Jubba River"; not in the river data'},
    'selection': log['key_reaches'], 'shared_lower_course': log['shared_lower_course'],
    'results': {'both': log['both'], 'juba': log['juba'], 'shabelle': log['shabelle'], 'juba_main_stem': log['juba_main_stem'], 'shabelle_main_stem': log['shabelle_main_stem'], 'km_per_inch': key['km_per_inch']},
    'boundaries': {'rule': 'v3 draws the Natural Earth coast and boundary lines in grey-blue under the rivers, international solid, disputed and indefinite dashed, fading out above the title block. v2 draws none. v1 drew them as Natural Earth classes them: international solid; disputed and indefinite dashed', 'not_plain_international': log['boundaries_not_plain_international']},
    'grid': log['grid'], 'projection': log['projection'], 'validation': val,
    'method': 'see the docstrings of prepare_data.py and make_map.py: reaches selected by walking the NEXT_DOWN links up from two key reaches; each reach tagged with the Natural Earth unit under its middle vertex (units burned on a 500 m Lambert azimuthal equal-area grid centred 42.5 E, 4.5 N); five line widths by upstream area',
    'checks': [
        'two consecutive runs of make_map.py gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256 compared, three files each time); the tables are the same at both resolutions; prepare_data.py run twice gave an identical rivers.npz; the Facebook JPEG was made twice with identical bytes',
        f"selection repeated with separate code: {val['selection']['juba_reaches']:,} Juba, {val['selection']['shabelle_reaches']:,} Shabelle and {val['selection']['shared_lower_reaches']} shared reaches, identical sets; {val['selection']['lagh_dera_reaches_left_out']:,} Lagh Dera reaches left out",
        f"catchment areas add up to the upstream area at the foot: Juba {val['areas_km2']['juba_sum_of_catchments']} against {val['areas_km2']['juba_upstream_at_foot']} km2; Shabelle {val['areas_km2']['shabelle_sum_of_catchments']} against {val['areas_km2']['shabelle_upstream_at_foot']} km2",
        f"country share of both basins by middle, first and last vertex: Ethiopia {sh['by_middle_vertex_as_used']['Ethiopia']}%, {sh['by_first_vertex']['Ethiopia']}%, {sh['by_last_vertex']['Ethiopia']}%",
        'v4: two consecutive runs of make_map_v4.py gave a byte-identical PNG at 300 dpi and again at 600 dpi; the credit block was looked at on the render',
        'v3: two consecutive runs of make_map_v3.py gave a byte-identical PNG at 300 dpi and again at 600 dpi; prepare_data.py run twice gave an identical lines_wide.npz, and rivers.npz kept the SHA-256 it had before the wide line work was added; the render and a full-size crop of the fade above the title block were looked at',
        'v2: two consecutive runs of make_map_v2.py gave a byte-identical PNG at 300 dpi and again at 600 dpi; the render was opened at full size (faint streams, the Dolo junction, the title block) and the bottom margin was widened so that Kismayo clears the title block; the Facebook JPEG was opened',
        'the PNG was opened and criticised: the last legend row ran into the scale-bar label (legend heading shortened, rows tightened); full-resolution crops of the lower rivers, the Dolo junction and the legend were looked at; the Facebook JPEG was opened'],
    'interpretation_limits': [
        'drainage paths traced from an elevation model: where water would run, not where it runs all year',
        'the Shabelle is drawn joining the Juba as in the data; in most years it dries up before that',
        'line width is upstream area, not the amount of water; the modelled discharge in the data is not drawn and was not checked',
        'a reach is counted for the country under its middle vertex; boundaries and units are Natural Earth\'s',
        '"begin" means where the feeding streams start, not how much of the water comes from each country'],
    'not_checked': [
        'the basin areas against a hydrological agency\'s figures (Wikipedia\'s Shabelle figure is the same HydroSHEDS number)',
        'which drainage lines actually carry water, and when',
        'the HydroSHEDS licence text and the Natural Earth terms',
        'Natural Earth boundaries against any official source',
        'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'validate_rivers.py', 'make_map.py', 'make_map_v2.py', 'make_map_v3.py', 'make_map_v4.py', 'package_outputs.py', 'write_metadata.py')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('juba_shabelle_linkedin maps', 'juba_shabelle_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
