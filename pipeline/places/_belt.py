"""What the places of the Outer Ring Road and Whitefield share (hsr.py, krpuram.py, hoodi.py, whitefield.py run it first, inside the names of x_places3d.py). The builders: src/features/places3d/more/belt.ts, east.ts, east_open.ts.
own(): a house of the map by a point in or beside it, with `doors` = the sides that look at the given points; nothing is built where the map has no such house."""
CARRY = {}
def lk(*a): return [CARRY.setdefault((e, k), dict(sign=sign(e, 'crown', k))) for e, k in a]
DONE = set()
def at(la, lo, area=200, most=1e9, r=45):
    p = Point(ll(la, lo)); I = sorted((i for i in T1.query(p.buffer(r)) if area < B[i]['g'].area < most and not B[i]['part'] and not B[i]['gone'] and B[i]['g'].distance(p) < r), key=lambda i: B[i]['g'].distance(p)); return I[0] if I else None
def ends_(o, k): a = o['ring']; p, q = np.array(a[k]), np.array(a[(k + 1) % len(a)]); return p + [o['x'], o['z']], q + [o['x'], o['z']]
def side(o, la, lo, least=6.):
    """The side that looks best at a place: near it, turned to it, long."""
    t = np.array(ll(la, lo)); best = None
    for k in range(len(o['ring'])):
        p, q = ends_(o, k); L = np.hypot(*(q - p)); m = (p + q) / 2
        if L < least: continue
        d = (q - p) / L; n = np.array([-d[1], d[0]]); s_ = Polygon(o['ring']); n = -n if s_.contains(Point(m - [o['x'], o['z']] + n * .4)) else n; v = t - m; w = np.hypot(*v); c = n @ v / max(w, .1)
        if c <= .1: continue
        v = w - c * 40 - min(L, 50) * .5
        if best is None or v < best[0]: best = (v, k, m, n)
    return best
def lay(o, d=None):
    """The floor lies as high as the ground before the way in."""
    if d is None: return o
    y = max(gy(*(d[2] + d[3] * s)) for s in (1, 4)) + .14; o['drop'] = r2(max(.6, o['drop'] - (o['y'] - y))); o['y'] = r2(y); return o
def own(name, la, lo, kind, doors=(), area=200, i=None, **o):
    i = at(la, lo, area) if i is None else i
    if i is None: print('NOT ON THE MAP', name, la, lo); return
    if i in DONE or i in HAND: print('twice', name, la, lo); return
    DONE.add(i); o = built(name, i, kind, **o); D = [q for q in (side(o, *d) for d in doors) if q]; 
    if not D and doors:      # the side that looks at the nearest street instead
        L = [math.dist(o['ring'][k], o['ring'][(k + 1) % len(o['ring'])]) for k in range(len(o['ring']))]; k = min(range(len(L)), key=lambda k: 1e6 - L[k] if L[k] < 6 else o['front'][k] - min(40, L[k]) * .5); p, q = ends_(o, k); m = (p + q) / 2; d = (q - p) / L[k]; n = np.array([-d[1], d[0]]); n = -n if B[i]['g'].contains(Point(m + n * .4)) else n; D = [(0, k, m, n)]
    o['doors'] = [q[1] for q in D]; lay(o, D[0] if D else None); print(name, round(B[i]['g'].area), 'm2 h', o['h'], 'map h', round(B[i]['h'], 1), 'sides', len(o['ring']), 'doors', o['doors']); return o
def park(L, looks=('bands', 'curtain', 'fins', 'grid')):
    """Blocks of a tech park by the builder of the others: (name, lat, lon, letters, height or 0)."""
    for k, (n, la, lo, s_, h) in enumerate(L):
        i = at(la, lo, 900)
        if i is None or i in HAND: print('no block', n, la, lo); continue
        DONE.add(i); o = built(n, i, 'tech', look=looks[k % len(looks)], **(dict(sign=sign(s_, 'crown')) if s_ else {}), **(dict(h=h) if h else {}))
def lane(x, z, big=True): return road(x, z, 70, big=big)
def kerb(name, la, lo, look, L, sg=None, big=True):
    """On the footpath, clear of houses and lanes; slid along the street till there is room, shorter if there is none."""
    x, z = ll(la, lo); b = lane(x, z, big) or lane(x, z, False)
    if not b: print('no street', name); return
    u = np.array([x - b[3], z - b[4]]) / max(b[1], .1); t = np.array([-u[1], u[0]]); best = None
    for w in (1, -1):
        for d in np.arange(1.5, 7, .5):
            for s_ in range(-45, 46, 5):
                q = np.array([b[3], b[4]]) + u * w * (b[2] + d) + t * s_; e = lane(*q, False)
                if not e: continue
                v_ = np.array([e[3], e[4]]) - q; v_ /= max(np.hypot(*v_), .1); t_ = np.array([-v_[1], v_[0]]); g = LineString([q - t_ * L / 2, q + t_ * L / 2]).buffer(1.4, cap_style=2)
                if any(B[i]['g'].intersects(g) for i in T1.query(g)) or any(RL[j].distance(g) < max(RD[j]['wl'], RD[j]['wr']) + .1 for j in RT.query(g.buffer(16))) or rails.on([q], 6)[0] or any(math.hypot(o['x'] - q[0], o['z'] - q[1]) < (o.get('long', 6) + L) / 2 for o in OUT if o['kind'] == 'kerbside'): continue
                v = d + abs(s_) * .08 + (0 if w > 0 else 3)
                if best is None or v < best[0]: best = (v, q, v_)
    if best is None: return kerb(name, la, lo, look, L - 3, sg, big) if L > 5 else print('no room', name, la, lo)
    q = best[1]; spot(name, 'kerbside', *q, towards(*best[2]), L / 2 + 2, 3.6, look=look, long=L, **(dict(sign=sign(*sg)) if sg else {}))
