"""Write SOURCE_METADATA.json: sources, method, numbers, checks and SHA-256 checksums of everything in this package.

Run it last, after prepare_data.py, make_map.py (MAP_DPI=600 once and at 300 dpi last, so the key-numbers JSON records 300 dpi) and package_outputs.py.
It reads the numbers from the files those scripts wrote and stops if anything is missing or inconsistent.
"""
import csv, hashlib, json, platform
from importlib import metadata
from pathlib import Path

BUILT_ON = '2026-11-07'
ROOT = Path(__file__).resolve().parent
OUT, DATA, INP = ROOT / 'outputs', ROOT / 'data', ROOT / 'inputs'
LINKEDIN, FACEBOOK = ROOT.parent / 'day9_linkedin maps', ROOT.parent / 'day9_facebook maps'
STEM = 'Built_Land_Day09_UrbanRural_v1'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}
key = json.loads((OUT / 'Built_Land_Key_numbers.json').read_text())
log = json.loads((DATA / 'prepare_log.json').read_text())
assert key['dpi'] == 300 and key['centres'] == log['urban_centres']['kept_in_country'] == 39
for name, want in log['inputs_sha256'].items():
    assert sha(INP / name) == want, name
with open(OUT / 'Built_Land_Urban_Centres.csv', encoding='utf-8') as fh:
    ucs = list(csv.DictReader(fh))
assert len(ucs) == 39
layer_area, grid_area = sum(float(r['layer_area_km2']) for r in ucs), sum(float(r['grid_area_km2']) for r in ucs)
share_sum = sum(float(r['built_pct_of_all_built']) for r in ucs)
assert abs(share_sum - key['built_inside_centres_pct']) < 0.2, (share_sum, key['built_inside_centres_pct'])
posting = {}
for folder, names in ((LINKEDIN, (f'{STEM}.png', f'{STEM}_600dpi.png')), (FACEBOOK, (f'{STEM}_facebook.jpg',))):
    for n in names:
        assert sha(folder / n) == sha(OUT / n), n
        posting[f'{folder.name}/{n}'] = rec(folder / n)

