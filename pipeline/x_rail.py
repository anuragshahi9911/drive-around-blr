"""The railway of an area, and every train that runs in it: public/a/<id>/rail/rail.json and signs.webp, drawn by src/features/rail. Run it after x_places3d.py (it takes the metro's viaducts from raw/stage/<id>/metro.pkl).
From the open map: the tracks, where they run on bridges, platforms, stations. Worked out here: how high the bed lies (never steeper than 1.6 in 100, over a street on a rail bridge 5.6 m clear, level with the street at a crossing), masts and
wires, walls along the land of the railway, which way trains can run through. A guess: which trains, how many, where some stand; platforms of stations that have none in the map; station houses.  python x_rail.py"""
import pickle, collections, numpy as np, shapely, pyarrow.parquet as pq
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import substring, unary_union
from shapely import STRtree
from PIL import Image, ImageDraw, ImageFont
from common import *; import rails; from s1_read import dem, H_at
P_, E, _ = pickle.load(open(os.path.join(STAGE, 'graph.pkl'), 'rb')); B = pickle.load(open(os.path.join(STAGE, 'buildings.pkl'), 'rb')); B = B[0] if isinstance(B[0], list) else B; H = dem(); r2 = lambda v: round(float(v), 2)
G = lambda p: H_at(H, np.asarray(p, float)[:, 0], np.asarray(p, float)[:, 1]); CELL = 256; rg = np.random.default_rng(sum(map(ord, AREA)))
ST = [e for e in E if e['wheels'] and not e['tunnel'] and e['c'] not in (9, 10, 11, 12)]; FL = [e for e in ST if not e['bridge']]; FT = STRtree([LineString(e['p']) for e in FL]); BT = STRtree([b['g'] for b in B])
gone = {(round(t['x'], 1), round(t['z'], 1)) for t in json.load(open(apath('places3d', 'taken.json')))}; alive = [not any((round(float(q[0]), 1), round(float(q[1]), 1)) in gone for q in (np.asarray(b['rings'][0]).mean(0), b['g'].centroid.coords[0])) for b in B]
houses = lambda g, d=0.: [i for i in BT.query(g.buffer(d) if d else g) if alive[i] and B[i]['g'].distance(g) <= d]
TR, CROSS, f_, F_ = rails.profile(E, H)
MET = pickle.load(open(os.path.join(STAGE, 'metro.pkl'), 'rb')) if os.path.exists(os.path.join(STAGE, 'metro.pkl')) else []
for x, z, dx, dz, w, c in CROSS:      # track on a crossing: boards between the rails
    for t in TR:
        m = np.hypot(*(t['p'] - [x, z]).T) < w + 5; t.setdefault('cr', np.zeros(len(t['s']), bool)); t['cr'] |= m & (t['g'].distance(Point(x, z)) < 1)
xt = lambda t: t.get('cr', np.zeros(len(t['s']), bool)); TT = STRtree([t['g'] for t in TR])
# what lies over the track: how low the wire has to hang
A = unpack(apath('bridges', 'bridges.bin'))[1]; o = 0; DK = []
for i, n in zip(A['e_id'], A['e_n']): n = int(n); e = E[int(i)]; DK.append((LineString(e['p']), max(e['wl'], e['wr']) + 3, np.array(A['y'][o:o + n], float) / 100 - 1.1)); o += n
for q in MET: DK.append((LineString(q['M']), 5, q['up'] - 3.2))
o = 0; fp = np.array(A['f_p'], float).reshape(-1, 2) / 10
for n, w in zip(A['f_n'], A['f_w']): n = int(n); (n > 1) and DK.append((LineString(fp[o:o + n]), w / 40 + 2, np.array(A['f_y'][o:o + n], float) / 100 - .5)); o += n
DT = STRtree([d[0] for d in DK]) if DK else None; low = []
for t in TR:
    t['w'] = np.full(len(t['s']), 5.5)
    if DT is None: continue
    for i, p in enumerate(t['p']):
        for j in DT.query(Point(p).buffer(22)):
            l, w, y = DK[j]
            if l.distance(Point(p)) < w: c = np.interp(l.project(Point(p), normalized=True) * (len(y) - 1), np.arange(len(y)), y) - t['y'][i]; c > 0 and t['w'].__setitem__(i, min(t['w'][i], c - .45)); 0 < c < 4.9 and low.append((round(c, 1), *[round(float(v), 5) for v in unproject(*p)[::-1]]))
    t['w'] = np.maximum(t['w'], 4.5)
