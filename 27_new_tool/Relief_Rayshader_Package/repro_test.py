"""Day 27 (rayshader): the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (no network; about 15 minutes, most of it the second full render)
Runs prepare_terrain.R twice (the heights, strip.json and places.csv byte-identical), render_scene.R once more (scene.png, scene_half.png, both marker pictures and scene_points.csv byte-identical to the files already there),
and make_map.R twice at 300 dpi and twice at 600 dpi (PNG and the key numbers byte-identical). Writes data/repro_log.json."""
import hashlib, json, os, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent; DATA, OUT = ROOT / 'data', ROOT / 'outputs'; RS = str(ROOT.parent.parent / '.r-env' / 'bin' / 'Rscript')
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(n, env=None): r = subprocess.run([RS, '--vanilla', n], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-600:]
T = ('strip_heights.bin', 'strip.json', 'places.csv')
def prep(): run('prepare_terrain.R'); return {n: sha(DATA / n) for n in T}
a, b = prep(), prep(); assert a == b, [k for k in a if a[k] != b[k]]
res = {'prepare_terrain_twice': {'files_compared': len(T), 'identical': True, **a}}
Sc = ('scene.png', 'scene_half.png', 'markers_1.png', 'markers_2.png', 'scene_points.csv'); before = {n: sha(DATA / n) for n in Sc}; run('render_scene.R'); after = {n: sha(DATA / n) for n in Sc}
assert before == after, [k for k in before if before[k] != after[k]]; res['render_scene_again'] = {'files_compared': len(Sc), 'identical': True, **after}
for dpi in (300, 600):
    png = OUT / ('Relief_Rayshader_Day27_NewTool_v1.png' if dpi == 300 else 'Relief_Rayshader_Day27_NewTool_v1_600dpi.png'); hs = []
    for i in (1, 2): run('make_map.R', {'MAP_DPI': str(dpi)}); hs.append({'png': sha(png), 'key_numbers': sha(OUT / 'Relief_Rayshader_Key_numbers.json')})
    assert hs[0] == hs[1], (dpi, hs); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'identical': True}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
