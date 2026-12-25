"""What is up in the air over the streets (flyovers, ramps, foot bridges, the metro) and how big a tree or a pole can get: s5_things.py keeps both apart, audit.py checks it on the finished tiles."""
import os, re, json, numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString
from common import *
SRC = os.path.join(ROOT, 'src', 'features', 'trees')
def growth():
    """Upper limits per kind and trunk size, read from the rules the trees are drawn by (src/features/trees/place.ts): the tallest and the widest a tree can turn out."""
    t = open(os.path.join(SRC, 'place.ts')).read(); m = {a: (float(h), max(abs(float(v)) for k, v in enumerate(b.split(',')) if k % 3 != 1)) for a, h, b in re.findall(r'"name": "(\w+)".*?"h": ([\d.]+).*?"box": \[(.*?)\]', open(os.path.join(SRC, 'models.ts')).read())}
    G = [tuple(map(float, g)) for g in re.findall(r'\{ a: ([\d.]+), b: ([\d.]+), c: ([\d.]+)', t)]; s = t[t.index('const PICK'):t.index('/** For a tree the laser')]; P = [[(n, float(d)) for n, d in re.findall(r"\['(\w+)', ([\d.]+)\]", r)] for r in re.findall(r'\[(\[.*?\])\](?=,|\n|\s*\])', s[s.index('= [') + 3:])]
    SP = {int(k): float(v) for k, v in re.findall(r'(\d+): ([\d.]+)', re.search(r'const SPREAD.*?=(.*?);', t).group(1))}; assert len(P) == len(G) == 13, (len(P), len(G)); return m, G, P, SP
M_, G_, P_, SP_ = growth()
def size(kind, d):
    kind, d = int(kind), float(d); a, b, c = G_[kind]; H = min(c, a + b * d) * 1.12; R = 0
    for dd in (d - 1.2, d, d + 1.2):
        first = next((m for _, m in P_[kind] if dd <= m), 99)
        for n, m in P_[kind]:
            if m != first: continue
            h, r = M_[n]
            for q in (.88, 1.12): sy = min(c, a + b * d) * q / h; wide = min(1.35, max(.72, sy)) * 1.1; R = max(R, r * (sy * .55 + wide * .45) * SP_.get(kind, 1))
    return H, R
def sizes(K, S):
    c = {k: size(*k) for k in {(int(a), int(round(b))) for a, b in zip(K, S)}}; return np.array([c[int(a), int(round(b))] for a, b in zip(K, S)]).reshape(-1, 2)
class Air:
    """Everything overhead in short pieces: where it lies, its underside and its upper edge (metres, as the land)."""
    def __init__(s):
        import s2_streets as S; P, E, _ = S.graph(); g, lo, hi, what, edge, group, th, real = [], [], [], [], [], [], [], []; count = [0]
        def strip(X, Y, wl, wr, thick, top, w, id=-1, true=None):
            count[0] += 1
            for a, b, y, z, l, r in zip(X[:-1], X[1:], Y[:-1], Y[1:], wl, wr):
                d = b - a; n = np.hypot(*d)
                if n < .05: continue
                d = d / n; u = np.array([-d[1], d[0]]); a, b = a - d * .5, b + d * .5; g.append(shapely.Polygon([a - u * l, b - u * l, b + u * r, a + u * r])); lo.append(min(y, z) - thick); hi.append(max(y, z) + top); what.append(w); edge.append(id); group.append(id if id >= 0 else count[0]); th.append(thick); real.append(thick if true is None else true)
        A = unpack(apath('bridges', 'bridges.bin'))[1]; o = 0
        for i, n in zip(A['e_id'], A['e_n']):
            n = int(n); e = E[int(i)]; l = LineString(e['p']); Y = np.array(A['y'][o:o + n], float) / 100; o += n; m = max(n - 1, int(np.ceil(l.length / 5))); X = np.array([l.interpolate(k / m, normalized=True).coords[0] for k in range(m + 1)]); Y = np.interp(np.linspace(0, n - 1, m + 1), np.arange(n), Y)
            strip(X, Y, [e['wl'] + .6] * m, [e['wr'] + .6] * m, 1.9, 1.3, 'flyover', int(i), 1.1)
        o = 0; fp = np.array(A['f_p'], float).reshape(-1, 2) / 10
        for n, w in zip(A['f_n'], A['f_w']): n = int(n); w = w / 20 + .3; strip(fp[o:o + n], np.array(A['f_y'][o:o + n], float) / 100, [w] * n, [w] * n, .8, 2.8, 'foot bridge', -1, .5); o += n
        for p in json.load(open(apath('places3d', 'places.json')))['places']:
            if p['kind'] in ('metro', 'station'):
                L = np.array([q[:4] for q in p['line']], float); w = L[:, 3] + (2.9 if p['kind'] == 'metro' else 9.); strip(L[:, :2] + (p['x'], p['z']), L[:, 2] + p['y'], w, w, 3.2 if p['kind'] == 'metro' else 6., 4. if p['kind'] == 'metro' else 9., p['kind'], -1, 3.15 if p['kind'] == 'metro' else 3.6)
        s.g, s.lo, s.hi, s.what = g, np.array(lo), np.array(hi), np.array(what); s.edge, s.group, s.thick, s.real = map(np.array, (edge, group, th, real)); s.t = STRtree(g)
    def hits(s, p, foot, top, r, slack=.4):
        """Pairs (thing, piece): the thing, r metres round and top metres high over foot, touches the piece."""
        i, k = s.t.query(shapely.points(p), 'dwithin', np.asarray(r) + .01); ok = (foot + top)[i] > s.lo[k] - slack; return i[ok], k[ok]
