/** Everything that stands on the pavements and hangs over the streets, except the scooters. Data: the tiles' p_* arrays plus public/furniture/city.bin (pipeline/x_furniture.py). See docs/furniture.md. */
import { file } from '../../core/area'; import * as THREE from 'three/webgpu'; import type { Ctx, Feature, Tile } from '../../core/types'; import type { Solid } from '../../core/world'; import { loadPacked } from '../../core/pack'; import { KERB, PATH, PLAZA, T, WALK } from '../../core/tile'; import { rnd } from '../../core/shapes';
import { tier } from '../../core/tiers'; import { bitmap } from '../../core/image'; import { Kit } from './kit'; import * as M from './models'; import { materials } from './material'; import { Sellers } from './folk'; import { across, turn, type Turn } from './signals';
export * from './signals';
const S = 16;
/** Each model with how far its fine, middle and coarse versions are used (metres), and in how many of them it throws a shadow. */
const cart = (make: (k: Kit) => void) => ({ make, far: [20, 60, 220], shadow: 2 });
const MODELS: Record<string, { make: (k: Kit) => void; far: number[]; shadow?: number }> = {
  pole: { make: M.pole, far: [26, 100, 620], shadow: 2 }, poleSteel: { make: M.poleSteel, far: [26, 100, 620], shadow: 2 }, poleArm: { make: M.poleArm, far: [26, 100, 460], shadow: 1 }, coil: { make: M.coil, far: [24, 110], shadow: 1 }, poleBox: { make: M.poleBox, far: [22, 110] }, transformer: { make: M.transformer, far: [26, 110, 420], shadow: 2 },
  lampTwin: { make: M.lampTwin, far: [36, 160, 900], shadow: 2 }, lampTall: { make: M.lampTall, far: [36, 160, 900], shadow: 2 }, parkLamp: { make: M.parkLamp, far: [30, 120, 500], shadow: 1 },
  signalPole: { make: M.signalPole, far: [30, 190], shadow: 1 }, signalTall: { make: M.signalTall, far: [40, 420], shadow: 1 }, signalArm: { make: M.signalArm, far: [40, 420], shadow: 1 }, signalHead: { make: M.signalHead, far: [32, 130, 520], shadow: 1 }, timer: { make: M.timer, far: [150, 260] }, pedHead: { make: M.pedHead, far: [26, 90, 190] },
  street: { make: M.street, far: [24, 190], shadow: 1 }, gantryLeg: { make: M.gantryLeg, far: [60, 600], shadow: 2 }, gantryBeam: { make: M.gantryBeam, far: [60, 260, 600], shadow: 2 }, gantrySign: { make: M.gantrySign, far: [700], shadow: 1 }, gantryArrow: { make: M.gantryArrow, far: [420] }, nopark: { make: M.noParking, far: [24, 150] }, poster: { make: M.poster, far: [110] },
  barricade: { make: M.barricade, far: [22, 190], shadow: 1 }, umbrella: { make: M.umbrella, far: [26, 260], shadow: 2 }, shelter: { make: M.shelter, far: [34, 300], shadow: 2 }, shelterName: { make: M.shelterName, far: [300] }, busPole: { make: M.busPole, far: [22, 190], shadow: 1 }, busName: { make: M.busName, far: [190] },
  bench: { make: M.bench, far: [20, 130], shadow: 1 }, postbox: { make: M.postbox, far: [20, 170], shadow: 1 }, bin: { make: M.bin, far: [20, 150], shadow: 1 }, rack: { make: M.rack, far: [22, 120], shadow: 1 }, cabinet: { make: M.cabinet, far: [22, 190], shadow: 1 }, fountain: { make: M.fountain, far: [18, 110] },
  garbage: { make: M.garbage, far: [16, 50, 170], shadow: 1 }, sand: { make: M.sand, far: [20, 210], shadow: 1 }, rubble: { make: M.rubble, far: [16, 50, 190], shadow: 1 }, bricks: { make: M.bricks, far: [18, 46, 210], shadow: 2 }, rings: { make: M.rings, far: [24, 190], shadow: 1 },
  unipole: { make: M.unipole, far: [50, 200, 1000], shadow: 2 }, uniFace: { make: M.uniFace, far: [1000] }, flex: { make: M.flex, far: [40, 330], shadow: 1 },
  coconut: cart(M.coconut), tea: cart(M.tea), chaat: cart(M.chaat), bajji: cart(M.bajji), fruit: cart(M.fruit), flowers: cart(M.flowers), istri: cart(M.istri), juice: cart(M.juice), cobbler: { make: M.cobbler, far: [18, 120], shadow: 1 }
};
const NAMES = Object.keys(MODELS), TALL = new Set(['pole', 'poleSteel', 'poleArm', 'lampTwin', 'lampTall', 'parkLamp', 'signalTall', 'signalArm', 'signalHead', 'gantryLeg', 'gantryBeam', 'gantrySign', 'unipole', 'uniFace']);
/** Fixed to something above the pavement. */ const HUNG = new Set(['signalHead', 'pedHead', 'timer', 'signalArm', 'poleArm', 'coil', 'poleBox', 'shelterName', 'busName', 'poster', 'gantryBeam', 'gantrySign', 'gantryArrow', 'uniFace']);
/** Cells of the sheet of pictures (pipeline/x_boards.py). */ const CELL: Record<string, number> = { ad: 0, flex: 24, poster: 40, police: 48, up: 50, danger: 53, bus: 54, nopark: 55, coconut: 56, tea: 57, chaat: 58, flowers: 59, fruit: 60, istri: 61, juice: 62, bajji: 63 };
/** What street boards are painted. */ const PAINT = [0xf4bf16, 0x1a4d98, 0x0b6a44];
interface Pool { name: string; mesh: THREE.Mesh; buf: THREE.InstancedInterleavedBuffer; n: number; geo: THREE.InstancedBufferGeometry }
interface Part { x: number; z: number; tall: boolean; lists: (Float32Array | undefined)[]; solids: Float32Array; halo: Float32Array }
let city: any, kinds: string[] = [], folk: Sellers, runs = new Map<string, Int32Array>(), mats: ReturnType<typeof materials>, pools: Pool[][] = [], parts = new Set<Part>(), root: THREE.Group, halo: THREE.Mesh, hbuf: THREE.InstancedInterleavedBuffer, strips: THREE.BufferGeometry[] = [];
const PI = Math.PI;

