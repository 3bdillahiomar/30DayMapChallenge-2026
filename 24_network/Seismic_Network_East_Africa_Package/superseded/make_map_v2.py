"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers of East Africa. Version 2.

Every seismic station that five open data centres (EarthScope, GEOFON, EPOS-France, IPGP, Raspberry Shake) list in the box 23 to 52 E, 12.5 S to 18.8 N, as one dot for each site; the dot grows with the years the site was listed as listening. Terracotta: listed as operating on the day of the download
(18 November 2026); teal: ended. East Africa here: the eleven Natural Earth units that carry a name on the map (the same eleven as the Day 12 map); all eleven are drawn and labelled in one style, with the same land colour, and no unit is tinted or coloured apart. Natural Earth's boundary lines are drawn
as Natural Earth classes them: solid for plain international lines, dashed for its other classes, one weight and one tone for all. Equirectangular projection, true scale at 3 N.
Reads data/ (made by prepare_data.py and validate_stations.py): sites.csv, countries.csv, geometry.npz, seismic_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Seismic_Network_East_Africa_Day24_Network_v2.png, Seismic_Network_by_Country.csv and Seismic_Network_Key_numbers.json.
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
from matplotlib.patches import Rectangle
from matplotlib.path import Path as MPath
from matplotlib.transforms import Bbox

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
DRAFT = os.environ.get('MAP_DRAFT') == '1'                                      # a draft prints layout warnings instead of stopping
STEM = 'Seismic_Network_East_Africa_Day24_Network_v2'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, LANDC, COASTC, BORDERC, SEAC, NEIGHBOUR = PAL['ink'], PAL['band'], '#8F8872', '#9D937C', PAL['bg'], '#8C8574'

L = json.loads((DATA / 'seismic_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 10
R, LON0, LAT0 = L['projection']['radius_km'], L['projection']['lon0'], L['projection']['lat0']
W, S, E, N = L['box_lon_lat']
z = np.load(DATA / 'geometry.npz')
lxy, loff, cxy, coff, kxy, koff, khole = z['land_xy'].astype(float), z['land_off'], z['coast_xy'].astype(float), z['coast_off'], z['lake_xy'].astype(float), z['lake_off'], z['lake_hole']
bxy, boff, bcls = z['line_xy'].astype(float), z['line_off'], z['line_class']; uxy, uoff, ucode = z['unit_xy'].astype(float), z['unit_off'], z['unit_code']
sx, sy, syr, sopen, scty = z['site_x'], z['site_y'], z['site_years'], z['site_open'], z['site_country']
sites = list(csv.DictReader(open(DATA / 'sites.csv', newline='', encoding='utf-8'))); assert len(sites) == len(sx) == L['sites']
cty = {r['code']: r for r in csv.DictReader(open(DATA / 'countries.csv', newline='', encoding='utf-8'))}
UNITS, ZERO = list(L['units']), list(L['units_with_no_site'])
assert ZERO == ['SOL', 'SOM', 'SDS'] and all(int(cty[u]['sites']) == 0 for u in ZERO) and all(int(cty[u]['sites']) > 0 for u in UNITS if u not in ZERO)


def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))


# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
TOP_H = 1.35
XL, XR = proj(W, 0)[0], proj(E, 0)[0]; YB, YT = proj(0, S)[1], proj(0, N)[1]
MW = 8.7; MH = MW * (YT - YB) / (XR - XL); MX0 = (PW - MW) / 2; MY1 = PH - TOP_H - 0.10; MY0 = MY1 - MH
KM_IN = (XR - XL) / 1000 / MW
page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
pagell = lambda lon, lat: tuple(float(np.asarray(v).ravel()[0]) for v in page(*proj(np.array([lon]), np.array([lat]))))
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(SEAC); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
rings = lambda xy, off, idx=None: [xy[off[i]:off[i + 1]] for i in (range(len(off) - 1) if idx is None else idx)]
ax.add_collection(PolyCollection(rings(lxy, loff), facecolors=LANDC, edgecolors='none', linewidths=0, zorder=2))                                                                      # the land: Natural Earth's countries in the frame
ax.add_collection(PolyCollection(rings(kxy, koff, [i for i in range(len(koff) - 1) if not khole[i]]), facecolors=SEAC, edgecolors=COASTC, linewidths=0.4, zorder=2.8))               # lakes
ax.add_collection(PolyCollection(rings(kxy, koff, [i for i in range(len(koff) - 1) if khole[i]]), facecolors=LANDC, edgecolors=COASTC, linewidths=0.4, zorder=2.85))                  # islands in lakes
ax.add_collection(LineCollection(rings(cxy, coff), colors=COASTC, linewidths=0.5, zorder=2.9))                                                                                         # coast: the outline of all countries together
solid = [i for i in range(len(boff) - 1) if bcls[i] == 0]; other = [i for i in range(len(boff) - 1) if bcls[i] != 0]
ax.add_collection(LineCollection(rings(bxy, boff, solid), colors=BORDERC, linewidths=0.7, zorder=3))
ax.add_collection(LineCollection(rings(bxy, boff, other), colors=BORDERC, linewidths=0.7, linestyles=[(0, (4.5, 2.6))], zorder=3))                                                       # Natural Earth's other classes: same colour and weight, dashed
# the sites
size = lambda y: 3.0 + 24.0 * np.minimum(y, 15.0) / 15.0
ended = ~sopen
ax.scatter(sx[ended], sy[ended], s=size(syr[ended]), c=PAL['teal'], alpha=0.55, linewidths=0, zorder=6)
ax.scatter(sx[sopen], sy[sopen], s=size(syr[sopen]) + 8, c=PAL['terra'], edgecolors=INK, linewidths=0.5, zorder=7)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', INK); kw.setdefault('zorder', 11)
    return pg.text(x, y, s, **kw)
halo = lambda lw=2.6, fc=PAL['band']: [pe.withStroke(linewidth=lw, foreground=fc, alpha=0.92)]

# ---------------------------------------------------------------- labels: the eleven units, all in one style; names only for neighbours
rnd = fig.canvas.get_renderer()
poly_page = {}                                                                      # each unit's polygons in page inches
for i in range(len(uoff) - 1):
    xx, yy_ = page(uxy[uoff[i]:uoff[i + 1], 0], uxy[uoff[i]:uoff[i + 1], 1]); poly_page.setdefault(str(ucode[i]), []).append(MPath(np.column_stack([xx, yy_])))
def inside(code, pts): return np.any([p.contains_points(pts) for p in poly_page[code]], axis=0)
lake_page = []                                                                      # the lakes (not their islands) in page inches: a label should not lie across a shore
for i in range(len(koff) - 1):
    if not khole[i]: xx, yy_ = page(kxy[koff[i]:koff[i + 1], 0], kxy[koff[i]:koff[i + 1], 1]); lake_page.append(MPath(np.column_stack([xx, yy_])))
def in_lake(pts): return np.any([p.contains_points(pts) for p in lake_page], axis=0)
def tsize(txt, **kw):
    t = pg.text(0, 0, txt, **kw); bb = t.get_window_extent(rnd); t.remove(); return bb.width / DPI, bb.height / DPI
dpx, dpy = page(sx, sy); dweight = np.where(sopen, 3.0, 1.0)                        # a big terracotta dot costs more to cover than a small teal one
KX = MX0 + MW - 2.55; KT = MY0 + 2.75; DY = 0.235
key_box = (KX - 0.10, MY0 + 2.75 - 8.6 * DY - 0.15, KX + 2.45, KT + 0.15)
labels, unit_labels, boxes = [], [], []
overlap = lambda a_, b_: not (a_[2] <= b_[0] or b_[2] <= a_[0] or a_[3] <= b_[1] or b_[3] <= a_[1])
M_ = 0.03                                                                           # margin round a label
def unit_text(code):
    n_sites = int(cty[code]['sites']); return L['units'][code].upper(), ('none listed' if n_sites == 0 else f"{float(cty[code]['station_years']):,.0f} station-years"), n_sites
