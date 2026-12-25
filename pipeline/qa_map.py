"""Does the finished ride match the map?   BLR_AREA=<id> python3 pipeline/qa_map.py file.gpkg
Reads only what the page loads (world/graph.bin, tiles, rail.json) and, on the other side, the OpenStreetMap extract itself, not what the pipeline made of it (file: a copy with the boxes of its things indexed, /tmp/mkq.py). One JSON line at the end."""
import sys, glob, json, re, sqlite3, collections, os, struct, numpy as np, shapely
from shapely import STRtree
from common import *
A = next(a for a in json.load(open(os.path.join(ROOT, 'public', 'areas.json'))) if a['id'] == AREA); W, S_, E_, N = A['core']; GB = (77.462, 12.861, 77.761, 13.061); bx = (max(W, GB[0]), max(S_, GB[1]), min(E_, GB[2]), min(N, GB[3]))
res = dict(area=AREA, core_in_map_file=round(max(0, bx[2] - bx[0]) * max(0, bx[3] - bx[1]) / ((E_ - W) * (N - S_)), 2)); say = lambda k, v: (res.__setitem__(k, v), print(f'{k:44s} {v}'))
if bx[0] >= bx[2] or bx[1] >= bx[3]: print(json.dumps(res)); sys.exit()
c = sqlite3.connect('file:' + sys.argv[1] + '?mode=ro', uri=True); tag = re.compile(r'"((?:[^"\\]|\\.)*)"=>"((?:[^"\\]|\\.)*)"'); tags = lambda s: dict(tag.findall(s or ''))
def geom(g): return shapely.from_wkb(g[8 + [0, 32, 48, 48, 64][g[3] >> 1 & 7]:])
def rows(t, cols, where):
    q = f"select {cols},geom from {t} where ({where}) and x1>={bx[0]} and x0<={bx[2]} and y1>={bx[1]} and y0<={bx[3]}"
    return c.execute(q)
