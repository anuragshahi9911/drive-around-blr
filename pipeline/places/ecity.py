"""Electronic City by hand: the campus of Infosys, Velankani, the gates. Run by x_places3d.py inside its own names. The builders: src/features/places3d/more/south*.ts and tech. From the map: where, outlines, Kannada names. From general knowledge: storeys, colours, looks."""
def mono(name, i, kind, face, h, tol=.35, hide_=(), **o):
    """A model with a front of its own: turned so that +z looks to `face` (degrees of the compass; None: to the nearest big street); rings: the outline of the map in that frame, w and d the box round it (+x is LEFT as one looks at the front)."""
    if i is None: print('no outline', name); return
    if i in HAND: print('twice', name); return
    g = B[i]['g']; g = max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g
    if face is None or face == 'street':      # square to the side of the box that looks at the street
        e = np.array(g.minimum_rotated_rectangle.exterior.coords); b = road(g.centroid.x, g.centroid.y, 90, big=face == 'street') or road(g.centroid.x, g.centroid.y, 120); v = np.array([b[3] - g.centroid.x, b[4] - g.centroid.y]); U = [(e[1] - e[0]), (e[2] - e[1])]; U = [u / np.hypot(*u) for u in U]; u = max([*U, *[-u for u in U]], key=lambda u: u @ v); yaw = math.atan2(*u)
    else: t = math.radians(face); yaw = math.atan2(-math.sin(t), -math.cos(t))
    c, s = math.cos(yaw), math.sin(yaw); f = lambda q: np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1); A = f(np.array(g.exterior.coords)); m = (A.min(0) + A.max(0)) / 2; x, z = m[0] * c + m[1] * s, -m[0] * s + m[1] * c
    def rg(r): a = f(np.array(shapely.LinearRing(r).simplify(tol).coords)[:-1]) - m; k = sum(p[1] * q[0] - p[0] * q[1] for p, q in zip(a, np.roll(a, -1, 0))); return [[r2(p[0]), r2(p[1])] for p in (a if k > 0 else a[::-1])]
    Y = [gy(*p) for p in g.exterior.coords]; d = A.max(0) - A.min(0); hi = max(Y); HAND.add(i); take(i, name)
    for j in hide_: HAND.add(j); take(j, name)
    OUT.append(dict(name=name, kind=kind, x=r2(x), z=r2(z), y=r2(hi + .14), drop=r2(hi - min(Y) + .5), yaw=r2(math.degrees(yaw)), r=r2(np.hypot(*(A - m).T).max()), h=h, w=r2(d[0]), d=r2(d[1]), rings=[rg(g.exterior.coords)], holes=[rg(q.coords) for q in g.interiors if Polygon(q).area > 40], **o)); q = OUT[-1]
    w = np.array([math.sin(yaw), math.cos(yaw)]); v = np.array([w[1], -w[0]]); room = 99.      # metres from the front to the edge of the next street: canopies and steps keep within
    for t in (-.3, -.15, 0, .15, .3): m_ = np.array([x, z]) + w * d[1] / 2 + v * d[0] * t; l = LineString([m_, m_ + w * 40]); room = min([room, *[max(0., Point(m_).distance(l.intersection(RL[k])) - max(RD[k]['wl'], RD[k]['wr'])) for k in RT.query(l) if l.intersects(RL[k])]])
    q['room'] = r2(room)
    if kind in ('southkovil', 'southglasspyramid', 'southttmc', 'southmall', 'southcollege', 'southcorner', 'souththeatre', 'southcampus', 'southrotunda'):      # the floor as high as the ground before the front, not as the highest corner of a sloping house
        e = min(gy(*(np.array([x, z]) + w * (d[1] / 2 + 2) + v * d[0] * t)) for t in (-.3, 0, .3)) + .3
        if e < q['y']: q['drop'] = r2(max(.6, q['drop'] - (q['y'] - e))); q['y'] = r2(e)
    return q
def at(la, lo, area=0, far=25):
    p = Point(ll(la, lo)); I = [i for i in T1.query(p.buffer(far)) if B[i]['g'].area > area and not B[i]['part'] and not B[i]['gone'] and i not in HAND]; return min(I, key=lambda i: B[i]['g'].distance(p), default=None)
def stand(name, kind, la, lo, face, r, h, off=0., **o):
    """Free on the ground; pushed off the street till `off` metres from its edge; face None: to that street."""
    x, z = ll(la, lo); b = road(x, z, 60)
    if b and b[0] < off: u = np.array([x - b[3], z - b[4]]) / max(b[1], .1); x, z = b[3] + u[0] * (b[2] + off), b[4] + u[1] * (b[2] + off)
    t = math.radians(face or 0); yaw = towards(b[3] - x, b[4] - z) if face is None else towards(-math.sin(t), -math.cos(t)); b = road(x, z, 60); print(name, 'metres from the street', round(b[0], 1) if b else '-', 'in houses', [i for i in T1.query(Point(x, z).buffer(2)) if B[i]['g'].distance(Point(x, z)) < 2]); return spot(name, kind, x, z, yaw, r, h, **o)
