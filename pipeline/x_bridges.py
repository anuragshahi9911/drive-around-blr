"""Bridges: how high every deck runs, where the columns stand, the foot bridges. Writes public/bridges/bridges.bin.
   .venv/bin/python pipeline/x_bridges.py          (reads raw/stage; run it again whenever graph.bin was made anew)
   .venv/bin/python pipeline/x_bridges.py audit    lists steep and broken decks as the graph has them now"""
import sys, heapq, collections
import numpy as np, shapely, scipy.sparse as sp, scipy.sparse.linalg as sla
from shapely import STRtree
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from common import *
T0 = time.time(); say = lambda *a: print('%4.0fs' % (time.time() - T0), *a, flush=True)
from s1_read import osm, dem, H_at
import s2_streets as S, skywalk, rails
RAILS = [t[0] for t in rails.tracks()]
WAYUP = 118.      # metres a ramp needs to be clear of a street under it
STEP = 12.; CLEAR = 6.6; CAP = .07; OUTB = os.path.join(OUTA, 'bridges')
MOTOR = (0, 13)
OWN = []      # x, z, radius: places whose model in features/landmarks brings its own decks (the cathedral's plaza): no foot bridge of the map there
def line(e): return LineString(e['p'])
def samples(e, step=0):      # short ones finer: where the wall of the ramp ends and the street below begins
    n = max(1, int(np.ceil(e['len'] / (step or STEP / 2 if e['len'] < 150 else STEP)))); l = line(e); return np.array([l.interpolate(k / n, normalized=True).coords[0] for k in range(n + 1)])

LIFT = {}; FROM = {}      # pieces of street that became the foot of a ramp: from which end, and how many metres of them may rise
def deck_edges(P, E):
    """Indices of what is really a deck: bridges, plus pieces the map forgot to call one."""
    D = {i for i, e in enumerate(E) if e['bridge'] and not e['tunnel']}; extra = set(); at = collections.defaultdict(set)
    for i, e in enumerate(E): at[e['a']].add(i); at[e['b']].add(i)
    for i, e in enumerate(E):
        if i in D or e['tunnel']: continue
        if e['len'] < (45 if e['c'] in MOTOR else 12) and at[e['a']] & D and at[e['b']] & D: extra.add(i)
    ST = [(e['p'], {e['a'], e['b']}, max(e['wl'], e['wr']), 0) for i, e in enumerate(E) if i not in D and i not in extra and not e['tunnel'] and not e['bridge'] and e['wheels']] + [(np.array(g.coords), set(), 3., 26) for g in RAILS]; SL = [LineString(s[0]) for s in ST]; st = STRtree(SL)
    def first(i, n):
        """How far from its end n this deck meets the first street or track it has to pass over (a track, with its bed and wires, as if it lay nearer)."""
        l = line(E[i]); best = 1e9
        for j in st.query(l, 'intersects'):
            _, nodes, w, more = ST[j]; x = l.intersection(SL[j])
            for p in getattr(x, 'geoms', [x]):
                if p.geom_type != 'Point': continue
                if nodes & {E[i]['a'], E[i]['b']} and min(p.distance(Point(c)) for c in (l.coords[0], l.coords[-1])) < 14: continue
                s = l.project(p); best = min(best, (s if E[i]['a'] == n else l.length - s) - w - more)
        return best
    own = sorted(D); ft = STRtree([line(E[i]) for i in own]); FROM.clear(); lift = {}; rt0 = STRtree(RAILS)
    # The map calls only the spans a bridge: the walled way up before them is a street to it. Where something passes under close to the end, the ramp begins further out; if a junction stands in the way at once, its streets all rise to it
    for i in own:
        if E[i].get('twin'): continue
        for n0 in (E[i]['a'], E[i]['b']):
            far0 = first(i, n0)
            if far0 >= WAYUP: continue
            todo = [(i, n0, far0)]; seen = {i}
            while todo:
                k, n, far = todo.pop(); go = [q for q in at[n] if q not in seen and q not in D and not E[q]['tunnel'] and 'Underpass' not in E[q]['name']]
                if far >= WAYUP or any(q in D and q not in seen for q in at[n]) or len(at[n]) > 2 and far > 48: continue
                room = (WAYUP if len(at[n]) == 2 else 80) + 30 - far
                for q in go:
                    e = E[q]; l = line(e); l = l if e['a'] == n else l.reverse(); part = LineString([l.interpolate(v) for v in np.linspace(0, min(l.length, room), 12)])
                    m = e['b'] if e['a'] == n else e['a']
                    if far0 < 22 and e['len'] < 40 and not any(r != q and r not in D and 'Underpass' not in E[r]['name'] for r in at[m]): continue
                    tr = [l.project(x.centroid) for j in rt0.query(l, 'crosses') for x in [l.intersection(RAILS[j])]] + [l.project(l.intersection(ft.geometries[j]).centroid) for j in ft.query(l, 'crosses')]      # not into a railway or a deck that runs over it
                    if tr and min(tr) - 14 < room: q_room = min(tr) - 14
                    else: q_room = room
                    if q_room < 12: continue
                    seen.add(q); extra.add(q); lift[q] = max(lift.get(q, 0), E[i]['layer'])
                    q_room = max(q_room, min([110.] + [v - 14 for v in tr])); FROM[q] = (n, max(q_room, FROM[q][1] if q in FROM else 0))
                    if q_room > e['len']: todo.append((q, e['b'] if e['a'] == n else e['a'], far + e['len']))
    for q, v in lift.items(): LIFT[q] = v
    return sorted(D | extra), extra

