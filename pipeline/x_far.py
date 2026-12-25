"""The distance: pictures of the ground near and far, hills, waves, clumps of trees and the houses outside the tiles -> public/far.
python3 pipeline/x_far.py [heights map bay shore waves things]   (no words: all; `things` wants public/world, and is to be made again whenever that is).
Land all round: no sea anywhere. Land cover: ESA WorldCover 2021 (10 m); heights: GEM-15; streets and houses beyond the tiles: Overture Maps; trees: Meta/WRI canopy heights."""
import sys, re, time, io, glob
import numpy as np, shapely, pyarrow.parquet as pq
from PIL import Image, ImageDraw
from scipy import ndimage
from common import *
import s1_read as R
Image.MAX_IMAGE_PIXELS = None
FAR = os.path.join(RAWA, 'far'); PUB = os.path.join(OUTA, 'far'); ALL = os.path.join(ROOT, 'public', 'far'); OV = os.environ.get('BLR_OV', '/home/user/ov'); os.makedirs(PUB, exist_ok=True); os.makedirs(FAR, exist_ok=True)
LAYERS = [(8192., 16.), (16384., 32.), (65536., 128.)]; HN = 1024        # three nested squares around the origin: half size and spacing of the heights
X0, X1, Z0, Z1 = I0 * T, I1 * T, J0 * T, J1 * T
rgb = lambda h: np.array([h >> 16 & 255, h >> 8 & 255, h & 255], np.float32) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
L = lambda h: lin(rgb(h))
def cached(name, make):
    p = os.path.join(FAR, name + '.npz')
    if os.path.exists(p): return dict(np.load(p))
    t = time.time(); v = make(); np.savez(p, **v); print(f'[{name}] {time.time()-t:.0f}s', flush=True); return v
def noise(n, cell, seed, octaves=3):
    """n x n picture of soft noise, features about `cell` pixels wide, mean 0, spread about 1."""
    g = np.random.default_rng(seed); o = np.zeros((n, n), np.float32); a = 1.
    for k in range(octaves):
        c = max(cell / 2 ** k, 1.); m = int(n / c) + 4; w = g.standard_normal((m, m)).astype(np.float32); z = ndimage.zoom(w, (n / c + 1) / m * (m / (n / c + 1)) * c, order=1) if c > 1 else w; o += a * z[:n, :n]; a *= .55
    return o / o.std()
def grid(half, s): ax = -half + np.arange(int(2 * half / s)) * s; return np.meshgrid(ax, ax)          # node 0 lies ON the edge
# ---------------------------------------------------------------- terrain
def heights():
    def make():
        out = {}
        for k, (half, s) in enumerate(LAYERS):
            gx, gz = grid(half, s); h = R.ground_at(gx, gz, 3. + 2 * k)
            # the terrain file ends 17 to 27 km out: from there on the plateau rolls on by itself
            lon, lat = unproject(gx, gz); M = json.load(open(os.path.join(R.DEM, 'meta.json')))['bounds']; e = np.minimum.reduce([(lon - M['west']) * 108.5, (M['east'] - lon) * 108.5, (lat - M['south']) * 110.6, (M['north'] - lat) * 110.6]); f = np.clip((e - .3) / 4, 0, 1); f = f * f * (3 - 2 * f); roll = 70 + 26 * noise(HN, 90, 4, 4) + 16 * noise(HN, 26, 7, 3); h = h * f + roll * (1 - f); out[f'h{k}'] = h.astype(np.float32)
        H = R.dem(); gx, gz = grid(*LAYERS[0]); inside = (gx >= X0) & (gx <= X1) & (gz >= Z0) & (gz <= Z1); f = np.clip(np.minimum.reduce([gx - X0, X1 - gx, gz - Z0, Z1 - gz]) / 200, 0, 1)
        out['h0'] = np.where(inside, R.H_at(H, gx, gz) * f + out['h0'] * (1 - f), out['h0']).astype(np.float32)
        for k in (0, 1):      # each square ends exactly on the next one's surface
            half, s = LAYERS[k]; H2, s2 = LAYERS[k + 1]; gx, gz = grid(half, s); b = ndimage.map_coordinates(out[f'h{k+1}'], [(gz + H2) / s2, (gx + H2) / s2], order=1); e = np.minimum.reduce([gx + half, half - s - gx, gz + half, half - s - gz]) / s; f = np.clip(e / 10, 0, 1); out[f'h{k}'] = (out[f'h{k}'] * f + b * (1 - f)).astype(np.float32)
        return out
    return cached('heights', make)
