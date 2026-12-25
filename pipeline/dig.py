"""CAUTION: audit_clear.py also reports ramps that merely hang over the edge of a road beside them; those must not be dug (it made craters at Kogilu Cross). Keep only places where the lines really cross at more than 20 degrees; on a divided road w has to cover both sides (20). The list in raw/city/dig.json was picked that way by hand on 24 Dec 2026.
Streets that dip under a bridge.   BLR_AREA=<id> python3 pipeline/dig.py
Where a finished deck hangs too low over a street (audit_clear.py), the land under that street is lowered as in the real underpass: flat under the deck, 8.5 % up on both sides. Writes raw/city/dig.json (places in degrees, so that neighbours that share the spot get the same land); s1_read.raised() cuts them in. Run once after an area is built, then make its dem, decks, buildings, ground and things again."""
import sys, os, json, fcntl, collections, io, contextlib, re, numpy as np
from common import *; import s2_streets as S, audit_clear
AIR, MOST = 5.3, 5.2
def main():
    P, E, _ = S.graph(); f = io.StringIO()
    with contextlib.redirect_stdout(f): audit_clear.main()
    at = collections.defaultdict(list); [(at[e['a']].append(k), at[e['b']].append(k)) for k, e in enumerate(E)]; out = []
    for h, k, la, lo in re.findall(r'  flyover \d+ (-?[\d.]+) m over .* \((\d+)\) at ([\d.]+),([\d.]+)', f.getvalue()):
        h, k = float(h), int(k)
        if not .4 <= h < float(os.environ.get('UNDER', 5)): continue
        d = min(AIR - h, MOST); c = np.array(project(float(lo), float(la))); room = 9 + d / .085
        def walk(k, n):      # from the crossing along this street and on, always straight ahead, to where the ramp is up again
            e = E[k]; p = np.asarray(e['p'], float); p = p if e['b'] == n else p[::-1]; i = int(np.argmin(np.hypot(*(p - c).T))); q = [c, *p[i + 1:]]; seen = {k}
            while sum(np.hypot(*(b - a)) for a, b in zip(q, q[1:])) < room:
                v = q[-1] - q[-2] if len(q) > 1 else p[-1] - p[0]; v = v / (np.hypot(*v) + 1e-9); best = None
                for j in at[n]:
                    g = E[j]
                    if j in seen or g['tunnel'] or g['bridge'] or g['c'] in (9, 10, 11, 12): continue
                    r = np.asarray(g['p'], float); r = r if g['a'] == n else r[::-1]; u = r[1] - r[0]; w = float(u @ v / (np.hypot(*u) + 1e-9))
                    if w > .55 and (best is None or w > best[0]): best = (w, j, r)
                if not best: break
                seen.add(best[1]); q += list(best[2][1:]); n = E[best[1]]['b'] if E[best[1]]['a'] == n else E[best[1]]['a']
            return np.array(q)
        a, b = walk(k, E[k]['a']), walk(k, E[k]['b']); l = np.concatenate([a[::-1], b[1:]]); s0 = float(np.hypot(*np.diff(a, axis=0).T).sum()) if len(a) > 1 else 0.
        lon, lat = unproject(l[:, 0], l[:, 1]); out.append(dict(area=AREA, line=[[round(float(x), 7), round(float(y), 7)] for x, y in zip(lon, lat)], at=round(s0, 1), d=round(d, 2), w=round(max(E[k]['wl'], E[k]['wr']) + .8, 1), name=E[k]['name'])); print(f"dig {d:.1f} m under a deck {h:.1f} m up: {E[k]['name'] or '-'} at {la},{lo}, {len(l)} points")
    p = os.path.join(ROOT, 'raw', 'city', 'dig.json')
    with open(p + '.lock', 'w') as L:
        fcntl.flock(L, fcntl.LOCK_EX); D = json.load(open(p)) if os.path.exists(p) else []; mid = lambda o: np.array(o['line'][len(o['line']) // 2]) * [108400, 111195]; at_ = lambda o: (lambda l: np.array(l.interpolate(o['at']).coords[0]))(__import__('shapely').LineString(np.array(o['line']) * [108400, 111195]))
        for o in out:      # a hollow that is there already and not deep enough: deeper
            old = next((q for q in D if np.hypot(*(at_(o) - at_(q))) < 22), None)
            if old: old.update(o, d=round(min(old['d'] + o['d'], MOST), 2), area=old['area'])
            else: D.append(o)
        json.dump(D, open(p, 'w')); print('digs', len(out), 'in all', len(D))
if __name__ == '__main__': main()
