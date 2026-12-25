/** Where each letter lies on the sheet of all signs, shops/glyphs.webp: made for the names of this area by pipeline/x_shops.py. Whoever draws letters waits for `letters()` first. No three.js in here. */
import { json } from '../../core/net'; import { file } from '../../core/area';
export interface Face { em: number; cap: number; space: number; kern: Record<string, number>; g: Record<string, number[]> }
export const G: { size: [number, number]; pad: number; fonts: Record<string, Face> } = { size: [1, 1], pad: 6, fonts: {} };
let here: Promise<void> | undefined; export const letters = () => here ??= json(file('shops/glyphs.json')).then(g => { Object.assign(G, g); });
