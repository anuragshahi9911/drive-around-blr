"""Indiranagar, Old Airport Road and Marathahalli by hand. Run by x_places3d.py inside its own names (built, spot, near, road, sign, clear, ll ...). The builders: src/features/places3d/more/east.ts, east_open.ts. White letters without a ground ('crown') take the colour of the board they stand on."""
CARRY = {}      # extra letters of a model: places_auto.signs_in() gives them their place in the picture when they hang in some `items`, so one empty place carries them all
def lk(*a): return [CARRY.setdefault((e, k), dict(sign=sign(e, 'crown', k))) for e, k in a]
_C, _L = CARRY, lk; exec(compile(open(os.path.join(HERE, 'places', '_belt.py'), encoding='utf8').read(), '_belt.py', 'exec')); CARRY, lk = _C, _L; DONE = set()      # kerb(), stacks(), own(), at() of the whole belt; the letters go where these go
def put(name, i, kind, **o):
    if i in DONE: print('twice', name, i); return
    DONE.add(i); o = built(name, i, kind, **o); a = o['ring']; e = min(range(len(a)), key=lambda k: (lambda L: 1e6 - L if L < 5 else o['front'][k] - min(40, L) * .5)(math.dist(a[k], a[(k + 1) % len(a)]))); p, q = a[e], a[(e + 1) % len(a)]      # the floor lies as high as the ground before the front, not as the highest corner
    d = np.array([q[0] - p[0], q[1] - p[1]]); L = max(np.hypot(*d), .1); m = np.array([(p[0] + q[0]) / 2 + o['x'], (p[1] + q[1]) / 2 + o['z']]); f = np.array([-d[1], d[0]]) / L; f = f if not B[i]['g'].contains(Point(m + f * .6)) else -f; y = max(gy(*(m + f * s)) for s in (1, 4)) + .14; o['drop'] = r2(max(.6, o['drop'] - (o['y'] - y))); o['y'] = r2(y); ray = LineString([m + f * .2, m + f * 40]); o['room'] = r2(min([99.] + [ray.intersection(RL[k].buffer(max(RD[k]['wl'], RD[k]['wr']))).distance(Point(m)) for k in RT.query(ray.buffer(20)) if ray.intersects(RL[k].buffer(max(RD[k]['wl'], RD[k]['wr'])))])); return o
WEAR = lk(('FACTORY OUTLET', 'ಫ್ಯಾಕ್ಟರಿ ಔಟ್‌ಲೆಟ್'), ('MENS WEAR', 'ಪುರುಷರ ಉಡುಪು'), ('SAREES', 'ಸೀರೆಗಳು'), ('JEANS  &  SHIRTS', 'ಜೀನ್ಸ್ ಮತ್ತು ಶರ್ಟ್'), ('FLAT 50% OFF', 'ಶೇ 50 ರಿಯಾಯಿತಿ'), ('SHOES  &  BAGS', 'ಪಾದರಕ್ಷೆ'), ('KIDS WEAR', 'ಮಕ್ಕಳ ಉಡುಪು'), ('JEWELLERS', 'ಆಭರಣ ಮಳಿಗೆ'), ('MOBILES', 'ಮೊಬೈಲ್ಸ್'), ('LADIES WEAR', 'ಮಹಿಳೆಯರ ಉಡುಪು'), ('SPORTS SHOES', 'ಕ್ರೀಡಾ ಶೂ'), ('WATCHES', 'ಕೈಗಡಿಯಾರ'))
CAFE = [('BREW HOUSE', 'ಬ್ರೂ ಹೌಸ್'), ('GARDEN CAFE', 'ಗಾರ್ಡನ್ ಕೆಫೆ'), ('THE TERRACE', 'ದಿ ಟೆರೇಸ್'), ('COFFEE ROOM', 'ಕಾಫಿ ರೂಮ್'), ('KITCHEN  &  BAR', 'ಕಿಚನ್ ಮತ್ತು ಬಾರ್'), ('BOOKS  &  COFFEE', 'ಪುಸ್ತಕ ಮತ್ತು ಕಾಫಿ'), ('WOOD FIRE PIZZA', 'ಪಿಜ್ಜಾ'), ('TAP ROOM', 'ಟ್ಯಾಪ್ ರೂಮ್'), ('BOUTIQUE', 'ಬುಟೀಕ್'), ('COASTAL KITCHEN', 'ಕರಾವಳಿ ಊಟ')]
# ---------------------------------------------------------------- Kemp Fort, the temple, Old Airport Road
i = near(12.95857, 77.65666, area=3000); c = B[i]['g'].simplify(.35).centroid; fort_ = [ll(12.958595, 77.65695)]
def drums(i):      # the round corners of the outline: runs of short sides
    p = np.array(B[i]['g'].exterior.coords)[:-1]; n = len(p); short = [np.hypot(*(p[(k + 1) % n] - p[k])) < 4.5 for k in range(n)]; out = []; run = []
    for k in list(range(n)) * 2:
        if short[k]: run.append(k)
        else:
            if len(run) >= 5: q = p[sorted(set(run))]; m = q.mean(0); r = float(np.hypot(*(q - m).T).mean()); out.append((round(float(m[0] - c.x), 2), round(float(m[1] - c.y), 2), round(max(2., r), 2)))
            run = []
    return sorted(set(out))
