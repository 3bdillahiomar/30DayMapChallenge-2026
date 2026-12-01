"""#30DayMapChallenge 2026 | Day 14: Borgesian map | Hargeisa down to one to one, as one continuous zoom (MP4). Version 4: version 3 with Esri World Imagery behind the close part of the zoom, as in still version 5.

The still (make_map_v5.py) shows one spot at seven scales. This is the same journey without the steps: the picture starts 88.9 km across (the still's 1:1,000,000 view) and closes in on the
same corner of the same building until it is 28.2 cm across (the still's 1:1 view), at a steady rate of about three seconds for every tenfold. Nothing new is drawn: the Google Open Buildings
outlines and, behind them, four lightened pictures that hand over to each other with short cross-fades: the Sentinel-2 image of 2 November 2026 averaged to 40 m (wider than 9.8 km), its own 10 m pixels
(down to 4.9 km), Esri World Imagery sampled at 3 m (down to 980 m) and at 60 cm, the finest the service has here (from 980 m to the end).
Buildings are drawn as outlines with nothing filled in, so the image shows through them; the line is hair-thin far away and thickens between 20 km and 200 m across. The building is outlined in red.
The band below the picture says how wide the picture is on the ground and carries a scale bar; no ratio is shown while moving, because a ratio means nothing on a screen.
At the end the Carroll sentence of the still fades in, with the one true statement about scale: printed 28 cm wide, the last frame is life size.

Reads data/: footprints_clean.npz, prepare_log_clean.json, prepare_log.json (for the first corner), sentinel.npz, sentinel_log.json, esri.npz, esri_log.json. No downloads. Needs numpy, matplotlib, Pillow and imageio-ffmpeg (which bundles the ffmpeg encoder).
Writes outputs/Hargeisa_One_To_One_Day14_Borgesian_zoom_v4.mp4 (1080 x 1350 px, 24 frames a second, H.264), ..._zoom_last_frame.png, ..._zoom_keyframes.png and ..._zoom_Key_numbers.json.
PREVIEW=1 draws only the key frames and writes no video.
"""
import json, os, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PathCollection
from matplotlib.path import Path as MPath
from matplotlib.patches import Rectangle
from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
STEM = 'Hargeisa_One_To_One_Day14_Borgesian_zoom_v4'
OUT_MP4, OUT_LAST, OUT_KEYS = OUTPUT / f'{STEM}.mp4', OUTPUT / f'{STEM}_last_frame.png', OUTPUT / f'{STEM}_keyframes.png'
PREVIEW = os.environ.get('PREVIEW') == '1'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', stone='#D5CCB9', terra='#C05436', terra_light='#EBBBA9')
INK = PAL['ink']
FPS = 24
HOLD_START, N_ZOOM, HOLD_END = 30, 432, 120                                                        # frames: 1.25 s still, 18 s of zoom, 5 s on the corner with the closing words
N_FRAMES = HOLD_START + N_ZOOM + HOLD_END
FADE = 24                                                                                           # frames over which the closing words appear
W_PX, H_PX, DPI = 1080, 1350, 150
PW, PH = W_PX / DPI, H_PX / DPI                                                                     # 7.2 x 9 in
TOP_B, BOT_B = 0.95, 1.25                                                                           # heights of the title band and the lower band, inches
MAP_H = PH - TOP_B - BOT_B
W0, W1 = 3.5 * 0.0254 * 1000000, 11.1 * 0.0254                                                     # metres across: the still's 1:1,000,000 view and its 1:1 view

z = np.load(DATA / 'footprints_clean.npz'); log = json.loads((DATA / 'prepare_log_clean.json').read_text(encoding='utf-8'))
first = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))['corner']['utm_e_n']
DX, DY = first[0] - log['corner']['utm_e_n'][0], first[1] - log['corner']['utm_e_n'][1]           # the image extents were stored from the first corner; this moves them to the new one
shift = lambda e: [float(e[0]) + DX, float(e[1]) + DX, float(e[2]) + DY, float(e[3]) + DY]
xy, off, bb, K = z['xy'], z['off'], z['bbox'], int(z['building'][0])
sz = np.load(DATA / 'sentinel.npz'); slog = json.loads((DATA / 'sentinel_log.json').read_text(encoding='utf-8'))
t0 = time.time()
PATHS = [MPath(xy[off[i]:off[i + 1]], closed=True) for i in range(len(off) - 1)]
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
SAT, TINT = 0.55, 0.62                                                                              # the same lightening as the still
def tone(a):
    a = a.astype(np.float32); g = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    a = g + (a - g) * SAT
    return np.clip(np.round(hexrgb(PAL['paper']) * 255 + (a - hexrgb(PAL['paper']) * 255) * TINT), 0, 255).astype(np.uint8)
