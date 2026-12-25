"""What one can look for from any area, for the WHOLE city, whether an area is made yet or not: every named street with the locality it runs in, neighbourhoods and layouts, PIN codes, apartments, temples, schools, bus stops ...
-> public/journey/all.bin (read once, when the search is first used) and public/journey/shops/<letter>.bin (read when a word with that letter is typed). Reader: src/features/journey/search.ts.
   python3 pipeline/x_all.py          (needs raw/city/ with names.pkl from names.py; once for all areas, again only after names.py, x_hoods.py or areas.json changed)
all.bin: meta.areas, meta.names, meta.hoods, meta.alts {entry: other name}; arrays, one entry each: name (u32: into names), hood (u16: into hoods), area, x, z (metres in that area), kind (KINDS of x_search.py; 100 street, 101 neighbourhood, 102 PIN code, 103 a street that only addresses speak of), size."""
import os, re, sys, json, pickle, collections, numpy as np, shapely, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from common import ROOT, AREAS, pack
import names as N, x_hoods as H, x_search as Q, s4_buildings as B
CITY = os.path.join(ROOT, 'raw', 'city'); OUT = os.path.join(ROOT, 'public', 'journey'); KM = np.array([N.MX, N.MZ]); C0 = np.array([N.LO, N.LA]); K = {k: i for i, k in enumerate(Q.KINDS)}
flat = lambda p: (np.asarray(p, float) - C0) * KM; JUNK = re.compile(r"substation|sewage|crematorium|\(u/c\)|residence$|\bhouse$|\bhome$|nilaya|nivas|\bpg\b|\bpgs?\b|hostel|\d{6}|construction|vacant|parking|toilet", re.I); BARE = re.compile(r'(block|tower|phase|sector|gate|wing|building|apartment|apartments|school|temple|hospital|park|main block)?[\s\-A-Z0-9]{0,4}', re.I)
def ground():
    """Area that owns a place, metres in it, and the name of the neighbourhood."""
    from math import cos, pi; k = lambda p: (-(111412.84 * cos(p) - 93.5 * cos(3 * p)), 111132.92 - 559.82 * cos(2 * p) + 1.175 * cos(4 * p)); kk = [k(a['origin'][1] * pi / 180) for a in AREAS]
    L, O = H.city(); hn = sorted({l[0] for l in L} | {o[0] for o in O}); hi = {n: i for i, n in enumerate(hn)}; T = cKDTree(flat([l[1:] for l in L])); own = np.array([hi[l[0]] for l in L]); tr = shapely.STRtree([g for _, g in O]); on = np.array([hi[n] for n, _ in O])
    def f(ll):
        ll = np.asarray(ll, float).reshape(-1, 2); a = np.full(len(ll), 255); xz = np.zeros((len(ll), 2)); h = own[T.query(flat(ll))[1]].copy()
        for i, v in enumerate(AREAS): c = v['core']; m = (a == 255) & (ll[:, 0] >= c[0]) & (ll[:, 0] < c[2]) & (ll[:, 1] >= c[1]) & (ll[:, 1] < c[3]); a[m] = i; xz[m] = np.stack([(ll[m, 0] - v['origin'][0]) * kk[i][0], -(ll[m, 1] - v['origin'][1]) * kk[i][1]], 1)
        p, q = tr.query(shapely.points(ll), 'within'); o = np.argsort(q, kind='stable'); h[p[o]] = on[q[o]]; return a, xz, h      # smaller outlines last: they win
    return hn, f