X_ = [B[j]['g'] for j in T1.query(Point(ll(12.95908, 77.65701)).buffer(3)) if 25 < B[j]['g'].area < 80]
TW = drums(i) + [(round(g.centroid.x - c.x, 2), round(g.centroid.y - c.y, 2), 3.4) for g in X_]; print('fort towers', TW)
for j in T1.query(Point(ll(12.95908, 77.65701)).buffer(3)):
    if 25 < B[j]['g'].area < 80: take(j, 'fort tower')
put('Total Mall (Kemp Fort)', i, 'toyfort', towers=TW, sign=sign('TOTAL MALL', 'crown', 'ಟೋಟಲ್ ಮಾಲ್'), letters=lk(('FASHION', 'ಫ್ಯಾಷನ್'), ('GROCERY', 'ದಿನಸಿ'), ('FOOD COURT', 'ಫುಡ್ ಕೋರ್ಟ್'), ('TOYS', 'ಆಟಿಕೆ')))
def shiva():      # behind the mall, where its court of 31 by 28 m stands clear of the lanes and of the mall
    best = None; x0, z0 = ll(12.95797, 77.65632); lane = [RL[k].buffer(max(RD[k]['wl'], RD[k]['wr']) + .4) for k in RT.query(Point(x0, z0).buffer(60))]; big = [B[j]['g'] for j in T1.query(Point(x0, z0).buffer(50)) if B[j]['g'].area >= 200]
    for dx in range(-14, 15, 2):
        for dz in range(-14, 15, 2):
            for w in range(0, 360, 15):
                x, z = x0 + dx, z0 + dz; a = math.radians(w); g = Polygon([(x + u * math.cos(a) + v * math.sin(a), z - u * math.sin(a) + v * math.cos(a)) for u, v in ((-16, -13), (16, -13), (16, 15), (-16, 15))]); see = towards(*(np.array(ll(12.95812, 77.65561)) - [x, z])); v = sum(g.intersection(q).area for q in lane) * 3 + sum(g.intersection(q).area for q in big) * 5 + math.hypot(dx, dz) + abs((w - see + 180) % 360 - 180) * .12
                if best is None or v < best[0]: best = (v, x, z, w)
    v, x, z, w = best; print('Shiva', round(v, 1), unproject(x, z), w); clear(x, z, 19, 'Shiva', 200); spot('Shiva statue, Old Airport Road', 'eastshiva', x, z, w, 17, 22)