def at_height(x, z):
    h = heights(); near = (abs(x) < 8100) & (abs(z) < 8100); return np.where(near, ndimage.map_coordinates(h['h0'], [(z + 8192) / 16, (x + 8192) / 16], order=1, mode='nearest'), ndimage.map_coordinates(h['h1'], [(z + 16384) / 32, (x + 16384) / 32], order=1, mode='nearest'))
def write_heights():
    h = heights(); A = {}; q = (5, 4, 2)
    for k in range(3):
        v = np.round(h[f'h{k}'] * q[k]).astype(np.int32)
        if k: m = slice(HN // 4 + 14, 3 * HN // 4 - 14) if k == 1 else slice(3 * HN // 8 + 14, 5 * HN // 8 - 14); v[m, m] = 0                       # nobody sees what the finer square covers
        A[f'h{k}'] = np.diff(v, axis=1, prepend=0).astype(np.int16).ravel(); A[f'd{k}'] = np.diff(np.full((HN, HN), -40, np.int16), axis=1, prepend=0).astype(np.int8).ravel()      # metres to the shore: land everywhere
        print(' ', k, h[f'h{k}'].min().round(), h[f'h{k}'].max().round())
    print('hills.bin', pack(os.path.join(PUB, 'hills.bin'), dict(layers=LAYERS, n=HN, q=q, dq=[8, 16, 32]), A) / 1e6)
def webp(name, a, quality=72, small=0, **o):
    im = Image.fromarray(a); p = os.path.join(ALL if name == 'waves' else PUB, name + '.webp'); im.save(p, method=6, **(o or dict(quality=quality))); print(name, a.shape, os.path.getsize(p) / 1e6, 'MB')
    if small: im.resize((im.width // small, im.height // small), Image.LANCZOS if not o else Image.BOX).save(os.path.join(PUB, name + '.s.webp'), method=6, **(o or dict(quality=66)))
# ---------------------------------------------------------------- land cover
def cover(x, z, fold=False):
    """Class at each place: 10 trees 20 shrub 30 grass 40 crop 50 built 60 bare 80 water 90 wetland; 0 = beyond the map."""
    a = np.asarray(Image.open(os.path.join(R.DEM, 'lulc.png'))); M = json.load(open(os.path.join(R.DEM, 'meta.json'))); r = 6378137.; lon, lat = unproject(x, z); mx, my = r * np.radians(lon), r * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)); x0, y0, x1, y1 = M['merc']; h, w = a.shape
    c = np.floor((mx - x0) / (x1 - x0) * w).astype(int); q = np.floor((y1 - my) / (y1 - y0) * h).astype(int); ok = (c >= 0) & (c < w) & (q >= 0) & (q < h)
    if fold: c, q = np.where(c < 0, -c - 1, np.where(c >= w, 2 * w - 1 - c, c)), np.where(q < 0, -q - 1, np.where(q >= h, 2 * h - 1 - q, q)); ok = (c >= 0) & (c < w) & (q >= 0) & (q < h)
    return np.where(ok, a[q.clip(0, h - 1), c.clip(0, w - 1)], 0).astype(np.uint8)
def covers():
    def make():
        o = {}
        for k, (half, n) in enumerate(((8192, 2048), (16384, 2048), (65536, 4096))): e = -half + (np.arange(n) + .5) * 2 * half / n; o[f'c{k}'] = cover(*np.meshgrid(e, e), k == 1)      # past the southern edge of the map the 16 m picture folds back
        # beyond the map: fields, scrub, villages, tanks
        c = o['c2']; v, u = noise(4096, 60, 3, 4), noise(4096, 9, 6, 2); c[(c == 0)] = np.where(v + u * .5 > 1.5, 50, np.where(v < -1.1, 10, np.where(u > .7, 20, np.where(u < -2.4, 80, 40))))[c == 0]; return o
    return cached('covers', make)
# ---------------------------------------------------------------- pictures of the ground
# linear; straight from the ground feature, so that the ground keeps its colour where the tiles begin
STUFF = [np.array([float(v) for v in m.split(',')], np.float32) for m in re.findall(r"^  \[[\d.]+, [^\[\]]*\[([^\]]*)\]\],", open(os.path.join(ROOT, 'src/features/ground/shader.ts')).read(), re.M)]; assert len(STUFF) >= 19
ROADC, WALKC, GRASSC, DRYC, PATHC, SANDC, SERVC, PAVED, SHRUBC, EARTH = [STUFF[k] for k in (0, 1, 5, 6, 10, 9, 13, 17, 8, 7)]; WOODC, LAKEC, GREENLAKE = L(0x3f4f28), L(0x3d4b45), L(0x56663a)
TREE, SHRUB, CROP, BARE, MARSH, BUILT, DUST = [L(h) for h in (0x43542b, 0x6d6f45, 0x83804f, 0xa88462, 0x5d6b3a, 0x9b958a, 0xa58d70)]
half2 = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, *a.shape[2:]).mean((1, 3), dtype=np.float32)
class Paint:
    """Polygons and lines into a square picture of the inner city, s metres a pixel."""
    def __init__(o, s): o.s, o.n = s, int(16384 / s)
    def pt(o, r): return ((np.asarray(r.coords)[:, :2] + 8192) / o.s - .5).ravel().tolist()
    def mask(o, geoms):
        im = Image.new('L', (o.n, o.n)); d = ImageDraw.Draw(im); g = [p for a in geoms for p in getattr(a, 'geoms', [a]) if p.geom_type == 'Polygon' and p.area > 1]
        for p in sorted(g, key=lambda p: -p.area):
            if len(p.exterior.coords) > 3: d.polygon(o.pt(p.exterior), fill=1); [d.polygon(o.pt(h), fill=0) for h in p.interiors]
        return np.asarray(im).astype(bool)
    def lines(o, ls):
        im = Image.new('L', (o.n, o.n)); d = ImageDraw.Draw(im)
        for l, w in ls: d.line(o.pt(l), fill=1, width=max(1, round(w / o.s)))
        return np.asarray(im).astype(bool)
    def dots(o, xz, r, v):
        """Round soft spots: how much of each pixel they cover."""
        a = np.zeros((o.n, o.n), np.float32); u = (xz + 8192) / o.s - .5; k = int(np.ceil(r.max() / o.s)) + 1; i0 = np.round(u).astype(int)
        for dy in range(-k, k + 1):
            for dx in range(-k, k + 1): i = i0 + (dx, dy); d = np.hypot(*(i - u).T) * o.s; ok = (i >= 0).all(1) & (i < o.n).all(1); np.maximum.at(a, (i[ok, 1], i[ok, 0]), np.clip((r[ok] - d[ok]) / o.s + .5, 0, 1) * v)
        return a
