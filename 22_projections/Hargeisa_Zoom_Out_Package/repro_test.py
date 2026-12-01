"""Day 22 (Projections), Zooming out from Hargeisa: the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (about 1.5 minutes, no network)
Runs prepare_video_data.py twice (the circle files must be identical) and make_video.py twice (the MP4, the key-frame sheet, the last frame, the camera table and the key numbers must be byte-identical). Writes data/repro_log.json."""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; OUT, DATA = ROOT / 'outputs', ROOT / 'data'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(name): r = subprocess.run([sys.executable, '-I', name], cwd=ROOT, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-500:]
def circ_digest():
    z = np.load(DATA / 'circles.npz'); h = hashlib.sha256()
    for k in sorted(z.files): h.update(np.ascontiguousarray(z[k]).tobytes())
    return {'circles.npz(content)': h.hexdigest(), 'circles.csv': sha(DATA / 'circles.csv'), 'video_data_log.json': sha(DATA / 'video_data_log.json')}
files = ['Hargeisa_Zoom_Out_Day22_Projections.mp4', 'Hargeisa_Zoom_Out_Day22_Projections_keyframes.png', 'Hargeisa_Zoom_Out_Day22_Projections_last_frame.png', 'Hargeisa_Zoom_Out_Camera.csv', 'Hargeisa_Zoom_Out_Key_numbers.json']
runs = []; vids = []
for i in (1, 2):
    run('prepare_video_data.py'); runs.append(circ_digest()); run('make_video.py'); vids.append({f: sha(OUT / f) for f in files})
assert runs[0] == runs[1], runs; assert vids[0] == vids[1], [f for f in files if vids[0][f] != vids[1][f]]
res = {'prepare_video_data_twice': {'files_compared': len(runs[0]), 'identical': True}, 'make_video_twice': {'files_compared': len(files), 'identical': True, 'mp4_sha256': vids[0][files[0]]}}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
