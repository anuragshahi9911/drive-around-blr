/** All the two-wheelers that stand about: where, how, and which the player may take. features/wheels draws them, from `ctx.stands`. */
import * as THREE from 'three/webgpu'; import type { Ctx, Tile, TileView } from '../../core/types'; import type { Solid } from '../../core/world'; import { rnd } from '../../core/shapes'; import { lift } from '../../core/tile'; import * as TSL from 'three/tsl';
const { uniform } = TSL as any;
const KIND = 9, LEFT = 24;
/** A scooter that stands or lies somewhere. x, z: its place in the tile's list; px, py, pz and the three turns (order YXZ): where and how it really is. */
export interface Spot { x: number; y: number; z: number; m: THREE.Matrix4; id: number; fell: number; lean: number; px: number; py: number; pz: number; rx: number; ry: number; rz: number; /** What one bumps into; none while nobody is near. */ solid: Solid | null; /** Taken by the player. */ gone: boolean }
/** Where one stands and how: fell, lean: 1 to its left, -1 to its right. */ interface How { x: number; z: number; yaw: number; fell: number; lean: number; row: boolean }
/** What one bumps into goes where the scooter is (core/world.ts puts it at the place in the tile: trees first, then things). */
const round = (ctx: Ctx, t: Tile, k: number): Solid | null => { const o = (ctx.world.slot(t.data.x0 + 1, t.data.z0 + 1) as any)?.near?.round[((t.data.a as any).t_kind?.length ?? 0) + k]; return o?.kind === 'scooter' ? o : null; };
/** The rider's own lamp is on them: 0 while he walks. */ export const beam = uniform(1);
export class Parked {
  spots = new Map<string, Spot[]>(); private wait = 0; /** Counts the changes of the list. */ stamp = 0;
  /** Places in the tiles from which the player took one: as long as the visit lasts. */ private taken = new Set<string>(); /** The one picked on the map whose tile is not here yet. */ private wish: { x: number; z: number } | null = null; /** Those the player left behind. */ left: Spot[] = []; /** The player's own while it stands and is drawn like the others. */ own: Spot | null = null;
  constructor(private ctx: Ctx) { const me = this; (ctx as any).stands = { *[Symbol.iterator]() { yield* me.spots.values(); if (me.left.length) yield me.left; if (me.own) yield [me.own]; } }; }
  tile(t: Tile, ctx: Ctx): TileView | void {
    const a = t.data.a as any; if (!a.p_kind) return; const X0 = t.data.x0, Z0 = t.data.z0, key = `${t.i}_${t.j}`, list: Spot[] = [], all: number[] = []; for (let k = 0; k < a.p_kind.length; k++) if (a.p_kind[k] === KIND) all.push(X0 + a.p_pos[k * 2] / 50, Z0 + a.p_pos[k * 2 + 1] / 50, k);
    for (let q = 0; q < all.length; q += 3) {
      const x = all[q], z = all[q + 1], k = all[q + 2], yaw = a.p_yaw[k] / 65536 * Math.PI * 2, id = Math.abs((X0 * 31 + Z0 * 17 + k * 101) | 0) + a.p_var[k], how = this.how(x, z, yaw, all), px = how.x, pz = how.z, w = how.yaw, fx = Math.sin(w) * .56, fz = Math.cos(w) * .56, up = t.data.height(px + fx, pz + fz), dn = t.data.height(px - fx, pz - fz);
      const s = this.stand(px, (up + dn) / 2 + lift(t.data.surface(px, pz)), pz, w, Math.atan((up - dn) / 1.12), id, how); s.x = x; s.z = z; list.push(s); s.solid = round(ctx, t, k); if (this.taken.has(`${x},${z}`)) this.vanish(s);
    }
    if (!list.length) return; this.spots.set(key, list); this.touch(); if (this.wish) this.take(this.wish.x, this.wish.z); return { dispose: () => { if (this.spots.get(key) === list) { this.spots.delete(key); this.touch(); } } };
  }
  /** They stand on their stands, askew where one is alone, in line where there are several. */
  private how(x: number, z: number, yaw: number, all: number[]): How { const o: How = { x, z, yaw, fell: 0, lean: 0, row: false }; for (let q = 0; q < all.length && !o.row; q += 3) { const d = (all[q] - x) ** 2 + (all[q + 1] - z) ** 2; if (d > 1e-4 && d < 1.7) o.row = true; } return o; }
  private touch() { this.stamp++; }
  /** Leans on its stand to the left unless `how` says otherwise; some are pushed askew, less so in a row. yaw as in tile data: faces (sin, +cos). */
  private stand(x: number, y: number, z: number, yaw: number, slope: number, id: number, how?: How): Spot {
    const r = (k: number) => rnd(id, k), fell = how?.fell ?? 0, lean = how?.lean ?? 0, skew = lean ? 0 : (r(2) - .5) * (r(3) < .25 && !how?.row ? 1.1 : how?.row ? .12 : .16), m = new THREE.Matrix4();
    E.set(slope, yaw + Math.PI + skew, fell ? fell * 1.29 : lean ? lean * .19 : -.105 + (r(5) - .5) * .03, 'YXZ'); Q.setFromEuler(E); m.compose(P.set(x, y + (fell ? .032 : -.004), z), Q, ONE); return { x, y, z, m, id, fell, lean, px: P.x, py: P.y, pz: P.z, rx: E.x, ry: E.y, rz: E.z, solid: null, gone: false };
  }
  /** One that stands just so. */
  put(x: number, y: number, z: number, rx: number, ry: number, rz: number, id: number): Spot { E.set(rx, ry, rz, 'YXZ'); return { x, y, z, m: new THREE.Matrix4().compose(P.set(x, y, z), Q.setFromEuler(E), ONE), id, fell: 0, lean: 0, px: x, py: y, pz: z, rx, ry, rz, solid: null, gone: false }; }
  /** The rider picked the one at x, z on the map: gone now, or as soon as its tile is here. */
  take(x: number, z: number) { let d = 2.2, best: Spot | null = null; const near = (s: Spot) => { const q = (s.x - x) ** 2 + (s.z - z) ** 2; if (q < d && !s.gone) { d = q; best = s; } }; for (const l of this.spots.values()) for (const s of l) near(s); for (const s of this.left) near(s); this.wish = best ? null : { x, z }; if (best) this.remove(best); }
  private vanish(s: Spot) { s.gone = true; if (s.solid) s.solid.r = -9; }
  /** Somebody has got onto this one. */
  remove(s: Spot) { const k = this.left.indexOf(s); if (k >= 0) { this.left.splice(k, 1); if (s.solid) this.ctx.world.moving.delete(s.solid); } else { this.taken.add(`${s.x},${s.z}`); } this.vanish(s); this.touch(); }
  /** Left behind by the player. */
  leave(s: Spot) { s.solid = { x: s.px, z: s.pz, r: .2, y: s.py, kind: 'thing' }; this.left.push(s); if (this.left.length > LEFT) this.remove(this.left[0]); this.touch(); }
  /** The player's own, while it is to be drawn with the others. */
  show(s: Spot | null) { this.own = s; }
  /** Those within r metres. */
  around(x: number, z: number, r: number, out: Spot[]) { out.length = 0; for (const l of this.spots.values()) { if (Math.abs(l[0].x - x) > 270 || Math.abs(l[0].z - z) > 270) continue; for (const s of l) if (!s.gone && (s.px - x) ** 2 + (s.pz - z) ** 2 < r * r) out.push(s); } for (const s of this.left) if ((s.px - x) ** 2 + (s.pz - z) ** 2 < r * r) out.push(s); }
  frame(dt: number, ctx: Ctx) { if ((this.wait -= dt) > 0) return; this.wait = .35; const c = ctx.camera.position; for (const s of this.left) { const near = (s.px - c.x) ** 2 + (s.pz - c.z) ** 2 < 3600; if (near !== ctx.world.moving.has(s.solid!)) near ? ctx.world.moving.add(s.solid!) : ctx.world.moving.delete(s.solid!); } }
}
const E = new THREE.Euler(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1);
