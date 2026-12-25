"""Places modelled by hand and the metro viaducts: where they stand, their outlines and heights, the letters of their signs.
Writes public/places3d/places.json, public/places3d/signs.webp and src/features/places3d/taken.json. Run it after s4_buildings.py and x_bridges.py.
Sources: Overture (outlines, piers, tracks, names). What the models look like comes from general knowledge, see docs/places3d.md."""
import pickle, json, math, sys, re
import numpy as np, shapely, pyarrow.parquet as pq
from shapely.geometry import Point, LineString, Polygon, MultiPolygon, box
from shapely.ops import linemerge, unary_union, substring
from shapely import STRtree
from PIL import Image, ImageDraw, ImageFont
from common import *
from s1_read import osm, dem, H_at
import rails, x_bridges
OUTP = os.path.join(OUTA, 'places3d'); os.makedirs(OUTP, exist_ok=True); FEAT = OUTP
P, E, _ = pickle.load(open(os.path.join(STAGE, 'graph.pkl'), 'rb')); B = pickle.load(open(os.path.join(STAGE, 'buildings.pkl'), 'rb')); B = B[0] if isinstance(B[0], list) else B
H = dem(); gy = lambda x, z: float(H_at(H, np.array([x]), np.array([z]))[0]); T1 = STRtree([b['g'] for b in B])
RD = [e for e in E if e['wheels'] and not e['tunnel'] and not e['bridge'] and e['c'] != 9]; RL = [LineString(e['p']) for e in RD]; RT = STRtree(RL)
RY = rails.profile(E, H)[0]      # the tracks in the order of rails.bed(), with their heights
ll = lambda la, lo: tuple(map(float, project(lo, la))); r2 = lambda v: round(float(v), 2)
OUT, TAKEN, SIGNS, HAND = [], [], {}, set()
def sign(text, style='box', kn=''):
    k = f'{text}|{style}|{kn}'; SIGNS.setdefault(k, (text, style, kn)); return k
def take(i, note):      # its middle as the tiles reckon it (mean of the corners) and as the far boxes do
    g = B[i]['g'].centroid; m = np.asarray(B[i]['rings'][0]).mean(0); M = [(float(m[0]), float(m[1]))] + ([(g.x, g.y)] if np.hypot(m[0] - g.x, m[1] - g.y) > 1.2 else [])
    for x, z in M: TAKEN.append(dict(x=r2(x), z=r2(z), r=2.2, note=note))
def near(la, lo, r=0, area=0):
    p = Point(ll(la, lo)); I = [i for i in T1.query(p.buffer(r or 60)) if B[i]['g'].area > area and not B[i]['part']]; I.sort(key=lambda i: B[i]['g'].distance(p)); return [i for i in I if B[i]['g'].distance(p) <= r] if r else I[0]
def road(x, z, r=90, big=False):
    """The nearest street: distance to its middle, its half width, the way to it."""
    p = Point(x, z); best = None
    for k in RT.query(p.buffer(r)):
        if big and RD[k]['c'] not in (0, 1, 2, 3): continue
        d = RL[k].distance(p); q = d - max(RD[k]['wl'], RD[k]['wr'])
        if best is None or q < best[0]: c = RL[k].interpolate(RL[k].project(p)); best = (q, d, max(RD[k]['wl'], RD[k]['wr']), c.x, c.y, RD[k])
    return best
def ring(g, tol=.35):
    """An outline as the kit wants it (x = sin, z = cos going round), about its middle."""
    g = g.simplify(tol); c = g.centroid; f = lambda r, w: [[r2(x - c.x), r2(z - c.y)] for x, z in list(shapely.LinearRing(r).coords)[:-1]][::w]
    # in the x-z plane with z down the page: prism() turns rings itself, facades need a known order: signed area as in kit.turned()
    a = f(g.exterior.coords, 1); s = sum(p[1] * q[0] - p[0] * q[1] for p, q in zip(a, a[1:] + a[:1])); a = a if s > 0 else a[::-1]; return a, [f(h.coords, 1) for h in g.interiors if Polygon(h).area > 12]
def fronts(g, a):
    """For every side: metres of open ground before it up to a street (99 = none), and whether that street is a big one."""
    c = g.centroid; o = []; shape = unary_union([g])
    for p, q in zip(a, a[1:] + a[:1]):
        m = np.array([(p[0] + q[0]) / 2 + c.x, (p[1] + q[1]) / 2 + c.y]); d = np.array([q[0] - p[0], q[1] - p[1]]); L = np.hypot(*d); n = np.array([-d[1], d[0]]) / max(L, .01)
        if g.contains(Point(m + n * .5)): n = -n
        ray = LineString([m + n * .3, m + n * 140]); best = 199.
        for k in RT.query(ray):
            x = ray.intersection(RL[k]);
            if not x.is_empty: best = min(best, Point(m).distance(x) - (30 if RD[k]['c'] in (0, 1, 2) else 0))
        for i in T1.query(ray):
            if B[i]['g'].area > 60 and B[i]['g'].centroid.distance(c) > 1 and ray.intersects(B[i]['g']) and Point(m).distance(ray.intersection(B[i]['g'])) < best: best = max(best, 100.); break
        o.append(round(best))
    return o
def built(name, i, kind, **o):
    b = B[i]; g = b['g']; g = max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g; a, h = ring(g, o.pop('tol', .35)); c = g.simplify(.35).centroid; lo = min(gy(x, z) for x, z in g.exterior.coords); hi = max(gy(x, z) for x, z in g.exterior.coords)
    HAND.add(i); OUT.append(dict(name=name, kind=kind, x=r2(c.x), z=r2(c.y), y=r2(hi + .14), drop=r2(hi - lo + .4), yaw=0, r=r2(math.sqrt(max(p[0] ** 2 + p[1] ** 2 for p in a))), h=r2(o.pop('h', b['h'])), ring=a, holes=h, front=fronts(g, a), **o)); take(i, name); return OUT[-1]
def spot(name, kind, x, z, yaw, r, h, **o): OUT.append(dict(name=name, kind=kind, x=r2(x), z=r2(z), y=r2(gy(x, z) + .14), yaw=r2(yaw), r=r, h=h, **o)); return OUT[-1]
def clear(x, z, r, note, most=700):
    for i in T1.query(Point(x, z).buffer(r)):
        if B[i]['g'].centroid.distance(Point(x, z)) < r and B[i]['g'].area < most: take(i, note)
towards = lambda dx, dz: math.degrees(math.atan2(dx, dz))      # yaw at which local +z looks that way

