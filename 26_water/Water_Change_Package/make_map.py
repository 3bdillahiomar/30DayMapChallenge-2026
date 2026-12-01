"""#30DayMapChallenge 2026 | Day 26: Water | Where open water was seen more or less often. Version 1.

East Africa and Arabia in the frame of the Day 19, 20 and 25 maps (28 to 62 E, 5 S to 24 N, Lambert azimuthal equal-area centred on 45 E, 9.5 N), land and coast from Natural Earth, no borders, no names of countries or areas.
Water is drawn where the satellites of the JRC Global Surface Water record saw it. Grey-blue: water whose frequency did not change between the two periods 1984-1999 and 2000-2021; teal: water seen MORE often in the later period; terracotta: seen LESS often. The colour is stronger where more of the 1.1 km square changed.
Layout of the Horn-of-Africa maps (title band, one big picture, legend in the sea, scale bar and north arrow on empty land, source band); no chart panels, no statistics on the image: the numbers are in the tables written next to the picture.

Reads data/ (made by prepare_water.py and validate_water.py): map_layers.npz, water_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Water_Change_Day26_Water_v1.png, Water_Change_Key_numbers.json and Water_Change_Largest_Patches.csv.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px). The colours are the light cream palette of the series.
"""
import csv, json, math, os, re, shutil, textwrap
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Water_Change_Day26_Water_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
if os.environ.get('MAP_PREVIEW') == '1': OUT = Path(os.environ['MAP_PREVIEW_OUT'])
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC')
INK = PAL['ink']
SEAC, LANDC, COASTC = '#DCE7E9', '#EAE2CF', '#8F8872'
STABLE, GAIN, LOSS = '#86A9B5', '#0B5E7A', '#C05436'
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)

L = json.loads((DATA / 'water_log.json').read_text(encoding='utf-8')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'                                                              # a draft look before validate_water.py has run; never used for the packaged files
if not PREVIEW: V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] >= 6
Z = np.load(DATA / 'map_layers.npz'); gain, loss, stable, alpha = Z['gain'], Z['loss'], Z['stable'], Z['alpha']; frame, ext = Z['frame_xy'], Z['extent']; PXM = float(Z['pixel_m'])
land_xy, land_off = Z['land_xy'], Z['land_off']
names = [str(n) for n in Z['anchor_names']]; anc = {n: xy for n, xy in zip(names, Z['anchor_xy'])}

# ---------------------------------------------------------------- the picture of the water, one RGBA image on the 1 km grid
def over(rgb, a, col, k):
    """put colour col with opacity k (0 to 1) over (rgb, a), both premultiplied-free: standard 'over' compositing"""
    na = k + a * (1 - k); out = np.where(na[..., None] > 0, (col * k[..., None] + rgb * (a * (1 - k))[..., None]) / np.maximum(na, 1e-9)[..., None], rgb); return out, na
H, Wd = gain.shape
rgb = np.zeros((H, Wd, 3), np.float32); a = np.zeros((H, Wd), np.float32)
rgb, a = over(rgb, a, hexrgb(STABLE), np.clip(stable * 2.0, 0, 1) ** 0.8)                                 # the opacity rises with the share of the 1.1 km square: rivers narrower than a square stay visible
rgb, a = over(rgb, a, hexrgb(LOSS), np.clip(loss * 2.5, 0, 1) ** 0.6)
rgb, a = over(rgb, a, hexrgb(GAIN), np.clip(gain * 2.5, 0, 1) ** 0.6)
img = np.dstack([rgb, a * (alpha > 0.5)])

# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
WIN_T = PH * (1 - 0.105); WIN_B = 1.32
XL, XR, YB, YT = float(frame[:, 0].min()), float(frame[:, 0].max()), float(frame[:, 1].min()), float(frame[:, 1].max())
MH = WIN_T - WIN_B - 0.24; MW = MH * (XR - XL) / (YT - YB)
if MW > PW - 0.8: MW = PW - 0.8; MH = MW * (YT - YB) / (XR - XL)
MX0 = (PW - MW) / 2; MY0 = WIN_B + (WIN_T - WIN_B - MH) / 2
KM_IN = (XR - XL) / 1000 / MW
to_page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
from_page = lambda px, py: (XL + (np.asarray(px) - MX0) / MW * (XR - XL), YB + (np.asarray(py) - MY0) / MH * (YT - YB))
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_axis_off()
poly = Polygon(frame, closed=True, facecolor=SEAC, edgecolor='none', zorder=1); ax.add_patch(poly)
rings = [land_xy[land_off[i]:land_off[i + 1]] for i in range(len(land_off) - 1)]
verts = np.concatenate(rings); codes = np.concatenate([[MPath.MOVETO] + [MPath.LINETO] * (len(r) - 2) + [MPath.CLOSEPOLY] for r in rings])
landp = PathPatch(MPath(verts, codes), facecolor=LANDC, edgecolor=COASTC, linewidth=0.5, zorder=2); ax.add_patch(landp); landp.set_clip_path(poly)
im = ax.imshow(img, extent=(ext[0], ext[1], ext[2], ext[3]), origin='upper', interpolation='nearest', zorder=3, aspect='auto'); im.set_clip_path(poly)
ax.add_patch(Polygon(frame, closed=True, facecolor='none', edgecolor=PAL['muted'], linewidth=0.9, zorder=6))
ax.set_xlim(XL, XR); ax.set_ylim(YB, YT)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)


def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)


def rect(x, y, w, h, fc, ec=None, lw=0.9, z=11):
    p = Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z); pg.add_patch(p); return p


# ---------------------------------------------------------------- sea names
sea_text = []
for n in ('Red Sea', 'Gulf of Aden', 'Arabian Sea'):
    px, py = to_page(*anc[n]); sea_text.append(T(px, py, n, ha='center', fontsize=9.4, color=PAL['muted'], style='italic', zorder=7))

# ---------------------------------------------------------------- legend (in the sea, lower right)
over_sea = []
LX = MX0 + MW - 3.6; ly0 = MY0 + 2.55
over_sea.append(T(LX, ly0, 'HOW OFTEN WATER WAS SEEN', fontsize=8.4, fontweight='bold', color=PAL['teal']))
over_sea.append(T(LX, ly0 - 0.22, '2000 to 2021 compared with 1984 to 1999', fontsize=8.2, color=PAL['muted']))
ly = ly0 - 0.62
for fc, lab in ((GAIN, 'More often'), (LOSS, 'Less often'), (STABLE, 'About as often as before')):
    over_sea.append(rect(LX, ly - 0.105, 0.32, 0.21, fc)); over_sea.append(T(LX + 0.46, ly, lab, fontsize=9.6)); ly -= 0.34
over_sea.append(rect(LX, ly - 0.105, 0.32, 0.21, LANDC, COASTC, lw=0.6)); over_sea.append(T(LX + 0.46, ly, 'Land with no water seen', fontsize=9.6)); ly -= 0.34
over_sea.append(rect(LX, ly - 0.105, 0.32, 0.21, SEAC, COASTC, lw=0.6)); over_sea.append(T(LX + 0.46, ly, 'Sea and 3 km of shore (not drawn)', fontsize=9.6)); ly -= 0.34
landpath = landp.get_path(); fpath = MPath(frame)
def on_land(px, py): return landpath.contains_points(np.column_stack(from_page(px, py)))
def water_under(px, py, thr=0.12):
    x, y = from_page(px, py); c = np.floor((x - ext[0]) / PXM).astype(int); r = np.floor((ext[3] - y) / PXM).astype(int)
    ok = (c >= 0) & (c < Wd) & (r >= 0) & (r < H); w = np.zeros(len(c), bool); w[ok] = img[r[ok], c[ok], 3] > thr; return w                  # water that can be seen: a faint single square of noise (opacity below 0.12) does not count
