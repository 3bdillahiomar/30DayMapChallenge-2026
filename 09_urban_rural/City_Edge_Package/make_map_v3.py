"""#30DayMapChallenge 2026 | Day 9: Urban-rural | Where does the city end? Version 3: version 2 (Hargeisa, Burco, Borama), recoloured.

Hargeisa, Borama and Burco at one scale. Each circle reaches 12 km from the middle of the city's buildings; cells are 100 m and show how many buildings stand in each hectare.
Solid ring: half of the buildings are inside. Dashed ring: the edge of the city, 99 in 100 of the city's buildings inside (the city = the largest group of buildings linked within 150 m).
The chart shows the share of buildings within a distance of the centre; the table compares the three cities.

Reads data/ (made by prepare_data.py and prepare_data_v2.py): hargeisa.npz, borama.npz and burao.npz. No downloads. Needs only numpy and matplotlib.
Writes outputs/City_Edge_Day09_UrbanRural_v3.png and City_Edge_Key_numbers_v3.json; stops if the numbers or the two CSVs of version 2 differ. The files of versions 1 and 2 are not touched.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).

Version 3 changes colours only: a light cream page with navy, ochre, teal and purple (picked from a friend's two sample maps; the same palette as Day 7 and Day 8 version 2). Data, method, layout and
text are those of version 2, so every number is the same; the script checks this against version 2's CSVs and key-numbers file and does not rewrite them.
"""
import csv, io, json, math, os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Ellipse, Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'City_Edge_Day09_UrbanRural_v3'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
DAY, PROMPT = '09', 'URBAN-RURAL'
R_M, CELL_M, KM_PER_IN = 12000.0, 100.0, 6.8
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C (darker 9A6400 for small text), teal 1E788A, purple 5A369C, stone C6C3B4, grey-brown 96907E.
# 'muted' is the sample's grey-brown made darker so small notes reach a contrast of 4.8:1 on the land cream and 5.5:1 on the page cream. The density ramp is evenly spaced in lightness from the sample's stone to its navy.
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', disc='#FBF8F1')
INK = PAL['ink']
CITY_COL = {'Hargeisa': '#C68A0C', 'Borama': '#1E788A', 'Burco': '#5A3696'}                                                                    # ochre, teal, purple: a city keeps its hue family from versions 1 and 2
CITY_TXT = {'Hargeisa': '#9A6400', 'Borama': '#1E788A', 'Burco': '#5A3696'}                                                                    # the same hues for text; ochre is made darker so small text can be read
HEAT = ['#C6C3B4', '#979992', '#6B7272', '#414C53', '#182A36']                                                                                 # 1-2, 3-7, 8-19, 20-39, 40+ buildings per hectare: stone to navy, the denser the darker
HEAT_LABEL = ['1–2', '3–7', '8–19', '20–39', '40+']
HEAT_LO = [1, 3, 8, 20, 40]
KMS = (1, 2, 5, 10)

# ---------------------------------------------------------------- data and numbers
FILE_OF = {'Hargeisa': 'hargeisa', 'Borama': 'borama', 'Burco': 'burao'}                 # the data files keep the spelling of the GHSL layer (Burao); the map says Burco
raw = {}
for name, stem in FILE_OF.items():
    z = np.load(DATA / f'{stem}.npz')
    raw[name] = {k: z[k] for k in z.files}