def solve(edges, G, fixed, low, given, cap, bend=18., land=None, ties=()):
    """Heights along a net of edges: a stiff string pulled tight over what it has to clear. edges: dicts a, b, p, len, X (samples). Returns one array per edge."""
    ix = {}; idx = []; X = []; L = []; M = []; nn = 0; land = land or [np.full(len(l), -99.) for l in low]
    def new(p, lo, la):
        nonlocal nn; X.append(p); L.append(lo); M.append(la); nn += 1; return nn - 1
    for k, e in enumerate(edges):
        for n, q in ((e['a'], 0), (e['b'], -1)):
            if n not in ix: ix[n] = new(e['X'][q], low[k][q], land[k][q])
            else: L[ix[n]] = max(L[ix[n]], low[k][q]); M[ix[n]] = max(M[ix[n]], land[k][q])
        idx.append([ix[e['a']], *[new(e['X'][q], low[k][q], land[k][q]) for q in range(1, len(e['X']) - 1)], ix[e['b']]])
    L = np.array(L); fix = {ix[n]: y for n, y in fixed.items() if n in ix}
    for k, g in given.items():
        
            for q, y in zip(idx[k], g): y == y and fix.setdefault(q, y)
    nb = collections.defaultdict(list); h = {}
    for k, e in enumerate(edges):
        d = e['len'] / (len(idx[k]) - 1); h[k] = max(d, .5)
        for a, b in zip(idx[k][:-1], idx[k][1:]): nb[a].append((b, d, k)); nb[b].append((a, d, k))
    # nothing may be asked to climb faster than cap away from where it is tied to the ground
    def cone(share):
        best = {q: y for q, y in fix.items()}; heap = [(y, q) for q, y in fix.items()]; heapq.heapify(heap); done = set()
        while heap:
            y, q = heapq.heappop(heap)
            if q in done: continue
            done.add(q)
            for b, d, k in nb[q]:
                v = y + cap(edges[k]) * share * d
                if b not in fix and v < best.get(b, 1e9): best[b] = v; heapq.heappush(heap, (v, b))
        return np.array([best.get(q, 1e9) for q in range(nn)])
    L = np.maximum(np.minimum(L, cone(1.)), np.minimum(M, cone(.5)))
    r, c, v = [], [], []
    def term(ids, w, s):
        for i, a in zip(ids, w):
            for j, b in zip(ids, w): r.append(i); c.append(j); v.append(a * b * s)
    for k in range(len(edges)):
        for a, b in zip(idx[k][:-1], idx[k][1:]): term((a, b), (1, -1), 1 / h[k])
    X = np.array(X)
    for q in range(nn):      # bending, along whatever runs on straight through the point
        l = nb[q]
        for i in range(len(l)):
            for j in range(i):
                (a, da, _), (b, db, _) = l[i], l[j]; u, w = X[a] - X[q], X[b] - X[q]; nu, nw = np.hypot(*u), np.hypot(*w)
                if nu < .3 or nw < .3 or u @ w > -.8 * nu * nw or min(da, db) < 2: continue
                term((a, q, b), (1 / da, -1 / da - 1 / db, 1 / db), bend ** 2 * 2 / (da + db))
    for k, q, j, s, w in ties:      # strips that share a piece of road lie at one height there
        t = s * (len(idx[j]) - 1); m = min(int(t), len(idx[j]) - 2); term((idx[k][q], idx[j][m], idx[j][m + 1]), (1, t - m - 1, m - t), 6 * w)
    A = sp.csr_matrix((v, (r, c)), (nn, nn)) + sp.identity(nn) * 1e-7; y = np.maximum(L, 0); isfix = np.zeros(nn, bool)
    for q, z in fix.items(): isfix[q] = True; y[q] = z
    act = np.zeros(nn, bool); seen = set()
    for it in range(60):      # which points rest on their lower limit
        known = isfix | act; y2 = np.where(isfix, y, L); un = np.flatnonzero(~known); kn = np.flatnonzero(known)
        if len(un): y2[un] = sla.spsolve(A[un][:, un].tocsc(), -A[un][:, kn] @ y2[kn] + 1e-7 * L[un])
        lam = A @ y2; new_ = ~isfix & ((act & (lam > 0)) | (~act & (y2 < L - 1e-4))); y = y2
        if (new_ == act).all() or (key := new_.tobytes()) in seen: break
        seen.add(key); act = new_
    y = np.where(isfix, y, np.maximum(y, L)); return [y[np.array(i)] for i in idx]

