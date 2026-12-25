"""The owner's own cut of OpenStreetMap (a .gpkg, tags as hstore), next to Overture: what is new in it, once for the whole city -> raw/city/extra.pkl. The stages use it if it is there and do without it if not.
   python3 -I pipeline/extra.py <file.gpkg>        (2 minutes, one process)
What is in the pickle (places in degrees, tags cleaned): ways {number: tags} for roads Overture has too; roads [(points, tags)] it lacks; calm [(lon, lat, kind)]; trees [(lon, lat, tags)]; rows [points]; pois [(lon, lat, tags)] named things;
areas [(wkb, tags)] grounds it lacks; marks [(wkb, tags)] outlines of worship, schools, hotels ...; bld {number: tags} buildings; houses [(wkb, tags)] it lacks; kn {english name, small letters: Kannada name of the map}; alts [(lon, lat, name, other names)] of streets.
Tag values are data: every one is checked against what it may be, nothing in them is followed."""
import collections, os, pickle, re, struct, sys
import numpy as np, shapely, pyarrow.parquet as pq
CITY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'city'); OUT = os.path.join(CITY, 'extra.pkl'); _X = None
WAYS = {'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service', 'footway', 'path', 'track', 'steps', 'cycleway', 'pedestrian', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}
KM = np.array([108500., 110650.])
def load():
    """The pickle, or {} where there is none (then every stage does as before)."""
    global _X
    if _X is None: _X = pickle.load(open(OUT, 'rb')) if os.path.exists(OUT) and not os.environ.get('BLR_NOEXTRA') else {}
    return _X
flat = lambda n: re.sub(r'[^a-z0-9]', '', re.sub(r'\b(the|pvt|ltd|private|limited|bangalore|bengaluru|branch|restaurant|hotel|store|stores|shop)\b', '', n.lower()))
def alike(a, b):
    """Two ways of writing the name of one shop."""
    from difflib import SequenceMatcher as M
    p, q = flat(a) or a.lower(), flat(b) or b.lower(); s, l = sorted((p, q), key=len); return p == q or len(s) > 4 and l.startswith(s) or len(s) > 3 and M(None, p, q).ratio() > .82
# ---------------------------------------------------------------- reading
PAIR = re.compile(r'"((?:[^"\\]|\\.)*)"=>"((?:[^"\\]|\\.)*)"'); un = lambda s: re.sub(r'\\(.)', r'\1', s); parse = lambda s: {un(a): un(b) for a, b in PAIR.findall(s or '')}
def wkb(g): return g[8 + [0, 32, 48, 48, 64][g[3] >> 1 & 7]:]
def spot(g): return struct.unpack_from('<dd', wkb(g), 5)
line_ = lambda s: re.sub(r'\s+', ' ', re.sub(r'[\x00-\x1f\x7f<>{}\\]', ' ', s)).strip()[:80]
KAN = re.compile(r"[\u0c80-\u0cff][\u0c80-\u0cff\u200c\u200d\s0-9.,'()&/-]*"); LEN = re.compile(r"(\d+(?:\.\d+)?)\s*(m|ft|feet|'|)\.?", re.I); COLOUR = re.compile(r'#(?:[0-9a-fA-F]{3}){1,2}|white|cream|beige|yellow|orange|red|brown|pink|blue|green|grey|gray|black|maroon|purple')
def metres(v, lo, hi):
    m = LEN.fullmatch((v or '').strip())
    if not m: return None
    x = float(m[1]) * (.3048 if m[2].lower() in ('ft', 'feet', "'") else 1); return round(x, 2) if lo <= x <= hi else None
