/** Places of the city modelled in code, and the metro on its viaducts. Where they stand comes from pipeline/x_places3d.py. Three levels of detail, built in a worker when they are needed: 0 from the street, 1 some streets away, 2 on the skyline; small things are not drawn at all from afar. See docs/places3d.md. */
import { file, tag } from '../../core/area'; import * as THREE from 'three/webgpu'; import type { Ctx, Feature } from '../../core/types'; import { hire, json } from '../../core/net'; import { picture } from '../../core/picture'; import type { Solid } from '../../core/world'; import { tier } from '../../core/tiers'; import type { Arrays, Landmark } from './kit'; import { make } from './material'; import { still } from '../../core/mesh';
interface State { group: THREE.Group; mesh: (THREE.Mesh | null)[]; asked: boolean[]; shown: number; solids: Solid[]; reach: number }
/** near, mid: where the finer models take over; hide: not drawn beyond; land: metres of ground the builder has to know. */
const KIND: Record<string, Partial<Landmark>> = { bda: { near: 330, mid: 1400 }, hanuman: { near: 420, mid: 1500 }, tech: { near: 260, mid: 900 }, club: { near: 260, mid: 900 }, police: { near: 200, mid: 420, hide: 900 }, store: { near: 200, mid: 420, hide: 900 }, booth: { near: 120, mid: 260, hide: 420 }, bunk: { near: 200, mid: 420, hide: 800, land: 20 }, arch: { near: 220, mid: 480, hide: 900, land: 24 }, shore: { near: 170, mid: 380, hide: 420, land: 160 }, metro: { near: 260, mid: 900, land: 180 }, station: { near: 300, mid: 1000, land: 130 }, entry: { near: 160, mid: 420, hide: 700, land: 12 } };
const rad = Math.PI / 180, all: Landmark[] = [], states: State[] = [], queue: (() => void)[] = [], answers = new Map<number, (m: any) => void>(); let mat: ReturnType<typeof make>, worker: Worker, ids = 0, tick = 0, base = '', have: string[] = []; export const stats: any = { ms: {}, tris: {} };
export function geometry(a: Arrays) {
  const g = new THREE.BufferGeometry(), put = (n: string, b: any, s: number, norm = false) => g.setAttribute(n, new THREE.BufferAttribute(b, s, norm)); put('position', a.position, 3); put('normal', a.normal, 4, true); put('color', a.color, 4, true); put('kind', a.kind, 4, true); put('win', a.win, 4, true); put('uv', a.uv, 2); g.setIndex(new THREE.BufferAttribute(a.index, 1));
  const [x, y, z, r] = a.sphere, b = a.box; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(x, y, z), r); g.boundingBox = new THREE.Box3(new THREE.Vector3(b[0], b[1], b[2]), new THREE.Vector3(b[3], b[4], b[5])); return still(g);
}
function ask(n: number, lod: number): Promise<void> {
  const s = states[n], L = all[n]; s.asked[lod] = true; return new Promise(ok => { const id = ++ids; answers.set(id, m => { if (m.error) { console.error('places3d', L.name, lod, m.error); ok(); return; }
    stats.ms[`${L.name} ${lod}`] = +m.ms.toFixed(1); stats.tris[`${L.name} ${lod}`] = m.out.index.length / 3; if (!m.out.index.length) { ok(); return; }
    queue.push(() => { const o = new THREE.Mesh(geometry(m.out), mat.material); o.name = `${L.name} ${lod}`; o.matrixAutoUpdate = false; o.castShadow = lod < 2; o.receiveShadow = lod < 2; o.visible = false; (o as any).static = true; s.group.add(o); o.updateMatrixWorld(true); s.group.visible = s.shown < 3; s.mesh[lod] = o;
      if (m.solids) { const c = Math.cos(L.yaw * rad), q = Math.sin(L.yaw * rad), a = m.solids as number[]; s.solids = []; for (let k = 0; k < a.length; k += 4) s.solids.push({ x: L.x + a[k] * c + a[k + 1] * q, z: L.z - a[k] * q + a[k + 1] * c, r: a[k + 2], kind: 'landmark', ...(a[k + 3] === a[k + 3] ? { y: L.y + a[k + 3] } : {}) }); s.reach = Math.max(0, ...s.solids.map(o => Math.hypot(o.x - L.x, o.z - L.z))) + 20; } show(n); ok(); }); }); worker.postMessage({ id, n, lod, base, have }); });
}
/** Shows the wanted level, or the nearest one that is here; 3 = nothing. */
function show(n: number) { const s = states[n], w = s.shown, best = w > 2 ? -1 : [w, w + 1, w - 1, w + 2, w - 2].find(k => s.mesh[k]); s.mesh.forEach((m, k) => { if (m) m.visible = k === best; }); }
/** Walls and posts within reach of the scooter. */
const held = new Set<Solid>();
function bump(ctx: Ctx) { const { x, z } = ctx.ride, W = ctx.world.moving; for (const o of held) if (Math.abs(o.x - x) > 16 + o.r || Math.abs(o.z - z) > 16 + o.r) { held.delete(o); W.delete(o); } for (let n = 0; n < states.length; n++) { const L = all[n], s = states[n]; if (!s.solids.length || Math.hypot(x - L.x, z - L.z) > s.reach) continue; for (const o of s.solids) if (Math.abs(o.x - x) < 11 + o.r && Math.abs(o.z - z) < 11 + o.r && !held.has(o)) { held.add(o); W.add(o); } } }
const away = (L: Landmark, x: number, y: number, z: number) => Math.max(0, Math.hypot(x - L.x, z - L.z, Math.max(0, y - L.y - L.h)) - L.r);
function choose(ctx: Ctx, n: number) {
  const L = all[n], s = states[n], c = ctx.camera.position, d = away(L, c.x, c.y, c.z), q = tier(ctx).marks, a = L.near! * q, b = L.mid! * q, h = L.hide ? L.hide * q : 1e9, k = s.shown, slack = 1.12, lod = d < a * (k === 0 ? slack : 1) ? 0 : d < b * (k <= 1 ? slack : 1) ? 1 : d < h * (k <= 2 ? slack : 1) ? 2 : 3;
  if (lod !== k) { s.shown = lod; s.group.visible = lod < 3; show(n); } if (lod < 3 && !s.asked[lod]) ask(n, lod); else if (lod === 0 && d > 0 && !s.asked[1]) ask(n, 1);
  if (d > a * 2.2 && s.mesh[0]) { s.group.remove(s.mesh[0]); s.mesh[0].geometry.dispose(); s.mesh[0] = null; s.asked[0] = false; }
}
export const feature: Feature = {
  name: 'places3d', init(ctx) {
    const signs = new THREE.Texture(); signs.colorSpace = THREE.SRGBColorSpace; signs.flipY = false; signs.generateMipmaps = true; signs.minFilter = THREE.LinearMipmapLinearFilter; signs.anisotropy = 8; picture(file('places3d/signs.webp'), signs).catch(e => console.error('places3d signs', e));
    mat = make(ctx, signs); base = file('world/tiles/'); have = [...ctx.world.have]; const root = new THREE.Group(); root.name = 'places3d'; root.updateMatrixWorld = force => { if (force) THREE.Group.prototype.updateMatrixWorld.call(root, true); }; /* two thousand things that never move: not looked at every frame */ ctx.scene.add(root); worker = hire(() => new Worker(new URL('./worker.ts', import.meta.url), { type: 'module', name: tag() })); let told!: () => void, far: Record<string, Partial<Landmark>> = {}; const known = new Promise<void>(ok => told = ok); worker.onmessage = e => { if (e.data.more) { far = e.data.more; told(); return; } const f = answers.get(e.data.id); answers.delete(e.data.id); f?.(e.data); }; worker.onerror = e => console.error('places3d worker', e.message);
    ctx.wait((async () => {
      const got = await json(file('places3d/places.json')).catch(e => (console.error('places3d', e), null)); if (!got) return; all.push(...got.places.map((p: Landmark) => ({ ...KIND[p.kind], ...p }))); worker.postMessage({ all, boards: got.boards }); if (all.length) await known; for (const L of all) if (far[L.kind]) Object.assign(L, { ...far[L.kind], ...L });
      for (const L of all) { const g = new THREE.Group(); g.position.set(L.x, L.y, L.z); g.rotation.y = L.yaw * rad; g.updateMatrixWorld(true); g.name = L.name; g.visible = false; root.add(g); states.push({ group: g, mesh: [null, null, null], asked: [false, false, false], shown: 3, solids: [], reach: 0 }); }
      const waits: Promise<void>[] = [], q = tier(ctx).marks; all.forEach((L, n) => { const d = away(L, ctx.ride.x, L.y, ctx.ride.z); if (d < L.near! * q) { states[n].shown = 0; waits.push(ask(n, 0)); } }); Object.assign(feature, { stats, states, mat, all }); await Promise.all(waits);
    })());
  },
  frame(_, ctx) {
    const c = ctx as any; mat.u.night.value = c.night ?? 0; mat.u.bare.value = ctx.scene.environment ? 0 : 1; do { const f = queue.shift(); if (f) f(); } while (c.curtain && queue.length); if (tick % 12 === 5) bump(ctx); if (tick++ % 8 === 0 || tick < 3) for (let n = 0; n < states.length; n++) choose(ctx, n);
  }
};
