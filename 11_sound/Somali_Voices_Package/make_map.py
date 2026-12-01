"""#30DayMapChallenge 2026 | Day 11: Senses: Sound | Where Somali voices were born. Version 1.

Singers, musicians, composers, reciters and poets with Somali or Somaliland citizenship and a recorded birthplace on Wikidata, placed at the town where they were born, over the OpenStreetMap coastline (no borders drawn).
Each town lists the people born there; the dot grows with their number. Colour of the bullet: singer, musician, composer or reciter (terracotta) or poet only (teal).
It shows who Wikidata describes, not everyone: see the notes on the map.

Reads data/ (made by prepare_data.py): people.json, coast.npz and prepare_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Somali_Voices_Day11_Sound_v1.png, Somali_Voices_People.csv and Somali_Voices_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
The colours are the light cream palette of Day 7 to Day 9 and the London noise map.
"""
import csv, json, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Somali_Voices_Day11_Sound_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '11', 'SENSES: SOUND'
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', paper='#FBF8F1', ochre_text='#9A6400', terra='#C05436')
INK = PAL['ink']
CLS_COL = {'sound': PAL['terra'], 'poet': PAL['teal']}

pj = json.loads((DATA / 'people.json').read_text(encoding='utf-8')); log = json.loads((DATA / 'prepare_log.json').read_text(encoding='utf-8'))
coast = np.load(DATA / 'coast.npz')['coast']
places = pj['places']
n_map, n_all = pj['people_mapped'], pj['people_with_birthplace']
n_sound, n_poet = pj['classes']['sound'], pj['classes']['poet']
assert n_sound + n_poet == n_map == sum(len(p['people']) for p in places)
print(f'{n_map} people mapped in {len(places)} towns: {n_sound} with a sound occupation, {n_poet} poets only (of {n_all} with a recorded birthplace)')

# ---------------------------------------------------------------- frame (LAEA metres) and page
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.215
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
MW = 11.4
S_KM = 170.0                                                                                     # km per inch
MH = (WIN_T - WIN_B) - 0.15
X0 = -700.0                                                                                      # km, west edge of the map window
YC = -91.0                                                                                       # km, middle of the coastline's north-south extent
MX, MY = (PW - MW) / 2, WIN_B + ((WIN_T - WIN_B) - MH) / 2
X1, Y0, Y1 = X0 + MW * S_KM, YC - MH * S_KM / 2, YC + MH * S_KM / 2
to_page = lambda xkm, ykm: (MX + (xkm - X0) / S_KM, MY + (ykm - Y0) / S_KM)

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off()
HALO = [pe.withStroke(linewidth=2.6, foreground=PAL['bg'])]
rend = fig.canvas.get_renderer()
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
def width_in(s, **kw):
    t = pg.text(0, 0, s, **kw); w = t.get_window_extent(rend).width / DPI; t.remove(); return w
def rect(x, y, w, h, fc, ec=None, lw=0.9, z=2, alpha=1.0):
    pg.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec if ec else 'none', lw=lw, zorder=z, alpha=alpha))

# coastline, only
cx, cy = to_page(coast[:, 0] / 1000.0, coast[:, 1] / 1000.0)
pg.plot(cx, cy, color=INK, lw=0.8, solid_joinstyle='round', solid_capstyle='round', zorder=2)
for label, (xm, ym) in pj['sea_labels'].items():
    lx, ly = to_page(xm / 1000.0, ym / 1000.0)
    T(lx, ly, label, ha='center', fontsize=9.5, color=PAL['muted'], style='italic', zorder=3)

