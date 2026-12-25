"""What the search on the map knows besides streets: named places of the map and shops -> public/journey/search.bin. No house numbers.   python3 pipeline/x_search.py"""
import collections, re
import numpy as np, shapely
from common import *
from s1_read import osm
import s2_streets as S, s4_buildings as B
KINDS = ['', 'park', 'lake', 'school', 'temple', 'church', 'mosque', 'hospital', 'tech', 'flats', 'building', 'stop', 'metro', 'sport', 'police', 'junction', 'public', 'mall']
def kind(t):
    n = t['name'].lower(); b, lu, le, am, hw = (t.get(k, '') for k in ('building', 'landuse', 'leisure', 'amenity', 'highway'))
    if t.get('natural') == 'water': return 'lake' if re.search(r'lake|kere|pond|kalyani|reservoir', n) else ''
    if 'metro station' in n: return 'metro'
    if hw == 'bus_stop': return 'stop'
    if hw == 'traffic_signals' or 'junction' in n: return 'junction'
    if hw or t.get('railway') or t.get('waterway') or t.get('barrier') or t.get('power') or t.get('man_made') or lu == 'military': return ''
    if le == 'park' or le == 'garden': return 'park'
    if le in ('pitch', 'stadium', 'sports_centre', 'swimming_pool', 'playground', 'track', 'golf_course', 'fitness_centre'): return 'sport'
    if 'hospital' in n or am in ('hospital', 'clinic'): return 'hospital'
    if re.search(r'masjid|mosque|dargah', n) or b == 'mosque': return 'mosque'
    if re.search(r'church|cathedral|chapel', n) or b == 'church': return 'church'
    if re.search(r'temple|devasthana|mandir|gudi\b', n) or b == 'temple': return 'temple'
    if 'police' in n: return 'police'
    if am in ('school', 'college', 'university', 'kindergarten') or b in ('school', 'college', 'university', 'kindergarten') or re.search(r'school|college|university|vidya', n): return 'school'
    if re.search(r'tech ?park|ecospace|ecoworld|business park|\bsez\b|tech village', n): return 'tech'
    if re.search(r'\bmall\b|market$|complex$', n) or b == 'supermarket' or lu == 'retail': return 'mall'
    if b in ('post_office', 'government', 'public', 'civic') or am in ('post_office', 'library', 'fire_station', 'townhall', 'community_centre'): return 'public'
    if b == 'apartments' or lu == 'residential': return 'flats'
    if b or lu == 'commercial': return 'building'
    return ''
def mapfile():
    """Places of the owner's map file (extra.py) that the search should know: [(tags, lon, lat, m2)]; with the tag that kind() goes by."""
    from s4_buildings import holy; X = __import__('extra').load(); KM = 108500. * 110650.; out = []
    for t, x, z, a in [(t, c.x, c.y, g.area * KM) for b, t in X.get('marks', ()) for g in (shapely.from_wkb(b),) for c in (g.representative_point(),)] + [(t, x, z, 0.) for x, z, t in X.get('pois', ())]:
        am = t.get('amenity')
        if not t.get('name') or not (am in ('place_of_worship', 'school', 'college', 'university', 'kindergarten', 'hospital', 'police', 'cinema', 'marketplace', 'library', 'fire_station', 'post_office', 'townhall', 'community_centre', 'bus_station') or t.get('shop') == 'mall' or t.get('building') in ('temple', 'church', 'mosque')): continue
        t = dict(t); t.pop('landuse', 0); t.pop('leisure', 0)
        if am in ('place_of_worship', None) and 'shop' not in t: h = holy(t); t['building'] = {'mosque': 'mosque', 'church': 'church'}.get(h, 'temple' if h else 'yes')
        elif am in ('cinema', 'marketplace') or 'shop' in t: t['building'] = 'supermarket'
        elif am == 'police': t['name'] += '' if 'police' in t['name'].lower() else ' Police Station'
        elif am == 'bus_station': t['highway'] = 'bus_stop'
        out.append((t, x, z, a))
    return out
