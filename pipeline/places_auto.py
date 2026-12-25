"""What stands on the open ground of every area, made from the open map and from rules: parks with railing, gate, path and play things, cricket on the playgrounds, walls round schools and burial grounds, shrines at the wayside,
stone seats round old trees, open drains, building sites behind sheets, empty sites for sale with rubbish, market stalls, bus stands, water towers, masts on roofs, pylons with their wires, stands and floodlights of stadiums.
Run by x_places3d.py after the places by hand (HAND, TAKEN) and before the letters; draws nothing where one of those stands. Everything small of a square of 128 m is one mesh (kind `auto`), everything tall another (kind `skyline`): src/features/places3d/more/auto.ts.
An item is [what, x, z, y, yaw, ...]: metres from the middle of its square."""
import collections
import locality as LO
from x_shops_kn import kannada
CS = 128.; CELLS = collections.defaultdict(list); TALL = collections.defaultdict(list); COUNT = collections.Counter(); dice = np.random.default_rng(1947)
MOST = dict(auto=170, skyline=40)      # weight of the items of one square
RING_ = S_ROAD = None
import s2_streets as S_; from s4_buildings import road_cells, tidy, NOTHOLY
ROADT = STRtree(road_cells()); BG = [b['g'] for b in B]; ALIVE = np.array([not b['gone'] for b in B]); BOX_ = box(I0 * T + 8, J0 * T + 8, (I1 + 1) * T - 8, (J1 + 1) * T - 8)
HANDS = [(p['x'], p['z'], p['r']) for p in OUT if p['kind'] not in ('shore', 'metro')]; GREAT = STRtree([Point(x, z) for x, z, r in HANDS if r >= 25] or [Point(1e6, 1e6)]); HT = STRtree([Point(x, z).buffer(min(r, 60) + 2) for x, z, r in HANDS] or [Point(1e6, 1e6)])
_osm = osm(); AREAS_ = _osm[2]; WATER_ = STRtree([g for _, g, t in AREAS_ if t.get('natural') == 'water'] or [Point(1e6, 1e6)]); FREE = {}
def free(g, road=.4, house=.5, hand=True):
    """Neither a road, nor a house, nor water, nor a place made by hand."""
    if not BOX_.contains(g) or len(ROADT.query(g, 'dwithin', road)) or len(WATER_.query(g, 'intersects')) or hand and len(HT.query(g, 'intersects')): return False
    return not any(ALIVE[i] for i in T1.query(g, 'dwithin', house))
def put(what, x, z, yaw=0., *more, tall=False, y=None, weight=1):
    c = (int(np.floor(x / CS)), int(np.floor(z / CS))); D_ = TALL if tall else CELLS; m = MOST['skyline' if tall else 'auto']
    if sum(q[1] for q in D_[c]) + weight > m: COUNT[what + ' (no room)'] += 1; return False
    D_[c].append(([what, float(x), float(z), gy(x, z) + .14 if y is None else float(y), float(yaw), *more], weight)); COUNT[what] += 1; return True
