"""#30DayMapChallenge 2026 | Day 22: Projections | Zooming out from Hargeisa (video): write SOURCE_METADATA.json (checksums of the inputs, scripts, data, outputs and posting copies, results, checks and limits).
Run last, after everything under "Reproduce" in README.md:   ../../.venv/bin/python -I write_metadata.py"""
import hashlib, json, platform, shutil, subprocess
from pathlib import Path
import matplotlib, numpy, PIL, imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; OUT, DATA, IN = ROOT / 'outputs', ROOT / 'data', ROOT / 'inputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); fil = lambda p: {'sha256': sha(p), 'bytes': Path(p).stat().st_size}; read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
V, K, R, L = read(DATA / 'video_validation_log.json'), read(OUT / 'Hargeisa_Zoom_Out_Key_numbers.json'), read(DATA / 'repro_log.json'), read(DATA / 'video_data_log.json'); assert V['passed'] and V['checks_done'] == 5
v = V['results']; PATH = '/opt/homebrew/bin:/usr/bin:/bin'; gdal = subprocess.run([shutil.which('gdaltransform', path=PATH), '--version'], capture_output=True, text=True).stdout.strip()
stem = 'Hargeisa_Zoom_Out_Day22_Projections'; mp4 = OUT / f'{stem}.mp4'
meta = {
    'built_on': '2026-11-22', 'challenge': '#30DayMapChallenge 2026, Day 22: Projections', 'title': 'Zooming out from Hargeisa (video)', 'version': 'v1 (a film of the Day 22 map, ../World_From_Hargeisa_Package/)',
    'request': 'the user pasted a LinkedIn link to another mapper\'s Day 22 post (an azimuthal equidistant map zooming out to the whole planet) and asked for such an mp4 for Hargeisa; the video itself could not be seen, only the post text; made in the series\' own look, nothing of the other post copied',
    'what_it_is': f"A {K['seconds']:.0f}-second film ({K['size_px'][0]} x {K['size_px'][1]} px, {K['fps']} fps, H.264, no sound) of the Day 22 azimuthal equidistant map centred on Hargeisa (9.560022 N, 44.065310 E, sphere of radius 6,371.007 km): the view starts 800 km wide and zooms out to the whole Earth (rim {K['rim_km']:,.0f} km); rings of true distance, 14 cities (my selection) with their shortest routes, the two poles, and seven circles of 500 km radius on the Earth that the projection stretches (the last, 17,500 km out, {max(c['stretch'] for c in K['circles'])} times).",
    'inputs': {n: {**fil(IN / n), 'origin': '../World_From_Hargeisa_Package/data/' + n} for n in ('land.npz', 'cities.csv', 'projection_log.json', 'validation_log.json')},
    'sources': {'natural_earth': 'Natural Earth 1:50m land and 1:10m populated places 5.1.2 (public domain; "Made with Natural Earth."), through the Day 22 package; nothing new was downloaded'},
    'results': {'frames': K['frames'], 'seconds': K['seconds'], 'zoom_seconds': K['zoom_seconds'], 'ring_spacings_km': K['ring_spacings_km'], 'circles': K['circles'], 'seconds_when_a_city_is_fully_visible': K['seconds_when_a_city_is_fully_visible'], 'captions': K['captions']},
    'validation': V, 'reproducibility': R, 'method': 'see the docstrings of prepare_video_data.py, validate_video_data.py, make_video.py, check_video.py and repro_test.py',
    'checks': [f"14 cities against PROJ aeqd (largest difference {v['1_cities_vs_proj']['largest_difference_m']} m); 7 x 361 circle points against PROJ ({v['2_circles_vs_proj']['largest_difference_m']} m)",
               f"circles are circles on the Earth: radius error {v['3_circles_on_the_earth']['largest_radius_error_m']} m, centre distance error {v['3_circles_on_the_earth']['largest_centre_distance_error_m']} m",
               f"measured stretch within {100 * v['4_stretch']['largest_relative_difference_to_c_over_sin_c']:.2f} per cent of c / sin(c) (largest {v['4_stretch']['largest_stretch']}); land inside the rim (farthest vertex {v['5_land']['farthest_vertex_km']} km)",
               'make_video.py checks every one of the 780 frames: labels inside the view, none touching, text inside the page margins', 'check_video.py: H.264 yuv420p 1080 x 1350 30 fps 780 frames 26.00 s; nine decoded key frames close to the drawn frames; no jump between neighbouring frames (limit 3 of 255 is mine)',
               'two runs of prepare_video_data.py and two runs of make_video.py gave identical files (the MP4 byte for byte)', 'check_post_numbers.py recomputes the numbers of the post', 'posting copies byte-identical to the MP4 (SHA-256)', 'frames pulled out of the finished MP4 and the key-frame sheet were looked at'],
    'interpretation_limits': ['only distances and directions from Hargeisa are true; shapes and sizes stretch towards the edge', 'distances are on a sphere of 6,371 km, rounded to 100 km; at most 0.4 per cent different on the WGS 84 ellipsoid', 'Natural Earth 1:50m is a generalised coast, visible at 800 km across',
                              'the 14 cities and the places of the seven circles are my choices', 'the film is silent and small text on a phone is untested in the LinkedIn and Facebook players'],
    'not_checked': ['how the film plays and reads on LinkedIn and Facebook', 'a check of the coast against another source (Day 22 checks stand)', 'whether a rotating globe or a morphing-projection film was meant'],
    'environment': {'python': platform.python_version(), 'platform': f'{platform.system()} {platform.machine()}', 'packages': {'matplotlib': matplotlib.__version__, 'numpy': numpy.__version__, 'pillow': PIL.__version__, 'imageio-ffmpeg': imageio_ffmpeg.__version__}, 'ffmpeg': imageio_ffmpeg.get_ffmpeg_version(), 'gdal': gdal},
    'scripts': {n: sha(ROOT / n) for n in ('prepare_video_data.py', 'validate_video_data.py', 'make_video.py', 'check_video.py', 'check_post_numbers.py', 'package_outputs.py', 'repro_test.py', 'make_music.py', 'add_music.py', 'check_audio.py', 'repro_test_music.py', 'write_metadata.py')},
    'data_files': {p.name: fil(p) for p in sorted(DATA.iterdir()) if p.is_file()}, 'post_text': {'Post_Day22_Zoom_Out_LinkedIn.txt': sha(ROOT / 'Post_Day22_Zoom_Out_LinkedIn.txt')},
    'outputs': {p.name: fil(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'posting_copies': {f'{d}/{p.name}': fil(p) for d in ('hargeisa_zoom_out_linkedin maps', 'hargeisa_zoom_out_facebook maps') for p in sorted((ROOT.parent / d).iterdir()) if p.is_file()},
}
PL, PC, RM = read(DATA / 'piano_log.json'), read(DATA / 'piano_check.json'), read(DATA / 'repro_music_log.json'); assert PC['passed'] and PC['checks_done'] == 6
piano = OUT / f'{stem}_piano.mp4'
meta['music'] = {'request': 'the user asked for "simple free music piano" and then "with nocopy rights"', 'what_it_is': 'an original solo-piano piece of 26.0 s (72 notes, C major, chords C Am F G C in bars of 4 s, 60 bpm) written and synthesised in make_music.py (additive synthesis); no sample, no recording, no melody of anyone else\'s: nothing to license or credit',
                 'files': {'video_with_music': piano.name, 'audio': 'Hargeisa_Zoom_Out_Piano_26s.wav', 'notes': 'data/piano_notes.csv'}, 'loudness_lufs': PL['integrated_loudness_lufs'], 'true_peak_dbtp': PC['results']['3_loudness']['true_peak_dbtp'], 'video_stream': 'copied from the silent film (same MD5 of the video packets)',
                 'validation': PC, 'reproducibility': RM, 'not_checked': ['how it sounds (the maker cannot hear it; the checks show notes, loudness and timing, not taste)', 'platform audio matching on LinkedIn and Facebook (not tried; not expected for an original piece)', 'playback with sound on LinkedIn and Facebook']}
for d in ('hargeisa_zoom_out_linkedin maps', 'hargeisa_zoom_out_facebook maps'):
    assert meta['posting_copies'][f'{d}/{mp4.name}']['sha256'] == meta['outputs'][mp4.name]['sha256'], d; assert meta['posting_copies'][f'{d}/{piano.name}']['sha256'] == meta['outputs'][piano.name]['sha256'], d
assert meta['posting_copies']['hargeisa_zoom_out_linkedin maps/Post_Day22_Zoom_Out_LinkedIn.txt']['sha256'] == meta['post_text']['Post_Day22_Zoom_Out_LinkedIn.txt'] and len(meta['posting_copies']) == 5
(ROOT / 'SOURCE_METADATA.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8'); print('wrote SOURCE_METADATA.json')