stats = {}
for name, z in raw.items():
    cx, cy, c, city = z['cx'], z['cy'], z['centre'], z['city']
    d = np.hypot(cx - c[0], cy - c[1]); m = d <= R_M
    assert d[city].max() < R_M, f'{name}: the city reaches beyond the circle'
    dm = d[m]
    # alternative centre: the middle of the densest 500 m square
    H, xe, ye = np.histogram2d(cx, cy, bins=[np.arange(cx.min(), cx.max() + 500, 500), np.arange(cy.min(), cy.max() + 500, 500)])
    i, j = np.unravel_index(H.argmax(), H.shape); alt = np.array([(xe[i] + xe[i + 1]) / 2, (ye[j] + ye[j + 1]) / 2])
    d_alt = np.hypot(cx - alt[0], cy - alt[1])
    s = dict(n_all=len(cx), n_R=int(m.sum()), n_city=int(city.sum()), centre=c, d=d, m=m,
             p25=float(np.quantile(dm, .25)), p50=float(np.quantile(dm, .5)), p75=float(np.quantile(dm, .75)), p90=float(np.quantile(dm, .9)),
             city_p50=float(np.quantile(d[city], .5)), city_p99=float(np.quantile(d[city], .99)), city_max=float(d[city].max()),
             outside_city_pct=100 * float(1 - city[m].mean()), share={k: 100 * float((dm <= k * 1000).mean()) for k in (1, 2, 3, 5, 8, 10)},
             alt_centre_offset_m=float(np.hypot(*(alt - c))), alt_p50=float(np.quantile(d_alt[d_alt <= R_M], .5)),
             p50_by_R={r: float(np.quantile(d[d <= r * 1000], .5)) for r in (8, 10, 12, 14)},
             link={l: dict(n_city=int(z[f'city_l{l}'].sum()), p99=float(np.quantile(d[z[f'city_l{l}']], .99))) for l in (100, 250)})
    stats[name] = s
order = sorted(stats, key=lambda n: -stats[n]['p50'])                                  # widest city first
assert len(order) == 3
for n_ in order:
    stats[n_]['col'] = CITY_COL[n_]
    s = stats[n_]
    print(f"{n_}: {s['n_R']:,} buildings within 12 km, city {s['n_city']:,}; half within {s['p50']/1000:.2f} km (R=8/10/12/14: {[round(v/1000,2) for v in s['p50_by_R'].values()]}); "
          f"city edge (99%) {s['city_p99']/1000:.2f} km (link 100/250 m: {s['link'][100]['p99']/1000:.2f}/{s['link'][250]['p99']/1000:.2f}); outside the city {s['outside_city_pct']:.0f}%; "
          f"shares {[round(s['share'][k]) for k in (1,2,3,5,8,10)]}; densest-square centre {s['alt_centre_offset_m']:.0f} m away: half within {s['alt_p50']/1000:.2f} km")
wide, tight = order[0], order[-1]