# ---------------------------------------------------------------- buildings by hand
BOOTHS, BUNKS, LAKES = [], None, None; arches = gates = lambda: None
HAND_ = os.path.join(HERE, 'places', AREA + '.py')
if os.path.exists(HAND_): exec(compile(open(HAND_, encoding='utf8').read(), HAND_, 'exec'))

# ---------------------------------------------------------------- milk booths, petrol bunks, arches
for la, lo in BOOTHS:
    x, z = ll(la, lo); b = road(x, z); u = np.array([x - b[3], z - b[4]]) / max(b[1], .1); need = b[2] + 4.4; I = near(la, lo, 3)
    if I and B[I[0]]['g'].area < 70: take(I[0], 'milk booth'); 
    if b[1] < need: x, z = b[3] + u[0] * need, b[4] + u[1] * need
    if any(B[i]['g'].distance(Point(x, z)) < 2 and B[i]['g'].area > 70 for i in T1.query(Point(x, z).buffer(3))): print('booth in the way', la, lo); continue
    spot('Milk booth', 'booth', x, z, towards(b[3] - x, b[4] - z), 4, 4, sign=sign('NANDINI', 'milk', 'ನಂದಿನಿ'))
if BUNKS is None:      # nothing by hand: those of the open map
    BUNKS = []; pl = [(p['geometry'], p) for p in pq.read_table(os.path.join(RAWA, 'blr', 'places.pq'), columns=['geometry', 'basic_category', 'confidence']).to_pylist() if p['basic_category'] in ('gas_station', 'fueling_station') and (p['confidence'] or 0) > .7]
    X9 = __import__('extra').load(); own9 = [shapely.from_wkb(b).centroid for b, t in X9.get('marks', ()) if t.get('amenity') == 'fuel'] + [Point(x, z) for x, z, t in X9.get('pois', ()) if t.get('amenity') == 'fuel']; print('petrol bunks in the map file', len(own9))      # those first: they stand on their own ground
    for g in own9 + sorted((shapely.from_wkb(g) for g, _ in pl), key=lambda g: (g.x, g.y)):
        q = Point(ll(g.y, g.x))
        if I0 * T + 60 < q.x < I1 * T - 60 and J0 * T + 60 < q.y < J1 * T - 60 and all(Point(ll(*o)).distance(q) > 90 for o in BUNKS) and road(q.x, q.y, 45): BUNKS.append((g.y, g.x))
for k, (la, lo) in enumerate(BUNKS):
    x0, z0 = ll(la, lo); C = [i for i in T1.query(Point(x0, z0).buffer(45)) if B[i]['kind'] == 10 and 90 < B[i]['g'].area < 760]
    if C:      # the map has its canopy: stand exactly there
        i = min(C, key=lambda i: B[i]['g'].distance(Point(x0, z0))); m = B[i]['g'].minimum_rotated_rectangle; c = m.centroid; e = np.array(m.exterior.coords); u = [e[1] - e[0], e[2] - e[1]]; b = road(c.x, c.y, big=True) or road(c.x, c.y); v = np.array([b[3] - c.x, b[4] - c.y]); v /= max(np.hypot(*v), .1); k1 = int(abs(u[1] @ v) / np.hypot(*u[1]) > abs(u[0] @ v) / np.hypot(*u[0])); n = u[k1] / np.hypot(*u[k1]); n = n if n @ v > 0 else -n; D_, W_ = np.hypot(*u[k1]), np.hypot(*u[1 - k1]); back = np.array([c.x, c.y]) - n * (D_ / 2 + .8); g = Polygon([back + np.array([-n[1], n[0]]) * s * 5 - n * d for s, d in ((1, 0), (-1, 0), (-1, 3), (1, 3))]); free = all(B[j]['g'].distance(g) > .3 for j in T1.query(g.buffer(1))) and all(RL[j].distance(g) > RD[j]['wl'] + .5 for j in RT.query(g.buffer(9)))
        take(i, 'petrol bunk'); spot('Petrol bunk', 'bunk', c.x, c.y, towards(*n), r2(np.hypot(W_, D_) / 2 + 3), 6.5, w=r2(W_), d=r2(D_), office=bool(free), tone=k % 4, sign=sign('PETROL  DIESEL  CNG' if k % 3 == 0 else 'PETROL  DIESEL', 'fuel')); print('bunk under its own roof', la, lo, round(W_), round(D_), free); continue
    x0, z0 = ll(la, lo); b = road(x0, z0, big=True) or road(x0, z0); b = b if b[1] < 70 else road(x0, z0); u = np.array([x0 - b[3], z0 - b[4]]) / max(b[1], .1); t = np.array([-u[1], u[0]]); best = None
    for s in range(-30, 31, 3):      # where the canopy stands freest beside the street
        for d in range(0, 26, 3):
            q = np.array([b[3], b[4]]) + u * (b[2] + 11 + d) + t * s; g = Polygon([q + t * 10 + u * 7, q - t * 10 + u * 7, q - t * 10 - u * 8, q + t * 10 - u * 8]); hit = sum(B[i]['g'].intersection(g.buffer(1.5) if i in HAND else g).area * (60 if i in HAND else 1) for i in T1.query(g)); on = sum(RL[j].buffer(RD[j]['wl']).intersection(g).area for j in RT.query(g.buffer(12))); c = hit * 1. + on * 2.5 + np.hypot(*(q - [x0, z0])) * 1.2
            if best is None or c < best[0]: best = (c, q, g, hit, on)
    c, q, g, hit, on = best
    for i in T1.query(g):
        if B[i]['g'].intersects(g.buffer(-.5)) and B[i]['g'].area < 420: take(i, 'petrol bunk')
    bad = [i for i in T1.query(g) if B[i]['g'].intersection(g).area > 3 and B[i]['g'].area >= 420]; print('bunk', la, lo, 'moved', round(np.hypot(*(q - [x0, z0]))), 'built', round(hit), 'road', round(on), 'big ones in it', len(bad), b[5]['name'])
    if bad or on > 25: continue
    spot('Petrol bunk', 'bunk', *q, towards(-u[0], -u[1]), 13, 6.5, w=17, d=10.5, office=True, tone=k % 4, sign=sign('PETROL  DIESEL  CNG' if k % 3 == 0 else 'PETROL  DIESEL', 'fuel'))
