"""A small modelling kit for the vehicles of Bengaluru: surfaces, boxes, tubes and wheels in numpy, with soft edges and shade. x to the left, y up, z ahead, metres."""
import numpy as np
A = lambda *v: np.array(v, float)
class Mesh:
    def __init__(s): s.p, s.n, s.uv, s.m, s.hub, s.f = [], [], [], [], [], []; s.nv = 0; s.stack = [np.eye(4)]
    def add(s, tris, mat, smooth=38, hub=0, uv=None):
        """tris: (n, 3, 3). Corners that lie together share a normal unless the faces meet at more than `smooth` degrees."""
        t = np.asarray(tris, float).reshape(-1, 3, 3)
        if not len(t): return
        X = s.stack[-1]; t = t @ X[:3, :3].T + X[:3, 3]
        fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(fn, axis=1); ok = a > 1e-10; t, fn, a = t[ok], fn[ok], a[ok]
        if uv is not None: uv = np.asarray(uv, float).reshape(-1, 3, 2)[ok]
        fu = fn / a[:, None]; q = np.round(t.reshape(-1, 3) * 2e4).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); face = np.repeat(np.arange(len(t)), 3)
        order = np.argsort(inv, kind='stable'); cut = np.r_[np.flatnonzero(np.diff(inv[order])) + 1, len(order)]; N = np.zeros((len(inv), 3)); c0 = np.cos(np.radians(smooth)); st = 0
        for e in cut:
            g = order[st:e]; st = e; F = fu[face[g]]; W = fn[face[g]]; k = F @ F.T > c0; N[g] = k @ W
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; P = t.reshape(-1, 3); U = uv.reshape(-1, 2) if uv is not None else np.zeros((len(P), 2)) - 1
        key = np.c_[np.round(P * 1e4), np.round(N * 60), np.round(U * 1e5)].astype(np.int64); _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True); back = back.ravel()
        s.p.append(P[first]); s.n.append(N[first]); s.uv.append(U[first]); s.m += [mat] * len(first); s.hub += [hub] * len(first); s.f.append(back.reshape(-1, 3) + s.nv); s.nv += len(first)
    def push(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, k=(1, 1, 1)):
        def R(a, i): c, q = np.cos(a), np.sin(a); m = np.eye(4); j, l = [(1, 2), (2, 0), (0, 1)][i]; m[j, j] = c; m[j, l] = -q; m[l, j] = q; m[l, l] = c; return m
        T = np.eye(4); T[:3, 3] = x, y, z; s.stack.append(s.stack[-1] @ T @ R(ry, 1) @ R(rx, 0) @ R(rz, 2) @ np.diag([*k, 1.]))
    def pop(s): s.stack.pop()
    # ---- shapes
    def surf(s, g, mat, flip=False, thick=0, thick_mat=None, **k):
        """A net of points g[i][j]; thick: the same again that far behind it, facing the other way."""
        g = np.asarray(g, float); a, b, c, d = g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]; t = np.stack([np.stack([a, b, c], 2), np.stack([a, c, d], 2)], 2).reshape(-1, 3, 3); t = t[:, ::-1] if flip else t; s.add(t, mat, **k)
        if thick:
            n = np.zeros_like(g); fn = np.cross(b - a, d - a)
            for o in (n[:-1, :-1], n[1:, :-1], n[1:, 1:], n[:-1, 1:]): o += fn
            n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; h = g - n * thick * (-1 if flip else 1); s.surf(h, thick_mat or mat, not flip, **k)
            for e, f in ((g[0], h[0]), (h[-1], g[-1]), (h[:, 0], g[:, 0]), (g[:, -1], h[:, -1])): s.surf([e, f], mat, flip, **k)
    def box(s, x0, y0, z0, x1, y1, z1, mat, r=.0, seg=2, **k):
        """A box with rounded edges."""
        c, h = A(x0 + x1, y0 + y1, z0 + z1) / 2, abs(A(x1 - x0, y1 - y0, z1 - z0)) / 2; r = min(r, *(h * .999)); T = []
        if r <= 0:
            for i in range(3):
                for sg in (-1, 1): u, v = np.eye(3)[(i + 1) % 3] * h, np.eye(3)[(i + 2) % 3] * h; o = np.eye(3)[i] * h * sg; q = [o - u - v, o + u - v, o + u + v, o - u + v]; q = q if sg > 0 else q[::-1]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            s.add(np.array(T) + c, mat, **k); return
        n = seg * 2 + 2; e = np.r_[-1 + np.linspace(0, 1, seg + 1) * 0 , 1] if False else None
        t = np.r_[np.linspace(-1, 0, seg + 1), np.linspace(0, 1, seg + 1)]; side = np.r_[-np.ones(seg + 1), np.ones(seg + 1)]
        for i in range(3):
            j, l = (i + 1) % 3, (i + 2) % 3
            for sg in (-1, 1):
                g = np.zeros((n, n, 3)); d = np.zeros((n, n, 3)); d[..., i] = sg; d[..., j] = np.tan(t * np.pi / 4)[:, None]; d[..., l] = np.tan(t * np.pi / 4)[None]; d /= np.linalg.norm(d, axis=2)[..., None]; g[..., i] = sg * (h[i] - r); g[..., j] = (side * (h[j] - r))[:, None]; g[..., l] = (side * (h[l] - r))[None]; s.surf(g + d * r + c, mat, sg < 0, **{'smooth': 50, **k})
    def tube(s, path, r, mat, seg=8, cap=True, **k):
        p = np.asarray(path, float); n = len(p); R = np.broadcast_to(r, n); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12; u = np.cross(d[0], [0, 1, 0] if abs(d[0][1]) < .9 else [1, 0, 0]); g = []
        for i in range(n): u = u - d[i] * (u @ d[i]); u /= np.linalg.norm(u); v = np.cross(d[i], u); a = np.linspace(0, 2 * np.pi, seg + 1); g.append(p[i] + R[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
        s.surf(g, mat, True, **{'smooth': 60, **k})
        if cap:
            for i, sg in ((0, 1), (n - 1, -1)): q = g[i][:-1]; s.add([[p[i], q[a], q[(a + 1) % seg]][::sg] for a in range(seg)], mat, **k)
    def lathe(s, prof, mat, c=(0, 0, 0), axis=0, seg=20, flip=False, **k):
        """prof: [(along the axis, radius)]. axis 0: x, 1: y, 2: z."""
        a = np.linspace(0, 2 * np.pi, seg + 1); g = np.zeros((len(prof), seg + 1, 3)); j, l = (axis + 1) % 3, (axis + 2) % 3
        for i, (h, r) in enumerate(prof): g[i, :, axis] = h; g[i, :, j] = np.cos(a) * r; g[i, :, l] = np.sin(a) * r
        s.surf(g + A(*c), mat, not flip, **{'smooth': 45, **k})
    def quad(s, a, b, c, d, mat, uv=None, **k):
        a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d)); s.add([[a, b, c], [a, c, d]], mat, uv=None if uv is None else [[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]], **k)
    def poly(s, pts, mat, **k): p = np.asarray(pts, float); c = p.mean(0); s.add([[c, p[i], p[(i + 1) % len(p)]] for i in range(len(p))], mat, **k)
    def both(s, f):
        """f(sign) for the left and the right side; the right one is the mirror of the left."""
        f(1); f(-1)
    # ---- done
    def arrays(s): return np.concatenate(s.p), np.concatenate(s.n), np.concatenate(s.uv), s.m, np.array(s.hub), np.concatenate(s.f)