function pool(name: string, geo: THREE.BufferGeometry, mat: THREE.Material, size: number, shadow: boolean): Pool {
  const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const [k, a] of Object.entries(geo.attributes)) g.setAttribute(k, a as any); const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(size * S), S); buf.setUsage(THREE.StreamDrawUsage); for (let k = 0; k < 4; k++) g.setAttribute(`i${k}`, new THREE.InterleavedBufferAttribute(buf, 4, k * 4)); g.instanceCount = 0;
  const mesh = new THREE.Mesh(g, mat); mesh.name = `furniture ${name}`; mesh.frustumCulled = false; mesh.castShadow = shadow; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; mesh.visible = false; root.add(mesh); return { name, mesh, buf, n: 0, geo: g };
}
/** Makes room: a new buffer twice the size. */
function grow(p: Pool) { const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(p.buf.array.length * 2), S); (buf.array as Float32Array).set(p.buf.array as any); buf.setUsage(THREE.StreamDrawUsage); const g = new THREE.InstancedBufferGeometry(); g.index = p.geo.index; for (const k of ['position', 'normal', 'paint', 'kind', 'uv']) g.setAttribute(k, p.geo.attributes[k] as any); for (let k = 0; k < 4; k++) g.setAttribute(`i${k}`, new THREE.InterleavedBufferAttribute(buf, 4, k * 4)); p.buf = buf; p.geo = g; p.mesh.geometry = g; }

const tex = async (name: string, colour: boolean) => { const b = await bitmap(name === 'boards.webp' ? file('furniture/boards.webp') : new URL(`furniture/${name}`, document.baseURI).href); const t = new THREE.Texture(b as any); t.colorSpace = colour ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.flipY = false; t.anisotropy = 8; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; };

