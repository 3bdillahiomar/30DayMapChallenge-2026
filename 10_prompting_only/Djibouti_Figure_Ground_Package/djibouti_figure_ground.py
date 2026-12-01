"""#30DayMapChallenge 2026 | Day 10: Prompting only | A figure-ground map of Djibouti City: every mapped building in black on white, the port picked out in one accent colour.

Made from a single prompt (see README.md). Run from anywhere:   python -I djibouti_figure_ground.py        (-I: the downloaded file is untrusted data, so Python ignores the current directory)

Input (read only, SHA-256 asserted): downloads/geofabrik_djibouti/djibouti-261109.osm.pbf   the OpenStreetMap extract for Djibouti made by Geofabrik on 9 November 2026 (ODbL 1.0)
Tools: ogr2ogr and gdaltransform from the GDAL command-line tools found on PATH (GDAL 3.13.1 was used), numpy and matplotlib. No network access.

Method
  buildings     every OSM feature tagged building=* (the footprint polygon); the ones within 8 km of the city centre (43.148 E, 11.5935 N) are the ones the prompt asks for. The page also shows the Doraleh
                terminals, which lie a little further west, so all buildings inside the page frame are drawn
  port          the prompt's tags are searched first: landuse=harbour, landuse=industrial with industrial=port, man_made = pier, quay, breakwater, crane, waterway=dock, amenity=ferry_terminal (landuse=port and
                harbour=* are searched too). The tagged areas are port. The tag list is then WIDENED, because the tagged areas cover only part of the port: landuse=industrial land whose edge lies within 250 m of
                the coastline, a pier, a quay or a breakwater, or within 150 m of a crane or the ferry terminal, counts as port, and so does industrial land within 100 m of land already counted
  flagged       a building is port if any corner of its footprint, or its centre, lies inside a port area (an approximation of "intersects")
  sea           the coastline ways (natural=coastline) are drawn into an 8 m grid as a barrier and the sea is filled from the water side of the coastline (OSM puts the water on the right of the way);
                land is white, sea very light grey
  projection    WGS 84 to UTM zone 38N (EPSG:32638)
  drawing       white land, black buildings, light grey sea, orange-red port; no roads, no basemap, only "Port of Djibouti" and "Doraleh" as labels

Writes outputs/Djibouti_Figure_Ground_Day10_Prompting_v1.png (3600 x 4500 px, 300 dpi, 4:5), Djibouti_Figure_Ground_Counts.csv and Djibouti_Figure_Ground_Key_numbers.json.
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
PBF = ROOT / 'downloads' / 'geofabrik_djibouti' / 'djibouti-261109.osm.pbf'
PBF_SHA = '479c8adf1c1b7fe0f8b2d45d8f2819e0790d618606363f3b93ea4098829d8102'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
STEM = 'Djibouti_Figure_Ground_Day10_Prompting_v1'
DPI, PW, PH = 300, 12.0, 15.0
PAL = dict(land='#FFFFFF', sea='#E9EBED', ink='#111111', accent='#E8421C', coast='#8A9097', muted='#6C737A')
CENTRE_LL, RADIUS_M = (43.148, 11.5935), 8000.0                      # the city centre of the prompt and its radius
FRAME_LL = (43.1135, 11.5625)                                        # the page is centred here so that the old port, the Doraleh terminals and the main urban area fit together
FRAME_W_M = 16000.0                                                  # frame width in metres; the height follows from 4:5
PORT_EDGE_M, PORT_CRANE_M, PORT_LINK_M = 250.0, 150.0, 100.0
t0 = time.time()
assert hashlib.sha256(PBF.read_bytes()).hexdigest() == PBF_SHA, 'the OSM file is not the one this script was built for'
GDAL = {n: shutil.which(n) for n in ('ogr2ogr', 'gdaltransform')}
assert all(GDAL.values()), 'the GDAL command-line tools are needed'
BOX = (43.00, 11.44, 43.30, 11.72)                                   # lon/lat box read from the file, wider than the page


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
    out = np.empty((len(a), 2))
    for i in range(0, len(a), 400000):
        r = subprocess.run([GDAL['gdaltransform'], '-s_srs', 'EPSG:4326', '-t_srs', 'EPSG:32638'], input=''.join(f'{x!r} {y!r}\n' for x, y in a[i:i + 400000].tolist()), capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[:300]
        out[i:i + 400000] = np.array([l.split()[:2] for l in r.stdout.strip().splitlines()], float)
    return out


def densify(ring, step=20.0):
    seg = np.hypot(*np.diff(ring, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)])
    if cum[-1] == 0:
        return ring[:1]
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
    best = 1e18
    for i in range(0, len(a), 400):
        best = min(best, float(np.sqrt(((a[i:i + 400, None, :] - b[None, :, :]) ** 2).sum(2)).min()))
    return best


# ---------------------------------------------------------------- read OSM
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    poly_rows = ogr('multipolygons', "building IS NOT NULL OR landuse IN ('harbour','industrial','port') OR man_made IN ('pier','quay','breakwater','crane','groyne','gantry_crane') OR amenity = 'ferry_terminal' "
                    "OR other_tags LIKE '%\"waterway\"=>\"dock\"%' OR other_tags LIKE '%\"industrial\"=>\"port\"%' OR other_tags LIKE '%harbour%'", 'osm_id,building,landuse,man_made,amenity,other_tags', tmp / 'p.csv')
    line_rows = ogr('lines', "man_made IN ('pier','quay','breakwater','groyne','jetty') OR waterway = 'dock' OR other_tags LIKE '%\"natural\"=>\"coastline\"%' OR other_tags LIKE '%harbour%'", 'osm_id,man_made,waterway,other_tags', tmp / 'l.csv')
    pt_rows = ogr('points', "man_made IN ('crane','gantry_crane','pier','quay','breakwater') OR other_tags LIKE '%\"amenity\"=>\"ferry_terminal\"%' OR other_tags LIKE '%harbour%'", 'osm_id,man_made,other_tags', tmp / 'q.csv')
b_rings, a_rings, a_kind = [], [], []                                  # buildings; other areas (port candidates) and what they are
for r in poly_rows:
    for ring in polygons(r['WKT']):
        if len(ring) < 4:
            continue
        if r['building']:
            b_rings.append(ring)
        else:
            tags = r['other_tags']
            kind = ('harbour' if r['landuse'] in ('harbour', 'port') or '"harbour"=>"yes"' in tags else 'industrial=port' if '"industrial"=>"port"' in tags else 'industrial' if r['landuse'] == 'industrial' else
                    r['man_made'] if r['man_made'] in ('pier', 'quay', 'breakwater', 'groyne') else 'ferry_terminal' if r['amenity'] == 'ferry_terminal' else 'dock' if '"dock"' in tags else 'other')
            a_rings.append(ring); a_kind.append(kind)
coast_ll, line_ll, line_kind = [], [], []
for r in line_rows:
    for ls in linestrings(r['WKT']):
        if 'coastline' in r['other_tags']:
            coast_ll.append(ls)
        else:
            line_ll.append(ls); line_kind.append(r['man_made'] or r['waterway'] or 'other')
pts_ll = []
for r in pt_rows:
    m = re.search(r'POINT \(([^ ]+) ([^)]+)\)', r['WKT'])
    pts_ll.append((float(m.group(1)), float(m.group(2)), 'crane' if r['man_made'] in ('crane', 'gantry_crane') else ('ferry_terminal' if 'ferry_terminal' in r['other_tags'] else 'other')))


def project(list_of_arrays):
    allp = np.concatenate(list_of_arrays); u = utm(allp); off = np.concatenate([[0], np.cumsum([len(a) for a in list_of_arrays])])
    return [u[a:b] for a, b in zip(off[:-1], off[1:])]


B = project(b_rings); A = project(a_rings); COAST = project(coast_ll); LINES = project(line_ll)
PTS = utm(np.array([(x, y) for x, y, _ in pts_ll])); PT_KIND = [k for _, _, k in pts_ll]
cen_u = utm([CENTRE_LL])[0]; fr_u = utm([FRAME_LL])[0]
FW, FH = FRAME_W_M, FRAME_W_M * 5 / 4
XL, YL = (fr_u[0] - FW / 2, fr_u[0] + FW / 2), (fr_u[1] - FH / 2, fr_u[1] + FH / 2)
b_cen = np.array([r[:-1].mean(0) for r in B])
within8 = np.hypot(*(b_cen - cen_u).T) <= RADIUS_M
in_frame = (b_cen[:, 0] >= XL[0]) & (b_cen[:, 0] <= XL[1]) & (b_cen[:, 1] >= YL[0]) & (b_cen[:, 1] <= YL[1])
print(f'{len(B):,} building footprints in the read box, {int(within8.sum()):,} within {RADIUS_M / 1000:.0f} km of the city centre, {int(in_frame.sum()):,} inside the page frame ({time.time() - t0:.0f} s)')
# ---------------------------------------------------------------- the port
water_lines = [densify(c) for c in COAST] + [densify(l) for l, k in zip(LINES, line_kind) if k in ('pier', 'quay', 'breakwater', 'groyne', 'jetty', 'dock')]
shore_pts = np.concatenate(water_lines)
node_pts = PTS[[i for i, k in enumerate(PT_KIND) if k in ('crane', 'ferry_terminal')]]
ind = [i for i, k in enumerate(a_kind) if k == 'industrial']
tagged = [i for i, k in enumerate(a_kind) if k in ('harbour', 'industrial=port', 'dock', 'pier', 'quay', 'breakwater', 'groyne', 'ferry_terminal')]
dens = {i: densify(np.vstack([A[i], A[i][:1]])) for i in ind}
seed = [i for i in ind if min_dist(dens[i], shore_pts) <= PORT_EDGE_M or (len(node_pts) and min_dist(dens[i], node_pts) <= PORT_CRANE_M)]
port = set(seed) | {i for i in tagged if a_kind[i] in ('harbour', 'industrial=port', 'dock', 'ferry_terminal')}
changed = True
while changed:
    changed = False
    for i in ind:
        if i not in port and any(min_dist(dens[i], dens[j]) <= PORT_LINK_M for j in port if j in dens):
            port.add(i); changed = True
tag_ind = [i for i in ind if i in port and a_kind[i] == 'industrial']
port_areas = [A[i] for i in sorted(port | set(tagged))]
print(f'port search: {len(ind)} landuse=industrial areas; {len(tagged)} tagged port areas (harbour / industrial=port / dock / pier / quay / breakwater / ferry terminal); '
      f'{len(seed)} industrial areas on the waterfront or by a crane + {len(port) - len(seed) - len([i for i in tagged if a_kind[i] in ("harbour", "industrial=port", "dock", "ferry_terminal") and i not in seed])} touching them -> {len(port_areas)} port areas')
bmin, bmax = np.array([r.min(0) for r in B]), np.array([r.max(0) for r in B])
flag = np.zeros(len(B), bool)
for ring in port_areas:
    cand = np.flatnonzero(~flag & (bmin[:, 0] <= ring[:, 0].max()) & (bmax[:, 0] >= ring[:, 0].min()) & (bmin[:, 1] <= ring[:, 1].max()) & (bmax[:, 1] >= ring[:, 1].min()))
    for k in cand:
        rr = B[k]
        if inside(np.append(rr[:, 0], b_cen[k, 0]), np.append(rr[:, 1], b_cen[k, 1]), ring).any():
            flag[k] = True
pier_lines = [l for l, k in zip(LINES, line_kind) if k in ('pier', 'quay', 'breakwater', 'groyne', 'jetty')]
counts = dict(building_footprints_read=len(B), buildings_within_8km=int(within8.sum()), buildings_in_frame=int(in_frame.sum()), buildings_flagged_port=int(flag.sum()), buildings_flagged_port_in_frame=int((flag & in_frame).sum()),
              industrial_areas=len(ind), port_areas_in_all=len(port_areas), port_areas_tagged=len(tagged), industrial_areas_counted_as_port=len(tag_ind), pier_or_quay_or_breakwater_lines=len(pier_lines),
              pier_polygons=sum(1 for k in a_kind if k == 'pier'), breakwater_polygons=sum(1 for k in a_kind if k == 'breakwater'), quay_polygons=sum(1 for k in a_kind if k == 'quay'), harbour_landuse=sum(1 for k in a_kind if k == 'harbour'),
              industrial_port=sum(1 for k in a_kind if k == 'industrial=port'), docks=sum(1 for k in a_kind if k == 'dock'), cranes=sum(1 for k in PT_KIND if k == 'crane'), ferry_terminal_points=sum(1 for k in PT_KIND if k == 'ferry_terminal'),
              coastline_ways=len(COAST))
print(counts)
# ---------------------------------------------------------------- the sea: the coastline is a barrier in a 12 m grid; the regions it leaves are labelled, and points 28 m either side of the coastline vote on which are sea
# (OSM puts the water on the right of a coastline way and the land on the left)
CELL = 12.0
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
lab = np.zeros(NY * NX, np.int32); barrier_f = barrier.ravel(); n_lab = 0
for start in range(NY * NX):
    if lab[start] or barrier_f[start]:
        continue
    n_lab += 1; lab[start] = n_lab; dq = deque([start])
    while dq:
        q = dq.popleft(); y, x = divmod(q, NX)
        for nq, ok in ((q - NX, y > 0), (q + NX, y < NY - 1), (q - 1, x > 0), (q + 1, x < NX - 1)):
            if ok and not lab[nq] and not barrier_f[nq]:
                lab[nq] = n_lab; dq.append(nq)
vote = np.zeros(n_lab + 1, np.int64)
for c in COAST:
    d = densify(c, 40.0)
    if len(d) < 2:
        continue
    t = np.diff(d, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    mid = (d[:-1] + d[1:]) / 2; nrm = np.column_stack([t[:, 1], -t[:, 0]])
    for sign in (1, -1):                                                                                  # +1: the right-hand (water) side votes for sea, -1: the left-hand (land) side votes against
        pt = mid + sign * 28.0 * nrm
        sx_, sy_ = ((pt[:, 0] - gx0) / CELL).astype(int), ((pt[:, 1] - gy0) / CELL).astype(int)
        okk = (sx_ >= 0) & (sx_ < NX) & (sy_ >= 0) & (sy_ < NY)
        l = lab[sy_[okk] * NX + sx_[okk]]
        np.add.at(vote, l[l > 0], sign)
sea = (vote[lab] > 0).reshape(NY, NX)
print(f'{n_lab} regions left by the coastline; {int((vote[1:] > 0).sum())} of them are sea')
sea_share = float(sea.mean())
bix, biy = ((b_cen[:, 0] - gx0) / CELL).astype(int), ((b_cen[:, 1] - gy0) / CELL).astype(int)
okb = (bix >= 0) & (bix < NX) & (biy >= 0) & (biy < NY)
in_sea = float(sea[biy[okb], bix[okb]].mean())
print(f'sea fills {100 * sea_share:.0f}% of the grid; buildings whose centre falls in the sea mask: {100 * in_sea:.2f}% ({time.time() - t0:.0f} s)')
assert 0.05 < sea_share < 0.95 and in_sea < 0.02, 'the coastline leaks (the sea fills the land) or the sea seeds are on land'
# ---------------------------------------------------------------- draw
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['land'])
ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect('equal', adjustable='box')
rgba = np.zeros((NY, NX, 4)); rgba[sea] = [int(PAL['sea'][i:i + 2], 16) / 255 for i in (1, 3, 5)] + [1.0]
ax.imshow(rgba, extent=(gx0, gx0 + NX * CELL, gy0, gy0 + NY * CELL), origin='lower', interpolation='nearest', zorder=1)
ax.add_collection(LineCollection(COAST, colors=PAL['coast'], linewidths=0.6, zorder=2))
for ring in port_areas:
    ax.add_patch(Polygon(ring, closed=True, fc=PAL['accent'], ec=PAL['accent'], alpha=0.16, lw=0, zorder=3))
    ax.add_patch(Polygon(ring, closed=True, fc='none', ec=PAL['accent'], lw=0.5, zorder=4))
ax.add_collection(LineCollection(pier_lines, colors=PAL['accent'], linewidths=1.6, capstyle='round', zorder=6))
norm = [r for r, f in zip(B, flag) if not f]; port_b = [r for r, f in zip(B, flag) if f]
ax.add_collection(PolyCollection(norm, facecolors=PAL['ink'], edgecolors=PAL['ink'], linewidths=0.15, zorder=5))
ax.add_collection(PolyCollection(port_b, facecolors=PAL['accent'], edgecolors=PAL['accent'], linewidths=0.2, zorder=7))
for p, k in zip(PTS, PT_KIND):
    if k == 'crane':
        ax.plot([p[0]], [p[1]], marker='^', ms=3.2, color=PAL['accent'], mec='white', mew=0.4, zorder=8)
    elif k == 'ferry_terminal':
        ax.plot([p[0]], [p[1]], marker='s', ms=4.5, color=PAL['accent'], mec='white', mew=0.6, zorder=8)
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, PW); pg.set_ylim(0, PH); pg.set_axis_off(); pg.set_zorder(5); pg.patch.set_alpha(0)
M_PER_IN = FW / PW
to_pg = lambda x, y: ((x - XL[0]) / M_PER_IN, (y - YL[0]) / M_PER_IN)
HALO = [pe.withStroke(linewidth=3, foreground='white')]
def T(x, y, s, **kw):
    kw.setdefault('ha', 'left'); kw.setdefault('va', 'center'); kw.setdefault('color', PAL['ink']); kw.setdefault('zorder', 9)
    return pg.text(x, y, s, **kw)
is_sea = lambda x, y: bool(sea[int((y - gy0) / CELL), int((x - gx0) / CELL)])
def sea_label(name, x, y, half_w=900.0):
    """put a label in the sea straight north of (x, y), clear of the coast"""
    ly = y + 250.0
    while not (is_sea(x - half_w, ly) and is_sea(x + half_w, ly) and is_sea(x, ly + 250.0)):
        ly += 60.0
        assert ly < y + 6000, f'no sea found for {name}'
    px_, py_ = to_pg(x, ly)
    T(px_, py_, name, fontsize=11.5, fontweight='bold', color=PAL['accent'], ha='center', path_effects=HALO)
cr = PTS[[i for i, k in enumerate(PT_KIND) if k == 'crane']]
east, west = cr[cr[:, 0] > fr_u[0] + 1500], cr[cr[:, 0] < fr_u[0] - 3000]                  # the cranes of the old port (east) and of the Doraleh terminals (west)
assert len(east) and len(west), 'no cranes found to place the two port labels'
sea_label('Port of Djibouti', east[:, 0].mean(), east[:, 1].max(), half_w=1100)
sea_label('Doraleh', west[:, 0].mean(), west[:, 1].max(), half_w=700)
T(0.7, 1.75, 'Djibouti', fontsize=46, fontweight='bold', path_effects=[pe.withStroke(linewidth=7, foreground='white')])
T(0.72, 1.12, 'Every mapped building in black; the port in orange-red', fontsize=12.5, color=PAL['muted'], path_effects=[pe.withStroke(linewidth=4, foreground='white')])
sb = 2000.0 / M_PER_IN
sxp, syp = PW - 0.7 - sb, 1.12
pg.plot([sxp, sxp + sb], [syp, syp], color=PAL['ink'], lw=2.2, solid_capstyle='butt', zorder=9)
for xx in (sxp, sxp + sb):
    pg.plot([xx, xx], [syp - 0.07, syp + 0.07], color=PAL['ink'], lw=1.2, zorder=9)
T(sxp + sb / 2, syp + 0.2, '2 km', fontsize=10, ha='center', va='bottom')
T(PW - 0.7, 0.62, '© OpenStreetMap contributors', fontsize=9.5, ha='right', color=PAL['muted'])
fig.savefig(OUTPUT / f'{STEM}.png', dpi=DPI, facecolor=PAL['land'])
print('saved', OUTPUT / f'{STEM}.png', f'({time.time() - t0:.0f} s)')
with open(OUTPUT / 'Djibouti_Figure_Ground_Counts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['quantity', 'value'])
    for k, v in counts.items():
        w.writerow([k, v])
(OUTPUT / 'Djibouti_Figure_Ground_Key_numbers.json').write_text(json.dumps(dict(png=f'{STEM}.png', dpi=DPI, pbf_sha256=PBF_SHA, counts=counts, frame_m=[FW, FH], m_per_pixel=round(M_PER_IN / DPI, 2), crs='EPSG:32638',
                                                                                  sea_share_of_grid=round(sea_share, 3), buildings_in_sea_mask_pct=round(100 * in_sea, 3),
                                                                                  port_rule=dict(edge_m=PORT_EDGE_M, crane_m=PORT_CRANE_M, link_m=PORT_LINK_M)), indent=2), encoding='utf-8')
