/** Clothes of Bengaluru. The figures came in hooded jumpers, padded waistcoats and winter coats; here they get another body from the neck down, put together from parts of others: shirts and trousers, office wear, a checked shirt, a kameez over a salwar, a plain blouse under the saree. A head keeps its own part of the picture; all share one skeleton, so only lists of corners are new, no vertices.
 *  `name~` is what somebody has on under a saree. */
import type { Figure } from './gpu';
/** Which triangles of the body: down to the hips, the legs below the skirt, shins and feet, the arms, everything but the arms. */
type Bit = 'all' | 'top' | 'legs' | 'feet' | 'arms' | 'trunk' | 'below'; type Dress = [figure: string, bit: Bit][];
const PLAIN: Dress = [['Male_Adult_14', 'all']], ROLLED: Dress = [['Male_Adult_14', 'trunk'], ['Male_Adult_20', 'arms']], POCKETS: Dress = [['Wood_Male_01', 'all']], POCKETS2: Dress = [['Wood_Male_01', 'trunk'], ['Male_Adult_20', 'arms']], TIE: Dress = [['Business_Male_07', 'all']], CHECKS: Dress = [['Delivery_Male_01', 'top'], ['Wood_Male_01', 'below']];
/** The kameez without its skirt, for saree.ts to fit one round it. */ export const BARE: Dress = [['Sports_Female_02', 'top'], ['Female_Adult_09', 'legs']];
const KAMEEZ: Dress = [...BARE, ['kameez+kurta', 'all']], TOP: Dress = [['Sports_Female_02', 'top'], ['Female_Adult_05', 'below']], BLOUSE: Dress = [['Sports_Female_02', 'top'], ['Female_Adult_09', 'feet']];
export const DRESSES: Record<string, Dress> = {
  Male_Adult_03: PLAIN, Male_Adult_04: POCKETS, Male_Adult_05: PLAIN, Male_Adult_07: CHECKS, Male_Adult_10: ROLLED, Male_Adult_12: POCKETS2, Male_Adult_18: ROLLED, Male_Adult_20: ROLLED, Male_Adult_14: PLAIN, Business_Male_07: TIE, Wood_Male_01: POCKETS2, Delivery_Male_01: CHECKS,
  Female_Adult_04: KAMEEZ, Female_Adult_07: KAMEEZ, Female_Adult_09: KAMEEZ, Female_Adult_13: KAMEEZ, Female_Adult_14: KAMEEZ, Business_Female_02: KAMEEZ, Female_Adult_05: TOP, Sports_Female_02: TOP },
  /** What the saree is fitted round. */ FIT: Dress = [['Sports_Female_02', 'all']], BLOUSES: Record<string, Dress> = Object.fromEntries(['Female_Adult_04', 'Female_Adult_07', 'Female_Adult_09', 'Female_Adult_13', 'Female_Adult_14'].map(n => [n, BLOUSE]));
/** The picture is made of tiles of 1024 by 640 points: the body to the left, the head (with neck, hair and beard) from 640 on. */ const HEAD = 640 / 1024, TILES = 4;
/** Part of a vertex whose skin is that of the body's owner, not of the head's (gpu.ts makes up for it). */ export const LENT = 13;
/** Metres above the ground: where a top ends (hidden by a skirt or tucked in), where the legs below a kameez begin. */ const HIP = .9, SHIN = .7, FOOT = .24;
/** V: twelve numbers a vertex as gpu.ts lays them out; I: corners, counted from the first vertex of their mesh; i1: where the free end of the lists is. `was`: the meshes as they came. Returns more corners, counted from vertex 0. */
export function wardrobe(figures: Record<string, Figure>, was: Record<string, number[][]>, V: Float32Array, I: Float32Array, i1: number, dresses: Record<string, Dress>, mark = ''): number[] {
  const out: number[] = [], S = (v: number) => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, light = (f: Figure) => { const s = f.own.skin ?? [.5, .5, .5]; return S(s[0]) * .3 + S(s[1]) * .6 + S(s[2]) * .1; };
  const lent = new Set<number>(), arm = (o: number) => { const b = V[o + 3] % 64; return b >= 8 && b <= 11 || b >= 18 && b <= 21; }, plain = (o: number) => (V[o + 11] & 15) % LENT === 0, head = (o: number) => (V[o + 8] * TILES) % 1 >= HEAD;
  for (const [name, dress] of Object.entries(dresses)) {
    const f = figures[name] ?? { ...figures[dress[0][0]], name }, from = figures[dress[0][0]], low = figures[dress[1]?.[0]] ?? from, face = !!was[name]; if (!from || !f) continue; const lod: number[][] = [];
    for (let l = 0; l < 3; l++) {
      const i0 = i1 + out.length, take = (n: string, test: (a: number, b: number, c: number) => boolean, lend: boolean) => { const t = (was[n] ?? figures[n].lod)[l]; for (let k = t[4]; k < t[4] + t[5]; k += 3) { const a = I[k] + t[2], b = I[k + 1] + t[2], c = I[k + 2] + t[2]; if (!test(a * 12, b * 12, c * 12)) continue; out.push(a, b, c); if (lend) { lent.add(a); lent.add(b); lent.add(c); } } };
      if (face) take(name, a => !plain(a) || head(a), false);
      for (const [n, bit] of dress) take(n, (a, b, c) => { if (!plain(a) || head(a)) return false; const lo = Math.min(V[a + 1], V[b + 1], V[c + 1]), hi = Math.max(V[a + 1], V[b + 1], V[c + 1]), any = arm(a) || arm(b) || arm(c), every = arm(a) && arm(b) && arm(c); return bit === 'all' ? true : bit === 'top' ? lo > HIP || any : bit === 'below' ? lo <= HIP + .09 && !any : bit === 'legs' ? hi < SHIN && !any : bit === 'feet' ? hi < FOOT : bit === 'arms' ? any : !every; }, true);
      lod[l] = [0, l, 0, 0, i0, i1 + out.length - i0];
    }
    const o = from.own, p = low.own; figures[name + mark] = { ...f, name: name + mark, lod, own: { ...f.own, top: o.top, top_gain: o.top_gain, bottom: p.bottom, bottom_gain: p.bottom_gain, lent: light(f) / Math.max(.02, light(figures[dress.find(d => d[1] === 'arms')?.[0] ?? dress[0][0]] ?? from)) } };
  }
  for (const v of lent) if ((V[v * 12 + 11] & 15) === 0) V[v * 12 + 11] += LENT; return out;
}