def in_frame(px, py): return fpath.contains_points(np.column_stack(from_page(px, py)))
SB = 500.0 / KM_IN
def key_clear(x0, y0):
    """the scale bar, its text, the arrow and the N sit in the box [x0 - 0.15, x0 + SB + 0.95] x [y0 - 0.7, y0 + 0.75]: it must be inside the frame, over land and under no visible water (opacity 0.12 or more), whatever the dpi"""
    gx, gy = np.meshgrid(np.arange(x0 - 0.15, x0 + SB + 0.95, 0.02), np.arange(y0 - 0.7, y0 + 0.75, 0.02)); gx, gy = gx.ravel(), gy.ravel()
    return bool(in_frame(gx, gy).all() and on_land(gx, gy).all() and not water_under(gx, gy).any())
SBX = SBY = None
for dy in np.arange(0.0, 3.01, 0.2):
    for dx in np.arange(0.0, 3.01, 0.2):
        if key_clear(MX0 + MW - 4.2 - dx, MY0 + MH - 1.05 - dy): SBX, SBY = MX0 + MW - 4.2 - dx, MY0 + MH - 1.05 - dy; break
    if SBX is not None: break
assert SBX is not None, 'no clear place for the scale bar and the arrow'
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.2, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.07, SBY + 0.07], color=INK, lw=1.2, zorder=11)
over_land = [T(SBX + SB / 2, SBY + 0.2, '500 km', fontsize=9.5, ha='center', va='bottom')]
NAX, NAY = SBX + SB + 0.55, SBY - 0.25
over_land.append(pg.annotate('', xy=(NAX, NAY + 0.5), xytext=(NAX, NAY), zorder=11, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))); over_land.append(T(NAX, NAY - 0.08, 'N', ha='center', va='top', fontsize=10))

# ---------------------------------------------------------------- title band and source band
rect(0, WIN_T, PW, PH - WIN_T, PAL['band'], z=12); pg.plot([0, PW], [WIN_T] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), '#30DAYMAPCHALLENGE 2026  ·  DAY 26  ·  WATER', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
title = '   '.join(' '.join(w) for w in 'WHERE THE WATER CHANGED'.split())
t_title = T(PW / 2, 13.13, title, ha='center', fontsize=20, fontweight='bold', zorder=13)
t_sub = T(PW / 2, 12.78, 'Open water that satellites saw more often (teal) or less often (red) in 2000 to 2021 than in 1984 to 1999.', ha='center', fontsize=10.2, color=PAL['muted'], zorder=13)
rect(0, 0, PW, WIN_B, PAL['band'], z=12); pg.plot([0, PW], [WIN_B] * 2, color=PAL['rule'], lw=1.0, zorder=13)
SOURCES = (('Water', "EC JRC/Google, Global Surface Water v1.4 (2021 edition): Landsat 5, 7 and 8, 30 m; the change in how often water was present, 2000-2021 against 1984-1999 (Pekel et al., Nature 540, 2016). A change depends on the clear images of each period."),
           ('Land, coast', "Natural Earth 1:10m land (public domain). Lambert azimuthal equal-area projection centred on 45° E, 9.5° N; the frame is the true box of 28 to 62 E and 5 S to 24 N."))
