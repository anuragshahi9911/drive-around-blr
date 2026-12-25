"""Malleshwaram, the Palace, the Institute by hand (src/features/places3d/more/north*.ts). Run by x_places3d.py in the middle of its own names.
mono(): as in central.py: a model with a front of its own, turned so that +z looks to `face` (degrees of the compass), `rings` = the map's outlines in that frame (+x is LEFT as one looks at the front).
From the map: where, outlines, Kannada names. From general knowledge: storeys, colours, looks (see the builders)."""
exec(compile(open(os.path.join(HERE, 'places', 'north_lib.py'), encoding='utf8').read(), 'north_lib.py', 'exec'))
mono('Bangalore Palace', [at(12.99862, 77.59199)], 'bpalace', 133, 24, sign=sign('BANGALORE PALACE', 'relief', 'ಬೆಂಗಳೂರು ಅರಮನೆ'))
mono('Indian Institute of Science', [at(13.01692, 77.56717)], 'iiscmain', 3.4, 46, sign=sign('INDIAN INSTITUTE OF SCIENCE', 'relief', 'ಭಾರತೀಯ ವಿಜ್ಞಾನ ಸಂಸ್ಥೆ'))
mono('Kadu Malleshwara Temple', [at(13.00499, 77.57152)], 'kadutemple', 91.5, 15, sign=sign('SRI KADU MALLESHWARA', 'temple', 'ಶ್ರೀ ಕಾಡು ಮಲ್ಲೇಶ್ವರ'))
mono('Haji Sir Ismail Sait Masjid', [at(13.00096, 77.61561)], 'hajimasjid', 180, 30, sign=sign('HAJI SIR ISMAIL SAIT MASJID', 'relief', 'ಹಾಜಿ ಸರ್ ಇಸ್ಮಾಯಿಲ್ ಸೇಠ್ ಮಸೀದಿ'))
mono('Jawaharlal Nehru Planetarium', [at(12.98465, 77.58955)], 'skydome', 226, 20, sign=sign('JAWAHARLAL NEHRU PLANETARIUM', 'relief', 'ಜವಾಹರಲಾಲ್ ನೆಹರು ತಾರಾಲಯ'))
mono('Mantri Square', [at(12.99173, 77.57075)], 'northmall', 87.4, 31, look='mantri', door=[(14, 88), (0, 88), (30, 88)], sign=sign('MANTRI SQUARE', 'crown', 'ಮಂತ್ರಿ ಸ್ಕ್ವೇರ್'))
mono('ITC Windsor', [at(12.99412, 77.58583), at(12.99410, 77.58637)], 'itcwindsor', 266.5, 24, door=[(0, 56), (20, 58), (-20, 58)], sign=sign('THE WINDSOR', 'relief', 'ದಿ ವಿಂಡ್ಸರ್'))
mono('National Gallery of Modern Art', [at(12.98895, 77.58790)], 'ngmablr', 89, 15, door=[(-20, 31), (-8, 31), (-32, 31)], sign=sign('NATIONAL GALLERY OF MODERN ART', 'relief', 'ರಾಷ್ಟ್ರೀಯ ಆಧುನಿಕ ಕಲಾ ಸಂಗ್ರಹಾಲಯ'))
mono('Karnataka Chitrakala Parishath', [at(12.98909, 77.58054)], 'chitrakala', 38, 11, door=[(-9, 28), (10, 24)], sign=sign('KARNATAKA CHITRAKALA PARISHATH', 'relief', 'ಕರ್ನಾಟಕ ಚಿತ್ರಕಲಾ ಪರಿಷತ್'))
mono('Bangalore Cantonment station', [at(12.99373, 77.59806)], 'northhalt', 201, 17, look='cantonment', door=[(-8, 18), (15, 18), (-30, 18)], hide_=[at(12.99328, 77.59865)], sign=sign('BENGALURU CANTT', 'board0', 'ಬೆಂಗಳೂರು ಕಂಟೋನ್ಮೆಂಟ್'))
stand('Freedom Park watch tower', 'jailtower', 12.97735, 77.58215, 45, 8, 17, 8)
stand('Freedom Park name', 'stonesign', 12.97855, 77.58318, 40, 6, 3, 2., w=9, hh=2.3, sign=sign('FREEDOM PARK', 'relief', 'ಸ್ವಾತಂತ್ರ್ಯ ಉದ್ಯಾನವನ'))
stand('Mekhri Circle name', 'stonesign', 13.01490, 77.58425, 215, 6, 3, 2.5, w=8, hh=2, sign=sign('MEKHRI CIRCLE', 'relief', 'ಮೇಖ್ರಿ ವೃತ್ತ'))
def market():      # the lanes round 8th Cross: carts at the kerb, clear of lanes, houses and crossings
    cx, cz = ll(12.99928, 77.57125); S, lines = [], []; rg = np.random.default_rng(8); near_ = [k for k in RT.query(Point(cx, cz).buffer(105)) if RD[k]['name'] in ('8th Cross Road', 'Sampige Road')]; lane = [RL[k].buffer(max(RD[k]['wl'], RD[k]['wr']) + .15) for k in RT.query(Point(cx, cz).buffer(130))]
    for k in near_:
        l = RL[k]; w = {1: RD[k]['wr'], -1: RD[k]['wl']}
        for side in (1, -1):
            t = 3.
            while t < l.length - 3:
                p, q = l.interpolate(t), l.interpolate(min(l.length, t + .5)); d = np.array([q.x - p.x, q.y - p.y]); d /= max(np.hypot(*d), .01); n = np.array([-d[1], d[0]]) * side; c = np.array([p.x, p.y]) + n * (max(w.values()) + 1.05); t += 1.
                g = Polygon([c + d * 1.35 + n * .75, c - d * 1.35 + n * .75, c - d * 1.35 - n * .75, c + d * 1.35 - n * .75])
                if np.hypot(c[0] - cx, c[1] - cz) > 80 or any(g.intersects(u) for u in lane) or any(B[i]['g'].distance(g) < .35 for i in T1.query(g.buffer(.4))) or any(np.hypot(c[0] - cx - s_[1], c[1] - cz - s_[2]) < 3.1 for s_ in S): continue
                S.append([int(rg.choice([0, 0, 1, 1, 2])), r2(c[0] - cx), r2(c[1] - cz), r2(math.atan2(-n[0], -n[1]))]); t += 2. + 9. * rg.random() ** 1.6
        for t in np.arange(8, l.length - 4, 21):
            p, q = l.interpolate(t), l.interpolate(t + .5); d = np.array([q.x - p.x, q.y - p.y]); d /= max(np.hypot(*d), .01); n = np.array([-d[1], d[0]]); w_ = max(w.values()) + .5; a, b = np.array([p.x, p.y]) + n * w_, np.array([p.x, p.y]) - n * w_
            if all(np.hypot(*(e - [cx, cz])) < 95 and not any(RL[j].distance(Point(e)) < max(RD[j]['wl'], RD[j]['wr']) for j in RT.query(Point(e).buffer(9))) and not any(B[i]['g'].distance(Point(e)) < .2 for i in T1.query(Point(e).buffer(.3))) for e in (a, b)): lines.append([*(r2(v) for v in (a[0] - cx, a[1] - cz, b[0] - cx, b[1] - cz)), len(lines) % 2])
    bx, bz = ll(12.99935, 77.57144); best = None
    for r in np.arange(0, 12, .5):
        for a in np.arange(0, 6.28, .5):
            q = np.array([bx + r * math.cos(a), bz + r * math.sin(a)]); g = Point(q).buffer(2.7)
            if best is None and not any(g.intersects(u) for u in lane) and not any(B[i]['g'].intersects(g) for i in T1.query(g)): best = q
    board = None
    if best is not None: board = [r2(best[0] - cx), r2(best[1] - cz), 0.]; S = [s_ for s_ in S if math.hypot(s_[1] - board[0], s_[2] - board[1]) > 3.6]
    print('market', len(S), 'stalls', len(lines), 'lines', 'board', board); spot('Malleshwaram market', 'marketlanes', cx, cz, 0, 96, 7, stalls=S, lines=lines, board=board, sign=sign('8TH CROSS MARKET', 'crown', '೮ನೇ ಅಡ್ಡರಸ್ತೆ ಮಾರುಕಟ್ಟೆ'))
market()