shiva()
x, z = ll(12.95916, 77.65641); clear(x, z, 3, 'temple gate', 60); LG = (12.95916, 77.65641)
put('The Leela Palace', near(12.9605, 77.6485, area=8000), 'rosepalace', sign=sign('THE LEELA PALACE', 'crown', 'ದಿ ಲೀಲಾ ಪ್ಯಾಲೇಸ್'))
em = lambda: lk(('EMERGENCY', ''))
put('Manipal Hospital', near(12.9588, 77.6490, area=5000), 'eastcare', look='tower', sign=sign('MANIPAL HOSPITAL', 'crown', 'ಮಣಿಪಾಲ್ ಆಸ್ಪತ್ರೆ'), letters=em()); put('Manipal Hospital, old block', near(12.95935, 77.6486, area=2500), 'eastcare', look='tower', sign=sign('MANIPAL HOSPITAL', 'crown', 'ಮಣಿಪಾಲ್ ಆಸ್ಪತ್ರೆ'), letters=em())
# ---------------------------------------------------------------- HAL museum
i = near(12.95517, 77.68072, area=700); m = B[i]['g'].simplify(.35).centroid; hy = 0.
def craft(w, la, lo, a): x, z = ll(la, lo); return [w, r2(x - m.x), r2(z - m.y), a, gy(x, z) + .1]
AIR = [craft('canberra', 12.95468, 77.68059, 60), craft('marut', 12.95473, 77.68020, 55), craft('mig', 12.95533, 77.68098, 20), craft('heli', 12.95468, 77.68092, 40), craft('ajeet', 12.95500, 77.68094, 70)]
o = put('HAL Aerospace Museum', i, 'halmuseum', h=9, sign=sign('HAL AEROSPACE MUSEUM', 'crown', 'ಎಚ್ ಎ ಎಲ್ ವೈಮಾನಿಕ ಸಂಗ್ರಹಾಲಯ'), craft=AIR)
for q in AIR: q[4] = r2(q[4] - o['y'])
# ---------------------------------------------------------------- Indiranagar
put('Brewpub on 100 Feet Road', near(12.97933, 77.64066, area=450), 'brewpub', h=11.5, sign=sign('TOIT', 'crown', 'ಟಾಯ್ಟ್'))
put('ESI Hospital Indiranagar', near(12.97134, 77.63686, area=5000), 'eastcare', look='state', sign=sign('ESI HOSPITAL', 'crown', 'ಇ ಎಸ್ ಐ ಆಸ್ಪತ್ರೆ'), letters=em())
put('Chinmaya Mission Hospital', near(12.9779, 77.6461, area=2000), 'eastcare', look='cream', sign=sign('CHINMAYA MISSION HOSPITAL', 'crown', 'ಚಿನ್ಮಯ ಮಿಷನ್ ಆಸ್ಪತ್ರೆ'), letters=em())
I = [i for i in range(len(B)) if 0]
def row(names, box_, deep=16, least=70):      # houses in the first row of a street, from one end to the other
    ls = [LineString(e['p']).buffer(max(e['wl'], e['wr'])) for e in E if e['name'] in names and e['wheels'] and LineString(e['p']).intersects(box_)]; u = unary_union(ls); out = []
    for i in T1.query(u.buffer(deep)):
        g = B[i]['g']
        if B[i]['part'] or B[i]['gone'] or i in DONE or g.area < least or g.area > 1300 or not box_.intersects(g.centroid): continue
        c = g.centroid; q = shapely.ops.nearest_points(g, u); d = q[0].distance(q[1])
        if d > deep or d < .4: continue
        if any(j != i and B[j]['g'].distance(q[1]) < d - .5 for j in T1.query(LineString(q).buffer(.5))): continue
        out.append((c.x + c.y * .01, int(i)))
    return [i for _, i in sorted(out)]
bx = lambda a, b, c, d: box(min(ll(a, b)[0], ll(c, d)[0]), min(ll(a, b)[1], ll(c, d)[1]), max(ll(a, b)[0], ll(c, d)[0]), max(ll(a, b)[1], ll(c, d)[1]))
W1 = row(['100 Feet Road'], bx(12.9635, 77.6385, 12.9826, 77.6435)); W2 = row(['12th Main Road'], bx(12.9685, 77.6375, 12.9715, 77.6475))
print('100 Feet Road', len(W1), '12th Main', len(W2)); n = 0
for k, i in enumerate(W1 + W2):
    if (k % 5 not in (0, 2)) if k < len(W1) else k % 4: continue      # the rest stay as the street makes them
    en, kn = CAFE[n % len(CAFE)]; o = put(f'{en.title()} {n}', i, 'indibar', look=n % 6, sign=sign(en, 'crown', kn)); n += 1
# ---------------------------------------------------------------- Marathahalli
put('Innovative Multiplex', near(12.9522, 77.6993, area=1500), 'multiplex', look=round(towards(*(np.array(ll(12.95205, 77.7008)) - ll(12.9522, 77.6993)))), sign=sign('INNOVATIVE MULTIPLEX', 'crown', 'ಇನ್ನೋವೇಟಿವ್ ಮಲ್ಟಿಪ್ಲೆಕ್ಸ್'))
for n, la, lo, a, en, kn, col in [('KLM Fashion Mall', 12.95660, 77.70079, 700, 'KLM FASHION MALL', 'ಕೆ ಎಲ್ ಎಂ ಫ್ಯಾಷನ್ ಮಾಲ್', 0xb01c3c), ('Brand Factory', 12.95654, 77.69768, 900, 'BRAND FACTORY', 'ಬ್ರ್ಯಾಂಡ್ ಫ್ಯಾಕ್ಟರಿ', 0xd8500f), ('Kalamandir', 12.95982, 77.70152, 150, 'KALAMANDIR', 'ಕಲಾಮಂದಿರ್', 0x8c1450)]: put(n, near(la, lo, area=a), 'outlet', look='show', c=col, sign=sign(en, 'crown', kn), letters=WEAR)
M1 = row(['Varthur Road', 'HAL Old Airport Road', 'Marathahalli Bridge'], bx(12.9545, 77.6930, 12.9585, 77.7050), 22, 60); M2 = row(['Outer Ring Road', 'Service Road', 'KC Reddy Ring Road', 'KC Reddy Road'], bx(12.9500, 77.6985, 12.9612, 77.7030), 24, 90); print('Marathahalli', len(M1), len(M2))
for k, i in enumerate(M1 + M2):
    if i in DONE or (k >= len(M1) and k % 3 == 2): continue
    put(f'Outlets {k}', i, 'outlet', look='stack', hoard=k % 3 == 0, letters=WEAR, h=max(10.2, min(17.5, B[i]['h'])))
