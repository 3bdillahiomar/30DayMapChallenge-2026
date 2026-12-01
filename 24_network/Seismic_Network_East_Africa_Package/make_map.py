"""#30DayMapChallenge 2026 | Day 24: Network | The seismometers of East Africa. Version 3.

Every seismic station that five open data centres (EarthScope, GEOFON, EPOS-France, IPGP, Raspberry Shake) list in the box 23 to 52 E, 12.5 S to 18.8 N, as one dot for each site; the dot grows with the years the site was listed as listening. Terracotta: listed as operating on the day of the download
(18 November 2026); teal: ended. No country or area is named on the map and none is tinted or coloured apart: the land is one colour, and Natural Earth's boundary lines are drawn as Natural Earth classes them (solid for plain international lines, dashed for its other classes, one weight and one tone for all),
so that every unit Natural Earth draws, Somaliland among them, shows through its own lines. All numbers on the image are for the whole frame. Equirectangular projection, true scale at 3 N.
Version 2 printed each country's name with its station-years; the user asked for no country names, so version 3 has none (version 2 is kept in superseded/).
Reads data/ (made by prepare_data.py and validate_stations.py): sites.csv, countries.csv, geometry.npz, seismic_log.json, validation_log.json. No downloads. Needs only numpy and matplotlib.
Writes outputs/Seismic_Network_East_Africa_Day24_Network_v3.png, Seismic_Network_by_Country.csv and Seismic_Network_Key_numbers.json.
Optional environment variable MAP_DPI (default 300 = 3600 x 4200 px; 600 gives 7200 x 8400 px).
"""
import csv, json, math, os, textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection

ROOT = Path(__file__).resolve().parent
DATA, OUTPUT = ROOT / 'data', ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300'))
STEM = 'Seismic_Network_East_Africa_Day24_Network_v3'
OUT = OUTPUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436', ochre='#C68A0C')
INK, LANDC, COASTC, BORDERC, SEAC = PAL['ink'], PAL['band'], '#8F8872', '#9D937C', PAL['bg']

L = json.loads((DATA / 'seismic_log.json').read_text(encoding='utf-8')); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 10
R, LON0, LAT0 = L['projection']['radius_km'], L['projection']['lon0'], L['projection']['lat0']
W, S, E, N = L['box_lon_lat']
z = np.load(DATA / 'geometry.npz')
lxy, loff, cxy, coff, kxy, koff, khole = z['land_xy'].astype(float), z['land_off'], z['coast_xy'].astype(float), z['coast_off'], z['lake_xy'].astype(float), z['lake_off'], z['lake_hole']
bxy, boff, bcls = z['line_xy'].astype(float), z['line_off'], z['line_class']
sx, sy, syr, sopen = z['site_x'], z['site_y'], z['site_years'], z['site_open']
sites = list(csv.DictReader(open(DATA / 'sites.csv', newline='', encoding='utf-8'))); assert len(sites) == len(sx) == L['sites']
cty = {r['code']: r for r in csv.DictReader(open(DATA / 'countries.csv', newline='', encoding='utf-8'))}


def proj(lon, lat): return R * 1000 * math.cos(math.radians(LAT0)) * np.radians(np.asarray(lon) - LON0), R * 1000 * np.radians(np.asarray(lat))


# ---------------------------------------------------------------- page and frame
PW, PH = 12.0, 14.0
TOP_H = 1.35
XL, XR = proj(W, 0)[0], proj(E, 0)[0]; YB, YT = proj(0, S)[1], proj(0, N)[1]
MW = 9.3; MH = MW * (YT - YB) / (XR - XL); MX0 = (PW - MW) / 2; MY1 = PH - TOP_H - 0.10; MY0 = MY1 - MH
KM_IN = (XR - XL) / 1000 / MW
page = lambda x, y: (MX0 + (np.asarray(x) - XL) / (XR - XL) * MW, MY0 + (np.asarray(y) - YB) / (YT - YB) * MH)
plt.rcParams['font.family'] = 'DejaVu Sans'
fig = plt.figure(figsize=(PW, PH), dpi=DPI, facecolor=PAL['band'])
ax = fig.add_axes([MX0 / PW, MY0 / PH, MW / PW, MH / PH]); ax.set_xlim(XL, XR); ax.set_ylim(YB, YT); ax.set_aspect('equal', adjustable='box'); ax.set_facecolor(SEAC); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_color(PAL['muted']); sp.set_linewidth(0.9)
rings = lambda xy, off, idx=None: [xy[off[i]:off[i + 1]] for i in (range(len(off) - 1) if idx is None else idx)]
ax.add_collection(PolyCollection(rings(lxy, loff), facecolors=LANDC, edgecolors='none', linewidths=0, zorder=2))                                                                      # the land: Natural Earth's countries in the frame, one colour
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

# ---------------------------------------------------------------- key (in the sea, lower right), scale bar. There are no country or area names on the map.
KX = MX0 + MW - 2.55; KT = MY0 + 3.30; DY = 0.235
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
key_box = (KX - 0.10, SBY - 0.15, KX + 2.45, KT + 0.15)