# ---------------------------------------------------------------- the page
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.19
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
D_IN = 2 * R_M / 1000 / KM_PER_IN
DISC_Y = 10.30
XC = [0.3 + D_IN / 2, PW / 2, PW - 0.3 - D_IN / 2]
HALO = [pe.withStroke(linewidth=3, foreground=PAL['band'])]
HALO_S = [pe.withStroke(linewidth=2.2, foreground=PAL['band'])]
hexrgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
nb = int(2 * R_M / CELL_M)
cells_by_city = {}
for k_, name in enumerate(order):
    s = stats[name]; z = raw[name]; c = s['centre']
    axd = fig.add_axes([(XC[k_] - D_IN / 2) / PW, (DISC_Y - D_IN / 2) / PH, D_IN / PW, D_IN / PH], facecolor='none')
    axd.set_xlim(c[0] - R_M, c[0] + R_M); axd.set_ylim(c[1] - R_M, c[1] + R_M); axd.set_aspect('equal'); axd.set_axis_off()
    axd.add_patch(Circle((c[0], c[1]), R_M, fc=PAL['disc'], ec=PAL['rule'], lw=1.0, zorder=0))
    xe = c[0] - R_M + CELL_M * np.arange(nb + 1); ye = c[1] - R_M + CELL_M * np.arange(nb + 1)
    cnt = np.histogram2d(z['cx'], z['cy'], bins=[xe, ye])[0].T                          # rows = north, columns = east; buildings per 100 m cell (= per hectare)
    gx, gy = (xe[:-1] + xe[1:]) / 2, (ye[:-1] + ye[1:]) / 2
    inside = np.hypot(gx[None, :] - c[0], gy[:, None] - c[1]) <= R_M
    rgba = np.zeros((nb, nb, 4))
    for lo, colr in zip(HEAT_LO, HEAT):
        rgba[(cnt >= lo) & inside] = [*hexrgb(colr), 1.0]
    cells_by_city[name] = dict(cells_with_buildings=int(((cnt >= 1) & inside).sum()), densest_cell=int(cnt[inside].max()), cells_40_plus=int(((cnt >= 40) & inside).sum()))
    axd.imshow(rgba, extent=(xe[0], xe[-1], ye[0], ye[-1]), origin='lower', interpolation='nearest', zorder=1)
    for r_km in (2, 5, 10):
        axd.add_patch(Circle((c[0], c[1]), r_km * 1000, fc='none', ec=INK, lw=0.8, ls=':', alpha=0.4, zorder=3))
        a = math.radians(48)
        axd.text(c[0] + r_km * 1000 * math.cos(a), c[1] + r_km * 1000 * math.sin(a), f'{r_km} km', color=INK, fontsize=7.2, ha='center', va='center', zorder=6, path_effects=HALO_S)
    axd.add_patch(Circle((c[0], c[1]), s['city_p99'], fc='none', ec=s['col'], lw=1.9, ls=(0, (4, 2.6)), zorder=4, path_effects=[pe.Stroke(linewidth=3.6, foreground=PAL['band']), pe.Normal()]))
    axd.add_patch(Circle((c[0], c[1]), s['p50'], fc='none', ec=s['col'], lw=2.6, zorder=5, path_effects=[pe.Stroke(linewidth=4.6, foreground=PAL['band']), pe.Normal()]))
    axd.plot([c[0]], [c[1]], marker='+', color=INK, ms=7, mew=1.4, zorder=7, path_effects=[pe.Stroke(linewidth=3.2, foreground=PAL['band']), pe.Normal()])
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1); page.set_zorder(5)
TA = page.transAxes
px = lambda xin: xin / PW
py = lambda yin: yin / PH
def txt(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 9)
    page.text(px(x), py(y), s, transform=TA, **kw)
def panel(x, y, w, h):
    page.add_patch(Rectangle((px(x), py(y)), w / PW, h / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9, alpha=0.97, zorder=8))
# captions under the circles
for k_, name in enumerate(order):
    s = stats[name]; x = XC[k_]; y0 = DISC_Y - D_IN / 2 - 0.30
    txt(x, y0, name.upper(), fontsize=14.5, fontweight='bold', ha='center', color=CITY_TXT[name])
    txt(x, y0 - 0.30, f"half of the buildings within {s['p50'] / 1000:.1f} km", fontsize=10.6, ha='center')
    txt(x, y0 - 0.55, f"edge of the city at {s['city_p99'] / 1000:.1f} km", fontsize=10.6, ha='center')
    txt(x, y0 - 0.80, f"{s['n_R']:,} buildings within 12 km", fontsize=8.8, ha='center', color=PAL['muted'])
# north arrow
page.annotate('', xy=(px(0.6), py(WIN_T - 0.12)), xytext=(px(0.6), py(WIN_T - 0.62)), xycoords=TA, textcoords=TA, zorder=9,
              arrowprops=dict(arrowstyle='-|>', color=INK, lw=1.4, mutation_scale=14, path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['band']), pe.Normal()]))
txt(0.6, WIN_T - 0.7, 'N', ha='center', va='top', fontsize=10)

