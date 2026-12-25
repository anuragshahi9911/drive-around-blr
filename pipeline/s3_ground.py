"""Stage 3: what the ground is made of, tile by tile, cut along the height grid so that it lies on it exactly."""
import multiprocessing as mp
import numpy as np, shapely, mapbox_earcut as earcut
from shapely import STRtree
from shapely.geometry import box, Polygon, LineString
from shapely.ops import unary_union, linemerge
from common import *
from s1_read import osm, dem
import s2_streets as S
# Classes, painted in this order: the first that covers a spot has it.
CLASSES = ['road', 'walk', 'yard', 'grass', 'path', 'sand', 'wood', 'pitch', 'plaza', 'service', 'water']
ORDER = ['road', 'water', 'path', 'walk', 'pitch', 'sand', 'service', 'plaza', 'wood', 'grass', 'yard']
Q = 65535 / T
PAVED = {'Union Square', 'Embarcadero Plaza', 'Harvey Milk Plaza', 'Harry Bridges Plaza', 'Japan Town Peace Plaza', 'Mendell Plaza', '50 Beale Street Plaza', 'Mission Valencia Plaza', 'Dogpatch Arts Plaza', 'Waterfront Plaza'}

def aloft(t):
    """Parks and gardens on roofs are no ground: Salesforce Park lay on Natoma Street."""
    return t.get('name') == 'Rooftop Park' or t.get('location') in ('roof', 'rooftop') or max(S.num(t.get('level'), 0), 0) >= 2 and not str(t.get('level', '')).startswith('-')
