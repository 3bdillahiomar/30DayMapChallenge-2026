"""Day 27 (rayshader), the FILM: the reproducibility test.   ../../.venv/bin/python -I repro_film.py   (no network, about 6 minutes)
1. render_frames.R makes six of the 451 pictures again in a temporary folder (1, 60, 181, the two ends of the swing, 451): each must be byte-identical to the picture already there, and the camera table must be identical too.
2. compose_frames.R draws all 630 frames again: every frame must be byte-identical to the one already there.
3. encode_video.py makes the MP4 again: it must be byte-identical. Writes video/repro_film_log.json."""
import csv, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent; VID, OUT = ROOT / 'video', ROOT / 'outputs'; RS = str(ROOT.parent.parent / '.r-env' / 'bin' / 'Rscript'); MP4 = OUT / 'Relief_Rayshader_Day27_NewTool_film_v1.mp4'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd, env=None): r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-600:]
path = list(csv.DictReader(open(VID / 'camera_path.csv', newline='', encoding='utf-8'))); th = [float(r['theta']) for r in path]; ks = sorted({1, 60, 181, th.index(max(th)) + 1, th.index(min(th)) + 1, len(path)})
res = {}
with tempfile.TemporaryDirectory() as td:
    pre = str(Path(td) / 'again'); run([RS, '--vanilla', 'render_frames.R'], {'VIDEO_ONLY': ','.join(map(str, ks)), 'VIDEO_PREFIX': pre})
    same = {k: sha(f'{pre}_f_{k:04d}.png') == sha(VID / 'frames' / f'f_{k:04d}.png') for k in ks}; assert all(same.values()), same; assert sha(f'{pre}_camera_path.csv') == sha(VID / 'camera_path.csv')
    res['pictures_made_again'] = {'pictures': ks, 'identical': True, 'camera_path_identical': True}
frames = sorted((VID / 'composed').glob('c_*.png')); before = [sha(f) for f in frames]; run([RS, '--vanilla', 'compose_frames.R']); after = [sha(f) for f in frames]; assert before == after and len(frames) == 630
res['frames_drawn_again'] = {'frames': len(frames), 'identical': True}
m0 = sha(MP4); k0 = sha(OUT / 'Relief_Rayshader_Day27_NewTool_film_v1_keyframes.png'); run([sys.executable, '-I', 'encode_video.py']); assert sha(MP4) == m0 and sha(OUT / 'Relief_Rayshader_Day27_NewTool_film_v1_keyframes.png') == k0
res['mp4_encoded_again'] = {'identical': True, 'mp4_sha256': m0}
(VID / 'repro_film_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