def flat(g):
    """Overture geometry -> metres of this world."""
    return shapely.transform(g, lambda c: np.stack(project(c[:, 0], c[:, 1]), 1))
def outer(name, half, cols=()):
    """Rows of an Overture file whose middle lies in the square of `half`, but not in the tiles."""
    t = pq.read_table(os.path.join(OV, name), columns=['bbox', *cols]); b = t['bbox'].combine_chunks(); f = lambda k: b.field(k).to_numpy(zero_copy_only=False).astype(float); x, z = project((f('xmin') + f('xmax')) / 2, (f('ymin') + f('ymax')) / 2); w, d = (f('xmax') - f('xmin')) * -KX, (f('ymax') - f('ymin')) * KZ; ok = np.flatnonzero((abs(x) < half) & (abs(z) < half) & ~((x > X0) & (x < X1) & (z > Z0) & (z < Z1))); return ok, x[ok], z[ok], w[ok], d[ok], t
def ring(name, half, cols, keep):
    ok, x, z, w, d, _ = outer(name, half); k = keep(x, z, w, d); ok = ok[k]; t = pq.read_table(os.path.join(OV, name), columns=['geometry', *cols]).take(ok); return t, flat(shapely.from_wkb(np.array(t['geometry'].to_pylist(), dtype=object)))
