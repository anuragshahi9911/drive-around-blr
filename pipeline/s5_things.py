"""Stage 5: trees, street furniture, parked cars and shared scooters."""
import collections, zlib
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon
from common import *
from s1_read import osm, dem
import s2_streets as S
import locality as LO
from s3_ground import aloft, make_covers
from s4_buildings import buildings, road_cells
TREES = ['plane','evergreen','blossom','ginkgo','palm_fan','palm_feather','eucalyptus','cypress','pine','olive','cordyline','redwood']
PROPS = ['signal','stop','lamp','hydrant','bench','postbox','bin','bus_stop','meter','scooter','bike_rack','cabinet','namesign','drinking_water','news']
DICE = {'bit_generator': 'PCG64', 'state': {'state': 88378049154376593350591668133282979517, 'inc': 7937318808080196428804369945471644491}, 'has_uint32': 1, 'uinteger': 2860524440}
def tree_kind(s):
    s = s.lower()
    for k, w in ((4, ('washingtonia', 'trachycarpus', 'brahea', 'livistona', 'chamaerops')), (5, ('phoenix', 'syagrus', 'archontophoenix', 'butia', 'palm')), (10, ('cordyline', 'dracaena', 'yucca')), (11, ('sequoia', 'metasequoia', 'calocedrus')),
        (6, ('eucalyptus', 'corymbia', 'melaleuca', 'agonis')), (7, ('cupressus', 'hesperocyparis', 'cypress')), (8, ('pinus', 'juniperus', 'cedrus', 'araucaria', 'podocarpus', 'afrocarpus', 'pine')), (3, ('ginkgo', 'populus', 'quercus robur')),
        (2, ('prunus', 'pyrus', 'malus', 'crataegus', 'jacaranda', 'magnolia x', 'cercis', 'lagerstroemia', 'robinia')), (9, ('olea', 'maytenus', 'callistemon', 'acacia', 'arbutus', 'leptospermum', 'schinus', 'geijera', 'salix')),
        (0, ('platanus', 'liquidambar', 'ulmus', 'acer', 'tilia', 'fraxinus', 'quercus', 'zelkova', 'celtis', 'gleditsia', 'pistacia'))):
        if any(a in s for a in w): return k
    return 1

class Kerbs:
    """Nearest kerb to a spot, and the direction that leads away from the road."""
    def __init__(s, road):
        a, b = [], []
        for p in getattr(road, 'geoms', [road]):
            for r in [p.exterior, *p.interiors]:
                c = np.asarray(r.coords); c = c[::-1] if r.is_ccw != (r is p.exterior) else c; a.append(c[:-1]); b.append(c[1:])     # road on the left (y-up sense)
        s.a, s.b = np.concatenate(a), np.concatenate(b); s.t = STRtree(shapely.linestrings(np.stack([s.a, s.b], 1)))
    def near(s, p, reach=30):
        i, k, d = (lambda r: (r[0][0], r[0][1], r[1]))(s.t.query_nearest(shapely.points(p), max_distance=reach, return_distance=True, all_matches=False))
        a, b = s.a[k], s.b[k]; v = b - a; L = np.maximum((v ** 2).sum(1), 1e-9); t = np.clip(((p[i] - a) * v).sum(1) / L, 0, 1); q = a + v * t[:, None]; n = np.stack([v[:, 1], -v[:, 0]], 1) / np.sqrt(L)[:, None]
        return i, q, n, ((p[i] - q) * n).sum(1), d     # n leads off the road; signed distance: positive = on the pavement

