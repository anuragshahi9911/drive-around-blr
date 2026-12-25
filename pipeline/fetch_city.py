"""The open map of the whole city, once -> raw/city/<name>.pq; cut_area.py takes each area's part from it. Overture Maps, one release for all areas (RELEASE below).
Licences: ODbL (roads, buildings, land, water, OpenStreetMap contributors), CDLA Permissive 2.0 and Apache 2.0 (places), CC BY 4.0 (land cover, ESA WorldCover): public/credits.json names them.
   python3 pipeline/fetch_city.py [name ...]        (finished files are kept; delete one to fetch it again)"""
import sys, os, io, re, time, requests, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor as Pool
RELEASE = '2026-12-16.0'; B = 'https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'; X0, X1, Y0, Y1 = 77.440, 77.810, 12.800, 13.170
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', 'city'); os.makedirs(OUT, exist_ok=True)
WHAT = {
 'seg': ('transportation', 'segment', 'id,names,class,subclass,subtype,sources,connectors,road_flags,level_rules,access_restrictions,road_surface,width_rules,speed_limits,geometry'),
 'bld': ('buildings', 'building', 'id,names,height,num_floors,min_height,min_floor,level,is_underground,facade_color,roof_shape,roof_color,class,subtype,has_parts,sources,geometry'), 'part': ('buildings', 'building_part', 'names,height,num_floors,min_height,geometry'), 'places': ('places', 'place', 'names,basic_category,taxonomy,confidence,operating_status,addresses,geometry'), 'infra': ('base', 'infrastructure', 'id,names,subtype,class,level,surface,source_tags,height,geometry'), 'land': ('base', 'land', 'names,subtype,class,source_tags,geometry'),
 'lu': ('base', 'land_use', 'names,subtype,class,surface,source_tags,geometry'), 'lc': ('base', 'land_cover', 'subtype,geometry'), 'water': ('base', 'water', 'names,subtype,class,geometry,is_intermittent'), 'div': ('divisions', 'division', 'names,subtype,class,geometry'), 'diva': ('divisions', 'division_area', 'names,subtype,class,geometry')}
class File(io.RawIOBase):
    def __init__(s, k, n): s.k = k; s.n = n; s.p = 0; s.S = requests.Session()
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def size(s): return s.n
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def read(s, n=-1):
        if n is None or n < 0: n = s.n - s.p
        if n <= 0: return b''
        for t in range(5):
            try: r = s.S.get(B + s.k, headers={'Range': f'bytes={s.p}-{min(s.n, s.p + n) - 1}'}, timeout=60); r.raise_for_status(); s.p += len(r.content); return r.content
            except Exception:
                if t == 4: raise
                time.sleep(1 + t)
def fetch(name, cols):
    th, ty, _ = WHAT[name]; keys = []; tok = ''
    while True:
        t = requests.get(B, params=dict([('list-type', '2'), ('prefix', f'release/{RELEASE}/theme={th}/type={ty}/')] + ([('continuation-token', tok)] if tok else [])), timeout=60).text
        keys += [(k, int(n)) for k, n in re.findall(r'<Key>([^<]*)</Key>.*?<Size>(\d+)</Size>', t)]; m = re.search('<NextContinuationToken>([^<]*)', t)
        if not m: break
        tok = m[1]
    def look(k):
        M = pq.ParquetFile(File(*k)).metadata; ix = {M.schema.column(i).path: i for i in range(M.num_columns)}; o = []
        for g in range(M.num_row_groups):
            r = M.row_group(g); s = lambda c: r.column(ix['bbox.' + c]).statistics
            if s('xmin').min <= X1 and s('xmax').max >= X0 and s('ymin').min <= Y1 and s('ymax').max >= Y0: o.append(g)
        return k, o
    hits = [(k, g) for k, o in Pool(24).map(look, keys) for g in o]; print(name, len(keys), 'files', len(hits), 'groups', flush=True)
    def get(a):
        t = pq.ParquetFile(File(*a[0]), pre_buffer=True).read_row_group(a[1], columns=cols + ['bbox']); b = t['bbox'].combine_chunks(); f = lambda k: pc.struct_field(b, k)
        return t.filter(pc.and_(pc.and_(pc.less(f('xmin'), X1), pc.greater(f('xmax'), X0)), pc.and_(pc.less(f('ymin'), Y1), pc.greater(f('ymax'), Y0))))
    t = pa.concat_tables(list(Pool(4).map(get, hits)), promote_options='permissive'); p = os.path.join(OUT, name + '.pq'); pq.write_table(t, p + '.part', row_group_size=50000); os.replace(p + '.part', p); print(name, t.num_rows, os.path.getsize(p) // 10 ** 6, 'MB', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or WHAT:
        if os.path.exists(os.path.join(OUT, n + '.pq')): continue
        fetch(n, WHAT[n][2].split(','))
