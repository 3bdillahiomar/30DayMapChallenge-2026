"""#30DayMapChallenge 2026 | Day 2: Lines | Hargeisa roads.

Reads data/hargeisa_roads.geojson (OpenStreetMap roads, EPSG:32638), draws the poster to
outputs/ and writes a per-class length table. Needs only numpy and matplotlib; no downloads.
"""
import csv, json, math
from collections import Counter
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
OUT = OUTPUT / 'Hargeisa_Roads_Day02_Lines_v1.png'
OUT_CSV = OUTPUT / 'Hargeisa_Roads_Stats.csv'

DAY, PROMPT = '02', 'LINES'          # official 2026 list: Day 2 = Lines
CITY = 'HARGEISA'

# ---------------------------------------------------------------- frame (WGS 84 / UTM 38N, metres)
# Centred slightly east of the Hargeisa urban polygon's centre (396,058 E, 1,055,636 N) so the built-up
# fabric sits mid-frame; 6:7 portrait = 3600 x 4200 px at 300 dpi, as Day 1.
CRS_EPSG = 32638
CX, CY = 397000.0, 1055636.2
W = 27000.0
H = W * 7 / 6
XLIM = (CX - W / 2, CX + W / 2)
YLIM = (CY - H / 2, CY + H / 2)
TOP, BOT = 0.115, 0.135              # title band and legend band, as fractions of the page height
VIEW = (XLIM[0], XLIM[1], YLIM[0] + H * BOT, YLIM[1] - H * TOP)   # the map window between the bands

PAL = dict(bg='#0B2436', band='#06141E', ink='#F2F5EF', muted='#8FA8B8', teal='#7DD8C8', rule='#2A4557')

# (label, OSM highway values, colour, line width pt, alpha), drawn bottom to top
CLASSES = [
    ('Tracks & paths',  {'track', 'path'},                                '#4F6F84', 0.40, 0.75),
    ('Service roads',   {'service'},                                      '#6D8EA4', 0.40, 0.75),
    ('Local streets',   {'residential', 'unclassified', 'living_street'}, '#A9C4D6', 0.55, 0.85),
    ('Planned bypass',  {'construction'},                                 '#F0836B', 1.60, 0.95),
    ('Tertiary',        {'tertiary', 'tertiary_link'},                    '#7DD8C8', 1.30, 1.0),
    ('Secondary',       {'secondary', 'secondary_link'},                  '#F4B860', 1.90, 1.0),
    ('Trunk & primary', {'trunk', 'trunk_link', 'primary', 'primary_link'}, '#F0836B', 2.60, 1.0),
]
CASED = {'Tertiary', 'Secondary', 'Trunk & primary'}
# OSM tags the planned ring-road route highway=construction ("Planned Route for Hargeysa Bypass Road").
# It is drawn dashed and left out of the built-road length and counts.
PLANNED = 'Planned bypass'

# Junctions where two differently named OSM roads share a node (found from the data, not invented).
# OSM spells some roads several ways ("Road NO.1", "Road Number 1"); display names are tidied here.
# label, x, y (UTM 38N), label offset in points, horizontal alignment
JUNCTIONS = [
    ('Hargeisa-Ina Guuxaa Highway', 'Hargeisa-Baligubadle Highway', 397170, 1050119, (30, -24), 'left'),
    ('M.Mooge Road',               'Hargeisa-Burao Highway',        401897, 1053067, (28, 26),  'left'),
    ('Road No. 1',                 'Wadada 150 Ka',                 391579, 1058950, (-78, -38), 'right'),
    ('Road No. 2',                 'Hero Awr Road',                 397608, 1057257, (34, 36),  'left'),
    ('Road No. 1',                 'Ciro Road',                     395858, 1056889, (30, -46), 'left'),
    ('Road No. 1',                 'Hero Awr Road',                 393642, 1057433, (-34, -34), 'right'),
    ('Cabaaye Road',               'Wadada 150 Ka',                 397420, 1059338, (32, 32),  'left'),
]

# ---------------------------------------------------------------- data + checks
gj = json.loads((DATA / 'hargeisa_roads.geojson').read_text())
assert str(CRS_EPSG) in json.dumps(gj['crs']), gj.get('crs')
feats = gj['features']
assert all(f['geometry']['type'] == 'LineString' for f in feats)
ids = [f['properties']['id'] for f in feats]
assert len(set(ids)) == len(ids) and None not in ids, 'duplicate or null OSM ids'

hw_to_class = {hw: c[0] for c in CLASSES for hw in c[1]}
unassigned = Counter(f['properties']['highway'] for f in feats if f['properties']['highway'] not in hw_to_class)
assert not unassigned, f'highway values with no class: {dict(unassigned)}'

geoms = [np.asarray(f['geometry']['coordinates'])[:, :2] for f in feats]
cls_of = [hw_to_class[f['properties']['highway']] for f in feats]

