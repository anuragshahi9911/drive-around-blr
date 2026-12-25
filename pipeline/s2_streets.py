"""Stage 2: land, parcels, the street graph with measured widths, the road surface, bridges."""
import collections, re
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Polygon, box, Point
from shapely.ops import polygonize, substring, unary_union
from common import *
from s1_read import osm, dem, H_at
BOX = box(I0*T, J0*T, I1*T, J1*T)
CLS = ['motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','busway','service','cycleway','path','pedestrian','motorway_link']
DRIVE = {'trunk':1,'primary':2,'secondary':3,'tertiary':4,'residential':5,'unclassified':6,'living_street':7,'busway':8,'motorway':1,'motorway_link':13,'trunk_link':13,'primary_link':3,'secondary_link':4,'tertiary_link':5,'residential_link':5,'closed':12,'alley':9}      # the last two: x_today.py
num = lambda s, d: float(m.group()) if s and (m := re.search(r'\d+(\.\d+)?', s)) else d

def make_land(): return BOX      # no coast: all of it is land
def make_parcels():
    """The city keeps no open list of plots: a plot is what lies around a house (1.6 m), taken together where houses share walls or yards."""
    G = [g for _, g, t in osm()[2] if 'building' in t and t['building'] != 'roof' and g.area > 14]; b = shapely.union_all(shapely.simplify(shapely.buffer(np.array(G, object), 1.6, quad_segs=1, join_style='mitre'), .1), grid_size=.01); L = [LineString(p).buffer(2.2) for _, _, p, t in osm()[1] if t.get('highway') in DRIVE]
    b = b.difference(shapely.union_all(L)); out = [(str(k), p, '') for k, p in enumerate(b.geoms) if p.area > 14]; print('plots', len(out)); return out
# Streets whose layout is known to anyone who drives there: half the carriageway in metres (one direction where the map draws two lines), lanes, pavement. By name and box (lon, lat).
KNOWN = [('27th Main Road', (77.645, 12.900, 77.6565, 12.921), 7.2, 4, 2.4), ('24th Main Road', None, 5.4, 2, 1.6), ('19th Main Road', None, 5.6, 2, 1.8), ('14th Main Road', None, 7.0, 4, 2.0), ('17th Cross Road', None, 5.4, 2, 1.6), ('5th Main Road', None, 5.2, 2, 1.6), ('9th Main Road', (77.63, 12.905, 77.656, 12.92), 5.4, 2, 1.8), ('Green Glen Layout', None, 4.6, 2, 1.2)]
CAP = {1: (5.8, 5.8), 2: (5.4, 7.0), 3: (4.6, 6.6), 4: (3.6, 5.0), 5: (2.6, 3.7), 6: (2.4, 3.5), 7: (2.0, 2.8), 13: (3.0, 3.6)}      # half the width of the asphalt, at least and at most
def lanes_of(t, c, ow):
    if t.get('lanes'): return int(min(max(num(t['lanes'], 2), 1), 6))
    return {1: 3, 2: 3 if ow else 4, 3: 2 if ow else 4, 4: 2, 13: 1}.get(c, 1 if ow else 2)
def solid(areas):
    """Outlines of what stands on the ground: a street may not be wider than the houses leave it."""
    return [g for _, g, t in areas if t.get('building', 'no') not in ('no', 'roof', 'carport') and g.area > 12 and t.get('location') != 'underground' and not str(t.get('layer', '')).startswith('-') and num(t.get('min_height'), 0) < 3 and not num(t.get('building:min_level'), 0)]

def fit(e, E, old, deg):
    """Width of a street of x_today.py. So narrow, or with so many lanes, that by the rule of graph.kerb() nobody parks there. An end without a joint stops at the kerb of the street it comes to."""
    e['wl'] = e['wr'] = e['half']; e['sw'] = 2.4 if e['c'] == 12 else 1.2; e['bike'] = int(e['c'] == 12 and e['wheels'])
    while 2 * e['half'] - e['lanes'] * 3 - 1.7 * e['bike'] >= 1.85: e['lanes'] += 1
    l = LineString(e['p']); cut = [0., 0.]
    for k, n in enumerate((e['a'], e['b'])):
        if deg[n] > 1: continue
        at = Point(e['p'][-k]); near = shapely.unary_union([o.buffer(max(f['wl'], f['wr']) - .4) for o, f in zip(old, E) if o.distance(at) < 1])
        while not near.is_empty and cut[k] < l.length * .4 and near.contains(l.interpolate(l.length - cut[k] if k else cut[k])): cut[k] += .25
    l = substring(l, cut[0], l.length - cut[1]); e['p'] = np.asarray(l.coords); e['len'] = l.length

