"""#30DayMapChallenge 2026 | all 30 days in one film.   ../.venv/bin/python -I make_film.py   (numpy, Pillow, imageio-ffmpeg; no network; one core)

Reads manifest.csv (day, theme, title, the Facebook image of the map chosen for that day, a note; a day whose file is missing is left out) and makes Map_Challenge_2026_30_Days.mp4: 1080 x 1350 px, 30 frames a second, H.264, no sound.
Intro card (2 s), one map a day for 1.5 s with a slow 3 % pull-back that ends on the whole map, and a cross-fade (a band under the map with the day, the theme, the title and a progress bar of 30 ticks), a contact sheet of all the maps filling in (3 s, held 1.5 s), an end card (2 s).
Then Map_Challenge_2026_30_Days.gif (400 px wide, 6 frames a second) and a contact sheet PNG of the decoded film. Writes film_log.json."""
import csv, hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib, imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; REPO = ROOT.parent; MODE = os.environ.get('FILM_MODE', 'full'); OUTD = ROOT if MODE == 'full' else ROOT / 'repo_version'; OUTD.mkdir(exist_ok=True); STEM = 'Map_Challenge_2026_30_Days' if MODE == 'full' else 'Map_Challenge_2026_Repo'; OUT = OUTD / f'{STEM}.mp4'; GIF = OUTD / f'{STEM}.gif'
FPS, W, H, IH, BH = 30, 1080, 1350, 1260, 90; BG, INK, TEAL, MUTED, LIGHT = (251, 248, 241), (24, 42, 54), (30, 120, 138), (106, 101, 86), (232, 228, 216)
FD = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'; font = lambda n, s: ImageFont.truetype(str(FD / n), s); B, R_ = 'DejaVuSans-Bold.ttf', 'DejaVuSans.ttf'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows = [r for r in csv.DictReader(open(ROOT / 'manifest.csv', newline='', encoding='utf-8'))]
if MODE == 'repo':                                                                          # the version for the public repository: no map that uses an imagery basemap (a substitute or a gap)
    for r in rows: r['file'] = r['repo_file']; r['title'] = r['repo_title'] or r['title']; r['note'] = r['repo_note'] or r['note']
ok_ = lambda r: bool(r['file']) and (REPO / r['file']).exists(); days = [r for r in rows if ok_(r)]; skipped = [int(r['day']) for r in rows if not ok_(r)]; ALL = len(days) == 30
assert days, 'no maps'; N = len(rows); DAY_FRAMES, BLEND = 45, 8
def centered(d, y, text, f, fill): w = d.textlength(text, font=f); d.text(((W - w) / 2, y), text, font=f, fill=fill)
def card(lines, bg=BG):
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    for y, text, f, fill in lines: assert d.textlength(text, font=f) <= 1000, text; centered(d, y, text, f, fill)
    return im
intro = card([(350, '#30DAYMAPCHALLENGE  2026', font(B, 34), TEAL), (440, '30 DAYS IN THE', font(B, 72), INK), (545, 'WORLD OF MAPS', font(B, 96), INK), (680, 'AND GEOSPATIAL DATA', font(B, 64), INK), (850, '30 maps, one a day' if ALL else f'{len(days)} of the 30 maps', font(R_, 38), MUTED), (910, 'drawn in Python, R and QGIS', font(R_, 30), MUTED)])
end = card([(520, 'Thank you for following', font(B, 56), INK), (620, '30 maps, 30 days' if ALL else f'{len(days)} of the 30 maps', font(R_, 36), MUTED), (690, '#30DayMapChallenge 2026', font(B, 30), TEAL), (800, 'Data and credits are on each map.', font(R_, 28), MUTED)])
def band(src, r):
    px = src.getpixel((6, src.height - 6)); lum = (0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]) / 255; fg = INK if lum > 0.5 else LIGHT; im = Image.new('RGB', (W, BH), px); d = ImageDraw.Draw(im); day = int(r['day'])
    d.text((30, 10), f"DAY {day}", font=font(B, 28), fill=TEAL if lum > 0.5 else (120, 200, 215)); d.text((30 + d.textlength(f'DAY {day}', font=font(B, 28)) + 16, 10), r['theme'].upper(), font=font(B, 28), fill=fg)
    t = r['title']; f = font(R_, 24); d.text((W - 30 - d.textlength(t, font=f), 13), t, font=f, fill=tuple(int(v * 0.65 + c * 0.35) for v, c in zip(fg, px)))
    for k in range(N): x = 30 + k * 34; col = (TEAL if lum > 0.5 else (120, 200, 215)) if k + 1 == day else fg if k + 1 < day else tuple(int(c * 0.75 + v * 0.25) for c, v in zip(px, fg)); d.rectangle([x, 62, x + 29, 68], fill=col)
    return im
