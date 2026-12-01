"""#30DayMapChallenge 2026 | Day 10: Prompting only | A figure-ground map of Berbera: every mapped building in black on white, the port picked out in one accent colour.

Made from a single prompt (see README.md). Run from anywhere:   python -I berbera_figure_ground.py        (-I: the downloaded file is untrusted data, so Python ignores the current directory)

Input (read only, SHA-256 asserted): ../Water_Distance_Package/downloads/geofabrik_somalia/somalia-261109.osm.pbf   the OpenStreetMap extract for Somalia made by Geofabrik on 9 November 2026 (ODbL 1.0)
Tools: ogr2ogr and gdaltransform from the GDAL command-line tools found on PATH (GDAL 3.13.1 was used), numpy and matplotlib. No network access.

Method
  buildings     every OSM feature tagged building=* (the footprint polygon); the ones within 5 km of the town centre (45.01 E, 10.44 N) are the ones the prompt asks for; the page shows all of them that fall in the frame
  port          the prompt's tags are searched first: landuse=harbour, landuse=industrial with industrial=port, man_made = pier, quay, breakwater, crane, waterway=dock, amenity=ferry_terminal. In this OSM extract
                no area is tagged landuse=harbour or industrial=port and there are no docks or cranes, so the tag list is WIDENED: landuse=industrial land whose edge lies within 250 m of the coastline, a pier, a quay,
                a breakwater or the ferry terminal counts as port, and so does industrial land within 100 m of land already counted (repeated until nothing changes)
  flagged       a building is port if any corner of its footprint, or its centre, lies inside a port area (an approximation of "intersects")
  sea           the coastline ways (natural=coastline) are drawn into a 6 m grid as a barrier and the sea is filled outward from the north-west corner of the frame, which lies in the Gulf of Aden; land is white, sea very light grey
  projection    WGS 84 to UTM zone 38N (EPSG:32638)
  drawing       white land, black buildings, light grey sea, orange-red port; no roads, no basemap, only "Port of Berbera" and "Gulf of Aden" as labels

Writes outputs/Berbera_Figure_Ground_Day10_Prompting_v1.png (3600 x 4500 px, 300 dpi, 4:5), Berbera_Figure_Ground_Counts.csv and Berbera_Figure_Ground_Key_numbers.json.
"""
import csv, hashlib, json, os, re, shutil, subprocess, tempfile, time
from collections import deque
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Polygon
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
PBF = ROOT.parent / 'Water_Distance_Package' / 'downloads' / 'geofabrik_somalia' / 'somalia-261109.osm.pbf'
PBF_SHA = 'e95a125a7b7f207ba41524a6722b89d5c783e738ac13866cb244c1c8a8ad0142'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
STEM = 'Berbera_Figure_Ground_Day10_Prompting_v1'
DPI, PW, PH = 300, 12.0, 15.0
PAL = dict(land='#FFFFFF', sea='#E9EBED', ink='#111111', accent='#E8421C', coast='#8A9097', muted='#6C737A')
CENTRE_LL, RADIUS_M = (45.01, 10.44), 5000.0                         # the town centre of the prompt and its radius
FRAME_LL = (45.006, 10.4361)                                          # the page is centred here so that the old town, the port and the sand spit fill it
FRAME_W_M = 7200.0                                                   # frame width in metres; the height follows from 4:5
PORT_EDGE_M, PORT_LINK_M = 250.0, 100.0
t0 = time.time()
assert hashlib.sha256(PBF.read_bytes()).hexdigest() == PBF_SHA, 'the OSM file is not the one this script was built for'
GDAL = {n: shutil.which(n) for n in ('ogr2ogr', 'gdaltransform')}
assert all(GDAL.values()), 'the GDAL command-line tools are needed'
BOX = (44.88, 10.34, 45.12, 10.54)                                   # lon/lat box read from the file, wider than the page