def make_covers():
    _, ways, areas = osm(); land, road = S.land(), S.road(); c = {k: [] for k in CLASSES}
    paved = PAVED
    fort = [g for _, g, t in areas if t.get('building', 'no') != 'no' and 'Fort Point' in t.get('name', '') and g.distance(shapely.Point(-3480, -4512)) < 60]
    for _, g, t in areas:
        if aloft(t): continue
        lu, le, na = t.get('landuse'), t.get('leisure'), t.get('natural')
        if t.get('name') in paved and not t.get('building'): c['plaza'].append(g)
        elif na == 'water' and t.get('water') in ('drain', 'wastewater', 'ditch', 'canal') and g.area < 15000: c['plaza'].append(g)      # storm drains and tanks of treatment works lie under concrete slabs: no blue pool beside the road
        elif na == 'water' or le == 'swimming_pool': c['water'].append(g)
        elif na in ('sand', 'beach') or t.get('golf') == 'bunker': c['sand'].append(g)
        elif na == 'wood' or lu in ('forest', 'flowerbed'): c['wood'].append(g)      # brush (scrub, heath) is open ground: trees only where the satellite sees them, see groves()
        elif le in ('pitch', 'track', 'playground'): c['pitch'].append(g)
        elif lu in ('grass', 'meadow', 'farmland', 'orchard', 'plant_nursery', 'green', 'cemetery', 'recreation_ground', 'village_green') or le in ('park', 'garden', 'golf_course', 'common', 'dog_park', 'nature_reserve') or na in ('grassland', 'wetland', 'scrub', 'heath', 'shrubbery') or t.get('amenity') == 'grave_yard': c['grass'].append(g)
        elif t.get('man_made') == 'pier' or t.get('highway') == 'pedestrian' or t.get('amenity') == 'marketplace': c['plaza'].append(g)
        elif t.get('amenity') == 'bus_station' and t.get('building', 'no') == 'no': c['service'].append(g)      # Majestic, KR Market: buses stand on asphalt
        elif t.get('amenity') == 'fuel' and t.get('building', 'no') == 'no': c['plaza'].append(g)
        elif t.get('amenity') == 'parking' and t.get('parking') not in ('underground', 'rooftop'): c['service'].append(g)
    for _, _, p, t in ways:
        h = t.get('highway'); l = LineString(p)
        if t.get('tunnel', 'no') not in ('no', 'building_passage') or t.get('bridge', 'no') != 'no' or t.get('indoor') == 'yes': continue
        if h == 'service': c['service'].append(l.buffer(2.4, cap_style='flat', quad_segs=2))
        elif h == 'cycleway' or h == 'path' and t.get('bicycle') in ('designated', 'yes'): c['path'].append(l.buffer(1.7, cap_style='flat', quad_segs=2))
        elif h in ('footway', 'path', 'track') and t.get('footway') not in ('sidewalk', 'crossing'): c['path'].append(l.buffer(1.1, cap_style='flat', quad_segs=2))
        elif h == 'pedestrian': c['plaza'].append(l.buffer(3.2, cap_style='flat', quad_segs=2))
        elif t.get('man_made') in ('breakwater', 'groyne'): c['plaza'].append(l.buffer(2, quad_segs=2))
    par = [p for _, p, _ in S.parcels()]; green = unary_union(c['grass'] + c['wood'])
    big = [g for g in getattr(green, 'geoms', [green]) if g.area > 6000]
    # streets closed to cars run through parks: a path on both sides instead of a pavement
    shut = [(LineString(e['p']), max(e['wl'], e['wr'])) for e in S.graph()[1] if e['half'] and e['c'] == 12]; c['path'] += [l.buffer(w + 2.4, quad_segs=3) for l, w in shut]
    P_, E_, _ = S.graph(); rim = unary_union([LineString(e['p']).buffer(max(e['wl'], e['wr']) + e['sw'], cap_style='flat', quad_segs=2) for e in E_ if not e['bridge']]); near = road.buffer(3.2, quad_segs=2)
    c['yard'] = par; band = unary_union([near.intersection(rim), road.buffer(.8, quad_segs=2)]).difference(road).simplify(.05); c['walk'] = [band]      # as wide as each street has it
    piers = unary_union([g for g in c['plaza']]); c['water'] = [g for g in c['water']]
    whole = unary_union([land, piers, road]); from s4_buildings import buildings; bl = [b for b in buildings() if not b['gone']]; blk = lambda gs: [p for g in [unary_union(gs)] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']
    c['forecourt'] = ([b['g'].buffer(7.5, quad_segs=1, join_style='mitre') for b in bl if b['trade'] or b['use'] in (2, 3, 7, 10)]); c['earth'] = (cut(road.buffer(5.5, quad_segs=2).simplify(.3)) + [b['g'].buffer(4.5, quad_segs=1, join_style='mitre') for b in bl])
    c['yard'], c['forecourt'], c['earth'] = lite(c['yard'], 1.3, .25), lite(c['forecourt'], 2., .5), lite(c['earth'], 2.5, .6)      # without the slits between houses that nobody sees: 7 % fewer triangles
    return {'whole': whole, 'road': road, **{k: [g for g in v if not g.is_empty] for k, v in c.items() if k != 'road'}}

def _close(q):
    """One tile of lite(): what lies in it and a little round it, so that the slits at its edge close as they do next door."""
    i, j, r, t = q; gs, tree = _LITE; m = 4 * r + 2; box = shapely.box(i * T - m, j * T - m, (i + 1) * T + m, (j + 1) * T + m); k = tree.query(box)
    if not len(k): return []
    flat = lambda g: unary_union([p for p in getattr(g, 'geoms', [g]) if p.geom_type in ('Polygon', 'MultiPolygon')])
    g = flat(unary_union(shapely.make_valid(gs[k])).intersection(box)); g = shapely.simplify(g.buffer(r, join_style='mitre').buffer(-r, join_style='mitre'), t); g = flat(shapely.make_valid(g)).intersection(shapely.box(i * T, j * T, (i + 1) * T, (j + 1) * T))
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0]
def lite(gs, r, t):
    """Without the slits between houses that nobody sees. Tile by tile: the whole city as one outline took half an hour."""
    global _LITE
    if not gs: return gs
    a = np.array(gs, dtype=object); _LITE = (a, shapely.STRtree(a)); out = []
    with mp.get_context('fork').Pool(int(os.environ.get('BLR_PROCS') or os.cpu_count())) as pool:
        for l in pool.imap(_close, [(i, j, r, t) for i in range(I0, I1) for j in range(J0, J1)], chunksize=8): out += l
    return out
