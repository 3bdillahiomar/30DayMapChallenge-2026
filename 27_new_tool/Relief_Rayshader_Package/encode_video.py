"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa (rayshader): the FILM. Step V4: the frames into an MP4.   ../../.venv/bin/python -I encode_video.py   (no network)

Reads video/composed/c_0001.png ... c_0630.png (compose_frames.R) and writes outputs/Relief_Rayshader_Day27_NewTool_film_v1.mp4: H.264 (libx264, crf 17, preset medium), yuv420p, 1080 x 1350 px, 30 frames a second, 21 seconds, no sound,
with the ffmpeg that imageio-ffmpeg bundles (the settings of the Day 22 film). Also writes outputs/..._film_v1_keyframes.png (six frames side by side) and video/check_frames.npz (those six frames as drawn, for check_video.py)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; VID, OUT = ROOT / 'video', ROOT / 'outputs'; C = json.loads((VID / 'compose_log.json').read_text(encoding='utf-8')); CC = json.loads((VID / 'camera_check.json').read_text(encoding='utf-8')); assert CC['passed'] and CC['checks_done'] == 4
N, FPS, (W, H) = C['frames'], C['fps'], C['size_px']; assert (N, FPS, W, H) == (630, 30, 1080, 1350)
MP4 = OUT / 'Relief_Rayshader_Day27_NewTool_film_v1.mp4'; KEYS = [1, 60, 150, 240, 330, 420, 510, 630]
frame = lambda i: np.asarray(Image.open(VID / 'composed' / f'c_{i:04d}.png').convert('RGB'))
writer = imageio_ffmpeg.write_frames(str(MP4), (W, H), fps=FPS, codec='libx264', pix_fmt_in='rgb24', pix_fmt_out='yuv420p', quality=None, macro_block_size=1, ffmpeg_log_level='error', output_params=['-crf', '17', '-preset', 'medium', '-movflags', '+faststart'])
writer.send(None); kept = {}
for i in range(1, N + 1):
    a = frame(i); assert a.shape == (H, W, 3), (i, a.shape); writer.send(np.ascontiguousarray(a).tobytes())
    if i in KEYS: kept[i] = a
writer.close()
np.savez_compressed(VID / 'check_frames.npz', ids=np.array(KEYS), frames=np.stack([kept[i] for i in KEYS]))
six = [kept[i] for i in (1, 150, 240, 330, 420, 630)]; sheet = Image.new('RGB', (W * 6 // 3 + 5 * 12, H // 3), '#FFFFFF')
for j, a in enumerate(six): sheet.paste(Image.fromarray(a).resize((W // 3, H // 3), Image.LANCZOS), (j * (W // 3 + 12), 0))
sheet.save(OUT / 'Relief_Rayshader_Day27_NewTool_film_v1_keyframes.png')
print(f'wrote {MP4.name}: {MP4.stat().st_size / 1e6:.2f} MB, {N} frames, {N / FPS:.1f} s; ffmpeg {imageio_ffmpeg.get_ffmpeg_version()}')
