"""Day 22 (Projections), Zooming out from Hargeisa, version 2 with piano: the reproducibility test of the music.   ../../.venv/bin/python -I repro_test_music.py   (a few seconds)
Runs make_music.py twice (the WAV and piano_notes.csv must be byte-identical) and add_music.py twice (the MP4 must be byte-identical). Writes data/repro_music_log.json."""
import hashlib, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent; OUT, DATA = ROOT / 'outputs', ROOT / 'data'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(n): r = subprocess.run([sys.executable, '-I', n], cwd=ROOT, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-400:]
files = [OUT / 'Hargeisa_Zoom_Out_Piano_26s.wav', DATA / 'piano_notes.csv', OUT / 'Hargeisa_Zoom_Out_Day22_Projections_piano.mp4']; runs = []
for i in (1, 2): run('make_music.py'); run('add_music.py'); runs.append({f.name: sha(f) for f in files})
assert runs[0] == runs[1], [k for k in runs[0] if runs[0][k] != runs[1][k]]
res = {'make_music_and_add_music_twice': {'files_compared': len(files), 'identical': True, 'sha256': runs[0]}}
(DATA / 'repro_music_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
