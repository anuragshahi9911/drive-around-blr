"""What HSR Layout and Bellandur have by hand. Run by x_places3d.py in the middle of its own names (built, spot, near, road, sign, take, ll ...): first this file from top to bottom, later arches() and gates()."""
exec(compile(open(os.path.join(HERE, 'places', '_belt.py'), encoding='utf8').read(), '_belt.py', 'exec'))
built('HSR BDA Complex', near(12.91374, 77.63746, area=3000), 'bda', h=13.4, sign=sign('HSR LAYOUT BDA COMPLEX', 'relief', 'ಬಿ ಡಿ ಎ ವಾಣಿಜ್ಯ ಸಂಕೀರ್ಣ'))
def temple():
    x, z = ll(12.92345, 77.64957); I = near(12.92345, 77.64957, 4); [take(i, 'Hanuman temple') for i in I]; b = road(x, z); spot('Hanuman temple, Agara', 'hanuman', x, z, towards(b[3] - x, b[4] - z), 9, 32, sign=sign('SRI HANUMAN TEMPLE', 'temple', 'ಶ್ರೀ ಹನುಮಾನ್ ದೇವಸ್ಥಾನ'))
temple()
TECH = [  # number of the outline, look, letters
 ('Ecospace 6', near(12.92246, 77.6819), 'bands', 'ECOSPACE  6'), ('Ecospace 5', near(12.92355, 77.68214), 'bands', 'ECOSPACE  5'), ('Ecospace 12', near(12.92255, 77.67957), 'grid', 'ECOSPACE  12'), ('Ecospace 14', near(12.92063, 77.68087), 'curtain', 'ECOSPACE  14'),
 ('Ecospace 9', near(12.92362, 77.68058), 'curtain', 'ECOSPACE  9'), ('Ecospace 3B', near(12.92495, 77.68185), 'fins', 'ECOSPACE  3B'), ('Ecospace 4B', near(12.9247, 77.6808, area=900), 'grid', 'ECOSPACE  4B'), ('Ecospace 1', near(12.92692, 77.68043), 'bands', 'ECOSPACE'),
 ('Global Technology Park 1', near(12.92642, 77.68287), 'curtain', 'GLOBAL TECHNOLOGY PARK'), ('Global Technology Park 2', near(12.92563, 77.68297), 'curtain', 'GLOBAL TECHNOLOGY PARK'),
 ('Ecoworld Campus 1', near(12.92568, 77.6868), 'fins', 'ECOWORLD'), ('Ecoworld Campus 4C', near(12.9252, 77.6885, area=900), 'curtain', 'ECOWORLD'), ('Ecoworld Campus 6', near(12.92114, 77.68446, area=5000), 'fins', 'ECOWORLD  6'), ('Ecoworld Campus 7', near(12.92095, 77.68327), 'bands', 'ECOWORLD  7'),
 ('Softzone', near(12.92438, 77.67027), 'bands', 'SOFTZONE'), ('Vaishnavi Tech Park', near(12.92021, 77.67184), 'curtain', 'TECH PARK'), ('Vaishnavi Tech Square', near(12.92661, 77.66596), 'grid', 'TECH SQUARE'), ('Primeco The Hub', near(12.92034, 77.66852), 'fins', 'THE HUB'),
 ('Block 6', near(12.9255, 77.67875, area=4000), 'curtain', ''), ('Block 5', near(12.92350, 77.67806, area=4000), 'fins', ''), ('Block 4', near(12.92298, 77.6779, area=4000), 'fins', '')]
