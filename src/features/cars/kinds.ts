/** The fleet: which bodies there are, how common they are at the kerb and in traffic, and the colours Bengaluru drives in. No three.js in here: workers read it too. */
import sizes from './sizes.json';
export interface Kind { id: string; len: number; wide: number; high: number; front: number; rear: number; track: number; r: number; /** Share at the kerb, share in traffic. */ kerb: number; road: number; /** Which list of colours. */ coat: 'mixed' | 'work' | 'goods' | 'auto' | 'bus' | 'coach';
  /** Middles of the doors for passengers, metres ahead of the car's own middle, front door first; all on its right side (the kerb), at x = -wide / 2. [] = none that open. A stop is served well when doors[0] stands at the sign. */ doors: number[]; /** Height of the floor one steps up to, metres. */ floor: number }
const SHARE: Record<string, [number, number, Kind['coat']]> = { hatch: [17, 11, 'mixed'], tall: [12, 8, 'mixed'], compact: [11, 10, 'mixed'], sedan: [8, 7, 'mixed'], electric: [2, 2.5, 'mixed'], cuv: [13, 10, 'mixed'], suv: [8, 7, 'mixed'], muv: [7, 8, 'mixed'], traveller: [1.2, 2, 'work'], truck: [.5, 2, 'goods'], auto: [13, 25, 'auto'], ape: [2, 2.5, 'goods'], ace: [2.4, 3.4, 'goods'], tanker: [.3, 2.2, 'goods'], bus: [0, 0, 'bus'], coach: [0, 0, 'coach'] };
const DOORS: Record<string, [number[], number]> = { bus: [[4.47, -1.74], .36], coach: [[5.02], .40] };
export const KINDS: Kind[] = sizes.map(s => ({ ...s, kerb: SHARE[s.id][0], road: SHARE[s.id][1], coat: SHARE[s.id][2], doors: DOORS[s.id]?.[0] ?? [], floor: DOORS[s.id]?.[1] ?? 0 }));
/** ROBO: taxi without a driver, COACH: tech shuttle; -1 while the body is not there. Both have share 0 in the lists above, so that no old seed changes: ask roboShare / roboKerb, and send coaches by hand. */
const which = (id: string) => KINDS.findIndex(k => k.id === id); export const BUS = which('bus'), AUTO = which('auto'), /** Whose driver sells his ride: the autorickshaws. */ TAXI = AUTO, ROBO = which('robo'), COACH = which('coach');
/** Lamp bit of ROBO beside those in paint.ts: the band of its dome shows the rider's letters. */
export const HAIL = 128;
/** Another lamp bit of ROBO: nobody sits in it. Some of these taxis carry a passenger on the back left; set this for one the player has called or rides in (HAIL hides the passenger too). */
export const EMPTY = 256;
/** Riding in ROBO, in the car's own axes (x to its left, y up, z ahead; the kerb side is -x). seat: eyes of the passenger at the back right; door: where one stands beside the rear right door [x, z]; hinge: its front edge [x, z]; swing: how far it opens, radians, at doors = 1. */
export const CAB = { seat: [-.33, 1.24, -.95] as const, door: [-1.52, -1.12] as const, hinge: [-.905, -.172] as const, swing: 1.134 };
/** For traffic: how many of the moving cars at this place are driverless taxis (0..1): one in twelve in the eastern half, fewer towards the ocean, none in the far south-west. Draw a number of its own for it, before or after onRoad(). */
export const roboShare = (x: number, z: number) => { const w = Math.min(1, Math.max(0, (x + 4200) / 4200)), s = Math.min(1, Math.max(0, (7200 - z) / 1600)); return (.02 + .064 * w * w) * s; };
/** The same for the kerb: about one parked car in 140 in the east. */
export const roboKerb = (x: number, z: number) => roboShare(x, z) * .085;
/** sRGB, share of metal flakes, weight in: mixed, goods. Half of Bengaluru is white or silver. */
const COATS: [number, number, number, number][] = [[0xe9e9e4, 0, 34, 14], [0xdcdcd6, .25, 6, 2], [0x101113, .1, 6, 0], [0x1b1d20, .5, 3, 0], [0x55595d, .8, 8, 2], [0x3a3e43, .7, 5, 0], [0x7f8488, .85, 6, 2], [0xb4b8bb, .95, 13, 5], [0xc3c5c4, .9, 5, 2],
  [0x1c3a66, .6, 3.4, 8], [0x2458a0, .6, 3.2, 7], [0x6f8fa8, .5, .8, 2], [0x122238, .5, 1.6, 1], [0x8e1a1c, .45, 4.2, 5], [0xb0201b, .1, 4.4, 5], [0x4d1218, .5, .8, 0], [0x24493a, .5, .5, 5], [0x5c6b55, .1, .4, 1], [0xb9a988, .7, 1.8, 0], [0x5a3f2c, .7, 1.7, 0], [0xc7602b, .4, 1.1, 9], [0xe0a81e, 0, .4, 16], [0x8fb7a8, .1, .1, 2], [0xd8d2be, 0, .3, 5],
  /* 24: a cab, white with a yellow plate */ [0xe9e9e4, 0, 0, 0], /* 25-28: autorickshaws; the last two run on batteries */ [0x17562d, 0, 0, 0], [0x226b33, 0, 0, 0], [0x17181a, 0, 0, 0], [0x2f7fb5, 0, 0, 0], /* 29-32: buses of the city, below the belt */ [0x1f4a9c, 0, 0, 0], [0x3c86c4, 0, 0, 0], [0x15357a, .2, 0, 0], [0x2b8a78, .1, 0, 0]];
/** A white car with a yellow plate, that is, somebody's living. */ export const CAB_COAT = 24;
export const COLOURS = COATS.map(c => [c[0], c[1]] as const);
const run = (w: number[]) => { let s = 0; const t = w.reduce((a, b) => a + b, 0); return Float32Array.from(w, v => (s += v) / t); }, choose = (r: Float32Array, u: number) => { let k = 0; while (k < r.length - 1 && u > r[k]) k++; return k; };
const KERB = run(KINDS.map(k => k.kerb)), ROADS = run(KINDS.map(k => k.road)), MIXED = run(COATS.map(c => c[2])), GOODS = run(COATS.map(c => c[3]));
/** How many of a body are cabs. */ const CABS: Record<string, number> = { hatch: .14, tall: .16, compact: .42, sedan: .1, electric: .3, muv: .34 };
export const atKerb = (u: number) => choose(KERB, u), onRoad = (u: number) => choose(ROADS, u), colour = (kind: number, u: number) => {
  const K = KINDS[kind], c = K.coat; if (c === 'auto') return u < .6 ? 25 : u < .9 ? 26 : u < .93 ? 27 : 28; if (c === 'bus') return u < .38 ? 29 : u < .66 ? 30 : u < .84 ? 31 : 32; if (c === 'coach') return u < .7 ? 0 : u < .82 ? 7 : u < .94 ? 21 : 9; if (c === 'work') return u < .56 ? 0 : /* school vans */ u < .8 ? 21 : u < .94 ? 7 : 1; if (c === 'goods') return choose(GOODS, u);
  const t = CABS[K.id] ?? 0; return u < t ? CAB_COAT : choose(MIXED, (u - t) / (1 - t)); };
