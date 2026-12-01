"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers around Somalia. Version 1.

Every seismic station that four open data centres (EarthScope, GEOFON, EPOS-France, Raspberry Shake) list in the box 30 to 62 E, 5 S to 24 N, as one dot for each site; the dot grows with the years the site was listed as listening. Terracotta: listed as operating on the day of the download
(18 November 2026); teal: ended. None of the 2,497 sites is inside Somalia. Rings round Hargeisa mark the nearest site ever listed and the nearest listed as operating. Equirectangular projection, true scale at 9.5 N.
Reads data/ (made by prepare_data.py and validate_stations.py): sites.csv, countries.csv, geometry.npz, seismic_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Seismic_Network_Day24_Network_v1.png, Seismic_Network_by_Country.csv and Seismic_Network_Key_numbers.json.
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

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Seismic_Network_Day24_Network_v1'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, LANDC, COASTC, BORDERC = PAL['ink'], PAL['band'], '#8F8872', '#C9BFA8'

L = json.loads((DATA / 'seismic_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed']
R, LON0, LAT0 = L['projection']['radius_km'], L['projection']['lon0'], L['projection']['lat0']
W, S, E, N = L['box_lon_lat']
z = np.load(DATA / 'geometry.npz'); lxy, loff, bxy, boff = z['land_xy'].astype(float), z['land_off'], z['line_xy'].astype(float), z['line_off']
sxy, soff = z['somalia_xy'].astype(float), z['somalia_off']
sx, sy, syr, sopen, scty = z['site_x'], z['site_y'], z['site_years'], z['site_open'], z['site_country']
hgx, hgy = z['place_hg']; mgx, mgy = z['place_mg']
sites = list(csv.DictReader(open(DATA / 'sites.csv', newline='', encoding='utf-8'))); assert len(sites) == len(sx) == L['sites']
cty = {r['country_code']: r for r in csv.DictReader(open(DATA / 'countries.csv', newline='', encoding='utf-8'))}


def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))
def circle(lat, lon, km, n=361):
    d, p, l0 = km / R, math.radians(lat), math.radians(lon); th = np.radians(np.linspace(0, 360, n)); la = np.arcsin(math.sin(p) * math.cos(d) + math.cos(p) * math.sin(d) * np.cos(th))
    lo = l0 + np.arctan2(np.sin(th) * math.sin(d) * math.cos(p), math.cos(d) - math.sin(p) * np.sin(la)); return proj(np.degrees(lo), np.degrees(la))


# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
TOP_H = 1.45
XL, XR = proj(W, 0)[0], proj(E, 0)[0]; YB, YT = proj(0, S)[1], proj(0, N)[1]
MW = 9.8; MH = MW * (YT - YB) / (XR - XL); MX0 = (PW - MW) / 2; MY1 = PH - TOP_H - 0.10; MY0 = MY1 - MH
KM_IN = (XR - XL) / 1000 / MW
page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(PAL['bg']); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
ax.add_collection(PolyCollection([lxy[loff[i]:loff[i + 1]] for i in range(len(loff) - 1)], facecolors=LANDC, edgecolors=COASTC, linewidths=0.5, zorder=2))
ax.add_collection(PolyCollection([sxy[soff[i]:soff[i + 1]] for i in range(len(soff) - 1)], facecolors='#F4DED3', edgecolors='none', linewidths=0, zorder=2.5))      # Somalia (Natural Earth SOM and SOL together), tinted: no site inside
ax.add_collection(LineCollection([bxy[boff[i]:boff[i + 1]] for i in range(len(boff) - 1)], colors=BORDERC, linewidths=0.55, zorder=3))
# rings round Hargeisa: the nearest site ever listed and the nearest listed as operating
hg = L['hargeisa']; r_any = L['nearest']['Hargeisa']['any'][0]['km']; r_open = L['nearest']['Hargeisa']['open'][0]['km']
for km, ls in ((r_any, (0, (4, 2.5))), (r_open, (0, (1.2, 2.2)))):
    cxx, cyy = circle(hg['lat'], hg['lon'], km); ax.plot(cxx, cyy, color=INK, lw=0.9, ls=ls, zorder=5)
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