PLANTS = ((5, 'roystonea|cocos|palm|areca|phoenix|caryota|borassus|coconut'), (2, 'delonix|tabebuia|handroanthus|spathodea|jacaranda|cassia|lagerstroemia|bauhinia|plumeria|butea|gulmohar'), (0, 'samanea|albizia|ficus|pongamia|millettia|enterolobium|banyan|peepal|ceiba|bombax|rain tree'), (1, 'mangifera|azadirachta|tamarindus|syzygium|artocarpus|swietenia|mango|neem|tamarind|jamun|jackfruit'), (3, 'peltophorum'), (6, 'grevillea|eucalyptus|silver oak'), (11, 'polyalthia|monoon|ashoka'), (8, 'pinus|araucaria|casuarina|cedrus'))      # as x_trees.py uses the models
def mapped(p, high, road, B):
    """Trees that somebody set on the map one by one, and mapped rows of them: exactly there. -> places, metres high (what the satellite saw there, else a guess), kinds (-1: by the quarter)."""
    import extra; X = extra.load(); nodes, ways, _ = osm(); q, h, k = [], [], []; dice = np.random.default_rng(77)
    for lon, lat, t in X.get('trees', ()):
        x, z = project(lon, lat)
        if not (I0 * T < x < I1 * T and J0 * T < z < J1 * T): continue
        s = t.get('sort', ''); q.append((x, z)); h.append(t.get('height') or 0); k.append(next((a for a, w in PLANTS if any(v in s for v in w.split('|'))), {'palm': 5, 'needleleaved': 8}.get(t.get('leaf_type'), -1)))
    n0 = len(q); rows = [np.stack(project(l[:, 0], l[:, 1]), 1) for l in X.get('rows', ())] + [l for _, _, l, t in ways if t.get('natural') == 'tree_row']; more = [project(x, z) for x, z, g in nodes if g.get('natural') == 'tree']; more += [LineString(l).interpolate(s).coords[0] for l in rows if len(l) > 1 for s in np.arange(1., LineString(l).length, 7.)]
    for x, z in more:
        if I0 * T < x < I1 * T and J0 * T < z < J1 * T: q.append((x, z)); h.append(0); k.append(-1)
    if not q: return np.zeros((0, 2)), np.zeros(0), np.zeros(0, int)
    q, h, k = np.array(q, float), np.array(h, float), np.array(k); near = STRtree(shapely.points(q)); a, b = near.query(shapely.points(q), 'dwithin', 2.); ok = np.ones(len(q), bool); ok[np.maximum(a, b)[a != b]] = False; q, h, k = q[ok], h[ok], k[ok]; i, d = STRtree(shapely.points(p)).query_nearest(shapely.points(q), max_distance=6, return_distance=True, all_matches=False); f = i[0][h[i[0]] == 0]; h[f] = high[i[1]][h[i[0]] == 0]; none = h == 0; h[none] = dice.uniform(5, 12, none.sum()); print('mapped trees', int((ok[:n0]).sum()), 'and', len(q) - int(ok[:n0].sum()), 'of rows and of Overture'); return q, h, k
def cleared():
    """Lots on which no tree of the city's list stands any more: building sites and gas stations, as x_sites.py and x_fuel.py laid them out for the last built city."""
    L = []; f = os.path.join(ROOT, 'public', 'sites', 'sites.json'); g = os.path.join(ROOT, 'public', 'fuel', 'fuel.json')
    if os.path.exists(f): L += [Polygon(np.reshape(b['lot'], (-1, 2))).buffer(0) for b in json.load(open(f))['big']]
    if os.path.exists(g): L += [Polygon(np.reshape(t[1:], (-1, 2)) / 100 + (b['x'], b['z'])) for b in json.load(open(g)) for t in b['t'] if t[0] != 2]
    return [p for p in L if p.is_valid and p.area > .01]
def setbacks(P, E):
    """How far from its end nodes each street leaves the crossing."""
    at = collections.defaultdict(list)
    for k, e in enumerate(E):
        if e['tunnel']: continue
        for n, q in ((e['a'], e['p']), (e['b'], e['p'][::-1])):
            l = np.cumsum(np.r_[0, np.hypot(*np.diff(q, axis=0).T)]); j = min(np.searchsorted(l, 8), len(q) - 1); d = q[j] - q[0]; at[n].append((k, d / (np.hypot(*d) or 1)))
    for n, v in at.items():
        for k, d in v:
            m = 0.
            for k2, d2 in v:
                if k2 == k: continue
                s = abs(d[0] * d2[1] - d[1] * d2[0]); w = max(E[k2]['wl'], E[k2]['wr'])
                if s > .35: m = max(m, min(w / s, 16))
            E[k]['sa' if E[k]['a'] == n else 'sb'] = m
    for e in E: e.setdefault('sa', 0.); e.setdefault('sb', 0.)
    return at

def fresh(P, E, n):
    """The streets of x_today.py, from number n on: they keep back from the others at a crossing; the others stand as they did."""
    keep = [(e['sa'], e['sb']) for e in E[:n]]
    for e in E: e.pop('sa', 0); e.pop('sb', 0)
    setbacks(P, E)
    for e, (a, b) in zip(E, keep): e['sa'], e['sb'] = a, b