def clearances(edges, H, roads, rtree, rh, cap, others=(), rounds=1, start=4.6, deckt=1.6):
    """Lower limit for every sample: land, streets below, decks below (given as polygons with a height)."""
    low = []; land = []
    for e in edges:
        x = e['X']; g = H_at(H, x[:, 0], x[:, 1]); d = np.hypot(*(np.roll(x, -1, 0) - x).T); nrm = np.stack([np.gradient(x[:, 1]), -np.gradient(x[:, 0])], 1); nrm /= np.hypot(*nrm.T)[:, None] + 1e-9
        for w in (e['wl'], -e['wr']): q = x + nrm * w; g = np.maximum(g, H_at(H, q[:, 0], q[:, 1]))
        land.append(np.maximum(g, SEA) + start); l = np.maximum(g, SEA) + .05; pts = shapely.points(x); a, b = rtree.query(pts, 'dwithin', 7.)
        for i, j in zip(a, b): l[i] = max(l[i], rh[j] + CLEAR + deckt - 1.6)
        low.append(l)
    return low, land

def double(E):
    """Decks that the map lists a second time among the structures and that lie on or in the ones of the roads: hidden for good (as s2_streets.twins() hides the short ones), in the stage and in graph.bin."""
    D = [i for i, e in enumerate(E) if e['bridge'] and not e['tunnel'] and not e.get('twin')]; t = STRtree([line(E[i]) for i in D]); hid = []
    for i, e in enumerate(E):
        if not e.get('twin') or e['tunnel']: continue
        l = line(e); s = np.arange(4, l.length, 8.); on = [any(t.geometries[j].distance(l.interpolate(v)) < max(E[D[j]]['wl'], E[D[j]]['wr']) + e['wl'] * .6 for j in t.query(l.interpolate(v), 'dwithin', 14)) for v in s]
        if np.mean(on) > .5: hid.append(i); print('listed twice, hidden', i, e['name'], round(l.length), 'm', round(float(np.mean(on)), 2))
    if hid:
        f = os.path.join(STAGE, 'graph.pkl'); g = pickle.load(open(f, 'rb'))
        for i in hid: E[i]['tunnel'] = True; g[1][i]['tunnel'] = True
        with open(f + '.part', 'wb') as o: pickle.dump(g, o, protocol=5)
        os.replace(f + '.part', f); w = os.path.join(OUT, 'graph.bin')
        if os.path.exists(w):
            m, a = unpack(w); a = dict(a); a['e_flag'] = a['e_flag'].copy(); a['e_flag'][hid] |= 4; pack(w, m, a)
TOWER = .23      # where the two portals of a cable-stayed bridge stand, as a share of its length
def stayed(E):
    """[(name, decks)]: the bridges that the map calls cable-stayed."""
    import pyarrow.parquet as pq; out = []
    for x in pq.read_table(os.path.join(RAWA, 'blr', 'infra.pq')).to_pylist():
        if x['subtype'] != 'bridge' or 'cable-stayed' not in str(x['source_tags']): continue
        g = rails.flat(x['geometry'])
        if g.geom_type != 'Polygon': continue
        ids = [i for i, e in enumerate(E) if e['bridge'] and not e['tunnel'] and e['wheels'] and e['len'] > 60 and line(e).intersection(g.buffer(3)).length > .7 * e['len']]
        if ids: out.append(((x['names'] or {}).get('primary') or 'Cable-stayed bridge', ids))
    return out