print('decks too low for a train', len(low), sorted(low)[:5])

# ------------------------------------------------ stations
wide = lambda t, i: t['y'][i]
plat = []; IN = pq.read_table(os.path.join(RAWA, 'blr', 'infra.pq')).to_pylist(); real = STRtree([t['g'] for t in TR if not t['m']]); near_ = lambda g, d: len(real.geometries) and len(real.query(g, 'dwithin', d))
allbed = unary_union([t['g'].buffer(1.72, cap_style='flat') for t in TR]) if TR else Polygon()
for x in IN:
    tg = str(x['source_tags'])
    if x['class'] != 'platform' or "'subway', 'yes'" in tg or "'bus', 'yes'" in tg: continue
    g = rails.flat(x['geometry'])
    if g.geom_type == 'Point' or not g.intersects(rails.BOX) or not near_(g, 7): continue
    g = g.buffer(2.6, cap_style='flat') if g.geom_type == 'LineString' else g
    if g.area > 150 and g.length > 80 and "'train'" in tg or g.length > 160: plat.append(g)
plat = [q for g in ([unary_union(plat)] if plat else []) for q in getattr(g, 'geoms', [g])]
SI = [dict(s, p=Point(*map(float, project(s['lo'], s['la'])))) for s in rails.RAILWAY]; SI = [s for s in SI if rails.BOX.contains(s['p']) and near_(s['p'], 120)]; made = 0
for s in SI:
    s['has'] = [g for g in plat if g.distance(s['p']) < 330]
    if s['has']: continue
    c = sorted((t for t in TR if not t['m'] and t['g'].distance(s['p']) < 60 and t['g'].length > 200), key=lambda t: t['g'].distance(s['p'])); L_ = 420 if s['big'] else 280
    for t in c[:4]:      # none in the map: beside the outer tracks
        g = t['g']; m = g.project(s['p']); a, b = max(0, m - L_ / 2), min(g.length, m + L_ / 2)
        if b - a < 120: continue
        u = substring(g, a, b)
        for side in (1, -1):
            q = u.offset_curve(side * 3.9)
            if q.is_empty or q.geom_type != 'LineString': continue
            z = q.buffer(2.1, cap_style='flat'); 
            if z.intersection(allbed).area < 25 and all(z.distance(v) > 2 for v in plat) and len(s['has']) < 2: plat.append(z); s['has'].append(z); made += 1
def tidy(g, away=0.):
    g = g.difference(allbed); hs = houses(g); g = g.difference(unary_union([B[i]['g'].buffer(.3) for i in hs])) if away and hs else g; roads = [FT.geometries[j].buffer(max(FL[j]['wl'], FL[j]['wr']) + .5) for j in FT.query(g)]; g = g.difference(unary_union(roads)) if roads else g; g = g.buffer(-.7).buffer(.7, join_style='mitre'); return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 60]
PLAT = []
for g in plat:
    for q in tidy(g):
        q = Polygon(q.simplify(.25).exterior); m = q.minimum_rotated_rectangle; e = np.array(m.exterior.coords); u, v = e[1] - e[0], e[2] - e[1]; u, v = (u, v) if np.hypot(*u) > np.hypot(*v) else (v, u); L = np.hypot(*u); c = np.array(m.centroid.coords[0]); s = min(SI, key=lambda s: s['p'].distance(q), default=None)
        if L < 60: continue
        s = s if s and s['p'].distance(q) < 700 else None; y = float(f_(F_, c[None])[0]); u /= L; axis = []      # its middle line, sampled along it: platforms bend with the tracks
        for a in np.arange(-L / 2 + 6, L / 2 - 5, 12.):
            k = LineString([c + u * a + np.array([-u[1], u[0]]) * 60, c + u * a - np.array([-u[1], u[0]]) * 60]).intersection(q); k = max(getattr(k, 'geoms', [k]), key=lambda z: z.length) if not k.is_empty else None
            if k is not None and k.length > 1.6: w = k.centroid; axis.append([w.x, w.y, float(f_(F_, np.array([[w.x, w.y]]))[0]) + .84, k.length])
        if len(axis) > 3: PLAT.append(dict(g=q, axis=axis, s=s, y=y))