def crowd(name, kn, P, H_=()):
    """A junction as it is: bus bays with their name, people, hawkers."""
    for k, (la, lo) in enumerate(P): kerb(f'{name.title()} bus bay {k}', la, lo, 'bus', 12, (name, 'crown', kn))
    for k, (la, lo) in enumerate(H_): kerb(f'{name.title()} hawkers {k}', la, lo, 'hawk', 10)
WEAR = lambda: lk(('SAREES', 'ಸೀರೆಗಳು'), ('MENS WEAR', 'ಪುರುಷರ ಉಡುಪು'), ('MOBILES', 'ಮೊಬೈಲ್ಸ್'), ('JEWELLERS', 'ಆಭರಣ ಮಳಿಗೆ'), ('SHOES  &  BAGS', 'ಪಾದರಕ್ಷೆ'), ('BAKERY', 'ಬೇಕರಿ'), ('MEDICALS', 'ಔಷಧಿ ಅಂಗಡಿ'), ('DARSHINI', 'ದರ್ಶಿನಿ'), ('OPTICALS', 'ಕನ್ನಡಕ'), ('KIDS WEAR', 'ಮಕ್ಕಳ ಉಡುಪು'))
MALLS = lambda: lk(('FASHION', 'ಫ್ಯಾಷನ್'), ('FOOD COURT', 'ಫುಡ್ ಕೋರ್ಟ್'), ('CINEMA', 'ಸಿನಿಮಾ'), ('ELECTRONICS', 'ಎಲೆಕ್ಟ್ರಾನಿಕ್ಸ್'), ('COFFEE', 'ಕಾಫಿ'), ('BOOKS', 'ಪುಸ್ತಕಗಳು'), ('SPORTS', 'ಕ್ರೀಡೆ'), ('TOYS', 'ಆಟಿಕೆ'))
def stacks(la, lo, r, most=10, least=60, up=(10.2, 16.5)):
    """The houses in the first row round a junction become shops under stacked boards."""
    p = Point(ll(la, lo)); n = 0
    for i in sorted((i for i in T1.query(p.buffer(r)) if least < B[i]['g'].area < 700 and not B[i]['part'] and not B[i]['gone'] and i not in DONE and i not in HAND), key=lambda i: B[i]['g'].distance(p)):
        c = B[i]['g'].centroid; b = road(c.x, c.y, 60, big=True)
        if n >= most: break
        if not b: continue
        q = shapely.ops.nearest_points(B[i]['g'], Point(b[3], b[4]))[0]
        if b[0] > 24 or any(j != i and B[j]['g'].area > 25 and B[j]['g'].distance(LineString([q, (b[3], b[4])])) < .3 for j in T1.query(LineString([q, (b[3], b[4])]).buffer(1))): continue
        DONE.add(i); u, h = unproject(b[3], b[4])[::-1]; o = built(f'Shops at {la:.4f} {n}', i, 'outlet', look='stack', hoard=n % 3 == 0, letters=WEAR() if callable(WEAR) else WEAR, h=max(up[0], min(up[1], B[i]['h']))); d = side(o, float(u), float(h), 4); lay(o, d)
        if d: o['room'] = r2(max(.4, min([99.] + [RL[j].distance(Point(d[2])) - max(RD[j]['wl'], RD[j]['wr']) for j in RT.query(Point(d[2]).buffer(30))])))
        n += 1
    print('shops at', la, lo, n)
def carry(la, lo):
    if CARRY: x, z = ll(la, lo); spot('Letters', 'eastletters', x, z, 0, 1, 1, items=[['letters', 0, 0, *CARRY.values()]])
def gateway(name, la, lo, en, kn='', h=6.6, style='gate', r=60):
    """A gate over the way in nearest to a place; called from arches()."""
    p = Point(ll(la, lo)); I = [i for i, e in enumerate(E) if e['wheels'] and not e['bridge'] and not e['tunnel'] and e['c'] not in (0, 1, 2, 3) and e['len'] > 24 and LineString(e['p']).distance(p) < r]
    if not I: print('no way in for', name); return
    i = min(I, key=lambda i: LineString(E[i]['p']).distance(p)); l = LineString(E[i]['p']); q = l.interpolate(l.project(p)); w = max(E[i]['wl'], E[i]['wr']) + 1.7; d = max(12., min(l.length - 12, l.project(p)))
    m = l.interpolate(d); hit = [j for j in T1.query(m.buffer(w + 1)) if B[j]['g'].distance(m) < w and B[j]['g'].area > 60]
    if hit: print('no room for the gate', name); return
    for j in T1.query(m.buffer(w + 1.5)):
        if B[j]['g'].distance(m) < w + 1.2: take(j, name)
    s0 = l.project(p); end = l.coords[0] if d < l.length / 2 else l.coords[-1]; arch(name, [i], end, d if end == l.coords[0] else l.length - d, kn, en, style, h)
