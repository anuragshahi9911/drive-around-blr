"""What MG Road, Cubbon Park, Majestic and the old city have by hand (src/features/places3d/more/central*.ts). Run by x_places3d.py in the middle of its own names.
mono(): a model with a front of its own: its frame is turned so that +z looks to `face` (degrees of the compass), `rings` are the map's outlines in that frame (+x is LEFT as one looks at the front, the world is mirrored), w and d the box round them.
From the map: where, outlines. From general knowledge: storeys, colours, looks. Heights that the map has wrong are given here with h."""
def mono(name, ids, kind, face, h, tol=.35, hide_=(), **o):
    t = math.radians(face); yaw = math.atan2(-math.sin(t), -math.cos(t)); c, s = math.cos(yaw), math.sin(yaw); G = []
    for i in ids: g = B[i]['g']; G.append(max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g)
    f = lambda q: np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1); A = np.concatenate([f(np.array(g.exterior.coords)) for g in G]); m = (A.min(0) + A.max(0)) / 2; x, z = m[0] * c + m[1] * s, -m[0] * s + m[1] * c
    def rg(r):
        a = (f(np.array(shapely.LinearRing(r).simplify(tol).coords)[:-1]) - m); k = sum(p[1] * q[0] - p[0] * q[1] for p, q in zip(a, np.roll(a, -1, 0))); return [[r2(p[0]), r2(p[1])] for p in (a if k > 0 else a[::-1])]
    Y = [gy(*p) for g in G for p in g.exterior.coords]; d = A.max(0) - A.min(0); hi = max(Y)
    for i in [*ids, *hide_]: HAND.add(i); take(i, name)
    OUT.append(dict(name=name, kind=kind, x=r2(x), z=r2(z), y=r2(hi + .14), drop=r2(hi - min(Y) + .5), yaw=r2(math.degrees(yaw)), r=r2(np.hypot(*(A - m).T).max()), h=h, w=r2(d[0]), d=r2(d[1]), rings=[rg(g.exterior.coords) for g in G], holes=[rg(q.coords) for g in G for q in g.interiors if Polygon(q).area > 40], **o)); return OUT[-1]