# chart: share of buildings within a distance
CPX, CPY, CPW, CPH = 0.3, 2.95, 7.55, 4.15
panel(CPX, CPY, CPW, CPH)
txt(CPX + 0.2, CPY + CPH - 0.24, 'SHARE OF BUILDINGS WITHIN A DISTANCE OF THE CENTRE', fontsize=8.2, fontweight='bold', color=PAL['teal'])
txt(CPX + 0.2, CPY + CPH - 0.50, '● half of the buildings      ◇ edge of the city (99 in 100 of its buildings)', fontsize=8.4, color=PAL['muted'])
axc = fig.add_axes([(CPX + 0.78) / PW, (CPY + 0.55) / PH, (CPW - 1.05) / PW, (CPH - 1.35) / PH], facecolor=PAL['band']); axc.set_zorder(10)
xs = np.linspace(0, R_M, 241)
handles = []
for name in order:
    s = stats[name]; dm = np.sort(s['d'][s['m']])
    curve = 100 * np.searchsorted(dm, xs, side='right') / len(dm)
    axc.plot(xs / 1000, curve, color=s['col'], lw=2.4, zorder=4)
    axc.plot([s['p50'] / 1000], [50], 'o', color=s['col'], mec='white', mew=1.2, ms=7, zorder=6)
    at_edge = 100 * float((dm <= s['city_p99']).mean())
    axc.plot([s['city_p99'] / 1000], [at_edge], 'D', mfc=PAL['band'], mec=s['col'], mew=1.8, ms=6.5, zorder=6)
    handles.append(Line2D([0], [0], color=s['col'], lw=2.4, label=f"{name}: half within {s['p50'] / 1000:.1f} km, edge at {s['city_p99'] / 1000:.1f} km"))
    s['share_at_edge'] = at_edge
axc.axhline(50, color=INK, lw=0.7, ls=':', alpha=0.35, zorder=2)
axc.set_xlim(0, 12); axc.set_ylim(0, 102); axc.set_xticks([0, 2, 4, 6, 8, 10, 12]); axc.set_yticks([0, 25, 50, 75, 100]); axc.set_yticklabels(['0', '25', '50', '75', '100%'])
axc.tick_params(colors=PAL['muted'], labelsize=8, length=2.5)
axc.set_xlabel('distance from the centre (km)', color=PAL['muted'], fontsize=8.4, labelpad=3)
axc.legend(handles=handles, loc='lower right', fontsize=8.2, frameon=False, labelcolor=INK, handlelength=1.5, borderaxespad=0.6)
for sp in axc.spines.values():
    sp.set_edgecolor(PAL['rule'])

# table
TPX, TPW = CPX + CPW + 0.2, PW - 0.3 - (CPX + CPW + 0.2)
panel(TPX, CPY, TPW, CPH)
txt(TPX + 0.2, CPY + CPH - 0.24, 'SHARE OF BUILDINGS', fontsize=8.2, fontweight='bold', color=PAL['teal'])
COLW = 0.80; LBLW = TPW - 0.15 - 3 * COLW - 0.15
for j, name in enumerate(order):
    txt(TPX + 0.15 + LBLW + COLW * j + COLW / 2, CPY + CPH - 0.62, name, fontsize=8.8, fontweight='bold', ha='center', color=CITY_TXT[name])
rows = [(f'within {k} km', [stats[n]['share'][k] for n in order]) for k in KMS] + [('outside the city', [stats[n]['outside_city_pct'] for n in order])]
for i, (lab, vals) in enumerate(rows):
    y = CPY + CPH - 1.05 - 0.50 * i
    if i == len(rows) - 1:
        page.plot([px(TPX + 0.15), px(TPX + TPW - 0.15)], [py(y + 0.25)] * 2, transform=TA, color=PAL['rule'], lw=0.9, zorder=9)
    txt(TPX + 0.15, y, lab, fontsize=9.4)
    for j, v in enumerate(vals):
        txt(TPX + 0.15 + LBLW + COLW * j + COLW / 2, y, f'{v:.0f}%', fontsize=13, fontweight='bold', ha='center', color=INK)