def arch(name, edges, end, dist, kn, en, style='arch', h=7.2):
    """An arch over a street (or two that run side by side), so far in from the end nearest to `end`."""
    L = [LineString(E[i]['p']) for i in edges]; q = Point(end); m = [l.interpolate(dist if Point(l.coords[0]).distance(q) < Point(l.coords[-1]).distance(q) else l.length - dist) for l in L]; w = [LineString(E[i]['p']) for i in edges]; l = L[0]; s = l.project(m[0]); a, b = l.interpolate(max(0, s - 3)), l.interpolate(min(l.length, s + 3)); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); x, z = np.mean([p.x for p in m]), np.mean([p.y for p in m])
    if d @ (np.array(end) - [x, z]) < 0: d = -d
    half = max(abs((p.x - x) * -d[1] + (p.y - z) * d[0]) + max(E[i]['wl'], E[i]['wr']) for p, i in zip(m, edges)) + 1.7
    spot(name, 'arch', x, z, towards(*d), r2(half + 3), h, half=r2(half), split=len(edges) > 1, look=style, sign=sign(en, style, kn))
def edge(name, la, lo): x, z = ll(la, lo); return min((i for i, e in enumerate(E) if e['name'] == name and e['wheels']), key=lambda i: LineString(E[i]['p']).distance(Point(x, z)))
arches()

# ---------------------------------------------------------------- lake shores: fence, path, gate, plants on the water
n_, w_, a_ = osm(); lakes = [(t.get('name') or 'Lake', g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area)) for i, g, t in a_ if t.get('natural') == 'water' and (t.get('name') in LAKES if LAKES is not None else g.area > 25000)]
def shores():
    for n, g in lakes:
        fence = (LAKES or {}).get(n, 8.); o = g.buffer(fence, quad_segs=3).exterior.simplify(1.2); L = o.length; m = max(1, round(L / 230)); lv = gy(g.representative_point().x, g.representative_point().y)
        for k in range(m):
            l = substring(o, L * k / m, L * (k + 1) / m); c = l.interpolate(.5, normalized=True)
            if n == 'Bellandur Lake' and (min(c.distance(Point(ll(12.9300, 77.6705))), c.distance(Point(ll(12.9290, 77.6600)))) > 1500): continue
            pts = [l.interpolate(s) for s in np.linspace(0, l.length, max(2, int(l.length / 6) + 1))]; q = []
            for p in pts:      # 0 where a street or a house is in the way
                r = road(p.x, p.y, 25); free = not (r and r[0] < .6) and not any(B[i]['g'].distance(p) < .6 for i in T1.query(p.buffer(1))); i = g.exterior.interpolate(g.exterior.project(p)); q.append([r2(p.x - c.x), r2(p.y - c.y), 1 if free else 0, r2(i.x - c.x), r2(i.y - c.y)])
            inside = []; rg = np.random.default_rng(k * 7 + len(n)); near_ = 34 if n == 'Bellandur Lake' else 0
            if near_:
                for _ in range(46):
                    p = pts[rg.integers(len(pts))]; i = g.exterior.interpolate(g.exterior.project(p)); d = np.array([i.x - p.x, i.y - p.y]); d /= max(np.hypot(*d), .1); s = rg.random() ** 1.6 * near_ + 1; c2 = np.array([i.x, i.y]) + d * s; R = 3 + rg.random() * 8
                    if g.contains(Point(c2).buffer(R * .7)): inside.append([r2(c2[0] - c.x), r2(c2[1] - c.y), r2(R), 1 if rg.random() < .12 else 0])
            OUT.append(dict(name=f'{n} {k}', kind='shore', x=r2(c.x), z=r2(c.y), y=r2(lv - .35), yaw=0, r=r2(l.length / 2 + 12), h=4, line=q, plants=inside, look=n))
shores()
gates()

# ---------------------------------------------------------------- the metro
def metro():
    """Every line as pipeline/rails.py gives it: viaduct, piers, stations; at a tunnel's mouth a ramp; the ways down to the stations below."""
    bb = unpack(apath('bridges', 'bridges.bin')); A = bb[1] if isinstance(bb, tuple) else bb['arrays']; o = 0; DL, DY, DW = [], [], []; KEEP = []
    for i, n in zip(A['e_id'], A['e_n']): n = int(n); l = LineString(E[int(i)]['p']); DL.append(l); DY.append(np.array(A['y'][o:o + n], float) / 100); DW.append(max(E[int(i)]['wl'], E[int(i)]['wr'])); o += n
    fp = np.array(A['f_p'], float).reshape(-1, 2) / 10; o = 0      # foot bridges are in the way as well
    for n, w in zip(A['f_n'], A['f_w']): n = int(n); (n > 1) and (DL.append(LineString(fp[o:o + n])), DY.append(np.array(A['f_y'][o:o + n], float) / 100), DW.append(w / 40)); o += n
    DT = STRtree(DL); sup = [q.centroid for q in (rails.flat(x['geometry']) for x in pq.read_table(os.path.join(RAWA, 'blr', 'infra.pq')).to_pylist() if x['class'] == 'bridge_support')]; ST_ = STRtree(sup); done = []; TR = rails.bed(); TG = TR.geometries
    for R in rails.metro():
        k, g1 = R['line'], R['g']; S = np.arange(0, g1.length, 2.); X1 = shapely.get_coordinates(shapely.line_interpolate_point(g1, S)); lv = np.array([np.nan if v is None else v for v in R['level']], float)[np.clip(np.searchsorted(R['s'], S), 0, len(R['level']) - 1)]; in_ = shapely.contains_xy(rails.BOX, X1[:, 0], X1[:, 1])
        w = max(0, np.flatnonzero(in_)[0] - 400), np.flatnonzero(in_)[-1] + 400; S, X1, lv, in_ = (v[w[0]:w[1]] for v in (S, X1, lv, in_)); OT = STRtree(R['other']); X2 = np.full(X1.shape, np.nan); a, b = OT.query(shapely.points(X1), 'dwithin', 14.)
        for i in np.unique(a): c = [q for q in ((p.distance(Point(X1[i])), p.x, p.y) for p in (R['other'][j].interpolate(R['other'][j].project(Point(X1[i]))) for j in b[a == i])) if q[0] > 2.6]; X2[i] = min(c)[1:] if c else np.nan
        ok = ~np.isnan(X2[:, 0]); D = np.where(ok[:, None], X2 - X1, np.nan); n = np.gradient(X1, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1) / np.maximum(np.hypot(*n.T), 1e-6)[:, None]; off = np.where(ok, (np.nan_to_num(D) * n).sum(1), np.nan); idx = np.arange(len(S)); off = np.interp(idx, idx[ok], off[ok]) if ok.any() else np.full(len(S), 4.2); off = np.sign(np.median(off)) * np.clip(off * np.sign(np.median(off)), 4., 14.)
        M = X1 + n * off[:, None] / 2; half = np.abs(off) / 2; ker = np.ones(15) / 15; pad = lambda v: np.convolve(np.pad(v, 7, mode='edge'), ker, 'valid'); M = np.stack([pad(M[:, 0]), pad(M[:, 1])], 1); half = np.maximum(pad(half), 2.0)
        under = lv < 0; i = 0
        while i < len(lv):      # what the map leaves open between two tunnels is one
            j = i
            while j < len(lv) and np.isnan(lv[j]): j += 1
            if j > i and i and j < len(lv) and lv[i - 1] < 0 and lv[j] < 0: under[i:j] = True
            i = max(j, i + 1)
        full_ = LineString(M); names = [(q, full_.project(Point(ll(q['la'], q['lo'])))) for q in rails.STATIONS if q['line'] == k]; names = [(q, t) for q, t in names if full_.distance(Point(ll(q['la'], q['lo']))) < (900 if q['guess'] else 90) and 90 < t < full_.length - 90 and rails.BOX.contains(full_.interpolate(t))]
        for q, t in names:
            if not q['up']: entries(q, k, full_, t, 0 if R['open'] else 1)
        vis = in_ & ~under; e = np.flatnonzero(np.diff(np.r_[0, vis.astype(int), 0]))
        for a, b in zip(e[::2], e[1::2]):
            if (b - a) * 2 < 160: continue
            mouth = [a > 0 and bool(under[a - 1]), b < len(vis) and bool(under[b])]; more = [int(under[max(0, a - 160):a][::-1].cumprod().sum()) if mouth[0] else 0, int(under[b:b + 160].cumprod().sum()) if mouth[1] else 0]; low_ = [t for q, t in names if not q['up']]; at_ = lambda i: full_.project(Point(M[min(i, len(M) - 1)]))
            for w_ in (0, 1):      # but not into the first station below
                while more[w_] and any(abs(at_(b + more[1] - 1 if w_ else a - more[0]) - t) < 130 for t in low_): more[w_] -= 5
                more[w_] = max(0, more[w_])
            viaduct(R, k, M[a - more[0]:b + more[1]], half[a - more[0]:b + more[1]], mouth, more, [(q, t) for q, t in names if q['up']], full_, DL, DY, DW, DT, sup, ST_, done, KEEP, TR, TG)
    pickle.dump(KEEP, open(os.path.join(STAGE, 'metro.pkl'), 'wb'))
