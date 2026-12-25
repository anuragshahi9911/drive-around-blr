"""Street furniture of Bangalore that the tiles do not carry: what hangs on each pole, all the wires, name boards, gantries, barricades, bus stops' names, carts, heaps, hoardings and banners.
Reads the stages and public/world/tiles; writes public/furniture/city.bin, boards.png and decals.webp. Run again after s5/s6:  python x_furniture.py
city.bin: run = ten numbers a tile [i, j, first prop, props, first wire, wires, first thing, things, 0, 0]; v_* one per prop of the tiles; w_* wires; q_* things, kinds in meta.kinds (names of models or of small groups in src/features/furniture/index.ts)."""
import collections, sys, zlib
import numpy as np, shapely
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import LineString, Point
from common import *; import x_boards as XB
FO = os.path.join(OUTA, 'furniture'); os.makedirs(FO, exist_ok=True)
SIGNAL, STOP, LAMP, BUS = 0, 1, 2, 7
BUNDLE, DROP, CABLE, HEAVY = range(4)          # wires: power lines with all that hangs under them; to a house; one black cable; three thick ones to a transformer
KINDS = ['transformer', 'street', 'gantry', 'gsign', 'barricade', 'umbrella', 'coconut', 'tea', 'chaat', 'flowers', 'fruit', 'istri', 'juice', 'bajji', 'garbage', 'sand', 'bricks', 'rings', 'unipole', 'flex', 'poster', 'nopark', 'cobbler', 'rubble']
K = {k: i for i, k in enumerate(KINDS)}
hsh = lambda s: zlib.crc32(s.encode()) / 2**32
right = lambda d: np.array([-d[1], d[0]])
class Line:
    def __init__(s, p): s.p = p; s.l = np.cumsum(np.r_[0, np.hypot(*np.diff(p, axis=0).T)]); s.L = s.l[-1]
    def at(s, t): t = min(max(t, 0), s.L); j = min(max(np.searchsorted(s.l, t, 'right') - 1, 0), len(s.p) - 2); d = s.p[j+1] - s.p[j]; n = np.hypot(*d) or 1; return s.p[j] + d * ((t - s.l[j]) / n), d / n