def groves(green, known):
    """Where the satellite's land cover sees trees in a park and the map draws none: Golden Gate Park and the Presidio, mostly. Rounded outlines."""
    from x_far import worldcover; from scipy import ndimage; s = 6.; X = np.arange(I0 * T, I1 * T, s) + s / 2; Z = np.arange(J0 * T, J1 * T, s) + s / 2; gx, gz = np.meshgrid(X, Z); m = ndimage.gaussian_filter((worldcover(gx, gz) == 10).astype(np.float32), 1.6) > .52; shapely.prepare(green)
    r, c = np.nonzero(m); k = shapely.contains_xy(green, gx[r, c], gz[r, c]) & ~shapely.contains_xy(known, gx[r, c], gz[r, c]); r, c = r[k], c[k]; x, z = X[c], Z[r]; b = shapely.box(x - s / 2 - .01, z - s / 2 - .01, x + s / 2 + .01, z + s / 2 + .01); key = (np.floor(x / T).astype(int) + 99) * 999 + np.floor(z / T).astype(int); out = []
    for q in np.unique(key): g = unary_union(b[key == q]).buffer(3.5, quad_segs=2).buffer(-6, quad_segs=2).buffer(3.5, quad_segs=2).simplify(.8); out += [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 90]
    print('groves', len(out), round(sum(p.area for p in out) / 1e4), 'ha'); return out
def cut(g):
    out = []
    for i in range(I0, I1):
        s = shapely.clip_by_rect(g, i * T, J0 * T, (i + 1) * T, J1 * T)
        for j in range(J0, J1): q = shapely.clip_by_rect(s, i * T, j * T, (i + 1) * T, (j + 1) * T); out += [p for p in getattr(q, 'geoms', [q]) if p.geom_type == 'Polygon']
    return out
def polys(g):
    if g.is_empty: return []
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .004]
def tri(p):
    r = [np.asarray(p.exterior.coords)[:-1]] + [np.asarray(h.coords)[:-1] for h in p.interiors]; v = np.concatenate(r)
    if len(r) == 1 and len(v) == 3: return v, np.array([0, 1, 2], np.uint32)
    return v, earcut.triangulate_float64(v, np.cumsum([len(a) for a in r]).astype(np.uint32))
def outline(mult, tile, off):
    """Lines along the edge of a surface inside this tile, the surface on one fixed side."""
    out = []
    for p in polys(mult):
        for r in [p.exterior, *p.interiors]:
            q = r if r.is_ccw == (r is p.exterior) else r.reverse(); l = q.intersection(tile)
            if l.geom_type == 'GeometryCollection': l = unary_union([g for g in l.geoms if g.geom_type.endswith('LineString')])
            if l.is_empty: continue
            if l.geom_type == 'MultiLineString': l = linemerge(l)
            # intersection() may turn a line round: put it back
            for k in getattr(l, 'geoms', [l]):
                if k.geom_type != 'LineString' or k.length < .05: continue
                c = np.asarray(k.coords); m = (c[0] + c[1]) / 2; d = c[1] - c[0]; n = np.hypot(*d) or 1; side = shapely.Point(m[0] - d[1] / n * .02, m[1] + d[0] / n * .02)
                if not mult.intersects(side): c = c[::-1]
                out.append(c - off)
    return out
def lines(ls):
    if not ls: return np.zeros(0, np.int16), np.zeros(0, np.uint16)
    return np.clip(np.round(np.concatenate(ls) * 50), -32767, 32767).astype(np.int16).ravel(), np.array([len(l) for l in ls], np.uint16)

