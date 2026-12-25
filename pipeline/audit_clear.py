"""Head room over every street: the lowest underside of a flyover, foot bridge or metro line above each metre of carriageway that lies on the ground or on a deck. python audit_clear.py [least metres]"""
import sys, collections, numpy as np, shapely; from shapely.geometry import LineString, Point; from common import *; from s1_read import dem, H_at; import s2_streets as S, clear
def main(least=5.5):
    P, E, _ = S.graph(); H = dem(); A = clear.Air(); B = unpack(apath('bridges', 'bridges.bin'))[1]; Y = {}; o = 0
    for i, n in zip(B['e_id'], B['e_n']): Y[int(i)] = B['y'][o:o + int(n)] / 100; o += int(n)
    own = np.array(A.edge); at = collections.defaultdict(set); [(at[e['a']].add(k), at[e['b']].add(k)) for k, e in enumerate(E)]; low = {}; hist = collections.defaultdict(list)
    for k, e in enumerate(E):
        if e['tunnel'] or e['c'] in (9, 10, 11, 12): continue
        kin = {k} | at[e['a']] | at[e['b']]; kin |= {q for j in list(kin) for n in (E[j]['a'], E[j]['b']) for q in at[n]}; l = LineString(e['p']); s = np.arange(.5, l.length, 1.5)
        for c in (0, .8 * e['wr'], -.8 * e['wl']):
            q = np.array([l.interpolate(v).coords[0] for v in s]).reshape(-1, 2)
            if not len(q): continue
            d = np.gradient(q, axis=0) if len(q) > 1 else np.array([[1., 0]]); d /= np.hypot(*d.T)[:, None] + 1e-9; q = q + np.stack([-d[:, 1], d[:, 0]], 1) * c; y = np.interp(s / l.length * (len(Y[k]) - 1), range(len(Y[k])), Y[k]) if k in Y else H_at(H, q[:, 0], q[:, 1])
            i, j = A.t.query(shapely.points(q), 'intersects')
            for a, b in zip(i, j):
                if own[b] in kin and own[b] >= 0: continue
                h = A.lo[b] + A.thick[b] - (5.85 if A.what[b] == 'station' else A.real[b]) - y[a]      # a station: the beams under its hall
               
                if h < -1.5: continue      # it runs below us
                key = (A.what[b], int(A.group[b])); 
                if h < low.get(key, (99,))[0]: low[key] = (h, k, q[a])
    for (w, g), (h, k, p) in low.items(): hist[w].append(h)
    for w, v in hist.items(): v = np.array(v); print(w, 'over a street', len(v), 'least', round(float(v.min()), 2), 'under', least, 'm:', int((v < least).sum()))
    for (w, g), (h, k, p) in sorted(low.items(), key=lambda t: t[1][0]):
        if h < least: print('  %s %d %.2f m over %s (%d) at %.5f,%.5f' % (w, g, h, E[k]['name'] or '-', k, *[float(v) for v in unproject(*p)[::-1]]))
if __name__ == '__main__': main(*map(float, sys.argv[1:2]))