def before_digging(H):
    """The land without its underpasses (dig.py): a deck that knew of the hollow under it would sag into it."""
    from s1_read import level, heights; return level(stage('dem_raw', heights))
def decks():
    P, E, _ = S.graph(); double(E); H = dem(); H_, H = H, before_digging(H); G = H_at(H_, P[:, 0], P[:, 1]); ids, extra = deck_edges(P, E); dset = set(ids); on = collections.defaultdict(set)
    for i, e in enumerate(E):
        for n in (e['a'], e['b']): on[n].add(i in dset)
    edges = [dict(E[i], X=samples(E[i]), id=i) for i in ids]; fixed = {n: float(G[n]) for n in {m for e in edges for m in (e['a'], e['b'])} if False in on[n]}
    deg = collections.Counter(n for e in E if not e['tunnel'] for n in (e['a'], e['b'])); x0, z0, x1, z1 = S.I0 * T, S.J0 * T, (S.I1 + 1) * T, (S.J1 + 1) * T
    for e in edges:      # one listed among the structures goes on from the road's own deck where both end at one place; any other loose end inside the area comes down
        for c in 'ab':
            n = e[c]
            if deg[n] > 1: continue
            if e.get('twin'):
                m = min((q for f in edges if f is not e for q in (f['a'], f['b'])), key=lambda q: np.hypot(*(P[q] - P[n])), default=n)
                if m != n and np.hypot(*(P[m] - P[n])) < 4: e[c] = m; print('goes on from', n, 'to', m)
            elif x0 + 60 < P[n][0] < x1 - 60 and z0 + 60 < P[n][1] < z1 - 60: fixed[n] = float(G[n])
    # a deck that is in the picture only (s2_streets.twins): it comes down where the map lets it end in the open north of Bommanahalli
    for e in edges:
        if e.get('twin') and 'Electronic' in e['name']: n = min((e['a'], e['b']), key=lambda n: P[n][1]); fixed[n] = float(G[n])
    given = {}
    ground = [e for i, e in enumerate(E) if i not in dset and not e['tunnel'] and not e['bridge']]; R, rh = [], []
    for e in ground:
        x = samples(e); h = H_at(H, x[:, 0], x[:, 1])
        for a, b, c in zip(x[:-1], x[1:], (h[1:] + h[:-1]) / 2): R.append(LineString([a, b])); rh.append(max(c, SEA))
    for g in [(t['p'], t['y']) for t in rails.profile(E, H)[0] if not t['m']]:      # and the railway, with its wires: 6.2 m of air over the rails
        x, h = g
        R += [LineString([a, b]) for a, b in zip(x[:-1], x[1:])]; rh += list(np.maximum(h[1:], h[:-1]) + .7)
    tree = STRtree(R); rt_ = STRtree(RAILS); [e.update(track=True) for e in edges if len(RAILS) and len(rt_.query(line(e), 'intersects'))]; cap = lambda e: e.get('cap') or (.12 if e.get('track') else CAP if e['c'] in MOTOR else .065); base, land = clearances(edges, H, R, tree, rh, cap); dug = clearances(edges, H_, R, tree, rh, cap)[1]
    for k, e in enumerate(edges):      # a long street that became a ramp lies on the ground again further out
        if e['id'] in FROM: n, far = FROM[e['id']]; s = np.linspace(0, e['len'], len(e['X'])); s = s if e['a'] == n else e['len'] - s; given[k] = np.where(s > far, dug[k] - 4.55, np.nan); given[k][[0, -1]] = np.nan
    ft_ = STRtree([line(e) for e in ground])
    for k, e in enumerate(edges):      # a street that passes a step before the foot of the ramp, with no room to climb over it: both lie level there, as at a junction
        l = line(e)
        for n, q0 in ((e['a'], 0.), (e['b'], l.length)):
            if n not in fixed or e['id'] in FROM: continue
            far = max([abs(l.project(l.intersection(ft_.geometries[j]).centroid) - q0) + max(ground[j]['wl'], ground[j]['wr']) for j in ft_.query(l, 'crosses') if not {ground[j]['a'], ground[j]['b']} & {e['a'], e['b']} and abs(l.project(l.intersection(ft_.geometries[j]).centroid) - q0) < 22] + [0])
            if far: s = np.abs(np.linspace(0, l.length, len(e['X'])) - q0); g = given.get(k, np.full(len(s), np.nan)); given[k] = np.where(s <= far + 1, land[k] - 4.55, g); print('level with the street at its foot', e['id'], e['name'], round(far))
    under = [[] for _ in edges]      # streets and rails that really cross below: where along the deck, and how high it has to be there
    for k, e in enumerate(edges):
        l = line(e)
        for j in tree.query(l, 'crosses'):
            p = l.intersection(R[j]).centroid; s = l.project(p)
            if min(np.hypot(*(np.array(p.coords[0]) - e['X'][q])) for q in (0, -1)) > 9: under[k].append((s / l.length, rh[j] + CLEAR))
    # the ramp's own street is not something to clear: near a tie, only the land counts (the cone in solve() does that)
    at = collections.defaultdict(list); near_ = set()      # near_: decks that meet, or whose neighbours meet
    for k, e in enumerate(edges): at[e['a']].append(k); at[e['b']].append(k)
    nx = [{j for n in (e['a'], e['b']) for j in at[n]} for e in edges]
    for k in range(len(edges)):
        for j in nx[k]: near_.update((k, i) for i in nx[j] | {j})
    lay = np.array([LIFT.get(e['id'], e['layer']) for e in edges]); poly = [line(e).buffer(max(e['wl'], e['wr']) * .8, cap_style='flat') for e in edges]; pt = STRtree(poly); over = [[] for _ in edges]
    for k, e in enumerate(edges):
        a, b = pt.query(shapely.points(e['X']), 'dwithin', max(e['wl'], e['wr']) * .8)
        for q, j in zip(a, b):
            f = edges[j]
            if lay[j] >= lay[k] or {e['a'], e['b']} & {f['a'], f['b']} or (k, j) in near_ and not line(e).crosses(line(f)): continue
            over[k].append((q, j, line(f).project(Point(e['X'][q]), normalized=True)))
    crossed = [{(q, j) for q, j, _ in o} for o in over]
    kin = set(near_)
    for k, e in enumerate(edges):      # and those that run side by side so close that one's lanes reach into the other's
        for j in pt.query(poly[k], 'intersects'):
            f = edges[j]
            if j == k or (k, j) in kin or lay[j] != lay[k] or line(e).crosses(line(f)): continue
            if poly[k].intersection(poly[j]).area > 60: kin.update({(k, j), (j, k)})
    if os.environ.get('DBG'):
        for k, e in enumerate(edges):
            if str(e['id']) in os.environ['DBG'].split(','): print(e['id'], 'lay', lay[k], 'over', sorted({(edges[j]['id'], int(lay[j])) for _, j, _ in over[k]}), 'under', [(round(s * e['len']), round(float(h), 1)) for s, h in under[k]], 'base', base[k].round(1).tolist()[::3])
    say('ready to solve'); y = None; ties = []; wide = STRtree([line(e) for e in edges])
    for r in range(7):
        low = [b.copy() for b in base]
        if y is not None:
            for k, o in enumerate(over):
                for q, j, s in o: low[k][q] = max(low[k][q], np.interp(s * (len(y[j]) - 1), np.arange(len(y[j])), y[j]) + CLEAR)
            for k, e in enumerate(edges):      # no room for that at an easy grade: steeper there, up to 1 in 9
                Y = lambda s: np.interp(s * (len(y[k]) - 1), np.arange(len(y[k])), y[k]); short = max([h - Y(s) for s, h in under[k]] + [low[k][q] - y[k][q] for q, j, s in over[k] if (k, j) not in kin] + [0])
                if short > .25:
                    for j in {k} | nx[k]: edges[j]['cap'] = min(.115, max(cap(edges[j]), cap(e) * 1.18)) if cap(edges[j]) < .115 else cap(edges[j])
        y = solve(edges, G, fixed, low, given, cap, land=land, ties=ties); say('round', r); ties = []
        for k, e in enumerate(edges):      # merging ramps: where two strips overlap at nearly one height, tie them together
            a, b = wide.query(shapely.points(e['X']), 'dwithin', 20.)
            for q, j in zip(a, b):
                if r < 1 or j == k or (k, j) not in kin or (q, j) in crossed[k]: continue
                f = edges[j]
                if (tw := e if e.get('twin') else f if f.get('twin') else None) and min(np.hypot(*(e['X'][q] - tw['X'][z])) for z in (0, -1)) > 40: continue      # a ramp that leaves it goes its own way
                l = line(f); p = Point(e['X'][q]); s = l.project(p, normalized=True); d = l.distance(p); w = (max(e['wl'], e['wr']) + max(f['wl'], f['wr']) - d) / 2
                if s <= 0 or s >= 1 or w < .1 or abs(np.interp(s * (len(y[j]) - 1), np.arange(len(y[j])), y[j]) - y[k][q]) > 3.4: continue
                a2, b2 = l.interpolate(max(0, s - .01), normalized=True), l.interpolate(min(1, s + .01), normalized=True); u, v = np.array([b2.x - a2.x, b2.y - a2.y]), e['X'][min(q + 1, len(e['X']) - 1)] - e['X'][max(q - 1, 0)]
                if abs(u @ v) > .92 * np.hypot(*u) * np.hypot(*v): ties.append((k, q, j, s, min(w, 1.) * (1 if (k, j) in near_ else .04 if e['id'] in FROM or f['id'] in FROM else .3)))
    return P, E, H_, G, edges, y, extra, fixed, over