IMG40, EXT40 = tone(sz['rgb40']), shift(sz['ext40'])
IMG10, EXT10 = tone(sz['rgb10']), shift(sz['ext10'])
assert EXT40[0] <= -W0 / 2 and EXT40[1] >= W0 / 2 and EXT40[2] <= -W0 / 2 * MAP_H / PW and EXT40[3] >= W0 / 2 * MAP_H / PW, 'the 40 m image does not cover the first frame'
SWITCH_A, SWITCH_B = 9800.0, 8000.0                                                                 # metres across: the 10 m image fades in between these widths
ez = np.load(DATA / 'esri.npz'); elog = json.loads((DATA / 'esri_log.json').read_text(encoding='utf-8'))
SAT_E, TINT_E = 0.85, 0.72                                                                          # as in still version 5
def tone_e(a):
    a = a.astype(np.float32); g = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    a = g + (a - g) * SAT_E
    return np.clip(np.round(hexrgb(PAL['paper']) * 255 + (a - hexrgb(PAL['paper']) * 255) * TINT_E), 0, 255).astype(np.uint8)
IMGE3, EXTE3 = tone_e(ez['rgb3']), [float(v) for v in ez['ext3']]
IMGE06, EXTE06 = tone_e(ez['rgb06']), [float(v) for v in ez['ext06']]
E3_A, E3_B, E06_A, E06_B = 4900.0, 4000.0, 980.0, 800.0                                             # metres across: the Esri 3 m picture fades in between the first two, the 60 cm one between the last two
assert EXTE3[1] >= E3_A / 2 and EXTE06[1] >= E06_A / 2
assert EXT10[0] <= -SWITCH_A / 2 and EXT10[1] >= SWITCH_A / 2

# ---------------------------------------------------------------- the width of the picture at every frame: steady in log, eased at both ends
v = np.minimum(1.0, np.minimum(np.arange(N_ZOOM) + 0.5, N_ZOOM - np.arange(N_ZOOM) - 0.5) / (0.08 * N_ZOOM))
e = np.concatenate([[0.0], np.cumsum(v) / v.sum()])[:N_ZOOM]
e = np.concatenate([e, [1.0]])[: N_ZOOM]; e[-1] = 1.0
logw = np.log10(W0) + (np.log10(W1) - np.log10(W0)) * e
width = np.concatenate([np.full(HOLD_START, W0), 10 ** logw, np.full(HOLD_END, W1)])
assert len(width) == N_FRAMES and width[0] == W0 and abs(width[-1] - W1) < 1e-12 and np.all(np.diff(width) <= 1e-9)
key_w = [W0, 8890.0, 889.0, 88.9, 8.89, 0.889, W1]
key_ids = sorted({int(np.argmin(np.abs(np.log10(width) - np.log10(w)))) for w in key_w} | {0, N_FRAMES - 1})

def fmt(w):
    """A ground length in plain units: 89 km, 8.9 km, 120 m, 1.2 m, 28 cm."""
    if w >= 9950: return f'{w / 1000:.0f} km'
    if w >= 1000: return f'{w / 1000:.1f} km'
    if w >= 9.95: return f'{w:.0f} m'
    if w >= 1: return f'{w:.1f} m'
    return f'{w * 100:.0f} cm'
def nice(w):
    """The longest of 1, 2, 5 x 10^k metres that is no more than 22% of the width."""
    k = np.floor(np.log10(0.22 * w)); m = 0.22 * w / 10 ** k
    return (5 if m >= 5 else 2 if m >= 2 else 1) * 10 ** k
def bar_label(L):
    return f'{L / 1000:g} km' if L >= 1000 else (f'{L:g} m' if L >= 1 else f'{L * 100:g} cm')

# ---------------------------------------------------------------- the figure, built once and changed for every frame
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, BOT_B / PH, 1, MAP_H / PH]); ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor(PAL['paper'])
for sp in ax.spines.values():
    sp.set_visible(False)