CARRY = {}      # extra letters of a model: they get their place in the picture as `items` of one empty place (east.ts: eastletters)
def lk(*a): return [CARRY.setdefault((e, k), dict(sign=sign(e, 'crown', k))) for e, k in a]
def kerb(name, la, lo, kind, L, h, toward=None, **o):
    """On the footpath beside the street nearest to (la, lo), clear of houses and of the asphalt; shorter if there is no room."""
    x, z = ll(la, lo); b = road(x, z, 60)
    if b is None: print('no street', name); return
    if b[1] < .5: print('on the middle', name); x += 3
    u = np.array([x - b[3], z - b[4]]); u /= max(np.hypot(*u), .1); t = np.array([-u[1], u[0]]); best = None
    for d in np.arange(1.3, 6, .35):
        for s_ in range(-24, 25, 3):
            q = np.array([b[3], b[4]]) + u * (b[2] + d) + t * s_; g = LineString([q - t * L / 2, q + t * L / 2]).buffer(1.15, cap_style=2)
            if any(B[i]['g'].intersects(g) for i in T1.query(g)) or any(RL[j].distance(g) < max(RD[j]['wl'], RD[j]['wr']) - .25 for j in RT.query(g.buffer(14))) or any(math.hypot(q[0] - p['x'], q[1] - p['z']) < L / 2 + p['r'] and p['kind'] == kind for p in OUT): continue
            v = d + abs(s_) * .1
            if best is None or v < best[0]: best = (v, q)
    if best is None: return kerb(name, la, lo, kind, L - 3, h, **o) if L > 6 else print('no room', name, la, lo)
    q = best[1]; return spot(name, kind, *q, towards(-u[0], -u[1]), L / 2 + 2, h, long=L, **o)
# ----------------------------------------------------------------
INF = sign('INFOSYS', 'crown', 'ಇನ್ಫೋಸಿಸ್')
mono('Infosys glass pyramid', at(12.84985, 77.66735, 900, 45), 'southglasspyramid', None, 25)
mono('Terminal Food Court', at(12.84931, 77.66725, 1500, 30), 'southrotunda', 180, 15, sign=sign('FOOD COURT', 'crown', 'ಫುಡ್ ಕೋರ್ಟ್'))
for n, la, lo, a, f_, look, fl in [('Infosys B30', 12.84958, 77.66597, 2000, 190, 'curve', 4), ('Infosys B32, the round window', 12.84945, 77.66660, 2000, 190, 'drum', 5), ('Infosys B34', 12.85074, 77.66600, 4000, 180, 'curve', 5), ('Infosys B38', 12.85061, 77.66678, 4000, 190, 'curve', 5), ('Infosys B28', 12.85103, 77.66528, 3500, 100, 'curve', 5), ('Infosys B42', 12.85164, 77.66640, 4000, 190, 'curve', 4), ('Infosys B20', 12.84865, 77.66619, 1800, 180, 'curve', 4), ('Infosys B22', 12.84802, 77.66613, 1800, 0, 'curve', 4), ('Infosys B15', 12.84833, 77.66534, 2500, 180, 'curve', 4), ('Velankani 1', 12.84903, 77.65828, 4000, 275, 'curve', 5), ('Velankani 2', 12.85012, 77.65926, 2500, 275, 'curve', 6)]: mono(n, at(la, lo, a), 'southcampus', f_, fl * 4 + 5, look=look, floors=fl, sign=INF if n[0] == 'I' else sign('VELANKANI', 'crown', 'ವೆಲಂಕಣಿ'))
def gate_(name, la, lo, s_, tone, half):
    x, z = ll(la, lo); b = road(x, z, 120)
    if b is None: print('no street', name); return
    u = np.array([x - b[3], z - b[4]]); u /= max(np.hypot(*u), .1); t = np.array([-u[1], u[0]]); best = None
    for d in np.arange(7, 26, 1.5):
        for v in range(-45, 46, 3):
            q = np.array([b[3], b[4]]) + u * (b[2] + d) + t * v; g = LineString([q - t * (half + 11), q + t * (half + 11)]).buffer(5); hit = sum(B[i]['g'].intersection(g).area for i in T1.query(g)); on = sum(RL[j].buffer(RD[j]['wl']).intersection(g).area for j in RT.query(g.buffer(12))); c = hit * 1. + on * 2. + d + abs(v) * .3
            if best is None or c < best[0]: best = (c, q, hit, on)
    c, q, hit, on = best; lo_, la_ = unproject(*q); print(name, round(la_, 5), round(lo_, 5), 'street', b[5]['name'], 'built', round(hit), 'road', round(on))
    if hit > 30 or on > 15: print('no room', name); return
    spot(name, 'southtechgate', *q, towards(*-u), half + 14, 7, half=half, tone=tone, sign=s_)
gate_('Infosys gate', 12.85025, 77.66406, INF, 0x1c5fa0, 7.)
gate_('Wipro gate', 12.84709, 77.66400, sign('WIPRO', 'crown', 'ವಿಪ್ರೋ'), 0x3a3f8a, 7.)
gate_('Velankani gate', 12.84990, 77.65775, sign('VELANKANI', 'crown', 'ವೆಲಂಕಣಿ'), 0x8a2f3a, 5.)