meta = {
    'built_on': BUILT_ON,
    'challenge': '#30DayMapChallenge 2026, Day 9: Urban-rural',
    'title': 'The built land',
    'idea': "how much of the country's built-up area lies inside its 39 GHSL urban centres and how much lies everywhere else, and how far from a centre the rest is. 'Everywhere else' is not 'rural': it is whatever lies outside the 39 centres (smaller towns, villages, scattered buildings)",
    'why': "Days 3 to 8 were mostly building footprints and the user asked for other kinds of maps; this one uses a national 100 m raster and a layer of urban centres, no footprints. Chosen as the Day 9 plan from 2026-11-06 (urban-rural), changed from the earlier 'density ridge lines' idea.",
    'sources': {
        'built_up': {
            'product': 'GHS-BUILT-S R2023A, built-up surface, epoch 2025, 100 m, World Mollweide (ESRI:54009), UInt16, NoData 65535; values are m2 of built-up surface per 100 m cell (largest value 9,553, which fits one cell of 10,000 m2)',
            'file': 'inputs/ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif (a copy of Downloads/ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif, which is not changed); it holds only the national territory, the rest is NoData',
            'sha256': log['inputs_sha256']['ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif'],
            'publisher': 'European Commission, Joint Research Centre, Global Human Settlement Layer (GHSL)',
            'citation': 'Pesaresi, M. and Politis, P. (2023): GHS-BUILT-S R2023A, GHS built-up surface grid, derived from Sentinel2 composite and Landsat, multitemporal (1975-2030). European Commission, JRC. doi:10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA (citation found by web search on 2026-11-07; the product page was not opened)',
            'epoch_note': "the Earth Engine catalogue entry describes the series 1975 to 2030 as spatially-temporally interpolated or extrapolated, so the 2025 layer is modelled, not observed; the GHSL methods paper (Pesaresi et al. 2024, doi:10.1080/17538947.2024.2390454) was not opened",
            'licence': 'not confirmed: the GHSL pages found describe the data as free and open but none of them named a licence; check the JRC data catalogue before republishing',
        },
        'urban_centres': {
            'file': 'inputs/som_ghs_2025_urban_centres.(shp, shx, dbf, prj, cst) (a copy of Somalia_Business_Employment_Cluster/ghsl/..., which is not changed): 41 polygons, WGS 84; fields id_uc_g0, gc_ucn_mai (name), gc_cnt_gad (country), gc_uca_km2 (area), gc_pop_tot (population), gc_ucb_yob, gc_dev_wig',
            'sha256': {n: v for n, v in log['inputs_sha256'].items() if n.startswith('som_')},
            'definition': 'a GHSL urban centre is a cluster of contiguous dense cells (at least 1,500 inhabitants per km2 or at least 0.5 km2 built up) that together hold at least 50,000 people, with smoothed boundaries (GHS-UCDB R2024A documentation, as summarised by a web search on 2026-11-07)',
            'provenance': "the layer's source and download date are not recorded in the file or the folder; its field names resemble the GHS-UCDB R2024A (2025 epoch) but this was not checked against the original release",
            'kept': f"the {log['urban_centres']['kept_in_country']} centres whose country field is Somalia; dropped {log['urban_centres']['dropped']}",
            'licence': 'not confirmed (see above)',
        },
    },
    'method': {
        'grid': f"the raster's own 100 m grid ({log['grid']['cols']} x {log['grid']['rows']} cells, origin E {log['grid']['x0']:.0f} N {log['grid']['y_top']:.0f}, ESRI:54009); every cell is 1 ha, so sums of the values are areas in m2",
        'inside': 'a cell is inside an urban centre if its centre lies in the centre polygon (gdal_rasterize, default rule); the centres are not reshaped',
        'bands': "distance bands are buffers of the centre polygons (5, 20 and 50 km) made in an azimuthal equidistant projection centred on 46 E, 5 N (distance error under 0.4% within 1,000 km of the centre; World Mollweide is 10 to 20% off in distance here), moved to ESRI:54009 and burned onto the grid so that the nearer band overwrites the further one; a cell belongs to the band of its nearest centre by distance from the edge; distances are straight lines, not travel",
        'counting': 'built-up area and land area are the sums over valid cells (not NoData) of the values and of 1 ha per cell, per band and per centre; shares are of the national totals',
        'display': f"100 m cells are summed in blocks of {key['display_block_m']} m; land is tinted by the band of the block's central cell; a block is 'inside' if at least half of its built-up area is inside a centre; brightness is (built share of the block / reference) ** 0.5 with the reference 0.02 outside and 0.40 inside, so thin settlement shows and the glow is not linear; rings (radius = radius of a circle of the layer's area + 7 km) are drawn larger than the centres so that they can be seen",
        'labels': 'the eight centres with the most built-up area, names exactly as in the layer; placed at the first free spot (right, left, above, below)',
        'frame': {'crs': 'ESRI:54009', 'e_m': key['frame_e_m'], 'n_m': key['frame_n_m'], 'km_per_inch': key['km_per_inch'], 'page': '12 x 14 in (6:7): 3600 x 4200 px at 300 dpi, 7200 x 8400 px at 600 dpi; Day 3 v4 neutral template'},
    },
    'results': {k: key[k] for k in ('land_km2', 'built_km2', 'centres', 'built_inside_centres_pct', 'built_outside_centres_pct', 'land_inside_centres_pct', 'land_inside_centres_km2',
                                    'built_pct_by_band', 'land_pct_by_band', 'top8', 'top8_pct')},
    'checks': [
        'the raster is UInt16 with NoData 65535, 100 m cells and ESRI:54009, and no value exceeds 10,000 (asserted in prepare_data.py)',
        'every cell inside a centre has class 1; the per-centre sums add up to the inside total; the band shares add up to 100% (asserted)',
        f"the layer's centre areas add up to {layer_area:,.0f} km2 (integers, rounded per centre) and the 100 m grid gives {grid_area:,.1f} km2 for the same centres; {log['urban_centres']['cells_inside_no_data']:,} of the {log['urban_centres']['cells_inside']:,} cells inside the polygons fall on NoData (sea or outside the national territory) and are not counted",
        f"the per-centre shares in outputs/Built_Land_Urban_Centres.csv add up to {share_sum:.1f}%, equal to the headline {key['built_inside_centres_pct']:.1f}%",
        'two consecutive runs of MAP_DPI=600 and default make_map.py gave byte-identical PNGs, CSVs and JSON',
        'the 300 dpi and 600 dpi versions use the same 600 m display blocks, so they look alike (an earlier 600 dpi draft with 300 m blocks looked fainter and was replaced before anything was posted)',
    ],
    'interpretation_limits': [
        "'everywhere else' is not 'rural': it holds every town smaller than the 50,000-people threshold, villages, camps and scattered buildings; built-up area is not population",
        "the 2025 layer is modelled, and how well it picks out thin settlement (huts, tents, bare-earth buildings) in this country was not assessed here; the 0.01% built share over 50 km away is therefore uncertain",
        'built-up surface here means buildings, not roads or other paved ground',
        "the centre polygons are smoothed GHSL shapes, not municipal boundaries; a few are drawn partly over sea or NoData",
        'distances are straight lines from the edge of a centre, not travel time',
        'the national land area (640,819 km2) is the raster\'s valid area, not checked against an official figure',
        "'Luuq ???' appears in the layer's name field with damaged characters; it is kept as written in the CSV and never drawn on the map",
        'the layer includes populations (gc_pop_tot, GHSL estimates); they are only copied to the CSV and not used on the map',
    ],
    'not_checked': [
        'the built-up raster or the urban-centre boundaries against imagery, a second dataset or the ground',
        "the urban-centre layer's source release and its licence; the GHS-BUILT-S licence",
        'the GHSL documentation for the 2025 epoch (only a catalogue description was read)',
        'playback or display on LinkedIn and Facebook',
    ],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}',
                    'packages': {n: metadata.version(n) for n in ('matplotlib', 'numpy', 'pillow')}, 'font': 'DejaVu Sans',
                    'gdal': 'gdalinfo, ogr2ogr, gdal_rasterize and gdal_translate from GDAL 3.13.1, used by prepare_data.py only',
                    'requirements_file': 'requirements.txt (matplotlib, numpy; Pillow comes with matplotlib)'},
    'reproducibility': 'two consecutive runs of MAP_DPI=600 make_map.py and make_map.py gave byte-identical outputs (SHA-256 of all five files compared); prepare_data.py was run once and its outputs were not re-run for a byte comparison',
    'scripts': {p.name: sha(p) for p in sorted(ROOT.glob('*.py'))},
    'inputs': {p.name: rec(p) for p in sorted(INP.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'data_files': {p.name: rec(p) for p in sorted(DATA.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'outputs': {p.name: rec(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != '.DS_Store'},
    'posting_copies': posting,
}
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f"wrote SOURCE_METADATA.json: {len(meta['outputs'])} outputs, {len(meta['data_files'])} data files, {len(meta['inputs'])} inputs, {len(posting)} posting copies")
