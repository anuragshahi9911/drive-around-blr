"""Whitefield, Kundalahalli and Brookefield by hand. Outlines and places: the map. The hospital (white, three storeys, domes) and the stone church of 1886 from general knowledge: where exactly its domes stand is a guess, the plan is the map's."""
exec(compile(open(os.path.join(HERE, 'places', '_belt.py'), encoding='utf8').read(), '_belt.py', 'exec'))
o = own('Sri Sathya Sai hospital', 12.98126, 77.72930, 'whitedome', [(12.98155, 77.72845)], area=6000, h=14.5, sign=sign('SRI SATHYA SAI INSTITUTE', 'relief', 'ಶ್ರೀ ಸತ್ಯ ಸಾಯಿ ಸಂಸ್ಥೆ'))
if o:
    c = np.array([o['x'], o['z']]); g = Polygon(o['ring']); f = lambda la, lo: np.array(ll(la, lo)) - c; q = f(12.98147, 77.72909); o['dome0'] = [r2(q[0]), r2(q[1]), 11.5]; o['ends'] = []
    for la, lo in [(12.98228, 77.72898), (12.98204, 77.72978), (12.98070, 77.72849), (12.98042, 77.72929)]:      # the four ends of its wings
        p = f(la, lo); s_ = g.buffer(-4.6); p = p if s_.contains(Point(p)) else np.array(shapely.ops.nearest_points(s_, Point(p))[0].coords[0]); o['ends'].append([r2(p[0]), r2(p[1])])
o = own('Nexus Whitefield', 12.95970, 77.74794, 'beltmall', [(12.9598, 77.7468), (12.9603, 77.7476)], area=4000, h=21, look='nexus', sign=sign('NEXUS WHITEFIELD', 'crown', 'ನೆಕ್ಸಸ್ ವೈಟ್‌ಫೀಲ್ಡ್'), letters=MALLS())
if o: q = np.array(ll(12.96007, 77.74730)) - [o['x'], o['z']]; o['towers'] = [[r2(q[0]), r2(q[1]), 9.6, 26]]
own('Brookefield Mall', 12.96607, 77.71787, 'beltmall', [(12.9661, 77.7174), (12.9657, 77.7180)], area=1500, h=21, look='brook', sign=sign('BROOKEFIELD MALL', 'crown', 'ಬ್ರೂಕ್‌ಫೀಲ್ಡ್ ಮಾಲ್'), letters=MALLS())
own('Vydehi Hospital', 12.97549, 77.72933, 'eastcare', [(12.9756, 77.7282)], area=5000, h=19, look='cream', sign=sign('VYDEHI HOSPITAL', 'crown', 'ವೈದೇಹಿ ಆಸ್ಪತ್ರೆ'), letters=lk(('EMERGENCY', '')))
i = at(12.97115, 77.74980, 200, 500)
if i is not None:
    m = B[i]['g'].centroid; DONE.add(i); take(i, 'Memorial Church'); a = -96.; t = math.radians(a)      # its long side runs east-west; the way in looks west to the Inner Circle
    e = spot('Whitefield Memorial Church', 'villagechurch', m.x, m.y, towards(-math.sin(t), -math.cos(t)), 15, 12, w=9.4, d=20, drop=.8, sign=sign('MEMORIAL CHURCH', 'crown', 'ಸ್ಮಾರಕ ಚರ್ಚ್'))
stacks(12.9833, 77.7520, 190, 12); stacks(12.9562, 77.7150, 200, 14)
crowd('HOPE FARM', 'ಹೋಪ್ ಫಾರ್ಮ್', [(12.98245, 77.7522), (12.9838, 77.7512)], [(12.9830, 77.7518), (12.9835, 77.7524)])
crowd('KUNDALAHALLI GATE', 'ಕುಂದಲಹಳ್ಳಿ ಗೇಟ್', [(12.9562, 77.7140), (12.9561, 77.7162)], [(12.9565, 77.7150), (12.9559, 77.7147)])
crowd('WHITEFIELD', 'ವೈಟ್‌ಫೀಲ್ಡ್', [(12.9692, 77.7499)], [(12.9699, 77.7500)])
crowd('SATHYA SAI HOSPITAL', 'ಸತ್ಯ ಸಾಯಿ ಆಸ್ಪತ್ರೆ', [(12.9797, 77.7277)])
carry(12.9700, 77.7480)
