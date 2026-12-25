/** The houses of a tile, in a worker. detail + cut: for close by. plain: for further off, and what casts the shadows. */
import type { Mesh, TileData } from '../../core/tile'; import { buildings } from '../../core/shapes'; import { Out } from './emit'; import { draw, stairs } from './blr'; import { tall } from './level'; import { split, square } from '../../core/parts';
const D = new Out(), K = new Out(), L = new Out(), N = new Out();
export function build(t: TileData, lod: 0 | 1): { detail: Mesh | null; cut: Mesh | null; plain: Mesh | null; n: number; stairs: Float32Array } | null {
  D.reset(); K.reset(); L.reset(); stairs.length = 0; let n = 0; /** A house stays whole: where its triangles end, and the square it stands in. */ const d: number[] = [], k: number[] = [], l: number[] = [];
  for (const b of buildings(t)) {
    if (tall(b)) continue; N.reset(); if (!draw(b, t, L, N, false)) continue; n++; if (!lod) draw(b, t, D, K, true);
    const v = L.v ? (L.v - 1) * 3 : 0, q = square(L.P[v], L.P[v + 2]); d.push(D.i, q); k.push(K.i, q); l.push(L.i, q);
  }
  if (!n) return null; const detail = D.done(), cut = K.done(), plain = L.done(); if (detail) split(detail, d); if (cut) split(cut, k); if (plain) split(plain, l); return { detail, cut, plain, n, stairs: Float32Array.from(stairs) };
}
