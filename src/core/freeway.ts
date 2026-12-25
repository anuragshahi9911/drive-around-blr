/** No motorways with masts of their own here: the flyovers are ordinary decks (features/bridges). What the light and the traffic ask of them is answered with nothing. */
import type { Packed } from './unpack';
export const freeway = (): Promise<Packed> => Promise.reject(new Error('no freeways here'));
/** Metres from the foot of a mast to its lamp: along the arm, up. */ export const ARM = 3.1, MAST = 10.1;
export async function masts(_lit = false): Promise<Float32Array> { return new Float32Array(0); }
export async function decks(_ground: (x: number, z: number) => number): Promise<Float32Array> { return new Float32Array(0); }