def entries(q, k, line, t, wip):
    """A station below the street shows only its ways down: a glass pavilion on either pavement at both ends of the hall."""
    got = []
    for d in (-70, 70, -35, 35, 0):
        for side in (1, -1):
            if len(got) >= 4 or any(e[2] == side and abs(e[3] - d) < 60 for e in got): continue
            p, a = line.interpolate(t + d), line.interpolate(t + d + 2); u = np.array([a.x - p.x, a.y - p.y]); u /= max(np.hypot(*u), .1); n = np.array([-u[1], u[0]]) * side; best = None
            for o in np.arange(8, 46, 2):
                c = np.array([p.x, p.y]) + n * o; b = road(*c, 60)
                if not b: continue
                v = np.array([b[3] - c[0], b[4] - c[1]]); L_ = np.hypot(*v)
                if L_ < .5: continue
                v /= L_; w = np.array([-v[1], v[0]]); g = Polygon([c + w * 6 + v * 2.6, c - w * 6 + v * 2.6, c - w * 6 - v * 2.6, c + w * 6 - v * 2.6]); free = all(RL[j].distance(g) > max(RD[j]['wl'], RD[j]['wr']) + .7 for j in RT.query(g.buffer(16))); hit = sum(B[i]['g'].intersection(g).area for i in T1.query(g)); 
                if free and hit < 60 and not rails.on([c], 9)[0] and (best is None or o + hit < best[0]): best = (o + hit, c, v, w, g)
            if best: _, c, v, w, g = best; got.append((c, v, side, d, w, g))
    for c, v, side, d, w, g in got:
        for i in T1.query(g):
            if B[i]['g'].intersection(g).area > 2: take(i, 'metro entrance')
        spot(f"{q['name']} metro way down {side} {d}", 'entry', *c, towards(*w), 8, 4.5, look=k, wip=wip, side=1 if (v[0] * w[1] - v[1] * w[0]) > 0 else -1, sign=sign(q['name'].upper(), 'metro' + k, q['kn']))
    print('station below', k, q['name'], len(got), 'ways down')
def side_(j, q):
    """Metres from a place to the edge of street j, on the side where it lies (less than nought: in the lanes)."""
    p = Point(q); s = RL[j].project(p); a, b = RL[j].interpolate(max(0, s - 1)), RL[j].interpolate(s + 1); c = (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x); return RL[j].distance(p) - (RD[j]['wr'] if c > 0 else RD[j]['wl'])