WIDE = dict(motorway=24, trunk=22, primary=15, secondary=11, tertiary=8, residential=5.5, unclassified=5.5, living_street=5, service=4, unknown=4.5, track=3)
def write_map():
    C = R.stage('covers', None); P = Paint(2.); P4 = Paint(4.); n = 4096; h = heights()['h0']; wc = np.repeat(np.repeat(covers()['c0'], 2, 0), 2, 1); v = lambda a, k: a * (1 + k)[..., None]; n1, n2, n3 = noise(n, 24, 1, 4), noise(n, 5, 2, 2), noise(n, 90, 3, 4); full = lambda c: np.broadcast_to(c, (n, n, 3))
    # what the land cover says, for all that is no parcel: red earth shows wherever nothing grows
    t = lambda k: ndimage.gaussian_filter((wc == k).astype(np.float32), 1.5)[..., None]; w = {k: t(k) for k in (10, 20, 30, 40, 50, 60, 90)}; tot = sum(w.values()) + 1e-3; g = np.clip(n2 * .3 + n1 * .3 + .3, 0, 1)[..., None]; e = np.clip(n1 * .4 + n3 * .3 + .4, 0, 1)[..., None]
    a4 = (v(full(TREE), n2 * .16) * w[10] + (SHRUB * (1 - e * .5) + DUST * e * .5) * w[20] + (GRASSC * .45 + DRYC * .3 + DUST * .25) * w[30] + CROP * w[40] + (v(full(BUILT * .8), n2 * .22) * (1 - g * .55) + (TREE * .5 + DUST * .5) * g * .55) * w[50] + (BARE * .7 + DUST * .3) * w[60] + MARSH * w[90]) / tot; a4 = v(a4, n2 * .07 + n1 * .07); a4 = np.where(tot < .3, full(MARSH), a4)
    lake = ndimage.binary_opening(wc == 80, iterations=2); a4[lake] = LAKEC
    # inside the tiles: the pavement at the roads, then the yards
    ax = -8192 + (np.arange(n) + .5) * 4; m = np.outer((ax > Z0) & (ax < Z1), (ax > X0) & (ax < X1)); par = P4.mask(C['yard']); near = ndimage.binary_dilation(P4.mask([C['road']]), iterations=2) & m; yard = v(full(PAVED * .8 + DUST * .2), n2 * .09 + n1 * .08); gr = np.clip(n2 * .4 + n1 * .3 - .1, 0, .6)[..., None]; yard = yard * (1 - gr) + v(full(GRASSC * .5 + EARTH * .5), n3 * .1) * gr
    a4 = np.where((par & m)[..., None], yard, a4); a4 = np.where((near & ~par)[..., None], v(full(WALKC * .8 + DUST * .2), n1 * .06), a4)
    # streets and houses beyond
    tb, geo = ring('seg.pq', 8400, ['class', 'subtype'], lambda x, z, w, d: np.ones(len(x), bool)); cl = tb['class'].to_pylist(); st = tb['subtype'].to_pylist(); rd = [(q, WIDE[c] * .92) for q, c, s in zip(geo, cl, st) if s == 'road' and c in WIDE and q.geom_type == 'LineString']; mr = P4.lines(rd) & ~m; edge = ndimage.binary_dilation(mr) & ~mr & ~m; a4[edge] = a4[edge] * .5 + WALKC * .3; a4[mr] = ROADC * 1.08; print('  streets beyond', len(rd))
    a = np.repeat(np.repeat(a4.astype(np.float32), 2, 0), 2, 1); del a4; r2 = lambda q: np.repeat(np.repeat(q, 2, 0), 2, 1)
    for k, col in (('grass', v(full(GRASSC * .62 + DRYC * .2 + EARTH * .18), n2 * .1 + n1 * .1)), ('wood', v(full(WOODC), n2 * .16 + n1 * .1)), ('plaza', PAVED), ('service', SERVC), ('sand', SANDC), ('pitch', v(full(DUST * .75 + GRASSC * .25), n1 * .08)), ('walk', WALKC), ('path', PATHC), ('water', LAKEC), ('road', ROADC)):
        q = P.mask([C[k]] if k == 'road' else C[k]); a[q] = r2(col)[q] if np.ndim(col) == 3 else col; print('  ', k, q.mean().round(4), flush=True)
    a = half2(a); (TX, TR) = standing_outer(8192); q = P4.dots(TX, TR, .8)[..., None]; a = a * (1 - q) + v(full(L(0x3f4e29)), n2 * .15) * q
    # roofs as seen from above, for the houses that are not worth a box of their own
    tb, geo = ring('bld.pq', 8300, [], lambda x, z, w, d: w * d > 30); im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); rn = np.random.default_rng(1).integers(90, 256, len(geo))
    for p, c in zip(geo, rn.tolist()):
        if p.geom_type == 'Polygon': d.polygon(P4.pt(p.exterior), fill=c)
    im = np.asarray(im).astype(np.float32) / 255; q = (im > 0) & ~m; a[q] = (L(0xaaa59b) * (im[q] ** 1.5 * .8 + .35)[:, None]); print('  roofs beyond', len(geo))
    im = Image.new('F', (n, n)); d = ImageDraw.Draw(im)
    for b in R.stage('buildings', None):
        if b['g'].geom_type == 'Polygon' and not b['gone']: d.polygon(P4.pt(b['g'].exterior), fill=float(b['h']))
    bh = np.asarray(im) + 7 * ndimage.uniform_filter(q.astype(np.float32), 9) * 2; a *= np.clip(1.1 / (1 + .028 * ndimage.gaussian_filter(bh, 3) + .012 * ndimage.gaussian_filter(bh, 9)), .4, 1)[..., None]      # the ground between houses lies in shade
    webp('city', np.round(srgb(np.clip(a, 0, 1)) * 255).astype(np.uint8), 70, 2)