HOUSE = []
for s in SI:      # the station house, where there is room beside a platform
    own = [p for p in PLAT if p['s'] is s]; best = None
    if not own: continue
    for p in own:
        ax = np.array(p['axis']); 
        for i in range(2, len(ax) - 2, 2):
            d = ax[i + 1, :2] - ax[i - 1, :2]; d /= max(np.hypot(*d), .1)
            for side in (1, -1):
                n = np.array([-d[1], d[0]]) * side; W, D = (34, 9) if s['big'] == 2 else (18, 7)
                for o in np.arange(ax[i, 3] / 2 + D / 2 + .8, ax[i, 3] / 2 + D / 2 + 22, 3):
                    c = ax[i, :2] + n * o; z = Polygon([c + d * W / 2 + n * D / 2, c - d * W / 2 + n * D / 2, c - d * W / 2 - n * D / 2, c + d * W / 2 - n * D / 2])
                    if z.distance(allbed) < 2.5 or any(q['g'].distance(z) < .5 for q in PLAT) or houses(z, .5) or any(FT.geometries[j].distance(z) < max(FL[j]['wl'], FL[j]['wr']) + 1 for j in FT.query(z.buffer(14))): continue
                    v = o + abs(i - len(ax) / 2) * 1.5
                    if best is None or v < best[0]: best = (v, c, n, W, D)
    if best: _, c, n, W, D = best; HOUSE.append(dict(x=c[0], z=c[1], yaw=float(np.arctan2(*n)), w=W, d=D, s=s))
print('stations', [(s['name'], sum(p['s'] is s for p in PLAT), 'house' if any(h['s'] is s for h in HOUSE) else '') for s in SI], 'platforms made up', made)

# ------------------------------------------------ masts: a post with an arm beside one or two tracks, a gantry over more
MAST = []; seen = []; pl = [p['g'] for p in PLAT]; plt = STRtree(pl) if pl else None
clearof = lambda q, r=.35: not (len(FT.geometries) and any(FT.geometries[j].distance(q) < max(FL[j]['wl'], FL[j]['wr']) + .6 for j in FT.query(q.buffer(14)))) and not houses(q, r) and TT.geometries[TT.nearest(q)].distance(q) > 2.1
order = sorted((k for k, t in enumerate(TR) if not t['m']), key=lambda k: -TR[k]['g'].length); rank = {k: i for i, k in enumerate(order)}
for k in order:
    t = TR[k]; g = t['g']
    if g.length < 60: continue
    for s in np.arange(25, g.length - 10, 50.):
        p, a = g.interpolate(s), g.interpolate(s + 1); c = np.array([p.x, p.y])
        if not rails.BOX.buffer(100).contains(p): continue
        d = np.array([a.x, a.y]) - c; d /= max(np.hypot(*d), .1); n = np.array([-d[1], d[0]]); ray = LineString([c - n * 40, c + n * 40]); off = []
        for j in TT.query(ray, 'intersects'):
            if TR[j]['m']: continue
            x = ray.intersection(TT.geometries[j]); off += [((np.array([q.x, q.y]) - c) @ n, j) for q in getattr(x, 'geoms', [x]) if q.geom_type == 'Point']
        off.sort(); mid_ = min(range(len(off)), key=lambda i: abs(off[i][0])) if off else 0
        if not off: continue
        lo = hi = mid_
        while lo and off[lo][0] - off[lo - 1][0] < 7.5 and off[hi][0] - off[lo - 1][0] < 34: lo -= 1
        while hi < len(off) - 1 and off[hi + 1][0] - off[hi][0] < 7.5 and off[hi + 1][0] - off[lo][0] < 34: hi += 1
        grp = off[lo:hi + 1]; m_ = (grp[0][0] + grp[-1][0]) / 2; key = c + n * m_
        if any(np.hypot(*(key - q)) < 34 for q in seen[-4000:]): continue
        seen.append(key); y = float(np.interp(s, t['s'], t['y'])); wire = float(np.interp(s, t['s'], t['w']))
        if wire < 5.2: continue
        ends = []
        for e, sg in ((grp[0][0], -1), (grp[-1][0], 1)):
            q = next((e + sg * w for w in (2.9, 3.3, 3.8, 4.6, 5.4) if clearof(Point(c + n * (e + sg * w)))), None); ends.append(q)
        o_ = [float(v) for v, _ in grp]; yg = [float(G([c + n * q])[0]) if q is not None else 0 for q in ends]
        if ends[0] is None and ends[1] is None: continue
        MAST.append(dict(x=c[0], z=c[1], y=y, n=n, o=o_, e=ends, yg=yg))
