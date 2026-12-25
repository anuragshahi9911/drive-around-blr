/** Colours and windows of the far boxes. Real buildings bring their average wall and roof colour and share of glass along (things.bin, made by pipeline/x_far_tones.mjs from what `houses` and `blocks` build); those without, and the houses outside the tiles, pick from these lists. */
import { rnd } from '../../core/shapes';
type RGB = number[]; const hex = (h: number): RGB => [h >> 16 & 255, h >> 8 & 255, h & 255], pick = <X>(l: X[], q: number) => l[Math.min(l.length - 1, q * l.length | 0)];
const PASTEL = [0xf1ede4, 0xe5e0d4, 0xdcd3c1, 0xd8cdb8, 0xe9e4da, 0xcdc6b8, 0xece4d2, 0xe9dcc0, 0xf0ece2, 0xe6d3b0, 0xe8c9a6, 0xe3b9a0, 0xe7d58e, 0xb9cfb0, 0xaecbd0, 0xd6b7c2, 0xc98f6d, 0xcfcac0].map(hex), PLAIN = [0xe8e2d4, 0xd6cfc0, 0xe2d4ba, 0xcbc6bc, 0xbdb7ac, 0xaab2b4, 0xc7b79c, 0xb87a56, 0xa3adb0].map(hex), GLASS = [0x788c96, 0x70888f, 0xc4b8a8, 0x786454].map(hex), ROOF = [0x8f8b84, 0x9c978e, 0xa8a399, 0xb3aea4, 0xbdb8ae, 0xcac6bd, 0x86817a, 0x99806f, 0xa5735a, 0xb0b5b6, 0x7b7771, 0xd2cfc8].map(hex);
/** window pitch m, storey m */
const WIN = [[2.4, 3.5], [2.8, 3.1], [2.7, 2.9], [2.9, 3.05], [2.6, 3.8], [1.7, 3.9], [3.4, 3.6], [5, 4.6], [3, 4]];
/** Real: colours from the palettes, share of glass 0..1. */
export interface Tone { wall?: RGB; roof?: RGB; glass: number }
export function looks(kind: number, id: number, tone: Tone | null, white: boolean, wall: Uint8Array, roof: Uint8Array, win: Uint8Array, o: number) {
  const R = (k: number) => rnd(id, k), b = (v: number) => v < 0 ? 0 : v > 255 ? 255 : v, c = tone?.wall ?? (white ? [226, 228, 228] : pick(kind < 4 ? PASTEL : kind === 5 ? GLASS : PLAIN, R(1))), r = tone?.roof ?? pick(ROOF, R(12)), s = tone?.wall ? 1 : .88 + R(2) * .16, t = tone?.roof ? 1 : .9 + R(13) * .2, share = white ? 0 : tone ? tone.glass : kind < 4 ? .05 : kind === 5 ? .45 : .12;
  // wall.a: how much the glass mirrors the sky; 0 = a house, with few windows on its long sides
  const home = kind < 4, glassy = home ? 0 : .03 + .97 * Math.min(1, Math.max(0, (share - .32) / .3)), a = Math.min(.92, home ? Math.max(.05, share * 2.3) : share * 1.12), wide = Math.min(.96, Math.sqrt(a) * (kind === 5 ? 1.12 : 1.02));
  for (let k = 0; k < 3; k++) { wall[o + k] = b(c[k] * s); roof[o + k] = b(r[k] * t); } wall[o + 3] = glassy * 255; roof[o + 3] = R(46) * 255; const v = WIN[kind] ?? WIN[1]; win[o] = v[0] * (.85 + R(47) * .3) / 12 * 255; win[o + 1] = v[1] / 8 * 255; win[o + 2] = wide * 255; win[o + 3] = Math.min(.97, a / wide) * 255;
}
