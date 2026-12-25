"""Street trees the canopy map does not show: young and middle ones between the kerb and the compound wall. Called by s5_things.py: add_trees(...) gives (positions, kinds, trunk inches).
Every street has its own habit (some are lined, many are nearly bare) and one or two kinds of its own, as the corporation planted them. None on trunk roads and few before shops."""
import zlib, numpy as np, shapely
import locality as LO
from shapely import STRtree
from shapely.geometry import LineString
# rain tree/hongay 0, mango/neem 1, tabebuia/gulmohar 2, copperpod 3, coconut 5, silver oak 6, young 9, ashoka 11
MIX = [([0, 1], .35), ([0, 3], .18), ([1, 9], .16), ([2, 1], .07), ([3, 9], .10), ([11, 5], .08), ([5, 1], .06)]
SHOPS = (2, 3, 5, 6)
def leaves(p, reach=5):
    """Whether the satellite's map of tree heights (Meta and WRI, 1 m) shows leaves within some 6 m of these places."""
    import json, os, common; d = os.environ.get('BLR_OV', '/home/user/ov'); t = json.load(open(os.path.join(d, 'chm.json'))); C = np.load(os.path.join(d, 'chm.npy'), mmap_mode='r'); R = 6378137; lon, lat = common.unproject(p[:, 0], p[:, 1])
    i = ((R * np.radians(lon) - t[2]) / t[0]).astype(int); j = ((R * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) - t[5]) / t[4]).astype(int); ok = np.zeros(len(p), bool)
    for a in range(-reach, reach + 1):
        for b in range(-reach, reach + 1): ok |= C[np.clip(j + a, 0, C.shape[0] - 1), np.clip(i + b, 0, C.shape[1] - 1)] >= 3
    return ok
def add_trees(E, B, shops, rt, TP, known, seed=17):
    """E: edges with sa, sb set back; B: STRtree of building outlines; shops: STRtree of those with a shop below; rt: STRtree of the road; TP: trees so far; known: other things to keep clear of (poles, stops)."""
    out, kinds, size = [], [], []; w0 = np.cumsum([w for _, w in MIX]); mids = np.array([e['p'][len(e['p']) // 2] for e in E], float); zn = LO.zone(mids[:, 0], mids[:, 1])
    for ke, e in enumerate(E):
        if e['bridge'] or e['tunnel'] or e['half'] or e['c'] not in (2, 3, 4, 5, 6, 7): continue
        q = e['p']; l = np.cumsum(np.r_[0, np.hypot(*np.diff(q, axis=0).T)]); a, b = e['sa'] + 6, l[-1] - e['sb'] - 6
        if b - a < 6: continue
        h = zlib.crc32((e['name'] or f"{int(q[0][0]) >> 7},{int(q[0][1]) >> 7}").encode()); r = np.random.default_rng([seed, ke]); own = np.random.default_rng([seed, h]); lush = own.choice([.06, .24, .45, .72], p=[.3, .3, .25, .15]); q9 = LO.ZONES[zn[ke]]; lush = min(.8, lush * LO.LUSH.get(q9, 1)); M9 = LO.AVENUES.get(q9, MIX); w9 = np.cumsum([w for _, w in M9]); mix = M9[min(int(np.searchsorted(w9, own.random() * w9[-1])), len(M9) - 1)][0]; age = own.uniform(6, 20)
        for sg in (1, -1):
            if e['ow'] and sg < 0 and e['c'] <= 3: continue        # the median has its lamps
            s = a + r.uniform(0, 9)
            while s < b:
                if r.random() < lush:
                    j = np.clip(np.searchsorted(l, s, 'right') - 1, 0, len(q) - 2); d = q[j + 1] - q[j]; n = np.hypot(*d) or 1; d = d / n; c = q[j] + d * (s - l[j]); w = e['wr'] if sg > 0 else e['wl']; out.append(c + np.array([-d[1], d[0]]) * sg * (w + r.uniform(.55, .85)))
                    k = mix[0] if r.random() < .72 else mix[1] if r.random() < .75 else int(r.choice([0, 1, 2, 3, 5, 9, 11])); kinds.append(k); size.append(np.clip(age * r.lognormal(0, .3), 4, 26))
                s += r.uniform(8.5, 14)
    p, kinds, size = np.array(out), np.array(kinds), np.array(size); dice = np.random.default_rng(seed); near = lambda t, p, d: np.isin(np.arange(len(p)), t.query(shapely.points(p), 'dwithin', d)[0])
    ok = ~near(rt, p, .3) & ~near(B, p, 1.5) & ~near(STRtree(shapely.points(TP)), p, 5) & ~near(STRtree(shapely.points(known)), p, 2.2); ok &= ~near(shops, p, 5) | (dice.random(len(p)) < .3); p, kinds, size = p[ok], kinds[ok], size[ok]
    a, b = STRtree(shapely.points(p)).query(shapely.points(p), 'dwithin', 5); ok = np.ones(len(p), bool); ok[np.maximum(a, b)[a != b]] = False
    # no crown on the satellite's map: then at most a sapling, and only one in five of them
    seen = leaves(p); ok &= seen | (dice.random(len(p)) < .2); size = np.where(seen, size, 5.); kinds = np.where(seen, kinds, 9)
    # a big crown has no room between a narrow kerb and a wall
    close = near(B, p, 2.6); size = np.where(close, np.minimum(size, 11), size); print('street trees added', int(ok.sum())); return p[ok], kinds[ok], size[ok]
