/** Cows at the edge of the road: some lie there and chew, some stand. A few around the rider, always at the same places of the map. Made by tools/blr/cow.py. */
import * as THREE from 'three/webgpu'; import * as TSL from 'three/tsl'; import type { Ctx } from '../../core/types'; import type { Solid } from '../../core/world'; import { loadPacked } from '../../core/pack'; import { ROAD, WALK } from '../../core/tile'; import type { Ways } from './ways';
const { attribute, positionLocal, mx_noise_float, mix, vec3, smoothstep, float } = TSL as any, { sin, cos, floor, hypot, atan2, PI } = Math;
const rnd = (a: number, b: number, c: number) => { let h = (a * 374761393 + b * 668265263 + c * 2147483647) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
/** Coats: white, grey, fawn, brown, near black; the last number: how much of it is white in patches. */ const COATS = [[1.35, 1.32, 1.26, 0], [1.05, 1.04, 1.02, 0], [.78, .58, .40, .0], [.42, .24, .14, .35], [.13, .11, .10, .5], [1.2, 1.12, 1.0, .0]];
const CELL = 150, FAR = 190, MOST = 10;
interface Cow { x: number; y: number; z: number; yaw: number; lies: boolean; coat: number[]; k: number; solids: Solid[] }
export class Herdlet {
  list: Cow[] = []; meshes: THREE.InstancedMesh[] = []; private cells = new Map<string, Cow[] | null>(); private wait = 0; private x = 1e9; private z = 0;
  constructor(private ctx: Ctx, private w: Ways) {}
  async load(base: string) {
    const p = await loadPacked(base + 'cow.bin'), a = p.a as any, m = new THREE.MeshStandardNodeMaterial({ roughness: .82 }) as any, c = attribute('col', 'vec4'), dye = attribute('dye', 'vec4'), l = c.rgb.mul(c.rgb), q = positionLocal.add(dye.x.mul(37)), white = smoothstep(-.02, .03, mx_noise_float(q.mul(2.6)).add(dye.w.sub(.42))).mul(dye.w.greaterThan(.01).select(float(1), float(0))), fine = mx_noise_float(positionLocal.mul(vec3(60, 60, 22))).mul(.07).add(1), dirt = smoothstep(.55, .05, positionLocal.y).mul(.25);
    m.colorNode = mix(l, l.mul(mix(dye.rgb, vec3(1.3, 1.27, 1.2), white)).mul(fine), c.w).mul(mix(vec3(1), vec3(.75, .62, .48), dirt));
    const pos = new THREE.BufferAttribute(Float32Array.from(a.pos as Int16Array, v => v / 1000), 3), nor = new THREE.BufferAttribute(a.nor, 3, true), col = new THREE.BufferAttribute(a.col, 4, true);
    for (const n of ['stand', 'lie']) for (const [from, count] of p.meta[n]) { const g = new THREE.BufferGeometry(); g.setAttribute('position', pos); g.setAttribute('normal', new THREE.BufferAttribute(nor.array.length % 4 ? Float32Array.from(a.nor as Int8Array, v => v / 127) : Float32Array.from(a.nor as Int8Array, v => v / 127), 3)); g.setAttribute('col', col); g.setIndex(new THREE.BufferAttribute(a.idx.slice(from, from + count), 1)); g.setAttribute('dye', new THREE.InstancedBufferAttribute(new Float32Array(MOST * 4), 4)); const o = new THREE.InstancedMesh(g, m, MOST); o.count = 0; o.visible = false; o.frustumCulled = false; o.castShadow = o.receiveShadow = true; o.name = `cows ${n}`; this.meshes.push(o); this.ctx.scene.add(o); }
  }
  /** The cow of a square of the map, if there is one: beside the kerb, along the street. null: the map is not there yet. */
  private find(i: number, j: number): Cow[] | null {
    const g = this.ctx.graph, out: Cow[] = []; if (rnd(i, j, 1) > .42) return out; const x0 = (i + .5) * CELL, z0 = (j + .5) * CELL; if (!this.w.tile(x0, z0)) return null;
    for (let t = 0; t < 14; t++) { const x = (i + rnd(i, j, 10 + t)) * CELL, z = (j + rnd(i, j, 40 + t)) * CELL, near = g.nearest(x, z, 40, e => e.ride && !e.bridge && !e.tunnel); if (!near) continue; const e = near.edge; if (/^(motorway|trunk|primary)/.test(e.cls) || e.len < 30) continue;
      const side = rnd(i, j, 70 + t) < .5 ? 1 : -1, s = e.len * (.3 + .4 * rnd(i, j, 80 + t)), half = side > 0 ? e.wr : e.wl, n = rnd(i, j, 3) < .3 ? 2 : 1;
      for (let k = 0; k < n; k++) { let done = false; for (const o of [half - .35, half + .5, half + 1]) { const q = this.w.at(e, Math.min(e.len - 4, s + k * 3.2), side, o), cx = q.x, cz = q.z, dx = q.dx, dz = q.dz, c = this.w.kind(cx, cz); if (c !== ROAD && c !== WALK || !this.w.clear(cx + dx * .7, cz + dz * .7, .5) || !this.w.clear(cx - dx * .7, cz - dz * .7, .5)) continue; const f = rnd(i, j, 90 + k) < .5 ? 1 : -1, yaw = atan2(dx * f, dz * f) + (rnd(i, j, 95 + k) - .5) * .5, lies = rnd(i, j, 5 + k) < .62;
          const cow: Cow = { x: cx, z: cz, y: this.w.floor(cx, cz), yaw, lies, coat: COATS[rnd(i, j, 7 + k) * COATS.length | 0], k: .86 + .16 * rnd(i, j, 9 + k), solids: [] }; for (const u of [-.5, .1, .65]) cow.solids.push({ x: cx + sin(yaw) * u, z: cz + cos(yaw) * u, r: .42, kind: 'cow', ref: cow } as any); out.push(cow); done = true; break; } if (!done) break; } if (out.length) break; }
    return out;
  }
  step(dt: number) {
    if ((this.wait -= dt) > 0 || !this.meshes.length) return; this.wait = .5; const R = this.ctx.cameraman ? this.ctx.camera.position : this.ctx.ride; let fresh = hypot(R.x - this.x, R.z - this.z) > 20;
    for (let i = floor((R.x - FAR) / CELL); i <= floor((R.x + FAR) / CELL); i++) for (let j = floor((R.z - FAR) / CELL); j <= floor((R.z + FAR) / CELL); j++) { const k = `${i},${j}`; if (this.cells.get(k)) continue; const c = this.find(i, j); this.cells.set(k, c); if (c?.length) fresh = true; }
    if (!fresh) return; this.x = R.x; this.z = R.z; if (this.cells.size > 400) this.cells.clear(); const was = this.list; this.list = [...this.cells.values()].flatMap(c => c ?? []).filter(c => hypot(c.x - R.x, c.z - R.z) < FAR).sort((a, b) => hypot(a.x - R.x, a.z - R.z) - hypot(b.x - R.x, b.z - R.z)).slice(0, MOST);
    for (const c of was) if (!this.list.includes(c)) for (const s of c.solids) this.ctx.world.moving.delete(s); for (const c of this.list) for (const s of c.solids) this.ctx.world.moving.add(s);
  }
  frame(eye: THREE.Vector3) {
    if (!this.meshes.length) return; for (const m of this.meshes) m.count = 0; for (const c of this.list) { const d = hypot(c.x - eye.x, c.z - eye.z), m = this.meshes[(c.lies ? 2 : 0) + (d < 16 ? 0 : 1)], k = m.count++; m.setMatrixAt(k, M.compose(V.set(c.x, c.y, c.z), Q.setFromAxisAngle(UP, c.yaw), S.setScalar(c.k * (1 + (c.lies ? .004 * sin(this.ctx.time * 1.3 + c.x) : 0))))); const a = m.geometry.attributes.dye as THREE.InstancedBufferAttribute; a.setXYZW(k, c.coat[0], c.coat[1], c.coat[2], c.coat[3]); a.needsUpdate = m.instanceMatrix.needsUpdate = true; } for (const m of this.meshes) m.visible = m.count > 0;
  }
}
const M = new THREE.Matrix4(), V = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0); void PI; void cos;
