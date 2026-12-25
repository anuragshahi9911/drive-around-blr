"""Nothing grows or stands through a flyover, a foot bridge or the metro, no pole stands in a road and nothing at all on the railway (rails.py). Works on the finished files, so that all the rest stays where it was: run after x_furniture.py and before x_ground.py,
tools/night/lamps.mjs and `x_far.py things`; once more changes nothing.  python x_tidy.py;  python audit.py
Trees: one with its trunk under or beside a deck and its crown in it becomes a smaller one if that fits, else it goes. Poles: a bad one moves along or across to the nearest good spot on the pavement, with its wires; a lamp from a
narrow median moves to the outer kerb. Wires that would run through a deck go."""
import collections, glob, numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Point
from scipy.spatial import cKDTree
from common import *; from s1_read import dem, H_at; from s4_buildings import buildings, road_cells; from s5_things import Kerbs; import s2_streets as S, clear, rails
LAMP = 2; OUTK = (.65, .95, 1.3)
class Roads:
    def __init__(s):
        P, E, _ = S.graph(); s.rt = STRtree(road_cells()); s.K = Kerbs(S.road()); s.es = [e for e in E if not e['tunnel'] and not e['bridge']]; s.et = STRtree([LineString(e['p']) for e in s.es]); s.w = np.array([min(e['wl'], e['wr']) for e in s.es])
    def on(s, p, d=0.): r = np.zeros(len(p), bool); r[s.rt.query(shapely.points(p), 'dwithin', d or 1e-6)[0]] = True; return r
    def lanes(s, p):
        """Within the width that the street graph lets the traffic use."""
        q = shapely.points(p); a, b = s.et.query(q, 'dwithin', 14); m = np.zeros(len(p), bool); m[a[shapely.distance(q[a], s.et.geometries[b]) < s.w[b]]] = True; return m
    def sliver(s, p, wide=1.7):
        """On a strip between two carriageways too narrow to be a pavement: a pole there seems to stand in the middle of the road."""
        i, q, n, sd, d = s.K.near(p, 6); n = p[i] - q; n = n / np.maximum(np.hypot(*n.T), 1e-6)[:, None]; m = np.zeros(len(p), bool); hit = np.zeros(len(i), bool)
        for t in np.linspace(.3, wide, 6): hit |= s.on(p[i] + n * t)
        m[i] = hit; return m
def poles_bad(L, R, A, H):
    """L: x, z, var. Each fault by itself: on the asphalt, in the lanes of the map, on a sliver, through a deck."""
    p = L[:, :2]; tall = L[:, 2] > 1; dk = np.zeros(len(L), bool); dk[A.hits(p, H_at(H, p[:, 0], p[:, 1]), np.where(tall, 10.7, 9.2), np.where(tall, 2.35, .7))[0]] = True
    return R.on(p, .12), R.lanes(p) | rails.on(p, 3.6), R.sliver(p, 3.6) & (L[:, 2] != 2) | R.sliver(p, .5) & (L[:, 2] == 2), dk
def byP_(pr):
    d = collections.defaultdict(list); [d[t].append(i) for i, (t, _) in enumerate(pr)]; return {t: np.array(l) for t, l in d.items()}
