"""Which shop stands where in HSR and Bellandur -> public/shops/shops.bin, and the letters of all signs -> public/shops/glyphs.webp + glyphs.json beside it.
Needs the stages `places` (real names, Overture Maps) and `buildings`. Every ground floor with shops is divided here; src/features/shops only draws. Names that nobody knows are plain ones, said by what the shop is.
  python3 x_shops.py [shops] [letters <folder with kn700.ttf>]        letters keeps the Latin cells of the old picture (raw/sf_src/glyphs.webp) and adds one cell for every Kannada word that is used"""
import collections, re, sys
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Point
from common import *
from locality import SHOPS_OF, ZONES
from x_shops_kn import kannada, W as DICT
TRADES = ['', 'cafe', 'restaurant', 'bar', 'grocery', 'clothes', 'beauty', 'laundry', 'bakery', 'bank', 'books', 'general', 'pharmacy', 'hotel', 'bike', 'flowers', 'gym', 'clinic', 'phone', 'hardware', 'jewelry', 'home', 'school', 'optician', 'office', 'stairs', 'name', 'vacant', 'atm']
K = {n: i for i, n in enumerate(TRADES)}; WIDE = dict(bank=8, clothes=6.5, home=7.5, hotel=7, restaurant=6, bar=6, gym=8, pharmacy=4.6, grocery=5, jewelry=6, hardware=5, bike=5.5, atm=2.2)
KN = dict(cafe='ಕೆಫೆ', restaurant='ಹೋಟೆಲ್', bar='ಬಾರ್ ಮತ್ತು ರೆಸ್ಟೋರೆಂಟ್', grocery='ದಿನಸಿ ಅಂಗಡಿ', clothes='ಬಟ್ಟೆ ಅಂಗಡಿ', beauty='ಬ್ಯೂಟಿ ಪಾರ್ಲರ್', laundry='ಲಾಂಡ್ರಿ', bakery='ಬೇಕರಿ', bank='ಬ್ಯಾಂಕ್', books='ಪುಸ್ತಕ ಅಂಗಡಿ', general='ಅಂಗಡಿ', pharmacy='ಔಷಧಿ ಅಂಗಡಿ', hotel='ವಸತಿ ಗೃಹ', bike='ವಾಹನ ಸೇವೆ', flowers='ಹೂವಿನ ಅಂಗಡಿ', gym='ಜಿಮ್', clinic='ಕ್ಲಿನಿಕ್', phone='ಮೊಬೈಲ್ ಅಂಗಡಿ', hardware='ಹಾರ್ಡ್‌ವೇರ್ ಅಂಗಡಿ', jewelry='ಆಭರಣ ಅಂಗಡಿ', home='ಪೀಠೋಪಕರಣ ಅಂಗಡಿ', school='ತರಬೇತಿ ಕೇಂದ್ರ', optician='ಕನ್ನಡಕ ಅಂಗಡಿ', office='ಕಚೇರಿ', atm='ಎಟಿಎಂ')
WHO = ['Sri Manjunatha', 'Sri Venkateshwara', 'Sri Lakshmi', 'Sri Raghavendra', 'Annapoorna', 'Kaveri', 'Sri Krishna', 'New Bangalore', 'Sai', 'Ganesh', 'Balaji', 'Vinayaka', 'Royal', 'Sri Basaveshwara', 'Anjaneya', 'Meenakshi', 'Golden', 'City', 'Namma', 'Surya', 'Lotus', 'Star', 'Asha', 'Srinivasa', 'Karnataka']
WHAT = dict(grocery=['Provision Store', 'Provision Stores', 'Condiments', 'Vegetables & Fruits', 'Super Market', 'Chicken Center', 'Milk Point'], restaurant=['Tiffin Room', 'Darshini', 'Upahar', 'Military Hotel', 'Biryani Point', 'Bhavan', 'Andhra Mess', 'Chats'], cafe=['Tea Point', 'Juice Corner', 'Coffee Bar', 'Chai Point'], bakery=['Iyengar Bakery', 'Bakery & Sweets', 'Bakery', 'Condiments & Bakery'], pharmacy=['Medicals', 'Pharma', 'Medicals'], beauty=['Beauty Parlour', 'Gents Parlour', 'Hair Style', 'Unisex Salon'], clothes=['Textiles', 'Tailors', 'Boutique', 'Fashions', 'Silks & Sarees'], laundry=['Dry Cleaners', 'Laundry'], bank=['Finance', 'Gold Loan'], books=['Book Centre', 'Stationery & Xerox', 'Books & Stationery'], bike=['Motors', 'Tyres', 'Cycle Works', 'Auto Works', 'Bike Service'], flowers=['Flowers'], general=['Hardware', 'Electricals', 'Mobiles', 'General Stores', 'Fancy Store', 'Computers', 'Enterprises', 'Steel', 'Plywood & Hardware', 'Mobile Repair', 'Gifts', 'Furniture', 'Opticals', 'Traders'], hotel=['Residency', 'Comforts'], bar=['Bar & Restaurant', 'Wines'], hardware=['Hardware', 'Electricals'], clinic=['Dental Clinic', 'Clinic'])
UP = [('school', 'Coaching Center'), ('gym', 'Fitness Gym'), ('school', 'Dance & Music School'), ('hotel', 'PG For Gents'), ('hotel', 'PG For Ladies'), ('clinic', 'Dental Clinic'), ('beauty', 'Beauty Spa'), ('school', 'Yoga Classes'), ('office', 'Interiors & Design'), ('school', 'Computer Training'), ('clinic', 'Homeo Clinic'), ('clinic', 'Diagnostics'), ('beauty', 'Unisex Salon'), ('office', 'Travels')]
FINE = [('gym', r'gym|fitness|yoga|martial|crossfit'), ('clinic', r'clinic|dentist|dental|doctor|diagnos|medical_|health|physio|hospital'), ('phone', r'mobile|phone|electronics|computer'), ('optician', r'optic|eye'), ('jewelry', r'jewel'), ('home', r'furniture|home_goods|interior|mattress|kitchen'), ('hardware', r'hardware|paint|plywood|electric|building_supply|tile'), ('school', r'tutor|coach|school|class|educat|dance|music'), ('atm', r'\batm'), ('office', r'^office|lawyer|estate|courier')]
DROP = re.compile(r"(?i)broadband|excitel|\bin (bangalore|bengaluru|hsr|btm|koramangala)|best |near |no\.? ?1|loan|packers|movers|escort|tuition|\bmath|call|\bjob|consult|real estate|properties|hospital$|apartment|residen|association|ramdev|test|branch$")
DROPS = re.compile(r'(?i)escort|call girl|\bloans?\b|https?|www')      # whatever the source
UPSTAIRS = {'gym', 'clinic', 'beauty', 'school', 'office', 'hotel', 'books', 'laundry'}
def shops():
    from s4_buildings import buildings, places; B = buildings(); P = stage('places', places); rng = np.random.default_rng(4)
    use = [k for k, b in enumerate(B) if not b['gone'] and b['trade'] > 0 and b['mn'] < 1]; tree = STRtree([B[k]['g'] for k in use]); mine = collections.defaultdict(list); seen = collections.Counter()
    for p in sorted(P, key=lambda p: -p[5]):
        x, z, t, n, cat, c = p; n = re.sub(r'\s+', ' ', n.replace(' Branch', '')).strip(); key = (re.sub('[^a-z]', '', n.lower())[:12], int(x // 160), int(z // 160))
        if DROP.search(n) and c < 1.3 or DROPS.search(n) or 'gas_station' in cat or len(n) > 26 or not n.isascii() or seen[key] or len(n.split()) > 4: continue
        k = tree.query_nearest(Point(x, z), max_distance=16, all_matches=False)
        if not len(k): continue
        seen[key] = 1; kind = next((a for a, r in FINE if re.search(r, cat)), TRADES[t]); mine[use[k[0]]].append((kind, n.title() if n.isupper() and len(n) > 5 else n, x, z))
    print('names on houses', sum(map(len, mine.values())), 'houses', len(mine)); R = collections.defaultdict(list); NM = ['']; ix = {'': 0}; cnt = collections.Counter()
    def name(en, kind):
        kn = kannada(en) or (kannada(re.sub(r"[^A-Za-z ]", '', en)) or KN.get(kind, 'ಅಂಗಡಿ')); s = en + '|' + kn
        if s not in ix: ix[s] = len(NM); NM.append(s)
        return ix[s]
    def plain(kind, rng):
        w = WHAT.get(kind) or WHAT['general']; t = w[rng.integers(len(w))]; return f'{WHO[rng.integers(len(WHO))]} {t}' if not t.startswith('Iyengar') or rng.random() < .3 else t
    def rec(k, wall, u0, u1, floor, kind, nm, c): R[c].append((k, wall, u0, u1, floor, K[kind], nm))
    for k in use:
        b = B[k]; ring = b['rings'][0]; face = b['face'][:len(ring)]; n = len(ring); c = (int(np.floor(b['g'].centroid.x / T)), int(np.floor(b['g'].centroid.y / T))); r = np.random.default_rng(k); walls = []
        for i in range(n):
            q = ring[(i + 1) % n]; L = float(np.hypot(*(q - ring[i])))
            if face[i] == 1 and L > 2.5: walls.append((L, i))
        if not walls: continue
        walls.sort(key=lambda w: abs(w[0] - 9) if w[0] > 4 else 50); walls = [w for j, w in enumerate(walls) if j == 0 or w[0] > 5][:4]; todo = list(mine.get(k, [])); trade = TRADES[b['trade']]; down = [t for t in todo if t[0] not in UPSTAIRS]; up = [t for t in todo if t[0] in UPSTAIRS]; floors = b['lv']; room = sum(w[0] for w in walls)
        q9 = ZONES[b.get('zone', 0)]; own = SHOPS_OF.get(q9); thin = .78 if q9 in ('pete', 'dense') else 1
        if not down and up: down = [up.pop(0)]
        park = b['use'] == 2 and (b['lv'] > 5 or b['g'].area > 900)      # offices along the ring road: only what is known, between it the glass of the hall
        if park and len(down) < 2: continue
        for j, (L, i) in enumerate(walls):
            # u runs from the wall's far corner, as seen from the street (houses/plan.ts)
            s, e = .12, L - .12; door = floors > 1 and L > 5.2 and j == 0
            if door: w = 1.25; left = r.random() < .5; rec(k, i, s if left else e - w, s + w if left else e, 0, 'stairs', 0, c); s, e = (s + w, e) if left else (s, e - w)
            free = e - s; wants = []
            while free > 2.2:
                if park and not down: wants.append(('office', '', min(free, 8))); free -= 8; continue
                if down: q = down.pop(0); w = WIDE.get(q[0], 4.2) * r.uniform(.8, 1.15); wants.append((q[0], q[1], w)); free -= w; cnt['real'] += 1
                elif own and (q9 == 'pete' or r.random() < .7):      # what this quarter lives on
                    t = own[int(r.choice(len(own), p=np.array([v[2] for v in own]) / sum(v[2] for v in own)))]; w = min(WIDE.get(t[0], 3.6), 5) * r.uniform(.8, 1.1) * thin; wants.append((t[0], f'{WHO[r.integers(len(WHO))]} {t[1]}' if t[1] else '', w)); free -= w; cnt['plain'] += 1
                else:
                    kind = trade if not wants and not mine.get(k) else str(r.choice(['general', 'grocery', 'restaurant', 'pharmacy', 'beauty', 'clothes', 'bakery', 'cafe', 'bike', 'laundry', 'vacant'], p=[.27, .17, .14, .05, .08, .09, .05, .05, .04, .02, .04])); w = min(WIDE.get(kind, 3.6), 5) * r.uniform(.8, 1.1); wants.append((kind, plain(kind, r) if kind != 'vacant' else '', w)); free -= w; cnt['plain'] += 1
                if len(wants) > 14: break
            if not wants: rec(k, i, s, e, 0, 'vacant', 0, c); continue
            f = (e - s) / sum(w for *_, w in wants)
            for kind, nm, w in wants: rec(k, i, s, s + w * f, 0, kind, name(nm, kind) if nm else 0, c); s += w * f
        up += down
        if floors > 1 and b['use'] in (3, 2, 7, 6) or up and floors > 1:
            L, i = walls[0]; per = max(1, int(L // 4.4)); 
            for f in range(1, min(floors, 7)):
                for q in range(per):
                    if up: t = up.pop(0)
                    elif b['use'] == 3 and r.random() < .3: t = UP[r.integers(len(UP))]
                    else: continue
                    w = min(L / per - .5, 4.6) * r.uniform(.8, 1); m = (q + .5) * L / per; rec(k, i, max(.1, m - w / 2), min(L - .1, m + w / 2), f, t[0], name(t[1], t[0]), c); cnt['upstairs'] += 1
    # name boards of schools, temples, offices, hospitals and blocks of flats
    for k, b in enumerate(B):
        if b['gone'] or not b['name'] or b['trade'] and b['use'] != 2 or b['use'] in (0, 9, 11) or not b['name'].isascii() or len(b['name']) > 30: continue
        ring = b['rings'][0]; face = b['face'][:len(ring)]; n = len(ring); W_ = [(float(np.hypot(*(ring[(i + 1) % n] - ring[i]))), i) for i in range(n) if face[i] == 1]
        if not W_: continue
        L, i = max(W_); w = min(L * .8, max(3, len(b['name']) * .34)); kn = kannada(b['name']); s = b['name'] + '|' + kn
        if s not in ix: ix[s] = len(NM); NM.append(s)
        rec(k, i, L / 2 - w / 2, L / 2 + w / 2, 0, 'name', ix[s], (int(np.floor(b['g'].centroid.x / T)), int(np.floor(b['g'].centroid.y / T)))); cnt['boards'] += 1
    run, A = [], []; [(run.extend([*c, len(A), len(r)]), A.extend(r)) for c, r in sorted(R.items())]; pos = []
    for k, w, u0, u1, *_ in A: ring = B[k]['rings'][0]; a, q = ring[(w + 1) % len(ring)], ring[w]; d = (q - a) / np.hypot(*(q - a)); m = a + d * (u0 + u1) / 2; pos.append(m - (np.floor(B[k]['g'].centroid.x / T) * T, np.floor(B[k]['g'].centroid.y / T) * T))
    pos = np.array(pos); col = lambda i: [a[i] for a in A]; n = pack(apath('shops', 'shops.bin'), dict(trades=TRADES, names=NM[1:]), dict(run=np.array(run, np.int32), b=np.array(col(0), np.uint32), wall=np.array(col(1), np.uint16), u0=np.round(np.array(col(2)) * 100).astype(np.uint16), u1=np.round(np.array(col(3)) * 100).astype(np.uint16), floor=np.array(col(4), np.uint8), kind=np.array(col(5), np.uint8), name=np.array(col(6), np.uint16), x=np.round(pos[:, 0] * 50).astype(np.int16), z=np.round(pos[:, 1] * 50).astype(np.int16)))
    json.dump(NM, open(os.path.join(RAWA, 'shopnames.json'), 'w'), ensure_ascii=False); print(dict(cnt), 'names', len(NM), 'words', len({w for s in NM for w in s.split('|')[-1].split()}), 'MB', n / 1e6)
def letters(folder):
    """A distance field for each Kannada word, set and joined by HarfBuzz (Pillow with libraqm). Font K: one 'glyph' a word."""
    from PIL import Image, ImageDraw, ImageFont, ImageOps; from scipy import ndimage; old = os.path.join(RAW, 'sf_src', 'glyphs.webp'); G = json.load(open(os.path.join(RAW, 'sf_src', 'glyphs.json'))); pub = os.path.dirname(apath('shops', 'glyphs.webp')); im = np.asarray(Image.open(old).convert('L')); W_ = im.shape[1]; pad = G['pad']; EM = 36; UPS = 4; cells = []
    for f in ('z', 'Z', 'n', 'N', 'w', 'd', 'y', 'g'): G['fonts'].pop(f, None)
    for k, f in G['fonts'].items():
        for ch, g in list(f['g'].items()):
            if ord(ch) > 0x24f and ch not in '’•': del f['g'][ch]; continue
            cells.append((g, im[g[1]:g[1] + g[3], g[0]:g[0] + g[2]]))
    words = sorted({w for s in json.load(open(os.path.join(RAWA, 'shopnames.json'))) for w in s.split('|')[-1].split()} | set('ಅಂಗಡಿ ಬಾಡಿಗೆಗೆ ಇದೆ'.split())); font = ImageFont.truetype(os.path.join(folder, 'kn700.ttf'), EM * UPS, layout_engine=ImageFont.Layout.RAQM); K_ = dict(em=EM, cap=.62, space=.3, kern={}, g={})
    for w in words:
        x0, y0, x1, y1 = font.getbbox(w, anchor='ls'); m = (pad + 1) * UPS; big = Image.new('L', (x1 - x0 + 2 * m, y1 - y0 + 2 * m), 0); ImageDraw.Draw(big).text((m - x0, m - y0), w, font=font, fill=255, anchor='ls'); a = np.asarray(big) > 127; d = (ndimage.distance_transform_edt(a) - ndimage.distance_transform_edt(~a)) / UPS; h, v = (d.shape[0] + UPS - 1) // UPS, (d.shape[1] + UPS - 1) // UPS; d = np.pad(d, ((0, h * UPS - d.shape[0]), (0, v * UPS - d.shape[1])), constant_values=-9).reshape(h, UPS, v, UPS).mean((1, 3)); q = np.clip(d / pad * 127 + 128, 0, 255).round().astype(np.uint8)
        g = [0, 0, v, h, round((x0 - m) / UPS / EM, 3), round((m - y0) / UPS / EM, 3), round(font.getlength(w) / UPS / EM, 3)]; K_['g'][w] = g; cells.append((g, q))
    G['fonts']['K'] = K_; cells.sort(key=lambda c: -c[0][3]); x = y = row = 0
    for g, q in cells:
        if x + g[2] + 1 > W_: x = 0; y += row + 1; row = 0
        g[0], g[1] = x, y; x += g[2] + 1; row = max(row, g[3])
    H = y + row; H += -H % 4; out = np.zeros((H, W_), np.uint8)
    for g, q in cells: out[g[1]:g[1] + g[3], g[0]:g[0] + g[2]] = q
    G['size'] = [W_, H]; json.dump(G, open(apath('shops', 'glyphs.json'), 'w'), ensure_ascii=False, separators=(',', ':')); I = Image.fromarray(out).convert('RGB'); I.save(os.path.join(pub, 'glyphs.webp'), quality=92, method=6); I.resize((W_ // 2, H // 2), Image.LANCZOS).save(os.path.join(pub, 'glyphs.s.webp'), quality=92); print('letters', len(cells), 'words', len(words), G['size'])
if __name__ == '__main__':
    if len(sys.argv) < 2 or 'shops' in sys.argv: shops()
    if 'letters' in sys.argv: letters(sys.argv[sys.argv.index('letters') + 1])