def clipped_length(xy, xmin, xmax, ymin, ymax):
    """Length (m) of a polyline inside a rectangle (Liang-Barsky, per segment)."""
    p0, d = xy[:-1], np.diff(xy, axis=0)
    t0, t1 = np.zeros(len(d)), np.ones(len(d))
    ok = np.ones(len(d), bool)
    for pk, qk in ((-d[:, 0], p0[:, 0] - xmin), (d[:, 0], xmax - p0[:, 0]),
                   (-d[:, 1], p0[:, 1] - ymin), (d[:, 1], ymax - p0[:, 1])):
        ok &= ~((pk == 0) & (qk < 0))
        with np.errstate(divide='ignore', invalid='ignore'):
            r = qk / pk
        t0 = np.where(pk < 0, np.maximum(t0, r), t0)
        t1 = np.where(pk > 0, np.minimum(t1, r), t1)
    ok &= t0 < t1
    return float((np.hypot(d[:, 0], d[:, 1]) * np.clip(t1 - t0, 0, None))[ok].sum())

km = Counter()
n_seg = Counter()
n_named = Counter()
for f, g, c in zip(feats, geoms, cls_of):
    L = clipped_length(g, *VIEW)
    if L > 0:
        km[c] += L / 1000
        n_seg[c] += 1
        n_named[c] += bool((f['properties'].get('name') or '').strip())
BUILT = [c[0] for c in CLASSES if c[0] != PLANNED]
total_km = sum(km[c] for c in BUILT)                       # built roads only; the planned route is excluded
total_seg = sum(n_seg[c] for c in BUILT)
named_pct = 100 * sum(n_named[c] for c in BUILT) / total_seg

with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['class', 'osm_highway_values', 'counted_in_total', 'segments_in_view', 'named_segments_in_view',
                'km_in_view', 'share_of_built_km_pct'])
    for label, members, *_ in reversed(CLASSES):
        counted = label != PLANNED
        w.writerow([label, ' '.join(sorted(members)), 'yes' if counted else 'no (planned route)', n_seg[label],
                    n_named[label], f'{km[label]:.1f}', f'{100 * km[label] / total_km:.1f}' if counted else ''])
    w.writerow(['All built roads', '', '', total_seg, sum(n_named[c] for c in BUILT), f'{total_km:.1f}', '100.0'])

for jn in JUNCTIONS:
    assert VIEW[0] < jn[2] < VIEW[1] and VIEW[2] < jn[3] < VIEW[3], jn

# ---------------------------------------------------------------- draw
fig = plt.figure(figsize=(12, 14), dpi=300, facecolor=PAL['bg'])
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(*XLIM)
ax.set_ylim(*YLIM)
ax.set_aspect('equal')
ax.set_axis_off()
plt.rcParams['font.family'] = 'DejaVu Sans'
TA = ax.transAxes

for label, members, colour, lw, alpha in CLASSES:
    segs = [g for g, c in zip(geoms, cls_of) if c == label]
    if label in CASED:
        ax.add_collection(LineCollection(segs, colors=PAL['bg'], linewidths=lw + 1.8,
                                         capstyle='round', joinstyle='round', zorder=2))
    ax.add_collection(LineCollection(segs, colors=colour, linewidths=lw, alpha=alpha,
                                     linestyles=(0, (4.5, 3)) if label == PLANNED else 'solid',
                                     capstyle='butt' if label == PLANNED else 'round', joinstyle='round', zorder=3))

# label on the planned route, anchored on the line itself where it crosses x = CX - 4500 (interpolated
# along the way's own segments; the way has few vertices, so the nearest vertex would be far away)
planned_xy = next(g for g, c in zip(geoms, cls_of) if c == PLANNED)
tx, anchor = CX - 4500, None
for (xa, ya), (xb, yb) in zip(planned_xy[:-1], planned_xy[1:]):
    if xa != xb and min(xa, xb) <= tx <= max(xa, xb):
        yi = ya + (yb - ya) * (tx - xa) / (xb - xa)
        if VIEW[2] < yi < VIEW[3]:
            anchor = (tx, yi)
            break
assert anchor is not None, 'planned route does not cross the label anchor column inside the view'
px_, py_ = anchor
ax.annotate('Planned Route for\nHargeysa Bypass Road', xy=(px_, py_), xytext=(-6, 30), textcoords='offset points',
            ha='left', va='center', fontsize=8.6, color='white', linespacing=1.25, zorder=10,
            bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'),
            arrowprops=dict(arrowstyle='-', color='white', lw=0.7, alpha=0.7, shrinkA=0, shrinkB=2))

# junctions: white dot with a dark ring, name on a dark tab
for a, b, x, y, off, ha in JUNCTIONS:
    ax.scatter([x], [y], s=70, marker='o', facecolor='white', edgecolor=PAL['band'], linewidth=1.6, zorder=9)
    ax.annotate(f'{a}\n× {b}', xy=(x, y), xytext=off, textcoords='offset points', ha=ha, va='center',
                fontsize=8.6, color='white', linespacing=1.25, zorder=10,
                bbox=dict(boxstyle='square,pad=0.35', fc=PAL['band'], ec='none'),
                arrowprops=dict(arrowstyle='-', color='white', lw=0.7, alpha=0.7, shrinkA=0, shrinkB=4))

