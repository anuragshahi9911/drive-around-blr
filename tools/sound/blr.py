"""What each spot of the city sounds like -> public/sound/places.bin (src/features/sound/places.ts).   python3 tools/sound/blr.py"""
import os, sys, re; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'pipeline'))
import numpy as np, shapely
from scipy import ndimage
from common import *
import s1_read as R, s2_streets as S
s = 64.; X0, Z0 = I0 * T, J0 * T; W, H = int((I1 - I0) * T / s), int((J1 - J0) * T / s)
def grid(x, z, v=None): a = np.zeros((H, W)); c, r = np.floor((np.asarray(x) - X0) / s).astype(int), np.floor((np.asarray(z) - Z0) / s).astype(int); ok = (c >= 0) & (c < W) & (r >= 0) & (r < H); np.add.at(a, (r[ok], c[ok]), 1. if v is None else np.asarray(v)[ok]); return a
soft = lambda a, k=1.1: ndimage.gaussian_filter(a, k); u8 = lambda a: np.clip(np.round(a), 0, 255).astype(np.uint8)
B = [b for b in R.stage('buildings', None) if not b['gone']]; c = np.array([(b['g'].centroid.x, b['g'].centroid.y) for b in B]); ar = np.array([b['g'].area for b in B]); hi = np.array([b['h'] for b in B]); foot = grid(*c.T, ar); wall = soft(grid(*c.T, ar * hi)) / np.maximum(soft(foot), 40); cover = soft(foot) / s ** 2
C = R.stage('covers', None); m = np.zeros((H * 16, W * 16)); gx, gz = np.meshgrid(X0 + (np.arange(W * 16) + .5) * 4, Z0 + (np.arange(H * 16) + .5) * 4); tree = shapely.STRtree([p for k in ('grass', 'wood', 'water') for q in C[k] for p in getattr(q, 'geoms', [q])]); hit = tree.query(shapely.points(gx.ravel(), gz.ravel()), predicate='within')[0]; m.ravel()[hit] = 1; green = soft(m.reshape(H, 16, W, 16).mean((1, 3)))
t = np.load(os.path.join(os.environ.get('BLR_OV', '/home/user/ov'), 'trees.npy')); lon = 77.5946 + t[:, 0] / (111195.08 * np.cos(np.radians(12.9716))); x, z = project(lon, 12.9716 - t[:, 1] / 111195.08); tall = np.clip(soft(grid(x, z, np.pi * (1 + t[:, 2] * .22) ** 2)) / s ** 2 * 6, 0, 1)
E = S.graph()[1]; [e.setdefault('cls', S.CLS[e['c']]) for e in E]; big = [e for e in E if e['cls'].startswith(('motorway', 'trunk'))]; mid = [e for e in E if e['cls'].startswith('primary')]; print('big', len(big), 'mid', len(mid), {e['cls'] for e in E}); q = shapely.points(*np.meshgrid(X0 + (np.arange(W) + .5) * s, Z0 + (np.arange(H) + .5) * s)); d = lambda l: shapely.distance(shapely.union_all([shapely.LineString(np.asarray(e['p'])[:, :2]) for e in l]), q) if l else np.full((H, W), 9e3); way = np.minimum(d(big), d(mid) * 1.5 + 90)
P = R.stage('places', None); px = np.array([(p[0], p[1]) for p in P]); life = np.clip(soft(grid(*px.T)) / 7, 0, 1)
# where people always stand and talk: before the thickest rows of shops, on the pavement
near = shapely.STRtree(shapely.points(px)); n = np.array([len(near.query(shapely.Point(p).buffer(38))) for p in px]); lines = [shapely.LineString(np.asarray(e['p'])[:, :2]) for e in E]; road = shapely.STRtree(lines); crowd = []
for k in np.argsort(-n):
    p = px[k]
    if n[k] < 7 or len(crowd) >= 90: break
    if not (X0 < p[0] < -X0 and Z0 < p[1] < -Z0) or any(np.hypot(p[0] - a, p[1] - b) < 170 for a, b in crowd): continue
    e = E[road.nearest(shapely.Point(p))]; l = shapely.LineString(np.asarray(e['p'])[:, :2]); o = l.interpolate(l.project(shapely.Point(p))); v = p - (o.x, o.y); L = np.hypot(*v)
    if 3 < L < 60: w = max(e.get('wl', 3), e.get('wr', 3)) + 1.6; crowd.append((round(o.x + v[0] / L * min(w, L)), round(o.y + v[1] / L * min(w, L))))
nodes, _, areas = R.osm(); bell = {}; yards = []
def named(x, z, t):
    if t.get('religion') == 'hindu' or re.search(r'temple|devasthana|mandir', t.get('name', '').lower()) and t.get('highway') != 'bus_stop' and not re.search(r'road|cross|street', t.get('name', '').lower()):
        if X0 < x < -X0 and Z0 < z < -Z0: bell.setdefault((round(x / 90), round(z / 90)), (round(float(x)), round(float(z))))
for lo, la, t in nodes: named(*project(lo, la), t)
for _, g, t in areas:
    named(g.centroid.x, g.centroid.y, t)
    if t.get('landuse') == 'construction' and 300 < g.area < 60000 and abs(g.centroid.x) < -X0 and abs(g.centroid.y) < -Z0: yards.append((round(g.centroid.x), round(g.centroid.y)))
print(len(crowd), 'crowds', len(bell), 'temples', len(yards), 'building sites')
print('bytes', pack(apath('sound', 'places.bin'), dict(grid=[W, H, s, X0, Z0], temple=list(bell.values()), crowd=[(int(a), int(b)) for a, b in crowd], yards=yards), dict(wall=u8(wall * 2).ravel(), cover=u8(cover * 255).ravel(), green=u8(green * 255).ravel(), tall=u8(tall * 255).ravel(), way=u8(way / 4).ravel(), life=u8(life * 255).ravel())))
for k, v in dict(wall=wall, cover=cover, green=green, tall=tall, way=way, life=life).items(): print(k, np.percentile(v, [5, 50, 95]).round(2))