def zones(bus, E):
    """Which spots lie in a bus stop: 21 m before the pole to 6.5 m past it, on its side of the street. The same choice of the street and the same rule as in src/features/cars/stops.ts."""
    own = [k for k, e in enumerate(E) if e['foot'] and not e['tunnel'] and e['c'] in (1, 2, 3, 4, 5, 6, 7)]; t = STRtree([LineString(E[k]['p']) for k in own]); Z = []; arcs = collections.defaultdict(list)
    for x, z, yaw in bus:
        f = np.array([np.sin(yaw), np.cos(yaw)]); best = None; top = 9
        for j in t.query(Point(x, z), 'dwithin', 26):
            e, l = E[own[j]], t.geometries[j]; s = l.project(Point(x, z)); a, b = (np.array(l.interpolate(min(max(s + v, 0), l.length)).coords[0]) for v in (-.3, .3)); d = (b - a) / (np.hypot(*(b - a)) or 1); o = (x, z) - np.array(l.interpolate(s).coords[0]); side = d[0] * o[1] - d[1] * o[0]; far = np.hypot(*o); back = far - (e['wr'] if side > 0 else e['wl'])
            if back > top or back < -1 or abs(far - abs(side)) > .5 or side <= 0 and e['ow'] or (f[0] * d[1] - f[1] * d[0]) * (1 if side > 0 else -1) < .8: continue
            top = back; best = (own[j] * 2 + (side <= 0), s, back)
        if best is None or any(abs(s - best[1]) < 30 for s in arcs[best[0]]): continue
        arcs[best[0]].append(best[1]); Z.append((x, z, *f, best[2]))
    Z = np.array(Z); tz = STRtree(shapely.points(Z[:, :2]))
    def inside(p):
        a, b = tz.query(shapely.points(p), 'dwithin', 27); d = p[a] - Z[b, :2]; f = Z[b, 2:4]; out = (d * f).sum(1); along = d[:, 1] * f[:, 0] - d[:, 0] * f[:, 1]; r = np.zeros(len(p), bool); r[a[(out > -.5) & (out < Z[b, 4] + 3.4) & (along > -21) & (along < 6.5)]] = True; return r
    return inside
def at_len(q, l, s):
    j = np.clip(np.searchsorted(l, s, 'right') - 1, 0, len(q) - 2); d = q[j+1] - q[j]; n = np.hypot(*d) or 1; return q[j] + d * ((s - l[j]) / n), d / n