for k_, lt in enumerate(("Of all buildings within 12 km of the centre.", "'Outside the city' = not in the main group of", "buildings linked within 150 m: villages and", "scattered homes.")):
    txt(TPX + 0.15, CPY + 0.72 - 0.19 * k_, lt, fontsize=8.0, color=PAL['muted'])

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.020, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.057, 'W H E R E   D O E S   T H E   C I T Y   E N D ?', transform=TA, ha='center', va='center', fontsize=28, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.087, f"Half of {order[0]}'s buildings are within {stats[order[0]]['p50'] / 1000:.1f} km of the centre; in {order[1]}, {stats[order[1]]['p50'] / 1000:.1f} km; in {order[2]}, {stats[order[2]]['p50'] / 1000:.1f} km.",
          transform=TA, ha='center', va='center', fontsize=14.5, color=PAL['muted'], zorder=13)

# legend + notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.045, BOT - 0.015, 'THREE CITIES AT ONE SCALE  ·  EVERY CIRCLE REACHES 12 KM FROM THE CENTRE  ·  EACH CELL IS 100 m', transform=TA, ha='left', va='center', fontsize=8.6, fontweight='bold',
          color=PAL['teal'], zorder=13)
yA, yB = BOT - 0.0505, BOT - 0.0915
SW, SH = 0.016, 0.016 * 12 / 14
for x0_, style, lab in ((0.045, '-', 'Solid ring: half of the buildings are inside'), (0.335, (0, (4, 2.6)), "Dashed ring: the city's edge, 99 in 100 of its buildings inside"), (0.745, ':', 'Dotted rings: 2, 5 and 10 km')):
    page.add_patch(Ellipse((x0_ + SW / 2, yA), SW, SH, transform=TA, fc='none', ec=INK, lw=1.6 if style != ':' else 1.0, ls=style, zorder=13))
    page.text(x0_ + SW + 0.008, yA, lab, transform=TA, ha='left', va='center', fontsize=8.8, color=INK, zorder=13)
page.text(0.045, yB, 'Buildings per hectare (one 100 m cell):', transform=TA, ha='left', va='center', fontsize=8.8, color=INK, zorder=13)
for k_, (colr, lab) in enumerate(zip(HEAT, HEAT_LABEL)):
    x0_ = 0.315 + 0.075 * k_
    page.add_patch(Rectangle((x0_, yB - SH / 2), SW, SH, transform=TA, fc=colr, ec='none', zorder=13))
    page.text(x0_ + SW + 0.007, yB, lab, transform=TA, ha='left', va='center', fontsize=8.8, color=INK, zorder=13)
