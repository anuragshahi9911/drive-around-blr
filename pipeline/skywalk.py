"""Foot bridges as they stand over Bangalore's roads: a level deck with ROOM metres free under it and stairs down to the pavement at every loose end. The open map draws most of them as one line with no stairs, so that a line tied to the
ground at both ends lay at the height of a head. Bridges that cross no road (over a drain, along a road) lie low and flat. Called by x_bridges.py."""
import collections, numpy as np, shapely, rails
from shapely import STRtree
from shapely.geometry import LineString, Point
from s1_read import H_at
ROOM, THICK, RISE = 5.75, .55, .56      # free height over the road; the deck's own depth; climb of a stair
def build(out, E, dset, dk, y, H, buildings):
    G = lambda p: float(H_at(H, [p[0]], [p[1]])[0]); road = [e for i, e in enumerate(E) if i not in dset and not e['tunnel'] and not e['bridge'] and e['c'] not in (9, 10, 11, 12)]; road += [dict(p=np.array(t[0].coords), wl=2.4, wr=2.4, rail=1.9) for t in rails.tracks()]; rl = [LineString(e['p']) for e in road]; rt = STRtree(rl); dl = [LineString(e['p']) for e in dk]; dt = STRtree(dl); bt = STRtree(buildings); wide = [max(e['wl'], e['wr']) for e in road]
    # the same bridge twice, side by side: the longer one stays
    L = [LineString(e['p']) for e in out]; drop = set()
    for i in range(len(out)):
        for j in range(len(out)):
            if i == j or i in drop or j in drop or out[i]['steps'] != out[j]['steps'] or L[j].length < L[i].length: continue
            if all(L[j].distance(L[i].interpolate(f, normalized=True)) < 2.6 for f in (.1, .5, .9)): drop.add(i)
    out = [e for i, e in enumerate(out) if i not in drop]; L = [LineString(e['p']) for e in out]
    # what hangs together: ends within a metre and a half
    root = list(range(len(out)))
    def find(i):
        while root[i] != i: i = root[i]
        return i
    ends = [(np.array(e['p'][0]), np.array(e['p'][-1])) for e in out]
    for i in range(len(out)):
        for j in range(i):
            if min(np.hypot(*(a - b)) for a in ends[i] for b in ends[j]) < 1.5: root[find(i)] = find(j)
    group = collections.defaultdict(list); [group[find(i)].append(i) for i in range(len(out))]; F, Y = [], []; stat = collections.Counter(dropped=len(drop))
    def onroad(p, m=0.): return any(rl[j].distance(Point(*p)) < wide[j] + m for j in rt.query(Point(*p), 'dwithin', 14 + m))
    def deck_at(p, m=0.):
        """Heights of road decks over or under a place."""
        r = []
        for j in dt.query(Point(*p), 'dwithin', 14 + m):
            if dl[j].distance(Point(*p)) < max(dk[j]['wl'], dk[j]['wr']) + m: r.append(float(np.interp(dl[j].project(Point(*p), normalized=True) * (len(y[j]) - 1), np.arange(len(y[j])), y[j])))
        return r
    def put(e, p, h, steps):
        p = np.asarray(p, float); l = LineString(p).length
        if l < .8: return
        n = max(2 if steps else 3, int(np.ceil(l / 4)) + 1) if not steps else 2; q = LineString(p); s = np.linspace(0, l, n); s = np.unique(np.r_[s, [q.project(Point(*v)) for v in p[1:-1]]]) if len(p) > 2 else s; X = np.array([q.interpolate(v).coords[0] for v in s]); h = np.interp(s, [0, l], h) if len(h) == 2 else h
        F.append({**e, 'p': p, 'X': X, 'len': l, 'steps': steps, 'wood': not steps and l > 9}); Y.append(np.asarray(h, float))
    taken = []
    def stairs(e, p, u, top):
        """From the end p of the deck (which runs along u) down to the pavement: straight on, along the road, or in two flights; the way that hits least."""
        best = None; w = 1.05
        for ext in (0, 1.5, 3, 5, 7.5, 10, 13, 17, 21, 26, 32):
            a = p + u * ext
            if onroad(a, .9) and ext < 32: continue
            for t in [np.array([np.cos(v) * u[0] - np.sin(v) * u[1], np.sin(v) * u[0] + np.cos(v) * u[1]]) for v in np.radians([90, -90, 0, 60, -60, 30, -30, 120, -120, 105, -105, 75, -75])]:
                for turn in (0, 1, -1):
                    a0 = a + t * (w if abs(t @ u) < .5 else 0); full = (top - G(a0)) / RISE; side = np.array([-t[1], t[0]]) * turn * 2.5
                    if turn == 0: b = a0 + t * full; legs = [(a0, b)]
                    else: m = a0 + t * full / 2; b = m + side - t * full / 2; legs = [(a0, m), (m + side, b)]
                    full = (top - G(b)) / RISE; body = [LineString(l).buffer(w, cap_style='flat') for l in legs if np.hypot(*(l[0] - l[1])) > .3]; c = ext * .12 + abs(turn) * .8 + (0 if abs(t @ u) < .1 else .5)
                    for q in body:
                        for j in rt.query(q, 'dwithin', 14): c += q.intersection(rl[j].buffer(wide[j] + .55)).area * 8
                        for j in bt.query(q): c += q.intersection(buildings[j]).area * .8
                        for j in dt.query(q, 'dwithin', 12): c += q.intersection(dl[j].buffer(max(dk[j]['wl'], dk[j]['wr']) + .5, cap_style='flat')).area * 1.2
                        for o in taken: c += q.intersection(o).area * 1.
                    if best is None or c < best[0]: best = (c, a, a0, t, turn, side, legs, body, b)
        if best is None: return
        c, a, a0, t, turn, side, legs, body, b = best; taken.extend(body)
        def low(l, h0, h1):      # does this flight come down into the lanes?
            u_ = (l[1] - l[0]) / (np.hypot(*(l[1] - l[0])) or 1); n_ = np.array([-u_[1], u_[0]]) * (w + .1); return any(h0 + (h1 - h0) * f - G(l[0]) < 5.6 and any(onroad(l[0] + (l[1] - l[0]) * f + n_ * z, .15) for z in (-1, 0, 1)) for f in np.linspace(0, 1, 13))
        gb = G(b); fl_ = [(top, gb)] if turn == 0 else [(top, (top + gb) / 2), ((top + gb) / 2, gb)]
        if turn: k_ = np.array(t) * w; legs_ = legs + [(legs[0][1] + k_ - side * .42, legs[0][1] + k_ + side * 1.42)]; fl_ = fl_ + [((top + gb) / 2,) * 2]
        else: legs_ = legs
        if any(low(l, *h) for l, h in zip(legs_, fl_)): stat['no room for a stair'] += 1; return
        stat['stairs added'] += 1; stat['stairs in the way'] += c > 6; g = G(b) + .14
        if np.hypot(*(a - p)) > .5: put(e, [p, a + (a - p) / np.hypot(*(a - p)) * w], [top, top], False)
        if turn == 0: put(e, legs[0], [top, g], True)
        else: mid = (top + g) / 2; put(e, legs[0], [top, mid], True); m = legs[0][1]; k = np.array(t) * w; put(e, [m + k - side / 2.5 * 1.05, m + k + side + side / 2.5 * 1.05], [mid, mid], False); put(e, legs[1], [mid, g], True)
    for k, l in group.items():
        flat = [i for i in l if not out[i]['steps']]; under = []
        for i in flat:
            for s in np.arange(0, L[i].length + .1, 1.):
                p = np.array(L[i].interpolate(s).coords[0])
                for j in rt.query(Point(*p), 'dwithin', 14):
                    if rl[j].distance(Point(*p)) < wide[j] + 2: under.append((j, max(G(p), G(rl[j].interpolate(rl[j].project(Point(*p))).coords[0])) + road[j].get('rail', 0)))      # trains and their wires need more
                for h in deck_at(p):
                    if h < G(p) + 4.5: under.append((-1, h))      # a ramp or a low deck; a high one goes over the foot bridge
        cross = {j for i in flat for j in rt.query(L[i], 'intersects')} | {-1 for i in flat for j in dt.query(L[i], 'intersects') if deck_at(np.array(L[i].intersection(dl[j]).centroid.coords[0]))[:1] and min(deck_at(np.array(L[i].intersection(dl[j]).centroid.coords[0]))) < G(np.array(L[i].intersection(dl[j]).centroid.coords[0])) + 4.5}; length = sum(L[i].length for i in flat)
        if not cross or length < 9:
            for i in flat:      # over a drain or beside the road
                e = out[i]; X = np.array([L[i].interpolate(s).coords[0] for s in np.linspace(0, L[i].length, max(3, int(L[i].length / 4) + 1))]); g = H_at(H, X[:, 0], X[:, 1]); s = np.linspace(0, 1, len(X)); h = np.interp(s, [0, 1], [g[0], g[-1]]) + .16; h = h + max(0, float((g + .12 - h).max())); 
                if any(onroad(q) for q in X) or any(b < c + 1.5 for q, c in zip(X, h) for b in deck_at(q)): stat['left out'] += 1; continue
                F.append({**e, 'X': X, 'wood': False}); Y.append(h); stat['low and flat'] += 1
            continue
        top = max(h for _, h in under) + ROOM + THICK; stat['skywalks'] += 1; low = [i for i in l if out[i]['steps']]; foot = []
        for i in low:      # the map's own stairs, if they reach far enough for the height
            a, b = ends[i]; near = [min(np.hypot(*(v - w)) for j in flat for w in ends[j]) for v in (a, b)]; hi, lo = (a, b) if near[0] <= near[1] else (b, a)
            if min(near) > 1.5: continue
            d = np.hypot(*(lo - hi)); g = G(lo) + .14; need = (top - g) / .66
            if d < need * .55 or onroad(lo, .75): continue      # too short or into the road: ours instead
            u = (lo - hi) / d; lo2 = hi + u * max(d, need)
            if onroad(lo2, .75): lo2 = lo
            if (top - g) / np.hypot(*(lo2 - hi)) > .8: continue
            if any(onroad(hi + (lo2 - hi) * f, 1.3) for f in (.15, .25, .4, .55, .7, .85, 1.)): continue
            put(out[i], [hi, lo2], [top, G(lo2) + .14], True); foot.append(hi); taken.append(LineString([hi, lo2]).buffer(1.1)); stat["map's stairs"] += 1
        for i in flat: put(out[i], out[i]['p'], [top, top], False)
        for i in flat:
            for v, w in ((0, 1), (-1, -2)):
                p = np.array(out[i]['p'][v], float); o = np.array(out[i]['p'][w], float); u = (p - o) / (np.hypot(*(p - o)) or 1)
                if any(np.hypot(*(p - q)) < 1.6 for q in foot) or any(j != i and L[j].distance(Point(*p)) < 1.5 for j in flat): continue
                stairs(out[i], p, u, top); foot.append(p)
    print('foot bridges', dict(stat)); return F, Y