def make():
    rng = np.random.default_rng(11); nodes, _, areas = osm(); P, E, _ = S.graph(); old = [e for e in E if not e['half']]; at = setbacks(P, old); fresh(P, E, len(old)); K = Kerbs(S.road()); B = STRtree([b['g'] for b in buildings() if not b['gone']]); cov = stage('covers', make_covers); land = S.land(); shapely.prepare(land)
    rt = STRtree(road_cells()); on = lambda tree, p, d=0: np.isin(np.arange(len(p)), tree.query(shapely.points(p), 'dwithin', d)[0] if d else tree.query(shapely.points(p), 'intersects')[0])
    # --- trees: every crown the satellite's canopy map shows (Meta and WRI, 1 m), of the kinds Bangalore plants
    q = np.load(os.path.join(os.environ.get('BLR_OV', '/home/user/ov'), 'trees.npy')).astype(float); kz = 111195.08; lon, lat = 77.5946 + q[:, 0] / (kz * np.cos(np.radians(12.9716))), 12.9716 - q[:, 1] / kz; p = np.stack(project(lon, lat), 1); high = q[:, 2]; k = shapely.contains_xy(land, p); p, high = p[k], high[k]
    MP, MH, MK = mapped(p, high, rt, B); s_ = K.near(MP, 9) if len(MP) else None; ok = np.ones(len(MP), bool)
    if len(MP):      # exactly there; only what our kerb (its place is worked out) has run over by up to 2.5 m steps back behind it, what lies deeper in a road or in a house goes
        i, q, n, s, d = s_; f = (s < .3) & (s > -2.5); MP[i[f]] = q[f] + n[f] * .6; ok &= ~on(B, MP, .1) & ~on(rt, MP) & ~on(STRtree(cov['water']), MP); print('of them moved to the kerb', int(f.sum()), 'in a road, a house or water', int((~ok).sum()))
    MP, MH, MK = MP[ok], MH[ok], MK[ok]
    inn = on(B, p); off = ~inn; p, high = p[off], high[off]; i, q, n, s, d = K.near(p, 9); fix = s < .5; deep = s < -5.5; p[i[fix]] = q[fix] + n[fix] * .75; ok = np.ones(len(p), bool); ok[i[deep]] = False; ok &= ~on(B, p, .35) & ~on(rt, p, .2) & ~on(STRtree([g for g in cov['water']]), p); p, high = p[ok], high[ok]
    a, b = STRtree(shapely.points(p)).query(shapely.points(p), 'dwithin', 3.2); ok = np.ones(len(p), bool); ok[np.maximum(a, b)[a != b]] = False; p, high = p[ok], high[ok]
    if len(MP): ok = ~on(STRtree(shapely.points(MP)), p, 4); print('others within 4 m of a mapped one, taken away', int((~ok).sum())); p, high = np.concatenate([MP, p[ok]]), np.concatenate([MH, high[ok]])
    street = np.zeros(len(p), bool); street[K.near(p, 4.5)[0]] = True; r0 = rng.random(len(p)); kind = LO.species(p, street, r0); kind[(high < 6) & (kind == 6)] = 9; kind[:len(MK)] = np.where(MK >= 0, MK, kind[:len(MK)])
    TP, TK, TS = [p], [kind], [np.clip((high - 2) * 2.6 + 4, 5, 40)]
    TP, TK, TS = np.concatenate(TP), np.concatenate(TK), np.concatenate(TS); path = STRtree(cov['path']); over = STRtree([LineString(e['p']).buffer(max(e['wl'], e['wr']) + 1.2, cap_style='flat') for e in E if e['bridge'] and not e['tunnel']]); ok = ~on(path, TP, .3); ok[:len(MK)] = True; ok &= ~on(over, TP);      # nor through a deck
    if len(ls := cleared()): lots = on(STRtree(ls), TP, .3); ok &= ~lots; print('trees on building sites and gas stations, taken away', int(lots.sum()))
    TP, TK, TS = TP[ok], TK[ok], TS[ok]; print('trees', len(TP), collections.Counter(TREES[k] for k in TK))
    # --- signs and signals: one for every way into a crossing
    pr = []; add = lambda k, x, z, yaw, v=0: pr.append((k, x, z, yaw, v)); xy = lambda f: np.array([project(x, z) for x, z, g in nodes if f(g)]).reshape(-1, 2)
    sig, stp = STRtree(shapely.points(xy(lambda g: g.get('highway') == 'traffic_signals'))), STRtree(shapely.points(xy(lambda g: g.get('highway') == 'stop'))); deg = np.array([len({k for k, _ in at.get(n, [])}) for n in range(len(P))]); ctl = np.zeros(len(P), np.uint8)
    pp = shapely.points(P); ctl[np.unique(stp.query(pp, 'dwithin', 16)[0])] = 1; ctl[np.unique(sig.query(pp, 'dwithin', 16)[0])] = 2; ctl[deg < 3] = 0; busy = []
    for k, e in enumerate(E):
        if e['bridge'] or e['tunnel'] or e['c'] in (0, 13) or e['half']: continue
        l = np.cumsum(np.r_[0, np.hypot(*np.diff(e['p'], axis=0).T)])
        for end in (1, 0):       # coming to b along the line, and to a against it
            if end == 0 and e['ow']: continue
            c = ctl[e['b'] if end else e['a']]
            if c != 2: continue        # hardly a stop sign in the city
            sb = (e['sb'] if end else e['sa']) + 2.6; 
            if sb > l[-1] - 2: continue
            q, d = at_len(e['p'], l, l[-1] - sb if end else sb); d = d if end else -d; w = e['wr'] if end else e['wl']; r = np.array([-d[1], d[0]]); s = q + r * (w + .65); add(0 if c == 2 else 1, s[0], s[1], np.arctan2(d[0], d[1])); busy.append(s)
            if c == 2: f = (P[e['b']] if end else P[e['a']]) + d * (sb - .6) + r * (w + .65); add(0, f[0], f[1], np.arctan2(d[0], d[1]), 1)
    # --- things the map knows, set on the pavement
    for k, f in ((4, lambda g: g.get('amenity') == 'bench'), (5, lambda g: g.get('amenity') == 'post_box'), (6, lambda g: g.get('amenity') == 'waste_basket'), (7, lambda g: g.get('highway') == 'bus_stop'), (10, lambda g: g.get('amenity') == 'bicycle_parking'), (11, lambda g: g.get('man_made') == 'street_cabinet'), (13, lambda g: g.get('amenity') == 'drinking_water')):
        p = xy(f); i, q, n, s, d = K.near(p, 9); yaw = rng.uniform(0, 6.28, len(p)); yaw[i] = np.arctan2(-n[:, 0], -n[:, 1]); mv = (s < .55) | (np.isin(i, np.flatnonzero(on(B, p, .3)))); p[i[mv]] = q[mv] + n[mv] * (.8 if k != 7 else 1.3); keep = ~on(B, p, .15) & ~on(rt, p)
        for a, y in zip(p[keep], yaw[keep]): add(k, a[0], a[1], y)
    middles(E)
    # --- poles with lamps, cars at the kerb
    hyd = [(x, z) for k, x, z, *_ in pr if k == 3]; cars = []; keepoff = STRtree(shapely.points(np.array(hyd + [(x, z) for k, x, z, *_ in pr if k == 7])))
    # garages' drives, from the last built city (x_drives.mjs): nobody parks in front of them
    dv = np.fromfile(f, np.float32).reshape(-1, 3) if os.path.exists(f := os.path.join(RAWA, 'drives.bin')) else np.zeros((0, 3), np.float32); vt = STRtree(shapely.points(dv[:, :2].astype(float)))
    rng = np.random.default_rng(21)       # where the dice stood in the city of December 21: whatever changes in the parks, the cars at the kerb are dealt as they were
    for ke, e in enumerate(E):
        if e['bridge'] or e['tunnel'] or e['c'] in (0, 8, 13) or e['half']: continue
        q = e['p']; l = np.cumsum(np.r_[0, np.hypot(*np.diff(q, axis=0).T)]); L = l[-1]; a, b = e['sa'] + 5.5, L - e['sb'] - 5.5; spare = e['wl'] + e['wr'] - e['lanes'] * 3.0 - (1.7 if e['bike'] else 0) - (3 if e['rail'] == 1 and e['lanes'] < 3 else 0)
        if b - a > 8 and True:
            for x, z, y, v in poles(e, q, l, a, b): add(2, x, z, y, v)
            if e['c'] == 1: continue
            sides = [g for g in (1, -1) if e['ow'] or (e['wr'] if g > 0 else e['wl']) >= 3.9][:2 if spare >= 3.8 else 1 if spare >= 1.9 else 0]      # the same rule as graph.kerb(): half a street of 2 m is a lane, not a place to park
            for sg in sides:
                w = e['wr'] if sg > 0 else e['wl']; s = a + rng.uniform(1.5, 4); line = LineString(q); shut = []
                for v in vt.query(line, 'dwithin', w + 1.5) if len(dv) else ():
                    t = line.project(vt.geometries[v]); c, d = at_len(q, l, t); m = ((dv[v, 1] - c[1]) * d[0] - (dv[v, 0] - c[0]) * d[1]) * sg
                    if abs(m - w) < 1.6: shut.append((t - dv[v, 2] - 2.35, t + dv[v, 2] + 2.35))
                shut.sort(); u = 0
                while s < b - 2.5:
                    while u < len(shut) and shut[u][1] <= s: u += 1
                    if u < len(shut) and shut[u][0] < s: s = shut[u][1] + rng.uniform(.01, .3); continue
                    if rng.random() < .76:
                        c, d = at_len(q, l, s); r = np.array([-d[1], d[0]]); h = d if sg > 0 or e['ow'] else -d; c = c + r * sg * (w - 1.08 + rng.normal(0, .06)); cars.append((c[0], c[1], np.arctan2(h[0], h[1]) + rng.normal(0, .012), rng.integers(256), ke, r[0] * sg, r[1] * sg))
                    s += rng.uniform(5.5, 6.4) + (3.2 if rng.random() < .16 else 0)
    cars = np.array(cars); ok = ~on(keepoff, cars[:, :2], 3.6) & on(rt, cars[:, :2]) & ~on(rt, cars[:, :2] + cars[:, 5:7] * 1.5) & ~on(STRtree(shapely.points(cars[:, :2])), cars[:, :2] + 1e5)
    # no car stands where another street, or the other half of a divided one, has its lane
    nr = [k for k, e in enumerate(E) if not (e['bridge'] or e['tunnel']) and e['c'] != 0]; lt = STRtree([LineString(E[k]['p']) for k in nr]); ci, li = lt.query(shapely.points(cars[:, :2]), 'dwithin', 6.); own = cars[:, 4].astype(int)
    for c, j in zip(ci, li):
        k = nr[j]; e = E[k]
        if k == own[c] or {e['a'], e['b']} & {E[own[c]]['a'], E[own[c]]['b']} and e['name'] == E[own[c]]['name'] and e['ow'] == E[own[c]]['ow']: continue
        l = lt.geometries[j]; t = l.project(Point(*cars[c, :2])); a0, b0 = l.interpolate(max(0, t - .5)), l.interpolate(min(l.length, t + .5)); f = (b0.x - a0.x, b0.y - a0.y); o = cars[c, :2] - np.array(l.interpolate(t).coords[0]); right = -f[1] * o[0] + f[0] * o[1] > 0; w = e['wr'] if right else e['wl']
        if np.hypot(*o) < (1.6 + max(-.6, min(.45 * w, w - 2.8)) if right or not e['ow'] else 1.9): ok[c] = False
    was = int(ok.sum()); ok &= ~zones([(x, z, yaw) for k, x, z, yaw, _ in pr if k == 7], E)(cars[:, :2]); print('parked in bus stops, taken away', was - int(ok.sum())); shut = np.array([e['shut'] or e['c'] == 12 for e in E]); ok &= ~shut[cars[:, 4].astype(int)]
    # two streets may have put cars on the same spot
    ct = STRtree(shapely.points(cars[:, :2])); a, b = ct.query(shapely.points(cars[:, :2]), 'dwithin', 4.4); ok[np.maximum(a, b)[a != b]] = False; cars = cars[ok]; sb = STRtree(shapely.points(np.array(busy))); cars = cars[~on(sb, cars[:, :2], 3.2)]; cars = cars[:]     # the last: a free view where every ride begins (START in features/journey)
    # --- two-wheelers parked in rows, nose to the shops: many where there are many shops, a few before every house
    r9 = np.random.default_rng(99); bl = [b for b in buildings() if not b['gone'] and b['use'] not in (9, 11)]; want = []
    for b in bl:
        c = b['g'].centroid; m = {0: .55, 1: 1.2, 2: 2.5, 3: 2.2, 4: 1.5, 5: 1, 6: 2.5, 7: 2, 8: 1, 10: 5}.get(b['use'], .5) + (1.2 if b['trade'] else 0)
        for _ in range(r9.poisson(m * .8)): want.append((c.x + r9.normal(0, 7), c.y + r9.normal(0, 7), b['trade'] > 0))
    want = np.array(want); i, q, n, s, d = K.near(want[:, :2], 26)
    for a, m, v in zip(q, n, want[i, 2]):
        t9 = np.array([-m[1], m[0]]); lean = r9.normal(0, .12); y9 = np.arctan2(m[0], m[1]) + lean; far9 = r9.uniform(1.0, 1.5) if r9.random() < .7 else -r9.uniform(.9, 1.2)
        for j in range(1 + min(int(r9.geometric(.42 if v else .7)) - 1, 8)):
            c = a + m * far9 + t9 * (j * .78 + r9.normal(0, .05)); c1 = c[None]
            if not on(B, c1, .95)[0]: add(9, c[0], c[1], y9 + r9.normal(0, .1), int(r9.integers(256)))
    # nothing stands in the road, in a wall or in another thing. Signals, stops and lamps at skewed crossings go back to the kerb
    pr = np.array(pr); f = np.flatnonzero((pr[:, 0] < 3) & (pr[:, 4] != 2) & on(rt, pr[:, 1:3])); p = pr[f, 1:3].copy(); i, q, n, s, d = K.near(p, 16); p[i] = q + n * .65; lost = on(rt, p); pr[f, 1:3] = p; pr = np.delete(pr, f[lost], 0); print('moved out of the road', len(f), 'dropped', int(lost.sum())); xz = pr[:, 1:3]; bad = on(B, xz, .1); a, b = STRtree(shapely.points(xz)).query(shapely.points(xz), 'dwithin', .55); bad[np.maximum(a, b)[a != b]] = True; stops = pr[pr[:, 0] == 7]; bad |= (pr[:, 0] == 9) & on(STRtree(shapely.points(stops[:, 1:3] - .5 * np.stack([np.sin(stops[:, 3]), np.cos(stops[:, 3])], 1))), xz, 3.0); pr = pr[~bad]; pr = pr[~((pr[:, 0] == 9) & on(STRtree(shapely.points(MP)), pr[:, 1:3], .75))] if len(MP) else pr; near = on(STRtree(shapely.points(pr[:, 1:3])), TP, .7); TP, TK, TS = TP[~near], TK[~near], TS[~near]
    from x_trees import add_trees
    shop = [b['g'] for b in bl if b['trade'] or b['use'] in (2, 3)]; tp, tk, ts = add_trees(E, B, STRtree(shop), rt, TP, pr[pr[:, 0] != 9][:, 1:3]); TP, TK, TS = np.concatenate([TP, tp]), np.concatenate([TK, tk]), np.concatenate([TS, ts])
    print('cars', len(cars), 'props', {PROPS[int(k)]: v for k, v in collections.Counter(pr[:, 0]).items()}); return dict(trees=(TP, TK, TS), props=pr, cars=cars, ctl=ctl, setb=[(e['sa'], e['sb']) for e in E])