WORD = re.compile(r'[a-z][a-z_:;]{1,40}'); ALT = ('alt_name', 'short_name', 'official_name', 'old_name', 'loc_name')
def clean(d, name, more=()):
    """Only what the stages ask for, each checked."""
    o = {}; n = line_(name or ''); e = line_(d.get('name:en', '')); n = e if e and re.search('[\u0c80-\u0cff]', n) else n
    if n: o['name'] = n
    k = line_(d.get('name:kn', '')) or (line_(name) if name and KAN.fullmatch(line_(name)) else '')
    if k and KAN.fullmatch(k): o['name:kn'] = k
    for a in ('amenity', 'shop', 'office', 'tourism', 'leisure', 'landuse', 'natural', 'building', 'religion', 'denomination', 'healthcare', 'craft', 'surface', 'smoothness', 'access', 'sport', 'service', 'footway', 'crossing', 'leaf_type', 'roof:shape', 'junction', *more):
        v = str(d.get(a) or '').strip().lower()
        if v and WORD.fullmatch(v) and v != 'no': o[a] = v.split(';')[0]
    for a, lo, hi in (('height', 1, 320), ('width', 1, 60)):
        v = metres(d.get(a), lo, hi)
        if v: o[a] = str(v)
    for a, r in (('building:levels', r'[1-9]\d?'), ('lanes', r'[1-8]'), ('layer', r'-?[1-5]'), ('building:colour', COLOUR.pattern), ('roof:colour', COLOUR.pattern), ('bridge', 'yes|viaduct'), ('tunnel', 'yes|building_passage|culvert'), ('oneway', r'yes|-1'), ('lit', 'yes|no'), ('covered', 'yes')):
        v = str(d.get(a) or '').strip()
        if re.fullmatch(r, v): o[a] = v
    return o
