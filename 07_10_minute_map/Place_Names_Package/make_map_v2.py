"""#30DayMapChallenge 2026 | Day 7: 10-minute map | Where the names gather. Version 2: the same map, recoloured.

A deliberately small map: one table (the GeoNames gazetteer for the region, 17,538 records), one script, no basemap, no borders. Every place is a dot,
so the shape of the Horn appears from the places alone; five words that recur in the names are picked out in colour. The type next to each word is
GeoNames' own label for the places that contain it, counted here, not a translation.

Run with:  python -I make_map.py     (-I: the downloaded file is untrusted data, so Python ignores the current directory)
Reads downloads/geonames_txt/SO.txt. Writes outputs/Place_Names_Day07_10MinuteMap_v2.png and Place_Names_Key_numbers_v2.json; stops if Place_Names_Stats.csv or the key numbers differ from version 1.
No network. Needs only numpy and matplotlib. Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).

Version 2 changes colours only: a light cream page with navy, ochre, teal, terracotta and purple (picked from a friend's two sample maps; the same palette as Day 8 version 2). Data, method, layout and
text are those of version 1, so every number is the same; the script checks this against version 1's files and does not rewrite them.
"""
import csv, io, json, math, os, re
from collections import Counter
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
SRC, OUTPUT = ROOT / 'downloads' / 'geonames_txt' / 'SO.txt', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Place_Names_Day07_10MinuteMap_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
OUT_STATS, OUT_KEY = OUTPUT / 'Place_Names_Stats.csv', OUTPUT / 'Place_Names_Key_numbers.json'                  # version 1's files: read and compared, never written
OUT_KEY2 = OUTPUT / 'Place_Names_Key_numbers_v2.json'

DAY, PROMPT = '07', '10-MINUTE MAP'
# light palette read from two sample maps: page cream FBF8F1, land cream F0E9DF, navy ink 182A36, ochre C68A0C, teal 1E788A, terracotta C05436, purple 5A369C, stone C6C3B4, grey-brown 96907E, sea E2EAEC.
# 'muted' is the sample's grey-brown made darker, and 'amber_text' / 'amber_small' are the sample's ochre made darker, so text reaches a contrast of 4.5:1 or more on the cream page.
PAL = dict(bg='#FBF8F1', band='#FBF8F1', ink='#182A36', muted='#6F6A5B', teal='#1E788A', rule='#D8CFBC', grey='#C6C3B4')
INK = PAL['ink']
WINDOW = (-2.0, 12.5, 40.5, 51.6)                                  # lat min, lat max, lon min, lon max: records outside are left out
FAMILIES = [                                                       # label, words that count (old and new spellings), colour
    ('Ceel / El', ('ceel', 'el'), '#1E788A'),
    ('Buur / Bur / Buuraha', ('buur', 'bur', 'buuraha'), '#C68A0C'),
    ('Uadi', ('uadi',), '#C05436'),
    ('Buulo / Bulo', ('buulo', 'bulo'), '#5A3696'),
    ('Bannaanka', ('bannaanka',), '#182A36'),
]
TYPE_LABEL = {'WAD': 'wadis', 'PLN': 'plains', 'MT': 'hills and mountains', 'MTS': 'hills and mountains', 'HLL': 'hills and mountains', 'HLLS': 'hills and mountains',
              'RDGE': 'hills and mountains', 'PPL': 'settlements', 'PPLL': 'settlements', 'WLL': 'wells', 'WTRH': 'water holes', 'LCTY': 'localities',
              'STM': 'streams', 'AREA': 'areas', 'SPNG': 'springs'}                                           # GeoNames feature codes, grouped for the legend