MJ = ('MARATHAHALLI', 'crown', 'ಮಾರತಹಳ್ಳಿ')
for k, (la, lo) in enumerate([(12.95655, 77.69565), (12.95672, 77.6990), (12.95715, 77.7000), (12.95655, 77.7012), (12.9580, 77.7003), (12.9582, 77.7012), (12.9553, 77.6997), (12.9551, 77.7006)]): kerb(f'Marathahalli bus bay {k}', la, lo, 'bus', 12, MJ)
for k, (la, lo) in enumerate([(12.95705, 77.6983), (12.95648, 77.6985), (12.95635, 77.6969), (12.95700, 77.7002), (12.9574, 77.7003), (12.9560, 77.7000), (12.9565, 77.7018), (12.95620, 77.6950), (12.9561, 77.7010)]): kerb(f'Hawkers {k}', la, lo, 'hawk', 10)
i = at(12.95633, 77.69984, 3000); i = i if i is not None and i not in DONE else None      # the long hall behind the junction
stacks(12.95675, 77.7004, 190, 16)
# the cinema of one hall west of the junction: the map has its lane, the house beside it is the likeliest (a guess)
i = next((j for j in sorted((j for j in T1.query(Point(ll(12.95627, 77.69825)).buffer(70)) if 380 < B[j]['g'].area < 2600 and not B[j]['part'] and j not in DONE), key=lambda j: B[j]['g'].distance(Point(ll(12.95627, 77.69825))) - B[j]['g'].area ** .5 * .4)), None)
if i is not None: own('Tulasi Theatre', 0, 0, 'talkies', [(12.95627, 77.69825)], i=i, h=12.5, sign=sign('TULASI THEATRE', 'crown', 'ತುಳಸಿ ಚಿತ್ರಮಂದಿರ'))
# ---------------------------------------------------------------- Indiranagar and Domlur: the shopping complexes of the development authority; HAL's old airport
for n, la, lo, ar, d, en, kn in [('Indiranagar BDA Complex', 12.98185, 77.63598, 300, (12.98235, 77.6362), 'INDIRANAGAR BDA COMPLEX', 'ಇಂದಿರಾನಗರ ಬಿ ಡಿ ಎ ಸಂಕೀರ್ಣ'), ('Domlur BDA Complex', 12.96218, 77.63739, 400, (12.9620, 77.6378), 'DOMLUR BDA COMPLEX', 'ದೊಮ್ಮಲೂರು ಬಿ ಡಿ ಎ ಸಂಕೀರ್ಣ')]: own(n, la, lo, 'bdashops', [d], area=ar, h=8.4, sign=sign(en, 'relief', kn), letters=WEAR)
own('HAL Airport, old terminal', 12.95738, 77.66871, 'airterm', [(12.9579, 77.6687)], area=2500, h=9.5, sign=sign('HAL AIRPORT', 'crown', 'ಎಚ್ ಎ ಎಲ್ ವಿಮಾನ ನಿಲ್ದಾಣ'))
def airwalls():      # along the south side of Old Airport Road, open where a lane goes in
    W = lk(('NO ENTRY', 'ಪ್ರವೇಶವಿಲ್ಲ'), ('HAL AIRPORT', 'ಎಚ್ ಎ ಎಲ್ ವಿಮಾನ ನಿಲ್ದಾಣ'))
    for k, (la, lo, gate) in enumerate([(12.95795, 77.66868, 1), (12.95790, 77.66955, 0), (12.95800, 77.66795, 0), (12.95775, 77.6706, 0), (12.95765, 77.6715, 0)]):
        x, z = ll(la, lo); b = road(x, z, 60, big=True)
        if not b: continue
        u = np.array([x - b[3], z - b[4]]) / max(b[1], .1); t_ = np.array([-u[1], u[0]]); got = None
        for d in np.arange(3.2, 11, .5):
            for L in (78, 60, 42, 27):
                q = np.array([b[3], b[4]]) + u * (b[2] + d); w = 0.; g = LineString([q - t_ * L / 2, q + t_ * L / 2])
                if gate:
                    c = [RL[j].intersection(g) for j in RT.query(g) if RL[j].intersects(g)]
                    if not c or c[0].geom_type != 'Point': continue
                    q = np.array(c[0].coords[0]); L = min(L, 27); g = LineString([q - t_ * L / 2, q + t_ * L / 2]); w = 2 * max(max(RD[j]['wl'], RD[j]['wr']) for j in RT.query(g) if RL[j].distance(Point(q)) < 1) + 2.4
                solid = g.buffer(.5) if not gate else g.buffer(.5).difference(Point(q).buffer(w / 2 + 1.2))
                if any(B[i]['g'].intersects(solid) for i in T1.query(g)) or any(RL[j].buffer(max(RD[j]['wl'], RD[j]['wr'])).intersects(solid) for j in RT.query(g.buffer(16))) or any(math.hypot(o['x'] - q[0], o['z'] - q[1]) < (o['long'] + L) / 2 - 1 for o in OUT if o['kind'] == 'airwall'): continue
                got = (q, L, w); break
            if got: break
        if not got: print('no room for the wall', k); continue
        q, L, w = got; spot(f'HAL Airport wall {k}', 'airwall', *q, towards(-u[0], -u[1]), L / 2 + 2, 8, long=L, gate=r2(w), letters=W, **(dict(sign=sign('HAL AIRPORT', 'crown', 'ಎಚ್ ಎ ಎಲ್ ವಿಮಾನ ನಿಲ್ದಾಣ')) if gate else {}))