# ---------------------------------------------------------------- labels
labels = []
def country_label(lon, lat, name, line2, colour=INK, c2=PAL['muted'], big=False, ha='center'):
    px, py = (float(v[0]) for v in page(*proj(np.array([lon]), np.array([lat]))))
    a = T(px, py + 0.09, name, fontsize=10.5 if big else 8.8, fontweight='bold', color=colour, ha=ha, zorder=12, path_effects=halo())
    b = T(px, py - 0.10, line2, fontsize=9.2 if big else 8.0, color=c2, ha=ha, zorder=12, path_effects=halo(), fontweight='bold' if big else 'normal'); labels.extend([a, b])
sy_ = lambda code: float(cty[code]['station_years'])
country_label(43.4, 6.6, 'ETHIOPIA', f"{sy_('ETH'):,.0f} station-years")
country_label(38.7, 3.0, 'KENYA', f"{sy_('KEN'):,.0f} station-years")
country_label(36.9, -4.15, 'TANZANIA', f"{sy_('TZA'):,.0f} station-years")
country_label(32.7, 2.0, 'UGANDA', f"{sy_('UGA'):,.0f} station-years")
country_label(57.2, 20.6, 'OMAN', f"{sy_('OMN'):,.0f} station-years")
country_label(47.6, 15.2, 'YEMEN', f"{sy_('YEM'):,.0f} station-years")
country_label(44.0, 21.2, 'SAUDI ARABIA', f"{sy_('SAU'):,.0f} station-years")
country_label(33.2, 17.5, 'SUDAN', 'none listed', c2=PAL['terra'])
country_label(33.4, 7.2, 'SOUTH SUDAN', 'none listed', c2=PAL['terra'])
country_label(46.6, 3.6, 'SOMALIA', 'no site listed', colour=PAL['terra'], c2=PAL['terra'], big=True)
# places and the rings' labels
for nm, (px_, py_), dx, dy, ha in (('Hargeisa', (hgx, hgy), 0.0, 0.0, 'left'), ('Mogadishu', (mgx, mgy), 0.12, -0.02, 'left')):
    px, py = (float(v) for v in page(px_, py_)); pg.plot([px], [py], marker='D', ms=6.5, mfc=PAL['ochre'], mec=INK, mew=0.8, zorder=13)
    if nm == 'Mogadishu': labels.append(T(px + dx, py + dy, nm, fontsize=9.0, fontweight='bold', ha=ha, zorder=12, path_effects=halo()))
hx, hy = (float(v) for v in page(hgx, hgy))
n_any, n_open = L['nearest']['Hargeisa']['any'][0], L['nearest']['Hargeisa']['open'][0]
months = round(n_any['years'] * 12)
assert n_open['id'] == 'G.ATD' and n_open['country'] == 'DJI' and n_open['first_start'].startswith('1993'), n_open          # the text below names Arta, in Djibouti, since 1993
assert L['nearest']['Mogadishu']['open'][0]['country'] == 'KEN' and n_any['id'] == 'ZF.BOBE'
ring_lab = [T(hx + 0.95, hy - 0.52, 'Hargeisa', fontsize=9.6, fontweight='bold', zorder=12, path_effects=halo()),
            T(hx + 0.95, hy - 0.74, f"{n_any['km']:.0f} km to the nearest site ever listed:", fontsize=8.2, zorder=12, path_effects=halo()),
            T(hx + 0.95, hy - 0.90, f"a station that listened for {months} months in {n_any['first_start'][:4]}", fontsize=8.2, color=PAL['muted'], zorder=12, path_effects=halo()),
            T(hx + 0.95, hy - 1.10, f"{n_open['km']:.0f} km to the nearest listed as operating:", fontsize=8.2, zorder=12, path_effects=halo()),
            T(hx + 0.95, hy - 1.26, 'Arta, in Djibouti, since 1993', fontsize=8.2, color=PAL['muted'], zorder=12, path_effects=halo())]
