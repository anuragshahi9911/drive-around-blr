"""Quick pictures without a GPU: a z-buffer in numpy. view(meshes) with [(p (n,3), f (m,3), colour (m,3))]."""
import numpy as np
from PIL import Image
def draw(p, f, c, yaw=35, pitch=15, size=(700, 460), scale=None, at=None, cull=True):
    a, b = np.radians(yaw), np.radians(pitch); fw = np.array([-np.sin(a) * np.cos(b), -np.sin(b), -np.cos(a) * np.cos(b)]); rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); q = np.stack([p @ rt, p @ up, p @ fw], 1); W, H = size
    lo, hi = q.min(0), q.max(0); m = (lo + hi) / 2 if at is None else np.array([np.dot(at, rt), np.dot(at, up), 0]); s = scale or min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1])) * .94; x = (q[:, 0] - m[0]) * s + W / 2; y = H / 2 - (q[:, 1] - m[1]) * s; z = q[:, 2]; I = np.full((H, W, 3), .82); Z = np.full((H, W), 1e9); sun = np.array([.45, .75, .5]); sun /= np.linalg.norm(sun)
    n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    for k, (i, j, l) in enumerate(f):
        X = x[[i, j, l]]; Y = y[[i, j, l]]; ar = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0])
        if ar == 0 or (cull and n[k] @ fw > 0): continue
        x0, x1 = max(int(X.min()), 0), min(int(X.max()) + 1, W - 1); y0, y1 = max(int(Y.min()), 0), min(int(Y.max()) + 1, H - 1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); w1 = ((gx - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (gy - Y[0])) / ar; w2 = ((X[1] - X[0]) * (gy - Y[0]) - (gx - X[0]) * (Y[1] - Y[0])) / ar; w0 = 1 - w1 - w2; ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6); d = w0 * z[i] + w1 * z[j] + w2 * z[l]; S = Z[y0:y1 + 1, x0:x1 + 1]; ok &= d < S; S[ok] = d[ok]; I[y0:y1 + 1, x0:x1 + 1][ok] = c[k] * (.45 + .55 * max(0, n[k] @ sun)) + .03
    return Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8))
def sheet(ims, out, cols=3):
    w, h = ims[0].size; r = -(-len(ims) // cols); S = Image.new('RGB', (w * cols, h * r)); [S.paste(i, (k % cols * w, k // cols * h)) for k, i in enumerate(ims)]; S.save(out)