def poles(e, q, l, a, b):
    """The electricity poles of a street, all on one side, about 30 m apart: the lamp hangs on them. A divided road has tall lamps in its middle instead (v = 2 twin, on one half only; 3: a single tall one at the kerb)."""
    m, d = at_len(q, l, l[-1] / 2); way = 1 if (d[0] + d[1] * .013) >= 0 else -1; other = MIDDLE.get(id(e)); wide = e['c'] == 1 or e['c'] == 2 and e['ow']; out = 0
    if other is not None:
        for s in np.arange(a + 4, b, 33) if way > 0 else ():
            c, d = at_len(q, l, s); r = np.array([-d[1], d[0]]); j = other.query_nearest(Point(*(c - r * (e['wl'] + 1))), max_distance=26)
            if not len(j): continue
            g = other.geometries[j[0]]; o = np.array(g.interpolate(g.project(Point(*c))).coords[0]); gap = np.dot(c - o, r) - e['wl'] - OWNW[g.wkb]
            if .5 < gap < 14: p = c - r * (e['wl'] + gap / 2); yield p[0], p[1], np.arctan2(r[0], r[1]), 2
        if e['c'] < 3: return
        out = 1
    if e['c'] == 1 and not e['ow']: return
    side = 1 if e['ow'] and (out or e['c'] < 5) else way * (1 if e.get('map', e['name']) == '' or zlib.crc32(e.get('map', e['name']).encode()) & 1 else -1); step = 32 if wide else 29
    for s in np.arange(a + 1.5 + (hash_xy(q[0] if way > 0 else q[-1]) % 5), b, step):
        c, d = at_len(q, l, s if way > 0 else a + b - s); r = np.array([-d[1], d[0]]); sg = side; c = c + r * sg * ((e['wr'] if sg > 0 else e['wl']) + .5); yield c[0], c[1], np.arctan2(-r[0] * sg, -r[1] * sg), 3 if wide else int(e['c'] in (2, 3, 4))