def write_bay():
    """Two squares of 2048 pixels: 16 m and 64 m a pixel, one above the other."""
    out = []; c = covers(); h = heights()
    for k in (1, 2):
        half, s = LAYERS[k]; q = c[f'c{k}']; n = 2048; f = lambda cl: ndimage.gaussian_filter((np.isin(q, cl)).astype(np.float32), .8) if k == 1 else half2(np.isin(q, cl).astype(np.float32)); w = {k2: f([k2])[..., None] for k2 in (10, 20, 30, 40, 50, 60, 90, 80)}; tot = sum(w.values()) + 1e-3; n1, n2, n3 = noise(n, 14, 5 + k, 4), noise(n, 3, 8 + k, 2), noise(n, 60, 11 + k, 3); v = lambda a, k: a * (1 + k)[..., None]; e = np.clip(n1 * .35 + n3 * .3 + .4, 0, 1)[..., None]
        town = v(np.broadcast_to(BUILT * .82, (n, n, 3)), n2 * .2 + n1 * .06); tr = np.clip(.26 + n1 * .13 + n2 * .1, 0, .6)[..., None]; town = town * (1 - tr) + (TREE * .75 + DUST * .25) * tr
        a = (TREE * w[10] + (SHRUB * (1 - e * .45) + DUST * e * .45) * w[20] + (GRASSC * .4 + DRYC * .35 + DUST * .25) * w[30] + v(np.broadcast_to(CROP * .92, (n, n, 3)), n2 * .14) * w[40] + town * w[50] + BARE * .85 * w[60] + MARSH * w[90] + (LAKEC * .7 + GREENLAKE * .3) * w[80]) / tot; out.append(v(a, n2 * .06 + n1 * .06))
    webp('bay', np.round(srgb(np.clip(np.concatenate(out), 0, 1)) * 255).astype(np.uint8), 70, 2)
def write_shore():
    """a: 255 land, 127 lake, which shines. r would be the distance to a sea: there is none."""
    P = Paint(4.); C = R.stage('covers', None); lake = ndimage.binary_opening(np.repeat(np.repeat(covers()['c0'] == 80, 2, 0), 2, 1), iterations=2) | P.mask(C['water']); l = half2(lake.astype(np.float32)); a = np.zeros((2048, 2048, 4), np.uint8); a[..., 2] = 255; a[..., 3] = 255 - np.round(l * 4) * 32; webp('shore', a, small=2, lossless=True, exact=True)
