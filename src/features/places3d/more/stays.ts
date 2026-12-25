/** A cable-stayed bridge over the deck that features/bridges draws: two portals of steel, stays in two planes from their heads to the edges of the deck. The Krishnarajapuram hanging bridge. o.line: along the bridge, x z, top of the deck, half its width with both carriageways; o.towers: which two of them stand at a portal; o.foot: height of the ground there. */
import type { Landmark, Shape, V } from '../kit'; import type { More } from '../list'; import { plain } from '../tools'; import { at, frames, sweep, when, type F } from '../metro';
function stays(s: Shape, o: Landmark) {
  const L = frames(o.line as number[][]), end = L[L.length - 1].t, T = o.towers as number[], G = o.foot as number[], UP = o.up as number, W = (f: F) => f.h + 1.1, STEEL = plain(0xd9d4c4, .5, { metal: .25 }), P = (f: F, v: number, y: number): V => at(f, v, y);
  s.paint(plain(0xa9a598, .85)); if (s.lod < 2) for (const g of [-1, 1]) sweep(s, L.filter((_, k) => !s.lod || k % 3 === 0 || k === L.length - 1), f => { const m = g * (f.h + .75); return [[m + .45, -.15], [m + .45, -1.5], [m - .45, -1.5], [m - .45, -.15]]; }, -1);      // the beams that the stays hold
  T.forEach((t, k) => {
    const f = when(L, t), a = f.y, foot = G[k] - a - .6, w = W(f) + .55, top = UP; s.paint(STEEL); const yaw = Math.atan2(f.d[0], f.d[1]);
    for (const g of [-1, 1]) { const p = P(f, g * w, 0), q = P(f, g * (w - 1.2), 0); s.paint(plain(0xb2ada1, .88)); s.at(p[0], a, p[2], () => s.box(0, foot, 0, 2.4, -1.6 - foot, 3, 'u'), yaw); s.paint(STEEL); s.bar([p[0], a - 1.7, p[2]], [q[0], a + top, q[2]], 1.35, 1.9, [f.d[0], 0, f.d[1]], true); if (!s.lod) s.solid(p[0], p[2], 1.7); }
    for (const [y, h] of [[-1.7, 1.3], [top * .62, 1.1], [top - 1, 1.5]]) { const v = w - 1.2 * Math.max(0, y) / top; s.bar(P(f, -v, y), P(f, v, y), h, 1.3, [0, 1, 0]); }
    s.paint({ c: 0xff3020, s: 6, glow: 1 }); for (const g of [-1, 1]) { const q = P(f, g * (w - 1.2), top + .5); s.box(q[0], q[1], q[2], .35, .4, .35, ''); }
    s.paint(plain(0xe7e4da, .45, { metal: .3 })); const back = k ? end - t : t, on = Math.abs(T[1] - T[0]) / 2, n = s.lod > 1 ? 3 : 8;
    for (const g of [-1, 1]) for (const [dir, len] of [[k ? 1 : -1, back - 3], [k ? -1 : 1, on - 4]]) for (let i = 1; i <= n; i++) { const e = when(L, t + dir * len * i / n), h = top - 1 - (n - i) * (top * .3) / n, v = w - 1.2 * h / top; s.rod(P(f, g * v, h), P(e, g * (e.h + .75), -.1), s.lod > 1 ? .12 : .075, s.lod ? 3 : 6); }
  });
}
export const kinds: Record<string, More> = { stays: { build: stays, near: 420, mid: 1500 } };