# ------------------------------------------------ walls along the land of the railway
land = unary_union([t['g'].buffer(8.5, quad_segs=2, cap_style='flat') for t in TR if t['g'].length > 80]).buffer(6).buffer(-6) if TR else Polygon(); WALL = []
for g in getattr(land, 'geoms', [land]):
    if g.is_empty: continue
    for r in [g.exterior, *[i for i in g.interiors if Polygon(i).area > 3000]]:
        l = LineString(r).simplify(.6); cut = [FT.geometries[j].buffer(max(FL[j]['wl'], FL[j]['wr']) + 1.2) for j in FT.query(l)] + [B[i]['g'].buffer(.4) for i in BT.query(l) if alive[i]] + [p.buffer(5) for p in pl if p.distance(l) < 5] + [t['g'].buffer(5) for t in TR if t['g'].distance(l) < 5] + [Point(h['x'], h['z']).buffer(h['w'] / 2 + 3) for h in HOUSE]; q = l.difference(unary_union(cut)) if cut else l; q = q.intersection(rails.BOX)
        WALL += [w for w in getattr(q, 'geoms', [q]) if w.geom_type == 'LineString' and w.length > 9 and rg.random() > .08]
# ------------------------------------------------ ways through for trains: tracks joined where they run on straight
ways = []; left = {k for k, t in enumerate(TR) if not t['m'] and t['g'].length > 30}; nodes = collections.defaultdict(list); key = lambda p: (round(p[0] / 1.5), round(p[1] / 1.5))
def ends_(k): p = TR[k]['p']; return p[0], p[-1]
for k in left:
    for e in (0, 1): nodes[key(ends_(k)[e])].append((k, e))
def dirs(k, e):
    g, L = TR[k]['g'], TR[k]['g'].length; a, b = (g.interpolate(0), g.interpolate(min(L, 20))) if e == 0 else (g.interpolate(L), g.interpolate(max(0, L - 20))); d = np.array([b.x - a.x, b.y - a.y]); return d / max(np.hypot(*d), .1)      # from the end into the track
while left:
    k = max(left, key=lambda k: TR[k]['g'].length); left.discard(k); chain = [(k, False)]
    for tail in (True, False):
        while True:
            k_, rev = chain[-1] if tail else chain[0]; e = (1 if not rev else 0) if tail else (0 if not rev else 1); q = key(ends_(k_)[e]); d = -dirs(k_, e); c = [(dirs(j, f) @ d, j, f) for dx in (-1, 0, 1) for dz in (-1, 0, 1) for j, f in nodes.get((q[0] + dx, q[1] + dz), ()) if j in left]; c = [v for v in c if v[0] > .97]
            if not c: break
            _, j, f = max(c, key=lambda v: (round(v[0], 3), TR[v[1]]['g'].length)); left.discard(j); (chain.append((j, f == 1)) if tail else chain.insert(0, (j, f == 0)))
    q = np.concatenate([np.c_[TR[k]['p'], TR[k]['y'], TR[k]['w']][::-1 if r else 1] for k, r in chain]); q = q[np.r_[True, np.hypot(*np.diff(q[:, :2], axis=0).T) > .4]]
    if len(q) > 12: ways.append(q)
ways.sort(key=lambda q: -len(q)); WAY = []; run = []; KINDS = ['vande', 'lhb', 'icf', 'lhb', 'memu', 'goods', 'icf', 'lhb']; TRAIN = []
for q in ways:
    l = LineString(q[:, :2]); L = l.length; mids = [l.interpolate(t, normalized=True) for t in np.linspace(.03, .97, 20)]
    if L > 1500 and len(run) < 10 and np.mean([any(p.distance(r) < 2.6 for r in run) for p in mids]) < .2:
        run.append(l); i = len(WAY); WAY.append(q); n = max(1, round(L / 3500))
        for j in range(n): kd = KINDS[(len(TRAIN) * 3 + i) % len(KINDS)]; TRAIN.append(dict(way=i, kind=kd, n={'vande': 8, 'memu': 8, 'goods': 26}.get(kd, 15), v=r2(8 + rg.random() * 7 if kd != 'goods' else 7), at=r2(j / n), back=int(i % 2)))