def ogr(layer, where, select, dst):
    r = subprocess.run([GDAL['ogr2ogr'], '-f', 'CSV', str(dst), str(PBF), layer, '-where', where, '-spat', *[str(v) for v in BOX], '-select', select, '-lco', 'GEOMETRY=AS_WKT'],
                       capture_output=True, text=True, env=dict(os.environ, GDAL_PAM_ENABLED='NO', OGR_INTERLEAVED_READING='YES'))
    assert r.returncode == 0, r.stderr[:400]
    with open(dst, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def coords(txt):
    return np.array([[float(v) for v in p.split()[:2]] for p in txt.split(',')])


def polygons(wkt):
    """outer rings of a (MULTI)POLYGON in WKT"""
    out = []
    for poly in re.findall(r'\(\(([^()]*(?:\),\s*\([^()]*)*)\)\)', wkt):
        out.append(coords(poly.split('),')[0].replace('(', '').replace(')', '')))
    return out


def linestrings(wkt):
    return [coords(p.replace('(', '').replace(')', '')) for p in re.findall(r'\(([^()]*)\)', wkt)]


def utm(a):
    a = np.asarray(a, float).reshape(-1, 2)
    r = subprocess.run([GDAL['gdaltransform'], '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32638'], input=''.join(f'{x!r} {y!r}\n' for x, y in a.tolist()), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:300]
    return np.array([l.split()[:2] for l in r.stdout.strip().splitlines()], float)


def densify(ring, step=20.0):
    seg = np.hypot(*np.diff(ring, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)])
    k = np.arange(0, cum[-1] + step, step).clip(max=cum[-1])
    return np.column_stack([np.interp(k, cum, ring[:, 0]), np.interp(k, cum, ring[:, 1])])


def inside(px, py, ring):
    """ray casting: which of the points lie inside the ring"""
    x1, y1, x2, y2 = ring[:-1, 0], ring[:-1, 1], ring[1:, 0], ring[1:, 1]
    cond = (y1[None, :] > py[:, None]) != (y2[None, :] > py[:, None])
    xint = (x2 - x1)[None, :] * (py[:, None] - y1[None, :]) / np.where(y2 - y1 == 0, 1e-12, y2 - y1)[None, :] + x1[None, :]
    return (cond & (px[:, None] < xint)).sum(1) % 2 == 1


def min_dist(a, b):
    """smallest distance between two point sets"""
    return float(np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(2)).min())


# ---------------------------------------------------------------- read OSM
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    poly_rows = ogr('multipolygons', "building IS NOT NULL OR landuse IN ('harbour','industrial','port') OR man_made IN ('pier','quay','breakwater','crane','groyne') OR amenity = 'ferry_terminal' "
                    "OR other_tags LIKE '%\"waterway\"=>\"dock\"%' OR other_tags LIKE '%\"industrial\"=>\"port\"%' OR other_tags LIKE '%harbour%'", 'osm_id,building,landuse,man_made,amenity,other_tags', tmp / 'p.csv')
    line_rows = ogr('lines', "man_made IN ('pier','quay','breakwater','groyne','jetty') OR waterway = 'dock' OR other_tags LIKE '%\"natural\"=>\"coastline\"%' OR other_tags LIKE '%harbour%'", 'osm_id,man_made,waterway,other_tags', tmp / 'l.csv')
    pt_rows = ogr('points', "man_made IN ('crane','pier','quay','breakwater') OR other_tags LIKE '%\"amenity\"=>\"ferry_terminal\"%' OR other_tags LIKE '%harbour%'", 'osm_id,man_made,other_tags', tmp / 'q.csv')
b_rings, a_rings, a_kind = [], [], []                                  # buildings; other areas (port candidates) and what they are
for r in poly_rows:
    for ring in polygons(r['WKT']):
        if r['building']:
            b_rings.append(ring)
        else:
            tags = r['other_tags']
            kind = ('harbour' if r['landuse'] == 'harbour' else 'industrial=port' if '"industrial"=>"port"' in tags else 'industrial' if r['landuse'] == 'industrial' else r['man_made'] if r['man_made'] else
                    'ferry_terminal' if r['amenity'] == 'ferry_terminal' else 'dock' if '"dock"' in tags else 'other')
            a_rings.append(ring); a_kind.append(kind)
