/** What the builders of this folder share. */
import { GRID, PLAIN, rnd, SHEET, TEXT, type P2, type Paint, type Shape, type V } from './kit';
export interface Side { p: P2; q: P2; L: number; x: number; z: number; yaw: number; k: number }
/** The sides of an outline. In the frame of on() a side runs along x about 0 and looks to +z. */
export const sides = (r: P2[]): Side[] => r.map((p, k) => { const q = r[(k + 1) % r.length]; return { p, q, L: Math.hypot(q[0] - p[0], q[1] - p[1]), x: (p[0] + q[0]) / 2, z: (p[1] + q[1]) / 2, yaw: Math.atan2(p[1] - q[1], q[0] - p[0]), k }; });
export const on = (s: Shape, e: { x: number; z: number; yaw: number }, y: number, f: () => void) => s.at(e.x, y, e.z, f, e.yaw);
/** Letters: back to front, because the whole picture is turned round on the screen (core/mirror.ts). x, y: middle; one of w, h may be 0. */
export function text(s: Shape, uv: number[] | undefined, x: number, y: number, z: number, w: number, h = 0, p: Partial<Paint> = {}) { if (!uv) return; if (h && w) { const a = h * uv[4]; if (a > w) h = w / uv[4]; else w = a; } else if (h) w = h * uv[4]; else h = w / uv[4]; s.paint({ c: 0x30343a, rough: .45, glow: .5, ...p, s: TEXT }); s.quad([x - w / 2, y - h / 2, z], [x + w / 2, y - h / 2, z], [x + w / 2, y + h / 2, z], [x - w / 2, y + h / 2, z], [uv[2], uv[3], uv[0], uv[1]]); return [w, h]; }
export const glass = (c = 0x26343c, mirror = .5, w = .94, h = .94, seed = 0, glow = .55): Paint => ({ c, s: GRID, rough: .3, win: [w, h, mirror, seed], glow });
export const sheet = (c: number, w: number, h: number, o: Partial<Paint> = {}): Paint => ({ c, s: SHEET, rough: .5, win: [Math.min(12.7, w), Math.min(12.7, h)], ...o });
/** Black plastic water tank, as on every roof. */
export function tank(s: Shape, x: number, y: number, z: number, r = .62, h = 1.35, c = 0x17181a) { s.paint({ c, rough: .45 }); s.at(x, y, z, () => { if (s.lod) { s.lathe([[r, 0], [r, h * .85], [r * .3, h]], 7); return; } const p: P2[] = [[r, 0]]; for (let k = 0; k < 4; k++) { const a = h * (.06 + k * .19); p.push([r, a], [r * 1.05, a + h * .04], [r * 1.05, a + h * .1], [r, a + h * .14]); } p.push([r, h * .84], [r * .38, h * .97], [r * .38, h * 1.04], [0, h * 1.05]); s.lathe(p, 14, { soft: 40 }); }); }
/** Things on the roof of a big house: plant room, chillers, tanks, a mast. m: middle, w, d: room there is. */
export function roofplant(s: Shape, x: number, z: number, y: number, w: number, d: number, seed: number, yaw = 0) {
  s.at(x, y, z, () => {
    s.paint({ c: 0xb9b7ae, rough: .9 }); s.box(-w * .14, 0, 0, w * .3, 3.6, d * .42); if (s.lod > 1) return; s.paint(sheet(0x9aa0a4, .5, 3)); s.box(w * .22, .3, -d * .1, w * .22, 2.1, d * .2); if (s.lod) return;
    for (let k = 0; k < 4; k++) { s.paint({ c: 0xc7cbcd, rough: .5, metal: .3 }); const X = w * (.15 + .07 * k), Z = d * .16; s.box(X, .25, Z, w * .055, 1.5, 2.2); s.paint({ c: 0x23272a, rough: .7 }); s.at(X, 1.77, Z, () => s.lathe([[Math.min(.8, w * .022), 0], [0, .02]], 12)); }
    for (let k = 0; k < 4; k++) tank(s, -w * .34 + k * 1.7, 0, d * (.27 + .02 * (k % 2)), .8, 1.8, rnd(seed, 3) < .5 ? 0x17181a : 0xe6e6e0);
    s.paint({ c: 0xc8c8c4, rough: .5, metal: .5 }); s.rod([-w * .14, 3.6, 0], [-w * .14, 9, 0], .06, 6, .03); s.rod([-w * .14 - .5, 8, 0], [-w * .14 + .5, 8, 0], .02, 4);
  }, yaw);
}
/** Middle and half sizes of the box round an outline. */
export function about(r: P2[]) { const a = [1e9, 1e9, -1e9, -1e9]; for (const p of r) { a[0] = Math.min(a[0], p[0]); a[1] = Math.min(a[1], p[1]); a[2] = Math.max(a[2], p[0]); a[3] = Math.max(a[3], p[1]); } return { x: (a[0] + a[2]) / 2, z: (a[1] + a[3]) / 2, w: a[2] - a[0], d: a[3] - a[1] }; }
export const inside = (r: P2[], x: number, z: number) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > z) !== (r[j][1] > z) && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
/** The walls block the way, though the stock building is left out. */
export const wallsolid = (s: Shape, r: P2[]) => { if (!s.lod) for (const e of sides(r)) { const ux = (e.q[0] - e.p[0]) / (e.L || 1), uz = (e.q[1] - e.p[1]) / (e.L || 1), n: P2 = [uz * 1.1, -ux * 1.1]; s.fence([e.p[0] + n[0], e.p[1] + n[1]], [e.q[0] + n[0], e.q[1] + n[1]], 1.1, 1.7); } };
/** Railing of thin bars from p to q. */
export function bars(s: Shape, p: V, q: V, h: number, step = .14, c = 0x2a2d30, r = .012) { const L = Math.hypot(q[0] - p[0], q[2] - p[2]); s.paint({ c, rough: .5, metal: .3 }); for (const y of [.08, h]) s.bar([p[0], p[1] + y, p[2]], [q[0], q[1] + y, q[2]], .04, .04); if (s.lod) return; const n = Math.round(L / step); for (let k = 0; k <= n; k++) { const t = k / n, x = p[0] + (q[0] - p[0]) * t, y = p[1] + (q[1] - p[1]) * t, z = p[2] + (q[2] - p[2]) * t; s.bar([x, y + .08, z], [x, y + h, z], r * 2, r * 2); } }
export const plain = (c: number, rough = .85, o: Partial<Paint> = {}): Paint => ({ c, rough, s: PLAIN, ...o });
/** The side that looks at the biggest street near by, and the next best that looks elsewhere. */
export function faces(o: { front: number[] }, S: Side[], least = 9) { const c = S.map((e, k) => ({ e, v: e.L < least ? 1e6 : o.front[k] - Math.min(40, e.L) * .5 })).sort((a, b) => a.v - b.v), a = c[0]?.e ?? S.reduce((m, e) => e.L > m.L ? e : m), b = c.find(q => q.v < 1e5 && Math.cos(q.e.yaw - a.yaw) < .5)?.e; return [a, b] as const; }