def columns(edges, y, H, over, buildings):
    """A column every 30 m or so, not in a street, on a deck below or in a house if there is a way round it."""
    _, E, _ = S.graph(); deck = {e['id'] for e in edges}; rp = []
    for i, f in enumerate(E):      # the streets in short pieces
        if i in deck or f['tunnel']: continue
        c = f['p'] if len(f['p']) > 2 or f['len'] < 60 else samples(f)
        for a, b in zip(c[:-1], c[1:]): rp.append(LineString([a, b]).buffer(max(f['wl'], f['wr']) + .2, quad_segs=1))
    rt = STRtree(rp); low = [line(e).buffer(max(e['wl'], e['wr']) + .4, cap_style='flat') for e in edges]; lt = STRtree(low); bt = STRtree(buildings); out = []
    def cost(p, r, yy, k):
        c = Point(p).buffer(r + .35, quad_segs=2); v = 0.
        for i in rt.query(c, 'intersects'): v += rp[i].intersection(c).area / c.area * 3
        for i in lt.query(c, 'intersects'):
            if i != k:
                s = line(edges[i]).project(Point(p), normalized=True); h = np.interp(s * (len(y[i]) - 1), np.arange(len(y[i])), y[i])
                if h < yy - 3: v += 5
        for i in bt.query(c, 'intersects'): v += 1.5
        return v
    hung = {i for _, ids in stayed(E) for i in ids}
    for k, e in enumerate(edges):
        if e['id'] in hung: continue      # its portals and stays carry it (x_places3d.py)
        l = line(e); n = len(y[k]) - 1; w = e['wl'] + e['wr']; Y = lambda s: np.interp(s / e['len'] * n, np.arange(n + 1), y[k]); s0 = 0.
        gap = 32 if w > 8 else 26; s = min(gap * .5, e['len'] / 2) if e['len'] > 22 else 1e9
        while s < e['len'] - 5:
            best = None
            for ds in (0, 3, -3, 6, -6, 9, -9, 12, -12):
                q = s + ds
                if q < 3 or q > e['len'] - 3: continue
                a, b = l.interpolate(max(q - 1, 0)), l.interpolate(min(q + 1, e['len'])); t = np.array([b.x - a.x, b.y - a.y]); t /= np.hypot(*t); r = np.array([-t[1], t[0]]); m = np.array(l.interpolate(q).coords[0]) + r * (e['wr'] - e['wl']) / 2; yy = Y(q); g = H_at(H, [m[0]], [m[1]])[0]
                if yy - g < 3.2: continue
                R = 1.05 if w > 13 else .85; sets = ([(0.,)] if w <= 13 else [(-w * .27, w * .27)]) + [(-w * .4, w * .4), (0.,), (-w * .25,), (w * .25,), (-w / 2 - 1.6, w / 2 + 1.6), (-w / 2 - 4, w / 2 + 4), (-w / 2 - 1.6, w * .2), (-w * .2, w / 2 + 1.6), (-w / 2 - 7, w / 2 + 7)]
                for z, o in enumerate(sets):
                    c = sum(cost(m + r * v, R, yy, k) for v in o) + abs(ds) * .012 + z * .06
                    if best is None or c < best[0] - 1e-6: best = (c, q, o, R)
                if best and best[0] < .03: break
            if best:
                c, q, o, R = best; p0 = l.interpolate(q)
                if c < .3 or q - s0 > 110 and c < 1.6:      # rather a long span than a column in somebody's lane
                    a, b = l.interpolate(max(q - 1, 0)), l.interpolate(min(q + 1, e['len'])); t = np.array([b.x - a.x, b.y - a.y]); t /= np.hypot(*t); r = np.array([-t[1], t[0]]); mid = (e['wr'] - e['wl']) / 2
                    for v in o: p = np.array(p0.coords[0]) + r * (v + mid); out.append((k, q, v + mid, float(H_at(H, [p[0]], [p[1]])[0]), R, c, len(o)))
                    s0 = q
                s = q + gap
            else: s += gap
    return out