def label_boxes(px, py, w1, h1, w2, h2):
    return (px - w1 / 2 - M_, py + 0.09 - h1 / 2 - M_, px + w1 / 2 + M_, py + 0.09 + h1 / 2 + M_), (px - w2 / 2 - M_, py - 0.10 - h2 / 2 - M_, px + w2 / 2 + M_, py - 0.10 + h2 / 2 + M_)
def place_unit(code, lon, lat, radius=0.9, step=0.05):
    """Put a unit's two-line name at the spot near (lon, lat) that lies inside the unit, covers the fewest dots and touches no other label."""
    name, line2, n_sites = unit_text(code); w1, h1 = tsize(name, fontsize=8.8, fontweight='bold'); w2, h2 = tsize(line2, fontsize=8.0); px0, py0 = pagell(lon, lat); best = None
    for dx in np.arange(-radius, radius + 1e-9, step):
        for dy in np.arange(-radius, radius + 1e-9, step):
            px, py = px0 + dx, py0 + dy; b1, b2 = label_boxes(px, py, w1, h1, w2, h2); U = (min(b1[0], b2[0]), b2[1], max(b1[2], b2[2]), b1[3])
            if U[0] < MX0 + 0.05 or U[2] > MX0 + MW - 0.05 or U[1] < MY0 + 0.05 or U[3] > MY1 - 0.05: continue
            gx, gy = np.meshgrid(np.linspace(U[0] + M_, U[2] - M_, 17), np.linspace(U[1] + M_, U[3] - M_, 7)); frac = float(inside(code, np.column_stack([gx.ravel(), gy.ravel()])).mean())
            pts_ = np.column_stack([gx.ravel(), gy.ravel()]); lake_frac = float(in_lake(pts_).mean())
            cost = 8000.0 * (frac < 0.999) + 6000.0 * lake_frac + 5000.0 * (1 - frac) + 5000.0 * any(overlap(U, q) for q in boxes) + 5000.0 * overlap(U, key_box) + float(dweight[(dpx > U[0]) & (dpx < U[2]) & (dpy > U[1]) & (dpy < U[3])].sum()) + 4.0 * math.hypot(dx, dy)
            if best is None or cost < best[0]: best = (cost, px, py, frac, U)
    cost, px, py, frac, U = best; assert cost < 1000, ('no free place for the label of', code, best)
    a = T(px, py + 0.09, name, fontsize=8.8, fontweight='bold', ha='center', zorder=12, path_effects=halo())
    b = T(px, py - 0.10, line2, fontsize=8.0, color=PAL['muted'], ha='center', zorder=12, path_effects=halo()); labels.extend([a, b]); unit_labels.append((code, a, b, None)); boxes.append(U)
def seg_dist(qx, qy, ax_, ay_, bx_, by_):
    """Distance from points (qx, qy) to the segment a-b."""
    dx_, dy_ = bx_ - ax_, by_ - ay_; t = np.clip(((qx - ax_) * dx_ + (qy - ay_) * dy_) / (dx_ * dx_ + dy_ * dy_), 0, 1); return np.hypot(qx - (ax_ + t * dx_), qy - (ay_ + t * dy_))
def free_target(code, lon, lat, start, radius=0.40, step=0.02, ring_in=0.07):
    """Where a leader line may end: a point inside the unit near (lon, lat) such that the line from `start` to it stays clear of dots, and so does the point."""
    px0, py0 = pagell(lon, lat); best = None
    for dx in np.arange(-radius, radius + 1e-9, step):
        for dy in np.arange(-radius, radius + 1e-9, step):
            x_, y_ = px0 + dx, py0 + dy; ring = np.array([[x_ + a_, y_ + b_] for a_ in (-ring_in, 0, ring_in) for b_ in (-ring_in, 0, ring_in)])
            if not inside(code, ring).all(): continue
            d_pt = float(np.min(np.hypot(dpx - x_, dpy - y_))); d_seg = float(np.min(seg_dist(dpx, dpy, start[0], start[1], x_, y_)))
            sc = min(d_pt, 0.10) + min(d_seg, 0.10) - 1.0 * math.hypot(dx, dy)
            if best is None or sc > best[0]: best = (sc, x_, y_, d_pt, d_seg)
    assert best is not None, ('no point inside', code); return best[1], best[2]