function assemble(t: Tile, ctx: Ctx) {
  const d = t.data, a = d.a, X0 = d.x0, Z0 = d.z0, near = t.lod === 0, L: number[][] = NAMES.map(() => []), solids: number[] = [], lamps: number[] = [], sellers: number[] = [], r = runs.get(`${t.i}_${t.j}`), base = r?.[2] ?? 0, known = !!r && r[3] === (a.p_kind?.length ?? 0), seedOf = (k: number) => t.i * 7919 + t.j * 104729 + k;
  const put = (m: string, x: number, y: number, z: number, yaw: number, o: { c?: number; cell?: number; sx?: number; sy?: number; sz?: number; seed?: number; turn?: Turn | null; lx?: number; lz?: number } = {}) => { if (!near && !TALL.has(m)) return; const c = o.c ?? 0xffffff, u = o.turn; L[ID.get(m)!].push(x, y, z, yaw, (c >> 16) / 255, (c >> 8 & 255) / 255, (c & 255) / 255, (o.cell ?? -1) + 1, o.sx ?? 1, o.sy ?? 1, o.sz ?? 1, HUNG.has(m) ? -1 - (o.seed ?? 0) : o.seed ?? 0, u ? u.cycle : o.lx ?? 0, u ? u.start : o.lz ?? 0, u ? u.green : 0, u ? u.clear : 0); };
  const shine = (x: number, y: number, z: number, size: number, warm: number) => lamps.push(x, y, z, size, 1, warm ? .62 : .8, warm ? .28 : .55, 0), G = ctx.graph;
  if (a.p_kind) for (let k = 0; k < a.p_kind.length; k++) {
    const kind = a.p_kind[k]; if (kind === 9 || (!near && kind !== 0 && kind !== 2)) continue; const x = X0 + a.p_pos[k * 2] / 50, z = Z0 + a.p_pos[k * 2 + 1] / 50, yaw = a.p_yaw[k] / 65536 * PI * 2, v = a.p_var[k], id = seedOf(k), s = rnd(id), y = d.height(x, z) + KERB, sx = Math.sin(yaw), cz = Math.cos(yaw);
    if (kind === 0) {
      const node = known ? city.v_node[base + k] : -1, edge = known ? city.v_edge[base + k] : -1, arm = known ? city.v_arm[base + k] / 10 : 0, go = known ? turn(node, edge, G) : null, over = known ? across(node, edge, G) : null, f = yaw + PI, tm = go ?? OFF;
      put(arm ? 'signalTall' : 'signalPole', x, y, z, f, { seed: s }); put('signalHead', x, y + 3.2, z, f, { turn: tm, seed: s }); put('timer', x, y + 4.02, z, f, { turn: tm, seed: s });
      if (arm) { put('signalArm', x, y, z, f, { sx: arm, seed: s }); const q = .94; put('signalHead', x + cz * arm * q, y + 5.45 + .3 * Math.sin(q * PI / 2), z - sx * arm * q, f, { turn: tm, seed: s + q }); put('timer', x + cz * (arm * q - .52), y + 5.72, z - sx * (arm * q - .52), f, { turn: tm, seed: s }); }
      put('pedHead', x, y + 2.35, z, Math.atan2(cz, -sx), { turn: over ?? OFF, seed: s });
    } else if (kind === 2) {
      if (v === 2) { put('lampTwin', x, y - KERB, z, yaw, { seed: s }); for (const q of [-1, 1]) shine(x + sx * 2.15 * q, y + 9.7, z + cz * 2.15 * q, 1.2, 0); continue; } if (v === 3) { put('lampTall', x, y, z, yaw, { seed: s }); shine(x + sx * 2.15, y + 9.8, z + cz * 2.15, 1.2, 0); continue; }
      const lx = (rnd(id, 3) - .5) * .022, lz = (rnd(id, 4) - .5) * .022, o = { seed: s, lx, lz }; put(rnd(id, 7) < .64 ? 'pole' : 'poleSteel', x, y, z, yaw, o);
      if (rnd(id, 8) < (v ? .9 : .66)) { put('poleArm', x, y, z, yaw, o); shine(x + sx * 1.72, y + 6.5, z + cz * 1.72, .95, rnd(id, 9) < .3 ? 1 : 0); }
      if (rnd(id, 10) < .55) put('coil', x, y + rnd(id, 11) * .5, z, yaw + (rnd(id, 12) < .5 ? 0 : PI / 2), o); if (rnd(id, 13) < .16) put('poleBox', x, y, z, yaw + PI, o);
    } else if (kind === 4) put('bench', x, y, z, yaw, { seed: s }); else if (kind === 5) put('postbox', x, y, z, yaw, { seed: s }); else if (kind === 6) put('bin', x, y, z, yaw, { seed: s });
    else if (kind === 7) {
      const ok = (lx: number, lz: number) => { const w = d.surface(x + lx * cz + lz * sx, z - lx * sx + lz * cz); return w === WALK || w === PLAZA || w === PATH; }, cell = known ? city.v_node[base + k] : -1, roof = known && city.v_style[base + k] === 2 && rnd(id, 1) < .8 && ok(-2.2, .1) && ok(2.2, .1);
      if (roof) { put('shelter', x, y, z, yaw, { cell: CELL.ad + (rnd(id, 2) * 12 | 0) * 2, seed: s }); put('shelterName', x, y, z, yaw, { cell, seed: s }); for (const q of [-2, 2]) solids.push(x + q * cz - 1.15 * sx, z - q * sx - 1.15 * cz, .12, x + q * cz + .15 * sx, z - q * sx + .15 * cz, .08); }
      else { const f = yaw + PI / 2 + (s - .5) * .1; put('busPole', x, y, z, f, { cell: CELL.bus, seed: s }); put('busName', x, y, z, f, { cell, seed: s }); }
    } else if (kind === 10) put('rack', x, y, z, yaw, { seed: s }); else if (kind === 11) put('cabinet', x, y, z, yaw, { seed: s, cell: CELL.danger }); else if (kind === 13) put('fountain', x, y, z, yaw, { seed: s });
  }
  if (r) for (let k = r[6]; k < r[6] + r[7]; k++) {
    const kind = kinds[city.q_k[k]], x = X0 + city.q_x[k] / 50, z = Z0 + city.q_z[k] / 50, yaw = city.q_yaw[k] / 65536 * PI * 2, v = city.q_v[k], cell = city.q_c[k], h = city.q_h[k] / 20, s = rnd(k, 9), y = d.height(x, z) + KERB, c = Math.cos(yaw), q = Math.sin(yaw), size = city.q_s[k] / 100, row = (R: number, ...X: number[]) => { if (near) for (const o of X) solids.push(x + c * o, z - q * o, R); };
    if (kind === 'gantry') { const w = v / 10; for (const o of [-w / 2, w / 2]) { put('gantryLeg', x + c * o, y - KERB, z - q * o, yaw, { seed: s }); row(.45, o); } put('gantryBeam', x, y - KERB, z, yaw, { sx: w, seed: s }); continue; }
    if (kind === 'gsign') { const n = h, w = Math.min(1, city.q_s[k] / 10 / (n * 3.45)), o = (v - (n - 1) / 2) * 3.45 * w; put('gantrySign', x + c * o, y - KERB, z - q * o, yaw, { sx: w, cell, seed: s }); put('gantryArrow', x + c * o, y - KERB, z - q * o, yaw, { cell: CELL.up, seed: s }); continue; }
    if (kind === 'unipole') { put('unipole', x, y, z, yaw, { seed: s }); put('uniFace', x, y, z, yaw, { cell: CELL.ad + (v >> 4) * 2, seed: s }); put('uniFace', x, y, z, yaw + PI, { cell: CELL.ad + (v & 15) * 2, seed: s }); row(.5, 0); continue; }
    if (!near) continue;
    if (kind === 'poster') { put('poster', x, y + h, z, yaw, { cell: CELL.poster + v, seed: s, sx: .8 + s * .3, sy: .8 + s * .3 }); continue; }
    if (kind === 'street') { put('street', x, y, z, yaw, { cell, c: PAINT[v], seed: s }); row(.06, -.56, .56); } else if (kind === 'flex') { put('flex', x, y, z, yaw, { cell: CELL.flex + v * 2, seed: s }); row(.06, -1.5, 1.5); } else if (kind === 'barricade') { put('barricade', x, y - (v & 1 ? .0 : 0), z, yaw, { cell: CELL.police, seed: s }); row(.2, -.5, 0, .5); }
    else if (kind === 'transformer') { put('transformer', x, y, z, yaw, { cell: CELL.danger, seed: s }); row(.8, -.85, .85); } else if (kind === 'umbrella') { put(kind, x, y, z, yaw, { seed: s }); row(.6, 0); } else if (kind === 'nopark') { put(kind, x, y, z, yaw, { cell: CELL.nopark, seed: s }); row(.05, 0); }
    else if (CELL[kind] !== undefined || kind === 'cobbler') { put(kind, x, y, z, yaw, { cell: CELL[kind] ?? -1, seed: s }); row(.5, -.5, .5); if (kind !== 'cobbler') sellers.push(x - q * (kind === 'tea' ? .2 : .78) + c * (s - .5) * .7, z - c * (kind === 'tea' ? .2 : .78) - q * (s - .5) * .7, yaw); if (rnd(k, 3) < .8) shine(x, y + 1.95, z, .4, 1); }
    else if (ID.has(kind)) { put(kind, x, y - .02, z, yaw, { seed: s, sx: size, sy: size, sz: size }); row(kind === 'garbage' ? .3 : .6 * size, 0); }
  }
  return { L, solids, lamps, sellers, run: r };
}
const ID = new Map(NAMES.map((n, k) => [n, k])), OFF: Turn = { cycle: 90, start: 0, green: 30, cross: 12, clear: 6 };