stand = 0; busy = [LineString(q[:, :2]) for q in WAY]
for q in ways:      # some stand on tracks nobody runs through
    l = LineString(q[:, :2]); L = l.length
    if any(l is b for b in busy) or stand > 14 or not 190 < L < 2500 or min(np.mean([b.distance(l.interpolate(t, normalized=True)) < 3.4 for t in np.linspace(.1, .9, 9)]) if busy else 0 for b in busy or [0]) > .4 or rg.random() < .35: continue
    if any(np.mean([b.distance(l.interpolate(t, normalized=True)) < 3.3 for t in np.linspace(.1, .9, 9)]) > .15 for b in busy): continue
    if any(l.distance(Point(c[0], c[1])) < 3 for c in CROSS): continue
    kd = ['icf', 'lhb', 'goods', 'lhb', 'memu', 'vande', 'icf'][stand % 7]; n = min({'vande': 8, 'memu': 8, 'goods': 30}.get(kd, 16), int((L - 40) / {'goods': 14.6}.get(kd, 23.6)) - 1)
    if n < 4: continue
    i = len(WAY); WAY.append(q); TRAIN.append(dict(way=i, kind=kd, n=n, v=0, at=.5, back=0)); busy.append(l); stand += 1
for g in rails.depot():      # trains of the metro asleep in the yard
    t = next(t for t in TR if t['m'] and t['g'] is g) if any(t['m'] and t['g'] is g for t in TR) else None; near = min(MET, key=lambda m: LineString(m['M']).distance(g), default=None)
    if t is None or near is None or g.length < 160 or rg.random() < .35: continue
    q = np.c_[t['p'], t['y'], t['w']]; l = LineString(q[:, :2])
    if any(b.distance(l.interpolate(.5, normalized=True)) < 3.3 for b in busy): continue
    WAY.append(q); busy.append(l); TRAIN.append(dict(way=len(WAY) - 1, kind='metro' + near['line'], n=6, v=0, at=.5, back=0))

# ------------------------------------------------ letters
sg = {}; KN = '/tmp/kn/kn900.ttf'; EN = next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf') if os.path.exists(f)), KN); im = []
def board(k, kn, en):
    f1, f2 = ImageFont.truetype(KN, 60), ImageFont.truetype(EN, 58); W = int(max(f1.getlength(kn), f2.getlength(en))) + 70; c = Image.new('RGBA', (W, 178), '#f6c915'); d = ImageDraw.Draw(c); d.text((W / 2, 52), kn, font=f1, fill='#141414', anchor='mm'); d.text((W / 2, 124), en, font=f2, fill='#141414', anchor='mm'); im.append((k, c))
for s in SI: board(s['name'], s['kn'], s['name'])
f = ImageFont.truetype(EN, 40)
for k, t_, bg, fg in (('stop', 'STOP  ನಿಲ್ಲಿ', '#f6c915', '#b01818'), ('ir', 'INDIAN RAILWAYS', '#00000000', '#f3efe2'), ('bmrc', 'NAMMA METRO', '#00000000', '#ffffff'), ('vb', 'VANDE BHARAT', '#00000000', '#1b4c9c')):
    w = int(f.getlength(t_ if k != 'stop' else 'STOP')) + 30; c = Image.new('RGBA', (w, 60), bg); ImageDraw.Draw(c).text((w / 2, 30), t_ if k != 'stop' else 'STOP', font=f, fill=fg, anchor='mm'); im.append((k, c))
x = y = row = 0; SZ = 2048; pic = Image.new('RGBA', (SZ, SZ), (255, 255, 255, 0)); at = {}
for k, c in sorted(im, key=lambda q: -q[1].height):
    if c.width > SZ - 8: c = c.resize((SZ - 8, c.height))
    if x + c.width + 8 > SZ: x = 0; y += row + 8; row = 0
    pic.paste(c, (x, y)); at[k] = (x, y, c.width, c.height); x += c.width + 8; row = max(row, c.height)