def viaduct(R, k, M, half, mouth, more, names, full_, DL, DY, DW, DT, sup, ST_, done, KEEP, TR, TG):
        SL = .036
        for w_ in (0, 1):      # The way down to a tunnel: walls instead of piers, so no street may pass within reach of it from where the trough hangs lower than 5.5 m to the back of the concrete box. Moved along the line or a little to its side until that is so.
            if not mouth[w_]: continue
            Mo, ho = (M, half) if w_ else (M[::-1], half[::-1]); l_ = LineString(Mo); LT = l_.length; L0 = LT - 2. * more[w_]; V = np.arange(max(0, L0 - 900), LT, 5.); O = np.arange(-9, 9.1, .5); stn = max([l_.project(full_.interpolate(t)) for _, t in names if l_.distance(full_.interpolate(t)) < 5] or [-1e9])
            X = shapely.get_coordinates(shapely.line_interpolate_point(l_, V)); d_ = np.gradient(X, axis=0); d_ /= np.hypot(*d_.T)[:, None] + 1e-9; n_ = np.stack([-d_[:, 1], d_[:, 0]], 1); room = np.full((len(V), len(O)), 99.)
            for i, p in enumerate(X):
                for j in RT.query(Point(p).buffer(26)):
                    for o_, o in enumerate(O): room[i, o_] = min(room[i, o_], side_(j, p + n_[i] * o))
                for j in TR.query(Point(p).buffer(16)):
                    for o_, o in enumerate(O): room[i, o_] = min(room[i, o_], TG[j].distance(Point(p + n_[i] * o)) - 2.2)
            wide_ = float(ho[-1]) + 3.; best = None
            for sl in (.036, .05, .065, .085, .1):
                for m_ in np.arange(LT - 32, max(200, L0 - 800), -5.):
                    if m_ - stn < 76 + 11 / sl: continue
                    z = (V > m_ - 8.2 / sl) & (V < m_ + 34); r_ = room[z].min(0) if z.any() else np.full(len(O), 99.)
                    for o_ in np.flatnonzero(r_ > wide_ - .4):
                        c = abs(m_ - L0) / 40 + abs(O[o_]) + (sl - .036) * 110
                        if best is None or c < best[0]: best = (c, m_, sl, O[o_])
            if best is None:      # nowhere: where it does least harm
                for sl in (.085, .1):
                    for m_ in np.arange(LT - 32, max(200, L0 - 500), -5.):
                        if m_ - stn < 76 + 11 / sl: continue
                        z = (V > m_ - 8.2 / sl) & (V < m_ + 34); r_ = np.maximum(wide_ - room[z], 0).sum(0); o_ = int(np.argmin(r_ + np.abs(O) * .2)); c = r_[o_]
                        if best is None or c < best[0]: best = (c, m_, sl, O[o_])
                if best is None: best = (0, L0, .1, 0.)
                print('   the ramp of', k, 'has no place free of streets: took', [round(float(v), 2) for v in best])
            _, m_, sl, o = best; SL = max(SL, sl); print('   mouth of', k, 'moved', round(m_ - L0), 'm along,', round(o, 1), 'm to the side, 1 in', round(1 / sl)); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Mo, axis=0).T))]; a_ = m_ - 8.6 / sl; b_ = max(a_ - 110, stn + 75, 0); u = np.clip((s_ - b_) / max(a_ - b_, 1), 0, 1); u = u * u * (3 - 2 * u)
            g_ = np.gradient(Mo, axis=0); g_ /= np.hypot(*g_.T)[:, None] + 1e-9; Mo = Mo + np.stack([-g_[:, 1], g_[:, 0]], 1) * (u * o)[:, None]; keep = s_ <= m_ + .5; Mo, ho = Mo[keep], ho[keep]; M, half = (Mo, ho) if w_ else (Mo[::-1], ho[::-1])
        young = not R['open']; line = LineString(M); s = np.r_[0, np.cumsum(np.hypot(*np.diff(M, axis=0).T))]; G = H_at(H, M[:, 0], M[:, 1]); low = G + 10.6 + (0 if k == 'blue' else .8); over = np.zeros(len(M), bool)
        for q, p in enumerate(M):
            P_ = Point(p)
            for j in DT.query(P_.buffer(26)):
                if DL[j].distance(P_) < DW[j] + half[q] + 3.2: y = np.interp(DL[j].project(P_, normalized=True) * (len(DY[j]) - 1), np.arange(len(DY[j])), DY[j]); low[q] = max(low[q], y + 8.9)
            for j in TR.query(P_.buffer(12)):
                if (c := TG[j].distance(P_)) < half[q] + 5 and j < len(RY): low[q] = max(low[q], float(np.interp(TG[j].project(P_), RY[j]['s'], RY[j]['y'])) + 9.4)
            for d in done:      # over the line that is there already
                if d['l'].distance(P_) < half[q] + 7: low[q] = max(low[q], float(np.interp(d['l'].project(P_), d['s'], d['up'])) + 8.6); over[q] = True
        cap = np.full(len(M), 1e9)      # down into the tunnel
        if mouth[0]: cap = np.minimum(cap, G[0] + .7 + s * SL)
        if mouth[1]: cap = np.minimum(cap, G[-1] + .7 + (s[-1] - s) * SL)
        low = np.minimum(low, np.maximum(cap, G + .7)) if any(mouth) else low
        up = low.copy(); ds = np.diff(s)      # no steeper than 3 in 100, then rounded off
        for q in range(1, len(up)): up[q] = max(up[q], up[q - 1] - SL * ds[q - 1])
        for q in range(len(up) - 2, -1, -1): up[q] = max(up[q], up[q + 1] - SL * ds[q])
        for _ in range(3): up = np.convolve(np.pad(up, 30, mode='edge'), np.ones(61) / 61, 'valid')
        lift = np.maximum(low - up, 0); lift = np.convolve(np.pad(np.array([lift[max(0, q - 40):q + 41].max() for q in range(len(lift))]), 40, mode='edge'), np.ones(81) / 81, 'valid'); up += lift; ps = []; ground = up - G
        for j in ST_.query(line.buffer(7)): c = sup[j]; ps.append((line.project(c), c.x, c.y, line.distance(c)))
        ps.sort(); q = [ps[0]] if ps else []
        for p in ps[1:]: (p[0] - q[-1][0] > 7) and q.append(p)
        ps = q; full = []; clear_ = lambda x, z: min([side_(j, (x, z)) for j in RT.query(Point(x, z).buffer(14))] + [DL[j].distance(Point(x, z)) - DW[j] - .6 for j in DT.query(Point(x, z).buffer(16))] + [TG[j].distance(Point(x, z)) - 3. for j in TR.query(Point(x, z).buffer(5))] + [B[i]['g'].distance(Point(x, z)) - .8 for i in T1.query(Point(x, z).buffer(3))] + [3.])
        def stand(t, x, z, own=0.):
            """A pier in the lanes moves to the median or the edge of the street; where neither is near, a portal: a beam over the street on two columns."""
            if clear_(x, z) > -1.05: return (t, x, z, own)
            best = None; two = None
            for d in (0, 3, -3, 6, -6):
                p, a = line.interpolate(t + d), line.interpolate(t + d + 1); n = np.array([-(a.y - p.y), a.x - p.x]); n /= max(np.hypot(*n), 1e-6); O = np.arange(-15, 15.1, .5); c = np.array([clear_(p.x + n[0] * o, p.y + n[1] * o) for o in O])
                for o, v in zip(O, c):
                    if abs(o) <= 6.5 and v > -.8 and (best is None or min(v, .6) * 2 - abs(o) * .3 - abs(d) * .1 > best[0]): best = (min(v, .6) * 2 - abs(o) * .3 - abs(d) * .1, (t + d, p.x + n[0] * o, p.y + n[1] * o, 0.))
                l_, r_ = [o for o, v in zip(O, c) if o < -1.5 and v > .3], [o for o, v in zip(O, c) if o > 1.5 and v > .3]
                if l_ and r_ and max(l_) * -1 + min(r_) < 27 and (two is None or min(r_) - max(l_) + abs(d) * .2 < two[0]): two = (min(r_) - max(l_) + abs(d) * .2, (t + d, p.x + n[0] * max(l_), p.y + n[1] * max(l_), -2., p.x + n[0] * min(r_), p.y + n[1] * min(r_)))
            return best[1] if best else two[1] if two else (t, x, z, -1.)
        ends = [0.] + [p[0] for p in ps] + [line.length]
        def free(t):      # the best stand near by: clear of the lanes or on the middle line of a wide street, not far from under the tracks
            best = None
            for d in (0, 4, -4, 8, -8):
                p, a = line.interpolate(t + d), line.interpolate(t + d + 1); n = np.array([-(a.y - p.y), a.x - p.x]); n /= max(np.hypot(*n), 1e-6)
                for o in np.arange(-7, 7.1, .5):
                    q = Point(p.x + n[0] * o, p.y + n[1] * o); c = min([.2 if not RD[j]['ow'] and RD[j]['wl'] + RD[j]['wr'] > 8.5 and RL[j].distance(q) < .5 else RL[j].distance(q) - min(RD[j]['wl'], RD[j]['wr']) - .9 for j in RT.query(q.buffer(14))] + [DL[j].distance(q) - DW[j] - 1.2 for j in DT.query(q.buffer(16))] + [TG[j].distance(q) - 3. for j in TR.query(q.buffer(4))] + [B[i]['g'].distance(q) - 1 for i in T1.query(q.buffer(3))] + [1.]); v = min(c, .3) * 6 - abs(o) * .25 - abs(d) * .1
                    if best is None or v > best[0]: best = (v, t + d, q.x, q.y, 0. if c > -.2 else -1.)
            return best[1:]
        for u, v in zip(ends, ends[1:]):
            n = max(1, round((v - u) / 28)) if v - u > 62 else 1; full += [free(u + (v - u) * i / n) for i in range(1, n)]
        ps = sorted(stand(*p) for p in ps + full); at = lambda t, v: float(np.interp(t, s, v))
        st = []; run = []      # stations of the lines being built: eight or so spans of 19 to 20 m in a row
        for u, v in zip(ps, ps[1:]):
            if young and 17.5 <= v[0] - u[0] <= 22.6 and u[3] != -1 and v[3] != -1: run.append((u[0], v[0]))
            else: (len(run) >= 6) and st.append((run[0][0] + run[-1][1]) / 2); run = []
        stations = []
        for q, t in names:
            p = full_.interpolate(t); m = line.project(p)
            if line.distance(p) > 5 or not 75 < m < line.length - 75: continue
            if young: c = min(st, key=lambda v: abs(v - m), default=1e9); m = c if abs(c - m) < (500 if q['guess'] else 90) else m
            def hits(m):      # another line's station in the same place, or its tracks right through this one
                z_ = substring(line, max(0, m - 62), min(line.length, m + 62)).buffer(13., cap_style='flat'); y_ = at(m, up); return any(z_.intersects(g) and abs(y_ - v) < 15.5 for d in done for g, v in d['halls']) or any(z_.intersects(d['l'].buffer(4.5)) and abs(y_ - np.interp(d['l'].project(line.interpolate(m)), d['s'], d['up'])) < 13.5 for d in done if d['line'] != k)
            if hits(m):
                c = next((m + s_ * e for s_ in range(15, 460, 15) for e in (1, -1) if 80 < m + s_ * e < line.length - 80 and not hits(m + s_ * e)), None); print('   station', q['name'], 'of', k, 'stands in another one:', 'left out' if c is None else f'moved {round(c - m)} m')
                if c is None: continue
                m = c
            if any(abs(m - x[0]) < 400 for x in stations) or at(m, up - G) < 8: print('no room for', q['name']); continue
            L_ = 60. if q['guess'] or not young else 66.; stations.append((m, L_, q)); c = line.interpolate(m); print('station', k, q['name'], 'at', [round(float(v), 5) for v in unproject(c.x, c.y)[::-1]], 'half', round(at(m, half), 1), 'moved' if abs(m - line.project(p)) > 5 else '')
        for m, h, q in stations: z = (s > m - h - 4) & (s < m + h + 4); up[z] = max(up[z].max(), G[z].max() + 11.6, max([float(np.interp(DL[j].project(line.interpolate(t), normalized=True) * (len(DY[j]) - 1), np.arange(len(DY[j])), DY[j])) + 12.4 for t in np.arange(m - h, m + h, 5.) for j in DT.query(line.interpolate(t).buffer(24)) if DL[j].distance(line.interpolate(t)) < DW[j] + 10.8 and DY[j].max() > gy(*line.interpolate(m).coords[0]) + 1.5] or [-1e9]))      # platforms lie level, the hall under them clear of the street and of any deck
        for _ in range(2): up2 = np.convolve(np.pad(up, 12, mode='edge'), np.ones(25) / 25, 'valid'); up = np.where(np.any([(s > m - h - 26) & (s < m + h + 26) for m, h, _ in stations] or [np.zeros(len(s), bool)], axis=0), np.maximum(up2, up * (s > -1)), up2)
        if any(mouth): up = np.minimum(up, np.maximum(cap, G + .7)); up = np.convolve(np.pad(up, 6, mode='reflect', reflect_type='odd'), np.ones(13) / 13, 'valid')      # the smoothing must not lift the mouth
        ps = [p for p in ps if at(p[0], up - G) > 4.6]; L = line.length; n = max(1, round(L / 260)); cut = sorted({0., *([min(ps, key=lambda p: abs(p[0] - L * i / n))[0] for i in range(1, n)] if ps else []), L}); print(k, 'length', round(L), 'mouths', mouth, 'piers', len(ps), 'of the map', sum(p[3] > 0 for p in ps), 'in a street', sum(p[3] == -1 for p in ps), 'portals', sum(len(p) > 4 for p in ps), 'rail height over ground', np.percentile(up - G, [0, 50, 100]).round(1))
        for i, (u, v) in enumerate(zip(cut, cut[1:])):
            c = line.interpolate((u + v) / 2); tt = np.unique(np.r_[np.arange(u, v, 7.), v]); y0 = min(gy(*line.interpolate(t).coords[0]) for t in tt); pt = [[r2(line.interpolate(t).x - c.x), r2(line.interpolate(t).y - c.y), r2(at(t, up) - y0), r2(at(t, half)), r2(t)] + ([r2(at(t, G) - y0)] if at(t, up - G) < 5.2 else []) for t in tt]
            pi = [[r2(p[1] - c.x), r2(p[2] - c.y), r2(gy(p[1], p[2]) - y0), r2(at(p[0], up) - y0), r2(p[0]), 1 if p[3] == -1 else 0, *([r2(p[4] - c.x), r2(p[5] - c.y), r2(gy(p[4], p[5]) - y0)] if len(p) > 4 else [])] for p in ps if u <= p[0] < v or (i == len(cut) - 2 and p[0] == v)]
            OUT.append(dict(name=f'metro {k} {round(M[0][0])} {i}', kind='metro', x=r2(c.x), z=r2(c.y), y=r2(y0), yaw=0, r=r2((v - u) / 2 + 14), h=r2(max(p[2] for p in pt) + 8), line=pt, piers=pi, look=k, wip=int(young), **({'mouth': 1} if mouth[0] and i == 0 else {'mouth': 2} if mouth[1] and i == len(cut) - 2 else {})))
        for m, h, q in stations:      # what the eye in the sky took for a house there is the station itself
            z_ = substring(line, max(0, m - h - 12), min(line.length, m + h + 12)).buffer(12, cap_style='flat')
            for i in T1.query(z_):
                if B[i]['g'].intersection(z_).area > .35 * B[i]['g'].area or B[i]['g'].intersection(z_.buffer(-2.5)).area > 40 and B[i]['g'].area < 3000: take(i, 'metro station'); B[i]['g'].area > 700 and print('   big one gone for the station', q['name'], round(B[i]['g'].area), B[i]['name'])
            for i in T1.query(z_.buffer(12)):      # and the long narrow ones beside it: its ways up and its platforms' roofs
                e = np.array(B[i]['g'].minimum_rotated_rectangle.exterior.coords) if B[i]['g'].area < 900 else None
                if e is not None: l1, l2 = sorted((np.hypot(*(e[1] - e[0])), np.hypot(*(e[2] - e[1])))); (l1 < 8 and l2 > 3.4 * l1 and l2 > 12) and take(i, 'metro station')
        z_ = line.buffer(4.6, cap_style='flat'); far_ = 0
        for i in T1.query(z_):
            g = B[i]['g']; q = g.intersection(z_)
            if q.area < 3: continue
            t = line.project(q.centroid)
            if B[i]['h'] + B[i]['hi'] > at(t, up) - 1.6 or q.area > .5 * g.area: take(i, 'under the metro'); far_ += 1; g.area > 700 and print('   big house in the way of the viaduct', round(g.area), 'h', round(B[i]['h'], 1), B[i]['name'], [round(float(w), 5) for w in unproject(g.centroid.x, g.centroid.y)[::-1]])
        print('   houses in the way of the viaduct', far_)
        for m, h, q in stations:
            c = line.interpolate(m); y0 = gy(c.x, c.y); pt = [[r2(line.interpolate(t).x - c.x), r2(line.interpolate(t).y - c.y), r2(at(t, up) - y0), r2(at(t, half)), r2(t - m)] for t in np.linspace(m - h, m + h, 17)]
            near_ = [[r2(p[1] - c.x), r2(p[2] - c.y), r2(gy(p[1], p[2]) - y0), r2(p[0] - m)] for p in ps if m - h - 2 <= p[0] <= m + h + 2]
            OUT.append(dict(name=f"{q['name']} metro station {round(m)}", kind='station', x=r2(c.x), z=r2(c.y), y=r2(y0), yaw=0, r=86, h=r2(max(p[2] for p in pt) + 9), line=pt, piers=near_, look=k, wip=int(young), sign=sign(q['name'].upper() + ' METRO STATION', 'metro' + k, q['kn'])))
        done.append(dict(l=line, s=s, up=up, line=k, halls=[(substring(line, max(0, m - h), min(line.length, m + h)).buffer(13., cap_style='flat'), at(m, up)) for m, h, q in stations])); KEEP.append(dict(line=k, open=R['open'], M=M, up=up, half=half, s=s, mouth=mouth, stations=[(m, q['name']) for m, h, q in stations]))
