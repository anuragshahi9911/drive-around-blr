"""Neighbourhoods by name -> raw/hoods.json.gz, which s6_pack.py paints into graph.bin (later ones over earlier ones).   python3 pipeline/x_hoods.py
Overture's points give every corner of the box the nearest name; its outlines, where they are good (the sectors of HSR Layout, the blocks of Koramangala), go on top."""
import gzip, re
import numpy as np, shapely, pyarrow.parquet as pq
from common import *
NAME = {'Kormangala East': 'Koramangala', 'Kormangala West': 'Koramangala', 'Bellanduru': 'Bellandur', 'Yamalur': 'Yemalur', 'Yemaluru': 'Yemalur', 'Kaadubeesanahalli': 'Kadubeesanahalli', 'Chikkakanneli': 'Chikkakannalli', 'Doddakannalli': 'Doddakannelli', 'Devarabeesanahalli': 'Devarabisanahalli', 'Kariyammana Agrahara': 'Kariyammana Agrahara', 'Mangamannapalya': 'Mangammanapalya', 'Mangammana Palya': 'Mangammanapalya', 'GarvebhaviPalya': 'Garvebhavi Palya', 'Garvebavi Palya': 'Garvebhavi Palya', 'Chikkanayakanahalli': 'Chikkanayakanahalli', 'Munekolala': 'Munnekolala', 'Munnenkolalu': 'Munnekolala', 'BTM Layout 1st Stage': 'BTM Layout', 'BTM 2nd Stage': 'BTM Layout', 'Agaram': 'Agaram', 'Panathur Dinne': 'Panathur', 'Kaikondrahalli': 'Kaikondrahalli', 'HSR Layout': None, 'Shivanasamudra Ward': None, 'Sri Lakshmi Devi Ward': None, 'Koramangala': None, 'Jai Bheema Nagar': None, 'A Adugodi': 'Adugodi', 'Electronics City Phase 1': 'Electronic City Phase 1', 'Electronics City Phase 2 (West)': 'Electronic City Phase 2', 'Electronics City Phase 2 (East)': 'Electronic City Phase 2', 'Beguru': 'Begur', 'Krishnarajapura': 'KR Puram', 'K.R Pura': 'KR Puram', 'K.R Market': 'KR Market', 'R.T Nagar': 'RT Nagar', 'S.G Palya': 'SG Palya', 'N.S Palya': 'NS Palya', 'J.P PARK': None, 'C V Raman Nagar': 'CV Raman Nagar', 'Rajeshwarinagar': 'Rajarajeshwari Nagar', 'AECS Layout, A block': 'AECS Layout A Block', 'K.G.Halli': 'KG Halli', 'Frazer Town': 'Fraser Town', 'N.R Colony': 'NR Colony', 'Kathriguppe': 'Katriguppe', 'Byyappanahalli': 'Baiyappanahalli', 'Byappanahalli': 'Baiyappanahalli', 'Baiyyappanahalli': 'Baiyappanahalli', 'Hoysala Nagara East': 'Hoysala Nagar'}
DROP = re.compile(r'\bward\b|corporation|square\b|scheme|\bSBI\b|\bIAS\b|municipal|taluk|hobli|^bengaluru|^bangalore|karnataka|^united|^layout$|further extension', re.I); PART = re.compile(r'^(?:(\d+(?:st|nd|rd|th)|\w) (Block|Stage|Phase|Sector)|(Sector|Block|Phase) (\w{1,2}))$', re.I)
flat = lambda n: re.sub('[^a-z0-9]', '', n.lower())
def bones(n):
    """What stays the same however a name is spelled: Bellanduru, Bellandur; Nagarabhavi, Nagarbhavi; Yamalur, Yemalur."""
    n = re.sub(r'\b(village|layout)\b', '', n.lower()) if not re.search(r'layout', n.lower()) or len(n) > 14 else n.lower(); n = re.sub('[^a-z0-9]', '', n); n = n.replace('w', 'v').replace('ph', 'f').replace('th', 't').replace('dh', 'd').replace('sh', 's').replace('kh', 'k').replace('bh', 'b').replace('gh', 'g').replace('z', 's').replace('ck', 'k'); n = ('a' if n[:1] in 'aeiouy' else n[:1]) + re.sub('[aeiouy]', '', n[1:]); return re.sub(r'(.)\1+', r'\1', n)