airwalls()
# ---------------------------------------------------------------- tech parks, by the builder of the others
LOOKS_ = ['bands', 'curtain', 'fins', 'grid']
for k, (la, lo, a, s_) in enumerate([(12.9504, 77.6428, 2000, 'EMBASSY GOLFLINKS'), (12.9489, 77.6419, 2000, 'EMBASSY GOLFLINKS'), (12.95005, 77.6430, 2000, ''), (12.9511, 77.6440, 2000, ''), (12.9518, 77.6448, 1500, ''), (12.9499, 77.6460, 2000, 'EMBASSY GOLFLINKS'), (12.9482, 77.6432, 1500, ''), (12.9474, 77.6458, 2000, ''), (12.9463, 77.6453, 2000, ''), (12.9462, 77.6464, 2000, 'EMBASSY GOLFLINKS'), (12.9793, 77.6582, 3000, 'BAGMANE TECH PARK'), (12.9792, 77.6592, 2500, ''), (12.9786, 77.6605, 2500, 'BAGMANE TECH PARK'), (12.9800, 77.6652, 2000, 'BAGMANE TECH PARK'), (12.9786, 77.6648, 2500, '')]):
    i = next(iter(sorted((i for i in T1.query(Point(ll(la, lo)).buffer(60)) if B[i]['g'].area > a and not B[i]['part']), key=lambda i: B[i]['g'].distance(Point(ll(la, lo))))), None)
    if i is None: print('no tech block', la, lo); continue
    if i not in DONE: o = put(f'{s_.title() or "Tech park block"} {k}', i, 'tech', look=LOOKS_[k % 4], **(dict(sign=sign(s_, 'crown')) if s_ else {}))
    if o and o['kind'] == 'tech' and o['room'] < 6 and o in OUT: OUT.remove(o); HAND.discard(i); TAKEN[:] = [t for t in TAKEN if t['note'] != o['name']]; print('no room for a porch', o['name'])
x, z = ll(12.9560, 77.6890); spot('Letters', 'eastletters', x, z, 0, 1, 1, items=[['letters', 0, 0, *CARRY.values()]])
def arches():
    x, z = ll(*LG); k = min((k for k in RT.query(Point(x, z).buffer(40)) if RD[k]['c'] not in (0, 1, 2, 3)), key=lambda k: RL[k].distance(Point(x, z))); q = RL[k].interpolate(RL[k].project(Point(x, z))); s_ = RL[k].project(q); a, b = RL[k].interpolate(max(0, s_ - 2)), RL[k].interpolate(s_ + 2); d = np.array([b.x - a.x, b.y - a.y]); n = np.array(ll(12.9597, 77.6565)) - [q.x, q.y]; d = d if d @ n > 0 else -d
    spot('Gate of the Shiva temple', 'lingamgate', q.x, q.y, towards(*d), 6, 13, half=r2(max(RD[k]['wl'], RD[k]['wr']) + .6), sign=sign('SHIVOHAM SHIVA TEMPLE', 'crown', 'ಶಿವೋಹಂ ಶಿವ ದೇವಸ್ಥಾನ'))