def feet(H, dk, y, bl):
    """Foot bridges: the ways of the map with their own small net."""
    _, W, _ = osm(); K = ('footway', 'path', 'cycleway', 'steps', 'pedestrian'); F = []; use = collections.Counter(); ground = set(); steps = collections.defaultdict(list)
    for id, ids, p, t in W:
        h = t.get('highway'); br = t.get('bridge', 'no') not in ('no', '')
        if h in K and br and t.get('bridge') != 'boardwalk' and t.get('footway') != 'crossing' and t.get('indoor') != 'yes': F.append((ids, p, t, h))
        elif h == 'steps' and t.get('tunnel', 'no') == 'no': steps[ids[0]].append((ids, p, t, h)); steps[ids[-1]].append((ids, p, t, h))
        elif h: ground.update(ids)
    # Overture has a foot bridge twice: among the roads and among the structures
    T_ = STRtree([LineString(f[1]) for f in F]); L_ = [LineString(f[1]) for f in F]; drop = set()
    for i in range(len(F)):
        for j in T_.query(L_[i].interpolate(.5, normalized=True), 'dwithin', 1.5):
            if j != i and i not in drop and j not in drop and L_[j].length >= L_[i].length * .5: drop.add(int(i) if isinstance(F[i][0][0][0], int) and F[i][0][0][0] >= 10 ** 9 else int(j)); break
    F = [f for i, f in enumerate(F) if i not in drop]
    out = []; seen = set(); side = 0; up = {}; dl = [line(e) for e in dk]; dt = STRtree(dl)
    def pavement(p):
        """Does this path run on the pavement of a street's deck? Then the deck draws it already."""
        l = LineString(p); n = max(4, int(l.length / 6)); q = np.array([l.interpolate((k + .5) / n, normalized=True).coords[0] for k in range(n)]); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; on = np.zeros(n, bool)
        for i, j in zip(*dt.query(shapely.points(q), 'dwithin', 22)):
            e = dk[j]
            if e['c'] in MOTOR: continue
            s = dl[j].project(Point(q[i])); a, b = (np.array(dl[j].interpolate(v).coords[0]) for v in (max(0, s - 2), s + 2)); u = (b - a) / (np.hypot(*(b - a)) + 1e-9)
            if 0 < s < e['len'] and abs(u @ d[i]) > .94 and dl[j].distance(Point(q[i])) < max(e['wl'], e['wr']) + 4.5: on[i] = True
        return on.mean() > .6
    for ids, p, t, h in F:
        if any(np.hypot(p[:, 0] - x, p[:, 1] - z).max() < r for x, z, r in OWN): continue
        if h != 'steps' and pavement(p):
            side += 1
            for n, q in zip(ids, p):          # what joins this path joins the deck
                j = min(dt.query(Point(q), 'dwithin', 22), key=lambda j: dl[j].distance(Point(q)) - dk[j]['wl'] + (99 if dk[j]['c'] in MOTOR else 0), default=None)
                if j is not None and dl[j].distance(Point(q)) < max(dk[j]['wl'], dk[j]['wr']) + 6: up[n] = float(np.interp(dl[j].project(Point(q)) / dk[j]['len'], np.linspace(0, 1, len(y[j])), y[j])) + .14
            continue
        if not (S.I0 * T < p[:, 0].min() and p[:, 0].max() < S.I1 * T and S.J0 * T < p[:, 1].min() and p[:, 1].max() < S.J1 * T): continue
        L = LineString(p).length
        if L < 5 or t.get('area') == 'yes' or L > 400: continue
        w = S.num(t.get('width'), {'cycleway': 3.4, 'pedestrian': 4.}.get(h, 2.6)); out.append(dict(a=ids[0], b=ids[-1], p=p, len=L, wl=w / 2, wr=w / 2, steps=h == 'steps', layer=1, c=99, name=t.get('name', ''), wood=t.get('covered') == 'yes' or LineString(p).length > 24))
        for n in (ids[0], ids[-1]):
            if n not in ground and id_free(n, F, ids):
                for s in steps.get(n, []):
                    if (key := (s[0][0], s[0][-1])) in seen: continue
                    seen.add(key); l2 = LineString(s[1]).length
                    if l2 > 3: out.append(dict(a=s[0][0], b=s[0][-1], p=s[1], len=l2, wl=1.2, wr=1.2, steps=True, layer=1, c=99, name='', wood=False, added=True))
    P, E, _ = S.graph(); print('paths that are pavements of a deck', side); return skywalk.build(out, E, {e['id'] for e in dk}, dk, y, H, bl)