im40 = ax.imshow(IMG40, extent=(EXT40[0], EXT40[1], EXT40[2], EXT40[3]), origin='upper', interpolation='antialiased', zorder=1)
im10 = ax.imshow(IMG10, extent=(EXT10[0], EXT10[1], EXT10[2], EXT10[3]), origin='upper', interpolation='nearest', zorder=1.1)
ime3 = ax.imshow(IMGE3, extent=(EXTE3[0], EXTE3[1], EXTE3[2], EXTE3[3]), origin='upper', interpolation='antialiased', zorder=1.2)
ime06 = ax.imshow(IMGE06, extent=(EXTE06[0], EXTE06[1], EXTE06[2], EXTE06[3]), origin='upper', interpolation='antialiased', zorder=1.3)   # smooth near its own size, squares once a sample is over three pixels wide
others = PathCollection([], zorder=3); ax.add_collection(others)
target = PathCollection([PATHS[K]], zorder=4); ax.add_collection(target)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
pg.add_patch(Rectangle((0, PH - TOP_B), PW, TOP_B, fc=PAL['band'], ec='none', zorder=7)); pg.plot([0, PW], [PH - TOP_B] * 2, color=PAL['rule'], lw=1.0, zorder=8)
pg.add_patch(Rectangle((0, 0), PW, BOT_B, fc=PAL['band'], ec='none', zorder=7)); pg.plot([0, PW], [BOT_B] * 2, color=PAL['rule'], lw=1.0, zorder=8)
T(PW / 2, PH - 0.27, '#30DAYMAPCHALLENGE 2026  ·  DAY 14  ·  BORGESIAN MAP', ha='center', fontsize=7.4, fontweight='bold', color=PAL['teal'])
T(PW / 2, PH - 0.62, 'H A R G E I S A   D O W N   T O   O N E   T O   O N E', ha='center', fontsize=14.2, fontweight='bold')
t_width = T(0.42, BOT_B - 0.4, '', fontsize=19, fontweight='bold')
t_note = T(0.42, BOT_B - 0.76, '', fontsize=8.6, color=PAL['muted'])
t_bar = T(PW - 0.42, BOT_B - 0.28, '', ha='right', fontsize=8.6, color=PAL['muted'])
bar_line, = pg.plot([0, 0], [0, 0], color=INK, lw=2.0, solid_capstyle='butt', zorder=9)
bar_l, = pg.plot([0, 0], [0, 0], color=INK, lw=1.1, zorder=9); bar_r, = pg.plot([0, 0], [0, 0], color=INK, lw=1.1, zorder=9)
T(0.42, 0.27, 'Buildings: Google Open Buildings.  Background, lightened: Sentinel-2, 2 November 2026 (contains modified Copernicus Sentinel data 2026), then', fontsize=5.7, color=PAL['muted'])
T(0.42, 0.13, f"Esri World Imagery ({elog['credit_line_from_the_service']}).", fontsize=5.7, color=PAL['muted'])
QY = BOT_B + MAP_H - 0.75
quote = [T(0.42, QY, '“So we now use the country itself,', fontsize=12.5, fontstyle='italic', alpha=0), T(0.42, QY - 0.3, 'as its own map, and I assure you', fontsize=12.5, fontstyle='italic', alpha=0),
         T(0.42, QY - 0.6, 'it does nearly as well.”', fontsize=12.5, fontstyle='italic', alpha=0),
         T(0.42, QY - 1.0, 'Lewis Carroll, 1893. Borges retold the idea in', fontsize=7.6, alpha=0), T(0.42, QY - 1.19, 'On Exactitude in Science, 1946.', fontsize=7.6, alpha=0)]
ink, stone, terra, terra_l = hexrgb(PAL['ink']), hexrgb(PAL['stone']), hexrgb(PAL['terra']), hexrgb(PAL['terra_light'])
drawn_counts = {}