T(0.63, WIN_B - 0.2, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yy = WIN_B - 0.43
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold', zorder=13)
    for line in textwrap.wrap(txt_, 135): T(1.75, yy, line, fontsize=8.8, color=PAL['muted'], zorder=13); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- the checks that need the finished layout
fig.canvas.draw(); rend = fig.canvas.get_renderer()
def samples(a, pad=4):
    bb = a.get_window_extent(rend); gx, gy = np.meshgrid(np.linspace(bb.x0 - pad, bb.x1 + pad, 13) / DPI, np.linspace(bb.y0 - pad, bb.y1 + pad, 5) / DPI); return gx.ravel(), gy.ravel()
for a_ in over_sea + sea_text:                                                        # legend and sea names: inside the frame, over the sea, with no water drawn underneath
    gx, gy = samples(a_); assert in_frame(gx, gy).all(), ('outside the frame', a_)
    assert not on_land(gx, gy).any(), ('over land', a_.get_text() if hasattr(a_, 'get_text') else a_)
    assert not water_under(gx, gy).any(), ('over drawn water', a_.get_text() if hasattr(a_, 'get_text') else a_)
for a_ in [a_ for a_ in over_land if a_.get_text()]:                                  # scale bar text and north: over land with no water drawn underneath
    gx, gy = samples(a_); assert in_frame(gx, gy).all() and on_land(gx, gy).all() and not water_under(gx, gy).any(), ('scale bar or arrow text not over empty land', a_.get_text(), bool(in_frame(gx, gy).all()), bool(on_land(gx, gy).all()), int(water_under(gx, gy).sum()))
bx = np.linspace(SBX, SBX + SB, 40); by = np.linspace(SBY - 0.15, SBY + 0.45, 6); gx, gy = np.meshgrid(bx, by); gx, gy = gx.ravel(), gy.ravel(); assert on_land(gx, gy).all() and not water_under(gx, gy).any() and in_frame(gx, gy).all(), 'scale bar not over empty land'
gx, gy = np.meshgrid(np.linspace(NAX - 0.2, NAX + 0.2, 5), np.linspace(NAY - 0.4, NAY + 0.6, 12)); gx, gy = gx.ravel(), gy.ravel(); assert on_land(gx, gy).all() and not water_under(gx, gy).any(), 'north arrow not over empty land'
for tx in (t_title, t_sub):
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > WIN_T + 0.08 and bb.y1 / DPI < 13.45, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for tx in pg.texts:
    bb = tx.get_window_extent(rend); assert bb.x0 / DPI > 0.3 and bb.x1 / DPI < PW - 0.3 and bb.y0 / DPI > 0.15, ('text outside the page margins', tx.get_text()[:50])
    if bb.x0 / DPI > MX0 and bb.x1 / DPI < MX0 + MW and bb.y0 / DPI > MY0 and bb.y1 / DPI < MY0 + MH: assert tx in over_sea or tx in over_land or tx in sea_text, ('text inside the frame that is not the legend, scale bar, arrow or a sea name', tx.get_text())
assert MY0 > WIN_B + 0.1 and MY0 + MH < WIN_T - 0.1, (MY0, MH)
for tx in pg.texts:                                                                  # no country, area or place is named on the page (the three seas are the only names)
    assert not re.search(r'\b(Yemen|Djibouti|Eritrea|Somali\w*|Ethiopia\w*|Kenya\w*|Sudan\w*|Egypt\w*|Uganda\w*|Tanzania\w*|Saudi|Oman|Africa\w*|Arabia|Hargeisa|Mogadishu)\b', tx.get_text()), tx.get_text()
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in ({KM_IN:.0f} km per inch); last source line at {last:.2f} in')
if PREVIEW: raise SystemExit

# ---------------------------------------------------------------- tables
T_ = L['totals']
shutil.copyfile(DATA / 'patches.csv', OUTPUT / 'Water_Change_Largest_Patches.csv')
(OUTPUT / 'Water_Change_Key_numbers.json').write_text(json.dumps(dict(
    source=L['source'], frame_lon_lat=L['frame_lon_lat'], block_degrees=L['block_deg'], totals_km2={k: round(v, 1) for k, v in T_.items() if k.endswith('km2')}, blocks_with_no_value_pixels=T_['blocks_with_no_value_pixels'],
    patches=L['patches'], km_per_inch=round(KM_IN, 2)), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
