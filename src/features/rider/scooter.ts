/** The scooter one rides: the electric one of tools/blr/machines.py with its colours in the corners, a mesh of rigid parts, and the display on top of it. In here it faces -z and x is to its right, as three.js has it. */
import * as THREE from 'three/webgpu'; import * as TSL from 'three/tsl'; import type { Packed } from '../../core/pack'; import { Near, onlyShadow, rig, skinned, turn, v3 } from './stuff'; import { Screen } from './screen';
const { attribute, float } = TSL as any;
export const FRAME = 0, STEER = 1, WF = 2, WR = 3, R = .225; /** The machine's origin lies this far behind the middle of its wheelbase. */ const MID = .12, KIND = 2;
/** stand: 0 folded .. 1 out; leg: how long it is then (it has to reach the ground). */
export interface Pose { steer: number; roll: number; brake: number; gas: number; dy: number; stand: number; leg: number }
/** How the scooter leans when it stands (afoot.ts): the foot of the stand, how far it reaches; how the bar is held then. */
export const HINGE = new THREE.Vector3(.066, .12, .02), OUT = new THREE.Vector3(.084, -.099, -.032).normalize(), LEG = .1337, ASKEW = .5;
/** Where things are on it, for lamps, display and hands. */
export const META = { steer: { at: [0, .62, -.46], axis: [0, .927, .375] }, axleF: [0, R, -.62], axleR: [0, R, .62], lamp: [0, .78, -.585], tail: [0, .725, .938], screen: { at: [0, 1.0372, -.31], right: [1, 0, 0], up: [0, .581, -.814], size: [.152, .086] }, /** Middle of a grip, right one; its direction. */ grip: [.325, 1.0, -.24], out: [.912, -.015, .41] };
/** Colours by material (tools/blr/machines.py), sRGB, roughness, metal. */
const LOOK: Record<number, [number, number, number]> = { 0: [0x4f8f78, .32, .1], 1: [0x1a1a1b, .9, 0], 2: [0x161617, .75, 0], 3: [0x9a9da0, .36, .85], 4: [0xc4c6c8, .15, 1], 5: [0x18181a, .6, 0], 6: [0x8a0f0c, .2, 0], 7: [0xeef2f4, .15, 0], 8: [0x1c1c1c, .85, 0], 9: [0x26282b, .4, .4], 10: [0xd8741c, .25, 0], 11: [0xb0b2b4, .3, .9], 12: [0xb08a40, .3, 1], 13: [0x0c0d0f, .12, .1], 14: [0x18191b, .52, 0], 17: [0x55575a, .5, .5], 18: [0x17171a, .58, 0], 19: [0xe6e6e2, .5, 0], 20: [0x141414, .6, 0], 21: [0xd6dade, .04, 1], 22: [0x2b2e33, .5, 0], 23: [0x0a0c0e, .12, 0] };
function build(p: Packed, lod: number) {
  const { a, meta } = p, [v0, i0, count] = meta.kinds[KIND].lods[lod], src = a.idx.subarray(i0, i0 + count), idx: number[] = []; let n = 0; for (const i of src) if (i >= n) n = i + 1; const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), stuff = new Float32Array(n * 3), id = new Uint16Array(n * 4), w = new Float32Array(n * 4), c = new THREE.Color(), box = new Uint8Array(n);
  for (let v = 0; v < n; v++) {
    const q = v0 + v, code = a.info[q * 2], m = (code & 15) + (code >> 7) * 16, L = LOOK[m] ?? LOOK[14]; box[v] = m === 16 ? 1 : 0; pos[v * 3] = -a.pos[q * 3] * meta.scale; pos[v * 3 + 1] = a.pos[q * 3 + 1] * meta.scale; pos[v * 3 + 2] = MID - a.pos[q * 3 + 2] * meta.scale;
    let x = a.nor[q * 2] / 127, y = a.nor[q * 2 + 1] / 127; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const t = (1 - Math.abs(y)) * (x >= 0 ? 1 : -1); y = (1 - Math.abs(x)) * (y >= 0 ? 1 : -1); x = t; } const l = Math.hypot(x, y, z) || 1; nor[v * 3] = -x / l; nor[v * 3 + 1] = y / l; nor[v * 3 + 2] = -z / l;
    c.setHex(L[0]); col[v * 3] = c.r; col[v * 3 + 1] = c.g; col[v * 3 + 2] = c.b; stuff[v * 3] = L[1]; stuff[v * 3 + 1] = L[2]; stuff[v * 3 + 2] = a.info[q * 2 + 1] / 255; id[v * 4] = code >> 4 & 7; w[v * 4] = 1;
  }
  for (let k = 0; k < count; k += 3) if (!box[src[k]]) idx.push(src[k], src[k + 1], src[k + 2]); const g = new THREE.BufferGeometry(), put = (k: string, d: any, s: number) => g.setAttribute(k, new THREE.BufferAttribute(d, s)); put('position', pos, 3); put('normal', nor, 3); put('tone', col, 3); put('stuff', stuff, 3); put('skinIndex', id, 4); put('skinWeight', w, 4); g.setIndex(idx); g.computeBoundingSphere(); return g;
}
export class Scooter {
  group = new THREE.Group(); bones = rig(4); body: THREE.SkinnedMesh; screen: Screen; material: THREE.Material; private sa = v3(META.steer.at); private sx = v3(META.steer.axis); private af = v3(META.axleF); private ar = v3(META.axleR); private X = new THREE.Vector3(1, 0, 0); tris = 0; private lods: THREE.BufferGeometry[] = [];
  constructor(private p: Packed, scene: THREE.Scene) {
    const m: any = new Near(), s = attribute('stuff', 'vec3'); m.colorNode = attribute('tone', 'vec3'); m.roughnessNode = s.x; m.metalnessNode = s.y; m.aoNode = s.z.mul(.7).add(float(.3)); m.name = 'own scooter'; this.material = m; this.body = skinned(this.lods[0] = build(p, 0), m, this.bones); this.body.name = 'scooter'; this.group.add(this.body); this.tris = this.body.geometry.index!.count / 3;
    const cast = skinned(this.lods[1] = build(p, 1), m, this.bones); cast.name = 'shadow of the scooter'; this.group.add(onlyShadow(cast, scene)); this.screen = new Screen(META.screen); this.group.add(this.screen.mesh);
  }
  /** The simpler model, for `low`. */ plain(on: boolean) { this.body.geometry = this.lods[on ? 1 : 0]; }
  /** Where the bar is now: everything held in the hands moves with this. */
  get bar() { return this.bones.bones[STEER].matrixWorld; }
  set(q: Pose) { const b = this.bones.bones, F = b[FRAME].matrixWorld.makeTranslation(0, q.dy, 0), S = b[STEER].matrixWorld; turn(S, this.sa, this.sx, -q.steer); const W = b[WF].matrixWorld; turn(W, this.af, this.X, q.roll); W.premultiply(S); S.premultiply(F); turn(b[WR].matrixWorld, this.ar, this.X, q.roll); this.screen.place(F); /* its frame is part of the body, not of the bar */ }
}
