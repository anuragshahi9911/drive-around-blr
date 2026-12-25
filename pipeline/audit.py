"""Checks the finished tiles (public/world/tiles): trees against everything overhead, poles against every road surface."""
import sys, glob, collections, numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString
from common import *; from s1_read import dem, H_at; from s4_buildings import road_cells; import s2_streets as S, clear, x_tidy as X
def tiles(d):
    T_, P_ = [], []
    for f in glob.glob(os.path.join(d, 'tiles', '*.bin')):
        i, j = map(int, os.path.basename(f)[:-4].split('_')); a = unpack(f)[1]; o = np.array([i, j]) * T
        if 't_kind' in a: T_.append(np.c_[a['t_pos'].reshape(-1, 2) / 50 + o, a['t_kind'], a['t_size']])
        if 'p_kind' in a: P_.append(np.c_[a['p_pos'].reshape(-1, 2) / 50 + o, a['p_kind'], a['p_var']])
    return np.concatenate(T_), np.concatenate(P_)
def main(d=OUT, show=8):
    H = dem(); A = clear.Air(); tr, pr = tiles(d); hr = clear.sizes(tr[:, 2], tr[:, 3]); g = H_at(H, tr[:, 0], tr[:, 1]); ll = lambda p: '%.5f,%.5f' % tuple(float(v) for v in unproject(*p)[::-1])
    i, k = A.hits(tr[:, :2], g, hr[:, 0], hr[:, 1]); print('trees', len(tr), '| into something overhead', len(np.unique(i)), {w: len(np.unique(i[A.what[k] == w])) for w in np.unique(A.what)})
    j, _ = A.t.query(shapely.points(tr[:, :2]), 'intersects'); print('  trunks right under or in a deck', len(np.unique(j)), 'e.g.', [ll(tr[q, :2]) for q in np.unique(i)[::max(1, len(np.unique(i)) // show)][:show]])
    rt = STRtree(road_cells()); P, E, _ = S.graph(); L = pr[(pr[:, 2] == 2)]; pt = shapely.points(L[:, :2]); r = np.zeros(len(L), bool); r[rt.query(pt, 'dwithin', .1)[0]] = True; lanes = np.zeros(len(L), bool)
    es = [e for e in E if not e['tunnel'] and not e['bridge']]; et = STRtree([LineString(e['p']) for e in es]); a, b = et.query(pt, 'dwithin', 14); D = shapely.distance(pt[a], et.geometries[b]); w = np.array([min(e['wl'], e['wr']) for e in es])[b]; lanes[a[D < w]] = True
    sl = X.Roads().sliver(L[:, :2], 3.6) & (L[:, 3] < 2); dk = np.zeros(len(L), bool); g = H_at(H, L[:, 0], L[:, 1]); q, k = A.hits(L[:, :2], g, np.where(L[:, 3] > 1, 10.5, 9.), np.where(L[:, 3] > 1, 2.3, .4)); dk[q] = True
    for n, m in (('electricity poles', L[:, 3] < 2), ('median lamps', L[:, 3] == 2), ('tall lamps', L[:, 3] == 3)):
        bad = m & (r | lanes | dk | sl); s = np.flatnonzero(bad); print(n, int(m.sum()), '| on the road surface', int((r & m).sum()), '| within a lane of the map', int((lanes & m).sum()), '| through a deck', int((dk & m).sum()), '| on a strip between two roads', int((sl & m).sum()), '| any', len(s), 'e.g.', [ll(L[q, :2]) for q in s[::max(1, len(s) // show)][:show]])
    o = pr[(pr[:, 2] != 2) & (pr[:, 2] != 9)]; m = np.zeros(len(o), bool); m[rt.query(shapely.points(o[:, :2]), 'intersects')[0]] = True; print('other things on the road', collections.Counter(o[m, 2].astype(int)))
if __name__ == '__main__': main(*sys.argv[1:2])