alt_txt = ', '.join(f"{stats[n]['alt_p50'] / 1000:.1f}" for n in order)
l250 = ', '.join(f"{stats[n]['link'][250]['p99'] / 1000:.1f}" for n in order)
l100 = ', '.join(f"{stats[n]['link'][100]['p99'] / 1000:.1f}" for n in order)
names3 = ', '.join(order)
notes = (
    "Buildings: Google Open Buildings v3 (machine-detected footprints, not a survey; imagery dates unknown). All three cities are cut from Google's raw tiles by the same rule; a building sits at the centre of its footprint.",
    "The centre is the middle of the city's buildings (the median position), not an official centre. Distances are straight lines; shares are of buildings, not people.",
    f"The city is the largest group of buildings linked within 150 m, and its edge depends on that rule: linked within 250 m the edge would be {l250} km, within 100 m {l100} km ({names3}).",
    f"With the densest 500 m square as the centre instead, the half-way distances become {alt_txt} km ({names3}).",
    "Not checked: the footprints against a survey or the ground, the centres against local views of where the centre is, and display on LinkedIn and Facebook.",
)
for txt_, yy in zip(notes, (0.0585, 0.0455, 0.0325, 0.0195, 0.0065)):
    page.text(0.045, yy, txt_, transform=TA, ha='left', va='center', fontsize=7.4, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables: version 2's files are not rewritten; the numbers must be the same
class Cmp:
    """Collects what would be written and compares it with version 2's file."""
    def __init__(self, path): self.path, self.buf = path, io.StringIO(newline='')
    def __enter__(self): return self.buf
    def __exit__(self, et, ev, tb):
        if et is None:
            assert self.path.read_bytes() == self.buf.getvalue().encode('utf-8'), f'{self.path.name} differs from version 2: the recolour must not change any number'
            print(f'{self.path.name} identical to version 2')
with Cmp(OUTPUT / 'City_Edge_Distances_v2.csv') as fh:
    w = csv.writer(fh)
    w.writerow(['city', 'centre_e_m_epsg32638', 'centre_n_m_epsg32638', 'buildings_within_12km', 'city_buildings', 'outside_city_pct', 'p25_km', 'half_way_p50_km', 'p75_km', 'p90_km',
                'city_p50_km', 'city_edge_p99_km', 'city_farthest_km'] + [f'share_within_{k}km_pct' for k in (1, 2, 3, 5, 8, 10)] + ['share_at_city_edge_pct'])
    for n in order:
        s = stats[n]
        w.writerow([n, round(float(s['centre'][0])), round(float(s['centre'][1])), s['n_R'], s['n_city'], f"{s['outside_city_pct']:.1f}"] + [f"{s[k] / 1000:.2f}" for k in ('p25', 'p50', 'p75', 'p90', 'city_p50', 'city_p99', 'city_max')]
                   + [f"{s['share'][k]:.1f}" for k in (1, 2, 3, 5, 8, 10)] + [f"{s['share_at_edge']:.1f}"])
with Cmp(OUTPUT / 'City_Edge_Sensitivity_v2.csv') as fh:
    w = csv.writer(fh)
    w.writerow(['city', 'half_way_km_median_centre', 'half_way_km_densest_500m_square_centre', 'densest_square_offset_m', 'half_way_km_R8', 'half_way_km_R10', 'half_way_km_R12', 'half_way_km_R14',
                'p90_km_R8', 'p90_km_R12', 'city_buildings_link100', 'city_buildings_link150', 'city_buildings_link250', 'city_edge_km_link100', 'city_edge_km_link150', 'city_edge_km_link250'])
    for n in order:
        s, d = stats[n], stats[n]['d']
        w.writerow([n, f"{s['p50'] / 1000:.2f}", f"{s['alt_p50'] / 1000:.2f}", round(s['alt_centre_offset_m'])] + [f"{s['p50_by_R'][r] / 1000:.2f}" for r in (8, 10, 12, 14)]
                   + [f"{np.quantile(d[d <= 8000], .9) / 1000:.2f}", f"{s['p90'] / 1000:.2f}", s['link'][100]['n_city'], s['n_city'], s['link'][250]['n_city'],
                      f"{s['link'][100]['p99'] / 1000:.2f}", f"{s['city_p99'] / 1000:.2f}", f"{s['link'][250]['p99'] / 1000:.2f}"])
key = dict(
    dpi=DPI, png=OUT.name, radius_km=R_M / 1000, km_per_inch=KM_PER_IN, cell_m=CELL_M, order=order, cells=cells_by_city,
    cities={n: dict(buildings_within_12km=stats[n]['n_R'], city_buildings=stats[n]['n_city'], half_way_km=round(stats[n]['p50'] / 1000, 3), city_edge_km=round(stats[n]['city_p99'] / 1000, 3),
                    outside_city_pct=round(stats[n]['outside_city_pct'], 2), share_pct={str(k): round(v, 2) for k, v in stats[n]['share'].items()},
                    densest_square_half_way_km=round(stats[n]['alt_p50'] / 1000, 3)) for n in order})
key2 = json.loads((OUTPUT / 'City_Edge_Key_numbers_v2.json').read_text(encoding='utf-8'))
assert {k: v for k, v in json.loads(json.dumps(key)).items() if k not in ('dpi', 'png')} == {k: v for k, v in key2.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 2'
print('key numbers identical to version 2')
(OUTPUT / 'City_Edge_Key_numbers_v3.json').write_text(json.dumps(dict(key, version=3, palette=dict(PAL, cities=CITY_COL, city_text=CITY_TXT, density_ramp=HEAT)), indent=2, ensure_ascii=False), encoding='utf-8')