def unit_label_with_leader(code, lon, lat, target, ha, halo_fc=PAL['band'], radius=0.40, ring_in=0.07):
    """A small unit's name beside it, in empty land or sea, with a thin line from the end of the text to a point inside the unit."""
    name, line2, n_sites = unit_text(code); px, py = pagell(lon, lat); w1, h1 = tsize(name, fontsize=8.8, fontweight='bold'); w2, h2 = tsize(line2, fontsize=8.0)
    a = T(px, py + 0.09, name, fontsize=8.8, fontweight='bold', ha=ha, zorder=12, path_effects=halo(fc=halo_fc))
    b = T(px, py - 0.10, line2, fontsize=8.0, color=PAL['muted'], ha=ha, zorder=12, path_effects=halo(fc=halo_fc)); labels.extend([a, b])
    w = max(w1, w2); x0 = px if ha == 'left' else px - w; boxes.append((x0 - M_, py - 0.10 - h2 / 2 - M_, x0 + w + M_, py + 0.09 + h1 / 2 + M_))
    sx_ = px - 0.05 if ha == 'left' else px + 0.05; lx, ly = free_target(code, *target, (sx_, py), radius=radius, ring_in=ring_in); pg.plot([sx_, lx], [py, ly], color=INK, lw=0.55, zorder=11); unit_labels.append((code, a, b, (lx, ly)))
def neighbour_label(lon, lat, name):
    px, py = pagell(lon, lat); t = T(px, py, name, fontsize=7.6, color=NEIGHBOUR, ha='center', zorder=12, path_effects=halo(2.2)); labels.append(t); w, h = tsize(name, fontsize=7.6); boxes.append((px - w / 2 - M_, py - h / 2 - M_, px + w / 2 + M_, py + h / 2 + M_))
for lo, la, nm in ((29.0, 15.4, 'SUDAN'), (25.2, -6.8, 'DR CONGO'), (28.2, -10.9, 'ZAMBIA'), (46.8, 15.7, 'YEMEN'), (44.8, 18.1, 'SAUDI ARABIA')): neighbour_label(lo, la, nm)
unit_label_with_leader('DJI', 43.95, 12.25, (43.25, 12.05), 'left', halo_fc=SEAC, radius=0.2, ring_in=0.03)
unit_label_with_leader('RWA', 27.5, 0.45, (30.1, -1.3), 'right')
unit_label_with_leader('BDI', 27.7, -4.4, (29.9, -3.4), 'right')
unit_label_with_leader('ERI', 35.7, 17.15, (37.7, 15.9), 'right')
for code, lo, la in (('ETH', 41.5, 7.2), ('KEN', 37.4, 2.9), ('TZA', 34.6, -6.4), ('UGA', 32.5, 1.65), ('SOM', 47.0, 4.6), ('SOL', 46.0, 9.65), ('SDS', 30.2, 7.4)): place_unit(code, lo, la)

# ---------------------------------------------------------------- key (in the sea, lower right), scale bar
T(KX, KT, 'each dot is one site', fontsize=8.6, fontweight='bold')
pg.scatter([KX + 0.07], [KT - DY], s=size(np.array([0.3])), c=PAL['teal'], alpha=0.55, linewidths=0, zorder=11); T(KX + 0.26, KT - DY, 'ended', fontsize=8.6)
pg.scatter([KX + 0.07], [KT - 2 * DY], s=size(np.array([0.3])) + 8, c=PAL['terra'], edgecolors=INK, linewidths=0.5, zorder=11); T(KX + 0.26, KT - 2 * DY, 'listed as operating', fontsize=8.6)
T(KX, KT - 3.15 * DY, 'size: years listened', fontsize=8.6, fontweight='bold')
for k, (yy_, lab) in enumerate(((0.01, 'under a week'), (1, '1 year'), (5, '5 years'), (15, '15 years or more'))):
    cy = KT - (4.15 + k) * DY; pg.scatter([KX + 0.07], [cy], s=size(np.array([yy_])), c=PAL['teal'], alpha=0.75, linewidths=0, zorder=11); T(KX + 0.26, cy, lab, fontsize=8.4)
