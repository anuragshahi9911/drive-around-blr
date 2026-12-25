"""Does everything stand where it can stand?   BLR_AREA=<id> python3 pipeline/audit_place.py [how many examples]
Houses in a road, on rails, in water, in each other; fronts without a footpath; doors that look at a wall; trees in houses; heights that cannot be; and the things of places_auto.py in the way. Reads what the page loads or the stages it was made of; changes nothing. Causes are mended in s4_buildings.py (outlines), s5_things.py (trees), places_auto.py (free())."""
import sys, glob, collections, json, numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Point
from common import *; from s1_read import osm; from s4_buildings import buildings, road_cells; import s2_streets as S
def main(show=4):
    B = buildings(); T_ = json.load(open(apath('places3d', 'taken.json'))) if os.path.exists(apath('places3d', 'taken.json')) else []; tt = STRtree([Point(t['x'], t['z']).buffer(t.get('r', 2.2)) for t in T_] or [Point(1e6, 1e6)])
    mid = [Point(*np.asarray(b['rings'][0]).mean(0)) for b in B]; hid = np.zeros(len(B), bool); hid[tt.query(mid, 'intersects')[0]] = True; keep = [i for i, b in enumerate(B) if not b['gone'] and not hid[i]]; low = [i for i in keep if B[i]['mn'] < 2.5]; G = np.array([B[i]['g'] for i in low], object); n = len(G)
    ll = lambda p: '%.5f,%.5f' % tuple(float(v) for v in unproject(p.x, p.y)[::-1]); say = lambda what, idx, of, extra='': print(f'{what:46s} {len(idx):6d}  {100 * len(idx) / max(of, 1):5.2f} %  ', ' '.join(ll(G[i].representative_point()) for i in list(idx)[::max(1, len(idx) // show)][:show]) if len(idx) and show else '', extra)
    print(AREA, 'houses', n, 'left out for models', int(hid.sum())); rc = STRtree(road_cells()); a, b = rc.query(G, 'intersects'); v = np.zeros(n); np.add.at(v, a, shapely.area(shapely.intersection(G[a], rc.geometries[b]))); say('stand in a road (over 1 m2)', np.flatnonzero(v > 1), n)
    _, ways, areas = osm(); W = [g for _, g, t in areas if t.get('natural') == 'water']; wt = STRtree(W or [Point(1e6, 1e6)]); a, b = wt.query(G, 'intersects'); w = np.zeros(n); np.add.at(w, a, shapely.area(shapely.intersection(G[a], wt.geometries[b]))); say('stand in water (over a third)', np.flatnonzero(w > .34 * shapely.area(G)), n)
    P, E, _ = S.graph(); R = [LineString(c) for _, _, c, t in ways if t.get('railway') == 'rail' and len(c) > 1 and str(t.get('layer', '0')) in ('0', '')]; r = STRtree(R).query(G, 'dwithin', 1.8)[0] if R else []; r = [i for i in np.unique(r) if B[low[i]]['use'] not in (11,)]; say('stand on rails', r, n)
    tr = STRtree(G); a, b = tr.query(G, 'intersects'); k = a < b; a, b = a[k], b[k]; o = shapely.area(shapely.intersection(G[a], G[b])); s = np.minimum(shapely.area(G[a]), shapely.area(G[b])); say('overlap another by a fourth or more', np.unique(a[(o > .25 * s) & (o > 5)]), n)
    # fronts and doors
    near, wall, fronts = [], [], 0; M, N, I = [], [], []
    for i, k in enumerate(low):
        q = B[k]; ring = np.asarray(q['rings'][0]); f = q['face'][:len(ring)]; e = np.roll(ring, -1, 0) - ring; L = np.hypot(*e.T); j = np.flatnonzero((f == 1) & (L > 2.2))
        if not len(j): continue
        j = j[np.argmax(L[j])]; m = ring[j] + e[j] / 2; d = np.array([e[j][1], -e[j][0]]) / L[j]; d = -d if shapely.contains_xy(q['g'], *(m + d * .3)) else d; M.append(m); N.append(d); I.append(i)
    M, N, I = np.array(M), np.array(N), np.array(I); p = shapely.points(M); near = np.zeros(len(M), bool); near[rc.query(p, 'dwithin', .42)[0]] = True; say('fronts less than 45 cm from the asphalt', I[near], len(M)); a, b = tr.query(shapely.linestrings(np.stack([M + N * .5, M + N * 2.], 1)), 'intersects'); say('doors that look at a wall within 2 m', np.unique(I[a[I[a] != b]]), len(M))
    h, ar = np.array([B[i]['h'] for i in low]), shapely.area(G); say('needles (over 5 + 3.2 times the width)', np.flatnonzero(h > 5 + 3.2 * ar ** .5), n); say('over 60 m', np.flatnonzero(h > 60), n, 'highest ' + ' '.join(f'{B[low[i]]["name"] or "?"} {h[i]:.0f}' for i in np.argsort(-h)[:5]))
    t = []
    for f in glob.glob(os.path.join(OUT, 'tiles', '*.bin')): i, j = map(int, os.path.basename(f)[:-4].split('_')); A = unpack(f)[1]; 't_pos' in A and t.append(A['t_pos'].reshape(-1, 2) / 50 + np.array([i, j]) * T)
    if t: t = np.concatenate(t); q = np.unique(tr.query(shapely.points(t), 'intersects')[0]); z = np.unique(rc.query(shapely.points(t), 'intersects')[0]); print(f'trees {len(t)}: in houses {len(q)}, on the asphalt {len(z)}')
    f = apath('places3d', 'places.json')
    if os.path.exists(f):
        O = [(o['x'] + q[1], o['z'] + q[2], q[0]) for o in json.load(open(f))['places'] for q in o.get('items', []) if q[0] not in ('wires', 'roofmast')]; p = shapely.points([o[:2] for o in O]) if O else []
        if len(O): print('things by rule', len(O), 'in houses', dict(collections.Counter(O[i][2] for i in np.unique(tr.query(p, 'intersects')[0]))), 'on the asphalt', dict(collections.Counter(O[i][2] for i in np.unique(rc.query(p, 'intersects')[0]))))
if __name__ == '__main__': main(*map(int, sys.argv[1:2]))