metro()
def hung():
    """Bridges that hang on cables (x_bridges.stayed() finds them in the map): portals and stays over the decks that x_bridges.py has made."""
    A = unpack(apath('bridges', 'bridges.bin'))[1]; Y = {}; o = 0
    for i, n in zip(A['e_id'], A['e_n']): Y[int(i)] = np.array(A['y'][o:o + n], float) / 100; o += int(n)
    for name, ids in x_bridges.stayed(E):
        ids = [i for i in ids if i in Y]
        if not ids: continue
        L = [LineString(E[i]['p']) for i in ids]; l = L[0]; n = max(8, round(l.length / 6)); pt = []
        for v in np.linspace(0, l.length, n + 1):      # the middle of all its carriageways, as wide as they reach
            p, a, b = l.interpolate(v), l.interpolate(max(0, v - 1)), l.interpolate(min(l.length, v + 1)); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); r = np.array([-d[1], d[0]]); w, ys = [], []
            for i, m in zip(ids, L): q = m.interpolate(m.project(p)); c = np.array([q.x - p.x, q.y - p.y]) @ r; w += [c - max(E[i]['wl'], E[i]['wr']), c + max(E[i]['wl'], E[i]['wr'])]; ys.append(float(np.interp(m.project(p, normalized=True) * (len(Y[i]) - 1), range(len(Y[i])), Y[i])))
            m = np.array([p.x, p.y]) + r * (min(w) + max(w)) / 2; pt.append((*m, max(ys) + .14, (max(w) - min(w)) / 2 + .5, v))
        pt = np.array(pt); c = pt[len(pt) // 2, :2]; y0 = gy(*c); t = [x_bridges.TOWER * l.length, (1 - x_bridges.TOWER) * l.length]; at = lambda v, k: float(np.interp(v, pt[:, 4], pt[:, k]))
        OUT.append(dict(name=name, kind='stays', x=r2(c[0]), z=r2(c[1]), y=r2(y0), yaw=0, r=r2(l.length / 2 + 14), h=34, line=[[r2(p[0] - c[0]), r2(p[1] - c[1]), r2(p[2] - y0), r2(p[3]), r2(p[4])] for p in pt], towers=[r2(v) for v in t], foot=[r2(gy(at(v, 0), at(v, 1)) - y0) for v in t], up=21.)); print('hangs on cables:', name, round(l.length), 'm', len(ids), 'carriageways, half width', pt[:, 3].round(1).min(), pt[:, 3].round(1).max())
hung()
def off_the_tracks():
    """Houses that the eye in the sky drew over the railway: gone, unless a big one only touches it (then the railway runs under its edge as it does at the great stations)."""
    n = 0
    for j, g in enumerate(rails.bed().geometries):
        z_ = g.buffer(2.6, cap_style='flat')
        for i in T1.query(z_):
            q = B[i]['g'].intersection(z_).area
            if q > 6 and (B[i]['g'].area < 2500 or q > .15 * B[i]['g'].area): take(i, 'on the railway'); n += 1; B[i]['g'].area > 1500 and print('   big house on the railway', round(B[i]['g'].area), round(q), B[i]['name'])
    print('houses on the railway', n)
off_the_tracks()

# ---------------------------------------------------------------- letters: one picture, white = letters' own colours, drawn the right way round (the model turns them)
STY = dict(crown=(None, '#ffffff', 60, 0), relief=('#d9d2c0', '#5a1f14', 58, .1), temple=('#8c1a12', '#ffd23c', 52, .12), police=('#12337c', '#ffffff', 50, .12), shop=('#1c1c1e', '#ffffff', 66, .25), milk=('#1d55b5', '#ffffff', 56, .15), fuel=('#f2f2ee', '#23303c', 46, .15), arch=('#0f5a34', '#ffe9a8', 58, .12), gate=('#4a4f55', '#ffffff', 66, .3), metroblue=('#20489c', '#ffffff', 52, .12), metropurple=('#5b2c83', '#ffffff', 52, .12), metrogreen=('#14713a', '#ffffff', 52, .12), metroyellow=('#e3b21c', '#1d1b16', 52, .12), metropink=('#b83a78', '#ffffff', 52, .12), box=('#222', '#fff', 50, .1))
def letters():
    KN, EN = '/tmp/kn/kn700.ttf', None
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'):
        if os.path.exists(f): EN = f; break
    im = []; 
    for k, (t, st, kn) in SIGNS.items():
        bg, fg, size, pad_ = STY[st]; fe = ImageFont.truetype(EN or KN, size); fk = ImageFont.truetype(KN, int(size * .92)); w = int(fe.getlength(t)); wk = int(fk.getlength(kn)) if kn else 0; W = max(w, wk) + int(size * 1.1); Hh = int(size * (1.5 if not kn else 2.9)); c = Image.new('RGBA', (W, Hh), bg or (255, 255, 255, 0)); d = ImageDraw.Draw(c)
        if kn: d.text((W / 2, size * .82), kn, font=fk, fill=fg, anchor='mm'); d.text((W / 2, size * 2.12), t, font=fe, fill=fg, anchor='mm')
        else: d.text((W / 2, Hh / 2), t, font=fe, fill=fg, anchor='mm')
        im.append((k, c))
    im.sort(key=lambda q: -q[1].height); SZ = 2560; x = y = row = 0; at = {}; A = Image.new('RGBA', (SZ, 8000), (255, 255, 255, 0))
    for k, c in im:
        if x + c.width + 8 > SZ: x = 0; y += row + 8; row = 0
        A.paste(c, (x, y)); at[k] = (x, y, c.width, c.height); x += c.width + 8; row = max(row, c.height)
    hh = (y + row + 7) // 8 * 8
    A = A.crop((0, 0, SZ, hh)); A.save(os.path.join(OUTP, 'signs.webp'), quality=92, method=6, exact=True); print('letters', SZ, hh, 'used', y + row, 'font', EN); return {k: [round(v[0] / SZ, 5), round(v[1] / hh, 5), round((v[0] + v[2]) / SZ, 5), round((v[1] + v[3]) / hh, 5), round(v[2] / v[3], 3)] for k, v in at.items()}
BOARDS = [('XEROX  &  LAMINATION', 'ಜೆರಾಕ್ಸ್', '#f4d21f', '#8c1210'), ('TRAVELS', 'ಟ್ರಾವೆಲ್ಸ್', '#1b56a8', '#ffffff'), ('DENTAL CARE', 'ದಂತ ಚಿಕಿತ್ಸೆ', '#f4f6f6', '#0c7a8a'), ('TAX  &  AUDIT', '', '#2a2f38', '#f1d27a'), ('MOBILE REPAIR', 'ಮೊಬೈಲ್', '#d4311f', '#ffffff'), ('BAKERY  &  SWEETS', 'ಬೇಕರಿ', '#7c1c3c', '#ffe08a'), ('TUITION CENTRE', 'ಟ್ಯೂಷನ್', '#0d6b3c', '#ffffff'), ('SALON', 'ಸಲೂನ್', '#1a1a1c', '#ff7ab0'), ('MEDICALS', 'ಮೆಡಿಕಲ್ಸ್', '#ffffff', '#1b8a3a'), ('TAILORS', 'ಟೈಲರ್ಸ್', '#5a2d8c', '#ffffff'), ('PURE VEG  TIFFINS', 'ತಿಂಡಿ', '#1f7a2e', '#ffee9c'), ('COURIER', 'ಕೊರಿಯರ್', '#e8731c', '#ffffff'), ('OPTICALS', 'ಆಪ್ಟಿಕಲ್ಸ್', '#ffffff', '#1b3f94'), ('CO-WORKING', '', '#103c46', '#9be3c8'), ('STATIONERY', 'ಸ್ಟೇಷನರಿ', '#c8162e', '#ffffff'), ('JUICE  &  CHAATS', 'ಜ್ಯೂಸ್', '#f08a1d', '#3a1206')]
for k, (en, kn, bg, fg) in enumerate(BOARDS): STY[f'board{k}'] = (bg, fg, 34, 0); sign(en, f'board{k}', kn)
for q_ in [os.path.join(HERE, 'places_auto.py')]: exec(compile(open(q_, encoding='utf8').read(), q_, 'exec'))      # the open ground of every area, by rule
AT = letters(); signs_in()
for o in OUT:
    if o.get('sign'): o['sign'] = AT[o['sign']]
    elif 'sign' in o: del o['sign']
seen = set(); TAKEN = [t for t in TAKEN if not ((t['x'], t['z']) in seen or seen.add((t['x'], t['z'])))]
json.dump(dict(places=OUT, boards=[AT[f'{en}|board{k}|{kn}'] for k, (en, kn, *_) in enumerate(BOARDS)]), open(os.path.join(OUTP, 'places.json'), 'w'), ensure_ascii=False, separators=(',', ':')); os.makedirs(FEAT, exist_ok=True); open(os.path.join(FEAT, 'taken.json'), 'w').write('[\n' + ',\n'.join(json.dumps(t, ensure_ascii=False) for t in TAKEN) + '\n]\n')
print(len(OUT), 'places', len(TAKEN), 'taken', os.path.getsize(os.path.join(OUTP, 'places.json')) // 1024, 'KB')
