"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa (rayshader): the FILM. Step V5: check the finished MP4 with the ffmpeg that imageio-ffmpeg bundles.   ../../.venv/bin/python -I check_video.py

Codec, pixel format, size, frame rate, frame count and duration; eight key frames decoded from the MP4 against the frames that R drew (H.264 is lossy, so a small difference is expected); the change from one frame to the next
over the whole film (nothing may pop in or out: the largest change between two neighbouring frames must be small); the first two seconds and the last three do not move (holds); and the last frame of the film against the approved
still map: the same view, so the two pictures of the block, brought to the same size, must be close. Writes outputs/video_check.txt and stops if a check fails. Needs numpy, Pillow and imageio-ffmpeg."""
import json, re, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; OUT, VID, DATA = ROOT / 'outputs', ROOT / 'video', ROOT / 'data'; MP4 = OUT / 'Relief_Rayshader_Day27_NewTool_film_v1.mp4'; FF = imageio_ffmpeg.get_ffmpeg_exe()
info = subprocess.run([FF, '-hide_banner', '-i', str(MP4)], capture_output=True, text=True).stderr; stream = next(line.strip() for line in info.splitlines() if 'Video:' in line); has_audio = 'Audio:' in info
d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info); seconds = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3])
counted = subprocess.run([FF, '-hide_banner', '-i', str(MP4), '-map', '0:v:0', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr; frames = int(re.findall(r'frame=\s*(\d+)', counted)[-1])
Z = np.load(VID / 'check_frames.npz'); ids, drawn = Z['ids'], Z['frames'].astype(float); diffs = []
with tempfile.TemporaryDirectory() as td:
    for k, i in enumerate(ids):
        png = Path(td) / f'f{i}.png'; subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', f'select=eq(n\\,{int(i) - 1})', '-fps_mode', 'passthrough', '-frames:v', '1', str(png)], check=True)
        dec = np.asarray(Image.open(png).convert('RGB')).astype(float); assert dec.shape == drawn[k].shape == (1350, 1080, 3), dec.shape; diffs.append((int(i), float(np.abs(dec - drawn[k]).mean()), float(np.abs(dec - drawn[k]).max())))
    small = subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', 'scale=270:338,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
g = np.frombuffer(small, np.uint8).reshape(-1, 338, 270).astype(float); assert len(g) == frames, (len(g), frames)
step = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)); jump = int(step.argmax()); C = json.loads((VID / 'compose_log.json').read_text(encoding='utf-8'))
hold_a = float(step[:C['hold_first'] - 1].max()); hold_d = float(step[C['fade_from_frame'] + C['fade_frames']:].max())               # step[i] is the change from frame i+1 to i+2
# the last frame's picture of the block against the approved still map (the same view): both brought to 540 x 500 px, compared where both are fully opaque
last = np.asarray(Image.open(VID / 'frames' / 'f_0451.png').convert('RGBA').resize((540, 500), Image.LANCZOS)).astype(float); still = Image.open(DATA / 'scene_half.png').convert('RGBA')
P = json.loads((VID / 'frames_log.json').read_text(encoding='utf-8')); R = json.loads((DATA / 'render_log.json').read_text(encoding='utf-8'))
# the still's picture is 3600 x 3140 (aspect 1.1465), the film's 1080 x 1000 (1.08): the same height of view, so crop the still to the film's aspect, then scale by the two zooms
sw, sh = still.size; cw = round(sh * 1080 / 1000); crop = still.crop(((sw - cw) // 2, 0, (sw - cw) // 2 + cw, sh)); zf = R['camera']['zoom'] / P['end_pose']['zoom']                # the film's end view is this much closer (>1) or further (<1) than the still's
st = np.asarray(crop.resize((540, 500), Image.LANCZOS)).astype(float); both = (last[..., 3] > 250) & (st[..., 3] > 250); col_diff = float(np.abs(last[..., :3] - st[..., :3])[both].mean()); overlap = float(both.sum() / max((last[..., 3] > 250).sum(), 1))
checks = [('codec is H.264', 'h264' in stream), ('pixel format is yuv420p', 'yuv420p' in stream), ('size is 1080x1350', '1080x1350' in stream), ('30 frames per second', ' 30 fps' in stream), ('630 frames', frames == 630), ('duration 21.00 s', abs(seconds - 21.0) < 0.01), ('no sound track', not has_audio),
          ('eight decoded key frames close to the drawn frames (mean difference under 3 of 255)', max(m for _, m, _ in diffs) < 3), ('no jump between two neighbouring frames (mean change under 3 of 255 at 270 x 338 px)', float(step.max()) < 3),
          ('the first two seconds do not move (change under 0.2)', hold_a < 0.2), ('the last three seconds do not move (change under 0.2)', hold_d < 0.2),
          ('the last picture shows the view of the still map (zooms within 2 per cent; colours within 6 of 255 over at least 95 per cent of the block)', abs(zf - 1) < 0.02 and col_diff < 6 and overlap > 0.95)]
lines = [f'file: {MP4.name} ({MP4.stat().st_size} bytes)', f'ffmpeg: {imageio_ffmpeg.get_ffmpeg_version()}', f'stream: {stream}', f'frames counted: {frames}; duration {seconds:.2f} s; sound: {"yes" if has_audio else "none"}',
         'decoded vs drawn key frames (frame, mean abs difference, maximum): ' + '; '.join(f'{i}: {m:.2f} / {mx:.0f}' for i, m, mx in diffs),
         f'change between neighbouring frames (mean over 270 x 338 grey pixels): largest {step.max():.2f} between frames {jump + 1} and {jump + 2}; mean {step.mean():.2f}; in the first hold at most {hold_a:.3f}, in the last hold after the fade at most {hold_d:.3f}',
         f'last picture against the still map: zoom ratio {zf:.4f}; mean colour difference {col_diff:.2f} of 255 where both are opaque ({100 * overlap:.1f} per cent of the block)', ''] + [f'{"PASS" if ok else "FAIL"}  {n}' for n, ok in checks]
(OUT / 'video_check.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8'); print('\n'.join(lines)); assert all(ok for _, ok in checks)
