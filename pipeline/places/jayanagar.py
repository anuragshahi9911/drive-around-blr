"""South Bangalore by hand: Basavanagudi, Gavipuram, Jayanagar, Koramangala, Banashankari, BTM. Run by x_places3d.py inside its own names (built, spot, near, road, sign ...). The builders: src/features/places3d/more/south*.ts, and eastcare, kerbside (east*.ts), bda, tech. From the map: where, outlines, Kannada names. From general knowledge: storeys, colours, looks; which way a temple looks is a guess where the map does not tell."""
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
    if b[1] < .5: x += 3
    u = np.array([x - b[3], z - b[4]]); u /= max(np.hypot(*u), .1); t = np.array([-u[1], u[0]]); best = None
    for d in np.arange(1.3, 6, .35):
        for s_ in range(-24, 25, 3):
            q = np.array([b[3], b[4]]) + u * (b[2] + d) + t * s_; g = LineString([q - t * L / 2, q + t * L / 2]).buffer(1.15, cap_style=2)
            if any(B[i]['g'].intersects(g) for i in T1.query(g)) or any(RL[j].distance(g) < max(RD[j]['wl'], RD[j]['wr']) - .25 for j in RT.query(g.buffer(14))) or any(math.hypot(q[0] - p['x'], q[1] - p['z']) < L / 2 + p['r'] and p['kind'] == kind for p in OUT): continue
            v = d + abs(s_) * .1
            if best is None or v < best[0]: best = (v, q)
    if best is None: return kerb(name, la, lo, kind, L - 3, h, **o) if L > 6 else None
    q = best[1]; return spot(name, kind, *q, towards(-u[0], -u[1]), L / 2 + 2, h, long=L, **o)
# ---------------------------------------------------------------- temples
mono('Bull Temple', at(12.94176, 77.56800, 900), 'bulltemple', 40, 22, sign=sign('BULL TEMPLE', 'temple', 'ದೊಡ್ಡ ಬಸವನ ಗುಡಿ'))
mono('Dodda Ganesha Temple', at(12.94287, 77.56821, 200), 'doddaganesha', 285, 13, sign=sign('DODDA GANESHA TEMPLE', 'temple', 'ದೊಡ್ಡ ಗಣೇಶ ಗುಡಿ'))
mono('Banashankari Temple', at(12.91562, 77.57320, 900), 'southkovil', 97, 17, look='banashankari', sign=sign('SRI BANASHANKARI TEMPLE', 'temple', 'ಶ್ರೀ ಬನಶಂಕರಿ ದೇವಸ್ಥಾನ'))
def ragigudda():      # the cross on the map is the temple; the rock round it is ours, so the small houses on it go
    i = at(12.91428, 77.59322, 150); c = B[i]['g'].centroid; HAND.add(i); clear(c.x, c.y, 34, 'Ragigudda', 1200); spot('Ragigudda Prasanna Anjaneya Temple', 'ragigudda', c.x, c.y, 180, 36, 24, sign=sign('RAGIGUDDA SRI PRASANNA ANJANEYA', 'temple', 'ರಾಗಿಗುಡ್ಡ ಶ್ರೀ ಪ್ರಸನ್ನ ಆಂಜನೇಯ')); print('rock', [round(gy(c.x + math.sin(a) * 33, c.y + math.cos(a) * 33) - gy(c.x, c.y), 1) for a in np.arange(0, 6.28, .8)])
