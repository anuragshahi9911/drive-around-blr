"""The whole of Bangalore for the big map: what one sees before an area's own map is there, and round the areas -> public/journey/city.webp (12 m a dot), city.s.webp for phones, city.bin (main roads, metro, railways, neighbourhoods, lakes, places).
   python3 tools/journey/whole.py [folder with seg.pq water.pq lu.pq lc.pq land.pq div.pq, else raw/city]        needs public/a/ (finished areas); again after a change of the map
Everything counts in shares of the box below, so that the page turns it into metres of any area with two numbers. (c) OpenStreetMap contributors, Overture Maps, ESA WorldCover."""
import sys, os, json, gzip, collections, re
import numpy as np, shapely, pyarrow.parquet as pq
from shapely.ops import linemerge
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); RAW = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'raw', 'city'); PUB = os.path.join(ROOT, 'public'); Image.MAX_IMAGE_PIXELS = None
X0, X1, Y0, Y1 = 77.440, 77.810, 12.800, 13.170      # as pipeline/fetch_city.py; src/features/journey/city.ts has the same numbers
W, H = 3344, 3416; KX, KY = 111412.84 * np.cos(np.radians(12.985)), 110650.; AREAS = json.load(open(os.path.join(PUB, 'areas.json')))
def table(n, cols): t = pq.read_table(os.path.join(RAW, n + '.pq'), columns=cols + ['geometry']); r = t.select(cols).to_pylist(); return r, shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))
def english(n):
    n = n or {}; c = dict(n.get('common') or []); s = c.get('en') or n.get('primary') or ''; return s if s and all(ord(q) < 592 or q in '’–' for q in s) else ''
def unpack(p):
    """core/unpack.ts, for the files of the released areas."""
    raw = open(p, 'rb').read(); raw = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw; n = int.from_bytes(raw[:4], 'little'); h = json.loads(raw[4:4+n]); a = {}
    for k, (t, off, cnt, *how) in h['arrays'].items():
        d = np.dtype(t); b = np.frombuffer(raw, np.uint8, cnt * d.itemsize, 4 + n + off); f = how[0] if how else 0
        if not f: a[k] = b.view(d) if (4 + n + off) % d.itemsize == 0 else np.frombuffer(b.tobytes(), d); continue
        u = np.dtype(f'u{d.itemsize}'); v = (np.frombuffer(b.reshape(d.itemsize, cnt).T.tobytes(), u) if f & 16 and d.itemsize > 1 else np.frombuffer(b.tobytes(), u)).copy(); q = f & 15
        if q:
            if d.itemsize > 1: v = (v >> 1) ^ (0 - (v & 1)).astype(u)
            for s in range(q): v[s::q] = np.cumsum(v[s::q], dtype=u)
        a[k] = v.view(d)
    return h['meta'], a
# ---- the picture
S = 2; hexa = lambda s: np.array([int(s[k:k+2], 16) for k in (0, 2, 4)], np.float32); LAND, BLOCK, PARK, WOOD, PITCH, LAKE, DEEP = map(hexa, ('f0e7d6', 'eadfcb', 'c3cf9f', 'a9bd8b', 'd9cf9f', 'a9c6c9', '86aeb6'))
def dots(c, s=S): c = np.asarray(c)[:, :2]; return np.stack([(c[:, 0] - X0) / (X1 - X0) * W * s, (Y1 - c[:, 1]) / (Y1 - Y0) * H * s], 1).ravel().tolist()
def mask(gs, wide=0):
    im = Image.new('L', (W * S, H * S)); d = ImageDraw.Draw(im)
    for g in gs:
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Polygon': d.polygon(dots(p.exterior.coords), fill=255); [d.polygon(dots(h.coords), fill=0) for h in p.interiors]
            elif wide and p.geom_type == 'LineString': d.line(dots(p.coords), fill=255, width=wide)
    return np.asarray(im.resize((W, H), Image.BOX)).astype(np.float32) / 255
