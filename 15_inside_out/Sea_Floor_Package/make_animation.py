"""#30DayMapChallenge 2026 | Day 15: Inside out | The sea floor off the Horn of Africa, as a short film (MP4) that ends on the Gulf of Aden. Version 1.

The still (make_map.py) set in motion, in four parts:
  1. an ordinary map for one second: the land shaded, the sea empty;
  2. inside out: the land empties while the whole sea takes the palest colour; then everything deeper than 200 m turns a shade darker, then everything deeper than 1,000 m, and so on
     down to 5,000 m. The Natural Earth layers are nested in just this way, so every moment of the filling is a true picture of them. The depth reached is written on the empty land;
  3. the picture moves in on the Gulf of Aden, from 2,560 km across to 1,050 km, towards a fixed point so that nothing slides sideways;
  4. in the close-up the same seven bands are redrawn from a finer model, ETOPO 2022 (NOAA), which fades in over the Natural Earth bands. A note on the empty land says so.
Nothing here is an estimate of mine: both sets of bands are published data. The land stays the land of the still from start to finish (see prepare_zoom.py), and the shading of the
land in part 1 is one flat tone that shows no data.

Reads data/: grid.npz, prepare_log.json (prepare_data.py), zoom.npz, zoom_log.json (prepare_zoom.py). No downloads. Needs numpy, matplotlib, Pillow and imageio-ffmpeg (which bundles the ffmpeg encoder).
Writes outputs/Sea_Floor_Day15_InsideOut_zoom_v1.mp4 (1080 x 1350 px, 24 frames a second, H.264), ..._zoom_v1_last_frame.png, ..._zoom_v1_keyframes.png and ..._zoom_v1_Key_numbers.json.
PREVIEW=1 draws only the key frames and writes no video.
"""
import json, os, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe
from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
STEM = 'Sea_Floor_Day15_InsideOut_zoom_v1'
OUT_MP4, OUT_LAST, OUT_KEYS = OUTPUT / f'{STEM}.mp4', OUTPUT / f'{STEM}_last_frame.png', OUTPUT / f'{STEM}_keyframes.png'
PREVIEW = os.environ.get('PREVIEW') == '1'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', stone='#D5CCB9')
INK = PAL['ink']
RAMP = ['#D5E8E4', '#B2D5D3', '#88BDC1', '#5D9FAC', '#3D7D92', '#275C77', '#163B55']                # shore to deep, as on the still
LABELS = ['0 to 200', '200 to 1,000', '1,000 to 2,000', '2,000 to 3,000', '3,000 to 4,000', '4,000 to 5,000', '5,000 and deeper']
DEEPER = ['200 m', '1,000 m', '2,000 m', '3,000 m', '4,000 m', '5,000 m']                             # the words on the land while the sea fills: DEEPER THAN ...
TICKS = ['0', '200', '1,000', '2,000', '3,000', '4,000', '5,000']
FPS = 24
A_HOLD, FLIP, BAND, C_HOLD, NAME_FADE, N_ZOOM, N_FINE, END_HOLD = 24, 18, 13, 30, 12, 108, 30, 84      # frames: see the timeline below
T_FLIP = A_HOLD + FLIP                                                                              # the land is empty and the whole sea has the palest colour; the deeper layers start
T_ALL = T_FLIP + 6 * BAND                                                                           # all seven bands are in; the sea names appear
T_ZOOM = T_ALL + C_HOLD                                                                             # the picture starts to move in
T_ARRIVE = T_ZOOM + N_ZOOM                                                                          # it has arrived; the finer bands start to fade in
T_FINE = T_ARRIVE + N_FINE                                                                          # the finer bands are fully in
N_FRAMES = T_FINE + END_HOLD
W_PX, H_PX, DPI = 1080, 1350, 150
TOP_PX, MAP_PX, BOT_PX = 144, 1014, 192
assert TOP_PX + MAP_PX + BOT_PX == H_PX
PW, PH = W_PX / DPI, H_PX / DPI                                                                     # 7.2 x 9 in
TOP_B, MAP_H, BOT_B = TOP_PX / DPI, MAP_PX / DPI, BOT_PX / DPI
K = MAP_PX / W_PX                                                                                   # height of the map window over its width