ragigudda()
# ---------------------------------------------------------------- Jayanagar 4th Block
JN = sign('JAYANAGAR SHOPPING COMPLEX', 'relief', 'ಜಯನಗರ ವಾಣಿಜ್ಯ ಸಂಕೀರ್ಣ')
SHOPS = lk(('SAREES', 'ಸೀರೆಗಳು'), ('FOOTWEAR', 'ಪಾದರಕ್ಷೆ'), ('BANGLES  &  BEADS', 'ಬಳೆಗಳು'), ('BOOK STALL', 'ಪುಸ್ತಕ ಮಳಿಗೆ'), ('STEEL VESSELS', 'ಪಾತ್ರೆಗಳು'), ('SWEETS', 'ಸಿಹಿ ತಿಂಡಿ'), ('READYMADES', 'ಸಿದ್ಧ ಉಡುಪು'), ('OPTICALS', 'ಕನ್ನಡಕ'), ('JEWELLERS', 'ಆಭರಣ'), ('MOBILES', 'ಮೊಬೈಲ್'))
MALLS = lk(('FASHION', 'ಫ್ಯಾಷನ್'), ('CINEMAS', 'ಸಿನಿಮಾ'), ('FOOD COURT', 'ಫುಡ್ ಕೋರ್ಟ್'), ('BOOKS', 'ಪುಸ್ತಕಗಳು'), ('SHOES', 'ಪಾದರಕ್ಷೆ'), ('ELECTRONICS', 'ಎಲೆಕ್ಟ್ರಾನಿಕ್ಸ್'), ('JEWELLERY', 'ಆಭರಣ'), ('TOYS', 'ಆಟಿಕೆ'))
def bda_(name, i, h, s_):
    if i is None or i in HAND: print('no outline', name); return
    built(name, i, 'bda', h=h, sign=s_)
bda_('Jayanagar 4th Block Shopping Complex', at(12.92982, 77.58428, 1500), 16.5, JN)
for k, (la, lo, h) in enumerate([(12.92965, 77.58470, 13.4), (12.92913, 77.58432, 13.4), (12.92883, 77.58425, 11)]): bda_(f'Jayanagar Shopping Complex {k + 2}', at(la, lo, 600), h, JN)
mono('Cool Joint', at(12.92893, 77.58590, 100), 'southcorner', 180, 10.5, look='juice', floors=3, letters=SHOPS, sign=sign('COOL JOINT', 'crown', 'ಕೂಲ್ ಜಾಯಿಂಟ್'))
# ---------------------------------------------------------------- Koramangala
mono('Nexus Koramangala', at(12.93472, 77.61136, 5000), 'southmall', 45, 27, look='forum', floors=5, letters=MALLS, sign=sign('NEXUS KORAMANGALA', 'crown', 'ನೆಕ್ಸಸ್ ಕೋರಮಂಗಲ'))
CU = sign('CHRIST UNIVERSITY', 'crown', 'ಕ್ರಿಸ್ತ ವಿಶ್ವವಿದ್ಯಾಲಯ')
for n, la, lo, a, f_, fl in [('Christ University Central Block', 12.93430, 77.60606, 2500, 172, 5), ('Christ University Audi Block', 12.93563, 77.60591, 4500, 102, 5), ('Christ University Block 2', 12.93274, 77.60659, 2000, 182, 4)]: mono(n, at(la, lo, a), 'southcollege', f_, fl * 3.6 + 4, look='christ', floors=fl, sign=CU)
mono('Jyoti Nivas College', at(12.93352, 77.61702, 2500, 40), 'southcollege', None, 16, look='jyoti', floors=3, sign=sign('JYOTI NIVAS COLLEGE', 'crown', 'ಜ್ಯೋತಿ ನಿವಾಸ ಕಾಲೇಜು'))
def care(name, i, look, h, en, kn):
    if i is None or i in HAND: print('no outline', name); return
    built(name, i, 'eastcare', look=look, h=h, sign=sign(en, 'crown', kn), letters=lk(('EMERGENCY', '')))
care("St John's Medical College Hospital", at(12.92965, 77.61890, 9000, 60), 'cream', 22, "ST JOHN'S MEDICAL COLLEGE HOSPITAL", 'ಸೆಂಟ್ ಜಾನ್ಸ್ ವೈದ್ಯಕೀಯ ಕಾಲೇಜು')
bda_('Koramangala BDA Complex', at(12.93073, 77.62267, 900, 70), 13.4, sign('KORAMANGALA BDA COMPLEX', 'relief', 'ಕೋರಮಂಗಲ ಬಿ ಡಿ ಎ ಸಂಕೀರ್ಣ'))
for k, (la, lo) in enumerate([(12.93740, 77.62690), (12.93690, 77.62740)]):
    i = at(la, lo, 110, 45); mono(['Sony World junction', 'Corner on 80 Feet Road', 'Corner on 80 Feet Road 2'][k], i, 'southcorner', 'street', 16, look='electronics' if k == 0 else 'sweets', floors=[4, 4, 5][k], letters=MALLS, sign=sign(*[('SONY WORLD', 'crown', 'ಸೋನಿ ವರ್ಲ್ಡ್'), ('KORAMANGALA SWEETS', 'crown', 'ಕೋರಮಂಗಲ ಸ್ವೀಟ್ಸ್'), ('BOOKS  &  COFFEE', 'crown', 'ಪುಸ್ತಕ ಮತ್ತು ಕಾಫಿ')][k]))
