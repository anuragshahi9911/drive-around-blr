/** Keeps the scooter on the bridge. Every barrier, railing, ramp wall and column is a line or a circle in a grid; each physics step the few next to the rider become round bodies in ctx.world.moving.
 *  Also the floors that graph.deck() does not know (pavements, foot bridges, the walks round the towers), for ctx.world.floors if the core has that. */
import type { Ctx } from '../../core/types';
/** Decks up to this length have pavements (over drains and canals), longer ones are flyovers with barriers at the kerb. */ export const SHORT = 60; const G = 8, key = (i: number, j: number) => (i + 4096) * 8192 + j + 4096, AWAY = 1e7;
function grid(n: number, box: (k: number, put: (x: number, z: number) => void) => void) { const m = new Map<number, number[]>(); for (let k = 0; k < n; k++) box(k, (x, z) => { const c = key(Math.floor(x / G), Math.floor(z / G)), l = m.get(c); if (!l) m.set(c, [k]); else if (l[l.length - 1] !== k) l.push(k); }); return m; }
const run = (a: Float32Array, o: number, put: (x: number, z: number) => void, pad = 0) => { const l = Math.hypot(a[o + 2] - a[o], a[o + 3] - a[o + 1]), n = Math.ceil(l / 3) + 1; for (let s = 0; s <= n; s++) { const x = a[o] + (a[o + 2] - a[o]) * s / n, z = a[o + 1] + (a[o + 3] - a[o + 1]) * s / n; put(x, z); if (pad) { put(x - pad, z - pad); put(x + pad, z - pad); put(x - pad, z + pad); put(x + pad, z + pad); } } };
export class Guard {
  private rail: Map<number, number[]>; private post: Map<number, number[]>; private walk: Map<number, number[]>; private body = Array.from({ length: 5 }, () => ({ x: AWAY, z: AWAY, r: 1, kind: 'rail', y: 0, d: 0 })); private paved = new Set<number>(); on = true;
  constructor(private R: Float32Array, private P: Float32Array, private F: Float32Array, private ctx: Ctx, lift: number) {
    this.rail = grid(R.length / 7, (k, put) => run(R, k * 7, put)); this.post = grid(P.length / 5, (k, put) => { for (const a of [-1, 1]) for (const b of [-1, 1]) put(P[k * 5] + a * 3, P[k * 5 + 1] + b * 3); }); this.walk = grid(F.length / 7, (k, put) => run(F, k * 7, put, 2)); for (const b of this.body) ctx.world.moving.add(b as any);
    for (const e of ctx.graph.edges) if (e.bridge && e.walk >= .8 && e.len < SHORT && e.cls !== 'trunk') for (let k = 0; k < e.at.length - 1; k++) run(e.pts, k * 2, (x, z) => { for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) this.paved.add(key(Math.floor(x / G) + i, Math.floor(z / G) + j)); });
    const floors = (ctx.world as any).floors as ((x: number, z: number, y: number) => number | null)[] | undefined; floors?.push((x, z, y) => this.floor(x, z, y, lift));
  }
  /** Before each step: put bodies behind the barriers that the front wheel is about to reach. */
  step() {
    const r = this.ctx.ride, B = this.body, px = r.x + Math.sin(r.yaw) * .42, pz = r.z - Math.cos(r.yaw) * .42, i0 = Math.floor(px / G), j0 = Math.floor(pz / G); let n = 0; if (this.on) for (let i = i0 - 1; i <= i0 + 1; i++) for (let j = j0 - 1; j <= j0 + 1; j++) {
      const c = key(i, j), l = this.rail.get(c), R = this.R; if (l) for (const k of l) {
        const o = k * 7, ax = R[o], az = R[o + 1], dx = R[o + 2] - ax, dz = R[o + 3] - az, L = dx * dx + dz * dz || 1, t = Math.min(1, Math.max(0, ((px - ax) * dx + (pz - az) * dz) / L)), cx = ax + dx * t, cz = az + dz * t, d = Math.hypot(px - cx, pz - cz); if (d > 1.6) continue; const y = R[o + 4] + (R[o + 5] - R[o + 4]) * t; if (r.y > y + 1.1 || r.y < y - R[o + 6]) continue;
        let nx: number, nz: number; if (t > 0 && t < 1 || d < .02) { const l = Math.sqrt(L), s = (r.x - ax) * -dz + (r.z - az) * dx > 0 ? 1 : -1; nx = dz / l * s; nz = -dx / l * s; } else { nx = (cx - px) / d; nz = (cz - pz) / d; }
        n = this.place(n, cx + nx * 1.5, cz + nz * 1.5, 1.5, d);
      }
      const q = this.post.get(c), P = this.P; if (q) for (const k of q) { const o = k * 5, d = Math.hypot(px - P[o], pz - P[o + 1]) - P[o + 2]; if (d < 1.2 && r.y > P[o + 3] - 1.5 && r.y < P[o + 4]) n = this.place(n, P[o], P[o + 1], P[o + 2], d); }
    }
    for (let k = n; k < B.length; k++) B[k].x = AWAY; 
  }
  /** Keeps the nearest few. */
  private place(n: number, x: number, z: number, r: number, d: number) { const B = this.body; let k = n; for (let q = 0; q < n; q++) if (Math.abs(B[q].x - x) < .01 && Math.abs(B[q].z - z) < .01) return n; if (n === B.length) { k = 0; for (let q = 1; q < n; q++) if (B[q].d > B[k].d) k = q; if (B[k].d <= d) return n; } const b = B[k]; b.x = x; b.z = z; b.r = r; b.d = d; b.y = this.ctx.ride.y; return Math.min(n + 1, B.length); }
  /** Height of a floor of ours at a place, for a wheel at height y; null where there is none. */
  floor(x: number, z: number, y: number, lift: number): number | null {
    let best: number | null = null; const c = key(Math.floor(x / G), Math.floor(z / G)), l = this.walk.get(c), F = this.F; if (l) for (const k of l) { const o = k * 7, dx = F[o + 2] - F[o], dz = F[o + 3] - F[o + 1], L = dx * dx + dz * dz || 1, t = ((x - F[o]) * dx + (z - F[o + 1]) * dz) / L; if (t < -.02 || t > 1.02 || Math.abs((x - F[o]) * dz - (z - F[o + 1]) * dx) > F[o + 6] * Math.sqrt(L)) continue; const h = F[o + 4] + (F[o + 5] - F[o + 4]) * t; if (h < y + .8 && h > (best ?? -1e9)) best = h; }
    if (this.paved.has(c)) { const G2 = this.ctx.graph as any; for (const k of this.ctx.graph.around(x, z)) { const e = this.ctx.graph.edges[k]; if (!e.bridge || e.walk < .8 || e.len >= SHORT || e.cls === 'trunk') continue; const s = this.ctx.graph.nearest(x, z, 20, q => q === e); if (!s || s.s < .01 || s.s > e.len - .01) continue; const v = s.side > 0 ? s.side - e.wr : -s.side - e.wl; if (v < 0 || v > e.walk + .4) continue; const h = (G2.level ? G2.level(e, s.s) : e.ya + (e.yb - e.ya) * s.s / e.len) + lift; if (h < y + .8 && h > (best ?? -1e9)) best = h; } }
    return best;
  }
}
