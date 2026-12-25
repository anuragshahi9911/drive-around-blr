/** Indian Railways on the ground and every train: also those of the metro, which run on the viaducts of features/places3d. pipeline/x_rail.py says where; docs/rail.md. The track comes in squares of 256 m, three levels of detail, built in a worker when they are needed.
 *  Where a train is depends on the time alone (nothing is kept): one that nobody sees costs nothing. */
import * as THREE from 'three/webgpu'; import { file, tag } from '../../core/area'; import type { Ctx, Feature } from '../../core/types'; import type { Solid } from '../../core/world'; import { hire, json } from '../../core/net'; import { picture } from '../../core/picture'; import { tier } from '../../core/tiers';
import type { Arrays } from '../places3d/kit'; import { geometry } from '../places3d'; import { make } from '../places3d/material'; import { CELL, type Cell } from './cell'; import { LONG } from './models';
interface Way { step: number; p: number[] } interface Line extends Way { line: string; open: number; half: number[]; stops: number[] }
interface Train { p: Float32Array; step: number; L: number; cars: { kind: string; head: boolean; back: boolean; long: number }[]; long: number; /** Metres along at a time. */ at(t: number): number; mid: number[]; r: number }
interface Square { c: Cell; x: number; z: number; mesh: (THREE.Mesh | null)[]; asked: boolean[]; shown: number; solids: number[] }
interface Model { near: THREE.InstancedMesh | null; far: THREE.InstancedMesh | null; n: number; m: number; most: number }
const squares: Square[] = [], trains: Train[] = [], models = new Map<string, Model>(), answers = new Map<number, (m: any) => void>(), queue: (() => void)[] = [], root = new THREE.Group(); let worker: Worker, mat: ReturnType<typeof make>, ids = 0, tick = 0;
const ask = (m: any) => new Promise<any>(ok => { const id = ++ids; answers.set(id, ok); worker.postMessage({ id, ...m }); });
const ACC = .8;
/** A run with stops: seconds -> metres. From one edge to the other at full speed, 24 s at each platform. */
function plan(L: number, stops: number[], v: number, dwell = 24) {
  const S = [0, ...stops, L], leg: [number, number, number, number, boolean, boolean][] = []; let t = 0; for (let k = 0; k < S.length - 1; k++) { const a = S[k], b = S[k + 1], from = k > 0, to = k < S.length - 2, d = b - a, n = (from ? 1 : 0) + (to ? 1 : 0), top = n ? Math.min(v, Math.sqrt(2 * ACC * d / n)) : v, T = d / top + n * top / ACC / 2; leg.push([t, T, a, top, from, to]); t += T + (to ? dwell : 0); }
  return { T: t, at(x: number) { let g = leg[0]; for (const q of leg) if (q[0] <= x) g = q; const [t0, T, a, top, from, to] = g, u = Math.min(T, x - t0), r = top / ACC, d = (w: number) => from ? (w < r ? ACC * w * w / 2 : top * (w - r / 2)) : top * w; return to && u > T - r ? a + d(T - r) + top * r / 2 - ACC * (T - u) ** 2 / 2 : a + d(u); } };
}
function put(kinds: Train['cars'], p: Float32Array, step: number, at: Train['at']) { const n = p.length / 3, L = step * (n - 1), long = kinds.reduce((s, c) => s + c.long, 0); trains.push({ p, step, L, cars: kinds, long, at, mid: [0, 0], r: long / 2 }); for (const c of kinds) { const k = c.kind + (c.head ? '!' : ''), m = models.get(k) ?? { near: null, far: null, n: 0, m: 0, most: 0 }; m.most++; models.set(k, m); } }
const row = (kind: string, n: number): Train['cars'] => { const twin = kind.startsWith('metro') || kind === 'vande' || kind === 'memu', body = LONG[kind.startsWith('metro') ? 'metro' : kind], c: Train['cars'] = Array.from({ length: n }, (_, k) => ({ kind, head: twin && (k === 0 || k === n - 1), back: twin && k === n - 1, long: body })); if (!twin) c.unshift({ kind: kind === 'goods' ? 'wag' : 'wap', head: false, back: false, long: LONG.wap }); return c; };
function schedule(d: { ways: Way[]; trains: { way: number; kind: string; n: number; v: number; at: number; back: number }[]; metro: Line[] }) {
  const ways = d.ways.map(w => new Float32Array(w.p)), turned = (p: Float32Array) => { const o = new Float32Array(p.length), n = p.length / 3; for (let k = 0; k < n; k++) o.set(p.subarray((n - 1 - k) * 3, (n - k) * 3), k * 3); return o; };
  for (const t of d.trains) { const p = t.back ? turned(ways[t.way]) : ways[t.way], step = d.ways[t.way].step, L = step * (p.length / 3 - 1), c = row(t.kind, t.n), long = c.reduce((s, q) => s + q.long, 0); if (!t.v) { put(c, p, step, () => (L + long) / 2); continue; } const T = (L + long + 700) / t.v; put(c, p, step, x => ((x / T + t.at) % 1) * (L + long + 700)); }
  for (const m of d.metro) if (m.open) for (const g of [1, -1]) {      // on the side of its line that India drives on; the world is kept as in a mirror
    const n = m.p.length / 3, o = new Float32Array(m.p.length); for (let k = 0; k < n; k++) { const a = Math.max(0, k - 1) * 3, b = Math.min(n - 1, k + 1) * 3, x = m.p[b] - m.p[a], z = m.p[b + 2 - 1] - m.p[a + 1], l = Math.hypot(x, z) || 1, h = m.half[k] * g; o[k * 3] = m.p[k * 3] - z / l * h; o[k * 3 + 1] = m.p[k * 3 + 1] + x / l * h; o[k * 3 + 2] = m.p[k * 3 + 2]; }
    const p = g > 0 ? o : turned(o), L = m.step * (n - 1), c = row('metro' + m.line, 6), long = c.reduce((s, q) => s + q.long, 0), stops = (g > 0 ? m.stops : m.stops.map(s => L - s).reverse()).map(s => s + long / 2), P = plan(L + long, stops, 19), count = Math.max(1, Math.round(P.T / 170)); for (let k = 0; k < count; k++) put(c, p, m.step, x => P.at((x + (k + (g > 0 ? 0 : .5)) * P.T / count) % P.T)); }
}
/** Place on a way: writes x, z, y at s metres. */
const A = [0, 0, 0], Z = [0, 0, 0]; function on(t: Train, s: number, o: number[]) { const q = Math.max(0, Math.min(t.L, s)) / t.step, k = Math.min(t.p.length / 3 - 2, Math.floor(q)), f = q - k, i = k * 3, p = t.p; for (let c = 0; c < 3; c++) o[c] = p[i + c] + (p[i + 3 + c] - p[i + c]) * f; return s >= 0 && s <= t.L; }
const M = new THREE.Matrix4(), E = new THREE.Euler(0, 0, 0, 'YXZ'), Q = new THREE.Quaternion(), P = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), held: Solid[] = [];
function drive(ctx: Ctx) {
  const c = ctx.camera.position, q = tier(ctx).marks, near = 230 * q, far = 2600 * Math.max(.5, q); for (const m of models.values()) m.n = m.m = 0; let used = 0;
  for (const t of trains) {
    const s = t.at(ctx.time); on(t, s - t.long / 2, A); if (Math.hypot(A[0] - c.x, A[1] - c.z) > far + t.r) continue; let u = s;
    for (const k of t.cars) { const m = models.get(k.kind + (k.head ? '!' : ''))!, a = on(t, u - k.long * .18, A), b = on(t, u - k.long * .82, Z); u -= k.long; if (!a || !b || !m.near || !m.far) continue; const x = (A[0] + Z[0]) / 2, z = (A[1] + Z[1]) / 2, y = (A[2] + Z[2]) / 2, d = Math.hypot(x - c.x, z - c.z, y - c.y), l = Math.hypot(A[0] - Z[0], A[1] - Z[1]); E.set(-Math.atan2(A[2] - Z[2], l), Math.atan2(A[0] - Z[0], A[1] - Z[1]), 0); if (k.back) { E.y += Math.PI; E.x = -E.x; } M.compose(P.set(x, y, z), Q.setFromEuler(E), ONE); d < near ? m.near.setMatrixAt(m.n++, M) : m.far.setMatrixAt(m.m++, M);
      if (d < 40 && Math.abs(y - ctx.ride.y) < 4.5) for (let v = -k.long / 2 + 1; v < k.long / 2; v += 2.4) { const X = x + (A[0] - Z[0]) / l * v, W = z + (A[1] - Z[1]) / l * v; if (Math.hypot(X - ctx.ride.x, W - ctx.ride.z) > 14) continue; const o = held[used] ??= { x: 0, z: 0, r: 1.75, kind: 'train' } as Solid; o.x = X; o.z = W; ctx.world.moving.add(o); used++; } }
  }
  for (; used < held.length; used++) ctx.world.moving.delete(held[used]);
  for (const m of models.values()) for (const [o, n] of [[m.near, m.n], [m.far, m.m]] as const) if (o) { o.count = n; o.visible = n > 0; if (n) o.instanceMatrix.needsUpdate = true; }
}
/** Level crossings: the gates come down 16 s before a train and go up once its last coach is past. While they are down, things that block (world.moving) stand across the street, so whoever drives there waits; first in the lane that leads to the track, then over the whole width when those on it are off. */
interface Gate { x: number; z: number; y: number; dx: number; dz: number; a: number; b: number; w: number; by: [Train, number][]; shut: number; since: number; bars: Solid[]; on: number }
const gates: Gate[] = [], arms: { mesh: THREE.InstancedMesh | null } = { mesh: null }, LEAD = 16;
function crossings(cells: Cell[]) {
  for (const c of cells) for (const q of c.cross ?? []) { const [x, z, y, dx, dz, a, b, w] = q, g: Gate = { x, z, y, dx, dz, a, b, w, by: [], shut: 0, since: 0, bars: [], on: 0 };
    for (const t of trains) { const reach = Math.max(-a, b) + 2; for (let k = 0, best = 1e9, at = 0, n = t.p.length / 3; k <= n; k++) { const d = k < n ? Math.hypot(t.p[k * 3] - x, t.p[k * 3 + 1] - z) : 1e9; if (d < reach) { if (d < best) { best = d; at = k * t.step; } } else if (best < 1e9) { g.by.push([t, at]); best = 1e9; } } }
    for (const [e, s] of [[a - 1.2, -1], [b + 1.2, 1]]) for (let u = -w + .5; u < w; u += 1.1) g.bars.push({ x: x + dz * u + dx * e, z: z - dx * u + dz * e, r: .55, kind: 'gate', ref: u * s > 0 ? 'in' : 'out' } as Solid);
    gates.push(g); }
}
const R3 = new THREE.Matrix4(), S3 = new THREE.Matrix4(); let clock = 0;
function shut(ctx: Ctx) {
  const c = ctx.camera.position, dt = Math.min(.1, Math.max(0, ctx.time - clock)); clock = ctx.time; let n = 0;
  for (const g of gates) {
    const d = Math.hypot(g.x - c.x, g.z - c.z), W = ctx.world.moving; if (d > 700) { if (g.on) { for (const o of g.bars) W.delete(o); g.on = 0; } g.shut = 0; continue; }
    let near = false; for (const [t, s] of g.by) { const u = t.at(ctx.time), soon = t.at(ctx.time + LEAD); if (u - t.long < s + 9 && (u > s - 6 || soon >= s - 6 && soon >= u)) { near = true; break; } }
    g.shut = Math.max(0, Math.min(1, g.shut + (near ? dt : -dt) / 4)); g.since = near ? g.since + dt : 0;
    const rx = ctx.ride.x - g.x, rz = ctx.ride.z - g.z, along = rx * g.dx + rz * g.dz, inside = along > g.a - 2.6 && along < g.b + 2.6 && Math.abs(rx * g.dz - rz * g.dx) < g.w + 2, want = !near ? 0 : g.since > 6 && !inside ? 2 : inside ? g.on : 1;
    if (want !== g.on) { g.on = want; for (const o of g.bars) want === 2 || want === 1 && (o.ref as any) === 'in' ? W.add(o) : W.delete(o); }
    if (!arms.mesh || d > 500) continue; const a = 1.36 * (1 - g.shut * g.shut * (3 - 2 * g.shut)), yaw = Math.atan2(g.dx, g.dz);
    for (const [e, s] of [[g.a - 1.2, -1], [g.b + 1.2, 1]]) { const X = -s * (g.w + .7); M.makeRotationY(yaw + (s < 0 ? Math.PI : 0)).setPosition(g.x + g.dz * X + g.dx * e, g.y + 1.05, g.z - g.dx * X + g.dz * e); R3.makeRotationZ(a); S3.makeScale(g.w * 2 + .4, 1, 1); arms.mesh.setMatrixAt(n++, M.multiply(R3).multiply(S3)); }
  }
  if (arms.mesh) { arms.mesh.count = n; arms.mesh.visible = n > 0; if (n) arms.mesh.instanceMatrix.needsUpdate = true; }
}
function show(s: Square) { const w = s.shown, best = w > 2 ? -1 : [w, w + 1, w - 1, w + 2, w - 2].find(k => s.mesh[k]); s.mesh.forEach((m, k) => { if (m) m.visible = k === best; }); }
async function want(s: Square, n: number, lod: number) { s.asked[lod] = true; const r = await ask({ n, lod }); if (r.error) { console.error('rail', n, lod, r.error); return; } if (r.solids) s.solids = r.solids; if (!r.out.index.length) return; await new Promise<void>(ok => queue.push(() => { const m = new THREE.Mesh(geometry(r.out as Arrays), mat.material); m.name = `rail ${s.c.i} ${s.c.j} ${lod}`; m.position.set(s.x, 0, s.z); m.updateMatrixWorld(true); m.matrixAutoUpdate = false; m.castShadow = lod === 0; m.receiveShadow = lod < 2; (m as any).static = true; m.visible = false; root.add(m); s.mesh[lod] = m; show(s); ok(); })); }
function choose(ctx: Ctx, s: Square, n: number) {
  const c = ctx.camera.position, d = Math.hypot(Math.max(0, Math.abs(c.x - s.x) - CELL / 2), Math.max(0, Math.abs(c.z - s.z) - CELL / 2), Math.max(0, c.y - 950)), q = tier(ctx).marks, w = [90 * q, 700 * q, 2600 * q].map((v, k) => v * (s.shown <= k ? 1.12 : 1)), lod = d < w[0] ? 0 : d < w[1] ? 1 : d < w[2] ? 2 : 3;
  if (lod !== s.shown) { s.shown = lod; show(s); } if (lod < 3 && !s.asked[lod]) void want(s, n, lod); if (d > 260 && s.mesh[0]) { root.remove(s.mesh[0]); s.mesh[0].geometry.dispose(); s.mesh[0] = null; s.asked[0] = false; s.solids = []; show(s); }
}
const walls = new Map<number, Solid>(); function bump(ctx: Ctx) { const { x, z } = ctx.ride, W = ctx.world.moving; let id = 0; const now = new Set<number>(); squares.forEach((s, n) => { if (!s.solids.length || Math.abs(x - s.x) > CELL || Math.abs(z - s.z) > CELL) return; id = n * 1e5; for (let k = 0; k < s.solids.length; k += 4) { const X = s.x + s.solids[k], Z = s.z + s.solids[k + 1]; if (Math.abs(X - x) < 13 && Math.abs(Z - z) < 13) { now.add(id + k); if (!walls.has(id + k)) { const o = { x: X, z: Z, r: s.solids[k + 2], kind: 'landmark' } as Solid; walls.set(id + k, o); W.add(o); } } } }); for (const [k, o] of walls) if (!now.has(k)) { walls.delete(k); W.delete(o); } }
/** Bushes keep off the track (features/trees/under.ts asks): cells of 4 m within reach of a rail. */
function clearing(ctx: Ctx, cells: Cell[]) { const on = new Set<number>(), key = (x: number, z: number) => Math.floor(x / 4) * 65536 + Math.floor(z / 4); for (const c of cells) for (const t of c.track ?? []) t.p.forEach(([x, z], k) => { const [u, v] = t.p[k + 1] ?? [x, z]; for (let q = 0; q < 1; q += .34) for (let a = -8; a <= 8; a += 4) for (let b = -8; b <= 8; b += 4) on.add(key(x + (u - x) * q + a, z + (v - z) * q + b)); }); (ctx.world as any).bare = (x: number, z: number) => on.has(key(x, z)); }
export const feature: Feature = {
  name: 'rail', init(ctx) {
    ctx.wait((async () => {
      const d = await json(file('rail/rail.json')).catch(() => null); if (!d) return; const signs = new THREE.Texture(); signs.colorSpace = THREE.SRGBColorSpace; signs.flipY = false; signs.generateMipmaps = true; signs.minFilter = THREE.LinearMipmapLinearFilter; signs.anisotropy = 8; picture(file('rail/signs.webp'), signs).catch(e => console.error('rail signs', e));
      mat = make(ctx, signs); root.name = 'rail'; ctx.scene.add(root); worker = hire(() => new Worker(new URL('./worker.ts', import.meta.url), { type: 'module', name: tag() })); worker.onmessage = e => { const f = answers.get(e.data.id); answers.delete(e.data.id); f?.(e.data); }; worker.onerror = e => console.error('rail worker', e.message); worker.postMessage({ cells: d.cells, signs: d.signs });
      for (const c of d.cells as Cell[]) squares.push({ c, x: (c.i + .5) * CELL, z: (c.j + .5) * CELL, mesh: [null, null, null], asked: [false, false, false], shown: 3, solids: [] }); schedule(d); crossings(d.cells); clearing(ctx, d.cells); Object.assign(feature, { squares, trains, models, gates });
      if (gates.length) { const r = await ask({ car: 'gate', head: false, lod: 0 }); if (r.error) console.error('rail gate', r.error); else { const o = arms.mesh = new THREE.InstancedMesh(geometry(r.out), mat.material, gates.length * 2); o.name = 'gates'; o.frustumCulled = false; o.castShadow = true; o.count = 0; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); root.add(o); } }
      await Promise.all([...models].flatMap(([k, m]) => [0, 1].map(async lod => { const head = k.endsWith('!'), r = await ask({ car: head ? k.slice(0, -1) : k, head, lod }); if (r.error) { console.error('rail', k, r.error); return; } const o = new THREE.InstancedMesh(geometry(r.out), mat.material, m.most); o.name = `train ${k} ${lod}`; o.frustumCulled = false; o.castShadow = !lod; o.receiveShadow = !lod; o.count = 0; o.visible = false; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); root.add(o); m[lod ? 'far' : 'near'] = o; })));
    })());
  },
  frame(_, ctx) {
    if (!mat) return; const c = ctx as any; mat.u.night.value = c.night ?? 0; mat.u.bare.value = ctx.scene.environment ? 0 : 1; do { const f = queue.shift(); if (f) f(); } while (c.curtain && queue.length); drive(ctx); shut(ctx); if (tick % 12 === 7) bump(ctx); if (tick++ % 8 === 0) squares.forEach((s, n) => choose(ctx, s, n));
  }
};
