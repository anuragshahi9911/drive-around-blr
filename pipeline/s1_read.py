"""Stage 1: street map -> plain projected geometry; elevation tiles -> one height grid."""
import math, os
from PIL import Image
from scipy import ndimage
import shapely
from shapely.geometry import Polygon, LineString, box
from shapely import wkb as WKB
from common import *
KEEP = ('highway','building','building:part','landuse','leisure','natural','railway','man_made','amenity','shop','tourism','emergency','barrier','waterway','bridge')
LL = (-122.530, 37.695, -122.345, 37.845)

import pyarrow.parquet as pq
SRC = os.path.join(RAWA, 'blr'); OSMISH = {'trunk','primary','secondary','tertiary','residential','unclassified','living_street','service','footway','path','track','steps','cycleway','pedestrian','motorway'}
def table(n): return pq.read_table(os.path.join(SRC, n + '.pq')).to_pylist()
def tags(r):
    t = {k: v for k, v in (r.get('source_tags') or [])}; n = r.get('names') or {}
    if n.get('primary'): t['name'] = n['primary']
    kn = [v for k, v in (n.get('common') or []) if k == 'kn']
    if kn: t['name:kn'] = kn[0]
    return t
def local(b): return shapely.transform(shapely.from_wkb(b), lambda c: np.stack(project(c[:, 0], c[:, 1]), 1))
def pieces(r, line):
    """Overture says of a part of a road only that it is a bridge: cut there. A culvert of a few metres is no bridge. -> [(coordinates, on a bridge)]"""
    n = 0; from shapely.ops import substring; B = [f['between'] or [0., 1.] for f in r['road_flags'] or [] if 'is_bridge' in f['values']] or [v['between'] or [0., 1.] for v in r['level_rules'] or [] if v['value'] > 0]; L = line.length * 1.1e5; B = [b for b in B if (b[1] - b[0]) * L > 24]
    if not B: return [(np.asarray(line.coords), False)]
    a, b = B[0]; out = [(0., a, False), (a, b, True), (b, 1., False)]; out = [(np.asarray(substring(line, u, v, normalized=True).coords), w) for u, v, w in out if (v - u) * L > 3]; return out if len(out) > 1 else [(np.asarray(line.coords), out[0][1])]
HARD = {'asphalt', 'concrete', 'concrete:plates', 'paving_stones', 'cobblestone', 'sett', 'bricks', 'brick', 'metal', 'compacted', 'gravel', 'fine_gravel', 'dirt', 'earth', 'ground', 'sand', 'mud', 'unpaved', 'unhewn_cobblestone'}
def more_tags(r, t):
    """What the owner's map file says of the same road or house (extra.py): only what Overture has not, and what the road is made of where it says so in more words."""
    X = __import__('extra').load()
    if not X: return t
    W = {}; road = 'highway' in t      # Overture joins many ways of the map into one road: what holds for most of its length counts
    for s in r.get('sources') or ():
        k = (s.get('record_id') or '').split('@')[0]; o = X['ways'].get(k[1:]) if road else X['bld'].get(k); b = s.get('between') or (0., 1.)
        for a, v in (o or {}).items():
            if a != 'new name' and not (road and a in ('name', 'name:kn') and 'new name' not in o): q = W.setdefault(a, {}); q[v] = q.get(v, 0.) + b[1] - b[0]
    for a, q in W.items():
        v = max(q, key=q.get)
        if q[v] > .5 and (a not in t or a == 'surface' and v in HARD and t[a] in ('paved', 'unpaved', 'unknown')): t[a] = v
    return t
def road_tags(r):
    """An Overture road as the tags of the map it came from. None: not a way."""
    t = tags(r); fl = {v for f in r['road_flags'] or [] for v in f['values']}; c, s = r['class'], r['subclass']
    if fl & {'is_under_construction', 'is_abandoned', 'is_indoor'} or r['subtype'] == 'road' and c not in OSMISH | {'unknown'}: return None
    if r['subtype'] == 'rail': return {**t, 'railway': 'subway' if c == 'subway' else 'rail'}
    if r['subtype'] != 'road': return None
    c = 'service' if c == 'unknown' else c; t['highway'] = c + ('_link' if 'is_link' in fl and c in ('trunk', 'primary', 'secondary', 'tertiary') else '')
    if s in ('sidewalk', 'crosswalk'): t['footway'] = 'sidewalk' if s == 'sidewalk' else 'crossing'; t.update({'crossing': 'zebra'} if s == 'crosswalk' else {})
    if s: t['service'] = s
    lv = max([v['value'] for v in r['level_rules'] or []], default=0, key=abs)
    if lv: t['layer'] = str(lv)
    drive = c in ('trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street')
    if 'is_tunnel' in fl and not drive: t['tunnel'] = 'yes'
    if 'is_covered' in fl: t['covered'] = 'yes'
    for a in r['access_restrictions'] or []:
        w = a['when'] or {}
        if a['access_type'] == 'denied' and w.get('heading') and not w.get('mode'): t['oneway'] = 'yes' if w['heading'] == 'backward' else '-1'
        if a['access_type'] == 'denied' and not w.get('heading') and not w.get('mode') and not w.get('during') : t['access'] = 'private'
    q = [v['value'] for v in r['road_surface'] or []]
    if q: t['surface'] = q[0]
    q = [v['value'] for v in r['width_rules'] or [] if v['value']]
    if q: t['width'] = str(max(q))
    return t