def id_free(n, F, ids): return True

def write():
    P, E, H, G, edges, y, extra, fixed, over = decks(); say('decks'); report(edges, y, H)
    from s4_buildings import buildings; bl = [b['g'] for b in buildings() if not b['gone'] and b['mn'] < 3 and 'Tower' not in (b['name'] or '')] + [g.buffer(2.7) for g in RAILS]; C = columns(edges, y, H, over, bl); say('columns'); F, fy = feet(H, edges, y, bl); print('columns', len(C), 'in the way', sum(c[5] > 1 for c in C), 'foot bridges', len(F), round(sum(e['len'] for e in F)), 'm')
    gl, gr = [], []
    for e in edges:
        x = e['X']; t = np.gradient(x, axis=0); t /= np.hypot(*t.T)[:, None]; r = np.stack([-t[:, 1], t[:, 0]], 1)
        for w, o in ((-e['wl'] - .5, gl), (e['wr'] + .5, gr)): q = x + r * w; o.append(np.maximum(H_at(H, q[:, 0], q[:, 1]), -3))
    cm = lambda v: np.round(np.concatenate(v) * 100).astype(np.int16); fg = [np.maximum(H_at(H, e['X'][:, 0], e['X'][:, 1]), -3) for e in F]
    n = pack(os.path.join(OUTB, 'bridges.bin'), dict(edges=len(E), step=STEP), dict(e_id=np.array([e['id'] for e in edges], np.uint16), e_n=np.array([len(v) for v in y], np.uint16), y=cm(y), gl=cm(gl), gr=cm(gr), layer=np.array([max(0, e['layer']) for e in edges], np.uint8), len=np.round([e['len'] for e in edges]).astype(np.uint16),
        c_e=np.array([c[0] for c in C], np.uint16), c_s=np.round([c[1] * 10 for c in C]).astype(np.uint16), c_o=np.round([c[2] * 10 for c in C]).astype(np.int16), c_g=np.round([c[3] * 100 for c in C]).astype(np.int16), c_r=np.round([c[4] * 100 for c in C]).astype(np.uint8), c_n=np.array([c[6] for c in C], np.uint8),
        f_n=np.array([len(e['X']) for e in F], np.uint16), f_p=np.round(np.concatenate([e['X'] for e in F]) * 10).astype(np.int32).ravel(), f_y=cm(fy), f_g=cm(fg), f_w=np.round([e['wl'] * 20 for e in F]).astype(np.uint8), f_k=np.array([e['steps'] | e['wood'] << 1 for e in F], np.uint8))); print('bridges.bin', n, 'bytes')