def city():
    """The neighbourhoods of the whole city, the same for every area: ([(name, lon, lat)], [(name, outline)]). One spelling each (the one the addresses round there use most), wards and private housing estates left out, a block or sector with its layout in front."""
    import pickle; from scipy.spatial import cKDTree; f = os.path.join(RAW, 'city', 'hoods.pkl')
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    get = lambda f: [((r['names'] or {}).get('primary') or '', r['subtype'], shapely.from_wkb(r['geometry'])) for r in pq.read_table(os.path.join(RAW, 'city', f)).to_pylist()]; k = np.array([108500., 110650.])
    P = [(re.sub(r'\s+', ' ', n).strip(), t, g) for n, t, g in get('div.pq') if g.geom_type == 'Point']; A = [(n, t, g) for n, t, g in get('diva.pq') if 'olygon' in g.geom_type and t in ('neighborhood', 'microhood', 'locality', 'macrohood') and n]; big = [(n, g) for n, t, g in A if t in ('macrohood', 'locality') and re.search('Layout|nagar', n) and not DROP.search(n)]
    t = pq.read_table(os.path.join(RAW, 'city', 'places.pq'), columns=['addresses', 'geometry']); X = shapely.get_coordinates(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))) * k; F = [flat((a or [{}])[0].get('freeform') or '') for a in t['addresses'].to_pylist()]; T = cKDTree(X); fam = ['HSR Layout', 'Koramangala', 'Jayanagar', 'Rajajinagar', 'HBR Layout', 'HRBR Layout', 'Nagarbhavi', 'Banashankari', 'Indiranagar', 'Sir MV Layout', 'BEL Layout', 'BTM Layout', 'JP Nagar', 'Anjanapura', 'Kalyan Nagar']
    def full(n, g):
        """`6th Block` -> `Koramangala 6th Block`: by the outline it lies in, else by the addresses there."""
        m = PART.match(n)
        if not m: return n
        c = g if g.geom_type == 'Point' else g.representative_point(); l = sorted((q for q in big if q[1].contains(c)), key=lambda q: -q[1].area); up = l[0][0] if l else ''
        if not up: near = [F[i] for i in T.query_ball_point(np.array([c.x, c.y]) * k, 600)]; v = [(sum(flat(q) in f for f in near), q) for q in fam]; up = max(v)[1] if max(v)[0] > 4 else ''
        return '' if not up else f'{up}, {n}' if n.startswith('Sector') else f'{up} {n}'
    L = []
    for n, t_, g in P:
        n = NAME.get(n, n) or ''; n = re.sub(r'(?<!Games) Village$', '', n) if n != 'Village' else ''; n = full(n, g)
        if not n or DROP.search(n) or re.search('[\u0c80-\u0cff]', n): continue
        q = np.array([g.x, g.y]) * k; s = flat(n.replace(',', '')); L.append([n, *q, sum(s in F[i] for i in T.query_ball_point(q, 1500)), t_])
    # one spelling within 3 km
    Y = np.array([l[1:3] for l in L]); by = {}
    for i, l in enumerate(L): by.setdefault(bones(l[0]), []).append(i)
    for l in by.values():
        for i in l:
            near = [j for j in l if np.hypot(*(Y[i] - Y[j])) < 3000]; L[i].append(max(near, key=lambda j: (L[j][3], -j)))
    for l in L: l[0] = L[l[5]][0]
    # an estate that nobody writes in an address does not count where other names are near
    seen = cKDTree(Y[[i for i, l in enumerate(L) if l[3] >= 6]]); L = [l for l in L if l[3] >= 6 or seen.query(l[1:3])[0] > (900 if l[4] in ('locality', 'macrohood', 'neighborhood') else 1500)]
    can = {bones(l[0]): l[0] for l in L}; O = []
    for n, t_, g in A:
        m = NAME.get(n, n) or ''; m = full(m, g)
        if re.search(r'(Block|Sector \w|Stage|Phase)$', m) and re.match(r'HSR|Koramangala|BTM|Indira|HAL|Jayanagar|Banashankari|Rajaji|HBR|HRBR|Nagarbhavi|Sir MV|Domlur|JP Nagar|AECS|BEML', m) and not DROP.search(m): O.append((can.get(bones(m), m), g))
    O.sort(key=lambda q: -q[1].area); r = [(l[0], l[1] / k[0], l[2] / k[1]) for l in L], O; pickle.dump(r, open(f, 'wb')); return r
def write():
    a, b = unproject(I1 * T + 300, J1 * T + 300), unproject(I0 * T - 300, J0 * T - 300); box = shapely.box(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])); wide = box.buffer(.02); L, O = city(); pts = {}
    for n, x, y in L:
        if wide.contains(shapely.Point(x, y)): pts.setdefault((round(x, 4), round(y, 4)), n)
    k = list(pts); cells = shapely.voronoi_polygons(shapely.MultiPoint(k), extend_to=wide); tree = shapely.STRtree(shapely.points(k)); by = {}
    for c in cells.geoms: by.setdefault(pts[k[tree.query(c, 'intersects')[0]]], []).append(c.intersection(box))
    o = [(n, shapely.union_all(l)) for n, l in sorted(by.items())] + O; out = []
    for n, g in o:
        p = [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty and q.intersects(box)]
        if p: out.append(dict(name=n, the_geom=dict(coordinates=[[[list(map(float, c[:2])) for c in q.exterior.coords]] for q in p])))
    json.dump(out, gzip.open(os.path.join(RAWA, 'hoods.json.gz'), 'wt')); print(len(out), 'neighbourhoods:', ', '.join(h['name'] for h in out))
if __name__ == '__main__': write()