def shade(p, n, f, cell=.028, far=.75, rays=26, seed=1, floor=0.):
    """How much of the sky each corner sees, 0..1: marches rays through the cells that the surface fills."""
    lo = p.min(0) - .2; hi = p.max(0) + .2; S = np.ceil((hi - lo) / cell).astype(int); G = np.zeros(S, bool); a, b, c = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; rng = np.random.default_rng(seed); k = np.repeat(np.arange(len(f)), np.ceil(ar / cell ** 2 * 3).astype(int) + 1); u, v = rng.random(len(k)), rng.random(len(k)); w = u + v > 1; u[w], v[w] = 1 - u[w], 1 - v[w]
    q = a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * v[:, None]; i = ((q - lo) / cell).astype(int); G[i[:, 0], i[:, 1], i[:, 2]] = True
    d = rng.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; got = np.zeros(len(p)); tot = np.zeros(len(p))
    for r in d:
        sg = np.where(n @ r < 0, -1, 1)[:, None]; D = n * .0 + r * sg; w = np.maximum((D * n).sum(1), 0) + .05; hit = np.zeros(len(p), bool); x = p + n * cell * 1.6
        for t in np.arange(0, far, cell * .9): y = x + D * t; j = ((y - lo) / cell).astype(int); ok = ((j >= 0) & (j < S)).all(1); h = np.zeros(len(p), bool); h[ok] = G[j[ok, 0], j[ok, 1], j[ok, 2]]; hit |= h | (y[:, 1] < floor)
        got += w * np.where(hit, np.where(D[:, 1] < -.2, .35, .12), 1); tot += w
    return np.clip(got / tot, .08, 1)