for n, i, look, s in TECH: built(n, i, 'tech', look=look, sign=sign(s, 'crown') if s else '')
# ---------------------------------------------------------------- Bellandur and the Outer Ring Road
park([('Ecoworld Campus 30', 12.92148, 77.6860, 'ECOWORLD  30', 48), ('Ecoworld Campus 5B', 12.92206, 77.68359, 'ECOWORLD  5B', 45), ('Ecoworld Campus 5A', 12.92203, 77.68480, 'ECOWORLD  5A', 41), ('Ecoworld Campus 8A', 12.91964, 77.68462, 'ECOWORLD  8A', 46), ('Ecoworld Campus 8B', 12.91985, 77.68356, '', 46), ('Ecoworld Campus 9A', 12.9193, 77.6862, 'ECOWORLD  9A', 42), ('Ecoworld Campus 4D', 12.92698, 77.68835, 'ECOWORLD  4D', 45), ('Ecoworld Campus 3A', 12.92494, 77.68681, 'ECOWORLD  3A', 33), ('Ecoworld Campus 2', 12.92561, 77.68782, 'ECOWORLD  2', 21), ('Ecoworld Campus 4AB', 12.92458, 77.68856, 'ECOWORLD  4', 48), ('SRR 2', 12.92578, 77.68443, 'SRR  2', 0), ('SRR 3', 12.92441, 77.68474, 'SRR  3', 37), ('SRR 4', 12.92317, 77.68489, 'SRR  4', 37),
  ('Cessna block 12', 12.93638, 77.69588, 'CESSNA BUSINESS PARK', 38), ('Cessna block 11', 12.93564, 77.69565, 'CESSNA BUSINESS PARK', 38), ('Cessna block 13', 12.93485, 77.69574, '', 38), ('Cessna block 15', 12.93391, 77.69575, 'CESSNA BUSINESS PARK', 38), ('Cessna block 16', 12.93370, 77.6966, '', 38), ('Cessna block 2', 12.93710, 77.69593, 'CESSNA', 47), ('Cessna block LG', 12.93596, 77.69453, '', 34), ('Cessna block 7', 12.93518, 77.69451, 'TECH CENTRE', 29), ('Umiya Business Bay 1', 12.93447, 77.69430, 'UMIYA BUSINESS BAY', 30), ('Umiya Business Bay 2', 12.93386, 77.69431, 'UMIYA BUSINESS BAY', 30), ('Cessna block 24', 12.93517, 77.69375, '', 26),
  ('Prestige Tech Park 1', 12.94292, 77.69209, 'PRESTIGE TECH PARK', 30), ('Prestige Tech Park 2', 12.94172, 77.69079, 'PRESTIGE TECH PARK', 30), ('Prestige Tech Park 3', 12.94214, 77.69468, 'PRESTIGE TECH PARK', 41), ('Prestige Tech Park 4', 12.94415, 77.69387, 'PRESTIGE TECH PARK  IV', 53), ('Prestige Tech Park, Discoverer', 12.94006, 77.68946, 'PRESTIGE TECH PARK', 40)], ('curtain', 'bands', 'fins', 'curtain', 'grid'))
own('Sakra World Hospital', 12.93229, 77.68533, 'eastcare', [(12.9317, 77.6853)], area=3000, h=26, look='tower', sign=sign('SAKRA WORLD HOSPITAL', 'crown', 'ಸಕ್ರಾ ವರ್ಲ್ಡ್ ಆಸ್ಪತ್ರೆ'), letters=lk(('EMERGENCY', '')))
own('Bellandur Central', 12.92624, 77.67532, 'beltmall', [(12.9256, 77.6754), (12.9262, 77.6760)], area=2500, h=27, look='centro', sign=sign('CENTRAL', 'crown', 'ಸೆಂಟ್ರಲ್'), letters=MALLS())
own('Total Mall, Sarjapur Road', 12.91666, 77.67135, 'beltmall', [(12.9172, 77.6713), (12.9162, 77.6712)], area=2000, h=21, look='brook', sign=sign('TOTAL MALL', 'crown', 'ಟೋಟಲ್ ಮಾಲ್'), letters=MALLS())
def jagannath():      # the map has the whole court as one outline by the ring road, a wedge that narrows to the east; the tower stands at its broad end and looks east
    i = at(12.92411, 77.64968, 500, 1300)
    if i is None: print('no court for the temple at Agara'); return
    g = B[i]['g']; e = min(np.linspace(0, 360, 73), key=lambda a: abs((a - 90 + 180) % 360 - 180)); best = None
    for a in range(76, 118, 3):
        t = math.radians(a); f = np.array([-math.sin(t), -math.cos(t)]); s_ = np.array([-f[1], f[0]])
        for x in np.arange(g.bounds[0], g.bounds[2], 2):
            for z in np.arange(g.bounds[1], g.bounds[3], 2):
                c = np.array([x, z]); q = Polygon([c + f * u + s_ * v for u, v in ((-20, -7.8), (22, -7.8), (22, 7.8), (-20, 7.8))]); v = q.difference(g).area + 9 * sum(q.intersection(RL[j].buffer(max(RD[j]['wl'], RD[j]['wr']) + .6)).area for j in RT.query(q.buffer(14))) + 4 * sum(q.intersection(B[j]['g']).area for j in T1.query(q) if j != i)
                if best is None or v < best[0]: best = (v, x, z, f, q)
    v, x, z, f, q = best; print('Jagannath temple, out of its court', round(v), unproject(x, z)); take(i, 'Jagannath temple'); DONE.add(i)
    for j in T1.query(q):
        if j != i and B[j]['g'].area < 300 and B[j]['g'].intersects(q): take(j, 'Jagannath temple')
    spot('Jagannath temple, Agara', 'deul', x, z, towards(*f), 23, 30, sign=sign('SRI JAGANNATH TEMPLE', 'crown', 'ಶ್ರೀ ಜಗನ್ನಾಥ ದೇವಸ್ಥಾನ'))