def write_waves():
    """One tileable square of wind ripples. r, g: slope, .5 = flat, 4 standard deviations a side; b: height."""
    n = 256; g = np.random.default_rng(3); f = np.fft.fftfreq(n, 1 / n); kx, ky = np.meshgrid(f, f); k = np.hypot(kx, ky); k[0, 0] = 1; c = kx / k
    S = np.exp(-(3.2 / k) ** 2) / k ** 4 * (.12 + .88 * c ** 2) * np.exp(-(k / 90) ** 2); S[0, 0] = 0; F = (g.standard_normal((n, n)) + 1j * g.standard_normal((n, n))) * np.sqrt(S)
    h, sx, sy = (np.fft.ifft2(q).real for q in (F, F * 1j * kx, F * 1j * ky)); d = np.sqrt((sx ** 2 + sy ** 2).mean() / 2); e = lambda a, m: np.clip(np.round(127.5 + a / m * 127.5), 0, 255); webp('waves', np.stack([e(sx, 4 * d), e(sy, 4 * d), e(h, 3.5 * h.std())], -1).astype(np.uint8), lossless=True)
# ---------------------------------------------------------------- trees and houses beyond the tiles
def standing_outer(half):
    """Trees outside the tiles, from the canopy heights: places and radius of the crown."""
    t = np.load(os.path.join(OV, 'trees.npy')); s = 111195.08; lon = 77.5946 + t[:, 0] / (s * np.cos(np.radians(12.9716))); lat = 12.9716 - t[:, 1] / s; x, z = project(lon, lat); ok = (abs(x) < half) & (abs(z) < half) & ~((x > X0) & (x < X1) & (z > Z0) & (z < Z1)); global OUTH; OUTH = t[ok, 2]; return np.stack([x[ok], z[ok]], 1), np.clip(1.2 + t[ok, 2] * .24, 1.6, 6.5).astype(np.float32)
def towns():
    """Houses outside the tiles: all of some size near by, the larger ones further out."""
    def make():
        g = np.random.default_rng(5); away = lambda x, z: np.hypot(np.maximum(np.maximum(X0 - x, x - X1), 0), np.maximum(np.maximum(Z0 - z, z - Z1), 0))
        tb, geo = ring('bld.pq', 16300, ['height', 'num_floors'], lambda x, z, w, d: (lambda a, r: (w * d > 45) & (g.random(len(x)) < np.clip(1.25 - r / 2200, 0, 1) + (a > 260) * .75 * np.clip(1.6 - r / 8000, 0, 1) + (a > 800) * 1.))(w * d, away(x, z)))
        ok = shapely.get_type_id(geo) == 3; geo = geo[ok]; a = shapely.area(geo); r = shapely.minimum_rotated_rectangle(geo); c = shapely.get_coordinates(r); k = shapely.get_num_coordinates(r); s = np.r_[0, np.cumsum(k)[:-1]]; good = (k == 5) & (a > 24); s, a = s[good], a[good]; p = np.stack([c[s + q] for q in range(4)], 1); e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 1]; w, d = np.hypot(*e1.T), np.hypot(*e2.T); f = np.sqrt(np.minimum(1, a / np.maximum(w * d, 1))); mid = p.mean(1)
        # height above the ground, from the two surfaces of the terrain model; it blurs small houses, so those get two to four floors
        M = json.load(open(os.path.join(R.DEM, 'meta.json'))); W, H = M['w'], M['h']; raw = np.fromfile(os.path.join(R.DEM, 'values.bin'), '<u2', 2 * W * H).reshape(2, H, W).astype(np.float32) / 10; up = ndimage.maximum_filter(raw[1] - raw[0], 2); lon, lat = unproject(*mid.T); rr = 6378137.; mx = rr * np.radians(lon); my = rr * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)); q = ndimage.map_coordinates(up, [(M['merc'][3] - my) / M['res'] - .5, (mx - M['merc'][0]) / M['res'] - .5], order=1, mode='nearest')
        n = len(a); own = 3.2 * np.round(g.choice([1, 2, 3, 4, 5], n, p=[.16, .34, .3, .15, .05])) + .9; have = np.array([v or 0 for v in tb['height'].to_pylist()], np.float32)[ok][good]; h = np.where(have > 3, have, np.where(a > 260, np.clip(q, 6, 110), np.clip(np.maximum(own, q * .8), 3.6, 19))); h = np.where((a > 2500) & (q < 12), np.clip(q, 7, 12), h)
        kind = np.where(h > 34, 5, np.where((a > 1200) & (h < 13), 7, np.where((a > 240) | (h > 15), 3, 1))); print('  houses beyond', n, 'taller than 30 m', (h > 30).sum()); return dict(t=np.stack([*mid.T, w * f, d * f, h, np.arctan2(e1[:, 1], e1[:, 0]), kind, np.zeros(n)], 1).astype(np.float32))
    return cached('towns', make)['t']