soft = lambda m, s: nd.gaussian_filter(m, s)[..., None]
lu, lug = table('lu', ['subtype', 'class']); lc, lcg = table('lc', ['subtype']); la, lag = table('land', ['subtype', 'class']); wa, wag = table('water', ['names', 'subtype', 'class'])
pick = lambda r, g, f: [q for v, q in zip(r, g) if f(v)]
img = np.broadcast_to(LAND, (H, W, 3)).copy(); m = soft(mask(pick(lu, lug, lambda v: v['subtype'] in ('residential', 'developed', 'education', 'medical'))), 1.); img += (BLOCK - LAND) * m
for gs, c, s, a in ((pick(lc, lcg, lambda v: v['subtype'] in ('grass', 'shrub')) + pick(lu, lug, lambda v: v['class'] == 'orchard'), PARK, 2.2, .13), (pick(lc, lcg, lambda v: v['subtype'] == 'forest'), WOOD, 1.6, .3),
        (pick(lu, lug, lambda v: v['subtype'] in ('park', 'managed', 'golf', 'cemetery') or v['class'] in ('garden', 'recreation_ground', 'playground')) + pick(la, lag, lambda v: v['subtype'] == 'grass'), PARK, .6, .95), (pick(la, lag, lambda v: v['subtype'] == 'forest'), WOOD, .8, .95), (pick(lu, lug, lambda v: v['class'] == 'pitch'), PITCH, .5, .8)):
    m = soft(mask(gs), s) * a; img = img * (1 - m) + c * m
wet = pick(wa, wag, lambda v: v['subtype'] in ('lake', 'reservoir', 'water', 'pond', 'river')); real = mask([g for g in wet if g.geom_type != 'LineString']); river = mask(pick(wa, wag, lambda v: v['subtype'] in ('river',) or v['class'] == 'canal'), 2)
d = nd.distance_transform_edt(real > .5) * 12; w = LAKE + (DEEP - LAKE) * np.clip(d / 260, 0, 1)[..., None] ** .6; lake = np.maximum(real, river * .7)[..., None]; img = img * (1 - lake) + w * lake
# over it the papers of the areas, with the light on the land, soft at their edges
top = np.zeros_like(img); sure = np.zeros((H, W, 1), np.float32)
for a in AREAS:
    p = Image.open(os.path.join(PUB, 'a', a['id'], 'journey', 'paper.webp')).convert('RGB'); kx = 111412.84 * np.cos(np.radians(a['origin'][1])) - 93.5 * np.cos(3 * np.radians(a['origin'][1])); q = np.radians(a['origin'][1]); ky = 111132.92 - 559.82 * np.cos(2 * q) + 1.175 * np.cos(4 * q); i0, i1, j0, j1 = [v * 256 for v in a['tiles']]
    # x runs west in the world, and the paper is drawn the same way round: its left side is the west-most x
    lon = sorted([a['origin'][0] - i0 / kx, a['origin'][0] - i1 / kx]); lat = [a['origin'][1] - j0 / ky, a['origin'][1] - j1 / ky]; u0, u1 = [(v - X0) / (X1 - X0) * W for v in lon]; v0, v1 = [(Y1 - v) / (Y1 - Y0) * H for v in lat]; c0, c1, r0, r1 = int(np.ceil(u0)), int(u1), int(np.ceil(v0)), int(v1)
    p = p.transpose(Image.FLIP_LEFT_RIGHT)
    s = np.asarray(p.resize((c1 - c0, r1 - r0), Image.BOX, box=((c0 - u0) / (u1 - u0) * p.width, (r0 - v0) / (v1 - v0) * p.height, (c1 - u0) / (u1 - u0) * p.width, (r1 - v0) / (v1 - v0) * p.height))).astype(np.float32); h, b = s.shape[:2]
    e = np.minimum(np.minimum(np.arange(b), np.arange(b)[::-1])[None], np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]); e = np.clip((e - 9) / 52, 0, 1)[..., None]; e = e * e * (3 - 2 * e); top[r0:r1, c0:c1] += s * e; sure[r0:r1, c0:c1] += e
img = (top + img * np.clip(1 - sure, 0, 1)) / np.maximum(sure, 1)
seg, sg = table('seg', ['names', 'class', 'subtype', 'road_flags']); SMALL = ('residential', 'living_street', 'unclassified', 'unknown', 'service'); im = Image.new('L', (W * 3, H * 3)); dr = ImageDraw.Draw(im)
for r, g in zip(seg, sg):
    if r['subtype'] == 'road' and r['class'] in SMALL and g.geom_type == 'LineString': dr.line(dots(g.coords, 3), fill=255 if r['class'] != 'service' else 120, width=2)