SB = 500.0 / KM_IN; SBX = KX; SBY = KT - 8.6 * DY
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB + 0.12, SBY, '500 km', fontsize=8.2)
assert abs(key_box[1] - (SBY - 0.15)) < 1e-9

# ---------------------------------------------------------------- title band
n11, nfr = L['sites_in_the_eleven_units'], L['sites']
t_kick = T(PW / 2, PH - 0.36, '#30DAYMAPCHALLENGE 2026  ·  DAY 24  ·  NETWORK', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.80, chr(0x200A).join('THE SEISMOMETERS OF EAST AFRICA'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.14, f"Most of the {n11:,} sites that open data centres list in East Africa listened for under a year; {L['operating_in_the_eleven_units']} are listed as operating.", ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- note and sources (below the frame)
KY = MY0 - 0.30
under, pct, nine = L['sites_under_1_year_in_the_eleven_units'], L['share_sites_under_1_year_in_the_eleven_units_pct'], L['network_9B']['sites']
assert L['network_9B']['countries'] == ['KEN'] and 1.5 < L['network_9B']['median_days'] < 3.5
NOTE = (f"East Africa here: the eleven areas named on the map; the {L['sites_in_the_frame_outside_the_eleven_units']} sites in neighbouring countries and at sea are drawn but not counted. A site is a station code at one place; "
        f"station-years add up the years each site was listed as listening. {under:,} of the {n11:,} sites ({pct:.0f}%) listened for under a year; {nine:,} of them, in Kenya, for about two days.")
note_t = [T(MX0, KY - 0.17 * k, line, fontsize=7.8, color=PAL['muted']) for k, line in enumerate(textwrap.wrap(NOTE, 150))]
isc = L['isc_registry_check']; isc_rows = sum(v['rows'] for v in isc.values()); assert all(sum(v['inside'].values()) == 0 for v in isc.values())
b9 = V['9_border']['units']; near5 = sorted(k for u in ZERO for k, _ in b9[u]['sites_within_5_km']); assert near5 == ['7C.ATA2', 'AM.RE2F2', 'Z5.DUFI'], near5
by_id = {s['id']: s for s in sites}; assert [by_id[k]['country'] for k in ('7C.ATA2', 'AM.RE2F2', 'Z5.DUFI')] == ['DJI', 'ETH', 'UGA']          # the text below names Djibouti, Ethiopia and Uganda
SOURCES = (('Data', "Station lists of EarthScope (data archive operated by EarthScope Consortium, NSF award 2435260), GEOFON (GFZ Potsdam; GE doi 10.14470/TR560404), EPOS-France (RESIF; G doi 10.18715/GEOSCOPE.G), the IPGP Data Center "
                    "(data is made available through the IPGP Data Center, re3data.org 2021) and Raspberry Shake (data powered by Raspberry Shake, S.A., a citizen-science project, doi 10.7914/SN/AM; positions rounded to 0.1 degree), asked through the FDSN federator on 18 November 2026. "
                    "Listed as operating: an epoch with no end date."),
           ('Check', f"Where the data centres list no site inside an area, the International Seismograph Station Registry (International Seismological Centre 2026, doi 10.31905/EL3FQQ40) was read too: {isc_rows} entries in two boxes, none inside."),
           ('Map', 'Natural Earth 1:10m countries, boundary lines and lakes (public domain), drawn as Natural Earth has them. Made with Natural Earth. Equirectangular projection, true scale at 3° N.'))
SY = KY - 0.17 * len(note_t) - 0.22
T(0.63, SY, 'SOURCES', fontsize=8.4, fontweight='bold', color=PAL['teal'])
yy = SY - 0.23; last = yy
for label, txt_ in SOURCES:
    T(0.63, yy, label, fontsize=8.5, fontweight='bold')
    for line in textwrap.wrap(txt_, 142):
        T(1.62, yy, line, fontsize=8.5, color=PAL['muted']); last = yy; yy -= 0.18
    yy -= 0.06
assert last > 0.15, last

# ---------------------------------------------------------------- layout checks
def check(ok, *msg):
    if not ok:
        if DRAFT: print('LAYOUT WARNING', *msg)
        else: raise AssertionError(msg)
fig.canvas.draw()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t in pg.texts:
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > 0.15, ('text outside the page margins', t.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
lb = [(t.get_text(), t.get_window_extent(rnd)) for t in labels]
for i in range(len(lb)):
    check(lb[i][1].x0 / DPI > MX0 + 0.03 and lb[i][1].x1 / DPI < MX0 + MW - 0.03 and lb[i][1].y0 / DPI > MY0 + 0.03 and lb[i][1].y1 / DPI < MY1 - 0.03, 'label outside the frame', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; check(a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, 'labels overlap', lb[i][0], lb[j][0])
# no dot under the key; the key is inside the frame
spx, spy = page(sx, sy); m_key = (spx > key_box[0]) & (spx < key_box[2]) & (spy > key_box[1]) & (spy < key_box[3]); assert not m_key.any(), ('dots lie under the key', [(sites[i]['id'], sites[i]['latitude'], sites[i]['longitude']) for i in np.nonzero(m_key)[0]])
assert key_box[0] > MX0 and key_box[2] < MX0 + MW and key_box[1] > MY0 and key_box[3] < MY1
for tx in labels:                                                                   # no label under the key
    bb = tx.get_window_extent(rnd); check(bb.x1 / DPI < key_box[0] or bb.x0 / DPI > key_box[2] or bb.y1 / DPI < key_box[1] or bb.y0 / DPI > key_box[3], 'label under the key', tx.get_text())
# each unit's name sits inside its own Natural Earth polygon (or its leader ends inside it)
for code, a, b, leader in unit_labels:
    if leader is not None:
        check(inside(code, np.array([leader]))[0], 'leader ends outside the unit', code); continue
    bb = Bbox.union([a.get_window_extent(rnd), b.get_window_extent(rnd)]); gx, gy = np.meshgrid(np.linspace(bb.x0, bb.x1, 17) / DPI, np.linspace(bb.y0, bb.y1, 7) / DPI); frac = float(inside(code, np.column_stack([gx.ravel(), gy.ravel()])).mean())
    check(frac > 0.995, 'label is not inside its unit', code, round(frac, 3))
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in; {KM_IN:.1f} km per inch; sites drawn {len(sx):,}; operating {int(sopen.sum())}; last source line at {last:.2f} in')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Seismic_Network_by_Country.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(list(next(iter(cty.values())).keys()))
    for r in cty.values(): w.writerow(list(r.values()))
nearest = L['nearest']
(OUTPUT / 'Seismic_Network_Key_numbers.json').write_text(json.dumps(dict(
    as_of_utc=L['as_of_utc'], box_lon_lat=L['box_lon_lat'], sites_in_the_frame=nfr, sites_in_the_eleven_units=n11, station_years_in_the_eleven_units=L['station_years_in_the_eleven_units'], units_with_no_site=ZERO, sites_listed_as_operating_in_the_frame=L['sites_listed_as_operating'], sites_listed_as_operating_in_the_eleven_units=L['operating_in_the_eleven_units'],
    sites_under_1_year_in_the_eleven_units=under, share_sites_under_1_year_in_the_eleven_units_pct=pct, network_9B=L['network_9B'], hargeisa_nearest_any=nearest['Hargeisa']['any'][0], hargeisa_nearest_open=nearest['Hargeisa']['open'][0], mogadishu_nearest_any=nearest['Mogadishu']['any'][0], mogadishu_nearest_open=nearest['Mogadishu']['open'][0],
    distance_to_nearest_site_east_africa=L['distance_to_nearest_site_east_africa'], isc_registry_check=isc, sites_within_5_km_of_the_borders_of_the_units_with_no_site=b9, km_per_inch=round(KM_IN, 2)), indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