/** Ribbons for the wires of a tile: [straight, sagging]. */
function wires(r: Int32Array, X0: number, Z0: number) {
  const A: number[][] = [[], []], add = (h: number, ax: number, ay: number, az: number, bx: number, by: number, bz: number, d: number, sag: number, tone: number) => { A[h].push(ax, ay, az, Math.round(sag * 100) + d, bx, by, bz, tone); };
  for (let k = r[4]; k < r[4] + r[5]; k++) {
    const t = city.w_t[k], ax = X0 + city.w_ax[k] / 50, az = Z0 + city.w_az[k] / 50, ay = city.w_ay[k] / 50, dx = city.w_bx[k] / 50, dz = city.w_bz[k] / 50, bx = ax + dx, bz = az + dz, by = ay + city.w_by[k] / 50, l = Math.hypot(dx, dz) || 1;
    if (t === 0) { // four bare lines on the V, one insulated below, then what the cable companies hung: some tight, some down to where a bus could take them along
      const nx = -dz / l, nz = dx / l, w = l * l / 1150, n = 3 + (rnd(k, 1) * 5 | 0); for (const o of [-.6, -.3, .3, .6]) { const h = 7.08 + Math.abs(o) * .55; add(1, ax + nx * o, ay + h, az + nz * o, bx + nx * o, by + h, bz + nz * o, .012, w * (.62 + rnd(k, o * 10 + 20) * .2), .35); } add(1, ax + nx * .12, ay + 6.66, az + nz * .12, bx + nx * .12, by + 6.66, bz + nz * .12, .028, w * .85, 0);
      for (let i = 0; i < n; i++) { const h0 = 5.15 + rnd(k, i + 30) * .85, h1 = 5.15 + rnd(k, i + 40) * .85, o = (rnd(k, i + 50) - .5) * .36; add(1, ax + nx * o, ay + h0, az + nz * o, bx + nx * o, by + h1, bz + nz * o, i ? .009 + rnd(k, i + 60) * .012 : .038, w * (.5 + rnd(k, i + 70) ** 2 * 1.9), 0); }
      if (rnd(k, 2) < .3 && l > 12) { const f = .25 + rnd(k, 3) * .5, mx = ax + dx * f, mz = az + dz * f, my = (ay + (by - ay) * f) + 5.5 - w * 3.2 * f * (1 - f); add(1, mx, my, mz, mx + dx / l * .9, my - .05, mz + dz / l * .9, .012, .75, 0); add(1, mx - dx / l * .1, my, mz, mx + dx / l * .7, my, mz + dz / l * .7, .012, .55, 0); }
    } else if (t === 3) for (const o of [-.3, 0, .3]) add(1, ax + o, ay, az, bx + o * .3, by - Math.abs(o), bz, .022, .35, 0);
    else { add(1, ax, ay, az, bx, by, bz, .010 + rnd(k, 1) * .010, Math.min(1.1, l * (.02 + rnd(k, 2) * .07)), 0); if (rnd(k, 3) < .35) add(1, ax, ay - .2, az, bx, by - .1, bz, .009, Math.min(1.3, l * .1), 0); }
  }
  return A;
}
function strip(n: number) { const p: number[] = [], ix: number[] = []; for (let k = 0; k <= n; k++) { p.push(k / n, -1, 0, k / n, 1, 0); if (k < n) ix.push(k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 2, k * 2 + 1, k * 2 + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g; }
function copies(shape: THREE.BufferGeometry, data: number[], a: string, b: string, mat: THREE.Material, name: string, order: number) {
  const g = new THREE.InstancedBufferGeometry(); g.index = shape.index!.clone(); g.setAttribute('position', shape.attributes.position.clone()); const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(data), 8); g.setAttribute(a, new THREE.InterleavedBufferAttribute(buf, 4, 0)); g.setAttribute(b, new THREE.InterleavedBufferAttribute(buf, 4, 4)); g.instanceCount = data.length / 8;
  const bb = new THREE.Box3(), v = new THREE.Vector3(); for (let k = 0; k < data.length; k += 8) { bb.expandByPoint(v.set(data[k], data[k + 1], data[k + 2])); if (a === 'wa') bb.expandByPoint(v.set(data[k + 4], data[k + 5], data[k + 6])); } bb.expandByScalar(1); g.boundingBox = bb; g.boundingSphere = bb.getBoundingSphere(new THREE.Sphere()); const m = new THREE.Mesh(g, mat); m.name = name; m.renderOrder = order; m.matrixAutoUpdate = false; return m;
}

// --- which copies are drawn, and how finely: looked at again when the eye has moved a few metres or turned a few degrees
const last = { x: 1e9, y: 0, z: 0, fx: 0, fz: 0, n: -1 }; let stale = true, haloN = 0; export const stats = { shown: 0, ms: 0, culls: 0 };
function choose(ctx: Ctx) {
  const c = ctx.camera, e = c.matrixWorld.elements, x = e[12], y = e[13], z = e[14], l = Math.hypot(e[8], e[10]) || 1, fx = -e[8] / l, fz = -e[10] / l; const moved = Math.hypot(x - last.x, (y - last.y) * .5, z - last.z), level = Math.abs(e[9]) < .82; if (!stale && moved < 3 + Math.max(0, y - 200) * .02 && fx * last.fx + fz * last.fz > .9945) return;
  const t0 = performance.now(); stale = false; last.x = x; last.y = y; last.z = z; last.fx = fx; last.fz = fz; for (const p of pools) for (const q of p) q.n = 0; haloN = 0; const half = Math.atan(Math.tan(c.fov * PI / 360) * c.aspect) + .22, cs = Math.cos(Math.min(half, PI * .9)), k = tier(ctx).things, night = (ctx.u as any).night?.value > .02; let shown = 0;
  for (const p of parts) {
    const px = Math.max(p.x - x, 0, x - p.x - T), pz = Math.max(p.z - z, 0, z - p.z - T), off = Math.hypot(px, pz); if (off > 1000) continue; if (off > 60 && level) { const mx = p.x + 128 - x, mz = p.z + 128 - z, m = Math.hypot(mx, mz); if ((mx * fx + mz * fz) / m < cs - 190 / m) continue; }
    for (let m = 0; m < p.lists.length; m++) {
      const a = p.lists[m]; if (!a) continue; const def = MODELS[NAMES[m]], far = def.far, n = far.length, end = far[n - 1] * k; if (off > end) continue; const o = pools[m];
      for (let i = 0; i < a.length; i += S) {
        const dx = a[i] - x, dy = a[i + 1] - y, dz = a[i + 2] - z, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d > end || (level && d > 42 && dx * fx + dz * fz < cs * Math.hypot(dx, dz))) continue; let q = 0; while (d > far[q] * k) q++; const w = o[q]; if ((w.n + 1) * S > w.buf.array.length) grow(w); const b = w.buf.array as Float32Array; let j = w.n++ * S; for (let s = 0; s < S; s++) b[j++] = a[i + s]; shown++;
      }
    }
    if (night) { const a = p.halo, b = hbuf.array as Float32Array; for (let i = 0; i < a.length && haloN * 8 < b.length; i += 8) { const dx = a[i] - x, dz = a[i + 2] - z; if (level && dx * fx + dz * fz < cs * Math.hypot(dx, dz) - 4) continue; let j = haloN++ * 8; for (let s = 0; s < 8; s++) b[j++] = a[i + s]; } }
  }
  for (const p of pools) for (const q of p) { q.mesh.visible = q.n > 0; q.geo.instanceCount = q.n; if (q.n) { q.buf.clearUpdateRanges(); q.buf.addUpdateRange(0, q.n * S); q.buf.needsUpdate = true; } }
  halo.visible = night && haloN > 0; (halo.geometry as THREE.InstancedBufferGeometry).instanceCount = haloN; if (haloN) { hbuf.clearUpdateRanges(); hbuf.addUpdateRange(0, haloN * 8); hbuf.needsUpdate = true; } stats.shown = shown; stats.ms = performance.now() - t0; stats.culls++;
}