def cells(B, mixed, g, x0, z0, n=8):
    """g cut by those cells: first by blocks of n by n cells, so that no cell meets the whole tile's outline. In the order of `mixed`."""
    out = np.empty(len(mixed), object); b = mixed // 64 // n * 1000 + mixed % 64 // n
    for k in np.unique(b):
        w = np.flatnonzero(b == k); s = n * CELL; q = box(x0 + k % 1000 * s, z0 + k // 1000 * s, x0 + (k % 1000 + 1) * s, z0 + (k // 1000 + 1) * s)
        out[w] = shapely.intersection(B[mixed[w]], shapely.intersection(g, q))
    return out
def tile(ij):
    i, j = ij; x0, z0 = i * T, j * T; t = box(x0, z0, x0 + T, z0 + T); H, C, trees = G
    r0, c0 = (j - J0) * 64, (i - I0) * 64
    if not C['whole'].intersects(t): return None
    left = C['whole'].intersection(t); road = None; got = {}
    if left.is_empty: return None
    shore = outline(left, t.buffer(-.01), (x0, z0))
    for k in ORDER:
        if left.is_empty: break
        if k == 'road': u = C['road'].intersection(t)
        else:
            g = [C[k][a] for a in trees[k].query(t)] if C[k] else []
            if not g: continue
            u = unary_union([a.intersection(t) for a in g])
        if u.is_empty: continue
        v = left.intersection(u)
        if v.is_empty: continue
        got[k] = v; left = left.difference(u)
        if k == 'road': road = v
    # what no one claims: before shops it is paved, beside a street and between houses it is trodden earth, the rest is an empty plot under weeds
    if not left.is_empty:
        for k in ('forecourt', 'earth'):
            g = [C[k][a] for a in trees[k].query(t)]
            if not g or left.is_empty: continue
            u = unary_union([a.intersection(t) for a in g]); v = left.intersection(u); left = left.difference(u); c = 'plaza' if k == 'forecourt' else 'path'
            if not v.is_empty: got[c] = unary_union([g for g in (got.get(c), v) if g is not None and not g.is_empty])
        if not left.is_empty: got['grass'] = unary_union([g for g in (got.get('grass'), left) if g is not None and not g.is_empty])
    ax = np.arange(64) * CELL; bx, bz = np.meshgrid(x0 + ax, z0 + ax); B = shapely.box(bx, bz, bx + CELL, bz + CELL).ravel()
    grid = np.full(4096, 255, np.uint8); V, I, groups, nv, ni = [], [], [], 0, 0
    for k, g in got.items():
        if g is None or g.is_empty: continue
        cid = CLASSES.index(k); shapely.prepare(g); inside = shapely.contains(g, B); grid[inside] = cid; mixed = np.flatnonzero(~inside & shapely.intersects(g, B)); start = ni
        for p in (q for a in cells(B, mixed, g, x0, z0) for q in polys(a)):
            v, ix = tri(p); V.append(v - (x0, z0)); I.append(ix + nv); nv += len(v); ni += len(ix)
        if ni > start: groups.append([cid, start, ni - start])
    kerb = outline(road, t.buffer(-.01), (x0, z0)) if road is not None else []
    # kerbs are not wanted where the road ends at the water
    kp, ks = lines(kerb); sp, ss = lines(shore); V = np.concatenate(V) if V else np.zeros((0, 2)); I = np.concatenate(I) if I else np.zeros(0, np.uint32)
    h = np.round(H[r0-1:r0+66, c0-1:c0+66] * 100).astype(np.int32) if 0 < r0 and 0 < c0 else None
    if h is None or h.shape != (67, 67): h = np.round(np.pad(H, 1, mode='edge')[r0:r0+67, c0:c0+67] * 100).astype(np.int32)
    d = np.diff(h, axis=1, prepend=0); d[1:, 0] = np.diff(h[:, 0])          # row-wise differences: smaller file
    return ij, dict(h=d.astype(np.int16).ravel(), cell=grid, gp=np.clip(np.round(V * Q), 0, 65535).astype(np.uint16).ravel(), gi=I.astype(np.uint32 if nv > 65535 else np.uint16), kp=kp, ks=ks, sp=sp, ss=ss), dict(groups=groups)
G = CITY = None
def city(): return S.BOX
def make_ground():
    global G, CITY; C = stage('covers', make_covers); G = (dem(), C, {k: STRtree(v) for k, v in C.items() if isinstance(v, list)})
    jobs = [(i, j) for i in range(I0, I1) for j in range(J0, J1)]
    with mp.get_context('fork').Pool(int(os.environ.get('BLR_PROCS') or os.cpu_count())) as pool: res = [r for r in pool.imap_unordered(tile, jobs, 8) if r]
    print('tiles', len(res), 'MB', sum(a.nbytes for r in res for a in r[1].values()) / 1e6); return {r[0]: r[1:] for r in res}
ground = lambda: stage('ground', make_ground)
if __name__ == '__main__': ground()
