/** The floor, the walls and the lid of the underpasses in core/dips.ts. The ground above the lid is the city's own; this is all that lies below the street, and the parapets round the open part. */
import * as THREE from 'three/webgpu'; import type { Ctx } from '../../core/types'; import { DIPS, along, depth, stops, type Dip } from '../../core/dips'; import { T } from '../../core/tile'; import { PAINT, Shape, type P3, type Part } from './shape'; import type { Mats } from './mat';
/** Metres: the slab over the road, the parapet's height and thickness. */ const SLAB = .9, HIGH = .95, THICK = .3;
const dot = (a: P3, b: P3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
/** A flat piece that is seen from the side `n` points to, whichever way round its corners come. */
function sheet(s: Shape, a: P3, b: P3, c: P3, d: P3, n: P3, xs?: number[][]) { const u = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], v = [d[0] - b[0], d[1] - b[1], d[2] - b[2]], w: P3 = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; if (dot(w, n) > 0) s.quad(a, b, c, d, xs, n); else s.quad(d, c, b, a, xs && [xs[3], xs[2], xs[1], xs[0]], n); }
function shapes(d: Dip, land: (x: number, z: number) => number): (Part | null)[] {
  const mid = along(d, (d.lid0 + d.lid1) / 2), at: P3 = [mid.x, land(mid.x, mid.z), mid.z], road = new Shape(at, 4), con = new Shape(at), bar = new Shape(at, 4), lens = new Shape(at), h = d.half, code = d.lanes + 64;
  /** One cross section: the street's height at both walls, the floor's, how high the parapet stands, how light it is. */
  const cut = (s: number) => { const p = along(d, s), y = depth(d, s), side = [-1, 1].map(k => { const x = p.x + p.rx * h * k, z = p.z + p.rz * h * k, X = p.x + p.rx * (h + THICK) * k, Z = p.z + p.rz * (h + THICK) * k, g = land(x, z); return { x, z, X, Z, g, out: land(X, Z), f: g - y }; }), into = Math.min(s - d.lid0, d.lid1 - s); return { s, p, y, side, rail: HIGH * Math.min(1, Math.max(0, (y - .3) / .6)), light: into <= 0 ? Math.min(1, .62 - into / 24 + (y < 2 ? .4 : 0)) : Math.max(.2, .55 - into / 18), n: [p.rx, 0, p.rz] as P3 }; };
  type Cut = ReturnType<typeof cut>;
  const run = (from: number, to: number, lid: boolean) => { const S = stops(d, from, to).map(cut); for (let k = 1; k < S.length; k++) {
    const a = S[k - 1], b = S[k], [al, ar] = a.side, [bl, br] = b.side, lane = (v: number, c: Cut) => [v, c.s, h * 2, code]; road.tint(PAINT.white, (a.light + b.light) / 2); sheet(road, [al.x, al.f, al.z], [ar.x, ar.f, ar.z], [br.x, br.f, br.z], [bl.x, bl.f, bl.z], [0, 1, 0], [lane(0, a), lane(h * 2, a), lane(h * 2, b), lane(0, b)]);
    for (const i of [0, 1]) {
      const A = a.side[i], B = b.side[i], o = i ? -1 : 1, inn: P3 = [a.n[0] * o, 0, a.n[2] * o], out: P3 = [-inn[0], 0, -inn[2]], ta = lid ? A.g - SLAB : A.g + a.rail, tb = lid ? B.g - SLAB : B.g + b.rail; con.tint(PAINT.concrete, (a.light + b.light) / 2);
      sheet(con, [A.x, A.f - .05, A.z], [B.x, B.f - .05, B.z], [B.x, tb, B.z], [A.x, ta, A.z], inn);
      if (lid || a.rail + b.rail === 0) continue; con.tint(PAINT.pale); sheet(con, [A.X, A.out - .05, A.Z], [B.X, B.out - .05, B.Z], [B.X, tb, B.Z], [A.X, ta, A.Z], out); sheet(con, [A.x, ta, A.z], [B.x, tb, B.z], [B.X, tb, B.Z], [A.X, ta, A.Z], [0, 1, 0]);
    }
    if (lid) { con.tint(PAINT.old, (a.light + b.light) / 2); sheet(con, [al.x, al.g - SLAB, al.z], [ar.x, ar.g - SLAB, ar.z], [br.x, br.g - SLAB, br.z], [bl.x, bl.g - SLAB, bl.z], [0, -1, 0]); if (k & 1) for (const v of [-.45, .45]) { const s = (a.s + b.s) / 2, p = along(d, s), x = p.x + p.rx * h * v, z = p.z + p.rz * h * v, y = land(x, z) - SLAB - .06; lens.tint([255, 226, 180]); lens.box([x, y, z], [p.dx * .7, 0, p.dz * .7], [0, .05, 0], [p.rx * .12, 0, p.rz * .12], 'V'); } }
  } };
  run(d.s0, d.lid0, false); run(d.lid0, d.lid1, true); run(d.lid1, d.s1, false);
  // the two mouths: a beam in black and yellow with a parapet on top, standing on the lid
  for (const [s, k] of [[d.lid0, 1], [d.lid1, -1]]) { const c = cut(s), [l, r] = c.side, n: P3 = [-c.p.dx * k, 0, -c.p.dz * k], back: P3 = [-n[0], 0, -n[2]], q = (v: typeof l, y: number, b = 0): P3 => [v.x + back[0] * b, y, v.z + back[2] * b];
    sheet(bar, q(l, l.g - SLAB), q(r, r.g - SLAB), q(r, r.g - .1), q(l, l.g - .1), n, [[0, .3, 1, 0], [h * 2, .3, 1, 0], [h * 2, 1, 1, 0], [0, 1, 1, 0]]); con.tint(PAINT.pale);
    sheet(con, q(l, l.g - .1), q(r, r.g - .1), q(r, r.g + HIGH), q(l, l.g + HIGH), n); sheet(con, q(l, l.g - .05, THICK), q(r, r.g - .05, THICK), q(r, r.g + HIGH, THICK), q(l, l.g + HIGH, THICK), back); sheet(con, q(l, l.g + HIGH), q(r, r.g + HIGH), q(r, r.g + HIGH, THICK), q(l, l.g + HIGH, THICK), [0, 1, 0]); }
  return [road.done('road', d.name), con.done('concrete', d.name), bar.done('bar', d.name), lens.done('lens', d.name)];
}
/** Builds each one as soon as the land under all of it is here, and takes it away with the land. */
export class Underpasses {
  private up = new Map<Dip, THREE.Mesh[]>();
  constructor(private ctx: Ctx, private M: Mats, private root: THREE.Object3D, private geo: (p: Part) => THREE.BufferGeometry) { if (!DIPS.length) return; ctx.on('tile', () => this.look()); ctx.on('tile-gone', (s: any) => { for (const [d, l] of this.up) if (d.box[0] < (s.i + 1) * T && d.box[2] > s.i * T && d.box[1] < (s.j + 1) * T && d.box[3] > s.j * T) { for (const m of l) { this.root.remove(m); m.geometry.dispose(); } this.up.delete(d); } }); }
  private here(d: Dip) { for (let s = d.s0; s < d.s1 + 20; s += 20) { const p = along(d, Math.min(s, d.s1)); if (!this.ctx.world.slot(p.x, p.z)?.data) return false; } return true; }
  private look() {
    for (const d of DIPS) { if (this.up.has(d) || !this.here(d)) continue; const list: THREE.Mesh[] = [];
      for (const p of shapes(d, (x, z) => this.ctx.world.upland(x, z))) { if (!p) continue; const m = new THREE.Mesh(this.geo(p), (this.M as any)[p.name]); m.name = `${p.name} ${d.name}`; m.position.set(...p.at as [number, number, number]); m.receiveShadow = p.name !== 'lens'; m.castShadow = p.name === 'concrete'; m.matrixAutoUpdate = false; (m as any).static = true; m.updateMatrix(); this.root.add(m); list.push(m); } this.up.set(d, list); }
  }
}