def report(edges, y, H):
    bad = 0
    for e, v in zip(edges, y):
        d = e['len'] / (len(v) - 1); g = np.abs(np.diff(v)) / d; c = v - H_at(H, e['X'][:, 0], e['X'][:, 1])
        if g.max() > .09 or c.min() < -.6: bad += 1; print('  %5d %-24s %-13s len %4d  worst grade %3.0f%%  lowest over the land %.1f  at %s' % (e['id'], e['name'][:24] or '-', S.CLS[e['c']], e['len'], g.max() * 100, c.min(), np.round(e['p'][0]).tolist()))
    print(len(edges), 'decks,', bad, 'odd')
def audit():
    P, E, _ = S.graph(); H = dem(); D = S.decks(); br = [(i, e) for i, e in enumerate(E) if e['bridge'] and not e['tunnel']]; L = []
    for (i, e), (a, b, ya, yb) in zip(br, D): L.append((abs(yb - ya) / max(e['len'], .1), i, e['name'] or '-', S.CLS[e['c']], round(e['len']), round(ya, 1), round(yb, 1), np.round(e['p'][0]).tolist()))
    for l in sorted(L, reverse=True):
        if l[0] > .09: print('%4.0f%%' % (l[0] * 100), *l[1:])
if __name__ == '__main__': audit() if 'audit' in sys.argv else write()
