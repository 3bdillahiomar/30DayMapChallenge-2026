"""#30DayMapChallenge 2026 | Day 22: Projections | Zooming out from Hargeisa, version 2 with piano. Step 2: put the music under the film.   ../../.venv/bin/python -I add_music.py

Reads outputs/Hargeisa_Zoom_Out_Day22_Projections.mp4 (the silent film, version 1: left as it is) and outputs/Hargeisa_Zoom_Out_Piano_26s.wav (make_music.py).
Writes outputs/Hargeisa_Zoom_Out_Day22_Projections_piano.mp4: the video stream is COPIED (not encoded again: check_audio.py proves it is the same), the audio is AAC at 192 kb/s, 44.1 kHz, stereo, 26.0 s, with the moov atom first so that it starts playing at once.
"""
import subprocess
from pathlib import Path
import imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'
SRC, WAV, DST = OUT / 'Hargeisa_Zoom_Out_Day22_Projections.mp4', OUT / 'Hargeisa_Zoom_Out_Piano_26s.wav', OUT / 'Hargeisa_Zoom_Out_Day22_Projections_piano.mp4'
r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y', '-i', str(SRC), '-i', str(WAV), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-ac', '2',
                    '-t', '26.0', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-movflags', '+faststart', str(DST)], capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-500:]
print('wrote', DST.name, f'{DST.stat().st_size / 1e6:.2f} MB')