def read_osm():
    """Overture Maps, December 2026 (OpenStreetMap, Google and Microsoft outlines), given out in the form the later stages read: points, ways, areas."""
    X0, Z0, X1, Z1 = I0 * T - 60, J0 * T - 60, I1 * T + 60, J1 * T + 60; box_ = box(X0, Z0, X1, Z1); nodes, ways, areas = [], [], []; key = lambda c: [(int(round(a * 1e7)), int(round(b * 1e7))) for a, b in c]
    for i, r in enumerate(table('seg')):
        t = road_tags(r)
        if t is None: continue
        t = more_tags(r, t) if 'highway' in t else t
        for c, up in pieces(r, shapely.from_wkb(r['geometry'])):
            p = np.stack(project(c[:, 0], c[:, 1]), 1); u = {k: v for k, v in t.items() if k not in ('bridge', 'layer')} | ({'bridge': 'yes', 'layer': t.get('layer', '1')} if up else {})
            if LineString(p).intersects(box_): ways.append((i, key(c), p, u))
    X = __import__('extra').load(); at = lambda b: shapely.intersects(b, box_); n9 = len(ways)
    for j, (c, t) in enumerate(X.get('roads', ())):      # roads that Overture has not: they meet the others in the same points of the map
        p = np.stack(project(c[:, 0], c[:, 1]), 1)
        if t.get('bridge') and len(c) > 1: t = {'layer': '1', **t}
        if at(LineString(p)): ways.append((900000 + j, key(c), p, {k: v for k, v in t.items() if not (k == 'tunnel' and v == 'culvert')}))
    if X: print('from the map file: roads', len(ways) - n9, end='  ')
    n = len(ways)
    def put(r, t):
        if not t: return
        g = local(r['geometry'])
        if not g.intersects(box_): return
        if g.geom_type == 'Point': lon, lat = unproject(g.x, g.y); nodes.append((float(lon), float(lat), t))
        elif 'LineString' in g.geom_type:
            for l in getattr(g, 'geoms', [g]): c = np.asarray(l.coords); ways.append((10 ** 6 + len(ways), [(10 ** 9 + len(ways), k) for k in range(len(c))], c, t))
        else:
            for p in getattr(g, 'geoms', [g]):
                if p.geom_type != 'Polygon': continue
                p = p if p.is_valid else shapely.make_valid(p); areas.extend((len(areas) + 1, q, t) for q in getattr(p, 'geoms', [p]) if q.geom_type == 'Polygon')
    for r in table('bld') + table('part'):
        if r.get('is_underground'): continue
        g = local(r['geometry'])
        if not g.intersects(box_): continue
        t = tags(r); t['building:part' if 'has_parts' not in r else 'building'] = r.get('class') or 'yes'; own = r.get('sources') or [{}]; t['source'] = own[0].get('dataset') or ''
        for k, v in (('height', r['height']), ('building:levels', r['num_floors']), ('min_height', r.get('min_height')), ('building:colour', r.get('facade_color')), ('roof:shape', r.get('roof_shape'))):
            if v: t[k] = str(v)
        if 'building' in t: t = more_tags(r, t)
        for p in getattr(g, 'geoms', [g]):
            p = p if p.is_valid else shapely.make_valid(p); areas.extend((len(areas) + 1, q, t) for q in getattr(p, 'geoms', [p]) if q.geom_type == 'Polygon')
    n9 = len(areas); far = lambda g: g if (g := local(g)).intersects(box_) else None
    for b, t in X.get('houses', ()):
        if (g := far(b)) is not None: areas.extend((len(areas) + 1, q, {**t, 'source': 'map file'}) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon')
    n8 = len(areas); [put({'geometry': b}, dict(t)) for b, t in X.get('areas', ())]
    if X: print('houses', n8 - n9, 'grounds', len(areas) - n8)
    for r in table('lu') + table('land') + table('infra'): put(r, tags(r))
    for r in table('water'):
        g = shapely.from_wkb(r['geometry']); t = tags(r)
        if 'Polygon' in g.geom_type: put(r, {**t, 'natural': 'water', 'water': r['class'] or ''} if r['class'] != 'swimming_pool' else {**t, 'leisure': 'swimming_pool'})
        elif 'Line' in g.geom_type: put(r, {**t, 'waterway': r['class'] or 'drain'})
    print('map', len(nodes), 'points', n, 'roads', len(ways) - n, 'other lines', len(areas), 'areas'); return nodes, ways, areas
DEM = os.environ.get('BLR_DEM', '/home/claude/x/dem')
def heights():
    """H[r, c] at x = (I0*T + c*CELL), z = (J0*T + r*CELL). Bare ground, GEM-15, 15 m; the city lies on a gentle plain, so it is smoothed until streets run without bumps."""
    n = int(T / CELL); X = I0 * T + np.arange((I1 - I0) * n + 1) * CELL; Z = J0 * T + np.arange((J1 - J0) * n + 1) * CELL; gx, gz = np.meshgrid(X, Z); return ground_at(gx, gz)
def ground_at(X, Z, smooth=2.6):
    M = json.load(open(os.path.join(DEM, 'meta.json'))); W, H = M['w'], M['h']; raw = np.fromfile(os.path.join(DEM, 'values.bin'), np.uint8, 2 * W * H); d = ndimage.gaussian_filter(np.frombuffer(raw.tobytes(), '<u2').reshape(H, W) / 10., smooth); x0, y0, x1, y1 = M['merc']; R = 6378137.; lon, lat = unproject(X, Z)
    mx = R * np.radians(lon); my = R * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)); return (ndimage.map_coordinates(d, [(y1 - my) / M['res'] - .5, (mx - x0) / M['res'] - .5], order=1, mode='nearest') - BASE).astype(np.float32)
