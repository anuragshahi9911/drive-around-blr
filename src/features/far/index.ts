/** The distance: the rest of the city as boxes, the land around, clumps of trees. Everything steps aside, tile by tile, where the real thing stands. */
import { file } from '../../core/area'; import * as THREE from 'three/webgpu'; import type { Ctx, Feature } from '../../core/types'; import { loadPacked } from '../../core/pack'; import { heaven, Mask, picture } from './shared'; import { land, type Land } from './land'; import { boxes } from './boxes'; import { crowns } from './crowns'; import type { Heap } from './heap'; import { lakes } from './lakes'; import { geometry } from '../../core/mesh'; import { tier } from '../../core/tiers';
let hills: Land, heaps: Heap[] = [], still: THREE.Material, lights: ReturnType<typeof boxes>['lights'];
function load(low: boolean) { const base = file('far/'), aniso = low ? 4 : 8, pk = (n: string) => loadPacked(base + n); return Promise.all([pk('hills.bin'), pk('things.bin'), picture(base + 'city.webp', { srgb: true, aniso, max: low ? 2048 : 4096 }), picture(base + 'bay.webp', { srgb: true, aniso, max: low ? 2048 : 4096 }), picture(base + 'shore.webp', { mips: false, max: low ? 1024 : 4096 }), picture('far/waves.webp', { aniso: 8 })]); }
export const feature: Feature = {
  name: 'far', async init(ctx) {
    const mask = new Mask(), group = new THREE.Group(); group.name = 'far'; ctx.on('tile', (t: any) => mask.set(t.i, t.j, true)); ctx.on('tile-gone', (s: any) => mask.set(s.i, s.j, false));
    const [h, things, city, bay, shore, waves] = await load(ctx.quality === 'low');
    hills = land(h, city, bay, shore, mask, (ctx.u as any).night); const light = heaven(ctx); still = lakes(waves, ctx.u, light); const b = boxes(ctx.far, things, mask, ctx.u); const wood = crowns(things, mask, waves); heaps = [b.heap, wood.heap]; lights = b.lights; const tune = () => { const q = tier(ctx); hills.fine.value = q.hills[0]; hills.cells(q.hills[1]); wood.thin(q.far); b.heap.less = .55 + .45 * q.far; }; tune(); ctx.on('quality', tune); hills.mesh.renderOrder = 2; group.add(hills.mesh, b.heap.mesh, wood.heap.mesh, lights.mesh); ctx.on('look', () => look(ctx)); ctx.scene.add(group); Object.assign(feature, { hills, boxes: b, wood, mask });
  },
  tile(t) {
    const m = t.built.far; if (!m || !still) return; const g = geometry(m), o = new THREE.Mesh(g, still); o.position.set(t.data.x0, 0, t.data.z0); o.updateMatrix(); o.matrixAutoUpdate = false; o.name = 'lake'; return { object: o, dispose: () => g.dispose() };
  },
  frame(_dt, ctx) { if (!(ctx as any).unseen) look(ctx); }
};
/** Once the camera stands: what of all this can be seen? */
function look(ctx: Ctx) { if (!hills) return; const u = (ctx as any).unseen; hills.frame(ctx.camera, u); for (const h of heaps) h.look(ctx.camera, u); lights.look(ctx.camera, ctx.renderer.domElement.height || 810); }