z = np.load(DATA / 'grid.npz'); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
zz = np.load(DATA / 'zoom.npz'); zlog = json.loads((DATA / 'zoom_log.json').read_text(encoding='utf-8'))
dc = z['depth_class']; fine = zz['fine_class']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = dc.shape
BX0, BX1, BY0, BY1 = (float(v) for v in zz['extent']); VCX, VCY, W1, H1 = (float(v) for v in zz['view'])
c0, c1, r0, r1 = (int(v) for v in zz['box'])
assert list(log['classes']) == LABELS and fine.shape == (r1 - r0, c1 - c0) and np.array_equal(fine == 0, dc[r0:r1, c0:c1] == 0), 'the finer bands must have the land of the still'
W0 = X1 - X0
assert W0 * K <= Y1 - Y0 and abs(H1 - W1 * K) < 1.0 and (X0 + X1) == 0 and (Y0 + Y1) == 0
assert BX0 <= VCX - W1 / 2 and VCX + W1 / 2 <= BX1 and BY0 <= VCY - H1 / 2 and VCY + H1 / 2 <= BY1, 'the finer bands do not cover the close-up'
t0 = time.time()


def clip01(u):
    return float(min(1.0, max(0.0, u)))


def ease(u):
    u = clip01(u); return u * u * (3 - 2 * u)


def view_at(i):
    """Centre and width of the picture at frame i. The width changes smoothly in proportion (log), and the centre moves with the width, so the picture closes in on one fixed point."""
    u = clip01((i - T_ZOOM) / N_ZOOM); s = u * u * u * (u * (6 * u - 15) + 10)
    w = W1 if u >= 1 else float(np.exp(np.log(W0) + (np.log(W1) - np.log(W0)) * s))
    f = (w - W1) / (W0 - W1)
    return VCX * (1 - f), VCY * (1 - f), w, s


