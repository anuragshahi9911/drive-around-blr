"""The paper under the map: land, blocks, parks, lakes and the lie of the land, 4 m a pixel -> public/journey/paper.webp.   python3 tools/journey/paper.py   (again after pipeline/s3_ground.py)"""
import os, sys
import numpy as np, shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'pipeline'))
from common import *
import s1_read as R
W, D = (I1 - I0) * 64, (J1 - J0) * 64; C = R.stage('covers', None); H = R.dem()[1:D+1, 1:W+1]
def mask(k):
    im = Image.new('L', (W * 2, D * 2)); d = ImageDraw.Draw(im); pt = lambda r: ((np.asarray(r.coords)[:, :2] - (I0 * T, J0 * T)) / 2 - .5).ravel().tolist()
    for g in C[k] if isinstance(C[k], list) else [C[k]]:
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Polygon' and p.area > 4: d.polygon(pt(p.exterior), fill=255); [d.polygon(pt(h), fill=0) for h in p.interiors]
    return np.asarray(im.resize((W, D), Image.BOX)).astype(np.float32) / 255
hexa = lambda s: np.array([int(s[k:k+2], 16) for k in (0, 2, 4)], np.float32)
LAND, BLOCK, PARK, WOOD, PITCH, LAKE, DEEP = map(hexa, ('f0e7d6', 'eadfcb', 'c3cf9f', 'a9bd8b', 'd9cf9f', 'a9c6c9', '86aeb6'))
soft = lambda m, s: nd.gaussian_filter(m, s)[..., None]
def big(m, n): l, k = nd.label(m > .5); s = np.bincount(l.ravel()); s[0] = 0; return np.where((s >= n)[l], m, 0).astype(np.float32)
img = np.broadcast_to(LAND, (D, W, 3)).copy(); img += (BLOCK - LAND) * soft(mask('yard'), 1.2)
for k, c, s, n in (('grass', PARK, .9, 40), ('wood', WOOD, 1.6, 60), ('pitch', PITCH, .8, 30)): m = soft(big(mask(k), n), s); img = img * (1 - m) + c * m
# the land is nearly flat: light from the north-west, and the picture is a mirror of the map (x runs west)
h = nd.gaussian_filter(H, 5); gy, gx = np.gradient(h, 4.0); gx = -gx; z = 9; n = np.sqrt((gx * z) ** 2 + (gy * z) ** 2 + 1); s = (.55 * (gx * z + gy * z + 1.25) + .45 * (gx * z + 1)) / n; s = np.clip(s / (.55 * 1.25 + .45), .2, 1.8)
k = np.where(s < 1, (1 - s) * .6, 0)[..., None]; img = img * (1 - k) + hexa('5d5a63') * k; k = np.where(s > 1, (s - 1) * .5, 0)[..., None]; img = img * (1 - k) + hexa('fffaf0') * k
# lakes: paler along the shore, with the thin lines old charts have
real = big(mask('water'), 24); d = nd.distance_transform_edt(real > .5) * 4; w = LAKE + (DEEP - LAKE) * np.clip(d / 260, 0, 1)[..., None] ** .6
for at, a in ((13, .5), (30, .32), (52, .2)): w += (hexa('f7f3e6') - w) * (a * np.exp(-((d - at) / 4.5) ** 2))[..., None]
k = nd.gaussian_filter(real, .7)[..., None]; img = img * (1 - k) + w * k; rng = np.random.default_rng(3); img += nd.gaussian_filter(rng.normal(0, 1, (D, W)), 1.1)[..., None] * 3.2     # a little tooth, like paper
o = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); p = apath('journey', 'paper.webp'); o.save(p, quality=76, method=6); o.resize((W // 2, D // 2), Image.LANCZOS).save(p.replace('.webp', '.s.webp'), quality=72, method=6); print(o.size, os.path.getsize(p) / 1e3, 'kB')