// --- things to bump into: the few poles and meters of our own next to the rider
const solid: Solid[] = Array.from({ length: 32 }, () => ({ x: 1e9, z: 1e9, r: 0, kind: 'pole' })), at = { x: 1e9, z: 1e9 };
function bump(ctx: Ctx) { const { x, z } = ctx.ride; if (Math.hypot(x - at.x, z - at.z) < 2.5) return; at.x = x; at.z = z; let n = 0; for (const p of parts) { if (x < p.x - 9 || z < p.z - 9 || x > p.x + T + 9 || z > p.z + T + 9) continue; const a = p.solids; for (let k = 0; k < a.length && n < solid.length; k += 3) if (Math.abs(a[k] - x) < 8 && Math.abs(a[k + 1] - z) < 8) { const s = solid[n++]; s.x = a[k]; s.z = a[k + 1]; s.r = a[k + 2]; ctx.world.moving.add(s); } } for (let k = n; k < solid.length; k++) if (ctx.world.moving.delete(solid[k])) solid[k].x = 1e9; }

export const feature: Feature = {
  name: 'furniture',
  async init(ctx) {
    root = new THREE.Group(); root.name = 'furniture'; ctx.scene.add(root);
    const [c, letters, decals] = await Promise.all([loadPacked(file('furniture/city.bin')), tex('boards.webp', false), tex('decals.webp', true)]); city = c.a; kinds = c.meta.kinds; folk = new Sellers(ctx); for (let k = 0; k < city.run.length; k += 10) runs.set(`${city.run[k]}_${city.run[k + 1]}`, city.run.subarray(k, k + 10));
    mats = materials(ctx, decals, letters, c.meta.rows); strips = [strip(1), strip(9)]; (ctx as any).warm.early(copies(strips[0], [0, 0, 0, 0, 0, 0, 0, 0], 'wa', 'wb', mats.wire, 'furniture wires', 4));
    pools = NAMES.map(n => { const m = MODELS[n]; return m.far.map((_, q) => { const k = new Kit(m.far.length === 2 && q === 1 ? 1 : q); m.make(k); const p = pool(`${n} ${q}`, k.done(), mats.solid, 64, q < (m.shadow ?? 0)); return p; }); });
    { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); hbuf = new THREE.InstancedInterleavedBuffer(new Float32Array(8 * 6000), 8); hbuf.setUsage(THREE.StreamDrawUsage); g.setAttribute('h0', new THREE.InterleavedBufferAttribute(hbuf, 4, 0)); g.setAttribute('h1', new THREE.InterleavedBufferAttribute(hbuf, 4, 4)); g.instanceCount = 0; halo = new THREE.Mesh(g, mats.halo); halo.name = 'furniture halos'; halo.frustumCulled = false; halo.visible = false; halo.renderOrder = 6; root.add(halo); }
    ctx.on('light', () => { stale = true; }); ctx.on('quality', () => { stale = true; }); (feature as any).stats = stats; (feature as any).mats = mats; (feature as any).pools = pools; (feature as any).parts = parts; (feature as any).names = NAMES;
  },
  tile(t, ctx) {
    if (!city) return; const { L, solids, lamps, sellers, run } = assemble(t, ctx), key = `${t.i}_${t.j}_${t.lod}`, p: Part = { x: t.data.x0, z: t.data.z0, tall: t.lod === 1, lists: L.map(l => l.length ? new Float32Array(l) : undefined), solids: new Float32Array(solids), halo: new Float32Array(lamps) }; parts.add(p); stale = true; at.x = 1e9; if (sellers.length) folk.add(key, sellers);
    let g: THREE.Group | undefined; if (t.lod === 0) { g = new THREE.Group(); if (run) wires(run, t.data.x0, t.data.z0).forEach((a, k) => { if (a.length) g!.add(copies(strips[k], a, 'wa', 'wb', mats.wire, 'furniture wires', 4)); }); }
    return { object: g, dispose() { parts.delete(p); if (sellers.length) folk.remove(key); stale = true; at.x = 1e9; g?.traverse((o: any) => o.geometry?.dispose()); } };
  },
  frame(dt, ctx) { if (!city) return; choose(ctx); folk.frame(dt, tier(ctx).twice ? 10 : 5); },
  step(_, ctx) { if (city) bump(ctx); }
};