class Spots:
    """Things that stand about, with their radius: is there room?"""
    def __init__(s): s.g = collections.defaultdict(list)
    def add(s, x, z, r): s.g[int(x // 8), int(z // 8)].append((x, z, r))
    def free(s, x, z, r):
        i, j = int(x // 8), int(z // 8)
        return all((q[0] - x) ** 2 + (q[1] - z) ** 2 > (q[2] + r) ** 2 for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1) for q in s.g.get((a, b), ()))
PLACES = {'Silk Board': (12.9177, 77.6238), 'Marathahalli': (12.9569, 77.7011), 'K.R. Puram': (13.0075, 77.695), 'Whitefield': (12.9698, 77.75), 'Electronic City': (12.845, 77.66), 'Koramangala': (12.9352, 77.6245), 'HSR Layout': (12.9116, 77.6389), 'Bellandur': (12.9304, 77.6784), 'Sarjapur': (12.86, 77.786), 'Hosur': (12.7409, 77.8253), 'B.T.M. Layout': (12.9166, 77.6101), 'M.G. Road': (12.9756, 77.6063), 'Bommanahalli': (12.9063, 77.6243), 'Dommasandra': (12.881, 77.7514), 'Iblur': (12.9216, 77.6655), 'Agara': (12.9237, 77.648), 'Madiwala': (12.9221, 77.6177), 'Haralur': (12.902, 77.6627), 'Kasavanahalli': (12.9063, 77.6763)}
ROUTES = {'Outer Ring Road': (['Iblur', 'Bellandur', 'Marathahalli', 'K.R. Puram', 'Whitefield'], ['Agara', 'HSR Layout', 'Silk Board', 'B.T.M. Layout', 'Electronic City']), 'Hosur Road': (['Bommanahalli', 'Electronic City', 'Hosur'], ['Silk Board', 'Madiwala', 'Koramangala', 'M.G. Road']), 'Sarjapura Road': (['Iblur', 'Haralur', 'Dommasandra', 'Sarjapur'], ['Agara', 'Koramangala', 'Madiwala', 'M.G. Road'])}
ROUTES['Sarjapur Road'] = ROUTES['Sarjapura Road']

def city():
    from s1_read import osm, dem, H_at
    from s4_buildings import buildings, road_cells
    from s5_things import things, Kerbs
    import s2_streets as S
    rng = np.random.default_rng(5); X = things(); P, E, _ = S.graph(); ctl = X['ctl']; H = dem(); B = [b for b in buildings() if not b['gone']]; nodes, ways, areas = osm(); G = lambda x, z: float(H_at(H, [x], [z])[0])
    for k, (e, (a, b)) in enumerate(zip(E, X['setb'])): e['sa'], e['sb'], e['k'], e['line'] = float(a), float(b), k, Line(e['p'])
    out = collections.defaultdict(list); [out[n].append((e, end)) for e in E if not e['tunnel'] for end, n in ((0, e['a']), (1, e['b']))]
    bt = STRtree([b['g'] for b in B]); rt = STRtree(road_cells()); TP = X['trees'][0]; K0 = Kerbs(S.road()); one = lambda t, p, d: len(t.query(Point(*p), 'dwithin', d)) > 0; land = S.land(); shapely.prepare(land)
    # --- the props as the tiles have them, in the tiles' order
    idx = json.load(open(os.path.join(OUT, 'index.json'))); tiles = [tuple(t) for t in idx['tiles']]; pk, pp, pyaw, pv, start = [], [], [], [], {}; n = 0
    for t in tiles:
        a = unpack(os.path.join(OUT, 'tiles', f'{t[0]}_{t[1]}.bin'))[1]; m = len(a['p_kind']) if 'p_kind' in a else 0; start[t] = (n, m); n += m
        if m: pk.append(a['p_kind']); pp.append(a['p_pos'].reshape(-1, 2) / 50 + np.array(t) * T); pyaw.append(a['p_yaw'] / 65536 * 2 * np.pi); pv.append(a['p_var'])
    pk, pp, pyaw, pv = map(np.concatenate, (pk, pp, pyaw, pv)); print('props', len(pk)); spot = Spots(); [spot.add(x, z, .3 if k in (0, 1, 2) else 1.8 if k == BUS else .8) for k, (x, z) in zip(pk, pp) if k != 9]; [spot.add(x, z, .25) for x, z in TP]; parked = cKDTree(pp[pk == 9])
    style, vnode, vedge, varm = np.zeros(len(pk), np.uint8), np.zeros(len(pk), np.uint16), np.zeros(len(pk), np.uint16), np.zeros(len(pk), np.uint8)
    # --- whose signals: the same places as in s5
    exp = []
    for e in E:
        if e['bridge'] or e['tunnel'] or e['c'] in (0, 13): continue
        for end in (1, 0):
            if end == 0 and e['ow'] or ctl[e['b'] if end else e['a']] != 2: continue
            sb = (e['sb'] if end else e['sa']) + 2.6
            if sb > e['line'].L - 2: continue
            q, d = e['line'].at(e['line'].L - sb if end else sb); d = d if end else -d; w = e['wr'] if end else e['wl']; r = right(d); s = q + r * (w + .65); n = e['b'] if end else e['a']; exp.append((*s, 0, 0, n, e['k'], 0))
            f = P[n] + d * (sb - .6) + r * (w + .65); exp.append((*f, 0, 1, n, e['k'], round(min(max(w - 2.6, 3.4), 6.5) * 10) if w > 7.2 and e['lanes'] >= 2 else 0))
    exp = np.array(exp); s = np.flatnonzero(pk == 0); on = lambda p: np.isin(np.arange(len(p)), rt.query(shapely.points(p), 'intersects')[0])
    f = np.flatnonzero(on(exp[:, :2])); i, q, n, _, _ = K0.near(exp[f, :2], 16); alt = exp[f[i]].copy(); alt[:, :2] = q + n * .65; exp = np.concatenate([exp, alt]); d, j = cKDTree(exp[:, :2]).query(pp[s]); good = d < .15; print('signals found', good.sum(), 'of', len(s)); vnode[s], vedge[s], varm[s] = exp[j, 4], exp[j, 5], exp[j, 6]; style[s] = np.where(good, 1, 0)
    # --- names: every board there is
    names, ni = [('', '')], {}
    def board(en, kn=None):
        k = XB.clean(en)
        if k not in ni: ni[k] = len(names); names.append((k, XB.say(en) if kn is None else kn))
        return ni[k]
    # --- bus stops: their names; every second one has a roof if there is room for it
    bs = [(project(x, z), t) for x, z, t in nodes if t.get('highway') == 'bus_stop']; s = np.flatnonzero(pk == BUS); d, j = cKDTree(np.array([p for p, _ in bs])).query(pp[s]); named = [(p, t['name']) for p, t in bs if t.get('name')]; nt = cKDTree(np.array([p for p, _ in named]))
    for i, dd, k in zip(s, d, j):
        nm = bs[k][1].get('name') if dd < 11 else None
        if not nm: q, m = nt.query(pp[i]); nm = named[m][1] if q < 160 else 'Bus Stop'
        vnode[i] = board(nm); f = np.array([np.sin(pyaw[i]), np.cos(pyaw[i])]); u = np.array([f[1], -f[0]]); c = pp[i] - f * .75; style[i] = 2 if not one(bt, c, 1.0) and not one(bt, c + u * 2, .8) and not one(bt, c - u * 2, .8) else 1
    print('bus stops', len(s), 'with a roof', int((style[s] == 2).sum()))
    W, Q = [], []; wire = lambda t, a, b: W.append((t, a[0], a[1], a[2], b[0], b[1], b[2])); put = lambda kind, p, yaw, v=0, c=0, h=0., s=1.: Q.append((K[kind], p[0], p[1], yaw % (2 * np.pi), v, c, h, s))
    def clear(p, r, wall=.3, road=.05): return shapely.contains_xy(land, *p) and not one(bt, p, r + wall) and not one(rt, p, max(r + road, .01)) and spot.free(p[0], p[1], r)
    # --- poles: which street each belongs to, one after the other; wires between them, across the crossings and to the houses
    L = np.flatnonzero((pk == LAMP) & (pv < 2)); et_ = [e for e in E if not e['bridge'] and not e['tunnel'] and not e['half'] and e['c'] not in (0, 8, 13)]; et = STRtree([LineString(e['p']) for e in et_]); by = collections.defaultdict(list); a, b = et.query_nearest(shapely.points(pp[L]), all_matches=False)
    for i, k in zip(L[a], b): by[et_[k]['k']].append((et.geometries[k].project(Point(*pp[i])), i))
    import locality as LO; z9 = LO.zone(pp[L][:, 0], pp[L][:, 1]) if len(L) else []; knot = {int(i) for i, z in zip(L, z9) if LO.ZONES[z] in ('pete', 'dense')}; ends = collections.defaultdict(list); links = set(); deg = collections.Counter()
    def link(i, j):
        if i == j or (min(i, j), max(i, j)) in links: return
        links.add((min(i, j), max(i, j))); a, b = pp[i], pp[j]; wire(BUNDLE, (*a, G(*a) + .15), (*b, G(*b) + .15)); deg[i] += 1; deg[j] += 1
        if i in knot and j in knot:      # telephone, cable and whatever else was slung along later
            for dy in (-.55, -.95): wire(BUNDLE, (*a, G(*a) + .15 + dy), (*b, G(*b) + .15 + dy * .8))
    for k, l in by.items():
        l.sort(); [link(i, j) for (s0, i), (s1, j) in zip(l, l[1:]) if np.hypot(*(pp[i] - pp[j])) < 46]; ends[E[k]['a']].append(l[0][1]); ends[E[k]['b']].append(l[-1][1])
    for n, l in ends.items():
        l = list(dict.fromkeys(l)); here, rest = l[:1], l[1:]
        while rest: d, i, j = min((np.hypot(*(pp[i] - pp[j])), i, j) for i in here for j in rest); rest.remove(j); here.append(j); d < 48 and link(i, j)
    drops = 0
    for i in L:
        g = G(*pp[i]) + .15; near = sorted((bt.geometries[k].distance(Point(*pp[i])), k) for k in bt.query(Point(*pp[i]), 'dwithin', 17))[:7]
        for d, k in near[:1 + int(rng.random() * 4) + (3 if i in knot else 0)]:
            if d < .6: continue
            q = np.array(shapely.shortest_line(Point(*pp[i]), bt.geometries[k]).coords[1]); q = q + (rng.normal(0, .05), 0); h = min(float(B[k].get('h', 6) or 6) - .4, rng.uniform(3.0, 6.4))
            if h > 2: wire(DROP, (*pp[i], g + rng.uniform(5.3, 6.9)), (*q, G(*q) + h)); drops += 1
    print('poles', len(L), 'links', len(links), 'drops', drops)
    # --- transformers on two poles: at corners and along the bigger streets, near a pole
    n = 0; tk = []
    for i in rng.permutation(L):
        if n >= 230: break
        if tk and min(np.hypot(*(pp[i] - q)) for q in tk) < 210: continue
        f = np.array([np.sin(pyaw[i]), np.cos(pyaw[i])]); u = np.array([f[1], -f[0]])
        for t in (4.2, -4.2, 6, -6, 8, -8):
            c = pp[i] + u * t - f * 1.0
            if clear(c, 1.25, .15, -.2) and clear(c + u * 1.2, .6, .1, .1) and clear(c - u * 1.2, .6, .1, .1): put('transformer', c, pyaw[i]); spot.add(*c, 1.9); g = G(*c) + .15; g0 = G(*pp[i]) + .15; [wire(HEAVY, (*(c + u * o), g + 6.2), (*pp[i], g0 + 7.0)) for o in (0,)]; tk.append(pp[i]); n += 1; break
    print('transformers', n)
    # --- boards with street names at the mouths of streets
    seen = collections.defaultdict(list); n = 0
    for nd, l in sorted(out.items()):
        if len({e['k'] for e, _ in l}) < 3: continue
        for e, end in l:
            nm = e['name']
            if not nm or e['bridge'] or e['half'] or e['c'] in (0, 8, 13, 9) or any(w in nm.lower() for w in ('flyover', 'underpass', 'interchange', 'internal', 'parking', 'ramp', 'service road', 'u/c')) or nm in ('Main Road', 'road'): continue
            if len({XB.clean(q['name']) for q, _ in l if q['name']} - {XB.clean(nm)}) == 0 and len(l) < 4 and hsh(nm + str(nd)) < .5: continue
            if any(np.hypot(*(P[nd] - q)) < 130 for q in seen[XB.clean(nm)]): continue
            s = (e['sb'] if end else e['sa']) + 1.6; q, d = e['line'].at(e['line'].L - s if end else s); d = d if end else -d; done = False
            for sg in (1, -1):
                for back in (0, 1.2, 2.6, 4.5):
                    w = (e['wr'] if (sg > 0) == bool(end) else e['wl']); c = q - d * back + right(d) * sg * (w + 1.25)
                    if clear(c, .75, .1, -.25): h = hsh(nm); put('street', c, np.arctan2(d[0], d[1]) - sg * .25, [0, 0, 0, 1, 1, 2][int(hsh(f'{int(c[0]) // 900},{int(c[1]) // 900}') * 6)], board(nm)); spot.add(*c, 1.0); seen[XB.clean(nm)].append(P[nd]); n += 1; done = True; break
                if done: break
    print('street boards', n)
    # --- gantries over the big roads
    n = 0; had = []; PL = {k: np.array(project(b, a)) for k, (a, b) in PLACES.items()}; words = {}
    for e in sorted(E, key=lambda e: -e['len']):
        r = ROUTES.get(e['name'])
        if not r or e['bridge'] or e['tunnel'] or e['c'] not in (1, 2, 3) or not e['ow'] or e['line'].L < 45: continue
        q, d = e['line'].at(e['line'].L * .5)
        if any(np.hypot(*(q - h[0])) < 620 and h[1] @ d > .3 for h in had): continue
        ahead = lambda l: [p for p in l if np.hypot(*(PL[p] - q)) > 700 and (PL[p] - q) @ d / np.hypot(*(PL[p] - q)) > .15]; l = max((ahead(r[0]), ahead(r[1])), key=lambda l: (len(l), sum((PL[p] - q) @ d for p in l)))
        if len(l) < 2: continue
        a, b = q - right(d) * (e['wl'] + .7), q + right(d) * (e['wr'] + .7); c = (a + b) / 2; wide = np.hypot(*(b - a))
        if one(bt, a, .4) or one(bt, b, .4) or any(o['bridge'] and LineString(o['p']).distance(Point(*c)) < wide / 2 + max(o['wl'], o['wr']) + 2 for o in E if abs(o['p'][0][0] - c[0]) < 700 and abs(o['p'][0][1] - c[1]) < 700): continue
        had.append((q, d)); yaw = np.arctan2(-d[0], -d[1]); put('gantry', c, yaw, min(255, round(wide * 10)), 0); spot.add(*a, .6); spot.add(*b, .6)
        pick = l[:1] + l[-2:] if len(l) > 2 else l; rows = [board(p) for p in dict.fromkeys(pick)][:3]
        for i, w in enumerate(rows): put('gsign', c, yaw, i, w, float(len(rows)), min(2.55, wide * .1))
        n += 1
    print('gantries', n)
    # --- police at the big crossings: an umbrella, barricades; some barricades left about
    done, nb = [], 0
    for nd in np.flatnonzero(ctl == 2):
        if any(np.hypot(*(P[nd] - q)) < 90 for q in done): continue
        l = [(e, end) for e, end in out[nd] if e['c'] < 7 and not e['bridge'] and not e['half']]
        if len(l) < 3: continue
        done.append(P[nd]); small = True
        for j, (e, end) in enumerate(l):
            s = (e['sb'] if end else e['sa']) + 3; q, d = e['line'].at(e['line'].L - s if end else s); d = d if end else -d; sg = 1 if j % 2 else -1; w = e['wr'] if (sg > 0) == bool(end) else e['wl']
            if small and clear(c := q + right(d) * sg * (w + 1.2), .5, .1, -.3): put('umbrella', c, np.arctan2(d[0], d[1])); spot.add(*c, .8); small = False
            for m in range(int(rng.integers(1, 4))):
                c = q - d * (3 + m * 1.75) + right(d) * sg * (w + rng.uniform(.55, .7))
                if clear(c, .3, .1, 0): put('barricade', c, np.arctan2(right(d)[0], right(d)[1]) + rng.normal(0, .12), int(rng.integers(256))); spot.add(*c, .8); nb += 1
    big = [e for e in E if e['c'] in (1, 2, 3, 4) and not e['bridge'] and not e['tunnel'] and not e['half'] and e['len'] > 40]
    for e in big:
        if rng.random() > e['len'] / 700: continue
        s = rng.uniform(e['sa'] + 6, max(e['sa'] + 7, e['line'].L - e['sb'] - 6)); q, d = e['line'].at(s); sg = 1 if rng.random() < .5 or e['ow'] else -1; w = e['wr'] if sg > 0 else e['wl']
        for m in range(int(rng.integers(1, 5))):
            q, d = e['line'].at(s + m * 1.7); c = q + right(d) * sg * (w + .55)
            if clear(c, .3, .1, 0): put('barricade', c, np.arctan2(right(d)[0], right(d)[1]) + rng.normal(0, .2), int(rng.integers(256))); spot.add(*c, .8); nb += 1
    print('barricades', nb)
    # --- who sells: carts at the kerb before shops, at bus stops, crossings and the gates of offices
    want = []
    for b in B:
        c = b['g'].centroid; m = {2: .5, 3: .34, 4: .3, 5: .5, 6: .8, 10: 2.5}.get(b['use'], 0) + (.12 if b['trade'] else 0) + (1.2 if b['use'] == 2 and b['g'].area > 1500 else 0)
        want += [(c.x + rng.normal(0, 9), c.y + rng.normal(0, 9), 1 if b['use'] == 5 else 2 if b['use'] == 2 else 0)] * int(rng.poisson(m))
    want += [(x + rng.normal(0, 8), z + rng.normal(0, 8), 0) for x, z in pp[pk == BUS] for _ in range(3)]; want += [(P[n][0] + rng.normal(0, 14), P[n][1] + rng.normal(0, 14), 0) for n in np.flatnonzero(ctl == 2) for _ in range(5)]
    want = np.array(want)[rng.permutation(len(want))]; i, q, m, s, d = K0.near(want[:, :2], 45); stalls = collections.Counter(); goods = ['coconut', 'tea', 'chaat', 'fruit', 'istri', 'juice', 'bajji', 'flowers', 'cobbler']; p0 = [[.17, .2, .16, .16, .06, .08, .1, .04, .03], [.1, .04, .02, .1, 0, 0, 0, .74, 0], [.24, .34, .1, .12, 0, .1, .1, 0, 0]]
    last = cKDTree(np.zeros((1, 2)) + 1e6); at = []
    for a, o, v in zip(q, m, want[i, 2].astype(int)):
        if len(at) >= 640: break
        if at and np.min(np.hypot(*(np.array(at) - a).T)) < 13: continue
        kind = goods[rng.choice(9, p=np.array(p0[v]) / sum(p0[v]))]; r = .5 if kind == 'cobbler' else 1.0
        for off in (1.15, 1.5, 2.0, .95):
            c = a + o * off; t = np.array([o[1], -o[0]])
            if clear(c, .6, .5, .1) and clear(c + t * .75, .55, .25, .1) and clear(c - t * .75, .55, .25, .1): put(kind, c, np.arctan2(-o[0], -o[1]) + rng.normal(0, .05), int(rng.integers(256))); spot.add(*c, 1.5); at.append(c); stalls[kind] += 1; break
    print('carts', dict(stalls))
    # --- heaps: garbage where a wall is blind, sand and bricks before houses that grow another floor
    small = [e for e in E if e['c'] in (4, 5, 6, 7) and not e['bridge'] and not e['tunnel'] and not e['half'] and e['len'] > 30]; w = np.array([e['len'] for e in small]); heaps = collections.Counter()
    for kind, many, r in (('garbage', 210, .8), ('sand', 170, 1.0), ('bricks', 120, .8), ('rubble', 90, .9), ('rings', 40, .8)):
        for k in rng.choice(len(small), many * 3, p=w / w.sum()):
            if heaps[kind] >= many: break
            e = small[k]; s = rng.uniform(4, e['line'].L - 4); q, d = e['line'].at(s); sg = 1 if rng.random() < .5 else -1; wd = e['wr'] if sg > 0 else e['wl']; o = right(d) * sg; c = q + o * (wd + r + rng.uniform(-.25, .5))
            if clear(c, r, .1, -.5): put(kind, c, np.arctan2(-o[0], -o[1]) + rng.normal(0, .1), int(rng.integers(256)), 0, 0, rng.uniform(.75, 1.25)); spot.add(*c, r); heaps[kind] += 1
    print('heaps', dict(heaps))
    # --- hoardings on one leg along the ring road and the other big ones; banners on bamboo at corners; bills on poles
    n = 0; had = []
    for e in sorted((e for e in E if e['c'] in (1, 2, 3) and not e['bridge'] and not e['tunnel'] and not e['half'] and e['len'] > 25), key=lambda e: hsh(str(e['k']))):
        if n >= 64: break
        for s in np.arange(10, e['line'].L - 8, 14):
            q, d = e['line'].at(s)
            if had and min(np.hypot(*(q - h)) for h in had) < (150 if e['c'] == 1 else 230): break
            o = right(d); c = None
            for off in (2.6, 4, 6, 8.5):
                c = q + o * (e['wr'] + off)
                if clear(c, .7, .4) and not one(bt, c, 2.2) and all(bt.geometries[k].distance(Point(*c)) > 3.2 or (B[k].get('h', 5) or 5) < 6.5 for k in bt.query(Point(*c), 'dwithin', 5.2)): break
                c = None
            if c is not None: put('unipole', c, np.arctan2(-d[0], -d[1]) - .12, int(rng.integers(12)) * 16 + int(rng.integers(12)), 0); spot.add(*c, .9); had.append(q); n += 1; break
    m = 0; had = []
    for nd in rng.permutation(np.array(sorted(out))):
        if m >= 170: break
        l = [(e, end) for e, end in out[nd] if e['c'] in (2, 3, 4, 5, 6) and not e['bridge'] and not e['half']]
        if len(l) < 3 or min(e['c'] for e, _ in l) > 5 or had and min(np.hypot(*(P[nd] - h)) for h in had) < 110: continue
        e, end = l[int(rng.integers(len(l)))]; s = (e['sb'] if end else e['sa']) + 3.2; q, d = e['line'].at(e['line'].L - s if end else s); d = d if end else -d
        for sg in (1, -1):
            wd = e['wr'] if (sg > 0) == bool(end) else e['wl']; u = right(d) * sg; c = q + u * (wd + 2.1)
            if clear(c, .35, .1) and clear(c + u * 1.3, .3, .05) and clear(c - u * 1.2, .3, .05, .1): put('flex', c, np.arctan2(d[0], d[1]), int(rng.integers(8))); spot.add(*c, 1.5); had.append(P[nd]); m += 1; break
    print('hoardings', n, 'banners', m)
    for i in L:
        if rng.random() < .22: put('poster', pp[i], pyaw[i] + (np.pi / 2 if rng.random() < .5 else -np.pi / 2), int(rng.integers(8)), 0, 1.75 + rng.random() * .5)
    for e in small:
        if rng.random() < e['len'] / 900:
            q, d = e['line'].at(e['line'].L * rng.uniform(.3, .7)); o = right(d) * (1 if rng.random() < .5 else -1); wd = e['wr'] if o @ right(d) > 0 else e['wl']; c = q + o * (wd + .7)
            if clear(c, .25, .1, -.05): put('nopark', c, np.arctan2(-o[0], -o[1]), 0); spot.add(*c, .3)
    # --- into the file, tile by tile
    tile = lambda x, z: (int(np.floor(x / T)), int(np.floor(z / T))); wi, qi = collections.defaultdict(list), collections.defaultdict(list); known = set(tiles)
    for i, w in enumerate(W): wi[tile(w[1], w[2])].append(i)
    for i, w in enumerate(Q): qi[tile(w[1], w[2])].append(i)
    run, wo, qo = [], [], []
    for t in tiles: run += [*t, *start[t], len(wo), len(wi[t]), len(qo), len(qi[t]), 0, 0]; wo += [(W[i], t) for i in wi[t]]; qo += [(Q[i], t) for i in sorted(qi[t], key=lambda i: Q[i][0])]
    A = np.array([w for w, _ in wo], float); O = np.array([t for _, t in wo], float) * T; q = np.array([w for w, _ in qo], float); o = np.array([t for _, t in qo], float) * T; c = lambda v: np.round(v * 50); u16 = lambda v: np.clip(v, 0, 65535).astype(np.uint16)
    arr = dict(run=np.array(run, np.int32), v_style=style, v_node=vnode, v_edge=vedge, v_arm=varm, w_t=A[:, 0].astype(np.uint8), w_ax=u16(c(A[:, 1] - O[:, 0])), w_az=u16(c(A[:, 2] - O[:, 1])), w_ay=c(A[:, 3]).astype(np.int16), w_bx=c(A[:, 4] - A[:, 1]).astype(np.int16), w_bz=c(A[:, 5] - A[:, 2]).astype(np.int16), w_by=c(A[:, 6] - A[:, 3]).astype(np.int16),
        q_k=q[:, 0].astype(np.uint8), q_x=u16(c(q[:, 1] - o[:, 0])), q_z=u16(c(q[:, 2] - o[:, 1])), q_yaw=u16(np.round(q[:, 3] / (2 * np.pi) * 65536) % 65536), q_v=q[:, 4].astype(np.uint8), q_c=u16(q[:, 5]), q_h=np.clip(q[:, 6] * 20, 0, 255).astype(np.uint8), q_s=np.clip(q[:, 7] * 100, 0, 255).astype(np.uint8))
    rows = XB.boards(names); size = pack(os.path.join(FO, 'city.bin'), dict(kinds=KINDS, names=len(names), rows=rows), arr); print('city.bin', size / 1e6, 'MB; things', collections.Counter(KINDS[int(k)] for k in q[:, 0]))
if __name__ == '__main__':
    if 'decals' in sys.argv: XB.decals()
    if 'city' in sys.argv or len(sys.argv) < 2: city()