def streets(f):
    """One entry for each street: pieces of one name that lie within 300 m of one another. It stands on its longest piece. A long road gets one for every neighbourhood it goes through."""
    D = pickle.load(open(N.OUT, 'rb')); R9 = [(N.tidy(N.latin(t['name'])) if re.search('[\u0c80-\u0cff]', t['name']) else N.tidy(t['name']), p) for p, t in __import__('extra').load().get('roads', ()) if t.get('name')]
    if R9: D = {**D, 'name': [*D['name'], *(n for n, _ in R9)], 'at': np.concatenate([D['at'], [p[len(p) // 2] for _, p in R9]]), 'ln': np.concatenate([D['ln'], [np.hypot(*np.diff(p * KM, axis=0).T).sum() for _, p in R9]])}      # streets only the owner's map file has
    X = flat(D['at']); by = collections.defaultdict(list); _, _, hood = f(D['at']); out = []
    for i, n in enumerate(D['name']): by[n].append(i)
    for n, l in by.items():
        if not re.search('[A-Za-z]', n) or len(n) > 60 or re.search(r'^(internal|service|main|cross|unnamed|private)? ?(road|street|rd)$|parking|\bramp\b|driveway', n, re.I): continue
        l = np.array(l); t = cKDTree(X[l]); top = np.arange(len(l))
        def find(i):
            while top[i] != i: top[i] = top[top[i]]; i = top[i]
            return i
        for i, j in t.query_pairs(300.): top[find(i)] = find(j)
        g = collections.defaultdict(list); [g[find(i)].append(l[i]) for i in range(len(l))]
        for s in g.values():
            s = np.array(s); ln = D['ln'][s]; tot = ln.sum()
            if tot < 45: continue
            cs = collections.Counter(); [cs.update({hood[i]: w}) for i, w in zip(s, ln)]; small = N.key(n)[0] in 'CM'
            for k, (h, w) in enumerate(cs.most_common()):
                if k and w < (160 if small else 380): break
                m = s[hood[s] == h]; c = X[m].mean(0); q = m[np.argmax(D['ln'][m] - np.hypot(*(X[m] - c).T) * .25)]; out.append((n, *D['at'][q], 100, min(255, int((tot if not k else w) / 25)), h))
    return out
def tags(r):
    n = r.get('names') or {}; p = N.english(n) if re.search('[\u0c80-\u0cff]', n.get('primary') or '') else n.get('primary') or ''; return re.sub(r'\s+', ' ', p).strip(), dict(r.get('source_tags') or [])
def rows(f, cols): return pq.read_table(os.path.join(CITY, f), columns=['names', 'subtype', 'class', 'geometry', *cols]).to_pylist()
PLACE = {'hindu_place_of_worship': 'temple', 'christian_place_of_worship': 'church', 'muslim_place_of_worship': 'mosque', 'hospital': 'hospital', 'elementary_school': 'school', 'high_school': 'school', 'middle_school': 'school', 'college_university': 'school', 'preschool': 'school', 'place_of_learning': 'school', 'education': 'school', 'shopping_mall': 'mall', 'park': 'park', 'lake': 'lake', 'police_station': 'police', 'library': 'public', 'community_center': 'public', 'post_office': 'public', 'government_office': 'public', 'movie_theater': 'mall', 'stadium_arena': 'sport', 'apartment': 'flats', 'condominium': 'flats', 'train_station': 'metro'}
def spots():
    """[(name, other name, lon, lat, kind, size)]"""
    P = []
    def add(n, alt, c, k, size):
        if 2 < len(n) < 60 and re.search('[A-Za-z]', n) and not (JUNK.search(n) and k != 'tech') and not BARE.fullmatch(n): P.append((n, alt if alt and alt.lower() != n.lower() and len(alt) < 40 else '', c.x, c.y, K[k], size))
    for f, more in (('infra.pq', ['source_tags']), ('lu.pq', ['source_tags']), ('water.pq', []), ('bld.pq', []), ('land.pq', ['source_tags'])):
        t = pq.read_table(os.path.join(CITY, f), columns=['names', 'subtype', 'class', 'geometry', *more]); t = t.filter(np.array([bool(n and n.get('primary')) for n in t['names'].to_pylist()]))
        for r in t.to_pylist():
            n, g = tags(r); s, c = r['subtype'] or '', r['class'] or ''; g = {**g, 'name': n}; geo = shapely.from_wkb(r['geometry'])
            if f == 'infra.pq':
                if c == 'subway_station': g['name'] = n = n if 'metro' in n.lower() else n + ' Metro Station'; k = 'metro'
                elif c in ('bus_stop', 'bus_station', 'platform', 'stop_position'): k = 'stop' if not g.get('railway') and not g.get('subway') else ''
                elif c in ('railway_station', 'railway_halt'): k = 'metro' if 'metro' in n.lower() else 'public'; n = n if re.search('station', n, re.I) else n + ' railway station'
                elif c in ('traffic_signals', 'motorway_junction') or 'junction' in n.lower(): k = 'junction'
                else: k = ''
            elif f == 'water.pq': k = 'lake' if re.search(r'lake|kere|pond|kalyani|tank|reservoir', n, re.I) and 'olygon' in geo.geom_type else ''
            elif f == 'land.pq': k = ''
            else:
                if f == 'bld.pq': g['building'] = c or {'religious': 'yes', 'education': 'school'}.get(s, 'yes')
                elif s == 'residential': g['landuse'] = 'residential'
                elif s == 'developed': g['landuse'] = c
                elif s == 'education': g['amenity'] = c if c != 'education' else 'school'
                elif s == 'medical': g['amenity'] = 'hospital'
                elif s == 'park': g['leisure'] = 'park'
                elif s == 'recreation': g['leisure'] = c if c != 'recreation_ground' else 'pitch'
                elif s == 'religious': g['building'] = 'temple' if not re.search('church|masjid|mosque|dargah', n, re.I) else 'yes'
                k = Q.kind(g)
            if k: c_ = geo if geo.geom_type == 'Point' else geo.centroid if geo.contains(geo.centroid) else geo.representative_point(); add(n, (g.get('short_name') or g.get('alt_name') or '').split(';')[0], c_, k, geo.area * N.MX * N.MZ)
    S = []; t = pq.read_table(os.path.join(CITY, 'places.pq'), columns=['names', 'basic_category', 'taxonomy', 'confidence', 'operating_status', 'geometry']).to_pylist()
    for r in t:
        n = (r['names'] or {}).get('primary') or ''; bc = r['basic_category'] or ''; c = r['confidence'] or 0; k = PLACE.get(bc)
        if (r['operating_status'] or 'open') != 'open' or not re.search('[A-Za-z]', n): continue
        if k and c > .6:
            if k == 'school' and not re.search(r'school|college|university|vidya|institut|academy|montessori|kinder|preschool|pre school', n, re.I) or k == 'metro' and not re.search('metro', n, re.I): continue
            if re.search(r'apartments?\b|residency|layout\b', n, re.I) and k != 'flats': k = 'flats'
            add(n, '', shapely.from_wkb(r['geometry']), k, 0.); continue
        cat = ' '.join([bc, *((r['taxonomy'] or {}).get('hierarchy') or [])])
        if c < .6 or B.BAD.search(n) or B.NOSHOP.search(bc) or not (n := B.tidy(n)): continue
        q = next((q for q, p in B.CATS if re.search(p, cat)), 11 if re.search(r'shop|retail|store|service|electronics|furniture|hardware|repair|gym|fitness|sport|travel|pet', cat) else 0)
        if q: g = shapely.from_wkb(r['geometry']); S.append((n, g.x, g.y, q))
    for t, x, y, a in Q.mapfile():
        if (k := Q.kind(t)): add(re.sub(r'\s+', ' ', t['name']).strip(), '', shapely.Point(x, y), k, a)
    M9, n9, m9 = B.merged([(*flat(s[1:3]), s[3], s[0], '', 1.) for s in S], [(*flat((x, y)), k, n, '', 1.) for x, y, k, n, _ in B.stalls()]); S = [(p[3], *(np.array(p[:2]) / KM + C0), p[2]) for p in M9]; print('shops where the map file has them', n9, 'only there', m9)
    P.sort(key=lambda p: -p[5]); out, seen = [], collections.defaultdict(list)
    for p in P:       # the biggest of one name near by stands for all of them; of a school told of twice (the map, the list of places) one is enough
        k = re.sub(r'[^a-z0-9]', '', p[0].lower()); x = flat(p[2:4])
        if any(np.abs(q - x).sum() < 400 for q in seen[k]): continue
        seen[k].append(x); out.append(p)
    return out, [s for s in S if not any(np.abs(q - flat(s[1:3])).sum() < 300 for q in seen.get(re.sub(r'[^a-z0-9]', '', s[0].lower()), ()))]
def pins():
    t = pq.read_table(os.path.join(CITY, 'places.pq'), columns=['addresses', 'geometry']); X = shapely.get_coordinates(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))); by = collections.defaultdict(list)
    for x, a in zip(X, t['addresses'].to_pylist()):
        p = re.sub(r'\D', '', (a or [{}])[0].get('postcode') or '')
        if re.fullmatch(r'56\d{4}', p): by[p].append(x)
    return [(p, *np.median(l, 0), 102, min(255, len(l) // 8)) for p, l in by.items() if len(l) >= 12]
def write():
    hn, f = ground(); R = streets(f); L, O = H.city(); A9 = collections.defaultdict(list); [A9[n].append((flat((x, y)), a)) for x, y, n, a in Q.alts()]
    def other(n, x, y): l = [(np.hypot(*(q - flat((x, y)))), a) for q, a in A9.get(n, ())]; l = min(l, default=(9e9, '')); return l[1] if l[0] < 1200 else ''
    E = [(n, other(n, x, y), x, y, k, z, h) for n, x, y, k, z, h in R]; print('streets with other names', sum(bool(e[1]) for e in E)); E += [(n, '', x, y, 103, min(255, c), None) for n, x, y, c in pickle.load(open(N.OUT, 'rb')).get('hint', [])]; P, S = spots(); n0 = len(E); done = {}
    for n, x, y in L:       # a name may have several points: the first of those within 1.5 km
        if all(np.hypot(*(flat(q) - flat((x, y)))) > 1500 for q in done.setdefault(n, [])): done[n].append((x, y)); E.append((n, '', x, y, 101, 60, None))
    for n, g in O:
        if n not in done: c = g.representative_point(); done[n] = [(c.x, c.y)]; E.append((n, '', c.x, c.y, 101, 60, None))
    E += [(p, '', x, y, k, z, None) for p, x, y, k, z in pins()]; E += [(n, alt, x, y, k, min(255, round(z ** .5 / 8)), None) for n, alt, x, y, k, z in P]
    a, xz, h = f([(e[2], e[3]) for e in E]); keep = [i for i in range(len(E)) if a[i] < 255]; keep.sort(key=lambda i: (E[i][4], E[i][0], a[i])); nm = sorted({E[i][0] for i in keep}); ni = {n: k for k, n in enumerate(nm)}; hood = [E[i][6] if E[i][6] is not None else h[i] for i in keep]
    n = pack(os.path.join(OUT, 'all.bin'), dict(areas=[v['id'] for v in AREAS], names=nm, hoods=hn, alts={k: E[i][1] for k, i in enumerate(keep) if E[i][1]}), dict(name=np.array([ni[E[i][0]] for i in keep], np.uint32), hood=np.array(hood, np.uint16), area=a[keep].astype(np.uint8), x=np.round(xz[keep, 0]).astype(np.int16), z=np.round(xz[keep, 1]).astype(np.int16), kind=np.array([E[i][4] for i in keep], np.uint8), size=np.array([E[i][5] for i in keep], np.uint8)))
    c = collections.Counter(E[i][4] for i in keep); print(len(keep), 'entries', n // 1024, 'KB:', {**{Q.KINDS[k]: v for k, v in c.items() if k < 100}, 'streets': c[100], 'neighbourhoods': c[101], 'PIN codes': c[102], 'by addresses': c[103]})
    a, xz, h = f([s[1:3] for s in S]); D = os.path.join(OUT, 'shops'); os.makedirs(D, exist_ok=True); by = collections.defaultdict(list)
    for i, s in enumerate(S):
        w = re.sub(r'^(the|new|sri|shri|shree) ', '', re.sub(r'[^a-z0-9 ]', '', s[0].lower()).strip())
        if a[i] < 255 and w: by[w[0] if w[0].isalpha() else '0'].append(i)
    tot = 0
    for c, l in by.items(): l.sort(key=lambda i: S[i][0]); u = sorted({S[i][0] for i in l}); ui = {n: k for k, n in enumerate(u)}; tot += pack(os.path.join(D, c + '.bin'), dict(names=u), dict(name=np.array([ui[S[i][0]] for i in l], np.uint16), hood=h[l].astype(np.uint16), area=a[l].astype(np.uint8), x=np.round(xz[l, 0]).astype(np.int16), z=np.round(xz[l, 1]).astype(np.int16), trade=np.array([S[i][3] for i in l], np.uint8)))
    print(sum(map(len, by.values())), 'shops in', len(by), 'files,', tot // 1024, 'KB')
if __name__ == '__main__': write()