# ---------------------------------------------------------------- data
rows, outside = [], []
for line in open(SRC, encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    rec = dict(id=f[0], name=(f[2] or f[1]).lower(), lat=float(f[4]), lon=float(f[5]), code=f[7])
    (rows if WINDOW[0] <= rec['lat'] <= WINDOW[1] and WINDOW[2] <= rec['lon'] <= WINDOW[3] else outside).append(rec)
N = len(rows)
lat, lon = np.array([r['lat'] for r in rows]), np.array([r['lon'] for r in rows])
tokens = [set(t for t in re.split(r"[\s\-']+", r['name']) if t) for r in rows]
member = {}
stats = []
claimed = np.zeros(N, int)                                          # a place goes to the first family whose word it contains
for k, (label, words, colour) in enumerate(FAMILIES):
    m = np.array([bool(t & set(words)) and claimed[i] == 0 for i, t in enumerate(tokens)])
    claimed[m] = k + 1
    types = Counter(TYPE_LABEL.get(rows[i]['code'], rows[i]['code']) for i in np.flatnonzero(m))
    top = types.most_common(2)
    stats.append(dict(family=label, places=int(m.sum()), top_types=[(c, round(100 * n / m.sum())) for c, n in top],
                      lat_median=round(float(np.median(lat[m])), 1), lon_median=round(float(np.median(lon[m])), 1)))
    member[k] = m
n_coloured = int((claimed > 0).sum())
print(f'{N:,} places in the window ({len(outside)} outside left out: {[(o["name"], o["lat"], o["lon"]) for o in outside]}); coloured {n_coloured:,}')
for s in stats:
    print(' ', s)

# ---------------------------------------------------------------- page, frame
PW, PH = 12.0, 14.0
TOP, BOT = 0.105, 0.165
WIN_B, WIN_T = PH * BOT, PH * (1 - TOP)
C5 = math.cos(math.radians(5.0))
x_of = lambda lo: (lo - 46.2) * C5                                   # plate carree scaled by cos 5 degrees, in degrees of latitude
Y0_, Y1_ = -2.0, 12.3
H_U = Y1_ - Y0_
W_U = H_U * PW / (WIN_T - WIN_B)
X0_ = x_of(41.0) - 4.4
XLIM, YLIM = (X0_, X0_ + W_U), (Y0_, Y1_)

plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['bg'])
page = fig.add_axes([0, 0, 1, 1]); page.set_axis_off(); page.set_xlim(0, 1); page.set_ylim(0, 1)
TA = page.transAxes
axm = fig.add_axes([0, WIN_B / PH, 1, (WIN_T - WIN_B) / PH], facecolor=PAL['bg'])
axm.set_xlim(*XLIM); axm.set_ylim(*YLIM); axm.set_aspect('equal'); axm.set_axis_off()
rest = claimed == 0
axm.scatter(x_of(lon[rest]), lat[rest], s=1.6, c=PAL['grey'], lw=0, alpha=0.85, zorder=2)
for k, (label, words, colour) in enumerate(FAMILIES):
    m = member[k]
    axm.scatter(x_of(lon[m]), lat[m], s=9, c=colour, lw=0, alpha=0.95, zorder=3 + k * 0.1)

# legend, left side (empty ground in this frame)
LX, LY = 0.35, 7.4                                                     # inches: the empty ground left of the northern half of the land
lg_h = 0.62 * len(FAMILIES) + 0.62
pg_x = (x_of(lon) - XLIM[0]) / (XLIM[1] - XLIM[0]) * PW                  # every place's position on the page, inches
pg_y = WIN_B + (lat - YLIM[0]) / (YLIM[1] - YLIM[0]) * (WIN_T - WIN_B)
n_under_legend = int(((pg_x >= 0.2) & (pg_x <= 4.2) & (pg_y >= LY - 0.12) & (pg_y <= LY + lg_h)).sum())
page.add_patch(Rectangle((0.2 / PW, (LY - 0.12) / PH), 4.0 / PW, (lg_h + 0.12) / PH, transform=TA, fc=PAL['band'], ec=PAL['rule'], lw=0.9, alpha=0.93, zorder=5))
page.text(LX / PW, (LY + lg_h - 0.12) / PH, 'WORDS THAT RECUR IN THE NAMES', transform=TA, ha='left', va='top', fontsize=8.6, fontweight='bold', color=PAL['teal'], zorder=6)
for k, (label, words, colour) in reversed(list(enumerate(FAMILIES))):
    yy = LY + 0.62 * (len(FAMILIES) - 1 - k) + 0.62
    page.scatter([(LX + 0.09) / PW], [(yy + 0.05) / PH], s=48, c=colour, lw=0, transform=TA, zorder=6)
    page.text((LX + 0.32) / PW, (yy + 0.14) / PH, label, transform=TA, ha='left', va='center', fontsize=11.5, color=INK, zorder=6)
    s = stats[k]
    tt = ', '.join(f'{p}% {t}' for t, p in s['top_types'])
    page.text((LX + 0.32) / PW, (yy - 0.12) / PH, f"{s['places']:,} places  ·  {tt}", transform=TA, ha='left', va='center', fontsize=8.6, color=PAL['muted'], zorder=6)
