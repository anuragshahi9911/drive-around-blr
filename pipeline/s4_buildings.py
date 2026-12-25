"""Stage 4: every building: footprint, height, age, kind, and what each of its walls looks onto.
Heights (docs/heights.md): the laser surveys of 2025 and 2023 (x_heights.py) where they saw a roof; for what was built since, the map; else the survey of 2010; else a guess."""
import collections, re
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import Polygon, Point
from common import *
from s1_read import osm, dem, H_at
import s2_streets as S
from shapely.geometry import LineString
import locality as LO
HIGH = [(3279.5, -2510, 204), (3291, -2511.5, 204), (3261.5, -2507, 204), (3250, -2505.5, 204), (3271, -2504.5, 196), (3270, -2512.5, 196), (3271, -2508.5, 196), (3272, -2501.5, 162), (3269.5, -2516, 162)]      # 345 California Street: the map gives every part the height of the tower's shoulder
KINDS = ['victorian','stucco','box','modern_res','old_office','tower','shop','industrial','civic','shed','roof']
TRADES = ['', 'cafe', 'restaurant', 'bar', 'grocery', 'clothes', 'beauty', 'laundry', 'bakery', 'bank', 'books', 'general', 'pharmacy', 'hotel', 'bike', 'flowers']
def trade(t):
    a, s = t.get('amenity'), t.get('shop')
    if a in ('cafe', 'ice_cream'): return 1
    if a in ('restaurant', 'fast_food'): return 2
    if a in ('bar', 'pub', 'nightclub'): return 3
    if a == 'bank': return 9
    if a == 'pharmacy': return 12
    if t.get('tourism') in ('hotel', 'hostel'): return 13
    if not s or s == 'vacant': return 0
    return {'convenience':4,'supermarket':4,'greengrocer':4,'alcohol':4,'deli':4,'clothes':5,'shoes':5,'jewelry':5,'boutique':5,'hairdresser':6,'beauty':6,'massage':6,'cosmetics':6,'tattoo':6,'laundry':7,'dry_cleaning':7,'bakery':8,'pastry':8,'books':10,'stationery':10,'chemist':12,'bicycle':14,'florist':15,'coffee':1,'tea':1,'confectionery':8,'butcher':4,'seafood':4,'dairy':4,'farm':4,'wine':4,'beverages':4,'tailor':5,'fabric':5,'bag':5,'copyshop':10,'motorcycle':14,'motorcycle_repair':14,'car':14,'car_repair':14,'car_parts':14,'tyres':14,'medical_supply':12,'optician':12}.get(s, 11)
def fnum(s, d=0.):
    m = re.search(r'-?\d+(\.\d+)?', str(s or '')); return float(m.group()) if m else d

