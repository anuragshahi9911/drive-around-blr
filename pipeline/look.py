"""Draws a piece of the plan: python look.py lon lat metres out.png"""
import sys; from common import *; import s2_streets as S; from PIL import Image, ImageDraw; from s1_read import osm
lon,lat,m=map(float,sys.argv[1:4]); x,z=project(lon,lat); N=1100; q=N/m; f=lambda c:[((a-x+m/2)*q,(b-z+m/2)*q) for a,b in np.asarray(c)[:,:2]]
im=Image.new('RGB',(N,N),(214,205,180)); d=ImageDraw.Draw(im); bb=shapely.box(x-m/2,z-m/2,x+m/2,z+m/2) if 'shapely' in globals() else None
import shapely; bb=shapely.box(x-m/2,z-m/2,x+m/2,z+m/2)
def P(gs,col):
    for g in gs:
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon' and p.intersects(bb): d.polygon(f(p.exterior.coords),fill=col); [d.polygon(f(h.coords),fill=(214,205,180)) for h in p.interiors]
A=osm()[2]; P([g for _,g,t in A if t.get('leisure') in('park','garden','pitch','playground')],(150,190,120)); P([g for _,g,t in A if t.get('natural')=='water'],(120,160,210)); P([p for _,p,_ in S.parcels()],(190,175,150)); r=S.road(); P([r.intersection(bb)],(80,80,84)); P([g for _,g,t in A if 'building' in t],(200,110,80))
Pn,E,_=S.graph()
for e in E:
    if shapely.LineString(e['p']).intersects(bb): d.line(f(e['p']),fill=(255,255,0) if not e['bridge'] else (255,0,255),width=2)
    
im.save(sys.argv[4])