labels.extend(ring_lab)
# leaders from the labels to the rings (to the point of each ring that lies to the south-east of Hargeisa)
for km, yy in ((n_any['km'], hy - 0.82), (n_open['km'], hy - 1.18)):
    th = math.radians(150); ex = hx + km / KM_IN * math.sin(th) * 0.99; ey = hy + km / KM_IN * math.cos(th) * 0.99
    pg.plot([hx + 0.92, ex], [yy, ey], color=INK, lw=0.55, zorder=11)
mo = L['nearest']['Mogadishu']; mx, my = (float(v) for v in page(mgx, mgy))
labels.append(T(mx + 0.12, my - 0.22, f"{mo['open'][0]['km']:.0f} km to the nearest listed as operating (Kenya)", fontsize=8.2, zorder=12, path_effects=halo())); labels.append(T(mx + 0.12, my - 0.38, f"{mo['any'][0]['km']:.0f} km to the nearest ever listed", fontsize=8.2, color=PAL['muted'], zorder=12, path_effects=halo()))

# ---------------------------------------------------------------- scale bar (in the frame, lower right)
SB = 500.0 / KM_IN; SBX = MX0 + MW - 2.95 - SB; SBY = MY0 + 0.40
pg.add_patch(Rectangle((SBX - 0.17, MY0 + 0.10), SB + 0.34, 0.62, fc=PAL['band'], ec='none', alpha=0.9, zorder=9))
pg.plot([SBX, SBX + SB], [SBY, SBY], color=INK, lw=2.0, solid_capstyle='butt', zorder=11)
for xx in (SBX, SBX + SB): pg.plot([xx, xx], [SBY - 0.06, SBY + 0.06], color=INK, lw=1.1, zorder=11)
T(SBX + SB / 2, SBY + 0.19, '500 km', fontsize=8.2, ha='center')