jagannath()
stacks(12.9218, 77.6655, 170, 9); stacks(12.9254, 77.6752, 170, 10); stacks(12.9128, 77.6790, 140, 8)
crowd('IBLUR', 'ಇಬ್ಬಲೂರು', [(12.9216, 77.6645), (12.9222, 77.6668)], [(12.9213, 77.6655), (12.9222, 77.6660)])
crowd('BELLANDUR GATE', 'ಬೆಳ್ಳಂದೂರು ಗೇಟ್', [(12.9249, 77.6742), (12.9258, 77.6765)], [(12.9252, 77.6749), (12.9255, 77.6757)])
crowd('ECOSPACE', 'ಇಕೋಸ್ಪೇಸ್', [(12.9282, 77.6805), (12.9279, 77.6815)], [(12.9281, 77.6811), (12.9277, 77.6803)])
crowd('KADUBEESANAHALLI', 'ಕಾಡುಬೀಸನಹಳ್ಳಿ', [(12.9374, 77.6936), (12.9384, 77.6938)], [(12.9378, 77.6942)])
crowd('KAIKONDRAHALLI', 'ಕೈಕೊಂಡ್ರಹಳ್ಳಿ', [(12.9133, 77.6775)], [(12.9138, 77.6765)])
carry(12.9240, 77.6750)
built('The HSR Club', near(12.90943, 77.64325), 'club', sign=sign('THE HSR CLUB', 'relief', ''))
for n, i, s, k in [('HSR Layout police station', near(12.92017, 77.65143), 'HSR LAYOUT POLICE STATION', 'ಹೆಚ್ ಎಸ್ ಆರ್ ಬಡಾವಣೆ ಪೊಲೀಸ್ ಠಾಣೆ'), ('Bellandur police station', near(12.91904, 77.66794), 'BELLANDUR POLICE STATION', 'ಬೆಳ್ಳಂದೂರು ಪೊಲೀಸ್ ಠಾಣೆ')]: built(n, i, 'police', sign=sign(s, 'police', k))
built('Outdoor shop on 27th Main', near(12.91622, 77.65186), 'store', sign=sign('WILDCRAFT', 'shop'))
BOOTHS = [(12.91390, 77.63797), (12.91151, 77.64166), (12.90774, 77.64074), (12.92154, 77.67602)]
BUNKS = [(12.91989, 77.65131), (12.92082, 77.6446), (12.91527, 77.63833), (12.90727, 77.64475), (12.90885, 77.64409), (12.92348, 77.6699), (12.92317, 77.67138), (12.91893, 77.66865), (12.92526, 77.67424), (12.91282, 77.66554), (12.91475, 77.66696), (12.91491, 77.6755), (12.91088, 77.68322), (12.94274, 77.69768)]
LAKES = {'Kaikondrahalli Lake': 8., 'Agara Lake': 9., 'Bellandur Lake': 7., 'Iblur Lake': 7., 'Saul Kere': 8.}      # with a fence and a path: metres from the water
def arches():
    arch('Green Glen Layout arch', [edge('Palm Avenue', 12.9238, 77.6697)], ll(12.9225, 77.6693), 16, 'ಗ್ರೀನ್ ಗ್ಲೆನ್ ಲೇಔಟ್', 'GREEN GLEN LAYOUT', 'arch')
    arch('Ecospace gate', sorted((i for i, e in enumerate(E) if e['name'].startswith('Ecospace Internal') and e['len'] > 60), key=lambda i: LineString(E[i]['p']).distance(Point(ll(12.9268, 77.6808))))[:2], ll(12.9277, 77.6806), 30, '', 'RMZ  ECOSPACE', 'gate', 6.4)
    gateway('Ecoworld gate', 12.9262, 77.6856, 'RMZ  ECOWORLD', 'ಇಕೋವರ್ಲ್ಡ್'); gateway('Cessna Business Park gate', 12.9372, 77.6940, 'CESSNA BUSINESS PARK'); gateway('Prestige Tech Park gate', 12.9423, 77.6938, 'PRESTIGE TECH PARK')
def lakegate():
    g = dict(lakes)['Agara Lake']; o = g.buffer(9.).exterior; best = min((o.interpolate(s) for s in np.arange(0, o.length, 5)), key=lambda p: (road(p.x, p.y, 90) or [99])[0] if Point(ll(12.9216, 77.6440)).distance(p) < 260 else 1e3); r = road(best.x, best.y, 120); d = np.array([r[3] - best.x, r[4] - best.y]); d = d / np.hypot(*d)
    print('Agara gate', unproject(best.x, best.y), 'street', r[5]['name'], round(r[1])); spot('Agara Lake gate', 'arch', best.x, best.y, towards(*d), 7, 6, half=4., split=False, look='lake', sign=sign('AGARA LAKE', 'arch', 'ಅಗರ ಕೆರೆ'))
gates = lakegate
