"""What the owner's own OpenStreetMap extract (BBBike geopackage, 24 Dec 2026) has that the Overture release does not. python3 gpkg_compare.py file.gpkg -> printed numbers, raw/city/gpkg.pkl"""
import sqlite3, sys, re, collections, pickle, os
import pyarrow.parquet as pq
C=os.path.join(os.path.dirname(__file__),'../raw/city'); c=sqlite3.connect(sys.argv[1])
tag=re.compile(r'"((?:[^"\\]|\\.)*)"=>"((?:[^"\\]|\\.)*)"'); T=lambda s:dict(tag.findall(s or ''))
B=(77.462,12.861,77.761,13.061)
def ids(n,cols=()):
    t=pq.read_table(os.path.join(C,n+'.pq'),columns=['sources',*cols]).to_pylist(); o={}
    for r in t:
        for s in r['sources'] or []:
            m=re.match(r'([nwr])(\d+)',s.get('record_id') or '')
            if m: o.setdefault(m[1]+m[2],[]).append(r)
    return o
seg=ids('seg',['names','class','road_flags']); print('overture ways',len(seg))
R={}; new=collections.Counter(); newname=collections.Counter(); allc=collections.Counter(); keys=collections.Counter(); kn=0; length=collections.Counter()
for i,n,h,t in c.execute('select osm_id,name,highway,other_tags from lines where highway is not null'):
    d=T(t); allc[h]+=1; w=seg.get('w'+i); nm=n
    for k in d: keys[k]+=1
    if 'name:kn' in d: kn+=1
    if not w: new[h]+=1; R[i]=(h,n,d,'new')
    elif n and not any((x['names'] or {}).get('primary') for x in w): newname[h]+=1; R[i]=(h,n,d,'name')
    else: R[i]=(h,n,d,'')
print('ways',sum(allc.values()),'not in overture',sum(new.values()),new.most_common(8)); print('name only in the file',sum(newname.values()),newname.most_common(6)); print('kannada',kn); print('road tags',keys.most_common(30))
import numpy as np, shapely, struct
from scipy.spatial import cKDTree
it=pq.read_table(os.path.join(C,'infra.pq'),columns=['class','geometry','names']).to_pylist(); ct=collections.Counter(r['class'] for r in it); print('overture things',ct.most_common(30))
G=shapely.centroid(shapely.from_wkb([r['geometry'] for r in it])); near=cKDTree(np.c_[shapely.get_x(G)*108.6,shapely.get_y(G)*110.6]); it=None
kc=pq.read_table(os.path.join(C,'seg.pq'),columns=['names']).to_pylist(); print('overture roads with a kannada name',sum('kn' in dict((r['names'] or {}).get('common') or []) for r in kc)); kc=None
def xy(g): h=8+[0,32,48,48,64][g[3]>>1&7]; return struct.unpack('<dd',g[h+5:h+21])
pt=collections.Counter(); miss=collections.Counter(); pk=0; pn=0
for i,n,h,t,g in c.execute('select osm_id,name,highway,other_tags,geom from points'):
    d=T(t); k=h or next((a+'='+d[a] for a in ('amenity','shop','railway','public_transport','natural','tourism','historic','office','power','barrier','leisure','emergency','man_made') if a in d),'other'); pt[k]+=1; x,y=xy(g); miss[k]+= near.query([x*108.6,y*110.6])[0]>.004; pn+=bool(n); pk+='name:kn' in d
print('points named',pn,'kannada',pk); print([(k,v,miss[k]) for k,v in pt.most_common(45)])
m=collections.Counter(); mk=0
for b,a,s,n,t,l in c.execute('select building,amenity,shop,name,other_tags,leisure from multipolygons'):
    d=T(t)
    if b: m['building']+=1; m['levels']+='building:levels' in d; m['height']+='height' in d; m['named building']+=bool(n); m['street address']+='addr:street' in d; m['house number']+='addr:housenumber' in d; m['colour']+='building:colour' in d or 'roof:colour' in d
    if a: m['amenity '+a]+=1
    if l: m['leisure '+l]+=1
    mk+='name:kn' in d
print('areas',m.most_common(40),'kannada',mk); pickle.dump(R,open(os.path.join(C,'gpkg.pkl'),'wb'))
