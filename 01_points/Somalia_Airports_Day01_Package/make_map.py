import csv, json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib import patheffects as pe

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
OUTPUT.mkdir(exist_ok=True)
OUT = OUTPUT / 'Somalia_Airports_Day01_Points.png'
countries = json.loads((DATA/'countries.geojson').read_text())['features']
rows = [r for r in csv.DictReader((DATA/'ourairports.csv').open()) if r['iso_country']=='SO' and r['type'] != 'closed']
assert len(rows) == 40
BG='#081D2A'; LAND='#112F3C'; TARGET='#1B4855'; BORDER='#41606A'
WHITE='#F0F4EC'; MUTED='#99B2B8'; GOLD='#FFCB69'; CYAN='#7DDBCC'; ORANGE='#F28B65'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':WHITE,'axes.labelcolor':MUTED})
fig = plt.figure(figsize=(12,14), facecolor=BG)
ax = fig.add_axes([.055,.19,.89,.60],facecolor=BG)
coslat=math.cos(math.radians(7.5)); kmdeg=math.pi*6371.0088/180
relief_info=json.loads((DATA/'esri_shaded_relief_export.json').read_text())
e=relief_info['response']['extent']
ax.imshow(plt.imread(DATA/'esri_shaded_relief.png'), extent=[e['xmin']*coslat,e['xmax']*coslat,e['ymin'],e['ymax']], origin='upper', zorder=0, interpolation='bilinear')
def xy(lon,lat): return np.asarray(lon)*coslat,np.asarray(lat)
def rings(f):
    c=f['geometry']['coordinates']
    return c if f['geometry']['type']=='MultiPolygon' else [c]
def draw_country(f,fc,ec,lw,z=2):
    for poly in rings(f):
        ring=np.asarray(poly[0]); x,y=xy(ring[:,0],ring[:,1])
        ax.add_patch(Polygon(np.c_[x,y],closed=True,facecolor=fc,edgecolor=ec,lw=lw,zorder=z))
for f in countries:
    draw_country(f,'none','#778087',.45)
for f in countries:
    if f['properties']['ADMIN'] in ['Somalia','Somaliland']:
        draw_country(f,'none','#475C65',.65,3)
# The shared de facto line is differentiated from the external outline.
som = next(f for f in countries if f['properties']['ADMIN']=='Somalia')
sol = next(f for f in countries if f['properties']['ADMIN']=='Somaliland')
a={tuple(p) for poly in rings(som) for p in poly[0]}
for poly in rings(sol):
    chain=[]
    for p in poly[0]:
        if tuple(p) in a:
            chain.append(p)
        else:
            if len(chain)>1:
                q=np.asarray(chain);ax.plot(*xy(q[:,0],q[:,1]),color='#627783',lw=.6,ls=(0,(3,3)),zorder=4)
            chain=[]
    if len(chain)>1:
        q=np.asarray(chain);ax.plot(*xy(q[:,0],q[:,1]),color='#627783',lw=.6,ls=(0,(3,3)),zorder=4)

# Quiet graticule, behind all airport symbols.
for lon in [40,44,48,52]:
    ax.plot(*xy([lon,lon],[-2,13]),color='#54717A',alpha=.15,lw=.5,zorder=1)
    ax.text(lon*coslat,-1.67,f'{lon}°E',ha='center',fontsize=8,color='#526773')
for lat in [0,4,8,12]:
    ax.plot(*xy([39.4,52.4],[lat,lat]),color='#54717A',alpha=.15,lw=.5,zorder=1)
    ax.text(39.47*coslat,lat+.06,f'{lat}°'+('N' if lat else ''),fontsize=8,color='#526773')

for name,lon,lat in [('ETHIOPIA',42.9,6.9),('KENYA',40.4,.2),('YEMEN',48.3,12.55)]:
    ax.text(*xy(lon,lat),name,ha='center',fontsize=11,color='#56646B',fontweight='medium',zorder=5)
ax.text(*xy(47.4,11.85),'G U L F   O F   A D E N',fontsize=9,color='#466B80',ha='center',zorder=5)
ax.text(*xy(50.65,4.2),'INDIAN\nOCEAN',fontsize=15,color='#496D80',ha='center',va='center',linespacing=1.8,fontstyle='italic',alpha=.85,zorder=5)

styles={'small_airport':('#007D83',33),'medium_airport':('#B37A0B',83),'large_airport':('#CE5038',125)}
for kind,(color,size) in styles.items():
    subset=[r for r in rows if r['type']==kind]
    x,y=xy([float(r['longitude_deg']) for r in subset],[float(r['latitude_deg']) for r in subset])
    if kind=='large_airport': ax.scatter(x,y,s=size*3,color=color,alpha=.10,edgecolor='none',zorder=7)
    ax.scatter(x,y,s=size,c=color,edgecolor='#FFFFFF',linewidth=.9,zorder=8)

