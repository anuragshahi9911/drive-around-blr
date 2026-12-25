/** Heights that the houses and the shops have to agree on. */
import type { Building } from '../../core/shapes';
/** Uses of a building, as pipeline/s4_buildings.py counts them. */
export const HOUSE = 0, FLATS = 1, OFFICE = 2, SHOPS = 3, SCHOOL = 4, WORSHIP = 5, HOSPITAL = 6, HOTEL = 7, WORKS = 8, HUT = 9, MALL = 10, ROOF = 11;
/** The quarter's stamp on a house, as pipeline/locality.py counts them (LOOKS). */
export const BUILDER = 0, PETE = 1, BUNGALOW = 2, OLD = 3, DENSE = 4, VILLAGE = 5, FINE = 6;
/** Drawn by features/blocks; all the rest by features/houses. */
export const tall = (b: Building) => b.use === OFFICE || b.use === MALL || b.use === ROOF || b.kind === 10;
/** Parapet of a flat roof. */
export const parapet = (b: Building) => b.h > 5 ? .9 : b.h > 3.6 ? .45 : .12;
/** How high the ground floor of a building with shops is, metres above the highest pavement in front of it. */
export const shopHigh = (b: Building) => { const n = Math.max(1, b.levels || Math.round((b.h - .6) / 3.1)); return n < 2 ? Math.max(2.5, b.h - parapet(b) - .1) : Math.min(3.9, Math.max(3.05, (b.h - parapet(b)) / n + .3)); };
/** Floors of a building as the houses draw them: highest pavement before its main front (m: that front, plan.ts), top of the ground floor, height of the floors above, start of the parapet. */
export function storeys(b: Building, m: { x: number; z: number; ux: number; uz: number; len: number } | null, pave: (x: number, z: number) => number) { const gy = m ? pave(m.x + m.ux * m.len / 2 - m.uz * .4, m.z + m.uz * m.len / 2 + m.ux * .4) : (b.lo + b.hi) / 2 + .14, hi = m ? Math.max(gy, pave(m.x - m.uz * .5, m.z + m.ux * .5), pave(m.x + m.ux * m.len - m.uz * .5, m.z + m.uz * m.len + m.ux * .5)) : gy, n = Math.max(1, Math.min(40, b.levels || Math.round((b.h - .6) / 3.1))), roof = b.top - parapet(b), y1 = n === 1 ? Math.min(hi + shopHigh(b), roof) : hi + shopHigh(b); return { gy, hi, n, roof, y1, fh: n > 1 ? (roof - y1) / (n - 1) : 3 }; }
