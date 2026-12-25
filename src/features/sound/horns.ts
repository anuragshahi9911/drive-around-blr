/** Horns (made in street.ts, `horn0` to `horn10`): who has which, and how it is pressed. The same one always has the same horn at the same pitch. */
import { rnd, type Mix } from './mix';
const TWO_WHEELS = [1, 2, 2, 1, 6], OF: Record<string, number[]> = { auto: [0, 0, 0, 2], rickshaw: [0, 0, 2], bike: TWO_WHEELS, motorbike: TWO_WHEELS, motorcycle: TWO_WHEELS, rider: TWO_WHEELS, delivery: TWO_WHEELS, scooter: [1, 1, 2], moped: [1], bullet: [2, 6], hatch: [3, 4], tall: [3, 4], compact: [4, 3], electric: [4, 3], muv: [5, 4], traveller: [7, 6], ape: [0, 10], ace: [7, 2, 10], fit: [3, 4], sedan: [4, 3, 6], taxi: [4, 3], cab: [4, 3], suv: [5, 4, 6], cuv: [5, 4], minivan: [7, 5], van: [7, 4], tempo: [7, 6], pickup: [7, 2], truck: [8, 8, 10], tanker: [8], lorry: [8], bus: [9, 10, 9], coach: [9], minibus: [10, 7] }, ANY = [3, 4, 4, 5, 6];
export const hornOf = (kind: string, id: number) => { const l = OF[kind] ?? ANY; return 'horn' + l[(Math.imul(id | 0, 40503) >>> 3) % l.length]; }, pitchOf = (id: number) => .965 + ((id * 37 | 0) % 15 + 15) % 15 * .005;
/** Seconds pressed, let go, pressed ... */
export const TAP = [.12], SHORT = [.28], TWO = [.1, .1, .15], FIRM = [.5], LONG = [1.7], ANGRY = [.22, .12, .22, .12, 1.6], MANY = [.09, .08, .09, .08, .09, .08, .24];
/** Nobody means it badly: `I am here`. */
export const polite = () => { const q = rnd(); return q < .34 ? TWO : q < .6 ? TAP : q < .76 ? MANY : q < .93 ? SHORT : FIRM; };
/** Presses a horn once in the pattern given; air horns come up slowly, and their pitch with them. */
export function blow(m: Mix, name: string, to: AudioNode, level: number, rate: number, how: number[], t: number) {
  const b = m.lib[name]; if (!b) return null; const s = m.ac.createBufferSource(), g = m.gain(0, to), air = name === 'horn8' || name === 'horn9', up = air ? .07 : .012, down = air ? .12 : .045; s.buffer = b; s.loop = true; s.connect(g); let at = t + .005; s.playbackRate.setValueAtTime(rate * (air ? .95 : .985), at);
  for (let k = 0; k < how.length; k += 2) { const l = Math.max(how[k], air ? .3 : 0), e = at + l; g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(level, at + up); g.gain.setValueAtTime(level, e - .005); g.gain.linearRampToValueAtTime(level * .12, e + down); g.gain.linearRampToValueAtTime(0, e + down * 2.4); if (!k) s.playbackRate.linearRampToValueAtTime(rate, at + up * 1.5); at = e + Math.max(how[k + 1] ?? 0, down * 2.5); }
  s.start(t); s.stop(at + .05); return { s, end: at + .05 };
}