# ---------------------------------------------------------------- Basavanagudi, Banashankari, BTM
mono('Vidyarthi Bhavan', at(12.94513, 77.57144, 60, 30), 'southcorner', 'street', 7.5, look='tiffin', floors=2, sign=sign('VIDYARTHI BHAVAN', 'crown', 'ವಿದ್ಯಾರ್ಥಿ ಭವನ'))
care('Sri Jayadeva Institute of Cardiology', at(12.91790, 77.59915, 5000, 70), 'tower', 30, 'SRI JAYADEVA INSTITUTE OF CARDIOLOGY', 'ಜಯದೇವ ಹೃದ್ರೋಗ ಸಂಸ್ಥೆ')
mono('NIMHANS Administrative Block', at(12.94068, 77.59820, 1500, 40), 'southcollege', None, 15, look='silk', floors=3, sign=sign('NIMHANS', 'crown', 'ನಿಮ್ಹಾನ್ಸ್'))
mono('Central Silk Board', at(12.91644, 77.62193, 900), 'southcollege', 20, 25, look='silk', floors=6, sign=sign('CENTRAL SILK BOARD', 'crown', 'ಕೇಂದ್ರ ರೇಷ್ಮೆ ಮಂಡಳಿ'))
mono('Nexus Vega City', at(12.90781, 77.60116, 4000), 'southmall', 262, 32, look='vega', floors=6, letters=MALLS, sign=sign('NEXUS VEGA CITY', 'crown', 'ನೆಕ್ಸಸ್ ವೇಗಾ ಸಿಟಿ'))
for n, la, lo, f_, fl, en, kn in [('Banashankari TTMC', 12.91752, 77.57295, 95, 4, 'BANASHANKARI BUS STATION', 'ಬನಶಂಕರಿ ಟಿಟಿಎಮ್ಸಿ'), ('Jayanagar TTMC', 12.92837, 77.58433, 180, 3, 'JAYANAGAR BUS STATION', 'ಜಯನಗರ ಬಸ್ ನಿಲ್ದಾಣ'), ('Koramangala TTMC', 12.94089, 77.62507, None, 4, 'KORAMANGALA BUS STATION', 'ಕೋರಮಂಗಲ ಬಸ್ ನಿಲ್ದಾಣ')]: mono(n, at(la, lo, 2500), 'southttmc', f_, 5.6 + fl * 3.8, floors=fl, sign=sign(en, 'crown', kn))
mono('Ranga Shankara', at(12.91112, 77.58605, 400, 40), 'souththeatre', 90, 13, sign=sign('RANGA SHANKARA', 'crown', 'ರಂಗ ಶಂಕರ'))
_n = 0
def street_of_sellers(name, names, a, b, look, step=11., L=9.):      # both sides of a street between two places, where there is a footpath
    global _n
    p, q = np.array(ll(*a)), np.array(ll(*b)); u = (q - p) / np.hypot(*(q - p)); n = np.array([-u[1], u[0]])
    for s_ in np.arange(L / 2, np.hypot(*(q - p)), step):
        for g in (-1, 1): m = p + u * s_ + n * g * 7; lo_, la_ = unproject(*m); _n += kerb(f'{name} {_n}', la_, lo_, 'southsellers', L, 3, look=look) is not None
street_of_sellers('Gandhi Bazaar sellers', None, (12.94605, 77.57010), (12.94440, 77.57255), 'flower')
street_of_sellers('Madiwala Market sellers', None, (12.92240, 77.62225), (12.92330, 77.62400), 'veg')
street_of_sellers('Jayanagar market sellers', None, (12.92865, 77.58350), (12.93030, 77.58360), 'flower', 14.)
print('rows of sellers', _n)
def gates():
    x, z = ll(12.9285, 77.5843); spot('Letters', 'eastletters', x, z, 0, 1, 1, items=[['letters', 0, 0, *CARRY.values()]])