page.scatter([(LX + 0.09) / PW], [(LY + 0.05) / PH], s=14, c=PAL['grey'], lw=0, transform=TA, zorder=6)
page.text((LX + 0.32) / PW, (LY + 0.05) / PH, f'{N - n_coloured:,} other places', transform=TA, ha='left', va='center', fontsize=9.6, color=PAL['muted'], zorder=6)

# title band
page.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
page.text(0.5, 1 - 0.020, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center', va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
page.text(0.5, 1 - 0.057, 'W H E R E   T H E   N A M E S   G A T H E R', transform=TA, ha='center', va='center', fontsize=31, fontweight='bold', color=PAL['ink'], zorder=13)
page.text(0.5, 1 - 0.087, f'{N:,} places, each coloured by one word in its name', transform=TA, ha='center', va='center', fontsize=14.5, color=PAL['muted'], zorder=13)

# notes band
page.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
page.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
notes = (
    'A 10-minute map: one table, one script, no basemap and no borders. Every dot is a place in the GeoNames gazetteer; the outline of the land is only the places.',
    'Old and new spellings are grouped (Ceel and El, Buur and Bur, Buulo and Bulo). The type after each word is GeoNames\' own label for those places, counted here, not a translation.',
    'Coverage is uneven and many names are older spellings, so gaps in the dots may be gaps in the record, not in the land. A place goes to the first word in the legend it contains.',
    f'DATA  GeoNames (geonames.org), CC BY 4.0  ·  {len(outside)} records far outside the region are left out  ·  {"the legend covers no place" if n_under_legend == 0 else f"the legend covers {n_under_legend} place" + ("s" if n_under_legend != 1 else "")}  ·  plate carrée scaled by cos 5°',
)
for txt, yy in zip(notes, (0.1205, 0.0975, 0.0745, 0.0515)):
    page.text(0.045, yy, txt, transform=TA, ha='left', va='center', fontsize=8.1, color=PAL['muted'], zorder=13)
page.text(0.045, 0.0245, '#30DayMapChallenge 2026  |  Day 7: 10-minute map', transform=TA, ha='left', va='center', fontsize=8.1, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=DPI, facecolor=PAL['bg'])
print('saved', OUT)

# ---------------------------------------------------------------- tables
buf = io.StringIO(newline=''); w = csv.writer(buf)
w.writerow(['word_family', 'places', 'share_of_places_pct', 'geonames_types_share_pct', 'median_lat', 'median_lon'])
for s in stats:
    w.writerow([s['family'], s['places'], f"{100 * s['places'] / N:.1f}", '; '.join(f'{t} {p}%' for t, p in s['top_types']), s['lat_median'], s['lon_median']])
w.writerow(['other places', N - n_coloured, f'{100 * (N - n_coloured) / N:.1f}', '', '', ''])
assert OUT_STATS.read_bytes() == buf.getvalue().encode('utf-8'), 'the stats table differs from version 1'
KEY = dict(dpi=DPI, png=OUT.name, records_in_file=len(rows) + len(outside), places_drawn=N, left_out=[(o['id'], o['name'], o['lat'], o['lon']) for o in outside],
           coloured=n_coloured, families=stats, window_lat_lon=WINDOW, places_under_legend=n_under_legend)
key1 = json.loads(OUT_KEY.read_text(encoding='utf-8'))
key_now = json.loads(json.dumps(KEY))
assert {k: v for k, v in key_now.items() if k not in ('dpi', 'png')} == {k: v for k, v in key1.items() if k not in ('dpi', 'png')}, 'the key numbers differ from version 1'
print('key numbers and stats table identical to version 1')
OUT_KEY2.write_text(json.dumps(dict(KEY, version=2, palette=dict(PAL, families=[(f[0], f[2]) for f in FAMILIES])), indent=2), encoding='utf-8')
