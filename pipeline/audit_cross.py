"""Every place where two things cross at different heights: streets, decks, the railway, the metro. Says how much air lies between the upper one's underside and the lower one, by the map's levels who is above whom.  python audit_cross.py [least metres]"""
import sys, collections, numpy as np, shapely; from shapely import STRtree; from shapely.geometry import LineString, Point; from common import *; from s1_read import dem, H_at; import s2_streets as S
def lines():
    """[(what, id, name, layer, line, heights evenly spaced, half width, thickness)]"""
    P, E, _ = S.graph(); H = dem(); B = unpack(apath('bridges', 'bridges.bin'))[1]; Y = {}; o = 0; out = []
    for i, n in zip(B['e_id'], B['e_n']): Y[int(i)] = B['y'][o:o + int(n)] / 100; o += int(n)
    for k, e in enumerate(E):
        if e['tunnel'] or e['c'] in (9, 10, 11, 12): continue
        l = LineString(e['p'])
        if k in Y: out.append(('deck', k, e['name'] or '-', e['layer'], l, np.array(Y[k]), max(e['wl'], e['wr']), 1.1, (e['a'], e['b'])))
        else: n = max(2, int(l.length / 5)); q = shapely.get_coordinates(shapely.line_interpolate_point(l, np.linspace(0, l.length, n))); out.append(('street', k, e['name'] or '-', e['layer'], l, H_at(H, q[:, 0], q[:, 1]), max(e['wl'], e['wr']), 0, (e['a'], e['b'])))
    f = apath('rail', 'rail.json')
    if os.path.exists(f):
        for c in json.load(open(f))['cells']:
            for t in c.get('track', []):
                q = np.array(t['p'], float)
                if len(q) > 1: out.append(('rail', 0, 'railway', 0, LineString(q[:, :2]), q[:, 2], 1.6, .9, ()))
        for k, m in enumerate(json.load(open(f))['metro']): q = np.array(m['p']).reshape(-1, 3); out.append(('metro', k, m['line'], 3, LineString(q[:, :2]), q[:, 2], 2.2, 3.15, ()))
    return out
def main(least=5.5):
    L = lines(); g = [l[4] for l in L]; t = STRtree(g); at = lambda l, p: float(np.interp(l[4].project(p, normalized=True) * (len(l[5]) - 1), np.arange(len(l[5])), l[5])); bad = []; n = 0
    i, j = t.query(g, 'intersects')
    for a, b in zip(i, j):
        if a >= b or L[a][0] == L[b][0] in ('street', 'rail', 'metro') or {L[a][0], L[b][0]} == {'street', 'rail'}: continue
        x = g[a].intersection(g[b])
        for p in getattr(x, 'geoms', [x]):
            if p.geom_type != 'Point': continue
            if set(L[a][8]) & set(L[b][8]) and any(p.distance(Point(e)) < 1.5 for e in (g[a].coords[0], g[a].coords[-1])): continue
            u, v = (L[a], L[b]) if at(L[a], p) > at(L[b], p) else (L[b], L[a]); gap = at(u, p) - u[7] - at(v, p); n += 1
            if gap < -.85 and u[0] == 'deck' and v[0] == 'street': continue      # the deck lies on the ground there: a junction
            wrong = u[3] < v[3] and u[0] != 'metro'
            if gap < least + (.3 if v[0] == 'rail' else -.05) or wrong: bad.append((round(gap, 2), u[0], u[1], u[2][:22], u[3], 'over', v[0], v[1], v[2][:22], v[3], *[round(float(q), 5) for q in unproject(p.x, p.y)[::-1]], 'WRONG WAY UP' if wrong else ''))
    print(AREA, 'crossings', n, 'too low or wrong', len(bad)); [print('  ', *b) for b in sorted(bad)]
    side = collections.defaultdict(lambda: (0, 0))      # decks side by side whose edges run into each other
    for a, l in enumerate(L):
        if l[0] != 'deck': continue
        for s in np.arange(3, l[4].length - 2, 4.):
            p = l[4].interpolate(s)
            for b in t.query(p, 'dwithin', 14):
                m = L[b]
                if b == a or m[0] not in ('deck', 'street') or set(m[8]) & set(l[8]): continue
                d = g[b].distance(p); w = l[6] + m[6] - d; dy = abs(at(l, p) - at(m, p))
                if d < m[6] and .5 < dy < least + .8 and not (0 >= g[b].project(p) or g[b].project(p) >= g[b].length): c = side[tuple(sorted((a, b)))]; side[tuple(sorted((a, b)))] = (c[0] + 1, max(c[1], dy), p)
    print('   one lane inside another at .5 to 6 m:', len(side)); [print('     ', L[a][0], L[a][1], L[a][2][:24], L[a][3], '|', L[b][0], L[b][1], L[b][2][:24], L[b][3], 'points', c[0], 'gap', round(c[1], 1), *[round(float(q), 5) for q in unproject(c[2].x, c[2].y)[::-1]]) for (a, b), c in sorted(side.items(), key=lambda q: -q[1][0]) if c[0] > 2]
if __name__ == '__main__': main(*map(float, sys.argv[1:2]))