def state_at(i):
    """How far the filling has got at frame i: the land's shading (1 to 0) and the level (0 = empty sea, 1 = the whole sea in the palest colour, 2 = deeper than 200 m a shade darker ... 7 = all in)."""
    flip = ease((i - A_HOLD + 1) / FLIP)
    if i < T_FLIP:
        return round(1.0 - flip, 4), round(flip, 4)
    k = min(6, (i - T_FLIP) // BAND)
    return 0.0, round(min(7.0, 1 + k + (ease(((i - T_FLIP) % BAND + 1) / BAND) if k < 6 else 0.0)), 4)


def nice_km(w_km):
    """The longest of 1, 2, 5 x 10^k km that is no more than 22% of the width."""
    k = np.floor(np.log10(0.22 * w_km)); m = 0.22 * w_km / 10 ** k
    return float((5 if m >= 5 else 2 if m >= 2 else 1) * 10 ** k)


rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
RAMP_RGB = np.array([rgb(c) for c in RAMP], float)
def ne_image(a_land, level):
    """Every sea cell in the colour of its own band or, while the filling has not reached its band yet, in the colour of the level reached so far."""
    lut = np.zeros((8, 4), np.uint8)
    lut[0] = rgb(PAL['stone'] if a_land > 0 else PAL['bg']) + [int(round(255 * a_land))]
    for c in range(1, 8):
        x = min(float(c), level)
        if x <= 1:
            lut[c] = [int(v) for v in RAMP_RGB[0]] + [int(round(255 * x))]
        else:
            lo = int(np.floor(x)); f = x - lo
            lut[c] = [int(round(v)) for v in RAMP_RGB[lo - 1] * (1 - f) + RAMP_RGB[min(lo, 6)] * f] + [255]
    return lut[dc]
lut_f = np.zeros((8, 4), np.uint8); lut_f[0] = rgb(PAL['bg']) + [0]
for k in range(7):
    lut_f[k + 1] = rgb(RAMP[k]) + [255]

# ---------------------------------------------------------------- the figure, built once and changed for every frame
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([0, BOT_B / PH, 1, MAP_H / PH]); ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor(PAL['bg'])
for sp in ax.spines.values():
    sp.set_visible(False)
im_ne = ax.imshow(ne_image(1.0, 0.0), extent=(X0, X1, Y0, Y1), origin='upper', interpolation='antialiased', zorder=2)
im_fine = ax.imshow(lut_f[fine], extent=(BX0, BX1, BY0, BY1), origin='upper', interpolation='antialiased', zorder=2.5, visible=False)
cxy, coff = z['coast_xy'], z['coast_off']
coast = LineCollection([cxy[coff[i]:coff[i + 1]] for i in range(len(coff) - 1)], colors=INK, linewidths=0.4, capstyle='round', joinstyle='round', zorder=4); ax.add_collection(coast)
spaced = lambda s: ' '.join(list(s.replace(' ', '  ')))
NAME_STYLE = {'Gulf of Aden': ('Gulf of Aden', 8.0, 15.0), 'Arabian Sea': (spaced('Arabian Sea'), 8.5, 12.0), 'INDIAN OCEAN': (spaced('INDIAN OCEAN'), 11.5, 16.0)}   # text, size in the wide view, size in the close-up
names = []
for name, (xm, ym) in zip((str(n) for n in z['name_text']), z['name_xy']):
    txt, s0, s1 = NAME_STYLE[name]
    names.append((ax.text(float(xm), float(ym), txt, ha='center', va='center', fontsize=s0, fontstyle='italic', color=PAL['paper'], zorder=6, clip_on=True, visible=False), s0, s1))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
pg.add_patch(Rectangle((0, PH - TOP_B), PW, TOP_B, fc=PAL['band'], ec='none', zorder=7)); pg.plot([0, PW], [PH - TOP_B] * 2, color=PAL['rule'], lw=1.0, zorder=8)
pg.add_patch(Rectangle((0, 0), PW, BOT_B, fc=PAL['band'], ec='none', zorder=7)); pg.plot([0, PW], [BOT_B] * 2, color=PAL['rule'], lw=1.0, zorder=8)
T(PW / 2, PH - 0.29, '#30DAYMAPCHALLENGE 2026  ·  DAY 15  ·  INSIDE OUT', ha='center', fontsize=7.4, fontweight='bold', color=PAL['teal'])
T(PW / 2, PH - 0.64, 'T H E   S E A   F L O O R   O F F   T H E   H O R N   O F   A F R I C A', ha='center', fontsize=12, fontweight='bold')
# the lower band: the seven bands as one strip, a scale bar, two source lines
LX, BW, SY, SH = 0.42, 0.6, 0.80, 0.17
T(LX, 1.09, 'DEPTH OF THE SEA FLOOR, METRES', fontsize=6.6, fontweight='bold', color=PAL['teal'])
boxes = []
for k in range(7):
    b = Rectangle((LX + k * BW, SY), BW, SH, fc=RAMP[k], ec='none', zorder=9, alpha=0.0); pg.add_patch(b); boxes.append(b)
    pg.add_patch(Rectangle((LX + k * BW, SY), BW, SH, fc='none', ec=PAL['rule'], lw=0.7, zorder=9.5))
    T(LX + k * BW, SY - 0.12, TICKS[k], ha='center', fontsize=6.2, color=PAL['muted'])
t_bar = T(PW - 0.42, 1.06, '', ha='right', fontsize=7.4, color=PAL['muted'])
bar_line, = pg.plot([0, 0], [0, 0], color=INK, lw=2.0, solid_capstyle='butt', zorder=9)
bar_l, = pg.plot([0, 0], [0, 0], color=INK, lw=1.1, zorder=9); bar_r, = pg.plot([0, 0], [0, 0], color=INK, lw=1.1, zorder=9)
T(LX, 0.42, 'Depth: Natural Earth 1:10m bathymetry. Close-up of the Gulf of Aden: ETOPO 2022 (NOAA). Land is left blank.', fontsize=5.9, color=PAL['muted'])
T(LX, 0.25, 'Both are sea-floor models, not soundings, and not for navigation. Coast and names: Natural Earth.', fontsize=5.9, color=PAL['muted'])
# words on the empty land: the depth being filled in (wide view), and the note about the finer model (close-up)
CY = BOT_B + 0.5 * MAP_H
t_head = T(LX, CY + 0.3, 'DEEPER THAN', fontsize=7.0, fontweight='bold', color=PAL['teal'], alpha=0.0)
t_count = T(LX, CY, DEEPER[5], fontsize=15, fontweight='bold', alpha=0.0)
t_note = T(LX, BOT_B + 0.45, 'Close-up drawn from a finer model: ETOPO 2022 (NOAA)', fontsize=8.0, fontstyle='italic', color=PAL['muted'], alpha=0.0)


def land_under(text, cx, cy, w):
    """Is the whole box of this piece of text over land when the picture is centred on cx, cy and w metres across?"""
    bb = text.get_window_extent(fig.canvas.get_renderer())
    for px in np.linspace(bb.x0 - 6, bb.x1 + 6, 9):
        for py in np.linspace(bb.y0 - 6, bb.y1 + 6, 5):
            x = cx - w / 2 + px / W_PX * w; y = cy - w * K / 2 + (py - BOT_PX) / MAP_PX * (w * K)
            if dc[int((Y1 - y) // CELL), int((x - X0) // CELL)] != 0:
                return False
    return True
fig.canvas.draw()
assert land_under(t_count, 0.0, 0.0, W0) and land_under(t_head, 0.0, 0.0, W0), 'the depth words are not over land in the wide view'
assert land_under(t_note, VCX, VCY, W1), 'the note is not over land in the close-up'
for t in pg.texts:
    bb = t.get_window_extent(fig.canvas.get_renderer())
    assert bb.x0 >= 20 and bb.x1 <= W_PX - 20, (t.get_text()[:40], bb.x0, bb.x1)                    # no words run off the picture

key_ids = sorted({0, A_HOLD + FLIP // 2, T_FLIP + 2 * BAND + 6, T_ALL - 1, T_ZOOM - 1, T_ZOOM + N_ZOOM // 2, T_ARRIVE - 1, T_FINE, N_FRAMES - 1})
shown = {'state': None}


def draw_frame(i):
    cx, cy, w, s = view_at(i); h = w * K
    ax.set_xlim(cx - w / 2, cx + w / 2); ax.set_ylim(cy - h / 2, cy + h / 2)
    st = state_at(i)
    if st != shown['state']:                                                                         # parts 1 and 2: the land empties, the sea fills in layer by layer
        im_ne.set_data(ne_image(*st)); shown['state'] = st
        for k in range(7):
            boxes[k].set_alpha(clip01(st[1] - k))
    kb = int(np.clip((i - T_FLIP) // BAND, 0, 5))
    a_c = ease((i - (T_FLIP - 3)) / 6) * (1.0 - ease((i - (T_ALL + NAME_FADE)) / 10))
    t_count.set_text(DEEPER[kb]); t_count.set_alpha(a_c); t_head.set_alpha(a_c)
    a_n = ease((i - T_ALL + 1) / NAME_FADE)
    for t, s0, s1 in names:
        t.set_visible(a_n > 0); t.set_alpha(a_n); t.set_fontsize(s0 + (s1 - s0) * s)
        t.set_path_effects([pe.withStroke(linewidth=1.4, foreground='#163B55', alpha=0.35 * a_n)])
    coast.set_linewidth(0.4 + 0.3 * s)
    a_f = ease((i - T_ARRIVE + 1) / N_FINE)                                                          # part 4: the finer bands
    im_fine.set_visible(a_f > 0); im_fine.set_alpha(a_f); t_note.set_alpha(a_f)
    L = nice_km(w / 1000.0); x1 = PW - 0.42; x0 = x1 - L * 1000.0 / w * PW; yb = 0.86
    bar_line.set_data([x0, x1], [yb, yb]); bar_l.set_data([x0, x0], [yb - 0.06, yb + 0.06]); bar_r.set_data([x1, x1], [yb - 0.06, yb + 0.06]); t_bar.set_text(f'{L:g} km')
    assert x0 > LX + 7 * BW + 0.3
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
if PREVIEW:
    for k in ks:
        Image.fromarray(key_imgs[k]).save(OUTPUT / f'{STEM}_preview_{k:03d}.png')
(OUTPUT / f'{STEM}_Key_numbers.json').write_text(json.dumps(dict(
    size_px=[W_PX, H_PX], fps=FPS, frames=N_FRAMES, seconds=round(N_FRAMES / FPS, 3),
    timeline_frames={'ordinary_map_until': A_HOLD, 'land_empties_and_whole_sea_fills_until': T_FLIP, 'frames_per_deeper_layer': BAND, 'all_bands_in': T_ALL, 'moving_in_from': T_ZOOM, 'arrived': T_ARRIVE,
                     'finer_bands_fully_in': T_FINE, 'end': N_FRAMES},
    km_across_first_and_last=[W0 / 1000.0, W1 / 1000.0], times_closer=round(W0 / W1, 3), close_up_centre_m=[VCX, round(VCY, 2)],
    close_up_corners_and_centre_lon_lat=zlog['frame_corners_and_centre_lon_lat'], key_frames={str(k): {'km_across': round(view_at(k)[2] / 1000.0, 1)} for k in ks},
    close_up_same_band_in_both_sources_pct=zlog['in_the_frame']['same_band_in_both_pct'], close_up_same_or_neighbouring_band_pct=zlog['in_the_frame']['same_or_neighbouring_band_pct']), indent=2) + '\n', encoding='utf-8')
if not PREVIEW:
    print('video:', OUT_MP4.name, f'{OUT_MP4.stat().st_size / 1e6:.1f} MB,', f'{N_FRAMES / FPS:.2f} s at {FPS} fps')
