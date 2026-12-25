/** How people sit on motorbikes and scooters, behind somebody on one, sideways in a saree, and in an autorickshaw. Nobody recorded these: they are worked out at the start from the cyclist's movement (hands round a bar, for three sizes of men and of women),
 *  with the trunk set upright, hands and feet put where tools/blr/machines.py and bodies.py have grips, pegs and floors, and elbows and knees bent to fit. New columns behind the others. */
import type { Rig } from './gpu'; import { SIZES } from './cast';
type V = [number, number, number]; type Q = [number, number, number, number]; const { hypot, sqrt, atan2, sin, cos, min, max } = Math;
const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a: V, b: V, k = 1): V => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a: V): V => { const l = hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const mul = (a: Q, b: Q): Q => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]], turn = (q: Q, v: V): V => { const u: V = [q[0], q[1], q[2]], c = cross(u, add(cross(u, v), v, q[3])); return add(v, c, 2); }, axis = (a: V, t: number): Q => { const s = sin(t / 2); return [a[0] * s, a[1] * s, a[2] * s, cos(t / 2)]; };
/** Shortest way from one direction to another. */ const arc = (a: V, b: V): Q => { const u = unit(a), v = unit(b), c = cross(u, v), w = 1 + dot(u, v); if (w < 1e-5) return [0, 1, 0, 0]; const l = hypot(...c, w); return [c[0] / l, c[1] / l, c[2] / l, w / l]; };
/** pelvis, how far the trunk leans forward, knuckles, ankles (left, right), turn of the feet outward. Metres on the machine; [x, y, z], x to the left. */
interface Seat { hip: V; lean: number; hands: [V, V]; feet: [V, V]; toe?: number; knee?: number; flat?: boolean }
const both = (x: number, y: number, z: number): [V, V] => [[x, y, z], [-x, y, z]];
export const SEATS: Record<string, Seat> = {
  moto: { hip: [0, .885, -.17], lean: .13, hands: both(.325, 1.035, .37), feet: both(.15, .395, .13), knee: .35 },
  motowait: { hip: [0, .885, -.17], lean: .10, hands: both(.325, 1.035, .37), feet: [[.15, .395, .13], [-.31, .10, .09]], knee: .4 },
  pillion: { hip: [0, .925, -.50], lean: .06, hands: both(.17, 1.0, -.27), feet: both(.18, .455, -.17), knee: .6 },
  side: { hip: [0, .915, -.02], lean: .02, hands: [[.34, 1.02, .06], [-.10, 1.0, .26]], feet: [[.05, .47, .42], [-.06, .46, .40]], knee: .05 },
  driver: { hip: [0, .745, .0], lean: .10, hands: both(.28, 1.0, .53), feet: both(.16, .43, .45), knee: .5 },
  passenger: { hip: [0, .69, 0], lean: -.05, hands: both(.12, .80, .27), feet: both(.12, .43, .42), knee: .25 }
};
const DOGS = new Set(['beagle', 'shepherd', 'lab']);
/** A dog asleep: the standing one rolled onto its side, head down, legs a little bent up. */
function asleep(r: Rig, old: Int16Array): Int16Array {
  const C = r.cols, B = r.bones, D = C + 2, m = new Int16Array(B * 7 * D), J = r.joints as V[], c0 = r.clips.stand.start, roll = axis([0, 0, 1], Math.PI / 2), half = name(r), y = J[0][1]; for (let k = 0; k < B * 7; k++) m.set(old.subarray(k * C, k * C + C), k * D);
  for (let b = 0; b < B; b++) { const g = (k: number) => old[(b * 7 + k) * C + c0] / 32767; let q: Q = [g(0), g(1), g(2), g(3)], t: V = [g(4) * 4, g(5) * 4, g(6) * 4]; const n = r.names[b], bend = (at: number, a: number) => { const p = add(turn(q, J[at]), t), s = axis([1, 0, 0], a), P0: V = ((k: number) => { const h = (e: number) => old[(k * 7 + e) * C + c0] / 32767; return add(turn([h(0), h(1), h(2), h(3)], J[k]), [h(4) * 4, h(5) * 4, h(6) * 4]); })(at); void p; q = mul(s, q); t = add(turn(s, sub(t, P0)), P0); };
    const side = n[0], arm = r.names.indexOf(`${side} UpperArm`), leg = r.names.indexOf(`${side} Thigh`), front = /UpperArm|Forearm|Hand|Finger/.test(n), back = /Thigh|Calf|Foot|Toe/.test(n); if (front && arm >= 0) bend(arm, side === 'L' ? -.5 : -.75); if (back && leg >= 0) bend(leg, side === 'L' ? -.25 : -.5); if (/Neck|Head|Ear/.test(n)) bend(r.names.indexOf('Neck'), .35);
    q = mul(roll, q); t = add(turn(roll, t), [y * .85, half, 0]); for (let k = 0; k < 2; k++) { const l = hypot(...q), v = [q[0] / l, q[1] / l, q[2] / l, q[3] / l, t[0] / 4, t[1] / 4, t[2] / 4]; for (let e = 0; e < 7; e++) m[(b * 7 + e) * D + C + k] = Math.round(min(1, max(-1, v[e])) * 32767); } }
  r.clips.lie = { start: C, n: 1, dist: 0, time: 4 }; r.cols = D; return m;
}
/** Half the width of the trunk. */ const name = (r: Rig) => r.joints[0][1] > .4 ? .125 : .085;
export function seats(rigs: Record<string, Rig>, move: Int16Array): Int16Array {
  const list = Object.entries(SEATS), out: Int16Array[] = []; let o = 0; for (const [name, r] of Object.entries(rigs)) {
    const C = r.cols, B = r.bones, old = move.subarray(o, o + B * 7 * C); o += B * 7 * C; if (DOGS.has(name)) { out.push(asleep(r, old)); continue; } if (name !== 'm' && name !== 'f') { out.push(old); continue; }
    const more = list.length * 3 * 2, D = C + more, m = new Int16Array(B * 7 * D); for (let k = 0; k < B * 7; k++) m.set(old.subarray(k * C, k * C + C), k * D); const J = r.joints as V[]; let col = C;
    for (const [clip, S] of list) for (let size = 0; size < 3; size++) {
      const base = r.clips['cycle ' + size], s = SIZES[name][size], R: Q[] = [], T: V[] = []; for (let b = 0; b < B; b++) { const g = (k: number) => old[(b * 7 + k) * C + base.start] / 32767, q: Q = [g(0), g(1), g(2), g(3)], l = hypot(...q) || 1; R.push([q[0] / l, q[1] / l, q[2] / l, q[3] / l]); T.push([g(4) * 4, g(5) * 4, g(6) * 4]); }
      const P = (b: number): V => add(turn(R[b], J[b]), T[b]), spin = (l: number[], q: Q, at: V) => { for (const b of l) { R[b] = mul(q, R[b]); T[b] = add(turn(q, sub(T[b], at)), at); } }, shift = (l: number[], d: V) => { for (const b of l) T[b] = add(T[b], d); }, k = (v: V): V => [v[0] / s, v[1] / s, v[2] / s], X: V = [1, 0, 0];
      const up = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 19, 20, 21, 26], t = sub(P(4), P(0)), d = S.lean - atan2(t[2], t[1]); spin(up, axis(X, d), P(0)); spin([4, 5], axis(X, -d * .4), P(4)); spin([5], axis(X, -d * .6), P(5)); shift([...Array(B).keys()], sub(k(S.hip), P(0)));
      for (let i = 0; i < 2; i++) {
        const a = 7 + i * 10, sg = i ? -1 : 1, two = (a0: number, tip: number[], to: V, pole: V) => { const A = P(a0), E = P(a0 + 1), W = P(a0 + 2), l1 = hypot(...sub(E, A)), l2 = hypot(...sub(W, E)); let v = sub(to, A), L = hypot(...v); const most = (l1 + l2) * .998; if (L > most) { to = add(A, v, most / L); v = sub(to, A); L = most; } const u = unit(v), n = unit(sub(pole, [u[0] * dot(pole, u), u[1] * dot(pole, u), u[2] * dot(pole, u)])), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = sqrt(max(0, l1 * l1 - x * x)), e = add(add(A, u, x), n, h); spin([a0], arc(sub(E, A), sub(e, A)), A); spin([a0 + 1], arc(sub(W, E), sub(to, e)), E); shift([a0 + 1], sub(e, E)); shift(tip, sub(to, W)); };
        const hand = [a + 2, a + 3, a + 4]; spin(hand, axis(X, -d), P(a + 2)); const kn = sub(P(a + 3), P(a + 2)); two(a, hand, sub(k(S.hands[i]), kn), [sg * .6, -.8, -.3]);
        const q = axis([0, 1, 0], sg * (S.toe ?? .12)), f = a + 7; R[f] = R[f + 1] = q; T[f] = T[f + 1] = sub(k(S.feet[i]), turn(q, J[f])); const to = P(f); two(a + 5, [], to, [sg * (S.knee ?? .3), .35, 1]); const an = add(turn(R[a + 6], J[f]), T[a + 6]); shift([f, f + 1], sub(an, to));
      }
      for (let c = 0; c < 2; c++) for (let b = 0; b < B; b++) { const g = [...R[b], T[b][0] / 4, T[b][1] / 4, T[b][2] / 4]; for (let e = 0; e < 7; e++) m[(b * 7 + e) * D + col + c] = Math.round(min(1, max(-1, g[e])) * 32767); } r.clips[`${clip} ${size}`] = { start: col, n: 1, dist: 0, time: 4 }; col += 2;
    } r.cols = D; out.push(m);
  }
  const all = new Int16Array(out.reduce((a, b) => a + b.length, 0)); let p = 0; for (const b of out) { all.set(b, p); p += b.length; } return all;
}