hh = max(64, (y + row + 7) // 8 * 8); pic.crop((0, 0, SZ, hh)).save(apath('rail', 'signs.webp'), quality=92, method=6, exact=True); at = {k: [round(v[0] / SZ, 5), round(v[1] / hh, 5), round((v[0] + v[2]) / SZ, 5), round((v[1] + v[3]) / hh, 5), round(v[2] / v[3], 3)] for k, v in at.items()}

# ------------------------------------------------ into pieces of 256 m
C = collections.defaultdict(lambda: dict(track=[], mast=[], wall=[], plat=[], cross=[], house=[])); cell = lambda x, z: (int(np.floor(x / CELL)), int(np.floor(z / CELL)))
for t in TR:
    if t['g'].length < 6: continue
    c = [cell(*(a + b) / 2) for a, b in zip(t['p'][:-1], t['p'][1:])]; i = 0; cr = xt(t)
    while i < len(c):
        j = i
        while j < len(c) and c[j] == c[i]: j += 1
        if rails.BOX.buffer(60).contains(Point(t['p'][i])): C[c[i]]['track'].append(dict(m=int(t['m']), s=r2(t['s'][i]), p=[[*map(r2, t['p'][q]), r2(t['y'][q]), r2(t['gr'][q]), int(t['br'][q]) | int(cr[q]) << 1, r2(t['w'][q])] for q in range(i, j + 1)]))
        i = j
for m in MAST: C[cell(m['x'], m['z'])]['mast'].append([r2(m['x']), r2(m['z']), r2(m['y']), *map(lambda v: round(float(v), 4), m['n']), *[r2(v) if v is not None else 0 for v in m['e']], *map(r2, m['yg']), *map(r2, m['o'])])
for w in WALL:
    n = max(1, round(w.length / 12)); p = shapely.get_coordinates(shapely.line_interpolate_point(w, np.unique(np.r_[np.linspace(0, w.length, n + 1), [w.project(Point(q)) for q in w.coords]]))); g = G(p); c = [cell(*(a + b) / 2) for a, b in zip(p[:-1], p[1:])]; i = 0
    while i < len(c):
        j = i
        while j < len(c) and c[j] == c[i]: j += 1
        C[c[i]]['wall'].append([[r2(p[q][0]), r2(p[q][1]), r2(g[q])] for q in range(i, j + 1)]); i = j
for p in PLAT: q = np.array(p['axis']); C[cell(*q[len(q) // 2][:2])]['plat'].append(dict(ring=[[r2(x), r2(z)] for x, z in list(p['g'].exterior.coords)[:-1]], axis=[[*map(r2, a)] for a in p['axis']], sign=at[p['s']['name']] if p['s'] else 0, big=p['s']['big'] if p['s'] else 1))
for h in HOUSE: C[cell(h['x'], h['z'])]['house'].append(dict(x=r2(h['x']), z=r2(h['z']), y=r2(G([[h['x'], h['z']]])[0]), yaw=r2(h['yaw']), w=h['w'], d=h['d'], sign=at[h['s']['name']], big=h['s']['big']))
g_ = []      # the tracks of one crossing together
for c in CROSS:
    k = next((g for g in g_ if np.hypot(g[0][0] - c[0], g[0][1] - c[1]) < 22 and abs(g[0][2] * c[2] + g[0][3] * c[3]) > .8), None); k.append(c) if k else g_.append([c])
for k in g_:
    m = np.mean([c[:2] for c in k], axis=0); d = np.array(k[0][2:4]); a = [(np.array(c[:2]) - m) @ d for c in k]; C[cell(*m)]['cross'].append([r2(m[0]), r2(m[1]), r2(G([m])[0]), *map(lambda v: round(float(v), 3), d), r2(min(a) - 4.2), r2(max(a) + 4.2), r2(max(c[4] for c in k)), int(k[0][5])])
def path(q):      # evenly stepped, so that a place on it is found without a search
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; n = max(1, round(l[-1] / 8)); s = np.linspace(0, l[-1], n + 1); return dict(step=round(l[-1] / n, 4), p=[r2(v) for k in range(n + 1) for v in (np.interp(s[k], l, q[:, 0]), np.interp(s[k], l, q[:, 1]), np.interp(s[k], l, q[:, 2]))])
out = dict(cells=[dict(i=i, j=j, **{k: v for k, v in c.items() if v}) for (i, j), c in sorted(C.items())], ways=[path(q) for q in WAY], trains=TRAIN, signs=at,
           metro=[dict(line=m['line'], open=int(m['open']), half=[r2(np.interp(s, m['s'], m['half'])) for s in np.linspace(0, m['s'][-1], max(1, round(m['s'][-1] / 8)) + 1)], stops=sorted(r2(s) for s, _ in m['stations']), **path(np.c_[m['M'], m['up']])) for m in MET])
json.dump(out, open(apath('rail', 'rail.json'), 'w'), separators=(',', ':')); print('cells', len(C), 'masts', len(MAST), 'walls', round(sum(w.length for w in WALL)), 'm, platforms', len(PLAT), 'houses', len(HOUSE), 'crossings', len(g_), 'ways', len(WAY), 'trains', collections.Counter(t['kind'] + (' stands' if not t['v'] else '') for t in TRAIN), 'metro lines', len(MET), os.path.getsize(apath('rail', 'rail.json')) // 1024, 'KB')