def tones(ids, n):
    """Wall and roof colour of each far box out of a small palette, and its share of glass (0..15), from pipeline/x_far_tones.mjs, which asks the features `houses` and `blocks`. Without its file every box picks its colours itself (src/features/far/looks.ts)."""
    p = os.path.join(FAR, 'tones.bin'); none = np.full(n, 255, np.uint8)
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(os.path.join(OUT, 'far.bin')) - 60: print('  no tones'); return none, none.copy(), np.full(n, 2, np.uint8), [], []
    from scipy.cluster.vq import kmeans2
    a = np.fromfile(p, np.uint8).reshape(-1, 8); a = np.concatenate([a, np.zeros((max(0, max(ids) + 1 - len(a)), 8), np.uint8)])[ids]; out = []
    for c, bit, k in ((0, 1, 250), (4, 2, 60)):
        v = a[:, c:c + 3].astype(np.float32); ok = (a[:, 7] & bit) > 0; u = np.unique((v[ok] // 6).astype(np.int32), axis=0, return_counts=True); start = u[0][np.argsort(-u[1])[:k]] * 6. + 3; pal, i = kmeans2(v[ok], start, 12, minit='matrix', missing='warn'); idx = np.full(len(a), 255, np.uint8); idx[ok] = i; print('  palette', len(pal), 'without colour', (~ok).sum()); out += [idx, np.round(pal).astype(int).clip(0, 255).tolist()]
    return out[0], out[2], np.round(a[:, 3] / 255 * 15).astype(np.uint8), out[1], out[3]
def lent(far, wall, roof, glass):
    """Boxes without a colour of their own because a building stands over the same ground: a part that sticks out takes the looks of the building it stands in; one that is hidden in it gets wall 254, which boxes.ts leaves out. Else the two shine through each other."""
    from scipy.spatial import cKDTree
    x, z, w, d, top, yaw = far['x'] / 4, far['z'] / 4, far['w'] / 10, far['d'] / 10, (far['y'] + far['h'].astype(np.float64)) / 10, far['yaw'] / 255 * np.pi; ok = np.flatnonzero(wall < 254); tree = cKDTree(np.c_[x[ok], z[ok]]); hid = same = 0
    for i in np.flatnonzero(wall == 255):
        l = ok[tree.query_ball_point((x[i], z[i]), 60)]; c, s, dx, dz = np.cos(yaw[l]), np.sin(yaw[l]), x[i] - x[l], z[i] - z[l]; l = l[(abs(dx * c + dz * s) < w[l] / 2 + .5) & (abs(dz * c - dx * s) < d[l] / 2 + .5)]
        if not len(l): continue
        j = l[np.argmax(top[l])]
        if top[i] <= top[j] + .6 and w[i] * d[i] <= w[j] * d[j] * 1.1: wall[i] = 254; hid += 1
        else: wall[i], roof[i], glass[i] = wall[j], roof[j], glass[j]; same += 1
    print('  without colour: left out', hid, 'dressed like the building they stand in', same)
def standing():
    """The trees of the tiles: place, kind, trunk (inches), height and radius of the crown (0 = not measured)."""
    l = [np.zeros((0, 6))]
    for i, j in json.load(open(os.path.join(OUT, 'index.json')))['tiles']:
        _, a = unpack(f'{OUT}/tiles/{i}_{j}.bin'); n = len(a.get('t_kind', ()))
        if n: z = np.zeros(n); l.append(np.c_[a['t_pos'].reshape(-1, 2) / 50 + (i * T, j * T), a['t_kind'], a['t_size'], a.get('t_high', z) / 10, a.get('t_wide', z) / 10])
    l = np.concatenate(l); return l[:, :2], l[:, 2].astype(int), l[:, 3], l[:, 4].astype(np.float32), l[:, 5].astype(np.float32)
def write_things():
    ix = json.load(open(os.path.join(OUT, 'index.json'))); assert abs(ix['origin'][0] - LON0) < 1e-6, 'public/world is another city'
    B = R.stage('buildings', None); at = {}; _, far = unpack(os.path.join(OUT, 'far.bin')); nf = len(far['x'])
    for k, b in enumerate(B):
        if not b['gone']: c = b['g'].centroid; at.setdefault((int(np.floor(c.x / T)), int(np.floor(c.y / T))), []).append(k)
    ids = [k for t in sorted(at) for k in at[t] if B[k]['kind'] not in (9, 10) and B[k]['g'].area >= 30]
    if len(ids) != nf: print('  far.bin has', nf, 'boxes, the stage', len(ids), ': no tones'); wall, roof, glass, wp, rp = np.full(nf, 255, np.uint8), np.full(nf, 255, np.uint8), np.full(nf, 2, np.uint8), [], []
    else: wall, roof, glass, wp, rp = tones(ids, nf)
    if wp: lent(far, wall, roof, glass)
    # crowns: one for all the trees of a square of 256 / 24 m; nobody counts them from a kilometre away
    TP, TK, TS, TH, TW = standing(); ox, orad = standing_outer(12500); far_out = np.hypot(np.maximum(abs(ox[:, 0]) - X1, 0), np.maximum(abs(ox[:, 1]) - Z1, 0)); g = np.random.default_rng(9); k = g.random(len(ox)) < np.clip(1.15 - far_out / 5200, .12, 1); ox, orad, oh = ox[k], orad[k], OUTH[k]
    p = np.r_[TP, ox]; kind = np.r_[TK, g.integers(0, 12, len(ox))]; hi = np.r_[np.where(TH > 0, TH, 4 + np.minimum(TS * .35, 12)), oh]; r = np.r_[np.where(TW > 0, np.clip(TW * 1.1, 1.2, 9), np.clip(.8 + .19 * TS, 1.4, 6.5)), orad]
    q = np.floor(p / (T / 24)).astype(np.int64); key = (q[:, 0] + 5000) * 100000 + q[:, 1] + 5000; o = np.lexsort((hi, key)); key, p, kind, hi, r = key[o], p[o], kind[o], hi[o], r[o]; _, first, n = np.unique(key, return_index=True, return_counts=True); last = first + n - 1; area = np.add.reduceat(r ** 2, first); f = [np.add.reduceat(p[:, 0] * r ** 2, first) / area, np.add.reduceat(p[:, 1] * r ** 2, first) / area, np.clip(np.sqrt(area) * .95, r[last], 7.2), np.clip(hi[last], 3, 40), np.minimum(kind[last], 11)]; print('  trees', len(TP), '+', len(ox), '-> crowns', len(f[0]))
    y = at_height(f[0], f[1]); o = np.lexsort((f[0], np.floor(f[1] / 40), np.floor(f[0] / 2048), np.floor(f[1] / 2048))); f = [v[o] for v in f]; y = y[o]; t = towns(); ty = at_height(t[:, 0], t[:, 1]) - .3; o = np.lexsort((np.floor(t[:, 0] / 512), np.floor(t[:, 1] / 512))); t, ty = t[o], ty[o]; i16 = lambda v, q: np.clip(np.round(np.asarray(v) * q), -32767, 32767).astype(np.int16); dif = lambda v, q: np.diff(i16(v, q).astype(np.int32), prepend=0).astype(np.int16)       # differences pack better
    print('things.bin', pack(os.path.join(PUB, 'things.bin'), dict(walls=wp, roofs=rp), dict(wall=wall, roof=roof, glass=glass, cx=dif(f[0], 1), cz=dif(f[1], 1), cy=dif(y, 2), cr=(np.round(f[2] * 5) * 5).astype(np.uint8), ch=(np.round(f[3] * 1.5) * 4).astype(np.uint8), ck=f[4].astype(np.uint8),
        tx=i16(t[:, 0], 2), tz=i16(t[:, 1], 2), ty=i16(ty, 4), tw=i16(t[:, 2], 10), td=i16(t[:, 3], 10), th=i16(t[:, 4], 10), tyaw=np.round((t[:, 5] % np.pi) / np.pi * 255).astype(np.uint8), tk=t[:, 6].astype(np.uint8), ts=t[:, 7].astype(np.uint8))) / 1e6, 'MB', len(t), 'far houses')
if __name__ == '__main__':
    which = sys.argv[1:] or ['heights', 'map', 'bay', 'shore', 'waves', 'things']
    for w in which: t = time.time(); globals()['write_' + w](); print(w, f'{time.time()-t:.0f}s', flush=True)