coast_ll, line_ll, line_kind = [], [], []
for r in line_rows:
    for ls in linestrings(r['WKT']):
        if 'coastline' in r['other_tags']:
            coast_ll.append(ls)
        else:
            line_ll.append(ls); line_kind.append(r['man_made'] or r['waterway'] or 'other')
pts_ll = [(float(re.search(r'POINT \(([^ ]+) ([^)]+)\)', r['WKT']).group(1)), float(re.search(r'POINT \(([^ ]+) ([^)]+)\)', r['WKT']).group(2)), r['man_made'] or ('ferry_terminal' if 'ferry_terminal' in r['other_tags'] else 'other')) for r in pt_rows]


def project(list_of_arrays):
    allp = np.concatenate(list_of_arrays); u = utm(allp); off = np.concatenate([[0], np.cumsum([len(a) for a in list_of_arrays])])
    return [u[a:b] for a, b in zip(off[:-1], off[1:])]


B = project(b_rings); A = project(a_rings); COAST = project(coast_ll); LINES = project(line_ll)
PTS = utm(np.array([(x, y) for x, y, _ in pts_ll])) if pts_ll else np.zeros((0, 2)); PT_KIND = [k for _, _, k in pts_ll]
cen_u = utm([CENTRE_LL])[0]; fr_u = utm([FRAME_LL])[0]
FW, FH = FRAME_W_M, FRAME_W_M * 5 / 4
XL, YL = (fr_u[0] - FW / 2, fr_u[0] + FW / 2), (fr_u[1] - FH / 2, fr_u[1] + FH / 2)
b_cen = np.array([r[:-1].mean(0) for r in B])
within5 = np.hypot(*(b_cen - cen_u).T) <= RADIUS_M
in_frame = (b_cen[:, 0] >= XL[0]) & (b_cen[:, 0] <= XL[1]) & (b_cen[:, 1] >= YL[0]) & (b_cen[:, 1] <= YL[1])
print(f'{len(B)} building footprints in the read box, {int(within5.sum())} within {RADIUS_M / 1000:.0f} km of the town centre, {int(in_frame.sum())} inside the page frame ({time.time() - t0:.0f} s)')
# ---------------------------------------------------------------- the port
water_lines = [densify(c) for c in COAST] + [densify(l) for l, k in zip(LINES, line_kind) if k in ('pier', 'quay', 'breakwater', 'groyne', 'jetty', 'dock')]
water_pts = np.concatenate(water_lines + [PTS[[i for i, k in enumerate(PT_KIND) if k == 'ferry_terminal']]]) if len(water_lines) else PTS
ind = [i for i, k in enumerate(a_kind) if k == 'industrial']
tagged = [i for i, k in enumerate(a_kind) if k in ('harbour', 'industrial=port', 'dock', 'pier', 'quay', 'breakwater', 'ferry_terminal')]
dens = {i: densify(np.vstack([A[i], A[i][:1]])) for i in ind}
seed = [i for i in ind if min_dist(dens[i][::2], water_pts[::2]) <= PORT_EDGE_M]
port = set(seed)
changed = True
while changed:
    changed = False
    for i in ind:
        if i not in port and any(min_dist(dens[i], dens[j]) <= PORT_LINK_M for j in port):
            port.add(i); changed = True
port_areas = [A[i] for i in sorted(port | set(tagged))]
print(f'port search: {len(ind)} landuse=industrial areas; tagged port areas (harbour / industrial=port / dock / pier / quay / breakwater / ferry terminal areas): {len(tagged)}; '
      f'{len(seed)} industrial areas on the waterfront (within {PORT_EDGE_M:.0f} m of the coast, a pier or the ferry terminal) + {len(port) - len(seed)} touching them -> {len(port_areas)} port areas')
flag = np.zeros(len(B), bool)
for ring in port_areas:
    for k, rr in enumerate(B):
        if flag[k] or not (ring[:, 0].min() <= rr[:, 0].max() and ring[:, 0].max() >= rr[:, 0].min() and ring[:, 1].min() <= rr[:, 1].max() and ring[:, 1].max() >= rr[:, 1].min()):
            continue
        if inside(np.append(rr[:, 0], b_cen[k, 0]), np.append(rr[:, 1], b_cen[k, 1]), ring).any():
            flag[k] = True