# blocks: side (R = block to the right of the dot, L = to the left), gap (inches from the dot), top (inches above the dot to the block's top edge)
LAYOUT = {
    'Mogadishu': ('R', 1.15, 0.45), 'Barawa': ('R', 0.85, -0.30), 'Kismayo': ('R', 0.30, 0.00), 'Baidoa': ('L', 0.25, 0.20), 'Dinsoor': ('L', 0.25, 0.10),
    'Beledweyne': ('L', 0.25, 0.15), 'Dusmareb': ('R', 0.30, 0.15), 'El Hur': ('R', 0.90, 0.10), 'Garowe': ('L', 0.25, 0.15), 'Buuhoodle': ('R', 0.15, -0.30),
    'Burao': ('R', 0.30, 0.30), 'Berbera': ('R', 0.15, 1.15), 'Zeila': ('L', 0.25, 0.15), 'Hargeisa': ('L', 0.50, -0.20), 'Jarahorato': ('L', 0.25, 0.15),
}
HDR, NAME, LH = 9.0, 7.6, 0.135
for p in places:
    px, py = to_page(p['x_m'] / 1000.0, p['y_m'] / 1000.0)
    n = len(p['people'])
    side, gap, top = LAYOUT[p['place']]
    names = [t['name'] for t in p['people']]
    w = max(width_in(p['place'] + f'   {n}', fontsize=HDR, fontweight='bold'), max(width_in(nm, fontsize=NAME) for nm in names) + 0.14)
    left = px + gap if side == 'R' else px - gap - w
    y_top = py + top
    hdr_y = y_top - 0.09
    hw = width_in(p['place'] + f' · {n}', fontsize=HDR, fontweight='bold')
    lead_x = left - 0.04 if side == 'R' else left + hw + 0.06                                   # the leader ends at the town name
    pg.plot([px, lead_x], [py, hdr_y], color=PAL['muted'], lw=0.5, zorder=4)
    T(left, hdr_y, p['place'], fontsize=HDR, fontweight='bold', path_effects=HALO)
    T(left + width_in(p['place'] + ' ', fontsize=HDR, fontweight='bold'), hdr_y, f'· {n}', fontsize=HDR, color=PAL['muted'], path_effects=HALO)
    for i, t in enumerate(p['people']):
        yy = hdr_y - 0.2 - i * LH
        pg.scatter([left + 0.04], [yy], s=11, color=CLS_COL[t['class']], zorder=9, linewidths=0)
        T(left + 0.14, yy, t['name'], fontsize=NAME, path_effects=HALO)
    pg.scatter([px], [py], s=14 + 16 * n, color=INK, edgecolors=PAL['bg'], linewidths=1.0, zorder=6)

# north arrow, scale bar (500 km) and the headline, in the empty corners of the window
pg.annotate('', xy=(PW - 0.6, WIN_T - 0.12), xytext=(PW - 0.6, WIN_T - 0.62), zorder=9, arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14))
T(PW - 0.6, WIN_T - 0.7, 'N', ha='center', va='top', fontsize=10)
sb = 500.0 / S_KM
sx, sy = PW - 0.6 - sb, WIN_B + 0.4
pg.plot([sx, sx + sb], [sy, sy], color=INK, lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sx, sx + sb):
    pg.plot([xx, xx], [sy - 0.07, sy + 0.07], color=INK, lw=1.2, zorder=9)
T(sx + sb / 2, sy + 0.2, '500 km', fontsize=9.5, ha='center', va='bottom', path_effects=HALO)
BXN, BYN = 6.7, WIN_B + 1.35
T(BXN, BYN + 0.6, f'{n_poet} of {n_map}', fontsize=48, fontweight='bold', color=PAL['ochre_text'])
T(BXN, BYN - 0.02, 'are poets, with no singing or music', fontsize=12, path_effects=HALO)
T(BXN, BYN - 0.3, 'occupation listed on Wikidata', fontsize=12, path_effects=HALO)

