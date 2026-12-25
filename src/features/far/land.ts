/** Hills: squares of 32 x 32 cells, finer close by, all drawn in one go; the vertex shader reads the heights. Squares of one size melt into the next size with distance (after Strugar's CDLOD), so nothing jumps. */
import * as THREE from 'three/webgpu'; import * as TSL from 'three/tsl'; import type { Packed } from '../../core/pack'; import { type Mask, pull, W, D, I0, J0 } from './shared'; import type { Unseen } from '../../core/unseen'; import * as shared from '../../core/uniform';
const { Fn, If, Discard, attribute, varyingProperty, vec2, vec3, vec4, float, texture, positionLocal, cameraPosition, mix, max, abs, clamp, transformNormalToView, length, fract, select } = TSL as any;
/** half side and spacing of the three nested squares of heights */
export const LAYERS = [[8192, 16], [16384, 32], [65536, 128]] as const; const N = 1024, CELLS = 32, FINE = 512, MAX = 700;
export interface Land { mesh: THREE.Mesh; /** A square is cut in four when it lies nearer than so many times half its side. */ fine: any; cells(n: 1 | 2): void; frame(cam: THREE.PerspectiveCamera, unseen?: Unseen): void; height(x: number, z: number): number; h: THREE.DataArrayTexture; nor: THREE.DataArrayTexture; nodes: number }
export function land(hills: Packed, city: THREE.Texture, bay: THREE.Texture, shore: THREE.Texture, mask: Mask, night?: any): Land {
  const { q, dq } = hills.meta, H: Float32Array[] = [], half = new Uint16Array(N * N * 3), nd = new Uint8Array(N * N * 4 * 3);
  for (let l = 0; l < 3; l++) {
    const a = hills.a[`h${l}`] as Int16Array, d = hills.a[`d${l}`] as Int8Array, h = new Float32Array(N * N), lo = -800, tab = new Uint16Array(16000); for (let k = 0; k < tab.length; k++) tab[k] = THREE.DataUtils.toHalfFloat((k + lo) / q[l]); const s = LAYERS[l][1], o = l * N * N;
    for (let r = 0, k = 0; r < N; r++) { let v = 0, e = 0; for (let c = 0; c < N; c++, k++) { v += a[k]; e += d[k]; h[k] = v / q[l]; half[o + k] = tab[v - lo]; nd[(o + k) * 4 + 2] = Math.max(0, Math.min(255, e * 2 + 128)); } }
    for (let r = 0, k = 0; r < N; r++) for (let c = 0; c < N; c++, k++) { const x = (h[k + (c < N - 1 ? 1 : 0)] - h[k - (c ? 1 : 0)]) / (2 * s), z = (h[k + (r < N - 1 ? N : 0)] - h[k - (r ? N : 0)]) / (2 * s), m = 1 / Math.sqrt(1 + x * x + z * z), p = (o + k) * 4; nd[p] = 127.5 - x * m * 127.5; nd[p + 1] = 127.5 - z * m * 127.5; nd[p + 3] = 255; }
    H.push(h);
  }
  const ht = new THREE.DataArrayTexture(half, N, N, 3); ht.format = THREE.RedFormat; ht.type = THREE.HalfFloatType; const nt = new THREE.DataArrayTexture(nd, N, N, 3); nt.format = THREE.RGBAFormat; nt.type = THREE.UnsignedByteType; for (const t of [ht, nt]) { t.magFilter = t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.generateMipmaps = false; t.userData.still = true; t.needsUpdate = true; }
  const height = (x: number, z: number) => { const m = Math.max(Math.abs(x), Math.abs(z)), l = m < 8190 ? 0 : m < 16380 ? 1 : 2, [a, s] = LAYERS[l], u = Math.min(N - 1.01, Math.max(0, (x + a) / s)), v = Math.min(N - 1.01, Math.max(0, (z + a) / s)), c = u | 0, r = v | 0, f = u - c, g = v - r, k = r * N + c, h = H[l]; return (h[k] * (1 - f) + h[k + 1] * f) * (1 - g) + (h[k + N] * (1 - f) + h[k + N + 1] * f) * g; };
  // which 512 m squares hold any land, and how high it is
  const top: Float32Array[] = LAYERS.map(([a, s], l) => { const c = 2 * a / s / CELLS, t = new Float32Array(c * c).fill(-999); for (let r = 0; r < N; r++) for (let q = 0; q < N; q++) { const h = H[l][r * N + q]; for (const i of [q, Math.max(0, q - 1)]) for (const j of [r, Math.max(0, r - 1)]) { const k = (j / CELLS | 0) * c + (i / CELLS | 0); if (h > t[k]) t[k] = h; } } return t; });
  const geo = new THREE.InstancedBufferGeometry(), P = new Float32Array((CELLS + 1) ** 2 * 3), I = new Uint16Array(CELLS * CELLS * 6); for (let r = 0, k = 0; r <= CELLS; r++) for (let c = 0; c <= CELLS; c++, k++) { P[k * 3] = c; P[k * 3 + 2] = r; } for (let r = 0, o = 0; r < CELLS; r++) for (let c = 0; c < CELLS; c++, o += 6) { const k = r * (CELLS + 1) + c; (r + c) & 1 ? I.set([k, k + CELLS + 1, k + 1, k + 1, k + CELLS + 1, k + CELLS + 2], o) : I.set([k, k + CELLS + 1, k + CELLS + 2, k, k + CELLS + 2, k + 1], o); }
  // after them the same square with every other line left out: a quarter of the triangles (cells(2))
  const I2 = new Uint16Array(I.length * 1.25); I2.set(I); for (let r = 0, o = I.length; r < CELLS; r += 2) for (let c = 0; c < CELLS; c += 2, o += 6) { const w = CELLS + 1, k = r * w + c, a = k + 2 * w; (r + c) & 2 ? I2.set([k, a, k + 2, k + 2, a, a + 2], o) : I2.set([k, a, a + 2, k, a + 2, k + 2], o); }
  geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setIndex(new THREE.BufferAttribute(I2, 1)); geo.setDrawRange(0, I.length); const skip = shared.uniform(2), cells = (n: 1 | 2) => { skip.value = n * 2; geo.setDrawRange(n === 1 ? 0 : I.length, n === 1 ? I.length : I.length / 4); }; const at = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); at.setUsage(THREE.StreamDrawUsage); geo.setAttribute('node', at); geo.instanceCount = 0;
  const fine = shared.uniform(5), V = varyingProperty('vec4', 'vLand'), mat = new THREE.MeshStandardNodeMaterial({ roughness: 1, metalness: 0 }), A = attribute('node', 'vec4'), uvOf = (p: any, l: any) => { const a = select(l.lessThan(.5), vec2(8192, 16), select(l.lessThan(1.5), vec2(16384, 32), vec2(65536, 128))); return p.add(a.x).div(a.y).add(.5).div(N); }, hOf = (p: any, l: any) => texture(ht, uvOf(p, l)).depth(l.toInt()).level(0).r;
  mat.positionNode = Fn(() => {
    const g = positionLocal.xz, s = A.z.toVar(), l = A.w.toVar(), p = A.xy.add(g.mul(s)).toVar(), eye = cameraPosition, far = s.mul(CELLS).mul(fine).toVar(), d = length(vec3(p.x, hOf(p, l), p.y).sub(eye)), k = clamp(d.div(far).sub(.72).div(.24), 0, 1);
    p.subAssign(fract(g.div(skip)).mul(skip).mul(s).mul(k)); const m = max(abs(p.x), abs(p.y)), e = select(l.lessThan(.5).and(m.greaterThan(8191)), float(1), select(l.lessThan(1.5).and(m.greaterThan(16383)), float(2), l)); V.assign(vec4(p, l, d)); return pull(vec3(p.x, hOf(p, e), p.y));
  })();
  const lay = V.z.add(.5).floor(), t = texture(nt, uvOf(V.xy, lay)).depth(lay.toInt()).level(0), nx = t.xy.mul(255 / 127.5).sub(1), n = vec3(nx.x, max(float(1).sub(nx.dot(nx)), .01).sqrt(), nx.y);
  mat.colorNode = Fn(() => {
    const p = V.xy, l = V.z, near = l.lessThan(.5); const a = texture(city, p.add(8192).div(16384)), b = texture(bay, select(l.lessThan(1.5), p.add(16384).div(32768).mul(vec2(1, .5)), p.add(65536).div(131072).mul(vec2(1, .5)).add(vec2(0, .5))));
    If(select(near, texture(shore, p.add(8192).div(16384)).level(0).r, t.z).greaterThan(.504).or(mask.inside(p, 7).greaterThan(.5)), () => { Discard(); });
    const c = select(near, a.rgb, b.rgb);
    return c;
  })();
  mat.normalNode = transformNormalToView(n);
  mat.roughnessNode = select(V.z.lessThan(.5), mix(float(.16), float(1), texture(shore, V.xy.add(8192).div(16384)).level(0).a.mul(2).sub(1).clamp(0, 1)), float(1));       // lakes shine
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.name = 'far land'; mesh.receiveShadow = false;
  const F = new THREE.Frustum(), M = new THREE.Matrix4(), box = new THREE.Box3(), arr = at.array as Float32Array; let n2 = 0, hidden: Unseen | undefined; const eye = new THREE.Vector3(), out: Land = { mesh, fine, cells, height, h: ht, nor: nt, nodes: 0, frame };
  const full = (x: number, z: number, s: number) => { for (let i = Math.floor(x / 256); i < (x + s) / 256; i++) for (let j = Math.floor(z / 256); j < (z + s) / 256; j++) if (!mask.has(i, j)) return false; return true; };
  function visit(x: number, z: number, s: number) {
    const m = Math.max(Math.abs(x + s / 2), Math.abs(z + s / 2)), l = m < 8192 ? 0 : m < 16384 ? 1 : 2, [a, st] = LAYERS[l], whole = l === 0 ? s <= 8192 : l === 1 ? s <= 8192 : s <= 32768 && !(Math.min(Math.abs(x), Math.abs(x + s)) < 16384 && Math.min(Math.abs(z), Math.abs(z + s)) < 16384 && s > 16384), c = st * CELLS; let hi = -999; if (whole) { const t = top[l], w = 2 * a / c; for (let i = Math.floor((x + a) / c); i < (x + s + a) / c; i++) for (let j = Math.floor((z + a) / c); j < (z + s + a) / c; j++) if (t[j * w + i] > hi) hi = t[j * w + i]; if (hi < -900) return; } else hi = 1200;
    box.min.set(x, -110, z); box.max.set(x + s, hi, z + s); const d = box.distanceToPoint(eye); if (d < 36000 && !F.intersectsBox(box) || whole && hidden?.behind(x, z, x + s, z + s, hi)) return;
    if (s > c && (!whole || d < s / 2 * fine.value)) { const e = s / 2; visit(x, z, e); visit(x + e, z, e); visit(x, z + e, e); visit(x + e, z + e, e); return; }
    if (d < 1500 && l === 0 && full(x, z, s) || n2 >= MAX) return; arr[n2 * 4] = x; arr[n2 * 4 + 1] = z; arr[n2 * 4 + 2] = s / CELLS; arr[n2 * 4 + 3] = l; n2++;
  }
  function frame(cam: THREE.PerspectiveCamera, unseen?: Unseen) { hidden = unseen; cam.updateMatrixWorld(); F.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), (cam as any).coordinateSystem, (cam as any).reversedDepth); eye.copy(cam.position); n2 = 0; visit(-65536, -65536, 131072); geo.instanceCount = n2; out.nodes = n2; at.clearUpdateRanges(); at.addUpdateRange(0, n2 * 4); at.needsUpdate = true; }
  return out;
}