def metres(g): return shapely.transform(g, lambda p: np.stack(project(p[:, 0], p[:, 1]), 1))
P0, P1 = np.array(project(bx[0], bx[1])), np.array(project(bx[2], bx[3])); core = shapely.box(*np.minimum(P0, P1), *np.maximum(P0, P1)); shapely.prepare(core)
norm = lambda s: re.sub(r'[^a-z0-9]', '', re.sub(r'\b(road|rd|street|st|main|cross|the)\b', '', (s or '').lower()))
m, g = unpack(os.path.join(OUT, 'graph.bin')); pts = g['e_pts'].reshape(-1, 2) / 10; cut = np.cumsum(g['e_n'].astype(int))[:-1]; L = shapely.linestrings(pts, indices=np.repeat(np.arange(len(g['e_n'])), g['e_n'])); tr = STRtree(L); flag = g['e_flag']; name = np.array(m['names'], object)[g['e_name']]
# roads
CL = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link')
got = collections.defaultdict(list); nm = [0, 0]; br = [0, 0]; ow = [0, 0]; far = []; maps = []
for i, n, h, t, gg in rows('lines', 'osm_id,name,highway,other_tags', f"highway in {CL}"):
    d = tags(t); l = metres(geom(gg)); maps.append(l)
    if l.length < 6 or d.get('access') in ('private', 'no') or 'construction' in d: continue
    s = np.arange(3, l.length, 10.); q = shapely.line_interpolate_point(l, s); q = q[shapely.contains(core, q)]
    if not len(q): continue
    ix, dist = tr.query_nearest(q, return_distance=True, all_matches=False); e = ix[1]; got[h.replace('_link', '')].append(dist)
    if (dist > 8).sum() > 5: far.append((int((dist > 8).sum()) * 10, n or h, '%.5f,%.5f' % tuple(unproject(q[len(q) // 2].x, q[len(q) // 2].y)[::-1])))
    if n:
        a, b = tr.query(q, 'dwithin', 6); ok = np.zeros(len(q), bool); want = norm(n) or n.lower(); same = np.array([(norm(x) or x.lower()) == want for x in name[b]], bool) if len(b) else np.zeros(0, bool); ok[a[same]] = True; k = dist < 6; nm[0] += int((ok & k).sum()); nm[1] += int(k.sum())
    if d.get('bridge') in ('yes', 'viaduct') and l.length > 40: a, b = tr.query(q, 'dwithin', 6); ok = np.zeros(len(q), bool); ok[a[(flag[b] & 2) > 0]] = True; br[0] += int(ok.sum()); br[1] += len(q)
allr = np.concatenate([x for v in got.values() for x in v]); say('roads of the map, km', round(len(allr) / 100, 1)); say('  within 3 m of a road here, %', round(100 * (allr < 3).mean(), 2)); say('  within 8 m, %', round(100 * (allr < 8).mean(), 2))
for k, v in got.items(): v = np.concatenate(v); print('   ', k, round(len(v) / 100, 1), 'km', round(100 * (v < 3).mean(), 1), '% within 3 m')
say('  street names that agree, %', round(100 * nm[0] / max(nm[1], 1), 1)); say('bridges of the map that are bridges here, %', round(100 * br[0] / max(br[1], 1), 1)); far.sort(reverse=True); print('  longest missing', far[:6])
mt = STRtree([metres(geom(gg)) for *_, gg in rows('lines', 'osm_id', 'highway is not null')]); main = (flag & 1 << 7) == 0; q = np.concatenate([shapely.line_interpolate_point(l, np.arange(3, l.length, 10.)) for l in L[(g['e_cls'] < 9) & (flag & 32 == 0)] if l.length > 6]); q = q[shapely.contains(core, q)]
d = mt.query_nearest(q, return_distance=True, all_matches=False)[1]; say('roads here that the map has too, %', round(100 * (d < 4).mean(), 2))
# houses, trees, ground
H, D, G = [], [], {}
for f in glob.glob(os.path.join(OUT, 'tiles', '*.bin')):
    i, j = map(int, os.path.basename(f)[:-4].split('_')); a = unpack(f)[1]; o = np.array([i, j]) * T; G[i, j] = a['cell']
    if 'b_pts' in a:
        p = a['b_pts'].reshape(-1, 2) / 50 + o; r = np.split(p, np.cumsum(a['b_ring'].astype(int))[:-1]); k = 0
        for n_, hgt in zip(a['b_rings'], a['b_h']): H.append(shapely.Polygon(r[k])) if len(r[k]) > 2 else 0; k += int(n_)
    if 't_pos' in a: D.append(a['t_pos'].reshape(-1, 2) / 50 + o)
H = np.array(H, object); ht = STRtree(H); tk = json.load(open(apath('places3d', 'taken.json'))) if os.path.exists(apath('places3d', 'taken.json')) else []; tt = STRtree([shapely.Point(t['x'], t['z']).buffer(t.get('r', 2.2) + 8) for t in tk] or [shapely.Point(1e7, 1e7)])
pj = json.load(open(apath('places3d', 'places.json')))['places']; big = STRtree([shapely.Polygon(np.array(o['ring'], float) + [o['x'], o['z']]).buffer(2) for o in pj if len(o.get('ring') or []) > 3] or [shapely.Point(1e7, 1e7)])
Q = [(metres(geom(gg)), b) for _, b, gg in rows('multipolygons', 'osm_id,building', "building is not null and building not in ('roof','construction','ruins')")]; q = np.array([x for x, _ in Q], object); ar = shapely.area(q); c0 = shapely.point_on_surface(q); k = (ar > 25) & shapely.contains(core, c0); c0, q = c0[k], q[k]
ok = np.zeros(len(c0), bool)
for t in (ht, tt, big): ok[t.query(c0, 'intersects')[0]] = True
say('houses of the map', len(c0)); say('  that stand here too, %', round(100 * ok.mean(), 2)); inn = shapely.contains(core, shapely.centroid(H)); say('houses here', int(inn.sum()))
miss = np.flatnonzero(~ok); big_ = miss[np.argsort(-shapely.area(q[miss]))][:5]; print('  biggest missing', [(round(q[i].area), '%.5f,%.5f' % tuple(unproject(c0[i].x, c0[i].y)[::-1])) for i in big_])
# water
WAT = [x for x in (metres(geom(gg)) for *_, gg in rows('multipolygons', 'osm_id', "natural='water'")) if x.area > 4000]
def cls(p): return np.array([G.get((int(x // T), int(z // T)), np.full(4096, 254, np.uint8)).reshape(64, 64)[int(z % T // CELL), int(x % T // CELL)] for x, z in p])
if WAT:
    p = np.concatenate([shapely.get_coordinates(shapely.point_on_surface(shapely.intersection(w.buffer(-6), shapely.box(x, z, x + 30, z + 30)))) for w in WAT for x in np.arange(w.bounds[0], w.bounds[2], 30) for z in np.arange(w.bounds[1], w.bounds[3], 30)] or [np.zeros((0, 2))]); p = p[shapely.contains_xy(core, p)] if len(p) else p; CLS = json.load(open(os.path.join(OUT, 'index.json')))['classes']; v = cls(p) if len(p) else np.zeros(0)
    if len(v): say('lake surface of the map that is water here, %', round(100 * (v == CLS.index('water')).mean(), 1)); print('   else', collections.Counter(CLS[x] if x < len(CLS) else 'mixed/none' for x in v if x != CLS.index('water')).most_common(4))
# metro
st = []
for i, n, t, gg in rows('points', 'osm_id,name,other_tags', "other_tags like '%\"railway\"=>\"station\"%' and other_tags like '%subway%'"): p = metres(geom(gg)); shapely.contains(core, p) and 'construction' not in tags(t) and st.append((n, p))
f = apath('rail', 'rail.json'); r = json.load(open(f)) if os.path.exists(f) else {}; res['rail_keys'] = list(r)[:12]
have = [(o.get('name') or '?', shapely.Point(o['x'], o['z'])) for o in pj if o.get('kind') in ('metro', 'station', 'metrostation') or 'metro' in str(o.get('kind', ''))]
if st: say('metro stations of the map', len(st)); print('   ', [(n, min(((round(p.distance(h)), hn) for hn, h in have), default=None)) for n, p in st])
if D:
    D = np.concatenate(D); D = D[shapely.contains_xy(core, D)]; say('trees here', len(D)); t = json.load(open('/home/user/ov/chm.json')); lon, lat = unproject(D[:, 0], D[:, 1]); C = np.load('/home/user/ov/chm.npy', mmap_mode='r'); R = 6378137; ix = ((R * np.radians(lon) - t[2]) / t[0]).astype(int); iy = ((R * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) - t[5]) / t[4]).astype(int); ok = np.zeros(len(D), bool)
    for a in range(-5, 6, 1):
        for b in range(-5, 6, 1): ok |= C[np.clip(iy + a, 0, C.shape[0] - 1), np.clip(ix + b, 0, C.shape[1] - 1)] >= 3
    say('  with leaves on the satellite map within 6 m, %', round(100 * ok.mean(), 1))
print(json.dumps(res))