pier_lines = [l for l, k in zip(LINES, line_kind) if k in ('pier', 'quay', 'breakwater', 'groyne', 'jetty')]
counts = dict(building_footprints_read=len(B), buildings_within_5km=int(within5.sum()), buildings_in_frame=int(in_frame.sum()), buildings_flagged_port=int(flag.sum()), buildings_flagged_port_in_frame=int((flag & in_frame).sum()),
              industrial_areas=len(ind), port_areas_from_widened_rule=len(port), port_areas_tagged=len(tagged), pier_or_quay_or_breakwater_lines=len(pier_lines),
              pier_polygons=sum(1 for k in a_kind if k == 'pier'), breakwater_polygons=sum(1 for k in a_kind if k == 'breakwater'), harbour_landuse=sum(1 for k in a_kind if k == 'harbour'), industrial_port=sum(1 for k in a_kind if k == 'industrial=port'),
              docks=sum(1 for k in a_kind if k == 'dock'), cranes=sum(1 for k in PT_KIND if k == 'crane'), ferry_terminal_points=sum(1 for k in PT_KIND if k == 'ferry_terminal'), coastline_ways=len(COAST))
print(counts)
# ---------------------------------------------------------------- the sea: the coastline is a barrier in a 6 m grid, the sea is filled from the Gulf of Aden
CELL = 6.0
gx0, gy0 = XL[0] - 600, YL[0] - 600
NX, NY = int((FW + 1200) / CELL) + 1, int((FH + 1200) / CELL) + 1
barrier = np.zeros((NY, NX), bool)
for c in COAST:
    d = densify(c, CELL / 2)
    ix, iy = ((d[:, 0] - gx0) / CELL).astype(int), ((d[:, 1] - gy0) / CELL).astype(int)
    ok = (ix >= 1) & (ix < NX - 1) & (iy >= 1) & (iy < NY - 1)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            barrier[iy[ok] + dy, ix[ok] + dx] = True
si = (NY - 3, 2)                                                       # the north-west corner of the grid lies in the Gulf of Aden (the coast runs south-west to north-east)
assert not barrier[si], 'the sea seed lies on the coastline'
sea = np.zeros((NY, NX), bool); sea[si] = True
dq = deque([si])
while dq:
    y, x = dq.popleft()
    for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
        if 0 <= yy < NY and 0 <= xx < NX and not sea[yy, xx] and not barrier[yy, xx]:
            sea[yy, xx] = True; dq.append((yy, xx))
sea_share = float(sea.mean())
print(f'sea fills {100 * sea_share:.0f}% of the grid ({time.time() - t0:.0f} s)')
bix, biy = ((b_cen[:, 0] - gx0) / CELL).astype(int), ((b_cen[:, 1] - gy0) / CELL).astype(int)
okb = (bix >= 0) & (bix < NX) & (biy >= 0) & (biy < NY)
in_sea = float(sea[biy[okb], bix[okb]].mean())
print(f'buildings whose centre falls in the sea mask: {100 * in_sea:.2f}%')
assert 0.05 < sea_share < 0.95 and in_sea < 0.02, 'the coastline leaks (the sea fills the land) or the sea seed is on land'
# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['land'])
ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box')
rgba = np.zeros((NY, NX, 4)); rgba[sea] = [int(PAL['sea'][i:i + 2], 16) / 255 for i in (1, 3, 5)] + [1.0]
ax.imshow(rgba, extent=(gx0, gx0 + NX * CELL, gy0, gy0 + NY * CELL), origin='lower', interpolation='nearest', zorder=1)
ax.add_collection(LineCollection(COAST, colors=PAL['coast'], linewidths=0.7, zorder=2))
for ring in port_areas:
    ax.add_patch(Polygon(ring, closed=True, fc=PAL['accent'], ec=PAL['accent'], alpha=0.16, lw=0, zorder=3))
    ax.add_patch(Polygon(ring, closed=True, fc='none', ec=PAL['accent'], lw=0.6, zorder=4))
