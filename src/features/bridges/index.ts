/** Bridges: the flyovers of the Outer Ring Road and Hosur Road, the small ones over drains and lakes' outlets, skywalks. See docs/bridges.md. */
import { file } from '../../core/area';
import * as THREE from 'three/webgpu'; import type { Ctx, Feature } from '../../core/types'; import { hire, json } from '../../core/net'; import { tier } from '../../core/tiers'; import type { Edge } from '../../core/graph'; import type { Part } from './shape'; import type { Way } from './chain'; import { materials, type Mats } from './mat'; import { glow } from '../../core/glow'; import { Guard } from './guard'; import { Underpasses } from './underpass';
interface Lod { on: THREE.Object3D; x: number; z: number; r: number; shade: number }
let M: Mats, guard: Guard | null = null, lights: THREE.Mesh | null = null, C: Ctx; const root = new THREE.Group(), lods: Lod[] = [], points: number[] = []; root.name = 'bridges';
export function geo(p: Part) { const g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(p.attrs)) g.setAttribute(k, new THREE.BufferAttribute(a.array, a.size, !!a.norm)); g.setIndex(new THREE.BufferAttribute(p.index, 1)); if ((p as any).parts) g.userData.parts = (p as any).parts; g.computeBoundingSphere(); g.computeBoundingBox(); for (const [k, a] of Object.entries(p.attrs)) (g.attributes[k] as any).still = a; (g.index as any).still = p; return g; }
function put(p: Part, m: THREE.Material, shade: boolean, r: number) { const o = new THREE.Mesh(geo(p), m); o.position.set(...p.at as [number, number, number]); o.castShadow = shade; o.receiveShadow = true; o.name = `${p.name} ${p.tag ?? ''}`; o.matrixAutoUpdate = false; (o as any).static = true; o.updateMatrix(); root.add(o); const s = o.geometry.boundingSphere!; lods.push({ on: o, x: s.center.x + o.position.x, z: s.center.z + o.position.z, r: r + s.radius, shade: shade ? 500 + s.radius : -1 }); return o; }
/** Everything the worker needs to know of the graph; heights as graph.deck() gives them. */
function ways(ctx: Ctx, extra: any): Way[] {
  const G = ctx.graph as any, out: Way[] = [], byId = new Map<number, number>(), off: number[] = []; let o = 0; if (extra) for (let k = 0; k < extra.a.e_id.length; k++) { byId.set(extra.a.e_id[k], k); off.push(o); o += extra.a.e_n[k]; }
  for (const e of G.edges as (Edge & { ys?: Float32Array })[]) { if (!e.bridge || e.tunnel) continue; const id = e.id, k = byId.get(id), n = k === undefined ? 0 : extra.a.e_n[k], cm = (a: Int16Array) => Float32Array.from(a.subarray(off[k!], off[k!] + n), v => v / 100); out.push({ id, a: e.a, b: e.b, name: e.name, cls: e.cls, pts: e.pts, at: e.at, len: e.len, ys: e.ys ?? new Float32Array([e.ya, e.yb]), wl: e.wl, wr: e.wr, walk: e.walk, lanes: e.lanes, oneway: e.oneway, deck: e.bridge, layer: k === undefined ? 1 : extra.a.layer[k], gl: k === undefined ? undefined : cm(extra.a.gl), gr: k === undefined ? undefined : cm(extra.a.gr), doors: doors(e) }); }
  /** Streets on the ground that begin where this deck ends: x0 z0 x1 z1, half width, height. No railing across their mouths. */
  function doors(e: Edge) { const l: number[] = []; for (const [n, y] of [[e.a, e.ya], [e.b, e.yb]]) for (const q of G.out[n]) { const f = G.edges[q] as Edge; if (f.bridge || f.tunnel) continue; const s = Math.min(28, f.len), p = G.along(f, f.a === n ? s : f.len - s); l.push(G.nx[n], G.nz[n], p.x, p.z, Math.max(f.wl, f.wr) * .95, y); } return l; }
  return out;
}
/** No lamp where the metro or another deck runs close above (pipeline/x_low.py). */ let LOW: number[][] = [];
/** Many of one thing: at x y z, its arm towards (dx, dz). */
function crowd(p: Part, m: THREE.Material, l: Float32Array, light = 0, reach = 0, high = 0) { const n = l.length / 5, o = new THREE.InstancedMesh(geo(p), m, n), e = new THREE.Matrix4(); for (let k = 0; k < n; k++) { const [x, y, z, a, b] = l.subarray(k * 5, k * 5 + 5); e.set(a, 0, -b, x, 0, 1, 0, y, b, 0, a, z, 0, 0, 0, 1); o.setMatrixAt(k, e); if (light) points.push(x + a * reach, y + high, z + b * reach, light); } o.castShadow = false; o.receiveShadow = false; o.computeBoundingSphere(); o.name = 'lamps'; root.add(o); return o; }
function place(r: any) {
  const f = M.thin(M.fence), of: Record<string, [THREE.Material, boolean, number]> = { road: [M.road, false, 1e9], concrete: [M.concrete, true, 1e9], bar: [M.bar, false, 700], fence: [f, false, 500], steel: [M.plain, true, 1100], sheet: [M.plain, true, 1e9] };
  for (const p of r.parts as Part[]) { const [m, s, d] = of[p.name], o = put(p, m, s, d); if (p.name === 'concrete') { const tune = () => { o.userData.reach = tier(C).piers; }; tune(); C.on('quality', tune); } }
  // in squares of 700 m, so that those out of sight cost nothing
  const at = new Map<string, number[]>(), l = r.lamps as Float32Array; for (let k = 0; k < l.length; k += 5) { if (LOW.some(p => Math.hypot(p[0] - l[k], p[1] - l[k + 2]) < 3.5)) continue; const q = `${Math.floor(l[k] / 700)}_${Math.floor(l[k + 2] / 700)}`; (at.get(q) ?? at.set(q, []).get(q)!).push(...l.subarray(k, k + 5)); }
  for (const q of at.values()) { const a = new Float32Array(q); for (const o of [crowd(r.mast.post, M.plain, a), crowd(r.mast.lens, M.lens, a, 7, 2.1, 8.68)]) { const tune = () => { o.userData.reach = tier(C).masts; }; tune(); C.on('quality', tune); } }
  if (points.length) { lights = glow(points, M.px, M.night, C.u.time); root.add(lights); }
}
export const feature: Feature = {
  name: 'bridges',
  async init(ctx) {
    C = ctx; M = materials(ctx); ctx.scene.add(root); new Underpasses(ctx, M, root, geo); let ok: () => void; ctx.wait(new Promise<void>(r => ok = r)); const extra = await import('../../core/pack').then(m => m.loadPacked(file('bridges/bridges.bin'))).then(p => p.meta.edges === ctx.graph.edges.length ? p : (console.warn('bridges.bin does not belong to this graph: run pipeline/x_bridges.py'), null)).catch(e => { console.error('bridges.bin', e); return null; }); LOW = await json(file('bridges/low.json')).catch(() => []);
    const hooks = !!(ctx.world as any)?.floors || !!(ctx.graph as any).level, lift = hooks ? .14 : .02, w = hire(() => new Worker(new URL('./work.ts', import.meta.url), { type: 'module' }));
    w.onmessage = e => { const r = e.data; w.terminate(); for (const q of r.errors) console.error('bridges:', q); if (r.parts) place(r); guard = new Guard(r.rails, r.posts, r.floors, ctx, lift); Object.assign(feature, { guard, ms: r.ms }); ok(); }; w.onerror = e => { console.error('bridges worker', e.message); ok(); };
    w.postMessage({ ways: ways(ctx, extra), extra: extra && { ...extra.a, ids: extra.a.e_id }, lift, pave: hooks ? 9 : 1.6 });
  },
  step() { guard?.step(); },
  frame(_dt, ctx) {
    const c = ctx.camera, h = ctx.renderer.domElement.height || 810; M.px.value = 2 * Math.tan(c.fov * Math.PI / 360) / c.zoom / h; if (lights) lights.visible = M.night.value > .02;
    for (const l of lods) { const d = Math.hypot(c.position.x - l.x, c.position.z - l.z), near = d < l.r; if (l.on.visible !== near) l.on.visible = near; if (l.shade > 0) l.on.castShadow = d < l.shade; }
  }
};
