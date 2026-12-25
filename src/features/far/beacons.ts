/** Red lights for the aeroplanes on the roofs of all towers from HIGH metres on: one draw for the whole city, at night only. */
import type * as THREE from 'three/webgpu'; import { glow } from '../../core/glow'; import { uniform } from '../../core/uniform'; import { taken } from '../../core/taken';
const HIGH = 58;
const own = (k: number) => 8 + (k * .618034 + .05) % .9;
interface Boxes { n: number; x: Float32Array; y: Float32Array; z: Float32Array; w: Float32Array; d: Float32Array; h: Float32Array; yaw: Float32Array }
export function beacons(a: Boxes, u: any) {
  const list: number[] = [], tops: number[] = []; for (let q = 0; q < a.n; q++) if (a.h[q] > HIGH && !taken(a.x[q], a.z[q])) tops.push(q); tops.sort((p, q) => a.y[q] + a.h[q] - a.y[p] - a.h[p]);
  // only the highest part of a tower
  const done: number[] = []; for (const q of tops) { if (done.some(p => Math.hypot(a.x[p] - a.x[q], a.z[p] - a.z[q]) < (a.w[p] + a.d[p]) / 4 + 8)) continue; done.push(q); const c = Math.cos(a.yaw[q]), s = Math.sin(a.yaw[q]); for (const e of a.w[q] * a.d[q] > 500 ? [-1, 1] : [0]) { const x = a.w[q] * .38 * e, z = a.d[q] * .38 * e; list.push(a.x[q] + x * c - z * s, a.y[q] + a.h[q] + 3, a.z[q] + x * s + z * c, own(done.length)); } }
  const px = uniform(.001), mesh = glow(list, px, u.night, u.time); mesh.name = 'tower lights'; mesh.visible = false; return { mesh, count: list.length / 4, look(c: THREE.PerspectiveCamera, h: number) { px.value = 2 * Math.tan(c.fov * Math.PI / 360) / c.zoom / h; mesh.visible = u.night.value > .02; } };
}