def twins(E):
    """A bridge listed twice is hidden once (as a tunnel: no traffic, no picture). A long one that the roads do not have is a deck to look at, not to ride."""
    T = STRtree([LineString(e['p']) for e in E if not e.get('twin')]); n = 0
    for e in E:
        if not e.get('twin'): continue
        l = LineString(e['p']); e['foot'] = False; hid = l.length < 60 or any(len(T.query(l.interpolate(f, normalized=True), 'dwithin', 2.)) for f in (.3, .5, .7)) and l.length < 700; e['tunnel'] = bool(hid); e['layer'] = e['layer'] or 1; n += hid
    print('bridges listed twice', n)

def make_graph():
    nodes, ways, areas = osm(); parcels = stage('parcels', make_parcels)
    use = collections.Counter(); W = []
    for id, ids, pts, t in ways:
        h = t.get('highway')
        if h not in DRIVE or t.get('area') == 'yes': continue
        if id >= 10 ** 6: t = {**t, 'twin': '1'}      # bridges that Overture lists a second time among the structures: they keep their number, but only those with no road of their own are built (twins())
        W.append((ids, pts, t, DRIVE[h]))
        for i in ids: use[i] += 1
        use[ids[0]] += 1; use[ids[-1]] += 1
    E = []; N = {}
    def node(i, p):
        if i not in N: N[i] = (len(N), p)
        return N[i][0]
    for ids, pts, t, c in W:
        s = 0
        for k in range(1, len(ids)):
            if use[ids[k]] > 1 or k == len(ids) - 1:
                P = pts[s:k+1]
                if np.hypot(*(P[1:] - P[:-1]).T).sum() > .5:
                    t = dict(t); ow = {'yes': 1, '1': 1, '-1': -1}.get(t.get('oneway'), 1 if c == 0 or t.get('junction') == 'roundabout' else 0)
                    if ow == -1: P = P[::-1]
                    a, b = (ids[s], ids[k]) if ow != -1 else (ids[k], ids[s])
                    lanes = lanes_of(t, c, ow)
                    cy = {v for k2, v in t.items() if k2.startswith('cycleway') and ':' not in k2[9:].replace(':right', '').replace(':left', '').replace(':both', '')}
                    bike = 2 if cy & {'track', 'separate'} else 1 if cy & {'lane'} else 0
                    lay = num(t.get('layer'), 0) * (-1 if t.get('layer', '').startswith('-') else 1); up = c == 8 and lay > 0 and t.get('bridge', 'no') in ('no', '')      # the bus deck on the second floor of the Transit Center: not a street
                    E.append(dict(a=node(a, P[0]), b=node(b, P[-1]), p=np.asarray(P), name=t.get('name', ''), c=c, ow=abs(ow), lanes=max(1, lanes), bike=bike,
                        bridge=t.get('bridge', 'no') not in ('no', ''), tunnel=False, twin=bool(t.get('twin')), layer=lay, foot=True, lit=1, width=num(t.get('width'), 0), under=t.get('tunnel') == 'building_passage' or t.get('covered', 'no') != 'no',
                        half=num(t.get('half'), 0), wheels=t.get('wheels') != 'no', shut=t.get('motor_vehicle') == 'no' or t.get('name') == 'Market Street' and t.get('motor_vehicle') == 'destination', slow=t.get('highway') == 'residential' and t.get('motor_vehicle') == 'destination'))      # half: known width, streets of x_today.py; wheels: bicycles go there; shut: nobody parks there
                s = k
    # measure how far the parcels stand from the centre line on both sides, and any parallel street in between
    pt = STRtree([p for _, p, _ in parcels]); old = [LineString(e['p']) for e in E if not e['half']]; lt = STRtree(old); rays, who = [], []      # those of x_today.py come last and do not push the others aside
    for i, e in enumerate(E):
        l = LineString(e['p']); n = max(1, int(l.length // 12)); e['len'] = l.length
        if e['half']: continue
        for k in range(n):
            d = l.length * (k + .5) / n; a, b = l.interpolate(max(0, d - 1)), l.interpolate(min(l.length, d + 1)); dx, dz = b.x - a.x, b.y - a.y; q = np.hypot(dx, dz) or 1; dx /= q; dz /= q; m = l.interpolate(d)
            for side, (nx, nz) in enumerate(((dz, -dx), (-dz, dx))): rays.append(LineString([(m.x, m.y), (m.x + nx * 32, m.y + nz * 32)])); who.append((i, side))   # side 0 = left of travel
    R = np.array(rays, object); print('rays', len(R))
    def first(tree, geoms, skip=None):
        r, g = tree.query(R, 'intersects')
        if skip is not None: k = np.array([skip(who[a][0], b) for a, b in zip(r, g)]); r, g = r[k], g[k]
        d = shapely.distance(shapely.get_point(R[r], 0), shapely.intersection(R[r], np.array(geoms, object)[g])); o = np.full(len(R), np.inf); np.minimum.at(o, r, d); return o
    dp = first(pt, [p for _, p, _ in parcels]); share = lambda i, j: i != j and not ({E[i]['a'], E[i]['b']} & {E[j]['a'], E[j]['b']}) and E[i]['bridge'] == E[j]['bridge'] and not E[j]['tunnel']
    dl = first(lt, old, share); acc = collections.defaultdict(list)
    hs = solid(areas); dh = first(STRtree(hs), hs); dh[dh < 1] = np.inf       # nearer than that: the street runs through the house
    for (i, s), a, b, c in zip(who, dp, dl, dh): acc[i, s].append((a, b, c))
    deg = collections.Counter(n for e in E for n in (e['a'], e['b']))
    xs, ys = [6, 9, 12, 15, 18, 21, 25, 30, 38, 60], [.9, 1.4, 2.1, 3.0, 3.9, 4.5, 4.9, 5.2, 6.5, 6.5]
    for i, e in enumerate(E):
        if e['half']: fit(e, E, old, deg); continue
        lane = (e['lanes'] * 3.3 + (0 if e['c'] in (0, 1, 13) else (4.4 if not e['ow'] else 2.4)) + (1.8 if e['bike'] else 0)) / 2; half = []; row = []
        for s in (0, 1):
            v = np.array(acc[i, s]); a = v[:, 0]; a = a[(a > 1.2)]; row.append(np.median(a) if len(a) >= max(1, len(v) * .4) else np.inf); half.append(np.median(v[:, 1]))
        lo, hi = CAP[e['c']]; w = []; row = [v if np.isfinite(v) and v < 26 else 99. for v in row]; mid = e['p'][len(e['p']) // 2]; lon, lat = unproject(*mid); known = next((q for q in KNOWN if q[0] == e['name'] and (q[1] is None or q[1][0] < lon < q[1][2] and q[1][1] < lat < q[1][3])), None)
        if known: hi = lo = known[2] / (1 if not e['ow'] else 1.25); e['lanes'] = known[3] if not e['ow'] else max(2, known[3] // 2)
        for s in (0, 1):
            x = min(max(row[s] - 1.1, lo), hi) if row[s] < 90 else (lo + hi) / 2
            if e['width'] and 3 < e['width'] < 30: x = e['width'] / 2
            if e['bridge']: x = e['lanes'] * 1.7 + .5
            elif np.isfinite(half[s]) and half[s] < 31: x = min(x, max(half[s] - 1.0, 2.4))      # the other half of a divided road: leave its median
            wall = np.percentile(np.minimum(np.array(acc[i, s])[:, 2], 99), 12, method='lower') - .7 if not e['bridge'] and not e['under'] else 99
            w.append(float(np.clip(x, 1.6, max(wall, 1.6))))
        free = min(min(row) - max(w), 9); e['wl'], e['wr'], e['sw'] = w[0], w[1], float(known[4] if known else np.clip(free * .8, .8, {1: 2.6, 2: 2.4, 3: 2.2, 4: 1.7, 13: .8}.get(e['c'], 1.2)))
        if not e['ow'] and e['c'] in (5, 6, 7): e['lanes'] = 2 if w[0] + w[1] > 5 else 1
    # rails in the street: 1 light rail / streetcar, 2 cable car
    rail = []; _ = [(LineString(p), 2 if (t.get('cable_car') or 'cable' in (t.get('name', '') + t.get('operator', '') + t.get('note', '')).lower() or t.get('gauge') == '1067') else 1) for _, _, p, t in ways if t.get('railway') in ('tram', 'light_rail') and t.get('tunnel', 'no') == 'no']
    rt = STRtree([r for r, _ in rail]); mids = shapely.points([LineString(e['p']).interpolate(.5, normalized=True).coords[0] for e in E])
    for e in E: e['rail'] = 0
    for e in E:
        if e['slow']: e['c'] = 6      # Slow Streets: residents only. Fewer and slower cars (features/cars), the wires stay
    P = np.zeros((len(N), 2)); 
    twins(E)
    for k, p in N.values(): P[k] = p
    print('graph', len(P), 'nodes', len(E), 'edges', collections.Counter(CLS[e['c']] for e in E), 'rail', collections.Counter(e['rail'] for e in E)); return P, E, rail

def cut(g, size=96):
    """One big surface as many small ones: halved again and again. Whatever asks what lies where is a hundred times faster with them."""
    if g.is_empty: return []
    x0, z0, x1, z1 = g.bounds
    if x1 - x0 <= size and z1 - z0 <= size: return [g]
    if x1 - x0 > z1 - z0: m = (x0 + x1) / 2; a, b = (x0 - 1, z0 - 1, m, z1 + 1), (m, z0 - 1, x1 + 1, z1 + 1)
    else: m = (z0 + z1) / 2; a, b = (x0 - 1, z0 - 1, x1 + 1, m), (x0 - 1, m, x1 + 1, z1 + 1)
    return cut(g.intersection(shapely.box(*a)), size) + cut(g.intersection(shapely.box(*b)), size)
def make_road():
    P, E, _ = stage('graph', make_graph); parts = []; at = collections.defaultdict(list)
    for e in E:
        if e['bridge'] or e['tunnel'] or e['c'] == 0 and e['layer'] > 0: continue
        l = LineString(e['p']); at[e['a']].append(min(e['wl'], e['wr'])); at[e['b']].append(min(e['wl'], e['wr']))
        # single_sided: positive is left of the line in a y-up plane; our z points down the page, so left and right swap
        # in short overlapping pieces: a strip along a street that comes back to itself would fill the whole block inside
        for q in ([e['p']] if len(e['p']) < 7 and e['len'] < 90 else [e['p'][k:k + 4] for k in range(0, max(1, len(e['p']) - 2), 2)]): c = LineString(q); parts += [c.buffer(-e['wl'], single_sided=True, join_style='mitre', mitre_limit=1.5), c.buffer(e['wr'], single_sided=True, join_style='mitre', mitre_limit=1.5)]
        if len(e['p']) > 2: parts.append(LineString(e['p'][1:-1]).buffer(min(e['wl'], e['wr']), quad_segs=6) if len(e['p']) > 3 else Point(e['p'][1]).buffer(min(e['wl'], e['wr']), quad_segs=6))
    parts += [Point(P[n]).buffer(min(w), quad_segs=6) for n, w in at.items() if len(w) > 1]
    raw = unary_union([p for p in parts if not p.is_empty]).buffer(.05).buffer(-.05); full = raw.buffer(3.2, quad_segs=5).buffer(-3.2, quad_segs=5)
    # rounding the corners also swallows medians: give those back
    lost = [g for g in getattr(full.difference(raw), 'geoms', []) if g.area > 14]; med = [m for g in lost for m in getattr(g.buffer(-.55).buffer(.5, quad_segs=3), 'geoms', [g.buffer(-.55).buffer(.5, quad_segs=3)]) if m.area > 10]
    full = full.difference(unary_union(med)).simplify(.04)
    # no house may stand in the street: the kerb goes round its corner, as long as a way through is left
    hs = np.array(solid(osm()[2]), object); C = np.array(cut(full), object); a, b = STRtree(C).query(hs, 'intersects'); hit = list(hs[np.bincount(a, shapely.area(shapely.intersection(hs[a], C[b])), len(hs)) > .1])
    keep = unary_union([LineString(e['p']).buffer(max(e['wl'], e['wr']) if e['under'] else min(e['wl'], e['wr'], 1.9), quad_segs=3) for e in E if not (e['bridge'] or e['tunnel'] or e['c'] == 0 and e['layer'] > 0)])
    full = full.difference(unary_union([g.buffer(.7, join_style='mitre') for g in hit]).difference(keep)).buffer(-.5, quad_segs=3).buffer(.5, quad_segs=3).simplify(.04); full = unary_union([g for g in getattr(full, 'geoms', [full]) if g.area > 25]); print('houses at the kerb', len(hit))
    # where the map lets a street end a step before its bridge, the last bit of road reaches over the water
    land = stage('land', make_land); shapely.prepare(land); lip = [LineString(e['p']).buffer(max(e['wl'], e['wr'])) for e in E if not e['bridge'] and not e['tunnel'] and not land.contains(l := LineString(e['p'])) and l.difference(land).length < 4 and l.difference(land).within(BOX.buffer(-9))]
    full = full.intersection(unary_union([land, *lip])); print('road km2', full.area / 1e6, 'medians', len(med)); return full

def make_decks():
    """Height along every bridge edge, relaxed so that ends meet the ground and spans clear what is below."""
    P, E, _ = stage('graph', make_graph); H = dem(); G = H_at(H, P[:, 0], P[:, 1]); br = [e for e in E if e['bridge'] and not e['tunnel']]
    touch = collections.defaultdict(set); 
    for e in E:
        for n in (e['a'], e['b']): touch[n].add(e['bridge'])
    ns = sorted({n for e in br for n in (e['a'], e['b'])}); fixed = {n for n in ns if False in touch[n]}
    ground = [LineString(e['p']) for e in E if not e['bridge'] and not e['tunnel']]; gt = STRtree(ground); low = {}
    for n in ns:
        under = len(gt.query(Point(P[n]), 'dwithin', 9)) > 0; low[n] = max(G[n], SEA) + (6.2 if under else 3.5)
    gg = [e for e in br if 'Golden Gate Bridge' in e['name']]; bay = [e for e in br if 'Bay Bridge' in e['name']]
    for e in gg:
        for n in (e['a'], e['b']):
            if G[n] < 45: low[n] = 74.
    for e in bay:
        for n in (e['a'], e['b']):
            if G[n] < 3: low[n] = 58.
    y = {n: G[n] if n in fixed else max(low[n], G[n]) for n in ns}; nb = collections.defaultdict(list)
    for e in br: w = 1 / max(e['len'], 2); nb[e['a']].append((e['b'], w)); nb[e['b']].append((e['a'], w))
    for _ in range(3000):
        for n in ns:
            if n not in fixed: y[n] = max(sum(y[m] * w for m, w in nb[n]) / sum(w for _, w in nb[n]), low[n])
    for e in br: e['ya'], e['yb'] = float(y[e['a']]), float(y[e['b']])
    print('decks', len(br)); return [(e['a'], e['b'], e['ya'], e['yb']) for e in br]
def named(g):
    """More street names than the map has (names.py): e['name'] to show, e['map'] what the map says, e['sure']."""
    import names; names.apply(g[1], project); return g
land = lambda: stage('land', make_land); parcels = lambda: stage('parcels', make_parcels); graph = lambda: named(stage('graph', make_graph)); road = lambda: stage('road', make_road); decks = lambda: stage('decks', make_decks)
if __name__ == '__main__': land(); graph(); road(); decks()