def draw_frame(i):
    w = float(width[i]); hw, hh = w / 2, w / 2 * MAP_H / PW
    ax.set_xlim(-hw, hw); ax.set_ylim(-hh, hh)
    a10 = float(np.clip((SWITCH_A - w) / (SWITCH_A - SWITCH_B), 0, 1))
    a3 = float(np.clip((E3_A - w) / (E3_A - E3_B), 0, 1)); a06 = float(np.clip((E06_A - w) / (E06_A - E06_B), 0, 1))
    im40.set_visible(a10 < 1); im10.set_visible(a10 > 0 and a3 < 1); im10.set_alpha(a10)
    ime3.set_visible(a3 > 0 and a06 < 1); ime3.set_alpha(a3); ime06.set_visible(a06 > 0); ime06.set_alpha(a06)
    far = float(np.clip((np.log10(w) - np.log10(200.0)) / (np.log10(20000.0) - np.log10(200.0)), 0, 1))  # 1 = far away (hair line), 0 = close (full line)
    hit = np.flatnonzero((bb[:, 0] < hw) & (bb[:, 2] > -hw) & (bb[:, 1] < hh) & (bb[:, 3] > -hh))
    drawn_counts[i] = int(len(hit))
    others.set_paths([PATHS[j] for j in hit if j != K])
    others.set_facecolor('none'); others.set_edgecolor(INK); others.set_linewidth(0.95 - 0.87 * far)       # outline only: 0.08 pt far away, 0.95 pt close
    target.set_facecolor('none'); target.set_edgecolor(PAL['terra']); target.set_linewidth(1.8 - 1.4 * far)
    t_width.set_text(f'{fmt(w)} across')
    L = nice(w); x1 = PW - 0.42; x0 = x1 - L / w * PW; yb = BOT_B - 0.52
    bar_line.set_data([x0, x1], [yb, yb]); bar_l.set_data([x0, x0], [yb - 0.06, yb + 0.06]); bar_r.set_data([x1, x1], [yb - 0.06, yb + 0.06]); t_bar.set_text(bar_label(L))
    since = i - (HOLD_START + N_ZOOM)                                                               # frames since the zoom stopped
    a = float(np.clip((since + 1) / FADE, 0, 1)) if since >= 0 else 0.0
    for q in quote:
        q.set_alpha(a)
    t_note.set_text('Printed 28 cm wide, this frame is life size: one to one.' if since >= 0 else 'one corner of one building in the middle of the city, outlined in red')
    t_note.set_alpha(a if since >= 0 else 1.0)
    fig.canvas.draw()
    fr = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    assert fr.shape == (H_PX, W_PX, 3), fr.shape
    return fr

writer = None
if not PREVIEW:
    import imageio_ffmpeg
    writer = imageio_ffmpeg.write_frames(str(OUT_MP4), (W_PX, H_PX), fps=FPS, codec='libx264', pix_fmt_in='rgb24', pix_fmt_out='yuv420p', quality=None, macro_block_size=1, ffmpeg_log_level='error',
                                         output_params=['-crf', '17', '-preset', 'medium', '-movflags', '+faststart'])
    writer.send(None)
key_imgs = {}
for i in range(N_FRAMES):
    if PREVIEW and i not in key_ids:
        continue
    fr = draw_frame(i)
    if i in key_ids:
        key_imgs[i] = fr
    if writer is not None:
        writer.send(fr.tobytes())
if writer is not None:
    writer.close()
print(f'{len(key_imgs) if PREVIEW else N_FRAMES} frames drawn in {time.time() - t0:.0f} s', flush=True)
ks = [k for k in key_ids if k in key_imgs]
sheet = np.concatenate([np.asarray(Image.fromarray(key_imgs[k]).resize((W_PX // 3, H_PX // 3), Image.LANCZOS)) for k in ks], axis=1)
Image.fromarray(sheet).save(OUT_KEYS)
Image.fromarray(key_imgs[N_FRAMES - 1]).save(OUT_LAST)
(OUTPUT / f'{STEM}_Key_numbers.json').write_text(json.dumps(dict(
    size_px=[W_PX, H_PX], fps=FPS, frames=N_FRAMES, seconds=round(N_FRAMES / FPS, 3), hold_start_frames=HOLD_START, zoom_frames=N_ZOOM, hold_end_frames=HOLD_END,
    metres_across_first_and_last=[W0, round(W1, 4)], tenfolds=round(float(np.log10(W0 / W1)), 3), seconds_per_tenfold=round(N_ZOOM / FPS / float(np.log10(W0 / W1)), 2),
    image_switch_metres_across={'sentinel_10_m': [SWITCH_A, SWITCH_B], 'esri_3_m': [E3_A, E3_B], 'esri_60_cm': [E06_A, E06_B]}, esri_source=elog['source_under_the_spot_60cm_metadata_layer'], key_frames={str(k): {'metres_across': round(float(width[k]), 4), 'outlines_in_view': drawn_counts[k]} for k in ks},
    sentinel_scenes=sorted(slog['scenes'])), indent=2) + '\n', encoding='utf-8')
if not PREVIEW:
    print('video:', OUT_MP4.name, f'{OUT_MP4.stat().st_size / 1e6:.1f} MB,', f'{N_FRAMES / FPS:.2f} s at {FPS} fps')
