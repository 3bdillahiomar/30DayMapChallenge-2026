"""Day 11 (Senses: Sound), Road and rail noise in London: write SOURCE_METADATA.json (checksums of inputs, scripts, outputs and posting copies, results, checks and limits).

Run after make_map.py (300 and 600 dpi) and package_outputs.py:   python -I write_metadata.py
"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
key = json.loads((OUT / 'London_Noise_Key_numbers.json').read_text(encoding='utf-8'))
gdal = subprocess.run([shutil.which('gdal_rasterize'), '--version'], capture_output=True, text=True).stdout.strip()
DL = 'downloads/gla_noise'
meta = {
    'built_on': '2026-11-11',
    'challenge': '#30DayMapChallenge 2026, Day 11: Senses: Sound',
    'title': 'Road and rail noise in London (v1 and v2 were titled "The hum of London")',
    'version': 'v3 (the picture is the same as v2 except the title: "hum" was a vague metaphor, so it now says what is mapped; v2 =  same data, bands and shares as v1; v2 removes the headline number, replaces the five note paragraphs by a short source list, drops the unverified WHO figure from the image and makes the map about 6% larger; v1 files kept in outputs/)',
    'v2_built_on': '2026-11-12',
    'sources': {
        'road_noise': {
            'publisher': 'Greater London Authority, London Datastore, "Noise Pollution in London", Road_Lden_London',
            'file': f'{DL}/Road_Lden_London/Road_Lden_London.zip (13,022,338 bytes)', 'sha256': log['inputs_sha256']['Road_Lden_London'], 'request': f'{DL}/request.txt',
            'content': '218,164 polygons in EPSG:27700, one field NoiseClass with five bands of Lden: 55.0-59.9, 60.0-64.9, 65.0-69.9, 70.0-74.9, >=75.0',
            'licence': 'the catalogue record shows "Not set" / no licence; the data appear to come from Defra\'s strategic noise mapping (Defra terms not read in this session). Reuse is not confirmed'},
        'rail_noise': {
            'publisher': 'Greater London Authority, London Datastore, "Noise Pollution in London", Rail_Lden_London',
            'file': f'{DL}/Rail_Lden_London/Rail_Lden_London.zip (3,841,311 bytes)', 'sha256': log['inputs_sha256']['Rail_Lden_London'], 'request': f'{DL}/request.txt',
            'content': '68,871 polygons in EPSG:27700, same field and bands as the road file', 'licence': 'as for the road file'},
        'outline': {
            'publisher': 'Greater London Authority boundary, the copy used for the Day 7 London maps (07_10_minute_map/London_Thames_Package/inputs/London_GLA_Boundary.shp)',
            'sha256': log['outline_sha256'], 'content': 'one polygon in EPSG:27700; extent E 503,568.2-561,957.5, N 155,850.8-200,933.9; HECTARES field 159,469.7 (1,594.7 km2, which includes the Thames)',
            'licence': 'made from Ordnance Survey Boundary-Line (October 2019), contains OS data (c) Crown copyright and database right; the file itself does not state a licence'},
        'not_used': 'the other four files in downloads/gla_noise (LAeq,16h and Lnight for road and rail) are downloaded but not drawn'},
    'dates_and_vintage': 'the files carry an internal metadata date of 29 March 2018 and are listed on the catalogue with an upload date of 21 October 2025; they appear to be the London cut of Defra\'s 2017 strategic noise map (not confirmed against Defra\'s own files)',
    'results': {k: key[k] for k in ('london_area_km2', 'share_of_london_pct_55_plus', 'share_of_london_pct_65_plus', 'area_km2_by_band', 'bands', 'km_per_inch')},
    'grid': log['grid'],
    'cells_with_noise_outside_the_outline': log['cells_with_noise_outside_london'],
    'method': 'see the docstrings of prepare_data.py and make_map.py: each source rasterised by gdal_rasterize on a 10 m lattice (EPSG:27700), the louder band of road and rail kept per cell, cells counted as London when their centre is inside the outline',
    'checks': [
        'two consecutive runs gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi (SHA-256 compared); the CSV and JSON are the same at both resolutions; the Facebook JPEG was made twice with identical bytes',
        'the PNG was opened and criticised three times: the first render was upside down (the raster\'s first row is the northern edge; caught because the outline and the filled area did not match); after the fix the raster mask and the outline polygon agree at 99.97% on 400,000 random points; the headline number overlapped the map in the south-west and was moved to the empty north-east corner; the bottom note touched the legend and the band was made taller',
        'a full-resolution crop of central London shows thin streets and the Thames bends intact',
        'London area from the grid (1,594.7 km2) equals the outline\'s own HECTARES field (159,469.7 ha)',
        'bands, shares and areas in the legend are the same numbers as London_Noise_Classes.csv',
        'v2: two consecutive runs of make_map.py gave byte-identical PNG at 300 dpi and at 600 dpi; the class table is byte-identical to v1 (same SHA-256); the key-numbers JSON differs from v1 only in km_per_inch (5.09 instead of 5.39, because the map is larger; rebuilt v1 JSON with the old value reproduces the recorded v1 SHA-256); the render was checked for overlap and for the source lines clearing the bottom edge'],
    'interpretation_limits': [
        'modelled annual averages (Lden, 24 hours with evening +5 dB and night +10 dB), not measurements',
        'road and rail traffic only; aircraft (Heathrow is in the west of the map), nightlife, building work and neighbours are not included',
        'bands start at 55 dB, so white means below 55 dB or not mapped, not quiet; the WHO 2018 guideline for road traffic noise is 53 dB Lden (taken from search summaries, the WHO report was not opened; v1 printed this on the image, v2 does not)',
        'percentages are shares of the outline\'s area, which includes the Thames and other water, not of land only',
        'about 1.66 km2 (0.10%) of the outline lies beyond the extent of the noise files (east of E 560,822 or south of N 156,481) and shows as white',
        'where road and rail overlap, the louder band is drawn; the two are not added together',
        'the files date from 2018, so later roads and traffic changes are not in them'],
    'not_checked': [
        'the polygons against Defra\'s own files, and the "2017 Round 3" origin',
        'how many small streets the model covers',
        'the licence terms of the noise files and of the outline',
        'the WHO 2018 guideline value against the WHO report',
        'display on LinkedIn and Facebook'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__}, 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_data.py', 'make_map.py', 'package_outputs.py', 'write_metadata.py')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('london_noise_linkedin maps', 'london_noise_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote SOURCE_METADATA.json')