# Leader lines keep labels clear of points and coastlines.
labels={
 'HCMH':('Hargeisa\nEgal International',43.7,8.78,'right'),
 'HCMI':('Berbera',44.9,10.93,'center'),
 'HCMF':('Bosaso\nBender Qassim',49.2,12.0,'left'),
 'HCMU':('Erigavo',46.8,10.05,'right'),
 'HCMW':('Garowe',47.85,8.25,'right'),
 'HCMR':('Galkayo',46.85,7.08,'right'),
 'HCMN':('Beledweyne',44.75,5.25,'right'),
 'HCMB':('Baidoa',43.1,2.65,'right'),
 'HCMM':('Mogadishu\nAden Adde International',46.25,1.55,'left'),
 'HCMK':('Kismayo',43.1,-.65,'left'),
 'SO-0019':('Doolow',41.45,4.65,'right'),
}
for r in rows:
    if r['ident'] in labels:
        label,lx,ly,ha=labels[r['ident']]
        p=xy(float(r['longitude_deg']),float(r['latitude_deg']))
        ax.annotate(label,xy=p,xytext=xy(lx,ly),fontsize=10.5,ha=ha,va='center',color='#132E3D',linespacing=1.45,
                    arrowprops={'arrowstyle':'-','color':'#536C76','linewidth':.65,'shrinkA':5,'shrinkB':7},
                    path_effects=[pe.withStroke(linewidth=3.2,foreground='#F4F3EB')],zorder=10)

ax.set_xlim(*xy(np.array([39.4,52.4]),0)[0]);ax.set_ylim(-1.9,13)
ax.set_aspect('equal');ax.axis('off')
# North arrow and a scale measured at the projection's standard parallel.
x0,y0=xy(51.7,10.3)
ax.annotate('',xy=(x0,y0+.7),xytext=(x0,y0),arrowprops={'arrowstyle':'-|>','color':'#163845','lw':1.1,'mutation_scale':12},zorder=11)
ax.text(x0,y0+.83,'N',ha='center',fontsize=9,color='#163845')
sx,sy=xy(48.9,-1.15); seg=100/kmdeg
for i in range(3):
    ax.add_patch(Rectangle((sx+i*seg,sy),seg,.065,facecolor='#163845' if i%2==0 else '#FFFFFF',edgecolor='#163845',lw=.5,zorder=10))
for i in [0,1,3]:ax.text(sx+i*seg,sy-.22,str(i*100)+(' km' if i==3 else ''),ha='center',fontsize=7.5,color='#163845')

# Editorial header.
fig.text(.075,.94,'#30DAYMAPCHALLENGE',fontsize=10,color=CYAN,fontweight='bold')
fig.text(.075,.875,'SOMALIA',fontsize=45,fontweight='bold')
fig.text(.075,.838,'Airports & airfields',fontsize=23,color=WHITE)
fig.text(.925,.88,'01',fontsize=72,fontweight='bold',ha='right',color='#28505D')
fig.text(.923,.838,'POINTS',fontsize=12,fontweight='bold',ha='right',color=CYAN)
fig.add_artist(plt.Line2D([.075,.925],[.814,.814],color='#325461',lw=.8))

# Legend and source notes occupy a dedicated band below the map.
fig.add_artist(plt.Line2D([.075,.925],[.18,.18],color='#325461',lw=.8))
fig.text(.075,.147,'40',fontsize=36,fontweight='bold',color=WHITE)
fig.text(.165,.15,'mapped airports\nand airfields',fontsize=11,color=MUTED,linespacing=1.5,va='center')
for x,kind,title in [(.49,'large_airport','Large · 3'),(.655,'medium_airport','Medium · 2'),(.825,'small_airport','Small · 35')]:
    color,size=styles[kind]
    fig.add_artist(plt.Line2D([x],[.151],marker='o',markersize=math.sqrt(size)*.8,markerfacecolor=color,markeredgecolor=BG,transform=fig.transFigure))
    fig.text(x+.018,.151,title,fontsize=10,color=WHITE,va='center')
fig.text(.075,.104,'Airport categories follow OurAirports. Selected locations labelled.',fontsize=9,color=MUTED)
fig.text(.075,.085,'Closed-classified records excluded; current operations have not been verified.',fontsize=9,color=MUTED)
fig.text(.075,.061,'DATA  OurAirports  ·  BOUNDARIES  Natural Earth (de facto)',fontsize=8,color='#8CA6AE')
fig.text(.075,.045,'BASEMAP / RELIEF  Esri Shaded Relief · © 2014 Esri · Source elevation: USGS',fontsize=8,color='#8CA6AE')
fig.text(.075,.025,'Equidistant cylindrical · WGS 84 · 7.5° N standard parallel',fontsize=8,color='#8CA6AE')
fig.savefig(OUT,dpi=300,facecolor=BG)
print(OUT)
print('Dimensions: 3600 x 4200 px')