at = lambda la, lo: near(la, lo)
mono('Vidhana Soudha', [at(12.97971, 77.59065)], 'soudha', 134, 50, look='old', sign=sign("GOVERNMENT'S WORK IS GOD'S WORK", 'relief', 'ಸರ್ಕಾರದ ಕೆಲಸ ದೇವರ ಕೆಲಸ'))
mono('Vikasa Soudha', [at(12.97832, 77.58930)], 'soudha', 134, 42, look='new', hide_=[at(12.97791, 77.58982), at(12.97780, 77.58953)], sign=sign('VIKASA SOUDHA', 'relief', 'ವಿಕಾಸ ಸೌಧ'))
mono('High Court of Karnataka', [at(12.97790, 77.59261)], 'highcourt', 134, 17, sign=sign('HIGH COURT OF KARNATAKA', 'relief', 'ಕರ್ನಾಟಕ ಉಚ್ಚ ನ್ಯಾಯಾಲಯ'))
mono('State Central Library', [at(12.97436, 77.59059)], 'library', 196, 16, sign=sign('STATE CENTRAL LIBRARY', 'relief', 'ರಾಜ್ಯ ಕೇಂದ್ರ ಗ್ರಂಥಾಲಯ'))
mono('Chinnaswamy Stadium', [at(12.97881, 77.60000)], 'cricket', 180, 52, sign=sign('M CHINNASWAMY STADIUM', 'relief', 'ಎಂ ಚಿನ್ನಸ್ವಾಮಿ ಕ್ರೀಡಾಂಗಣ'))
mono('UB City', [at(12.97185, 77.59567), at(12.97174, 77.59596), at(12.97158, 77.59632), at(12.97180, 77.59650), at(12.97211, 77.59644)], 'ubcity', 204, 122, sign=sign('U B  CITY', 'relief', 'ಯು ಬಿ ಸಿಟಿ'))
mono('Visvesvaraya Towers', [at(12.98062, 77.59544)], 'vvtower', 145, 84, sign=sign('VISVESVARAYA TOWERS', 'relief', 'ವಿಶ್ವೇಶ್ವರಯ್ಯ ಗೋಪುರ'))
mono('Town Hall', [at(12.96377, 77.58579)], 'townhall', 273, 14, sign=sign('SIR PUTTANNA CHETTY TOWN HALL', 'relief', 'ಸರ್ ಪುಟ್ಟಣ್ಣ ಚೆಟ್ಟಿ ಪುರಭವನ'))
mono("St Mark's Cathedral", [at(12.97603, 77.60036)], 'stmark', 274, 24)
mono("St Mary's Basilica", [at(12.98440, 77.60426)], 'stmary', 98, 50)
mono('Russell Market', [at(12.98506, 77.60587)], 'russell', 288, 17, sign=sign('RUSSELL MARKET', 'relief', 'ರಸೆಲ್ ಮಾರುಕಟ್ಟೆ'))
mono('KR Market', [at(12.96571, 77.57627)], 'krmarket', 205, 20, sign=sign('SRI KRISHNARAJENDRA MARKET', 'relief', 'ಶ್ರೀ ಕೃಷ್ಣರಾಜೇಂದ್ರ ಮಾರುಕಟ್ಟೆ'))
mono('KSR Bengaluru station', [at(12.97820, 77.56955), at(12.97818, 77.56972)], 'ksr', 99, 17, sign=sign('KSR BENGALURU', 'relief', 'ಕೆ ಎಸ್ ಆರ್ ಬೆಂಗಳೂರು'))
mono("Tipu Sultan's Summer Palace", [at(12.95934, 77.57364)], 'tipu', 107, 11)
mono('Mayo Hall', [at(12.97410, 77.61071)], 'mayo', 4, 15, sign=sign('MAYO HALL', 'relief', 'ಮೇಯೋ ಹಾಲ್'))
mono('Public Utility Building', [at(12.97417, 77.60982)], 'utility', 358, 106, sign=sign('PUBLIC UTILITY BUILDING', 'relief', 'ಸಾರ್ವಜನಿಕ ಉಪಯುಕ್ತತಾ ಕಟ್ಟಡ'))
mono('Bangalore Fort', [at(12.96281, 77.57581)], 'fort', 115, 9, sign=sign('BANGALORE FORT', 'relief', 'ಬೆಂಗಳೂರು ಕೋಟೆ'))
mono('Lalbagh Glass House', [at(12.9498, 77.58668)], 'glasshouse', 104, 17)
mono('Hudson Memorial Church', [at(12.96742, 77.58792)], 'hudson', 255, 24)
def stand(name, kind, la, lo, face, r, h, off=0., **o):
    """Free on the ground; pushed off the street till `off` metres from its edge."""
    x, z = ll(la, lo); b = road(x, z, 60)
    if b and b[0] < off: u = np.array([x - b[3], z - b[4]]) / max(b[1], .1); x, z = b[3] + u[0] * (b[2] + off), b[4] + u[1] * (b[2] + off)
    t = math.radians(face); b = road(x, z, 60); print(name, 'metres from the street', round(b[0], 1) if b else '-', 'in houses', [i for i in T1.query(Point(x, z).buffer(2)) if B[i]['g'].distance(Point(x, z)) < 2]); return spot(name, kind, x, z, towards(-math.sin(t), -math.cos(t)), r, h, **o)
stand('Vidhana Soudha name', 'stonesign', 12.97925, 77.59165, 134, 52, 3, w=14, hh=2.7, sign=sign('VIDHANA SOUDHA', 'relief', 'ವಿಧಾನ ಸೌಧ'))
stand('Kengal Hanumanthaiah statue', 'statue', 12.97980, 77.59148, 134, 52, 8, sign=sign('KENGAL HANUMANTHAIAH', 'relief', 'ಕೆಂಗಲ್ ಹನುಮಂತಯ್ಯ'))
stand('Queen Victoria statue', 'victoria', 12.97679, 77.59893, 100, 7, 9, 6.)
mono('Bandstand', [at(12.97675, 77.59380)], 'bandstand', 134, 10)
stand('Cubbon Park sign', 'stonesign', 12.97662, 77.59872, 118, 6, 3, 2., w=8, hh=2, sign=sign('CUBBON PARK', 'relief', 'ಕಬ್ಬನ್ ಉದ್ಯಾನ'))
stand('Kempegowda watch tower', 'watchtower', 12.94869, 77.58881, 90, 36, 14)
stand('Lalbagh main gate', 'parkgate', 12.95368, 77.58556, 22, 12, 8, 6., sign=sign('LALBAGH BOTANICAL GARDEN', 'relief', 'ಲಾಲ್ ಬಾಗ್ ಸಸ್ಯತೋಟ'))
stand('Palace sign', 'stonesign', 12.95932, 77.57395, 107, 5, 3, 2., w=7, hh=1.8, sign=sign("TIPU SULTAN'S SUMMER PALACE", 'relief', 'ಟಿಪ್ಪು ಸುಲ್ತಾನ್ ಬೇಸಿಗೆ ಅರಮನೆ'))
_c = Point(ll(12.97785, 77.57240)); _k = 0
for i in T1.query(_c.buffer(150)):      # the bus stand: every curved platform of the map, and the straight ones of the long distance buses
    g = B[i]['g']
    if g.geom_type == 'Polygon' and not B[i]['part'] and ((g.area > 90 and len(g.exterior.coords) >= 14 and 4 * math.pi * g.area / g.length ** 2 < .45 and g.centroid.distance(_c) < 110 and g.centroid.y < ll(12.97768, 77.57)[1])): mono('Majestic platform', [i], 'kbs', 180, 6, tone=1, sign=sign('KEMPEGOWDA BUS STATION', 'police', 'ಕೆಂಪೇಗೌಡ ಬಸ್ ನಿಲ್ದಾಣ')); _k += 1