hash_xy = lambda p: int(abs(p[0]) * 7 + abs(p[1]) * 13)
MIDDLE, OWNW = {}, {}
def middles(E):
    """For every half of a divided road the lines of the other halves that run against it close by on its inner side."""
    own = [e for e in E if e['ow'] and e['c'] in (1, 2, 3, 4) and not e['bridge'] and not e['tunnel'] and not e['half']]; g = [LineString(e['p']) for e in own]; t = STRtree(g)
    for e, k in zip(own, g):
        OWNW[k.wkb] = e['wl']; m = k.interpolate(.5, normalized=True); l = np.cumsum(np.r_[0, np.hypot(*np.diff(e['p'], axis=0).T)]); c, d = at_len(e['p'], l, l[-1] / 2); r = np.array([-d[1], d[0]]); hit = []
        for j in t.query(k, 'dwithin', 24):
            if own[j] is e: continue
            h = g[j]; s = h.project(m); u = np.array(h.interpolate(min(s + 1, h.length)).coords[0]) - np.array(h.interpolate(max(s - 1, 0)).coords[0]); u /= np.hypot(*u) or 1; o = np.array(h.interpolate(s).coords[0]) - c
            if u @ d < -.8 and np.dot(o, r) < -4 and abs(o @ d) < 12: hit.append(h)
        if hit: MIDDLE[id(e)] = STRtree(hit)
things = lambda: stage('things', make)
if __name__ == '__main__': things()
