"""#30DayMapChallenge 2026 | Day 23: Taste | Where the world's camel milk comes from. Version 1.

One circle for each of the 28 drawn countries (area = tonnes of raw camel milk produced in 2024, FAOSTAT), on Natural Earth land in a Lambert azimuthal equal-area projection centred on 45 E, 20 N. A solid circle is an official figure
(FAO flag A); a hollow circle is a value that FAO marks as estimated (E) or imputed (I). Kenya and Somalia, both imputed, made 50.1 per cent of the world's 4.19 million tonnes. Under the map two bars: the shares of the five largest producers, and the share of
the total that comes from official figures. A circle marks a country, not the place of production. The Russian Federation (28 t) is not drawn.
Reads data/ (made by prepare_data.py and validate_camel.py): camel_milk_2024.csv, geometry.npz, camel_milk_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Camel_Milk_Day23_Taste_v1.png, Camel_Milk_by_Country_2024.csv and Camel_Milk_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Circle, Rectangle

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Camel_Milk_Day23_Taste_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, LAND, COAST, BORDER = PAL['ink'], '#DFD5BF', '#B2A891', '#C5BAA2'

log = json.loads((DATA / 'camel_milk_log.json').read_text(encoding='utf-8')); vlog = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert vlog['passed']
rows = list(csv.DictReader(open(DATA / 'camel_milk_2024.csv', newline='', encoding='utf-8')))
for r in rows: r['t'] = float(r['tonnes'])
rows.sort(key=lambda r: -r['t']); N = len(rows); TOTAL = sum(r['t'] for r in rows); assert abs(TOTAL - log['world_t']) < 1.0 and N == 29
drawn = [r for r in rows if r['x_m'] != '']; assert len(drawn) == 28
z = np.load(DATA / 'geometry.npz'); lxy, loff, bxy, boff = z['land_xy'].astype(float), z['land_off'], z['line_xy'].astype(float), z['line_off']

# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
TOP_H = 1.45
MX0, MW, MH = 0.6, 10.8, 7.2
XL, XR = -6.55e6, 5.45e6; S = (XR - XL) / MW; YB = -3.6e6; YT = YB + MH * S                    # metres per inch
MY1 = PH - TOP_H - 0.10; MY0 = MY1 - MH
assert YT > max(float(r['y_m']) for r in drawn) + 0.03 * S and XL < min(float(r['x_m']) for r in drawn) - 0.2 * S
K_T_PER_IN2 = 1.29e6                                                                          # tonnes per square inch of circle: 1.1 million tonnes -> radius 0.52 in
rad = lambda t: math.sqrt(t / K_T_PER_IN2 / math.pi)
page_xy = lambda x_m, y_m: (MX0 + (float(x_m) - XL) / S, MY0 + (float(y_m) - YB) / S)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(PAL['bg']); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
ax.add_collection(PolyCollection([lxy[loff[i]:loff[i + 1]] for i in range(len(loff) - 1)], facecolors=LAND, edgecolors=COAST, linewidths=0.35, zorder=2))
ax.add_collection(LineCollection([bxy[boff[i]:boff[i + 1]] for i in range(len(boff) - 1)], colors=BORDER, linewidths=0.4, zorder=3))
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
halo = lambda lw=2.4, fc=LAND: [pe.withStroke(linewidth=lw, foreground=fc)]
OFF_FC, OFF_EC = PAL['terra'], INK
def circle(cx, cy, r, official, z=6, lw=None):
    pg.add_patch(Circle((cx, cy), r, fc=OFF_FC if official else PAL['band'], ec=OFF_EC if official else PAL['terra'], lw=lw or (0.5 if official else 1.2), alpha=0.86 if official else 0.62, zorder=z))
    if not official: pg.add_patch(Circle((cx, cy), r, fc='none', ec=PAL['terra'], lw=lw or 1.2, zorder=z + 0.1))

# ---------------------------------------------------------------- circles (the largest first, so the small ones lie on top)
pos = {}
for k, r in enumerate(drawn):
    px, py = page_xy(r['x_m'], r['y_m']); pos[r['area']] = (px, py, rad(r['t'])); circle(px, py, rad(r['t']), r['flag'] == 'A', z=6 + 0.001 * k)
# ---------------------------------------------------------------- labels: name and value (thousand tonnes) for the countries of 20,000 t and more
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
box = lambda t: (lambda bb: [bb.x0 / DPI, bb.y0 / DPI, bb.x1 / DPI, bb.y1 / DPI])(t.get_window_extent(rnd))
LABELLED = [r for r in drawn if r['t'] >= 20000]; placed = []
overlap = lambda a, b, pad=0.02: not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])
short = {'United Arab Emirates': 'UAE', 'Saudi Arabia': 'Saudi Arabia', 'China, mainland': 'China'}
INSIDE = {'Kenya': (-0.13, 0.0), 'Somalia': (0.13, 0.0)}
in_frame = lambda b: b[0] > MX0 + 0.05 and b[2] < MX0 + MW - 0.05 and b[1] > MY0 + 0.05 and b[3] < MY1 - 0.05
def make_label(r, col):
    nm = short.get(r['area'], r['area']); a = T(0, 0, nm, fontsize=8.8, fontweight='bold', va='baseline', color=col, zorder=12); b = T(0, 0, f"{r['t'] / 1000:,.0f}", fontsize=8.2, va='baseline', color=col, zorder=12)
    wa, wb = box(a)[2] - box(a)[0], box(b)[2] - box(b)[0]; ha_, hb = box(a)[3] - box(a)[1], box(b)[3] - box(b)[1]
    return a, b, max(wa, wb), ha_ + hb + 0.01, hb
chosen = {}
for r in LABELLED:
    px, py, rr = pos[r['area']]; official = r['flag'] == 'A'; col = '#FFFFFF' if official else INK
    a, b, W, H, hb = make_label(r, col)
    if r['area'] in INSIDE or (W < 1.7 * rr and H < 1.5 * rr):                               # inside the circle
        dx, dy = INSIDE.get(r['area'], (0.0, 0.0)); bx, by = px + dx - W / 2, py + dy - H / 2; mode = 'center'; assert W < 2 * rr, ('label wider than its circle', r['area'])
        for t_, yy in ((a, by + hb + 0.01), (b, by)): t_.set_position((bx + W / 2, yy)); t_.set_ha('center')
        ub = [bx, by, bx + W, by + H]
    else:                                                                                    # outside: the first of 8 directions that overlaps nothing placed
        a.set_color(INK); b.set_color(INK); best = None
        for k, ang in enumerate((90, 0, 180, 270, 45, 135, -45, -135)):                       # above, right, left, below, then the diagonals
            sx, cy_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); ax_, ay_ = px + (rr + 0.05) * sx, py + (rr + 0.05) * cy_
            mode = 'left' if sx > 0.35 else 'right' if sx < -0.35 else 'center'; bx = {'left': ax_, 'right': ax_ - W, 'center': ax_ - W / 2}[mode]; by = ay_ if cy_ > 0.35 else ay_ - H if cy_ < -0.35 else ay_ - H / 2
            ub = [bx, by, bx + W, by + H]
            if not in_frame(ub) or any(overlap(ub, q) for q in placed): continue
            cost = k + 3 * sum(1 for n2, (qx, qy, qr) in pos.items() if n2 != r['area'] and any(math.hypot(cx_ - qx, cy2 - qy) < qr for cx_, cy2 in ((ub[0], ub[1]), (ub[2], ub[1]), (ub[0], ub[3]), (ub[2], ub[3]), ((ub[0] + ub[2]) / 2, (ub[1] + ub[3]) / 2))))
            if best is None or cost < best[0]: best = (cost, ub, mode, bx, by)
        assert best is not None, ('no place for the label of', r['area'])
        _, ub, mode, bx, by = best; xa = {'left': bx, 'right': bx + W, 'center': bx + W / 2}[mode]
        for t_, yy in ((a, by + hb + 0.01), (b, by)): t_.set_position((xa, yy)); t_.set_ha(mode); t_.set_path_effects(halo(2.2))
    placed.append(ub); chosen[r['area']] = ('inside' if (r['area'] in INSIDE or (W < 1.7 * rr and H < 1.5 * rr)) else 'outside')

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 23  ·  TASTE', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, ' '.join("WHERE THE WORLD'S CAMEL MILK COMES FROM"), ha='center', fontsize=16.0, fontweight='bold')
two = log['two_largest_share_pct']
t_sub = T(PW / 2, PH - 1.21, f"Kenya and Somalia made half of the world's camel milk in 2024. Both figures are marked as imputed in FAO's data.", ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- scale bar (in the frame, lower right)
SB = 2.0e6 / S; SBX = MX0 + MW - 0.35 - SB; SBY = MY0 + 0.40
pg.add_patch(Rectangle((SBX - 0.17, MY0 + 0.10), SB + 0.34, 0.62, fc=PAL['band'], ec='none', alpha=0.9, zorder=9))
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB / 2, SBY + 0.19, '2,000 km at the centre', fontsize=8.2, ha='center')

# ---------------------------------------------------------------- key under the map
KY = MY0 - 0.34
circle(0.85, KY, 0.10, True, z=11); T(1.05, KY, 'official figure', fontsize=8.6)
circle(2.95, KY, 0.10, False, z=11); T(3.15, KY, 'estimated or imputed value', fontsize=8.6)
# the size key, in the empty Atlantic corner of the frame (lower left)
KX0, KY0, KW, KH = MX0 + 0.15, MY0 + 0.12, 2.1, 1.42
pg.add_patch(Rectangle((KX0, KY0), KW, KH, fc=PAL['band'], ec='none', alpha=0.9, zorder=9))
T(KX0 + 0.14, KY0 + KH - 0.17, 'Circle area = tonnes, 2024', fontsize=8.2, fontweight='bold')
for tt, lab in ((1000000, '1,000,000 t'), (100000, '100,000 t')):
    cxk = KX0 + 0.14 + rad(1000000); cyk = KY0 + 0.12 + rad(tt); circle(cxk, cyk, rad(tt), False, z=11, lw=0.9)
    ytop = cyk + rad(tt); pg.plot([cxk, KX0 + 1.28], [ytop, ytop], color=INK, lw=0.5, zorder=11); T(KX0 + 1.33, ytop, lab, fontsize=8.2)
n_small = len(drawn) - len(LABELLED)
T(0.68, KY - 0.30, f"Figures on the map: thousand tonnes. Smaller circles: {n_small} countries with under 20,000 t each. The Russian Federation (28 t) is not drawn. A circle marks a country, not the place of production.", fontsize=7.8, color=PAL['muted'])

# ---------------------------------------------------------------- bars: shares of the world total
def bar(y, h, segs, title, title_dy=0.22):
    T(MX0, y + h / 2 + title_dy, title, fontsize=9.0, fontweight='bold'); x = MX0; out = []
    for lab, val, kind in segs:
        w = MW * val / 100.0
        if kind == 'official': pg.add_patch(Rectangle((x, y - h / 2), w, h, fc=OFF_FC, ec=INK, lw=0.5, alpha=0.86, zorder=6)); col = '#FFFFFF'
        elif kind == 'estimate': pg.add_patch(Rectangle((x, y - h / 2), w, h, fc=PAL['band'], ec=PAL['terra'], lw=1.2, zorder=6)); col = INK
        else: pg.add_patch(Rectangle((x, y - h / 2), w, h, fc=LAND, ec=PAL['muted'], lw=0.6, zorder=6)); col = INK
        t = T(x + w / 2, y, lab, fontsize=8.2, ha='center', color=col, zorder=12, linespacing=1.25); out.append((t, x, x + w)); x += w
    return out
share = lambda r: 100 * r['t'] / TOTAL
top5 = rows[:5]; rest = rows[5:]; rest_share = 100 * sum(r['t'] for r in rest) / TOTAL
kind_of = lambda r: 'official' if r['flag'] == 'A' else 'estimate'
BY1, BH = MY0 - 1.75, 0.55
segs1 = [(f"{short.get(r['area'], r['area'])}\n{share(r):.1f}%", share(r), kind_of(r)) for r in top5] + [(f"{len(rest)} other countries\n{rest_share:.1f}%", rest_share, 'mixed')]
assert abs(sum(s[1] for s in segs1) - 100) < 1e-6
bars1 = bar(BY1, BH, segs1, "Shares of the world's 4.19 million tonnes of camel milk, 2024", title_dy=0.55)
# bracket over the two largest
x0b = MX0; x1b = MX0 + MW * (share(rows[0]) + share(rows[1])) / 100; yb = BY1 + BH / 2 + 0.07
pg.plot([x0b, x0b, x1b, x1b], [yb, yb + 0.07, yb + 0.07, yb], color=INK, lw=0.9, zorder=11)
t_br = T((x0b + x1b) / 2, yb + 0.17, f"Kenya and Somalia: {two:.1f}%, both imputed", fontsize=8.2, ha='center', fontweight='bold')
off_share = log['official_share_pct']; n_off = log['flags'].get('A', 0)
segs2 = [(f"Official figures: {n_off} countries, {off_share:.1f}%", off_share, 'official'), (f"Estimated or imputed values: {N - n_off} countries, {100 - off_share:.1f}%", 100 - off_share, 'estimate')]
BY2 = BY1 - 1.15
bars2 = bar(BY2, BH, segs2, 'How the figures were obtained')
BOTTOM_BAR = BY2 - BH / 2

# ---------------------------------------------------------------- sources
SOURCES = (('Data', "FAO. 2025. FAOSTAT: Crops and livestock products (raw milk of camel, production, 2024). Accessed on 18 November 2026. fao.org/faostat. Licence: CC-BY-4.0. FAO has not endorsed this map. "
                    "A value is flagged A (official figure), E (estimated value) or I (value imputed by a receiving agency)."),
           ('Land', 'Natural Earth 1:50m land and 1:10m borders (public domain). Made with Natural Earth. Lambert azimuthal equal-area projection centred on 45° E, 20° N.'))
SY = BOTTOM_BAR - 0.45
T(0.63, SY, 'SOURCES', fontsize=8.6, fontweight='bold', color=PAL['teal'])
yy = SY - 0.25; last = yy
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.8, fontweight='bold')
    for line in textwrap.wrap(txt_, 135):
        T(1.75, yy, line, fontsize=8.8, color=PAL['muted']); last = yy; yy -= 0.19
    yy -= 0.07
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
fig.canvas.draw(); rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub, t_br):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for bars_ in (bars1, bars2):
    for t, x0, x1 in bars_:
        bb = t.get_window_extent(rnd); assert (bb.x1 - bb.x0) / DPI < (x1 - x0) - 0.05, ('bar label does not fit its segment', t.get_text(), (bb.x1 - bb.x0) / DPI, x1 - x0)
lab_bb = [(t.get_text().split('\n')[0], t.get_window_extent(rnd)) for t in pg.texts if t.get_text() in {short.get(r['area'], r['area']) for r in LABELLED} | {f"{r['t'] / 1000:,.0f}" for r in LABELLED}]
for i in range(len(lab_bb)):
    for j in range(i + 1, len(lab_bb)):
        a, b = lab_bb[i][1], lab_bb[j][1]
        if lab_bb[i][0] == lab_bb[j][0]: continue
        assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('map labels overlap', lab_bb[i][0], lab_bb[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print('labels:', chosen)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Camel_Milk_by_Country_2024.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['rank', 'country_fao', 'm49', 'tonnes_2024', 'share_of_world_pct', 'fao_flag', 'fao_flag_description', 'milk_animals_head', 'milk_animals_flag', 'drawn_on_the_map', 'labelled_on_the_map'])
    for k, r in enumerate(rows, 1): w.writerow([k, r['area'], r['m49'], r['tonnes'], round(share(r), 3), r['flag'], r['flag_description'], r['milk_animals'], r['milk_animals_flag'], 'yes' if r['x_m'] != '' else 'no', 'yes' if r in LABELLED else 'no'])
(OUTPUT / 'Camel_Milk_Key_numbers.json').write_text(json.dumps(dict(
    year=2024, countries=N, world_t=round(TOTAL, 2), world_flag=log['world_flag'], two_largest=log['two_largest'], two_largest_t=log['two_largest_t'], two_largest_share_pct=two, two_largest_flags=log['two_largest_flags'], official_countries=log['official_countries'],
    official_share_pct=off_share, flags=log['flags'], drawn=len(drawn), labelled=len(LABELLED), smaller_circles=n_small, not_drawn=log['not_drawn'], metres_per_inch=round(S, 1), tonnes_per_square_inch=K_T_PER_IN2), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