srcs = [(r, Image.open(REPO / r['file']).convert('RGB')) for r in days]; bands = [band(s, r) for r, s in srcs]
def day_frame(i, t):
    r, s = srcs[i]; z = 1.03 - 0.03 * t / (DAY_FRAMES - 1); sw, sh = s.width / z, s.height / z; x0, y0 = (s.width - sw) / 2, (s.height - sh) / 2
    im = s.resize((W, IH), Image.BICUBIC, box=(x0, y0, x0 + sw, y0 + sh)); c = Image.new('RGB', (W, H)); c.paste(im, (0, 0)); c.paste(bands[i], (0, IH)); return c
TW = 160; TH = round(TW * 2048 / 1755); GAP = 12; X0 = (W - (6 * TW + 5 * GAP)) // 2; Y0 = 210; thumbs = {int(r['day']): s.resize((TW, TH), Image.LANCZOS) for r, s in srcs}
def sheet(n):                                                                                # n of the 30 slots are filled; a day without a map keeps an empty frame
    c = card([(70, '30 MAPS, 30 DAYS' if ALL else f'{len(days)} OF THE 30 MAPS', font(B, 54), INK), (150, '#30DayMapChallenge 2026', font(B, 30), TEAL)]); d = ImageDraw.Draw(c)
    for k in range(min(n, 30)):
        x, y = X0 + (k % 6) * (TW + GAP), Y0 + (k // 6) * (TH + GAP)
        if k + 1 in thumbs: c.paste(thumbs[k + 1], (x, y))
        else: d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(200, 194, 178), width=2); d.text((x + 14, y + 14), f'DAY {k + 1}', font=font(B, 20), fill=MUTED); d.text((x + 14, y + 44), 'not shown', font=font(R_, 18), fill=MUTED)
    return c
def frames():
    last = None
    def emit(im, prev=None, a=1.0): return np.asarray(im if prev is None or a >= 1 else Image.blend(prev, im, a), dtype=np.uint8).tobytes()
    for t in range(60): yield emit(Image.blend(Image.new('RGB', (W, H), BG), intro, min(1, t / 10)))
    last = intro
    for i in range(len(days)):
        for t in range(DAY_FRAMES): yield emit(cf := day_frame(i, t), last, (t + 1) / BLEND if t < BLEND else 1)
        last = cf
    for t in range(90 + 45):
        cf = sheet(min(30, t // 3 + 1) if t < 90 else 30); yield emit(cf, last, (t + 1) / BLEND if t < BLEND else 1)
    last = cf
    for t in range(60): yield emit(end, last, (t + 1) / BLEND if t < BLEND else 1)
g = imageio_ffmpeg.write_frames(str(OUT), (W, H), fps=FPS, codec='libx264', pix_fmt_in='rgb24', pix_fmt_out='yuv420p', macro_block_size=1, output_params=['-crf', '18', '-preset', 'medium', '-movflags', '+faststart', '-threads', '2'], quality=None); g.send(None); nf = 0
for b in frames(): g.send(b); nf += 1
g.close(); expected = 60 + DAY_FRAMES * len(days) + 135 + 60; assert nf == expected, (nf, expected); print('frames', nf, 'seconds', round(nf / FPS, 2), 'mp4 MB', round(OUT.stat().st_size / 1e6, 2))
ff = imageio_ffmpeg.get_ffmpeg_exe()
r = subprocess.run([ff, '-y', '-v', 'error', '-i', str(OUT), '-vf', 'fps=6,scale=400:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', str(GIF)], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-300:]
print('gif MB', round(GIF.stat().st_size / 1e6, 2))
log = {'frames': nf, 'fps': FPS, 'seconds': round(nf / FPS, 2), 'size_px': [W, H], 'days_in_film': [int(r['day']) for r in days], 'mode': MODE, 'days_left_out_because_the_file_is_missing_or_not_allowed': skipped, 'mp4': {'sha256': sha(OUT), 'bytes': OUT.stat().st_size}, 'gif': {'sha256': sha(GIF), 'bytes': GIF.stat().st_size}, 'manifest_sha256': sha(ROOT / 'manifest.csv'),
       'images': {r['day']: {'file': r['file'], 'sha256': sha(REPO / r['file']), 'note': r['note']} for r in days}, 'ffmpeg': subprocess.run([ff, '-version'], capture_output=True, text=True).stdout.splitlines()[0], 'pillow': Image.__version__}
(OUTD / 'film_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8'); print('wrote film_log.json')