def rel(line, x, z): y0 = gy(x, z); return [[r2(px - x), r2(gy(px, pz) - y0), r2(pz - z)] for px, pz in line]
def run(what, line, *more, step=3., most=36., keep=None, weight=1.6):
    """A long thing (railing, wall, drain) in pieces along a line; `keep`: which points count."""
    L = line.length; n = max(1, int(np.ceil(L / most)))
    for k in range(n):
        l = substring(line, L * k / n, L * (k + 1) / n); m = max(1, int(np.ceil(l.length / step))); P_ = [l.interpolate(i / m, normalized=True) for i in range(m + 1)]; ok = [keep is None or keep(p) for p in P_]; seg = []
        for p, o in [*zip(P_, ok), (None, False)]:
            if o: seg.append((p.x, p.y)); continue
            if len(seg) > 1: c = seg[len(seg) // 2]; put(what, *c, 0., rel(seg, *c), *more, weight=weight * len(seg) / 12)
            seg = []
def gate_of(g):
    """Where the outline comes nearest to a street: the spot, the way out, how far."""
    best = None; o = g.exterior
    for s in np.arange(0, o.length, 4.):
        p = o.interpolate(s); b = road(p.x, p.y, 40)
        if b and (best is None or b[0] < best[0] - .3): best = (b[0], p.x, p.y, b[3] - p.x, b[4] - p.y, s)
    return best
def pretty(n, most=26): n = tidy(n) if n else ''; return n if 2 < len(n) <= most and n.isascii() else ''
def big(gs): return [q for q in (getattr(gs, 'geoms', [gs])) if q.geom_type == 'Polygon']
def enclosed(g, what, name, style, look, gate='gate', inset=.35, high=1.3):
    """A railing or a wall round a ground, its gate with the name where it meets a street."""
    q = g.buffer(-inset).simplify(.5); q = max(big(q), key=lambda p: p.area, default=None) if not q.is_empty else None
    if q is None or q.area < 60: return None
    e = gate_of(q); at = Point(e[1], e[2]) if e and e[0] < 14 else None; ok = lambda p: (at is None or p.distance(at) > 2.4) and free(p, .25, .4)
    run(what, LineString(q.exterior.coords), look, r2(high), keep=ok)
    if at is not None:
        # square to the edge of the ground, not to the street: its nearest side
        o = q.exterior; s = o.project(at); a, b = o.interpolate(max(0, s - 1.5)), o.interpolate(min(o.length, s + 1.5)); n = np.array([-(b.y - a.y), b.x - a.x]); n = n / max(np.hypot(*n), .01); n = n if n @ np.array(e[3:5]) > 0 else -n
        if free(at.buffer(.6), .2, .3): put('gate', at.x, at.y, towards(*n), look, dict(sign=sign(name, style, kannada(name) or '')) if name else {}, weight=4)
    return q, e
def scatter(g, n, gap, seed, r=.6):
    """Up to n spots in a ground, no nearer to each other than `gap`."""
    x0, z0, x1, z1 = g.bounds; q = np.random.default_rng(seed); out = []
    for _ in range(n * 9):
        if len(out) >= n: break
        p = Point(x0 + (x1 - x0) * q.random(), z0 + (z1 - z0) * q.random())
        if g.contains(p) and all(p.distance(o) > gap for o in out) and free(p.buffer(r)): out.append(p)
    return out
STY.update(ground=('#17663a', '#ffffff', 34, .1), schoolboard=('#7b1f1a', '#fff3d6', 34, .1), quiet=('#e9e4d6', '#3a3226', 32, .1), bus=('#1c4f8f', '#ffffff', 36, .1), site=('#f1ede0', '#b3201c', 34, .1), blue=('#1f5fa8', '#ffffff', 34, .1))
grounds = sorted([(g, t) for _, g, t in AREAS_ if g.geom_type == 'Polygon' and BOX_.intersects(g)], key=lambda q: -q[0].area); DONE = []
def fresh_(g): 
    if any(g.intersection(o).area > .4 * g.area for o in DONE if o.intersects(g)): return False
    DONE.append(g); return True
# ---------------------------------------------------------------- parks
def parks():
    for k, (g, t) in enumerate(grounds):
        if t.get('leisure') not in ('park', 'garden') and t.get('landuse') != 'village_green' or not 260 < g.area < 160000 or not fresh_(g): continue
        if g.area < 90000 and len(GREAT.query(g.buffer(30), 'intersects')): continue      # the garden of a famous place: no fence and no swings before its front
        name = pretty(t.get('name', '')) or ('BBMP Park' if g.area > 700 else ''); q = enclosed(g, 'rail', name, 'ground', ['green', 'blue', 'green', 'grey'][k % 4])
        if not q: continue
        q, e = q; inn = q.buffer(-3.2); inn = max(big(inn), key=lambda p: p.area, default=None) if not inn.is_empty else None
        if inn is None or inn.area < 90: continue
        way = inn.simplify(1.5).buffer(2).buffer(-2) ; way = max(big(way), key=lambda p: p.area, default=inn); run('path', LineString(way.exterior.coords), 1.7, k % 3, keep=lambda p: free(p.buffer(.8), .4, .5), weight=.8, step=4)
        if e and e[0] < 14: a = Point(e[1], e[2]); b = way.exterior.interpolate(way.exterior.project(a)); a.distance(b) > 1 and a.distance(b) < 25 and run('path', LineString([a, b]), 1.9, k % 3, keep=lambda p: free(p, .3, .5), weight=.8)
        mid_ = inn.buffer(-2.5); mid_ = mid_ if not mid_.is_empty else inn; n = int(np.clip(inn.area / 420, 1, 7)); S9 = scatter(mid_, n, 6.5, k, 2.); sorts = ['slide', 'swing', 'seesaw', 'round', 'gym', 'gym', 'slide']
        for j, p in enumerate(S9): put(sorts[j], p.x, p.y, float(dice.random() * 360), int(dice.integers(9)), weight=5)
        if inn.area > 1500:
            for p in scatter(inn.buffer(-6), 1 + int(inn.area > 9000), 30, k + 5, 3.2): put('gazebo', p.x, p.y, float(dice.random() * 360), int(k % 3), weight=5)
        for s in np.arange(5, way.exterior.length, 19):
            p = way.exterior.interpolate(s); c = way.exterior.interpolate(s + .5); u = np.array([c.x - p.x, c.y - p.y]); v = np.array([-u[1], u[0]]) / max(np.hypot(*u), .01); v = v if way.contains(Point(p.x + v[0], p.y + v[1])) else -v; o = Point(p.x + v[0] * 1.6, p.y + v[1] * 1.6)
            if free(o.buffer(.6)): put('bench', o.x, o.y, towards(-v[0], -v[1]), weight=1.2)
# ---------------------------------------------------------------- playgrounds, schools, burial grounds, building sites
def others():
    for k, (g, t) in enumerate(grounds):
        le, lu, am = t.get('leisure'), t.get('landuse'), t.get('amenity'); name = pretty(t.get('name', ''))
        if le in ('pitch', 'playground') or lu == 'recreation_ground':
            if not 350 < g.area < 90000: continue
            sp = (t.get('sport') or '').lower(); m = g.minimum_rotated_rectangle; e = np.array(m.exterior.coords); u, w = e[1] - e[0], e[2] - e[1]; a, b = np.hypot(*u), np.hypot(*w); long = u if a > b else w; c = g.centroid; yaw = towards(*long)
            if not g.contains(c): continue
            if le != 'pitch' and fresh_(g): enclosed(g, 'rail' if k % 2 else 'wall', name or 'BBMP Ground', 'ground', 'green' if k % 2 else 'ground')
            if any(s in sp for s in ('tennis', 'basketball', 'volleyball', 'badminton')): free(c.buffer(min(a, b) * .45), .5, .5) and put('court', c.x, c.y, yaw, r2(min(a, b) - 1), r2(max(a, b) - 1), 1 if 'basket' in sp else 0, weight=5); continue
            if min(a, b) < 19 or not free(c.buffer(6), 1, 2): continue
            put('cricket', c.x, c.y, yaw, int(dice.integers(1 << 16)), r2(min(28, min(a, b) * .45)), weight=16)
        elif am in ('school', 'college', 'university', 'kindergarten') and 500 < g.area < 250000 and fresh_(g):
            q = enclosed(g, 'wall', name or 'Public School', 'schoolboard', ['school', 'cream', 'blue'][k % 3], high=1.9)
            if q and q[1] and q[1][0] < 14:
                x, z = q[1][1:3]; i = g.representative_point(); v = np.array([i.x - x, i.y - z]); v /= max(np.hypot(*v), .1)
                for d in (7, 11, 16):
                    p = Point(x + v[0] * d, z + v[1] * d)
                    if g.contains(p) and free(p.buffer(1)): put('flag', p.x, p.y, 0., weight=2); break
        elif lu == 'cemetery' or am == 'grave_yard':
            if not 200 < g.area < 120000 or not fresh_(g): continue
            rel_ = (t.get('religion') or '').lower(); q = enclosed(g, 'wall', name or 'Burial Ground', 'quiet', 'old', high=1.7); inn = g.buffer(-3); yaw = float(k * 37 % 90)
            if inn.is_empty: continue
            for p in scatter(inn, int(np.clip(inn.area / 60, 6, 90)), 2.8, k, .9): put('grave', p.x, p.y, yaw + float(dice.normal(0, 4)), 2 if 'hindu' in rel_ else 1 if 'musl' in rel_ else 0, int(dice.integers(99)), weight=.6)
        elif lu in ('construction', 'brownfield') and 300 < g.area < 60000 and fresh_(g):
            enclosed(g, 'sheet', '', 'site', ['blue', 'green', 'grey'][k % 3], high=2.6); inn = g.buffer(-5); n = 0
            if inn.is_empty: continue
            for j, p in enumerate(scatter(inn, 9, 9, k, 3)): put(['sand', 'bricks', 'rods', 'mixer', 'sand', 'hut', 'bricks', 'rods', 'sand'][j], p.x, p.y, float(dice.random() * 360), int(dice.integers(9)), weight=2.5)
            c = inn.representative_point()
            if g.area > 700 and free(c.buffer(7.5), 1, 1): put('frame', c.x, c.y, float(k * 53 % 180), int(2 + dice.integers(4)), r2(min(18, g.area ** .5 * .4)), r2(min(13, g.area ** .5 * .3)), weight=12)
        elif (lu == 'religious' or am == 'place_of_worship') and 'building' not in t and 150 < g.area < 40000 and fresh_(g): name = name or {'muslim': 'Masjid', 'christian': 'Church'}.get(t.get('religion'), ''); enclosed(g, 'wall', name, 'temple' if not re.search(r'(?i)church|masjid|mosque|dargah', name) else 'quiet', 'stripes' if not re.search(r'(?i)church|masjid|mosque|dargah|cathedral|chapel', name) else 'cream', high=1.6)
        elif am == 'bus_station' and g.area > 300: station_(g, name or 'Bus Stand', k)
        elif am == 'marketplace' and 150 < g.area < 60000 and fresh_(g):      # market grounds of the map file: rows of sellers where the ground is free
            for p in scatter(g.buffer(-1.5), int(np.clip(g.area / 45, 3, 40)), 3.4, k, 1.3): b = road(p.x, p.y, 60); put('stall', p.x, p.y, towards(b[3] - p.x, b[4] - p.y) if b else float(k * 37 % 360), int(dice.integers(999)), weight=4)
def station_(g, name, k):
    m = g.minimum_rotated_rectangle; e = np.array(m.exterior.coords); u, w = e[1] - e[0], e[2] - e[1]; long = u if np.hypot(*u) > np.hypot(*w) else w; d = long / max(np.hypot(*long), .1); n = np.array([-d[1], d[0]]); c = np.array([g.centroid.x, g.centroid.y]); L = min(np.hypot(*long) * .7, 60); done = 0
    for r in range(-3, 4):
        p = c + n * r * 13
        for h in (L, L * .6, 16):
            l = box(-h / 2, -1.8, h / 2, 1.8); q = shapely.transform(l, lambda v: p + v[:, :1] * d + v[:, 1:] * n)
            if g.buffer(1).contains(q) and free(q, .2, .8):
                if put('platform', *p, towards(*n), r2(h), dict(sign=sign(name, 'bus', kannada(name) or 'ಬಸ್ ನಿಲ್ದಾಣ')), weight=8):
                    done += 1
                    for s in np.arange(-h / 2 + 7, h / 2 - 5, 13): b = p + n * 4.4 + d * s; dice.random() < .75 and free(Point(*b).buffer(1.6), -1, 1) and put('bus', *b, towards(*d) + (180 if dice.random() < .3 else 0), int(dice.integers(9)), weight=6)
                break
        if done > 3: break
# ---------------------------------------------------------------- from points and lines of the open map
def points():
    raw = lambda n: pq.read_table(os.path.join(RAWA, 'blr', n + '.pq')).to_pylist(); loc = lambda b: shapely.transform(shapely.from_wkb(b), lambda c: np.stack(project(c[:, 0], c[:, 1]), 1)); infra = raw('infra')
    for r in infra:
        c = r['class']
        if c == 'water_tower':
            g = loc(r['geometry']).centroid
            if not BOX_.contains(g) or len(HT.query(g, 'intersects')): continue
            for i in T1.query(g.buffer(2)):
                if B[i]['g'].area < 420: take(i, 'water tower'); ALIVE[i] = False
            if free(g.buffer(3), .5, .3): put('tower', g.x, g.y, float(dice.random() * 360), int(dice.integers(4)), r2(np.clip(float(r['height'] or 0) or 19 + dice.random() * 7, 14, 32)), tall=True, weight=6)
        elif c in ('communication_tower', 'mobile_phone_tower'):
            g = loc(r['geometry']).centroid; free(g.buffer(1.5), .5, .3) and put('mast', g.x, g.y, 0., r2(np.clip(float(r['height'] or 30), 18, 60)), tall=True, weight=5)
        elif c == 'bus_station':
            g = loc(r['geometry'])
            if g.geom_type == 'Point': b = road(g.x, g.y, 50); g = g.buffer(22) if b else None
            if g is not None and g.geom_type == 'Polygon' and g.area > 200 and fresh_(g): station_(g, pretty((r['names'] or {}).get('primary') or '') or 'Bus Stand', 1)
        elif c == 'lighting':
            g = loc(r['geometry']).centroid; free(g.buffer(1), .5, .5) and put('flood', g.x, g.y, 0., 26., tall=True, weight=5)
    # pylons: every line of the map from tower to tower
    tw = [loc(r['geometry']).centroid for r in infra if r['class'] == 'power_tower']; tt = STRtree(tw or [Point(1e6, 1e6)]); seen_ = {}
    for r in infra:
        if r['class'] != 'power_line': continue
        for l in getattr(loc(r['geometry']), 'geoms', [loc(r['geometry'])]):
            if l.geom_type != 'LineString': continue
            on_ = sorted((l.project(tw[i]), i) for i in tt.query(l, 'dwithin', 3)); two = [(tw[a[1]], tw[b[1]]) for a, b in zip(on_, on_[1:]) if b[0] - a[0] < 520]
            for j, (s, i) in enumerate(on_):
                p = tw[i]
                if not BOX_.contains(p): continue
                q = tw[on_[j + 1][1]] if j + 1 < len(on_) and on_[j + 1][0] - s < 520 else None; b = tw[on_[j - 1][1]] if j else None; d = np.array([(q or p).x - (b or p).x, (q or p).y - (b or p).y]); yaw = towards(*d) if np.hypot(*d) > 1 else 0.; big_ = r2(24 + 6 * ((i * 7) % 3) / 2)
                if i not in seen_: seen_[i] = (yaw, big_); free(p.buffer(2.9), .3, .3, False) and put('pylon', p.x, p.y, yaw, big_, tall=True, weight=5)
                if q is not None and BOX_.contains(q): yq = np.array([(tw[on_[j + 2][1]] if j + 2 < len(on_) else q).x - p.x, (tw[on_[j + 2][1]] if j + 2 < len(on_) else q).y - p.y]); put('wires', p.x, p.y, 0., [r2(q.x - p.x), r2(q.y - p.y), r2(gy(q.x, q.y) - gy(p.x, p.y))], seen_[i][1], r2(24 + 6 * ((on_[j + 1][1] * 7) % 3) / 2), r2(seen_[i][0]), r2(towards(*yq)), tall=True, weight=1.5)
    # masts of the telephone companies on the roofs of higher houses
    H9 = [i for i, b in enumerate(B) if ALIVE[i] and i not in HAND and not b['part'] and 10.5 < b['h'] < 34 and 90 < b['g'].area < 1500 and b['use'] in (0, 1, 2, 3)]; r9 = np.random.default_rng(5); last = []
    for i in r9.permutation(H9)[:4000]:
        p = B[i]['g'].representative_point()
        if B[i]['g'].buffer(-2.2).contains(p) and all((p.x - a) ** 2 + (p.y - b) ** 2 > 330 ** 2 for a, b in last) and BOX_.contains(p): last.append((p.x, p.y)); b = B[i]; put('roofmast', p.x, p.y, float(i * 41 % 360), int(i % 3), tall=True, y=(b['lo'] + b['hi']) / 2 + b['h'] - (.9 if b['h'] > 5 else .1), weight=4)
    # open drains: the rajakaluves
    ln = []; [ln.append(l) for r in raw('water') if r['class'] in ('drain', 'ditch', 'canal', 'stream') for l in getattr(loc(r['geometry']), 'geoms', [loc(r['geometry'])]) if l.geom_type == 'LineString']
    for l in ln:
        q = l.intersection(BOX_)
        for s in getattr(q, 'geoms', [q]):
            if s.geom_type == 'LineString' and s.length > 12: w = 3.6 if s.length > 700 else 2.4 if s.length > 250 else 1.5; run('drain', s.simplify(.4), w, keep=lambda p, w=w: free(p.buffer(w / 2 + .3), .5, .4), step=5, weight=1.6)
    # shrines at the wayside: temples of the list of places that have no house of their own
    P9 = raw('places'); SHR = []; hold = STRtree([b['g'] for b in B if b['use'] == 5 and not b['gone']] or [Point(1e6, 1e6)])
    for lon, lat, t in __import__('extra').load().get('pois', ()):      # small temples and markets that the owner's map file has as a point
        if t.get('amenity') not in ('place_of_worship', 'marketplace'): continue
        g = Point(*map(float, project(lon, lat)))
        if not BOX_.contains(g): continue
        if t['amenity'] == 'marketplace': market(g)
        elif t.get('religion') == 'hindu' and not len(hold.query(g, 'dwithin', 12)): SHR.append((g.x, g.y)); COUNT['mapped shrine'] += bool(wayside('shrine', g, 14, 1.7, int(dice.integers(99))))
    for r in P9:
        c = r['basic_category']; g = Point(*map(float, project(*shapely.from_wkb(r['geometry']).coords[0]))); sure = r['confidence'] or 0
        if NOTHOLY.search((r['names'] or {}).get('primary') or '') and c == 'hindu_place_of_worship' or c == 'hindu_place_of_worship' and any(abs(g.x - a) + abs(g.y - b) < 45 for a, b in SHR): continue
        if not BOX_.contains(g) or sure < .5: continue
        if c == 'hindu_place_of_worship' and not len(hold.query(g, 'dwithin', 22)): wayside('shrine', g, 26, 1.7, int(dice.integers(99)))
        elif c in ('farmers_market', 'market', 'market_stall') and sure > .55: market(g)
def wayside(what, g, reach, r, *more, weight=6):
    """The free spot nearest to g beside a street, looking at it."""
    b = road(g.x, g.y, reach + 20)
    if not b: return False
    u = np.array([g.x - b[3], g.y - b[4]]); u = u / max(np.hypot(*u), .1); t = np.array([-u[1], u[0]])
    for s in sorted(np.arange(-reach, reach + 1, 2.), key=abs):
        for side in (1, -1):
            c = np.array([b[3], b[4]]) + t * s + u * side * (b[2] + r + .9); f = road(*c, 30)
            if f and .6 < f[0] - r < 3 and free(Point(*c).buffer(r), .5, .35): return put(what, *c, towards(f[3] - c[0], f[4] - c[1]), *more, weight=weight)
    return False
def market(g):
    n = 0
    for k in range(14): n += bool(wayside('stall', Point(g.x + dice.normal(0, 16), g.y + dice.normal(0, 16)), 14, 1.25, int(dice.integers(999)), weight=4))
# ---------------------------------------------------------------- by rule: old trees with a seat of stone, shrines, empty sites
def rules():
    f = os.path.join(STAGE, 'things.pkl')
    if os.path.exists(f):
        tp, tk, ts = pickle.load(open(f, 'rb'))['trees']; tp = np.asarray(tp, float); old = [i for i in np.flatnonzero((np.asarray(ts) > 24) & np.isin(tk, (0, 1)))]; last = []; zn = LO.zone(tp[:, 0], tp[:, 1])
        for i in np.random.default_rng(3).permutation(old):
            p = Point(*tp[i]); b = road(p.x, p.y, 12)
            if b and b[0] < 9 and all((p.x - a) ** 2 + (p.y - c) ** 2 > (170 if LO.ZONES[zn[i]] in ('old', 'pete', 'village') else 420) ** 2 for a, c in last) and free(p.buffer(1.9), .4, .4): last.append((p.x, p.y)); put('katte', p.x, p.y, towards(b[3] - p.x, b[4] - p.y), int(i % 99), weight=4)
    # empty sites: squares of 12 m by a small street, with nothing on them and houses near by
    r9 = np.random.default_rng(8); taken_ = STRtree(DONE or [Point(1e6, 1e6)]); field_ = STRtree([g for g, t in grounds if t.get('landuse') in ('farmland', 'orchard', 'military', 'railway', 'grass', 'forest', 'plant_nursery', 'education') or t.get('leisure') or t.get('natural') in ('wood', 'wetland', 'scrub') or t.get('amenity') in ('school', 'college', 'university', 'hospital') or t.get('aeroway')] or [Point(1e6, 1e6)]); each = collections.Counter(); texts = [('SITE FOR SALE', 'ನಿವೇಶನ ಮಾರಾಟಕ್ಕಿದೆ'), ('THIS SITE BELONGS TO THE OWNER', 'ಈ ನಿವೇಶನ ಮಾರಾಟಕ್ಕಿಲ್ಲ'), ('SITE FOR SALE', 'ಸೈಟ್ ಮಾರಾಟಕ್ಕಿದೆ'), ('DO NOT DUMP GARBAGE HERE', 'ಇಲ್ಲಿ ಕಸ ಹಾಕಬೇಡಿ')]
    for k in r9.permutation(len(RD)):
        e, l = RD[k], RL[k]
        if e['c'] not in (4, 5, 6) or l.length < 40: continue
        for s in np.arange(12 + r9.random() * 20, l.length - 10, 31):
            c = l.interpolate(s); d = l.interpolate(s + 1); t = np.array([d.x - c.x, d.y - c.y]); t /= max(np.hypot(*t), .01); n = np.array([-t[1], t[0]]) * (1 if r9.random() < .5 else -1); w = max(e['wl'], e['wr']); m = np.array([c.x, c.y]) + n * (w + 8.2); sq = Polygon([m + t * a + n * b for a, b in ((-5, -6), (5, -6), (5, 6), (-5, 6))]); cell = (int(m[0] // 256), int(m[1] // 256))
            if each[cell] >= 5 or not free(sq, .5, .6) or len(taken_.query(sq, 'intersects')) or len(field_.query(sq, 'intersects')) or len(T1.query(Point(*m), 'dwithin', 30)) < 3: continue
            each[cell] += 1; q = r9.random(); z = LO.ZONES[int(LO.zone(m[0], m[1])[0])]; front = m - n * 5.2; yaw = towards(*-n)
            if q < .42: en, kn = texts[int(r9.integers(len(texts)))]; put('board', *front, yaw + float(r9.normal(0, 6)), dict(sign=sign(en, 'site', kn)), int(r9.integers(9)), weight=2)
            if q > .3: a = m - n * (4.4 if q < .7 else 0) + t * r9.normal(0, 2.5); put('rubbish', *a, float(r9.random() * 360), int(r9.integers(1 << 12)), weight=5)
            if q > .62: a = m + n * 2 + t * r9.normal(0, 2); put(['sand', 'bricks', 'bricks', 'sand'][int(r9.integers(4))], *a, float(r9.random() * 360), int(r9.integers(9)), weight=2.5)
            if q < .5: run('posts', LineString([m + t * a + n * b for a, b in ((-5, -5.6), (-5, 6), (5, 6), (5, -5.6))]), 1.3, step=2.4, keep=lambda p: free(p, .3, .3), weight=1)
        # a small shrine now and then where streets of the older quarters meet
    for z, gap in (('pete', 190), ('old', 260), ('dense', 230), ('village', 420), ('builder', 620)):
        last = []
        for k in r9.permutation(len(RD))[:6000]:
            c = RL[k].interpolate(7)
            if RD[k]['c'] in (3, 4, 5, 6) and all((c.x - a) ** 2 + (c.y - b) ** 2 > gap ** 2 for a, b in last) and LO.ZONES[int(LO.zone(c.x, c.y)[0])] == z and BOX_.contains(c) and wayside('shrine', c, 12, 1.7, int(r9.integers(99))): last.append((c.x, c.y))
def finish():
    for D_, kind in ((CELLS, 'auto'), (TALL, 'skyline')):
        for (i, j), items in sorted(D_.items()):
            x, z = (i + .5) * CS, (j + .5) * CS; y = min(q[0][3] for q in items); out = []
            for q, _ in items:
                q = [q[0], r2(q[1] - x), r2(q[2] - z), r2(q[3] - y), r2(q[4] % 360), *q[5:]]; out.append(q)
            far_ = max(np.hypot(q[1], q[2]) for q in out) + 4; OUT.append(dict(name=f'{kind} {i} {j}', kind=kind, x=r2(x), z=r2(z), y=r2(y), yaw=0, r=r2(far_), h=40 if kind == 'skyline' else 5, items=out))
    print('by rule:', dict(COUNT), 'squares', len(CELLS), len(TALL))
def signs_in():      # called when the letters have their places
    for o in OUT:
        for q in o.get('items', []):
            for v in q:
                if isinstance(v, dict) and v.get('sign'): v['sign'] = AT[v['sign']]
parks(); others(); points(); rules(); finish()
