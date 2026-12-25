"""Where a flyover's own lamps (8.8 m) would reach into the metro or a deck above: public/a/<area>/bridges/low.json, x, z of spots 4 m apart. After x_bridges.py and x_places3d.py."""
import json, numpy as np, clear, shapely; from common import *; import s2_streets as S; from shapely.geometry import LineString
A = clear.Air(); P, E, _ = S.graph(); B = unpack(apath('bridges', 'bridges.bin'))[1]; o = 0; out = []
for i, c in zip(B['e_id'], B['e_n']):
    e = E[int(i)]; Y = B['y'][o:o + int(c)] / 100; o += int(c); l = LineString(e['p'])
    for s in np.arange(0, l.length, 4):
        a, q = (np.array(l.interpolate(v).coords[0]) for v in (s, min(s + .5, l.length))); d = (q - a) / (np.hypot(*(q - a)) or 1); y = np.interp(s / l.length * (len(Y) - 1), range(len(Y)), Y)
        for w in (e['wr'] + .3, -e['wl'] - .3):
            p = a + np.array([-d[1], d[0]]) * w
            if any(A.lo[k] < y + 9.6 and A.lo[k] > y + 1.5 for k in A.t.query(shapely.points(p), 'dwithin', 1.2)): out.append([round(float(v), 1) for v in p])
json.dump(out, open(apath('bridges', 'low.json'), 'w'), separators=(',', ':')); print(len(out), 'spots')