# ---------------------------------------------------------------- title band
nfr, under, pct, nine, nop = L['sites'], L['sites_under_1_year'], L['share_sites_under_1_year_pct'], L['network_9B']['sites'], L['sites_listed_as_operating']
b9 = [s_ for s_ in sites if s_['network'] == '9B']; assert len(b9) == nine and {s_['first_start'][:4] for s_ in b9} <= {'2012', '2013'} and 1.5 < L['network_9B']['median_days'] < 3.5     # the note says: one network, in 2012 and 2013, about two days
assert pct > 50 and nop == int(sopen.sum())                                                                                               # the subtitle says "most listened for under a year"
t_kick = T(PW / 2, PH - 0.36, '#30DAYMAPCHALLENGE 2026  ·  DAY 24  ·  NETWORK', ha='center', fontsize=11, fontweight='bold', color=PAL['teal'])
t_title = T(PW / 2, PH - 0.80, chr(0x200A).join('THE SEISMOMETERS OF EAST AFRICA'), ha='center', fontsize=16.0, fontweight='bold')
t_sub = T(PW / 2, PH - 1.14, f"Most of the {nfr:,} sites that open data centres list in the area shown listened for under a year; {nop} are listed as operating.", ha='center', fontsize=10.0, color=PAL['muted'])

# ---------------------------------------------------------------- note and sources (below the frame)
KY = MY0 - 0.30
NOTE = (f"A site is a station code at one place; dot size is the years it was listed as listening, added up. The counts are for every site in the frame. "
        f"{under:,} of the {nfr:,} sites ({pct:.0f}%) listened for under a year; {nine:,} of them, from one network in 2012 and 2013, for about two days.")
note_t = [T(MX0, KY - 0.17 * k, line, fontsize=7.8, color=PAL['muted']) for k, line in enumerate(textwrap.wrap(NOTE, 160))]
SOURCES = (('Data', "Station lists of EarthScope (data archive operated by EarthScope Consortium, NSF award 2435260), GEOFON (GFZ Potsdam; GE doi 10.14470/TR560404), EPOS-France (RESIF; G doi 10.18715/GEOSCOPE.G), the IPGP Data Center "
                    "(data is made available through the IPGP Data Center, re3data.org 2021) and Raspberry Shake (data powered by Raspberry Shake, S.A., a citizen-science project, doi 10.7914/SN/AM; positions rounded to 0.1 degree), asked through the FDSN federator on 18 November 2026. "
                    "Listed as operating: an epoch with no end date."),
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
fig.canvas.draw()
rnd = fig.canvas.get_renderer()
for tx in (t_kick, t_title, t_sub):
    bb = tx.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4, (tx.get_text()[:30], bb.x0 / DPI, bb.x1 / DPI)
for t in pg.texts:
    bb = t.get_window_extent(rnd); assert bb.x0 / DPI > 0.4 and bb.x1 / DPI < PW - 0.4 and bb.y0 / DPI > 0.15, ('text outside the page margins', t.get_text()[:50], bb.x0 / DPI, bb.x1 / DPI, bb.y0 / DPI)
spx, spy = page(sx, sy); m_key = (spx > key_box[0]) & (spx < key_box[2]) & (spy > key_box[1]) & (spy < key_box[3]); assert not m_key.any(), ('dots lie under the key', [(sites[i]['id'], sites[i]['latitude'], sites[i]['longitude']) for i in np.nonzero(m_key)[0]])
assert key_box[0] > MX0 and key_box[2] < MX0 + MW and key_box[1] > MY0 and key_box[3] < MY0 + MH
for tx in pg.texts:                                                                  # nothing printed inside the frame except the key: no names, no numbers on the map
    bb = tx.get_window_extent(rnd)
    if bb.x0 / DPI > MX0 and bb.x1 / DPI < MX0 + MW and bb.y0 / DPI > MY0 and bb.y1 / DPI < MY0 + MH: assert bb.x0 / DPI >= key_box[0] and bb.x1 / DPI <= key_box[2] and bb.y0 / DPI >= key_box[1] and bb.y1 / DPI <= key_box[3], ('text inside the frame that is not the key', tx.get_text())
fig.savefig(OUT, dpi=DPI, facecolor=PAL['band'])
print('saved', OUT); print(f'frame {MW:.2f} x {MH:.2f} in; {KM_IN:.1f} km per inch; sites drawn {len(sx):,}; operating {int(sopen.sum())}; last source line at {last:.2f} in')

# ---------------------------------------------------------------- tables
with open(OUTPUT / 'Seismic_Network_by_Country.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(list(next(iter(cty.values())).keys()))
    for r in cty.values(): w.writerow(list(r.values()))
nearest = L['nearest']; b9u = V['9_border']['units']
(OUTPUT / 'Seismic_Network_Key_numbers.json').write_text(json.dumps(dict(
    as_of_utc=L['as_of_utc'], box_lon_lat=L['box_lon_lat'], sites_in_the_frame=nfr, sites_listed_as_operating_in_the_frame=nop, sites_under_1_year_in_the_frame=under, share_sites_under_1_year_in_the_frame_pct=pct, network_9B=L['network_9B'],
    sites_in_the_eleven_units=L['sites_in_the_eleven_units'], station_years_in_the_eleven_units=L['station_years_in_the_eleven_units'], units_with_no_site=L['units_with_no_site'], sites_listed_as_operating_in_the_eleven_units=L['operating_in_the_eleven_units'],
    sites_under_1_year_in_the_eleven_units=L['sites_under_1_year_in_the_eleven_units'], share_sites_under_1_year_in_the_eleven_units_pct=L['share_sites_under_1_year_in_the_eleven_units_pct'],
    hargeisa_nearest_any=nearest['Hargeisa']['any'][0], hargeisa_nearest_open=nearest['Hargeisa']['open'][0], mogadishu_nearest_any=nearest['Mogadishu']['any'][0], mogadishu_nearest_open=nearest['Mogadishu']['open'][0],
    distance_to_nearest_site_east_africa=L['distance_to_nearest_site_east_africa'], isc_registry_check=L['isc_registry_check'], sites_within_5_km_of_the_borders_of_the_units_with_no_site=b9u, km_per_inch=round(KM_IN, 2)), indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