# scale bar (5 km) and north arrow, over the map window
sx, sy = XLIM[0] + W * 0.05, VIEW[2] + H * 0.022
ax.plot([sx, sx + 5000], [sy, sy], color='white', lw=2.2, solid_capstyle='butt', zorder=11,
        path_effects=[pe.Stroke(linewidth=4.4, foreground=PAL['band']), pe.Normal()])
for xx in (sx, sx + 5000):
    ax.plot([xx, xx], [sy - 280, sy + 280], color='white', lw=1.2, zorder=11,
            path_effects=[pe.Stroke(linewidth=3.2, foreground=PAL['band']), pe.Normal()])
ax.text(sx + 2500, sy + 520, '5 km', ha='center', va='bottom', fontsize=9, color='white', zorder=11,
        path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])
nx = 0.935
ax.annotate('', xy=(nx, 1 - TOP - 0.018), xytext=(nx, 1 - TOP - 0.058), xycoords=TA, zorder=11,
            arrowprops=dict(arrowstyle='-|>', color='white', lw=1.4, mutation_scale=14,
                            path_effects=[pe.Stroke(linewidth=3.4, foreground=PAL['band']), pe.Normal()]))
ax.text(nx, 1 - TOP - 0.064, 'N', transform=TA, ha='center', va='top', fontsize=10, color='white', zorder=11,
        path_effects=[pe.withStroke(linewidth=3, foreground=PAL['band'])])

# title band
ax.add_patch(Rectangle((0, 1 - TOP), 1, TOP, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [1 - TOP] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
ax.text(0.5, 1 - 0.022, f'#30DAYMAPCHALLENGE 2026  ·  DAY {DAY}  ·  {PROMPT}', transform=TA, ha='center',
        va='center', fontsize=11, fontweight='bold', color=PAL['teal'], zorder=13)
ax.text(0.5, 1 - 0.058, ' '.join(CITY), transform=TA, ha='center', va='center', fontsize=54,
        fontweight='bold', color=PAL['ink'], zorder=13)
ax.text(0.5, 1 - 0.096, f'{total_km:,.0f} km of mapped roads and tracks in view', transform=TA, ha='center',
        va='center', fontsize=15, color=PAL['muted'], zorder=13)

# legend + notes band
ax.add_patch(Rectangle((0, 0), 1, BOT, transform=TA, fc=PAL['band'], ec='none', zorder=12))
ax.plot([0, 1], [BOT] * 2, transform=TA, color=PAL['rule'], lw=1.0, zorder=13)
order = [c for c in reversed(CLASSES) if c[0] != PLANNED]   # trunk first, then the planned route last
order.insert(3, next(c for c in CLASSES if c[0] == PLANNED))
cols, rows = (0.045, 0.285, 0.525, 0.765), (BOT - 0.026, BOT - 0.060)
for i, (label, members, colour, lw, alpha) in enumerate(order):
    x0, yy = cols[i % 4], rows[i // 4]
    ax.plot([x0, x0 + 0.038], [yy, yy], transform=TA, color=colour, lw=max(lw * 1.5, 1.2),
            alpha=max(alpha, 0.85), solid_capstyle='butt' if label == PLANNED else 'round',
            linestyle=(0, (3, 2)) if label == PLANNED else 'solid', zorder=13)
    ax.text(x0 + 0.05, yy, label, transform=TA, ha='left', va='center', fontsize=11.5, color='white', zorder=13)
    sub = f'{km[label]:,.0f} km' + (' · planned, not counted' if label == PLANNED else '')
    ax.text(x0 + 0.05, yy - 0.0125, sub, transform=TA, ha='left', va='center', fontsize=9, color=PAL['muted'],
            zorder=13)
ax.text(0.045, 0.036, 'Road length is as mapped in OpenStreetMap and counts only what lies inside the map window. '
        f'Completeness varies; {named_pct:.0f}% of segments carry a name.', transform=TA, ha='left', va='center',
        fontsize=8.6, color=PAL['muted'], zorder=13)
ax.text(0.045, 0.018, 'ROADS  © OpenStreetMap contributors (ODbL)  ·  snapshot 22 June 2026  ·  '
        'WGS 84 / UTM zone 38N (EPSG:32638)  ·  Junction names from OSM, spellings tidied',
        transform=TA, ha='left', va='center', fontsize=8.0, color=PAL['muted'], zorder=13)

fig.savefig(OUT, dpi=300, facecolor=PAL['bg'])
print('saved', OUT)
print(f'segments drawn: {len(geoms)}; built segments in view: {total_seg}; built km in view: {total_km:,.1f}; named: {named_pct:.1f}%')
for label, *_ in reversed(CLASSES):
    print(f'  {label:<24}{n_seg[label]:>6} segments {km[label]:>8.1f} km')