def alts():
    """Other names of streets (alt_name, short_name, official_name, old_name), only to be found by: [(lon, lat, name as shown, 'other / other')]."""
    import names; return [(x, y, names.tidy(names.latin(n)) if re.search('[\u0c80-\u0cff]', n) else names.tidy(n), ' / '.join(a)[:120]) for x, y, n, a in __import__('extra').load().get('alts', ())]
def write():
    nodes, _, areas = osm(); P = []; road = shapely.STRtree([shapely.LineString(e['p']) for e in S.graph()[1]])
    def add(t, x, z, size):
        n = re.sub(r'\s+', ' ', t.get('name', '')).strip(); k = kind(t) if 2 < len(n) < 60 and re.search(r'[A-Za-z]', n) else ''
        if not k or re.search(r"substation|sewage|crematorium|parking|\(u/c\)|residence$|\bhouse$|\bhome$|nilaya|nivas|\bpg\b|\d{6}", n, re.I) and k not in ('tech',) or re.fullmatch(r'(block|tower|phase|sector|gate|wing)?[\s\-A-Z0-9]{1,5}', n, re.I): return
        alt = (t.get('short_name') or t.get('alt_name') or '').split(';')[0]; P.append((n + ('|' + alt if alt and alt.lower() != n.lower() and len(alt) < 40 else ''), KINDS.index(k), float(x), float(z), size))
    for lon, lat, t in nodes:
        if 'name' in t: add(t, *project(lon, lat), 0.)
    for t, lon, lat, a in mapfile(): add(t, *map(float, project(lon, lat)), a)
    for _, g, t in areas:
        if 'name' in t: c = g.centroid if g.contains(g.centroid) else g.representative_point(); add(t, c.x, c.y, g.area)
    near = np.zeros(len(P), bool); near[road.query(shapely.points([p[2:4] for p in P]), 'dwithin', 350.)[0]] = True; P = [p for p, q in zip(P, near) if q and I0 * T < p[2] < I1 * T and J0 * T < p[3] < J1 * T]; P.sort(key=lambda p: -p[4]); out, seen = [], collections.defaultdict(list)
    for p in P:       # the biggest of one name nearby stands for all
        k = p[0].split('|')[0].lower()
        if any(abs(q[2] - p[2]) + abs(q[3] - p[3]) < 350 for q in seen[k]): continue
        seen[k].append(p); out.append(p)
    out.sort(); names = {(p[0].split('|')[0].lower(), round(p[2] / 200), round(p[3] / 200)) for p in out}; L = stage('places', B.places); H = []
    for x, z, k, n, cat, c in L:
        if I0 * T < x < I1 * T and J0 * T < z < J1 * T and c > .55 and (n.lower(), round(x / 200), round(z / 200)) not in names: H.append((n, x, z, k))
    H.sort(); i16 = lambda v: np.round(v).astype(np.int16); print(len(out), 'spots', collections.Counter(KINDS[p[1]] for p in out).most_common()); print(len(H), 'shops')
    A9 = {}
    for lon, lat, n, a in alts():
        x, z = map(float, project(lon, lat))
        if I0 * T < x < I1 * T and J0 * T < z < J1 * T: A9.setdefault((n, a, int(x // 700), int(z // 700)), [n, a, round(x), round(z)])
    print('streets with other names', len(A9)); k = pack(apath('journey', 'search.bin'), dict(streets=list(A9.values()), spots=[p[0] for p in out], shops=[h[0] for h in H]), dict(kind=np.array([p[1] for p in out], np.uint8), size=np.array([min(255, round(p[4] ** .5 / 8)) for p in out], np.uint8), sx=i16([p[2] for p in out]), sz=i16([p[3] for p in out]), hx=i16([h[1] for h in H]), hz=i16([h[2] for h in H]), trade=np.array([h[3] for h in H], np.uint8))); print(k // 1024, 'KB')
if __name__ == '__main__': write()