def road_cells():
    """The road surface cut into small squares, so that asking about one spot does not look at the whole city."""
    out = []
    def cut(g, x0, z0, x1, z1):
        if g.is_empty: return
        if x1 - x0 <= 130: out.extend(p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon'); return
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        for a, b, c, d in ((x0, z0, xm, zm), (xm, z0, x1, zm), (x0, zm, xm, z1), (xm, zm, x1, z1)): cut(shapely.clip_by_rect(g, a, b, c, d), a, b, c, d)
    cut(S.road(), -8192, -8192, 8192, 8192); return out

polys = lambda g, least=6: sorted((p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > least), key=lambda p: -p.area)
stout = lambda g: polys(g.buffer(-.5, join_style='mitre').buffer(.5, join_style='mitre'), 12)      # without slivers

OV = os.environ.get('BLR_OV', '/home/user/ov')
def seen(G):
    """Roof heights over the ground from Google's satellite heights of 2023 (0.5 m steps): the 80th of a hundred points inside each outline."""
    from rasterio.warp import transform; hx = json.load(open(os.path.join(OV, 'hidx.json'))); xs, own = [], []
    for i, p in enumerate(G):
        q = p.buffer(-1.2); q = q if not q.is_empty else p; c = p.representative_point(); x0, z0, x1, z1 = q.bounds; n = 3 if p.area < 250 else 6; v = [(c.x, c.y)] + [(x0 + (x1 - x0) * (a + .5) / n, z0 + (z1 - z0) * (b + .5) / n) for a in range(n) for b in range(n)]; xs += v; own += [i] * len(v)
    xs, own = np.array(xs), np.array(own); ok = shapely.contains_xy(np.array(G, object)[own], xs[:, 0], xs[:, 1]); xs, own = xs[ok], own[ok]; lo, la = unproject(xs[:, 0], xs[:, 1]); e, n = map(np.array, transform('EPSG:4326', 'EPSG:32643', lo, la)); val = np.zeros(len(e))
    for name, b in hx:
        k = (e >= b[0]) & (e < b[2]) & (n > b[1]) & (n <= b[3])
        if not k.any(): continue
        A = np.load(os.path.join(OV, f'h_{name}.npy'), mmap_mode='r'); s = (b[2] - b[0]) / A.shape[1]; val[k] = np.maximum(val[k], np.asarray(A)[np.minimum(((b[3] - n[k]) / s).astype(int), A.shape[0] - 1), np.minimum(((e[k] - b[0]) / s).astype(int), A.shape[1] - 1)] / 2)
    o = np.argsort(own, kind='stable'); own, val = own[o], val[o]; a, b = np.searchsorted(own, np.arange(len(G))), np.searchsorted(own, np.arange(len(G)), side='right'); return np.array([np.percentile(val[i:j], 80) if j > i else 0 for i, j in zip(a, b)])
USES = ['house', 'flats', 'office', 'shops', 'school', 'worship', 'hospital', 'hotel', 'works', 'hut', 'mall', 'roof']
CATS = [(1, r'cafe|coffee|tea_|ice_cream|dessert|juice|bakery_cafe'), (8, r'bakery|sweet|cake'), (2, r'restaurant|food|pizza|biryani|diner|eatery|breakfast|canteen|mess'), (3, r'\bbar\b|pub|brew|lounge|nightlife|liquor|wine'), (4, r'grocer|supermarket|convenience|market|vegetable|fruit|meat|fish|dairy|butcher'), (5, r'cloth|fashion|apparel|shoe|boutique|jewel|tailor|textile|saree'), (6, r'beauty|salon|spa|barber|hair|cosmetic|tattoo|massage'), (7, r'laundry|dry_clean'), (9, r'bank|atm|financial|insurance|credit'), (10, r'book|stationer|print'), (12, r'pharmac|chemist|drug|clinic|dentist|dental|doctor|diagnos|medical|health|physio|optic|eye'), (13, r'hotel|lodging|hostel|guest|\bpg\b|accommodation'), (14, r'bicycle|bike|motorcycle|scooter|auto|car_|tire|vehicle|gas_station'), (15, r'florist|flower|nursery')]
NOSHOP = re.compile(r'(?i)apartment|residence|layout$|home_service|lake|park$|playground|temple|church|mosque|school|college|land|neighbou?rhood|locality|street|bus_|corporate|software|information_tech|b2b|professional|consult|real_estate|event|industr|manufact|advert|market(ing)|private|atm$|historic|monument|condomin|farm|stadium|association|organi[sz]ation')
BAD = re.compile(r'(?i)toilet|residence|\bnivas|nilaya|\bhome of|\bhouse\b|\bmy home|\bville\b|@|https?:|www\.|\d{6,}|escort|massage|call girl|dating|sex|gigolo|\bpvt\b|private limited|\bllp\b|\bltd\b|consult|solutions|technolog|software|layout$|\bcross\b|\bmain\b|\broad\b|bus stop')
def tidy(n):
    n = re.split(r'\s+[-|–—:•(\[]+\s*|\s*[|(\[,]\s*|\s{2,}', n.strip())[0].strip(' .,-'); n = re.sub(r"[^\w\s&.'’+/!-]", '', n); return n if 2 < len(n) <= 28 else ''
FINER = {'fitness_centre': 'gym', 'yes': 'store', 'it': 'office it', 'dentist': 'dental clinic', 'doctors': 'doctor', 'hospital': 'clinic', 'laboratory': 'diagnostics', 'mobile_phone': 'mobile phone', 'optician': 'optician', 'interior_decoration': 'interior', 'coworking_space': 'office', 'driving_school': 'school', 'language_school': 'school', 'music_school': 'music school', 'educational_institution': 'school', 'hostel': 'hostel', 'atm': 'atm'}
def stalls():
    """Shops, places to eat, offices, clinics of the owner's map file (extra.py), as places() lists them: [(lon, lat, trade, name, category)]."""
    out = []
    for lon, lat, t in __import__('extra').load().get('pois', ()):
        n = t.get('name') or ''; a, s, o = t.get('amenity'), t.get('shop'), t.get('office')
        if not n or BAD.search(n) or not (n := tidy(n)): continue
        k = trade(t); cat = s or a or o or t.get('tourism') or t.get('leisure') or t.get('healthcare') or t.get('craft') or ''
        if not k: k = 12 if a in ('clinic', 'dentist', 'doctors', 'hospital') or t.get('healthcare') else 9 if a == 'atm' or o in ('insurance', 'financial') else 13 if t.get('tourism') in ('guest_house', 'apartment') else 11 if o or t.get('craft') or t.get('leisure') == 'fitness_centre' or a in ('coworking_space', 'internet_cafe', 'driving_school', 'language_school', 'music_school', 'training', 'prep_school', 'veterinary', 'food_court', 'car_rental', 'car_wash') else 0
        if k: out.append((lon, lat, k, n, FINER.get(cat, 'office' if o and not s and not a else cat)))
    return out
def merged(own, more):
    """Shops of Overture (own: [x, z, trade, name, category, sure]) and of the map file (more, the same): one shop in both stands where the map has it; its trade is Overture's unless that knew only `shop`. -> list, how many moved, how many new."""
    from extra import alike
    if not more: return own, 0, 0
    own = [list(p) for p in own]; t = STRtree(shapely.points([p[:2] for p in own] or [(1e7, 1e7)])); used = set(); n = m = 0; new = []; last = collections.defaultdict(list)
    for q in more:
        if any(abs(o[0] - q[0]) + abs(o[1] - q[1]) < 40 for o in last[q[3].lower()]): continue      # a point and the outline of its house
        last[q[3].lower()].append(q); hit = [int(i) for i in t.query(Point(q[0], q[1]), 'dwithin', 60) if int(i) not in used and alike(own[i][3], q[3])] if own else []
        if hit: i = min(hit, key=lambda i: np.hypot(own[i][0] - q[0], own[i][1] - q[1])); used.add(i); p = own[i]; p[0], p[1], p[5] = q[0], q[1], 1.5; p[2] = q[2] if p[2] == 11 else p[2]; n += 1
        else: new.append(tuple(q)); m += 1
        for i in hit: used.add(i) if own[i][3].lower() == q[3].lower() else None
    return [tuple(p) for p in own] + new, n, m
def places():
    """Shops with their real names: [(x, z, trade, name, category, sure)]"""
    out = []
    for r in __import__('s1_read').table('places'):
        n = (r['names'] or {}).get('primary') or ''; cat = ' '.join([r.get('basic_category') or '', *((r.get('taxonomy') or {}).get('hierarchy') or [])]); c = r.get('confidence') or 0
        if c < .5 or (r.get('operating_status') or 'open') != 'open' or BAD.search(n) or NOSHOP.search(r.get('basic_category') or '') or not (n := tidy(n)): continue
        k = next((k for k, p in CATS if re.search(p, cat)), 11 if re.search(r'shop|retail|store|service|electronics|furniture|hardware|repair|gym|fitness|sport|travel|pet', cat) else 0)
        if k: g = shapely.from_wkb(r['geometry']); x, z = project(g.x, g.y); out.append((float(x), float(z), k, n, r.get('basic_category') or '', c))
    B_ = S.BOX.buffer(60); more = [(float(x), float(z), k, n, c, 1.4) for lon, lat, k, n, c in stalls() for x, z in (project(lon, lat),) if B_.contains(Point(x, z))]
    out, n, m = merged(out, more); out.sort(key=lambda p: -p[5]); print('shops with names', len(out), 'of them stand where the map file has them', n, 'only there', m); return out
def use_of(t, h, area, floors, wide, luck):
    """What a building is for: the map's word where it has one, else its size and the street it stands on."""
    b = t.get('building', 'yes'); n = t.get('name', '').lower()
    if b in ('roof', 'carport', 'shelter'): return 11
    if b in ('school', 'college', 'university', 'kindergarten', 'dormitory', 'library') or re.search(r'school|college|vidya|academy', n): return 4
    if b in ('temple', 'mosque', 'church', 'chapel', 'cathedral', 'shrine', 'religious') or re.search(r'temple|masjid|church|devasthana', n): return 5
    if b == 'hospital' or 'hospital' in n: return 6
    if b == 'hotel' or 'hotel' in n: return 7
    if b in ('industrial', 'warehouse', 'manufacture', 'hangar', 'factory'): return 8
    if b in ('hut', 'shed', 'garage', 'garages', 'static_caravan') or h < 3.4 and area < 90 and (area < 22 or luck() < .4): return 9
    if b == 'office' or re.search(r'tech park|ecospace|ecoworld|rmz|embassy|prestige tech', n): return 2
    if b in ('retail', 'supermarket') : return 3 if area < 2500 else 10
    if b in ('apartments', 'residential') and (h > 9 or area > 300): return 1
    if b == 'commercial': return 2 if h > 18 and area > 500 else 3
    if b in ('house', 'detached', 'terrace', 'semidetached_house', 'bungalow'): return 0
    if h > 15: return 1 if area < 900 or luck() < .65 else 2
    if area > 900: return 8 if h < 9 else 2 if wide else 1
    if h > 12.5 or area > 330 and h > 9: return 1
    return 0
HOLY = {'hindu_place_of_worship': 'temple', 'muslim_place_of_worship': 'mosque', 'christian_place_of_worship': 'church', 'buddhist_place_of_worship': 'temple', 'religious_landmark': 'temple', 'place_of_worship': 'temple'}
def faith(n, d=''):
    n = n.lower(); return 'gurudwara' if re.search(r'gurudwara|gurdwara|sikh', n) else 'jain' if re.search(r'\bjain|swetamb|digamb|derasar', n) else 'mosque' if re.search(r'masjid|mosque|dargah|madrasa|idgah|maszid', n) else 'church' if re.search(r'church|chapel|cathedral|basilica|assembly of god|shrine of our', n) else d or 'temple'
WORSHIP = {'hindu': 'temple', 'buddhist': 'temple', 'christian': 'church', 'muslim': 'mosque', 'jain': 'jain', 'sikh': 'gurudwara'}
HOLYN = re.compile(r'(?i)temple|devasthan|devalaya|mandir|gudi\b|kovil|masjid|mosque|dargah|church|chapel|cathedral|basilica|shrine|ashram|matha?\b|mutt\b|basadi|jinalaya|gurudwara|gurdwara'); NOTHOLY = re.compile(r'(?i)\b(hotel|residency|inn|lodge|resort|hospital|clinic|school|college|apartments?|restaurant|bakery|stores?|pandit|astrolog\w*|jyotish\w*)\b')
def holy(t):
    """The shape of a place of worship: by the religion the map gives, else by its name, else none."""
    n = t.get('name', ''); b = t.get('building'); return faith(n, WORSHIP[t['religion']]) if t.get('religion') in WORSHIP else '' if t.get('religion') else b if b in ('temple', 'church', 'mosque') else {'chapel': 'church', 'cathedral': 'church', 'shrine': 'temple'}.get(b) or (faith(n) if HOLYN.search(n) else '')
def mapped_marks(G, tr, area):
    """The same from the owner's map file (extra.py), which knows the very house: {number: (use, name, shape)}, and houses that are surely no temple. A use of None: only the name (police, library ...)."""
    out, no = {}, set(); X = __import__('extra').load(); L = [(shapely.transform(shapely.from_wkb(b), lambda c: np.stack(project(c[:, 0], c[:, 1]), 1)), t) for b, t in X.get('marks', ())] + [(Point(*map(float, project(x, z))), t) for x, z, t in X.get('pois', ())]; cnt = collections.Counter()
    for g, t in L:
        if not S.BOX.intersects(g): continue
        a, b, n = t.get('amenity'), t.get('building'), tidy(t.get('name', '')); pray = a == 'place_of_worship' or b in ('temple', 'church', 'mosque', 'shrine', 'chapel', 'cathedral') and not any(k in t for k in ('amenity', 'tourism', 'shop', 'office')); stay = t.get('tourism') in ('hotel', 'hostel', 'guest_house') or b == 'hotel'; learn = a in ('school', 'college', 'university', 'kindergarten') or b in ('school', 'college', 'university'); heal = a == 'hospital' or b == 'hospital'; film = a == 'cinema' or b == 'cinema'
        if pray: k = holy(t); w = (5, 12, 3500, 8) if k else (None, 12, 1e5, 8)      # a fire temple, or one whose faith nobody wrote: only its name
        else: k = 'cinema' if film else ''; w = (10, 420, 1e6, 12) if film else (7, 90, 3e4, 4) if stay else (4, 160, 1e5, 8) if learn else (6, 200, 1e5, 8) if heal else (10, 1700, 1e6, 6) if t.get('shop') == 'mall' else (2, 300, 1e5, 2) if 'office' in t and b and g.geom_type != 'Point' else (None, 60, 1e5, 5) if a in ('police', 'library', 'courthouse', 'post_office', 'fire_station', 'townhall', 'theatre', 'community_centre', 'bus_station', 'marketplace') else (None, 20, 1e6, 0) if g.geom_type == 'Point' and ('shop' in t or 'office' in t) else None
        if not w: continue
        u, least, most, reach = w; I = [int(i) for i in tr.query(g, 'dwithin', reach)]
        if g.geom_type != 'Point':      # its own outline, or the biggest house inside its ground
            I = [i for i in I if g.buffer(2).contains(G[i].representative_point())]; own = [i for i in I if G[i].intersection(g).area > .6 * max(g.area, G[i].area)]; I = own or I
        if not pray: no.update(i for i in I if g.geom_type != 'Point' or G[i].distance(g) < .5)
        if u is None and a not in ('police', 'library', 'courthouse', 'post_office', 'fire_station', 'townhall', 'theatre', 'community_centre', 'bus_station', 'marketplace', 'place_of_worship'): continue
        I = [i for i in I if least <= area[i] <= most and i not in out]
        if not I or not n and not pray: continue
        i = min(I, key=lambda i: G[i].distance(g) if g.geom_type == 'Point' else -area[i]); out[i] = (u, n, k); cnt[k or (USES[u] if u is not None else a)] += 1
    if X: print('known from the map file', dict(cnt))
    return out, no - {i for i, v in out.items() if v[0] == 5}
def marks(G, tr, area):
    """What the list of places knows of single buildings: {number: (use, name, shape)}. Only where the place lies in the outline or right before it."""
    out, no = mapped_marks(G, tr, area); low = lambda i, u: i not in out or out[i][0] == u
    from extra import alike; ours = [(G[i], v) for i, v in out.items() if v[0] == 5]; ot = STRtree([g for g, _ in ours] or [Point(1e7, 1e7)])
    for r in sorted(__import__('s1_read').table('places'), key=lambda r: -(r.get('confidence') or 0)):
        c = r.get('basic_category') or ''; n = (r['names'] or {}).get('primary') or ''; sure = r.get('confidence') or 0
        if sure < .55 or (r.get('operating_status') or 'open') != 'open': continue
        k = HOLY.get(c) or (faith(n) if c == 'religious_organization' and re.search(r'(?i)temple|devasthan|masjid|mosque|church|gurudwara|mandir|basadi|matha\b', n) else None)
        if k and NOTHOLY.search(n) and not HOLYN.search(n): continue      # a hotel is no church, whatever the list says
        u, reach, least, most = (5, 9, 12, 3500) if k else (4, 16, 220, 1e5) if c in ('high_school', 'elementary_school', 'middle_school', 'college_university') and re.search(r'(?i)school|college|vidya|convent|academy|institut|universit', n) else (6, 14, 260, 1e5) if c in ('hospital', 'specialty_hospital') and re.search(r'(?i)hospital|nursing home', n) else (10, 26, 1700, 1e6) if c == 'shopping_mall' and re.search(r'(?i)mall|central|plaza|market|forum|complex|arcade', n) else (10, 22, 650, 1e6) if c == 'movie_theater' and re.search(r'(?i)theat|cinema|talkies|pvr|inox|cinepolis|multiplex', n) else (0, 0, 0, 0)
        if not u: continue
        g = shapely.from_wkb(r['geometry']); p = Point(*map(float, project(g.x, g.y)))
        if u == 5 and ours and any(q.distance(p) < 12 or q.distance(p) < 70 and alike(v[1], n) for q, v in (ours[j] for j in ot.query(p, 'dwithin', 70))): continue      # the map file has it already
        I = [i for i in tr.query(p, 'dwithin', reach) if least <= area[i] <= most and low(i, u) and not (u == 5 and (i in no or i in out))]
        if not I: continue
        i = min(I, key=(lambda i: G[i].distance(p) + (6 if area[i] > 900 else 0)) if u == 5 else (lambda i: G[i].distance(p) - min(area[i], 2500) / 250)); n = tidy(n)
        if i not in out and n: out[i] = (u, n, faith(n, k) if k else 'cinema' if c == 'movie_theater' else '')
    print('known from the list of places', collections.Counter(v[2] or (USES[v[0]] if v[0] is not None else 'named') for v in out.values())); return out
KIND = {0: 2, 1: 3, 2: 5, 3: 6, 4: 8, 5: 8, 6: 8, 7: 6, 8: 7, 9: 9, 10: 6, 11: 10}
def make():
    nodes, _, areas = osm(); H = dem(); P, E, _ = S.graph(); rng = np.random.default_rng(7)
    B = [(g, t, k, False) for k, (_, g, t) in enumerate(areas) if 'building' in t and t['building'] != 'no' and g.area > 7 and S.BOX.contains(g.representative_point())]; first = len(B); was = [b[0] for b in B]
    # one house drawn twice by two sources: the larger outline stays
    tr = STRtree(was); a, b = tr.query([g.representative_point() for g in was], 'within'); ar = np.array([g.area for g in was]); twice = np.zeros(first, bool); m = a != b; twice[a[m][ar[a[m]] < ar[b[m]]]] = True; simple = [shapely.simplify(g, .15) for g in was]; sat = seen(was); print('buildings', first, 'twice', int(twice.sum()), flush=True)
    big = [LineString(e['p']) for e in E if e['c'] in (1, 2, 3, 4) or e['name'] in ('27th Main Road', '14th Main Road', '19th Main Road')]; main = np.zeros(first, bool); main[STRtree(big).query(was, 'dwithin', 17)[0]] = True
    base = np.zeros((first, 2))
    for i, g in enumerate(simple): c = np.asarray(g.exterior.coords); y = H_at(H, c[:, 0], c[:, 1]); base[i] = y.min(), y.max()
    mid = np.array([[g.centroid.x, g.centroid.y] for g in was]); LO.field(mid[~twice, 0], mid[~twice, 1], ar[~twice], np.clip(sat[~twice], 3, 60)); zn = LO.zone(mid[:, 0], mid[:, 1]); told = marks(was, tr, ar); by = np.zeros(first, bool); by[STRtree([LineString(e['p']) for e in E if e['wheels'] and not e['tunnel'] and not e['bridge'] and e['c'] <= 7]).query(was, 'dwithin', 9)[0]] = True
    PL = stage('places', places); near = tr.query_nearest(shapely.points([p[:2] for p in PL]), max_distance=12, all_matches=False); shop = collections.defaultdict(list); [shop[b].append(a) for a, b in zip(*near)]; out = []
    for i, (g, t, own, part) in enumerate(B):
        dice = np.random.default_rng(i); luck = dice.random; lv = fnum(t.get('building:levels')); lv = 0 if lv > 60 else lv; tag = fnum(t.get('height')); s = sat[i]; area = g.area
        h = tag or (lv * 3.15 + .9 if lv else 0) or (s if s > 2.6 else (6.6 if area > 45 else 3.1)); h = min(max(h, 2.6), 130)
        if not tag and not lv and area < 60 and h > 13: h = 9.6      # a leaning neighbour
        if not tag and not lv: h = min(h, 5 + 2.6 * area ** .5)      # no needle where a crane or a tree was measured
        q = LO.ZONES[zn[i]]; h = max(h, 6.9) if q == 'pete' and not tag and not lv and area > 28 else h; n = max(1, round((h - .6) / 3.1)); h = h if tag or h < 5 else n * 3.1 + .7; use = use_of(t, h, area, n, main[i], luck); use = told[i][0] if i in told and told[i][0] is not None and use not in (11,) else (2 if use in (0, 1, 3, 9) else use) if i in told else 8 if q == 'works' and use in (0, 1) and area > 260 and h < 13 else use; w = [PL[k] for k in shop.get(i, [])]; tk = 0
        if w and use not in (4, 5, 9, 11): tk = max(set(k := [p[2] for p in w]), key=k.count)
        elif use in (0, 1, 3) and area > (18 if q in ('pete', 'dense') else 45) and (main[i] or by[i]) and luck() < LO.STREET_ODDS[q][0 if main[i] else 1]: a_, p_ = LO.TRADE_P.get(q) or LO.TRADE_P['']; tk = int(dice.choice(a_, p=np.array(p_) / sum(p_)))
        if tk and use == 0 and (main[i] or len(w) > 1 or q == 'pete'): use = 3
        if tk and use == 0 and h < 10: tk = tk if luck() < .8 else 0
        if use == 3 and not tk: tk = 11
        y = int({0: dice.triangular(1985, 2008, 2024), 1: dice.triangular(1998, 2014, 2025), 2: dice.triangular(2002, 2014, 2025), 3: dice.triangular(1990, 2010, 2024)}.get(use, dice.triangular(1985, 2005, 2022))); kind = KIND[use]
        if use == 1 and (h > 20 or area > 700): kind = 5
        lk = LO.look(zn[i], use, h, area, luck); y -= {1: 28, 2: 45, 3: 38}.get(lk, 0)
        out.append(dict(look=lk, zone=int(zn[i]), g=simple[i], h=float(h), mn=0., y=y, kind=kind, use=use, trade=tk, part=False, own=own, gone=bool(twice[i]), lv=int(n), units=0, name=t.get('name', '') or (told[i][1] if i in told else ''), shape=(told[i][2] if i in told else faith(t.get('name', '') + ' ' + t.get('building', ''))) if use == 5 else told[i][2] if i in told else '', rh=0., colour=t.get('building:colour', ''), wall='', h0=float(h), src='map' if tag or lv else 'satellite', lo=float(base[i, 0]), hi=float(base[i, 1])))
    print('uses', {USES[k]: v for k, v in collections.Counter(b['use'] for b in out).items()}); par = S.parcels()
    # what lies under the street, or stands in the middle of it by a slip of the map, is kept in the list (numbers stay the same) but not built
    rc = STRtree(road_cells())
    def on_road(G): v = np.zeros(len(G)); a, b = rc.query(G, 'intersects'); np.add.at(v, a, shapely.area(shapely.intersection(np.array(G, object)[a], rc.geometries[b]))); return v
    def street(b, v):
        """A house and the street: b as it is built, and the further pieces of it. A street through a house: what is left of the ground floor stands beside it, the floors above go across."""
        b = dict(b); g = b['g']
        if b['mn'] < 3 and (v > .5 * g.area or b['h'] < 3.3 and b['part'] and (v > 100 or 'Transit Center' in b['name'])): b['gone'] = True
        elif b['mn'] >= 3 and b['h'] < b['mn'] + 2: b['h'] = b['mn'] + max(b['h'], 3.) if b['part'] else b['h']
        if b['gone'] or v < .05: return b, []
        if b['mn'] >= 3: b['mn'] = max(b['mn'], min(5., b['h'] - 2.5)); return b, []
        way = shapely.unary_union(rc.geometries[rc.query(g, 'intersects')]); rest = polys(g.difference(way.buffer(.12, join_style='mitre')).buffer(-.2, join_style='mitre').buffer(.2, join_style='mitre')); across = g.intersection(way.buffer(.12, join_style='mitre'))
        if not rest: b['gone'] = True; return b, []
        more = [{**b, 'g': shapely.simplify(p, .12), 'mn': 4.8, 'part': True, 'trade': 0} for p in polys(across)] if b['h'] > 7.4 and v > 14 and across.buffer(-1.4).area > 3 else []
        b['g'] = shapely.simplify(rest[0], .05); return b, more + [{**b, 'g': shapely.simplify(p, .05), 'part': True} for p in rest[1:] if p.area > 20]
    over = on_road([b['g'] for b in out]); more, late, cut = [], [], 0
    for i in range(len(out)):
        b = out[i]; out[i], new = street(b, over[i]); cut += len(new) > 0
        if i >= first: late += new; continue
        if B[i][0] is was[i] and over[i] < .05: continue
        sw = shapely.simplify(was[i], .12)
        # as many numbers as this house took before: pieces that are no longer there leave an empty place, new ones go to the end
        s0 = b if b['h'] == b['h0'] and b['g'].equals(sw) else {**b, 'g': sw, 'h': b['h0'], 'part': (p := B[i][3]), 'gone': bool(B[i][1].get('sunk')) or p and b['h0'] > 16 and sw.area < 12}
        n = len(new) if s0 is b else len(street(s0, on_road([sw])[0])[1]); more += new[:n] + [{**out[i], 'gone': True}] * (n - len(new)); late += new[n:]
    # a footpath before every front: whoever stands nearer to the road than that is cut back a little, as much as the house can spare
    foot = np.where(main, 1.35, .75); step = 0; walls = 0
    for i, j in zip(*(lambda q: (np.unique(q[0]), range(10 ** 9)))(rc.query([b['g'] for b in out], 'dwithin', 1.4))):
        b = out[i]; g = b['g']
        if b['gone'] or b['mn'] >= 1 or g.area < 14: continue
        x0, z0, x1, z1 = g.bounds; way = shapely.unary_union([shapely.clip_by_rect(rc.geometries[k], x0 - 3, z0 - 3, x1 + 3, z1 + 3) for k in rc.query(g, 'dwithin', foot[i])])
        if way.is_empty: continue
        walls += 1
        for f in (foot[i], foot[i] * .6, .45):
            r = polys(g.difference(way.buffer(f, join_style='mitre', mitre_limit=2)).buffer(-.3, join_style='mitre').buffer(.3, join_style='mitre'))
            if r and r[0].area > max(.74 * g.area, 14): b['g'] = shapely.simplify(r[0], .08); step += 1; break
    print('stood nearer to the road than a footpath', walls, 'cut back', step)
    # not in a lake, not on the rails, not in each other
    sea = STRtree([g for _, g, t in areas if t.get('natural') == 'water'] or [Point(1e6, 1e6)]); rail = STRtree([LineString(p) for _, _, p, t in osm()[1] if t.get('railway') == 'rail' and len(p) > 1 and str(t.get('layer', '0')) in ('0', '')] or [Point(1e6, 1e6)]); G9 = [b['g'] for b in out]; no = collections.Counter()
    for i in np.unique(sea.query(G9, 'intersects')[0]):
        b = out[i]
        if not b['gone'] and b['g'].intersection(shapely.unary_union(sea.geometries[sea.query(b['g'], 'intersects')])).area > .34 * b['g'].area: b['gone'] = True; no['water'] += 1
    for i in np.unique(rail.query(G9, 'dwithin', 2.4)[0]):
        b = out[i]; r = polys(b['g'].difference(shapely.unary_union(rail.geometries[rail.query(b['g'], 'dwithin', 3)]).buffer(2.6)))
        if b['gone'] or b['use'] == 11 or b['mn'] > 3: continue
        if r and r[0].area > max(.5 * b['g'].area, 14): b['g'] = shapely.simplify(r[0], .08)
        else: b['gone'] = True
        no['rails'] += 1
    t9 = STRtree([b['g'] for b in out]); p9, q9 = t9.query([b['g'] for b in out], 'intersects'); k9 = p9 < q9
    for i, j in zip(p9[k9], q9[k9]):
        a, b = out[i], out[j]; a, b = (a, b) if a['g'].area >= b['g'].area else (b, a)
        if a['gone'] or b['gone'] or a['part'] or b['part'] or a['mn'] > 2 or b['mn'] > 2: continue
        s9 = a['g'].intersection(b['g']).area
        if s9 < 4 or s9 < .1 * b['g'].area: continue
        r = polys(b['g'].difference(a['g'].buffer(.05, join_style='mitre')))
        if r and r[0].area > max(.45 * b['g'].area, 14): b['g'] = shapely.simplify(r[0], .06)
        else: b['gone'] = True
        no['each other'] += 1
    print('put right: in', dict(no))
    podiums, out = out[first:], out[:first]; out += more + podiums + late; print('not built', sum(b['gone'] for b in out), 'cut back from the street', cut, 'pieces', len(more), 'then new', len(podiums) + len(late))
    G = [b['g'] for b in out]; none = Polygon()
    for b in out[first:]: c = np.asarray(b['g'].exterior.coords); y = H_at(H, c[:, 0], c[:, 1]); b['lo'], b['hi'] = float(y.min()), float(y.max())
    # walls: a wall touching a neighbour is blank up to that neighbour's roof; one that looks onto a street carries the front
    m, o, who = [], [], []
    for i, g in enumerate(G):
        g = shapely.geometry.polygon.orient(g, 1.0); rings = [np.asarray(r.coords) for r in [g.exterior, *g.interiors]]; out[i]['rings'] = [r[:-1] for r in rings]
        for r in rings: d = np.diff(r, axis=0); n = np.hypot(*d.T) + 1e-9; m.append((r[:-1] + r[1:]) / 2); o.append(np.stack([d[:, 1], -d[:, 0]], 1) / n[:, None]); who.append(np.full(len(d), i))
    m, o, who = map(np.concatenate, (m, o, who)); tree = STRtree([none if b['gone'] else g for g, b in zip(G, out)]); top = np.array([b['hi'] * .5 + b['lo'] * .5 + b['h'] for b in out]); cover = np.zeros(len(m)); blocked = np.zeros(len(m), bool); street = np.zeros(len(m), bool)
    pt = STRtree([p for _, p, _ in par]); rp = road_cells(); rt = STRtree(rp)
    for d in (.35, 1.0, 2.5, 5, 9, 14):
        p = shapely.points(m + o * d); a, b = tree.query(p, 'intersects'); k = who[a] != b; a, b = a[k], b[k]
        if d <= 1: np.maximum.at(cover, a, top[b])
        hit = np.zeros(len(m), bool); hit[a] = True; blocked |= hit & (d > .5)
        pub = np.ones(len(m), bool); pub[pt.query(p, 'intersects')[0]] = False
        if d >= 2.5: rd = np.zeros(len(m), bool); rd[rt.query(p, 'dwithin', 3.5)[0]] = True; street |= pub & rd & ~blocked
    at = 0
    for i, b in enumerate(out):
        n = sum(len(r) for r in b['rings']); s = slice(at, at + n); at += n; b['cover'] = np.maximum(cover[s] - b['lo'], 0); b['face'] = np.where(street[s], 1, np.where(cover[s] > 0, 2, 0)).astype(np.uint8)
    print('kinds', {KINDS[k]: v for k, v in collections.Counter(b['kind'] for b in out).items()}, 'shops', sum(b['trade'] > 0 for b in out), 'street walls', int(street.sum()), 'of', len(m)); return out
buildings = lambda: stage('buildings', make)
if __name__ == '__main__': buildings()