def far_heights(): s = 250.; n = 260; ax = (np.arange(n) - n / 2) * s; gx, gz = np.meshgrid(ax, ax); return s, n, ground_at(gx, gz, 4.)
def osm(): return stage('osm', read_osm)
def raised(): return dug(level(stage('dem_raw', heights)))
def dug(H):
    """Underpasses: raw/city/dig.json (dig.py). The street sinks to the depth it needs, up again at 8.5 %, with banks at its sides."""
    p = os.path.join(ROOT, 'raw', 'city', 'dig.json'); n = int(T / CELL); H = H.copy(); k = 0; low = np.zeros_like(H)
    for o in json.load(open(p)) if os.path.exists(p) else []:
        x, z = project(*np.array(o['line']).T); l = shapely.LineString(np.stack([x, z], 1)) if len(x) > 1 else None
        if l is None or not l.intersects(shapely.box(I0 * T, J0 * T, I1 * T, J1 * T)): continue
        m = o['w'] + 8; b = l.bounds; c0, c1 = max(0, int((b[0] - m - I0 * T) // CELL)), min(H.shape[1], int((b[2] + m - I0 * T) // CELL) + 2); r0, r1 = max(0, int((b[1] - m - J0 * T) // CELL)), min(H.shape[0], int((b[3] + m - J0 * T) // CELL) + 2)
        if c1 <= c0 or r1 <= r0: continue
        gx, gz = np.meshgrid(I0 * T + np.arange(c0, c1) * CELL, J0 * T + np.arange(r0, r1) * CELL); q = shapely.points(gx, gz); s = shapely.line_locate_point(l, q); d = shapely.distance(l, q)
        a = np.clip((abs(s - o['at']) - 9) * .085 / o['d'], 0, 1); a = a * a * (3 - 2 * a) * .5 + a * .5; side = np.clip(1 - (d - o['w'] - CELL * .6) / 5, 0, 1); low[r0:r1, c0:c1] = np.maximum(low[r0:r1, c0:c1], o['d'] * (1 - a) * side); k += 1
    print('underpasses dug', k); return (H - low).astype(np.float32)
def level(H):
    """A lake is flat."""
    A = osm()[2]; n = int(T / CELL); X = I0 * T + np.arange((I1 - I0) * n + 1) * CELL; Z = J0 * T + np.arange((J1 - J0) * n + 1) * CELL; H = H.copy()
    for _, g, t in A:
        if t.get('natural') != 'water' or g.area < 400: continue
        x0, z0, x1, z1 = g.bounds; a, b = np.searchsorted(X, [x0 - 40, x1 + 40]); c, d = np.searchsorted(Z, [z0 - 40, z1 + 40]); 
        if b - a < 1 or d - c < 1: continue
        gx, gz = np.meshgrid(X[a:b], Z[c:d]); e = shapely.distance(g, shapely.points(gx, gz)); sub = H[c:d, a:b]
        if not (e <= 6).any(): continue
        y = np.percentile(sub[e <= 6], 20) - .3; f = np.clip(1 - (e - 7) / 28, 0, 1); f = f * f * (3 - 2 * f); sub += (f * (y - sub)).astype(np.float32)
    return H
dem = lambda: stage('dem', raised)
fardem = lambda: stage('fardem', far_heights)
def H_at(H, x, z):
    return ndimage.map_coordinates(H, [(np.asarray(z) - J0 * T) / CELL, (np.asarray(x) - I0 * T) / CELL], order=1, mode='nearest')
if __name__ == '__main__': osm(); H = dem(); print(H.shape, H.min(), H.max()); s, n, F = fardem(); print(F.shape, F.max())
