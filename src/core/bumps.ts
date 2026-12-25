/** Speed breakers and potholes, as painted on the ground (ground/bumps.bin of the area, pipeline/x_ground.py): for the rider's jolts, and so that everybody else slows down. No three.js in here. */
import { loadPacked } from './pack'; import { file } from './area'; import type { Graph } from './graph';
const { abs, floor, hypot, min } = Math, CELL = 16, key = (x: number, z: number) => (floor(x / CELL) + 8192) * 16384 + floor(z / CELL) + 8192;
export class Bumps {
  private grid = new Map<number, number[]>();
  /** hump: x0 z0 x1 z1 across the street, metres; hole: x z radius. */
  constructor(public hump: Float32Array, public hole: Float32Array) {
    const put = (x: number, z: number, k: number) => { const c = key(x, z), l = this.grid.get(c); l ? l[l.length - 1] === k || l.push(k) : this.grid.set(c, [k]); }; const H = hump.length / 4;
    for (let k = 0; k < H; k++) { const x = hump[k * 4], z = hump[k * 4 + 1], dx = hump[k * 4 + 2] - x, dz = hump[k * 4 + 3] - z, n = Math.ceil(hypot(dx, dz) / 4) || 1; for (let i = 0; i <= n; i++) put(x + dx * i / n, z + dz * i / n, k); }
    for (let k = 0; k < hole.length / 3; k++) put(hole[k * 3], hole[k * 3 + 1], -1 - k);
  }
  /** A wheel rolls from a to b: 1 it went over a speed breaker, 0..0.85 over the rim of a pothole (its size), 0 nothing. */
  over(ax: number, az: number, bx: number, bz: number): number {
    let r = 0; const h = this.hump, o = this.hole, l = this.grid.get(key(bx, bz)), dx = bx - ax, dz = bz - az; if (!l) return 0;
    for (const k of l) if (k >= 0) { const x = h[k * 4], z = h[k * 4 + 1], ux = h[k * 4 + 2] - x, uz = h[k * 4 + 3] - z, d = dx * uz - dz * ux; if (abs(d) < 1e-9) continue; const t = ((x - ax) * uz - (z - az) * ux) / d, u = ((x - ax) * dz - (z - az) * dx) / d; if (t >= 0 && t < 1 && u >= 0 && u <= 1) return 1; }
      else { const q = (-1 - k) * 3, R = o[q + 2] * .8, x = o[q], z = o[q + 1]; if ((bx - x) ** 2 + (bz - z) ** 2 < R * R && (ax - x) ** 2 + (az - z) ** 2 >= R * R) r = Math.max(r, min(.85, o[q + 2])); } return r;
  }
  /** Metres along each street (from its first end) at which a speed breaker lies. */
  streets(g: Graph): Map<number, number[]> { const m = new Map<number, number[]>(), h = this.hump; for (let k = 0; k < h.length; k += 4) { const x = (h[k] + h[k + 2]) / 2, z = (h[k + 1] + h[k + 3]) / 2, s = g.nearest(x, z, 6, e => e.ride && !e.tunnel && !e.bridge); if (!s) continue; const l = m.get(s.edge.id); l ? l.push(s.s) : m.set(s.edge.id, [s.s]); } return m; }
}
let once: Promise<Bumps | null> | null = null;
/** The file is small and read once; null where an area has none. */
export const bumps = (from: () => string = () => file('ground/bumps.bin')) => once ??= loadPacked(from()).then(p => new Bumps(Float32Array.from(p.a.hump as Int32Array, v => v / 10), Float32Array.from(p.a.hole as Int32Array, (v, k) => k % 3 === 2 ? v / 100 : v / 10)), () => null);
