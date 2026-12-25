"""JP Nagar and Bannerghatta Road by hand. Run by x_places3d.py inside its own names. The builders: src/features/places3d/more/south*.ts and tech. From the map: where, outlines, Kannada names. From general knowledge: storeys, colours, looks."""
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
MALLS = lk(('FASHION', 'ಫ್ಯಾಷನ್'), ('CINEMAS', 'ಸಿನಿಮಾ'), ('FOOD COURT', 'ಫುಡ್ ಕೋರ್ಟ್'), ('BOOKS', 'ಪುಸ್ತಕಗಳು'), ('SHOES', 'ಪಾದರಕ್ಷೆ'), ('ELECTRONICS', 'ಎಲೆಕ್ಟ್ರಾನಿಕ್ಸ್'), ('JEWELLERY', 'ಆಭರಣ'), ('TOYS', 'ಆಟಿಕೆ'))
mono('Shree Meenakshi Sundareshwara Temple', at(12.87484, 77.59425, 1500), 'southkovil', 98, 25, look='meenakshi', sign=sign('SHREE MEENAKSHI TEMPLE', 'temple', 'ಮೀನಾಕ್ಷಿ ದೇವಸ್ಥಾನ'))
mono('Royal Meenakshi Mall', at(12.87574, 77.59561, 3000), 'southmall', 285, 24, look='meenakshi', floors=5, letters=MALLS, sign=sign('ROYAL MEENAKSHI MALL', 'crown', 'ರಾಯಲ್ ಮೀನಾಕ್ಷಿ ಮಾಲ್'))
def iimb():      # beside Bannerghatta Road, where the drive goes in
    x, z = ll(12.89696, 77.60045); b = road(x, z, 60, big=True) or road(x, z, 90); u = np.array([x - b[3], z - b[4]]); u /= max(np.hypot(*u), .1); q = np.array([b[3], b[4]]) + u * (b[2] + 7.5); lo_, la_ = unproject(*q); print('IIMB gate', la_, lo_, b[5]['name'], round(b[1], 1)); spot('IIM Bangalore gate', 'southstonegate', *q, towards(*-u), 14, 7, half=4.6, sign=sign('IIM  BANGALORE', 'crown', 'ಐ ಐ ಎಂ ಬೆಂಗಳೂರು'))
iimb()
for n, la, lo, a, fl in [('IIM Bangalore', 12.89645, 77.60171, 2500, 2), ('IIM Bangalore classrooms', 12.89480, 77.60137, 3000, 2)]: mono(n, at(la, lo, a), 'southcollege', 285, 11, look='christ' if 0 else 'stone', floors=fl, sign=sign('IIM  BANGALORE', 'crown', 'ಐ ಐ ಎಂ ಬೆಂಗಳೂರು'))
def gates():
    x, z = ll(12.8757, 77.5957); spot('Letters', 'eastletters', x, z, 0, 1, 1, items=[['letters', 0, 0, *CARRY.values()]])