m = np.asarray(im.resize((W, H), Image.BOX)).astype(np.float32)[..., None] / 255; img = img * (1 - m) + hexa('fffdf6') * m
core = np.zeros((H, W), np.float32)
for a in AREAS: x0, y0, x1, y1 = a['core']; core[round((Y1 - y1) / (Y1 - Y0) * H):round((Y1 - y0) / (Y1 - Y0) * H), round((x0 - X0) / (X1 - X0) * W):round((x1 - X0) / (X1 - X0) * W)] = 1
m = (1 - nd.gaussian_filter(core, 5))[..., None] * .34; img = img * (1 - m) + hexa('e8dcc5') * m      # where one cannot ride the map is paler
o = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); p = os.path.join(PUB, 'journey', 'city.webp'); o.save(p, quality=74, method=6); o.resize((W // 2, H // 2), Image.LANCZOS).save(p.replace('.webp', '.s.webp'), quality=72, method=6); print(o.size, [os.path.getsize(q) // 1000 for q in (p, p.replace('.webp', '.s.webp'))], 'kB')
# ---- the lines: shares of the box, -30000 .. 30000
share = lambda lon, lat: (np.round((np.asarray(lon) - X0) / (X1 - X0) * 60000 - 30000), np.round((Y1 - np.asarray(lat)) / (Y1 - Y0) * 60000 - 30000))
TIER = {'tertiary': 3, 'secondary': 3, 'primary': 4, 'trunk': 4, 'motorway': 5}; groups = collections.defaultdict(list)
for r, g in zip(seg, sg):
    if g.geom_type != 'LineString' or len(g.coords) < 2: continue
    if r['subtype'] == 'road' and r['class'] in TIER: groups[TIER[r['class']], english(r['names'])].append(g)
    elif r['subtype'] == 'rail' and r['class'] in ('subway', 'standard_gauge'): groups[7 if r['class'] == 'subway' else 6, ''].append(g)
box = shapely.box(X0, Y0, X1, Y1); names = ['']; at = {'': 0}; tier, nm, cnt, pts = [], [], [], []
for (t, n), gs in sorted(groups.items(), key=lambda v: v[0]):
    l = linemerge(gs) if len(gs) > 1 else gs[0]
    for g in getattr(l, 'geoms', [l]):
        for q in getattr(c := g.simplify(6 / KX).intersection(box), 'geoms', [c]):
            if q.geom_type != 'LineString' or q.length < 1e-9: continue
            if n not in at: at[n] = len(names); names.append(n)
            x, z = share(*np.asarray(q.coords)[:, :2].T); tier.append(t); nm.append(at[n]); cnt.append(len(x)); pts.append(np.stack([x, z], 1))
# ---- neighbourhoods as the areas have them, each counted where it lies in the area's own part
hood = collections.defaultdict(lambda: np.zeros(3)); places = []; seen = set()
for k, a in enumerate(AREAS):
    meta, arr = unpack(os.path.join(PUB, 'a', a['id'], 'world', 'graph.bin')); w, h, s, x0, z0 = meta['hood']; q = np.radians(a['origin'][1]); kx = 111412.84 * np.cos(q) - 93.5 * np.cos(3 * q); ky = 111132.92 - 559.82 * np.cos(2 * q) + 1.175 * np.cos(4 * q)
    g = arr['hood'].reshape(h, w); r, c = np.nonzero(g); lon = a['origin'][0] - (x0 + (c + .5) * s) / kx; lat = a['origin'][1] - (z0 + (r + .5) * s) / ky; ok = (lon >= a['core'][0]) & (lon < a['core'][2]) & (lat >= a['core'][1]) & (lat < a['core'][3])
    for v in np.unique(g[r[ok], c[ok]]): e = ok & (g[r, c] == v); hood[meta['hoods'][v]] += [e.sum() * s * s, lon[e].sum() * s * s, lat[e].sum() * s * s]
    for p in json.load(open(os.path.join(PUB, 'a', a['id'], 'journey', 'places.json'))):
        lon, lat = a['origin'][0] - p['x'] / kx, a['origin'][1] - p['z'] / ky
        if a['core'][0] <= lon < a['core'][2] and a['core'][1] <= lat < a['core'][3] and p['n'] not in seen: seen.add(p['n']); places.append([p['n'], k, p['x'], p['z'], p.get('look'), p.get('free')])
sh = lambda lon, lat: [int(v) for v in share(lon, lat)]; hoods = sorted(([n, *sh(b / a, c / a), round(np.sqrt(a) / 2)] for n, (a, b, c) in hood.items() if n and a > 4e4), key=lambda v: -v[3]); inner = lambda x, y: any(a['core'][0] <= x < a['core'][2] and a['core'][1] <= y < a['core'][3] for a in AREAS)
dv, dg = table('div', ['names', 'subtype', 'class']); known = {re.sub(r'\W', '', h[0]).lower() for h in hoods}
for r, g in zip(dv, dg):
    n = english(r['names'])
    if n and r['subtype'] in ('locality', 'macrohood') and X0 < g.x < X1 and Y0 < g.y < Y1 and not inner(g.x, g.y) and (q := re.sub(r'\W', '', n).lower()) not in known: known.add(q); hoods.append([n, *sh(g.x, g.y), 700 if r['class'] == 'town' else 420])
# ---- names one knows the city by, for the view of all of it: their place is that of the neighbourhood
BIG = 'Yelahanka|Whitefield|Electronic City|Koramangala|Indiranagar|Jayanagar|Hebbal|Malleshwaram|Kengeri|Marathahalli|KR Puram,Krishnarajapuram,K R Puram|HSR Layout|Peenya|Rajajinagar|JP Nagar,J. P. Nagar,J P Nagar|Rajarajeshwari Nagar,RR Nagar|Banashankari|Bellandur|Vijayanagar|Varthur|Shivajinagar|Jalahalli|BTM Layout|Basavanagudi|Hennur|Jakkur|Kalyan Nagar|Domlur|Yeshwanthpur,Yeshwantpur,Yeshwanthpura|Uttarahalli|Horamavu|Thanisandra|Bommanahalli|Mahadevapura|Hoodi|Chikkabanavara|Vidyaranyapura'.split('|'); big = []
key = lambda s: re.sub(r'\W', '', s).lower(); byname = {key(h[0]): h for h in reversed(hoods)}; bydiv = {}
for r, g in zip(dv, dg):
    if r['subtype'] in ('neighborhood', 'macrohood', 'locality') and english(r['names']) and X0 < g.x < X1 and Y0 < g.y < Y1: bydiv.setdefault(key(english(r['names'])), sh(g.x, g.y))
for b in BIG:
    l = b.split(','); q = next((bydiv[key(n)] for n in l if key(n) in bydiv), None) or next((byname[key(n)][1:3] for n in l if key(n) in byname), None)
    if q: big.append([l[0], *q])
    else: print('  no place for', b)
lakes = {}
for r, g in zip(wa, wag):
    n = english(r['names']); A = g.area * KX * KY
    if n and g.geom_type != 'LineString' and A > 6e4: c = g.representative_point(); v = [n, *sh(c.x, c.y), round(np.sqrt(A) / 2)]; lakes[key(n)] = max(lakes.get(key(n), v), v, key=lambda q: q[3])
arrays = {'tier': np.array(tier, np.uint8), 'name': np.array(nm, np.uint16), 'n': np.array(cnt, np.uint16), 'pts': np.concatenate(pts).astype(np.int16).ravel()}; head = {}; body = b''
def turned(v, d=2):      # differences, low bytes first: as tools/squeeze.mjs does it
    u = v.astype(np.int32); o = u.copy(); o[d:] = u[d:] - u[:-d]; o = ((o + 32768) % 65536 - 32768); z = ((o << 1) ^ (o >> 15)).astype(np.uint16); return z.view(np.uint8).reshape(-1, 2).T.tobytes()
for k, v in arrays.items(): b = turned(v) if k == 'pts' else v.tobytes(); body += b'\0' * (-len(body) % 4); head[k] = [str(v.dtype), len(body), int(v.size)] + ([18] if k == 'pts' else []); body += b
js = json.dumps(dict(meta=dict(box=[X0, X1, Y0, Y1], names=names, hoods=hoods, big=big, lakes=sorted(lakes.values(), key=lambda v: -v[3]), places=places, areas=[a['id'] for a in AREAS]), arrays=head), separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * (-(4 + len(js)) % 4)
p = os.path.join(PUB, 'journey', 'city.bin'); open(p, 'wb').write(gzip.compress(len(js).to_bytes(4, 'little') + js + body, 9, mtime=0)); m, a = unpack(p); assert (a['pts'] == arrays['pts']).all() and (a['n'] == arrays['n']).all(); print(len(tier), 'lines', len(arrays['pts']) // 2, 'points', len(names), 'names', len(hoods), 'neighbourhoods', len(big), 'big', len(lakes), 'lakes', len(places), 'places', os.path.getsize(p) // 1000, 'kB')