ax.add_collection(LineCollection(pier_lines, colors=PAL['accent'], linewidths=2.2, capstyle='round', zorder=6))
norm = [r for r, f in zip(B, flag) if not f]; port_b = [r for r, f in zip(B, flag) if f]
ax.add_collection(PolyCollection(norm, facecolors=PAL['ink'], edgecolors=PAL['ink'], linewidths=0.3, zorder=5))
ax.add_collection(PolyCollection(port_b, facecolors=PAL['accent'], edgecolors=PAL['accent'], linewidths=0.3, zorder=7))
for p, k in zip(PTS, PT_KIND):
    if k == 'ferry_terminal':
        ax.plot([p[0]], [p[1]], marker='s', ms=5.5, color=PAL['accent'], mec='white', mew=0.8, zorder=8)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
M_PER_IN = FW / PW
to_pg = lambda x, y: ((x - XL[0]) / M_PER_IN, (y - YL[0]) / M_PER_IN)
HALO = [pe.withStroke(linewidth=3, foreground='white')]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', PAL['ink']); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
T(1.6, PH - 3.0, 'Gulf of Aden', fontsize=12, style='italic', color=PAL['muted'])
big = port_areas[int(np.argmax([np.ptp(r[:, 0]) * np.ptp(r[:, 1]) for r in port_areas]))]
w_pt = big[big[:, 0].argmin()]
is_sea = lambda x, y: bool(sea[int((y - gy0) / CELL), int((x - gx0) / CELL)])
lab_x, lab_y = w_pt[0] - 120.0, w_pt[1] + 250.0
while not (is_sea(lab_x, lab_y) and is_sea(lab_x - 1000.0, lab_y) and is_sea(lab_x, lab_y + 150.0)):                  # the label sits in the sea, right beside the port
    lab_y += 40.0
lx, ly = to_pg(lab_x, lab_y)
T(lx, ly, 'Port of Berbera', fontsize=11.5, fontweight='bold', color=PAL['accent'], ha='right', path_effects=HALO)
T(0.7, 1.75, 'Berbera', fontsize=46, fontweight='bold', path_effects=[pe.withStroke(linewidth=7, foreground='white')])
T(0.72, 1.12, 'Every mapped building in black; the port in orange-red', fontsize=12.5, color=PAL['muted'], path_effects=[pe.withStroke(linewidth=4, foreground='white')])
sb = 1000.0 / M_PER_IN
sxp, syp = PW - 0.7 - sb, 1.12
pg.plot([sxp, sxp + sb], [syp, syp], color=PAL['ink'], lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sxp, sxp + sb):
    pg.plot([xx, xx], [syp - 0.07, syp + 0.07], color=PAL['ink'], lw=1.2, zorder=9)
T(sxp + sb / 2, syp + 0.2, '1 km', fontsize=10, ha='center', va='bottom')
T(PW - 0.7, 0.62, '© OpenStreetMap contributors', fontsize=9.5, ha='right', color=PAL['muted'])
fig.savefig(OUTPUT / f'{STEM}.png', dpi=DPI, facecolor=PAL['land'])
print('saved', OUTPUT / f'{STEM}.png', f'({time.time() - t0:.0f} s)')
with open(OUTPUT / 'Berbera_Figure_Ground_Counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['quantity', 'value'])
    for k, v in counts.items():
        w.writerow([k, v])
(OUTPUT / 'Berbera_Figure_Ground_Key_numbers.json').write_text(json.dumps(dict(png=f'{STEM}.png', dpi=DPI, pbf_sha256=PBF_SHA, counts=counts, frame_m=[FW, FH], m_per_pixel=round(M_PER_IN / DPI, 2), crs='EPSG:32638',
                                                                                  sea_share_of_grid=round(sea_share, 3), port_rule=dict(edge_m=PORT_EDGE_M, link_m=PORT_LINK_M)), indent=2), encoding='utf-8')