def main():
    H = dem(); A = clear.Air(); R = Roads(); files = {tuple(map(int, os.path.basename(f)[:-4].split('_'))): f for f in glob.glob(os.path.join(OUT, 'tiles', '*.bin'))}; D = {t: unpack(f) for t, f in files.items()}
    # --- trees
    row = [(t, k) for t, (_, a) in D.items() for k in range(len(a.get('t_kind', ())))]; tp = np.concatenate([a['t_pos'].reshape(-1, 2) / 50 + np.array(t) * T for t, (_, a) in D.items() if 't_kind' in a]); tk = np.concatenate([a['t_kind'] for _, a in D.values() if 't_kind' in a]); ts = np.concatenate([a['t_size'] for _, a in D.values() if 't_kind' in a]).astype(int)
    g = H_at(H, tp[:, 0], tp[:, 1]) + .15; gone = np.zeros(len(tp), bool); old = ts.copy(); hr = clear.sizes(tk, ts); i = np.unique(A.hits(tp, g, hr[:, 0], hr[:, 1])[0]); under = np.zeros(len(tp), bool); under[A.t.query(shapely.points(tp[i]), 'dwithin', .5)[0]] = 0
    for q in i:
        if len(A.t.query(Point(*tp[q]), 'dwithin', .8)): gone[q] = True; continue      # the trunk itself: nothing has light enough down there
        for d in range(int(ts[q]) - 1, 3, -1):
            h, r = clear.size(tk[q], d)
            if not len(A.hits(tp[q:q + 1], g[q:q + 1], h, r)[0]): ts[q] = d; break
        else: gone[q] = True
    road = R.on(tp, .05); track = rails.on(tp, 4.2); gone |= road | track; print('trees on the railway, taken away', int(track.sum())); print('trees', len(tp), 'reached into a deck', len(i), 'taken away', int(gone.sum()), '(on asphalt', int(road.sum()), ') made smaller', int(((ts != old) & ~gone).sum()))
    # --- poles
    pr = [(t, k) for t, (_, a) in D.items() for k in range(len(a.get('p_kind', ())))]; pp = np.concatenate([a['p_pos'].reshape(-1, 2) / 50 + np.array(t) * T for t, (_, a) in D.items() if 'p_kind' in a]); pk, pv, py = (np.concatenate([a[n] for _, a in D.values() if 'p_kind' in a]) for n in ('p_kind', 'p_var', 'p_yaw')); pv = pv.copy(); py = py.astype(float) / 65536 * 2 * np.pi
    L = np.flatnonzero(pk == LAMP); bad4 = poles_bad(np.c_[pp[L], pv[L]], R, A, H); bad = np.logical_or.reduce(bad4); name = {0: 'poles', 1: 'poles', 2: 'median lamps', 3: 'tall lamps'}
    for n in ('poles', 'median lamps', 'tall lamps'): m = np.array([name[int(v)] == n for v in pv[L]]); print(n, int(m.sum()), 'bad', int((bad & m).sum()), dict(zip(('asphalt', 'lanes', 'sliver', 'deck'), [int((b & m).sum()) for b in bad4])))
    BT = STRtree([b['g'] for b in buildings() if not b['gone']]); other = pk != LAMP; new = pp.copy(); drop = np.zeros(len(pp), bool); todo = L[bad]; good = np.ones(len(pp), bool); good[todo] = False; q0 = unpack(apath('furniture', 'city.bin'))
    fixed = [np.r_[pp[good], tp[~gone]]]; tree = cKDTree(fixed[0]); size_ = np.r_[np.where(other[good], np.where(pk[good] == 7, 1.9, np.where(pk[good] == 9, .45, .7)), 9.), np.full(int((~gone).sum()), .6)]; set_ = []; lamps0 = [tuple(p) for p in pp[L[~bad]]]; lt = cKDTree(lamps0); side = 0; res = collections.Counter()
    for q in todo:
        median = pv[q] == 2; reach = 26 if median else 18; c = []
        if median:      # first inside its own median
            for u in np.arange(-10, 10.1, 1.):
                f = np.array([np.cos(py[q]), -np.sin(py[q])]); a = np.array([np.sin(py[q]), np.cos(py[q])]); c += [(abs(u) + 2 * abs(w), *(pp[q] + f * u + a * w), 2, py[q]) for w in np.arange(-3, 3.1, .5)]
        kn, _, _ = None, 0, 0; k = R.K.t.query(Point(*pp[q]), 'dwithin', reach + 4)      # then along every kerb near by
        for j in k:
            a, b = R.K.a[j], R.K.b[j]; v = b - a; l = np.hypot(*v)
            if l < .05: continue
            v = v / l; n = np.array([v[1], -v[0]])
            for s in np.arange(min(.3, l / 2), l, .8):
                for o in [w * g for w in OUTK for g in (1, -1)]:
                    z = a + v * s + n * o; d = np.hypot(*(z - pp[q]))
                    if d <= reach: c.append((d + 3 * (abs(o) - .65) + (40 if median else 0), *z, 3 if median else pv[q], np.arctan2(*(-n * np.sign(o)))))
        if not c: drop[q] = True; res['dropped'] += 1; continue
        C = np.array(sorted(c)); ok = ~np.logical_or.reduce(poles_bad(C[:, 1:4], R, A, H)); wall = np.zeros(len(C), bool); wall[BT.query(shapely.points(C[:, 1:3]), 'dwithin', .15)[0]] = True; ok &= ~wall; hit = None
        for w in C[ok]:
            z = w[1:3]
            if any(np.hypot(*(z - fixed[0][m])) < size_[m] for m in tree.query_ball_point(z, 9)) or any(np.hypot(*(z - m)) < 9 for m in set_): continue
            hit = w; break
        if hit is None: drop[q] = True; res['dropped'] += 1; continue
        new[q] = hit[1:3]; pv[q] = int(hit[3]); py[q] = hit[4]; set_.append(hit[1:3]); res['median lamp to the kerb' if median and hit[3] == 3 else 'moved'] += 1
    print('of', len(todo), dict(res), 'by up to', round(float(np.hypot(*(new - pp)[todo].T).max()), 1) if len(todo) else 0, 'm')
    # --- wires, bills and all that hangs on a pole that moved
    m, c = q0; c = {k: v.copy() for k, v in c.items()}; run = c['run'].reshape(-1, 10); O = np.zeros((len(c['w_t']), 2)); Q = np.zeros((len(c['q_k']), 2)); start = {}; assert sum(run[:, 3]) == len(pp), 'city.bin belongs to other tiles'
    for r in run: O[r[4]:r[4] + r[5]] = r[:2] * T; Q[r[6]:r[6] + r[7]] = r[:2] * T; start[int(r[0]), int(r[1])] = int(r[2])
    a = np.c_[c['w_ax'] / 50, c['w_az'] / 50] + O; ya = c['w_ay'] / 50; b = a + np.c_[c['w_bx'], c['w_bz']] / 50; yb = ya + c['w_by'] / 50; G = lambda p: H_at(H, p[:, 0], p[:, 1]); kd = cKDTree(pp[L]); keep = np.ones(len(a), bool); da, ia = kd.query(a); db, ib = kd.query(b); ia, ib = L[ia], L[ib]; W = c['w_t']; ea, eb = da < .06, (db < .06) & (W != 1)
    nb = collections.defaultdict(list); have = set()
    for k in np.flatnonzero(W == 0):
        if ea[k] and eb[k]: nb[ia[k]].append(ib[k]); nb[ib[k]].append(ia[k]); have.add((min(ia[k], ib[k]), max(ia[k], ib[k])))
    for e, x, i_, y in ((ea, a, ia, ya), (eb, b, ib, yb)): mv = e & (np.hypot(*(new[i_] - pp[i_]).T) > .01); y[mv] += G(new[i_[mv]]) - G(x[mv]); x[mv] = new[i_[mv]]
    keep &= ~(ea & drop[ia]) & ~(eb & drop[ib]); span = np.hypot(*(b - a).T); keep &= ~((W == 0) & (span > 52)) & ~((W == 1) & (span > 24) & (np.hypot(*(new[ia] - pp[ia]).T) > .01) & ea) & ~((W == 0) & (span < 2)); add = []
    for q in np.flatnonzero(drop):      # its neighbours take each other's hand
        l = [n for n in nb[q] if not drop[n]]
        for i_ in range(len(l)):
            for j in range(i_):
                u, v = sorted((l[i_], l[j]))
                if (u, v) not in have and 4 < np.hypot(*(new[u] - new[v])) < 50: have.add((u, v)); add.append((0, new[u], new[v]))
    if add: na, nb_ = np.array([w[1] for w in add]), np.array([w[2] for w in add]); a, b = np.r_[a, na], np.r_[b, nb_]; ya, yb = np.r_[ya, G(na) + .15], np.r_[yb, G(nb_) + .15]; W = np.r_[W, np.zeros(len(add), np.uint8)]; keep = np.r_[keep, np.ones(len(add), bool)]
    keep[rails.bed().query(shapely.linestrings(np.stack([a, b], 1)), 'intersects')[0] if len(rails.bed().geometries) else []] = False; lo_ = np.where(W == 0, 4.2, -.9); hi_ = np.where(W == 0, 7.7, .1); geo = shapely.linestrings(np.stack([a, b], 1)); i_, k = A.t.query(geo, 'intersects'); cut = np.zeros(len(a), bool)
    for x, y in zip(i_, k):
        if not keep[x] or cut[x]: continue
        z = shapely.centroid(shapely.intersection(geo[x], A.g[y])); s = geo[x].project(z, normalized=True) if not z.is_empty else .5; h = ya[x] + (yb[x] - ya[x]) * s; cut[x] = h + hi_[x] > A.lo[y] - .3 and h + lo_[x] < A.hi[y] + .3
    print('wires', len(c['w_t']), 'joined anew', len(add), 'gone with their pole', int((~keep).sum()), 'would run through a deck', int(cut.sum())); keep &= ~cut
    kinds = m['kinds']; qp = np.c_[c['q_x'], c['q_z']] / 50 + Q; dq, iq = kd.query(qp); iq = L[iq]; bill = (c['q_k'] == kinds.index('poster')) & (dq < .06); mv = bill & (np.hypot(*(new[iq] - pp[iq]).T) > .01); qp[mv] = new[iq[mv]]; qk = ~(bill & drop[iq]); big = {'unipole': (13., 3.2), 'gantry': (7.5, .5), 'transformer': (7.6, 1.6), 'flex': (4, 1.3), 'umbrella': (3, 1.3), 'tea': (2.8, 1.4), 'coconut': (2.8, 1.4), 'street': (2.4, .7), 'gsign': (7, 1.)}
    top, rad = (np.array([big.get(kinds[int(k)], (2.2, .9))[z] for k in c['q_k']]) for z in (0, 1)); hh = np.unique(A.hits(qp, G(qp), top, rad)[0]); hh = [h for h in hh if not bill[h]]; qk[hh] = False; rl = rails.on(qp, 3.6) & ~bill; qk[rl] = False; print('on the railway, taken away', dict(collections.Counter(kinds[int(k)] for k in c['q_k'][rl]))); print('other things in a deck, taken away', dict(collections.Counter(kinds[int(c['q_k'][h])] for h in hh)))
    arms = np.zeros(len(pp)); inv = byP_(pr); [arms.__setitem__(inv[int(r[0]), int(r[1])], c['v_arm'][r[2]:r[2] + r[3]]) for r in run if (int(r[0]), int(r[1])) in inv]; oth = np.flatnonzero(np.isin(pk, (0, 7))); hp = np.unique(A.hits(pp[oth], G(pp[oth]), np.where(pk[oth] == 0, np.where(arms[oth] > 0, 6.3, 4.6), 3.), np.where(pk[oth] == 0, .6, 1.4))[0]); drop[oth[hp]] = True; drop |= rails.on(new, 3.2) & (pk != LAMP); print('signals and bus stops in a deck, taken away', dict(collections.Counter(pk[oth[hp]].tolist())))
    # --- back into the files
    tile = lambda p: (int(np.floor(p[0] / T)), int(np.floor(p[1] / T))); of = {}; n = 0
    byT, byP = collections.defaultdict(list), collections.defaultdict(list); [byT[t].append(i) for i, (t, _) in enumerate(row)]; [byP[t].append(i) for i, (t, _) in enumerate(pr)]; wi = collections.defaultdict(list); [wi[tile(a[i])].append(i) for i in np.flatnonzero(keep)]; qi = collections.defaultdict(list); [qi[tile(Q[i] + 1)].append(i) for i in np.flatnonzero(qk)]
    for t, (meta, d) in D.items():
        d = dict(d); o = np.array(t) * T; ch = False; cm = lambda v: np.clip(np.round((v - o) * 50), -32767, 32767).astype(np.int16).ravel()
        if (l := np.array(byT[t], int)).size and (gone[l].any() or (ts[l] != old[l]).any()): l = l[~gone[l]]; ch = True; d.update(t_pos=cm(tp[l]), t_kind=tk[l].astype(np.uint8), t_size=ts[l].astype(np.uint8)); assert not 't_high' in d
        if (l := np.array(byP[t], int)).size and (drop[l].any() or (np.hypot(*(new[l] - pp[l]).T) > .01).any()): l = l[~drop[l]]; ch = True; d.update(p_kind=pk[l].astype(np.uint8), p_pos=cm(new[l]), p_yaw=(np.round(py[l] / (2 * np.pi) * 65536).astype(np.int64) % 65536).astype(np.uint16), p_var=pv[l].astype(np.uint8))
        if ch: pack(files[t], meta, d); n += 1
    V = {k: [] for k in c if k[0] == 'v'}; run2, wo, qo = [], [], []; at0 = 0; iof = {t: np.array(byP[t], int) for t in D}
    for r in run:
        t = (int(r[0]), int(r[1])); l = iof[t]; s0 = int(r[2]) + np.flatnonzero(~drop[l]); [V[k].append(c[k][s0]) for k in V]; run2 += [*t, at0, len(s0), len(wo), len(wi[t]), len(qo), len(qi[t]), 0, 0]; at0 += len(s0); wo += [(i, t) for i in wi[t]]; qo += qi[t]
    I = np.array([i for i, _ in wo], int); O = np.array([t for _, t in wo], float) * T; cc = lambda v: np.round(v * 50); u = lambda v: np.clip(v, 0, 65535).astype(np.uint16); J = np.array(qo, int); out = dict(run=np.array(run2, np.int32), **{k: np.concatenate(v) for k, v in V.items()}, w_t=W[I].astype(np.uint8), w_ax=u(cc(a[I, 0] - O[:, 0])), w_az=u(cc(a[I, 1] - O[:, 1])), w_ay=cc(ya[I]).astype(np.int16), w_bx=cc(b[I, 0] - a[I, 0]).astype(np.int16), w_bz=cc(b[I, 1] - a[I, 1]).astype(np.int16), w_by=cc(yb[I] - ya[I]).astype(np.int16), **{k: c[k][J] for k in c if k[0] == 'q' and k not in ('q_x', 'q_z')}, q_x=u(cc(qp[J, 0] - Q[J, 0])), q_z=u(cc(qp[J, 1] - Q[J, 1])))
    pack(apath('furniture', 'city.bin'), m, {k: out[k] for k in c}); print('tiles written', n, 'props', at0, 'wires', len(I))
if __name__ == '__main__': main()
