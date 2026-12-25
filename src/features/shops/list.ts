/** The shops of this area, one by one: records of public/a/<id>/shops/shops.bin (made by pipeline/x_shops.py). Real names where the open map knows them, plain ones elsewhere. No three.js in here. */
import { loadPacked } from '../../core/pack'; import { file } from '../../core/area';
/** Kinds of shop; the file brings the same list along. The last ones are no shops: the way upstairs, a name on a building, a shop to let, a cash machine. */
export const TRADES = ['', 'cafe', 'restaurant', 'bar', 'grocery', 'clothes', 'beauty', 'laundry', 'bakery', 'bank', 'books', 'general', 'pharmacy', 'hotel', 'bike', 'flowers', 'gym', 'clinic', 'phone', 'hardware', 'jewelry', 'home', 'school', 'optician', 'office', 'stairs', 'name', 'vacant', 'atm'];
/** wall: number of the wall in the building's outline; u0, u1: metres from its left end as seen from the street; name: "English|Kannada", x z: metres from the tile's corner. */
export interface Listed { b: number; wall: number; u0: number; u1: number; floor: number; trade: string; name: string; x: number; z: number }
const tiles = new Map<string, Listed[]>(), NONE: Listed[] = [];
/** Workers wait for this before their first tile. */
export const ready: Promise<void> = (async () => loadPacked(file('shops/shops.bin')))().then(({ meta, a }) => {
  const kinds: string[] = meta.trades; for (let r = 0; r < a.run.length; r += 4) { const l: Listed[] = []; for (let k = a.run[r + 2], e = k + a.run[r + 3]; k < e; k++) l.push({ b: a.b[k], wall: a.wall[k], u0: a.u0[k] / 100, u1: a.u1[k] / 100, floor: a.floor[k], trade: kinds[a.kind[k]], name: a.name[k] ? meta.names[a.name[k] - 1] : '', x: a.x[k] / 50, z: a.z[k] / 50 }); tiles.set(`${a.run[r]}_${a.run[r + 1]}`, l); }
}).catch(e => console.error('shops: no list', e));
export const listed = (i: number, j: number) => tiles.get(`${i}_${j}`) ?? NONE;
