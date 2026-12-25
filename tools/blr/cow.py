"""The cows of Bengaluru, one standing and one lying by the road, modelled as swellings that run into each other: public/people/cow.bin. `python3 cow.py look` makes a picture."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import numpy as np
from kit import Mesh
from look import draw, sheet
sys.path.append(os.path.join(H, '../../pipeline')); import importlib.util as iu; sp = iu.spec_from_file_location('common', os.path.join(H, '../../pipeline/common.py')); common = iu.module_from_spec(sp); sp.loader.exec_module(common)
both = lambda a, b, ra, rb, sx=1, k=.05, t=0: [((s * a[0], *a[1:]), (s * b[0], *b[1:]), ra, rb, sx, k, t) for s in (1, -1)]
one = lambda a, b, ra, rb, sx=1, k=.08, t=0: [(a, b, ra, rb, sx, k, t)]
def head(y, z, turn=0.):
    P = one((0, y, z), (0, y - .235, z + .30), .118, .084, .95, .05) + one((0, y - .25, z + .315), (0, y - .265, z + .335), .082, .074, 1.05, .09, 1) + both((.085, y + .02, z - .03), (.25, y - .05, z - .07), .035, .045, 1, .03) + both((.07, y - .03, z + .06), (.075, y - .06, z + .1), .05, .045, 1, .03)
    if turn:
        c, s = np.cos(turn), np.sin(turn); r = lambda p: (p[0] * c + (p[2] - z + .15) * s, p[1], z - .15 + (p[2] - z + .15) * c - p[0] * s); P = [(r(a), r(b), *o) for a, b, *o in P]
    return P
STAND = one((0, .88, -.5), (0, .89, .33), .315, .29, .84) + one((0, .77, -.3), (0, .78, .12), .30, .29, .92, .1) + one((0, 1.0, -.66), (0, .98, -.5), .2, .24, .9) + both((.17, 1.1, -.5), (.19, 1.06, -.46), .06, .07, 1, .1) + one((0, 1.08, .34), (0, 1.24, .26), .19, .085, .7, .12) + one((0, .86, .42), (0, .80, .55), .26, .2, .85, .1) + one((0, 1.0, .5), (0, 1.22, .86), .2, .12, .62, .1) + one((0, .66, .5), (0, .98, .86), .10, .07, .3, .07) + head(1.27, .95, .35) \
    + both((.15, .80, .42), (.145, .45, .43), .125, .062, .9, .07) + both((.145, .45, .43), (.145, .1, .41), .058, .042, 1, .03) + both((.145, .06, .425), (.145, .035, .44), .055, .062, 1, .015, 2) + both((.17, .86, -.6), (.18, .55, -.52), .19, .1, .72, .08) + both((.18, .53, -.54), (.165, .43, -.72), .085, .06, .9, .05) + both((.165, .43, -.72), (.165, .1, -.64), .052, .042, 1, .03) + both((.165, .06, -.625), (.165, .035, -.61), .055, .062, 1, .015, 2) + one((0, .58, -.36), (0, .56, -.28), .11, .09, 1.2, .06, 1)
LIE = one((0, .42, -.5), (.02, .42, .33), .31, .29, .95) + one((.02, .30, -.3), (.03, .30, .12), .30, .29, 1.12, .1) + one((0, .5, -.68), (0, .5, -.5), .2, .24, .95) + both((.17, .62, -.5), (.19, .58, -.46), .06, .07, 1, .1) + one((0, .62, .34), (0, .79, .26), .19, .085, .7, .12) + one((0, .40, .42), (0, .34, .56), .26, .2, .9, .1) + one((0, .56, .5), (0, .80, .84), .2, .12, .62, .1) + one((0, .24, .54), (0, .56, .84), .10, .07, .3, .07) + head(.86, .93, -.6) \
    + both((.19, .32, .42), (.24, .15, .66), .125, .075, .9, .07) + both((.24, .14, .66), (.2, .07, .36), .065, .045, 1, .03) + both((.2, .06, .34), (.2, .055, .31), .055, .05, 1, .02, 2) + both((.24, .36, -.56), (.34, .2, -.2), .20, .115, .8, .08) + both((.35, .17, -.2), (.37, .1, -.56), .085, .055, .9, .05) + both((.37, .08, -.56), (.38, .055, -.2), .05, .042, 1, .03) + both((.38, .055, -.18), (.38, .05, -.14), .052, .058, 1, .02, 2)
def field(P, X, tag=False):
    D = None; K = None; N = None
    for a, b, ra, rb, sx, k, t in P:
        a, b = np.array(a), np.array(b); w = np.array([1 / sx, 1, 1]); p = (X - a) * w; d = (b - a) * w; u = np.clip((p @ d) / (d @ d), 0, 1); q = np.linalg.norm(p - u[..., None] * d, axis=-1) - (ra + (rb - ra) * u)
        if D is None: D = q; K = np.zeros(q.shape); N = q; continue
        h = np.maximum(k - abs(D - q), 0) / k; K = np.where(q < N, t, K); N = np.minimum(N, q); D = np.minimum(D, q) - h * h * k / 4
    return (D, K) if tag else D
def net(P, s):
    lo, hi = np.array([-.6, -.02, -1.1]), np.array([.6, 1.45, 1.5]); n = ((hi - lo) / s).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * s for i in range(3)], indexing='ij'), -1); D = field(P, g); I = D < 0
    c = np.zeros(tuple(n - 1), int); S = np.zeros((*(n - 1), 3)); W = np.zeros(tuple(n - 1)); cor = [np.array([i, j, k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; at = lambda V, o: V[o[0]:n[0] - 1 + o[0], o[1]:n[1] - 1 + o[1], o[2]:n[2] - 1 + o[2]]
    for a in cor:
        for ax in range(3):
            if a[ax]: continue
            b = a.copy(); b[ax] = 1; d0, d1 = at(D, a), at(D, b); x = (d0 < 0) != (d1 < 0); t = np.where(x, d0 / np.where(x, d0 - d1, 1), 0); S += np.where(x[..., None], a + t[..., None] * (b - a), 0); W += x
    ok = W > 0; idx = np.full(ok.shape, -1); idx[ok] = np.arange(ok.sum()); base = np.argwhere(ok); v = lo + (base + S[ok] / W[ok][:, None]) * s; F = []
    for ax in range(3):
        j, l = (ax + 1) % 3, (ax + 2) % 3; e = np.eye(3, dtype=int); m = np.argwhere(np.diff(I.astype(int), axis=ax) != 0); m = m[(m[:, j] > 0) & (m[:, l] > 0) & (m[:, j] < n[j] - 1) & (m[:, l] < n[l] - 1)]; q = [idx[tuple((m - o).T)] for o in (e[j] + e[l], e[l], 0 * e[j], e[j])]; out = I[tuple(m.T)]
        for A, B, C in ((0, 1, 2), (0, 2, 3)): t = np.stack([q[A], q[B], q[C]], 1); F.append(np.where(out[:, None], t, t[:, ::-1]))
    F = np.concatenate(F)
    for _ in range(3): # back onto the true surface
        G = grad(P, v); v = v - G * field(P, v)[:, None] * .8
    return v, F
def grad(P, v, e=.004): G = np.stack([field(P, v + d) - field(P, v - d) for d in np.eye(3) * e], -1); return G / (np.linalg.norm(G, axis=1)[:, None] + 1e-9)
HIDE, PINK, HOOF, HORN, EYE, TUFT = (.50, .48, .45), (.15, .11, .10), (.06, .052, .048), (.20, .17, .14), (.01, .009, .008), (.05, .045, .04)
def build(P, y, z, turn, s, seg, lying):
    v, f = net(P, s); n = grad(P, v); _, K = field(P, v, True); col = np.where((K == 1)[:, None], PINK, np.where((K == 2)[:, None], HOOF, HIDE)); hide = (K == 0) * 1.
    # shade in the folds and under the belly
    ao = np.ones(len(v))
    for h, w in ((.05, .5), (.12, .35), (.25, .22)): ao -= w * np.clip(1 - field(P, v + n * h) / h, 0, 1)
    ao *= .72 + .28 * np.clip(n[:, 1] * .5 + .5 + v[:, 1] * .3, 0, 1); ao = np.clip(ao, .25, 1); m = Mesh(); q = np.cos(turn), np.sin(turn); r = lambda x, yy, zz: (x * q[0] + (zz + .15) * q[1], y + yy, z - .15 + (zz + .15) * q[0] - x * q[1])
    for sd in (1, -1):
        m.tube([r(sd * .06, .08, -.02), r(sd * .12, .13, -.04), r(sd * .15, .20, -.03), r(sd * .14, .27, .0)], np.array([.026, .023, .016, .005]), 3, seg)
        m.push(*r(sd * .098, -.035, .085)); m.lathe([(-.02, .001), (-.014, .015), (0, .02), (.014, .015), (.02, .001)], 4, axis=0, seg=max(5, seg)); m.pop()
    tail = [(0, 1.06, -.84), (0, .98, -.92), (.01, .75, -.93), (.03, .5, -.9), (.04, .42, -.89), (.045, .28, -.88)] if not lying else [(0, .56, -.86), (.05, .4, -.95), (.14, .14, -.97), (.27, .05, -.86), (.34, .045, -.78), (.42, .035, -.7)]
    m.tube(tail[:4], np.array([.04, .025, .018, .016]), 0, seg); m.tube(tail[3:], np.array([.018, .04, .012]), 5, seg); p2, n2, f2 = np.concatenate(m.p), np.concatenate(m.n), np.concatenate(m.f); C = np.array([HIDE, PINK, HOOF, HORN, EYE, TUFT]); mt = np.array(m.m)
    return np.r_[v, p2], np.r_[n, n2], np.r_[col * ao[:, None], C[mt] * .85], np.r_[hide, (mt == 0) * 1.], np.r_[f, f2 + len(v)]
out = {'meta': {}, 'a': []}; at = [0, 0]; P_, N_, C_, F_ = [], [], [], []; ims = []
for name, P, y, z, t in (('stand', STAND, 1.27, .95, .35), ('lie', LIE, .86, .93, -.6)):
    for lod, (s, seg) in enumerate(((.042, 6), (.085, 4))):
        p, n, c, h, f = build(P, y, z, t, s, seg, name == 'lie'); p[:, 1] = np.maximum(p[:, 1], .0); out['meta'].setdefault(name, []).append([at[1], f.size]); P_.append(p); N_.append(n); C_.append(np.c_[c, h]); F_.append(f + at[0]); at[0] += len(p); at[1] += f.size; print(name, lod, len(p), len(f))
        if 'look' in sys.argv: ims += [draw(p, f, c[f].mean(1) * 1.6, yaw=a, pitch=b) for a, b in ((-60, 12), (30, 15), (150, 25))]
if ims: sheet(ims, '/tmp/cow.png')
size = common.pack(os.path.join(H, '../../public/people/cow.bin'), out['meta'], {'pos': np.round(np.concatenate(P_) * 1000).astype(np.int16).ravel(), 'nor': np.round(np.concatenate(N_) * 127).astype(np.int8).ravel(), 'col': np.round(np.sqrt(np.clip(np.concatenate(C_), 0, 1)) * 255).astype(np.uint8).ravel(), 'idx': np.concatenate(F_).astype(np.uint16).ravel()}); print(size)
