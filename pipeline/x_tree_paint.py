"""Paints the leaves of public/trees anew for Bangalore. Models and bark stay; autumn planes become rain trees and hongay (small deep green leaves), bare plums become tabebuia and gulmohar
(masses of flowers, the tree's own tint makes them pink or red), yellow ginkgos become copperpods (green with yellow flowers), the litter dries. Reads the pictures as they came from git, so it can run again."""
import os, subprocess, io, colorsys, numpy as np
from PIL import Image, ImageFilter
from common import pack, unpack, ROOT
D = os.path.join(ROOT, 'public', 'trees'); S = 512; C = 7
def src(f): return subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:public/trees/' + f], capture_output=True, check=True).stdout
def hsv(a): return np.asarray(Image.fromarray(a).convert('HSV')).astype(float)
def rgb(h, s, v): return np.asarray(Image.fromarray(np.stack([h % 256, np.clip(s, 0, 255), np.clip(v, 0, 255)], -1).astype(np.uint8), 'HSV').convert('RGB')).copy()
def noise(rng, n, cells): return np.asarray(Image.fromarray((rng.random((cells, cells)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)).astype(float) / 255
def main():
    rng = np.random.default_rng(5); col, mask, nor = (np.asarray(Image.open(io.BytesIO(src(f + '.webp'))).convert('RGB')).copy() for f in ('color', 'mask', 'normal'))
    cell = lambda a, l: a[l // C * S:l // C * S + S, l % C * S:l % C * S + S]; open('/tmp/trees0.bin', 'wb').write(src('trees.bin')); meta, arr = unpack('/tmp/trees0.bin'); cut = meta['cut']; h = S // 2
    q = lambda a, k: a[(k >> 1) * h:(k >> 1) * h + h, (k & 1) * h:(k & 1) * h + h]
    ever, gink = [cell(a, 13).copy() for a in (col, mask, nor)], [cell(a, 15).copy() for a in (col, mask, nor)]
    # planes: fine leaves of the evergreen, mirrored, in a fresher green
    for k, frm in enumerate((3, 2, 3, 2)):
        flip = k in (0, 1)
        for a, s in zip((col, mask, nor), ever):
            v = q(s, frm)[:, ::-1] if flip else q(s, frm); v = v.copy()
            if a is nor and flip: v[..., 0] = 255 - v[..., 0]
            q(cell(a, 12), k)[:] = v
        cut[12 * 4 + k] = cut[13 * 4 + frm]
    c = cell(col, 12); t = hsv(c); leaf = (t[..., 0] > 45) & (t[..., 0] < 130); n = noise(rng, S, 24); c[leaf] = rgb(t[..., 0] * 0 + 55 + n * 12, t[..., 1] * .92, t[..., 2] * (1.12 + .3 * n) + 6)[leaf]
    # flowers: the ginkgo's round leaves in pink, a few green ones between
    for a, s in zip((col, mask, nor), gink): cell(a, 14)[:] = s
    for k in range(4): cut[14 * 4 + k] = cut[15 * 4 + k]
    t = hsv(gink[0]); leaf = (t[..., 1] > 110) & (t[..., 2] > 80); n = noise(rng, S, 40); m = noise(rng, S, 70); green = n < .27
    c = cell(col, 14); c[leaf] = np.where(green[..., None], rgb(t[..., 0] * 0 + 70, 0 * n + 150, t[..., 2] * .5), rgb(238 + m * 10, 95 + 60 * m, t[..., 2] * 1.12 + 8))[leaf]
    c = cell(col, 15); yell = n > .57; c[leaf] = np.where(yell[..., None], rgb(37 + m * 5, 0 * n + 190, t[..., 2] * 1.12), rgb(56 + m * 10, 0 * n + 150, t[..., 2] * .68))[leaf]
    # the clear parts carry the colour of the leaves too (mips)
    for l in (14, 15): c = cell(col, l); k = cell(mask, l)[..., 0] < 90; mean = c[~k].mean(0); c[k] = mean
    # coconut palms: the grey ringed trunk of the other palms
    for a in (col, mask, nor): cell(a, 5)[:] = cell(a, 4)
    # litter: dry, not golden
    c = cell(col, 25); t = hsv(c); c[:] = rgb(t[..., 0] * .3 + 14, t[..., 1] * .62, t[..., 2] * .72)
    big = [Image.fromarray(a) for a in (col, mask, nor)]
    for im, f, qy in zip(big, ('color', 'mask', 'normal'), (86, 90, 88)): im.save(f'{D}/{f}.webp', quality=qy, method=6); im.resize((im.width // 2, im.height // 2), Image.BOX).save(f'{D}/{f}.s.webp', quality=qy, method=6)
    print(pack(os.path.join(D, 'trees.bin'), meta, arr), 'bytes')
if __name__ == '__main__': main()