# ---------------------------------------------------------------- title band, legend band and notes
rect(0, PH * (1 - TOP), PW, PH * TOP, PAL['band'], z=12)
pg.plot([0, PW], [PH * (1 - TOP)] * 2, color=PAL['rule'], lw=1.0, zorder=13)
T(PW / 2, PH * (1 - 0.0286), f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
T(PW / 2, PH * (1 - 0.068), 'W H E R E   S O M A L I   V O I C E S   W E R E   B O R N', ha='center', fontsize=21, fontweight='bold', zorder=13)
rect(0, 0, PW, PH * BOT, PAL['band'], z=12)
pg.plot([0, PW], [PH * BOT] * 2, color=PAL['rule'], lw=1.0, zorder=13)
yA = PH * BOT
T(0.63, yA - 0.21, f'PEOPLE ON WIKIDATA WITH A RECORDED BIRTHPLACE IN A SOMALI TOWN  ·  {n_map} NAMED, OF {n_all} WITH ANY RECORDED BIRTHPLACE', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=13)
yL = yA - 0.55
pg.scatter([0.78], [yL], s=34, color=CLS_COL['sound'], zorder=13, linewidths=0)
T(1.0, yL, f'singer, musician, composer or Quran reciter ({n_sound})', fontsize=9.4, zorder=13)
pg.scatter([5.2], [yL], s=34, color=CLS_COL['poet'], zorder=13, linewidths=0)
T(5.42, yL, f'poet, with no such occupation listed ({n_poet})', fontsize=9.4, zorder=13)
pg.scatter([9.0], [yL], s=14 + 16 * 1, color=INK, zorder=13, linewidths=0); pg.scatter([9.2], [yL], s=14 + 16 * 4, color=INK, zorder=13, linewidths=0); pg.scatter([9.5], [yL], s=14 + 16 * 9, color=INK, zorder=13, linewidths=0)
T(9.75, yL, 'people born there', fontsize=9.4, zorder=13)
nm = pj['not_mapped']
abroad = sum(v for k, v in nm.items() if k.startswith('abroad'))
notes = (
    f"Source: Wikidata (queried 11 November 2026): people with Somali or Somaliland citizenship and an occupation that is a kind of musician, singer, composer, conductor, rapper or poet. {n_all} of them have a birthplace with coordinates; "
    f"{n_map} were born in a Somali town and are named here. Not mapped: {nm['Somalia (country only)']} whose birthplace is only \"Somalia\", {nm['Somaliland (state only)'] + nm['Puntland (state only)'] + nm['Mudug (region only)'] + nm['Sahil (region only)']} with only a state or region, "
    f"{nm['Gobalka Gabiley (region, point is not the town)']} with a region whose point is not the town, {nm['Bannaanka Dabagorayaale (a plain)']} with a plain, {abroad} born abroad, and {pj['unnamed_on_wikidata']} with no name on Wikidata.",
    "This is who has a Wikidata entry, not a count of all Somali singers, musicians or poets; who gets an entry depends on who is written about online. The place is the birthplace, not where the person worked. Only citizens of Somalia or Somaliland are included: "
    "people of Somali origin with another citizenship are not.",
    "Coastline: OpenStreetMap contributors (ODbL); no borders are drawn. Wikidata structured data is released under CC0.",
    "Not checked: the occupations and birthplaces against other sources, the spelling of names, and display on LinkedIn and Facebook.",
)
yy = 1.42
for txt_ in notes:
    for line in textwrap.wrap(txt_, 198):
        T(0.63, yy, line, fontsize=7.3, color=PAL['muted'], zorder=13); yy -= 0.14
    yy -= 0.045
assert yy > 0.03, yy
fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Somali_Voices_People.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['birthplace', 'name', 'class', 'wikidata_occupations'])
    for p in places:
        for t in p['people']:
            w.writerow([p['place'], t['name'], t['class'], '; '.join(t['occupations'])])
(OUTPUT / 'Somali_Voices_Key_numbers.json').write_text(json.dumps(dict(
    people_with_birthplace=n_all, people_mapped=n_map, towns=len(places), sound=n_sound, poet_only=n_poet, mapped_by_town={p['place']: len(p['people']) for p in places},
    not_mapped=nm, unnamed_on_wikidata=pj['unnamed_on_wikidata'], km_per_inch=S_KM, projection=log['projection']), indent=2, ensure_ascii=False), encoding='utf-8')