# ---------------------------------------------------------------- title band
t_kick = T(PW / 2, PH - 0.40, '#30DAYMAPCHALLENGE 2026  ·  DAY 24  ·  NETWORK', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.86, chr(0x200A).join('THE SEISMOMETERS AROUND SOMALIA'), ha='center', fontsize=16.0, fontweight='bold')
ns = L['sites']
t_sub = T(PW / 2, PH - 1.21, f"None of the {ns:,} sites listed by open data centres is inside Somalia. The nearest to Hargeisa listened for {months} months in {n_any['first_start'][:4]}.", ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- key
KY = MY0 - 0.38
pg.scatter([MX0 + 0.12], [KY], s=size(np.array([0.3])), c=PAL['teal'], alpha=0.55, linewidths=0, zorder=11); T(MX0 + 0.30, KY, 'ended', fontsize=8.6)
pg.scatter([MX0 + 1.18], [KY], s=size(np.array([0.3])) + 8, c=PAL['terra'], edgecolors=INK, linewidths=0.5, zorder=11); T(MX0 + 1.36, KY, f"listed as operating ({L['sites_listed_as_operating']})", fontsize=8.6)
x0k = MX0 + 4.55; T(x0k - 0.12, KY, 'size: years listened', fontsize=8.6, ha='right')
for k, (yy_, lab) in enumerate(((0.01, 'under a week'), (1, '1 year'), (5, '5 years'), (15, '15 years or more'))):
    cx = x0k + 0.2 + (0, 1.35, 2.25, 3.1)[k]; pg.scatter([cx], [KY], s=size(np.array([yy_])), c=PAL['teal'], alpha=0.75, linewidths=0, zorder=11); T(cx + 0.14, KY, lab, fontsize=8.4)
NOTE = (f"A site is a station code at one place. Station-years: the years each site was listed as listening, added up. Dashed rings: Hargeisa's nearest site ever listed and nearest listed as operating. "
        f"{L['sites_under_1_year']:,} of the {ns:,} sites ({L['share_sites_under_1_year_pct']:.0f}%) listened for under a year; {L['network_9B']['sites']:,} of them, in Kenya, for about two days.")
for k, line in enumerate(textwrap.wrap(NOTE, 150)): T(MX0, KY - 0.32 - 0.17 * k, line, fontsize=7.8, color=PAL['muted'])

# ---------------------------------------------------------------- sources
isc = L['isc_registry_check']
SOURCES = (('Data', "Station lists of EarthScope (data archive operated by EarthScope Consortium, NSF award 2435260), GEOFON (GFZ Potsdam; GE network doi 10.14470/TR560404), EPOS-France (RESIF; G network doi 10.18715/GEOSCOPE.G) and Raspberry Shake "
                    "(data powered by Raspberry Shake, S.A., a citizen-science project, doi 10.7914/SN/AM; positions rounded to 0.1 degree), asked through the FDSN federator on 18 November 2026. Network SY (synthetic) left out. Listed as operating: an epoch with no end date."),
           ('Check', f"International Seismograph Station Registry (International Seismological Centre 2026, doi 10.31905/EL3FQQ40): {isc['rows']} stations in a box that holds Somalia, none inside it. Two sites lie within 5 km of Somalia's border; Natural Earth places them in Djibouti and Ethiopia."),
           ('Land', 'Natural Earth 1:50m land and 1:10m borders (public domain). Made with Natural Earth. Equirectangular projection, true scale at 9.5° N.'))
SY = KY - 1.17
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
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t in pg.texts:
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > 0.15, ('text outside the page margins', t.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
lb = [(t.get_text(), t.get_window_extent(rnd)) for t in labels]
for i in range(len(lb)):
    assert lb[i][1].x0 / DPI > MX0 + 0.03 and lb[i][1].x1 / DPI < MX0 + MW - 0.03 and lb[i][1].y0 / DPI > MY0 + 0.03 and lb[i][1].y1 / DPI < MY1 - 0.03, ('label outside the frame', lb[i][0])
    for j in range(i + 1, len(lb)):
        a, b = lb[i][1], lb[j][1]; assert a.x1 <= b.x0 or b.x1 <= a.x0 or a.y1 <= b.y0 or b.y1 <= a.y0, ('labels overlap', lb[i][0], lb[j][0])
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in; {KM_IN:.1f} km per inch; sites drawn {len(sx):,}; operating {int(sopen.sum())}')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Seismic_Network_by_Country.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['country_code', 'country', 'sites', 'sites_listened_1_year_or_more', 'sites_under_1_year', 'station_years', 'listed_as_operating', 'first_year'])
    for code, r in cty.items(): w.writerow([r['country_code'], r['country'], r['sites'], r['sites_listened_1_year_or_more'], r['sites_under_1_year'], r['station_years'], r['listed_as_operating'], r['first_year']])
(OUTPUT / 'Seismic_Network_Key_numbers.json').write_text(json.dumps(dict(
    as_of_utc=L['as_of_utc'], sites=ns, sites_in_somalia=L['somalia']['sites'], sites_listed_as_operating=L['sites_listed_as_operating'], station_years_total=L['station_years_total'], sites_under_1_year=L['sites_under_1_year'], share_sites_under_1_year_pct=L['share_sites_under_1_year_pct'], network_9B=L['network_9B'],
    hargeisa_nearest_any=n_any, hargeisa_nearest_open=n_open, mogadishu_nearest_any=mo['any'][0], mogadishu_nearest_open=mo['open'][0], somalia_distance_to_nearest_site=L['somalia_distance_to_nearest_site'], isc_registry_check=isc, km_per_inch=round(KM_IN, 2)), indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
