"""mono() and stand() of central.py, for the areas of the north."""
def mono(name, ids, kind, face, h, tol=.35, hide_=(), door=None, **o):
    t = math.radians(face); yaw = math.atan2(-math.sin(t), -math.cos(t)); c, s = math.cos(yaw), math.sin(yaw); G = []
    for i in ids: g = B[i]['g']; G.append(max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g)
    f = lambda q: np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1); A = np.concatenate([f(np.array(g.exterior.coords)) for g in G]); m = (A.min(0) + A.max(0)) / 2; x, z = m[0] * c + m[1] * s, -m[0] * s + m[1] * c
    def rg(r):
        a = (f(np.array(shapely.LinearRing(r).simplify(tol).coords)[:-1]) - m); k = sum(p[1] * q[0] - p[0] * q[1] for p, q in zip(a, np.roll(a, -1, 0))); return [[r2(p[0]), r2(p[1])] for p in (a if k > 0 else a[::-1])]
    Y = [gy(*p) for g in G for p in g.exterior.coords]; d = A.max(0) - A.min(0); hi = max(Y)
    if door:      # the floor lies as high as the ground before the doors (points of the frame, metres), not as the highest corner
        W = lambda p: (p[0] * c + p[1] * s + x, -p[0] * s + p[1] * c + z); was = hi; hi = max(gy(*W(p)) for p in door); print(name, 'floor lowered by', round(was - hi, 1), 'lowest corner', round(hi - min(Y), 1))
    print(name, 'falls', round(hi - min(Y), 1), 'm; before the front', [round(gy((p * c) + (d[1] / 2 + q) * s + x, -(p * s) + (d[1] / 2 + q) * c + z) - hi, 1) for p in (-d[0] / 4, 0, d[0] / 4) for q in (3, 12)])
    for i in [*ids, *hide_]: HAND.add(i); take(i, name)
    OUT.append(dict(name=name, kind=kind, x=r2(x), z=r2(z), y=r2(hi + .14), drop=r2(hi - min(Y) + .5), yaw=r2(math.degrees(yaw)), r=r2(np.hypot(*(A - m).T).max()), h=h, w=r2(d[0]), d=r2(d[1]), rings=[rg(g.exterior.coords) for g in G], holes=[rg(q.coords) for g in G for q in g.interiors if Polygon(q).area > 40], **o)); return OUT[-1]
at = lambda la, lo: near(la, lo)
def stand(name, kind, la, lo, face, r, h, off=0., **o):
    """Free on the ground; pushed off the street till `off` metres from its edge."""
    x, z = ll(la, lo); b = road(x, z, 60)
    if b and b[0] < off: u = np.array([x - b[3], z - b[4]]) / max(b[1], .1); x, z = b[3] + u[0] * (b[2] + off), b[4] + u[1] * (b[2] + off)
    t = math.radians(face); b = road(x, z, 60); print(name, 'metres from the street', round(b[0], 1) if b else '-', 'in houses', [i for i in T1.query(Point(x, z).buffer(2)) if B[i]['g'].distance(Point(x, z)) < 2]); return spot(name, kind, x, z, towards(-math.sin(t), -math.cos(t)), r, h, **o)