for la, lo in [(12.97665, 77.57170), (12.97645, 77.57200)]: mono('KSRTC platform', [at(la, lo)], 'kbs', 180, 6, tone=0, sign=sign('KSRTC BUS STATION', 'police', 'ಕೆ ಎಸ್ ಆರ್ ಟಿ ಸಿ')); _k += 1
print('platforms', _k)
for n, la, lo, look, h, s, k in [('Garuda Mall', 12.97007, 77.60968, 'mall', 27, 'GARUDA MALL', 'ಗರುಡಾ ಮಾಲ್'), ('Unity Building', 12.96474, 77.58671, 'grid', 34, 'UNITY BUILDING', 'ಯೂನಿಟಿ ಕಟ್ಟಡ'), ('Barton Centre', 12.97532, 77.60507, 'bands', 44, 'BARTON CENTRE', 'ಬಾರ್ಟನ್ ಸೆಂಟರ್')]: built(n, at(la, lo), 'tech', look=look, h=h, sign=sign(s, 'crown'))
# ---- south* models that lie inside this area too (the same lines as in places/jayanagar.py)
def smono(name, i, kind, face, h, tol=.35, hide_=(), **o):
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
def sat(la, lo, area=0, far=25):
    p = Point(ll(la, lo)); I = [i for i in T1.query(p.buffer(far)) if B[i]['g'].area > area and not B[i]['part'] and not B[i]['gone'] and i not in HAND]; return min(I, key=lambda i: B[i]['g'].distance(p), default=None)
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

smono('Bull Temple', sat(12.94176, 77.56800, 900), 'bulltemple', 40, 22, sign=sign('BULL TEMPLE', 'temple', 'ದೊಡ್ಡ ಬಸವನ ಗುಡಿ'))
smono('Gavi Gangadhareshwara Temple', sat(12.94821, 77.56299, 300, 60), 'cavetemple', 305, 13, sign=sign('SRI GAVI GANGADHARESHWARA TEMPLE', 'temple', 'ಶ್ರೀ ಗವಿ ಗಂಗಾಧರೇಶ್ವರ ದೇವಸ್ಥಾನ'))
smono('Dodda Ganesha Temple', sat(12.94287, 77.56821, 200), 'doddaganesha', 285, 13, sign=sign('DODDA GANESHA TEMPLE', 'temple', 'ದೊಡ್ಡ ಗಣೇಶ ಗುಡಿ'))
smono('Vidyarthi Bhavan', sat(12.94513, 77.57144, 60, 30), 'southcorner', 'street', 7.5, look='tiffin', floors=2, sign=sign('VIDYARTHI BHAVAN', 'crown', 'ವಿದ್ಯಾರ್ಥಿ ಭವನ'))
_n = 0
def street_of_sellers(name, names, a, b, look, step=11., L=9.):      # both sides of a street between two places, where there is a footpath
    global _n
    p, q = np.array(ll(*a)), np.array(ll(*b)); u = (q - p) / np.hypot(*(q - p)); n = np.array([-u[1], u[0]])
    for s_ in np.arange(L / 2, np.hypot(*(q - p)), step):
        for g in (-1, 1): m = p + u * s_ + n * g * 7; lo_, la_ = unproject(*m); _n += kerb(f'{name} {_n}', la_, lo_, 'southsellers', L, 3, look=look) is not None
street_of_sellers('Gandhi Bazaar sellers', None, (12.94605, 77.57010), (12.94440, 77.57255), 'flower')
