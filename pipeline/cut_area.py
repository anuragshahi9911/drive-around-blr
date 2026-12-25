"""The area's part of the open map of the city: raw/city/*.pq (fetch_city.py) -> raw/a/<area>/blr/*.pq.   BLR_AREA=east python3 pipeline/cut_area.py"""
import pyarrow.dataset as ds, pyarrow.parquet as pq, pyarrow.compute as pc
from common import *
CITY = os.path.join(RAW, 'city'); TO = os.path.join(RAWA, 'blr'); os.makedirs(TO, exist_ok=True)
(a, b), (c, d) = unproject(I1 * T, J1 * T), unproject(I0 * T, J0 * T); X0, X1, Y0, Y1 = a - .02, c + .02, b - .016, d + .016      # a rim, so that names and streets go on over the edge
def cut(name, to, more=None, box=(X0, X1, Y0, Y1)):
    f = lambda k: pc.field('bbox', k); q = (f('xmin') < box[1]) & (f('xmax') > box[0]) & (f('ymin') < box[3]) & (f('ymax') > box[2])
    t = ds.dataset(os.path.join(CITY, name + '.pq')).to_table(filter=q if more is None else q & more); pq.write_table(t, os.path.join(TO, to + '.pq')); print(f'{to} {t.num_rows}', end='  ', flush=True)
for n in ('seg', 'bld', 'part', 'places', 'infra', 'land', 'lu', 'lc', 'water', 'div', 'diva'): cut(n, n)
cut('seg', 'rail_wide', pc.field('subtype') == 'rail', (a - .1, c + .1, b - .1, d + .1)); print()