def main(path):
    import sqlite3
    c = sqlite3.connect(f'file:{path}?mode=ro', uri=True); X = {}; say = lambda *a: print(*a, flush=True)
    # --- roads: what Overture has goes by the number of the way
    t = pq.read_table(os.path.join(CITY, 'seg.pq'), columns=['sources', 'names', 'subtype', 'class', 'geometry']); G = shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)); has = collections.defaultdict(list)
    for i, (s, st) in enumerate(zip(t['sources'].to_pylist(), t['subtype'].to_pylist())):
        for q in s or ():
            m = re.match(r'w(\d+)', q.get('record_id') or '')
            if m and st == 'road': has[m[1]].append(i)
    named = np.array([bool(n and n.get('primary')) for n in t['names'].to_pylist()]); road = np.flatnonzero(np.array(t['subtype'].to_pylist()) == 'road'); flatg = lambda g: shapely.transform(g, lambda p: p * KM); tree = shapely.STRtree(flatg(G[road])); del t
    ways, roads, alts, kn = {}, [], [], collections.defaultdict(collections.Counter); n = collections.Counter()
    for i, name, h, other, g in c.execute('select osm_id, name, highway, other_tags, geom from lines where highway is not null'):
        d = parse(other); o = clean(d, name)
        if o.get('name') and o.get('name:kn') and re.search('[A-Za-z]', o['name']): kn[o['name'].lower()][o['name:kn']] += 1
        a = [line_(v) for k in ALT for v in d.get(k, '').split(';')]; a = [v for v in dict.fromkeys(a) if 1 < len(v) < 50 and v.lower() != (o.get('name') or '').lower() and re.search('[A-Za-z0-9\u0c80-\u0cff]', v)]; l = shapely.from_wkb(wkb(g))
        if a and o.get('name'): m = l.interpolate(.5, normalized=True); alts.append((m.x, m.y, o['name'], a)); n['streets with other names'] += 1
        if i in has:
            if o.get('name') and not any(named[k] for k in has[i]): n['names only here'] += 1; o['new name'] = '1'
            ways[i] = {k: v for k, v in o.items() if k in ('name', 'name:kn', 'surface', 'smoothness', 'lanes', 'width', 'lit', 'new name')}; continue
        if h not in WAYS or any(d.get(k) for k in ('construction', 'proposed', 'indoor')) or d.get('area') == 'yes' or 'corridor' in h: n['left out: ' + h] += 1; continue
        # the numbers of ways change when a mapper cuts or joins them: only what no road of Overture runs along is new
        p = shapely.get_coordinates(l); q = p * KM; mid = (q[1:] + q[:-1]) / 2; a_, b_ = tree.query(shapely.points(mid), 'dwithin', 2.5); old = np.zeros(len(mid), bool); old[a_] = True; k = 0
        while k < len(mid):
            if old[k]: k += 1; continue
            j = k
            while j < len(mid) and not old[j]: j += 1
            if np.hypot(*np.diff(q[k:j + 1], axis=0).T).sum() > 9: roads.append((p[k:j + 1], {**o, 'highway': h})); n['new way: ' + h] += 1; n['new, with a name'] += 'name' in o
            k = j
    X.update(ways=ways, roads=roads, alts=alts); say('roads', dict(n)); say('tags', collections.Counter(k for o in ways.values() for k in o).most_common()); say('metres of new road', round(sum(np.hypot(*np.diff(p * KM, axis=0).T).sum() for p, _ in roads))); del G, tree
    # --- points
    calm, trees, pois = [], [], []
    for name, h, other, g in c.execute('select name, highway, other_tags, geom from points'):
        d = parse(other); v = d.get('traffic_calming')
        if v in ('bump', 'hump', 'table', 'speed_table', 'mini_bumps', 'rumble_strip'): calm.append((*spot(g), v))
        if d.get('natural') == 'tree': trees.append((*spot(g), {k: x for k, x in (('height', metres(d.get('height'), 1.5, 45)), ('sort', ' '.join(line_(d.get(k, '')) for k in ('species', 'genus', 'taxon', 'species:en')).strip().lower()), ('leaf_type', d.get('leaf_type', '')), ('denotation', d.get('denotation', ''))) if x})); continue
        o = clean(d, name)
        if o.get('name') and o.get('name:kn') and re.search('[A-Za-z]', o['name']): kn[o['name'].lower()][o['name:kn']] += 1
        if any(k in o for k in ('amenity', 'shop', 'office', 'tourism', 'leisure', 'healthcare', 'craft')) and ('name' in o or o.get('amenity') in ('place_of_worship', 'fuel', 'marketplace')): pois.append((*spot(g), o))
    rows = [shapely.get_coordinates(shapely.from_wkb(wkb(g))) for g, in c.execute("select geom from lines where other_tags like '%\"natural\"=>\"tree_row\"%'")]; X.update(calm=calm, trees=trees, rows=rows)
    say('calming', collections.Counter(k for *_, k in calm), 'trees', len(trees), 'rows', len(rows), 'named points', len(pois))
    # --- grounds and buildings
    t = pq.read_table(os.path.join(CITY, 'bld.pq'), columns=['sources', 'names', 'height', 'num_floors', 'facade_color', 'bbox', 'geometry']); B = t['bbox'].combine_chunks(); bb = np.stack([B.field(k).to_numpy(zero_copy_only=False) for k in ('xmin', 'ymin', 'xmax', 'ymax')], 1); own = {}
    for i, s in enumerate(t['sources'].to_pylist()):
        for q in s or ():
            m = re.match(r'([wr]\d+)', q.get('record_id') or '')
            if m: own[m[1]] = i
    bt = shapely.STRtree(shapely.box(*bb.T)); known = {k: t[k].combine_chunks() for k in ('names', 'height', 'num_floors', 'facade_color')}; geo = t['geometry']; L = []
    for f in ('lu', 'land', 'infra', 'water'):
        q = shapely.from_wkb(pq.read_table(os.path.join(CITY, f + '.pq'), columns=['geometry'])['geometry'].to_numpy(zero_copy_only=False)); L.append(q[shapely.get_dimensions(q) == 2])
    L = shapely.make_valid(np.concatenate(L)); lt = shapely.STRtree(L); bld, houses, areas, marks = {}, [], [], []; n = collections.Counter(); MARK = {'place_of_worship', 'school', 'college', 'university', 'kindergarten', 'hospital', 'police', 'cinema', 'theatre', 'marketplace', 'fuel', 'bus_station', 'townhall', 'library', 'courthouse', 'post_office', 'fire_station', 'community_centre'}
    for w, r, name, other, g, *v in c.execute('select osm_way_id, osm_id, name, other_tags, geom, amenity, building, shop, office, tourism, leisure, landuse, "natural" from multipolygons'):
        d = {**parse(other), **{k: x for k, x in zip(('amenity', 'building', 'shop', 'office', 'tourism', 'leisure', 'landuse', 'natural'), v) if x}}; o = clean(d, name)
        if o.get('name') and o.get('name:kn') and re.search('[A-Za-z]', o['name']): kn[o['name'].lower()][o['name:kn']] += 1
        b = o.get('building'); key = 'w' + w if w else 'r' + (r or ''); a = shapely.from_wkb(wkb(g)); a = a if a.is_valid else shapely.make_valid(a)
        if a.is_empty: continue
        p = a.representative_point()
        if o.get('amenity') in MARK or o.get('tourism') in ('hotel', 'hostel', 'guest_house', 'museum') or o.get('shop') == 'mall' or b in ('hotel', 'temple', 'church', 'mosque', 'shrine', 'chapel', 'cathedral', 'hospital', 'school', 'college', 'university', 'cinema') or b and 'office' in o and 'name' in o: marks.append((shapely.to_wkb(a), o))
        elif 'name' in o and any(k in o for k in ('shop', 'amenity', 'office', 'healthcare')): pois.append((p.x, p.y, o))
        if b:
            if b in ('construction', 'proposed', 'ruins', 'collapsed'): continue
            if key in own:
                i = own[key]; q = {}; has_ = known['names'][i].as_py(); lv, hh, fc = (known[k][i].as_py() for k in ('num_floors', 'height', 'facade_color'))
                if 'name' in o and not (has_ or {}).get('primary'): q['name'] = o['name']; n['names of buildings'] += 1; q.update({'name:kn': o['name:kn']} if 'name:kn' in o else {})
                if 'building:levels' in o and not lv: q['building:levels'] = o['building:levels']; n['storeys'] += 1
                if 'height' in o and not hh: q['height'] = o['height']; n['heights'] += 1
                if 'building:colour' in o and not fc: q['building:colour'] = o['building:colour']; n['colours'] += 1
                if q: bld[key] = q
                continue
            A = a.area
            if A * KM[0] * KM[1] < 14: continue
            hit = bt.query(a, 'intersects'); over = shapely.area(shapely.intersection(a, shapely.make_valid(shapely.from_wkb([geo[int(i)].as_py() for i in hit])))).sum() if len(hit) else 0
            if over < .15 * A: houses.append((shapely.to_wkb(a), {k: x for k, x in o.items() if k in ('name', 'name:kn', 'building', 'building:levels', 'height', 'building:colour', 'layer')})); n['houses'] += 1
            continue
        if not (o.get('amenity') in MARK - {'place_of_worship'} | {'place_of_worship', 'grave_yard', 'parking', 'clinic'} or o.get('leisure') in ('park', 'garden', 'pitch', 'playground', 'stadium') or o.get('landuse') in ('cemetery', 'construction', 'religious', 'recreation_ground') or o.get('natural') == 'water'): continue
        hit = lt.query(a, 'intersects'); s = shapely.area(shapely.intersection(a, L[hit])); same = (s / np.maximum(shapely.area(L[hit]) + a.area - s, 1e-15)).max() if len(hit) else 0
        if same < .5: areas.append((shapely.to_wkb(a), {k: x for k, x in o.items() if k in ('name', 'name:kn', 'amenity', 'leisure', 'landuse', 'natural', 'religion', 'sport', 'surface')})); n['ground: ' + (o.get('amenity') or o.get('leisure') or o.get('landuse') or 'water')] += 1
    X.update(pois=pois, bld=bld, houses=houses, areas=areas, marks=marks, kn={k: v.most_common(1)[0][0] for k, v in kn.items()}); say('areas', dict(n)); say('marks', collections.Counter(o.get('amenity') or o.get('tourism') or o.get('building') or 'office' for _, o in marks).most_common(20)); say('points and areas with a name', len(pois), collections.Counter(next(k for k in ('shop', 'amenity', 'office', 'tourism', 'leisure', 'healthcare', 'craft') if k in o) for *_, o in pois)); say('Kannada names of the map', len(X['kn']))
    with open(OUT + '.part', 'wb') as f: pickle.dump(X, f, protocol=5)
    os.replace(OUT + '.part', OUT); say(OUT, os.path.getsize(OUT) >> 20, 'MB')
if __name__ == '__main__': main(sys.argv[1])
