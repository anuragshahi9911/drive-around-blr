/** What one hears on the flight in, before the city's own sounds (features/sound) take over: the wind of the flight itself, a tower going by, crows, the hum of the city, and the first horns.
 *  Wind, tower, city and horns are worked out on the spot, so the first second is never silent; the crow is a recording of features/sound, fetched while the title stands, and simply missing if it comes too late.
 *  Everything hangs on the flight's own clock (`fly`), which slows down when the ground is late. Small loudspeakers give nothing below 300 Hz: each of these can be heard above that too. */
import { keep } from '../sound/bytes';
const clamp = (v: number, a = 0, b = 1) => v < a ? a : v > b ? b : v, ramp = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
/** Cuts from public/sound: file, start and length in seconds (recordings.json). */
const CUTS = { crow: ['calls', 26.224, 2.177] } as const;
type Cut = keyof typeof CUTS;
export class Air {
  private ac: BaseAudioContext | null = null; private out!: GainNode; private bus!: GainNode; private echo!: GainNode; private noise!: AudioBuffer; private low!: BiquadFilterNode; private mid!: BiquadFilterNode; private deep!: GainNode; private hiss!: GainNode; private town!: GainNode;
  private tape: Partial<Record<Cut, AudioBuffer>> = {}; private asked = false; private done = false; private next = 0; private last = -1; private loud = .8;
  get on() { return !!this.ac; }
  /** Fetches the recordings. `base` is the folder public/sound. */
  load(base: string) {
    if (this.asked || this.done) return; this.asked = true;
    return Promise.all((['calls'] as const).map(async f => { try {
      const b = await new OfflineAudioContext(1, 1, 32000).decodeAudioData(await keep(`${base}${f}.mp4`)); if (this.done) return;
      for (const k in CUTS) { const [of, at, len] = CUTS[k as Cut]; if (of !== f) continue; const n = Math.min(Math.round(len * b.sampleRate), b.length - Math.round(at * b.sampleRate)), c = new AudioBuffer({ length: n, numberOfChannels: b.numberOfChannels, sampleRate: b.sampleRate }); for (let q = 0; q < b.numberOfChannels; q++) c.copyToChannel(b.getChannelData(q).subarray(Math.round(at * b.sampleRate), Math.round(at * b.sampleRate) + n) as Float32Array<ArrayBuffer>, q); this.tape[k as Cut] = c; }
    } catch (e) { console.warn('flight sound', e); } }));
  }
  private gain(v: number, to: AudioNode | AudioParam) { const g = this.ac!.createGain(); g.gain.value = v; g.connect(to as AudioNode); return g; }
  private filter(type: BiquadFilterType, hz: number, q: number, to: AudioNode) { const f = this.ac!.createBiquadFilter(); f.type = type; f.frequency.value = hz; f.Q.value = q; f.connect(to); return f; }
  /** On the page's own context (window.journeyTitle.ac), or on an offline one in tests. The wind rises at once. */
  start(ac: BaseAudioContext, volume: number) {
    if (this.ac || this.done) return; this.ac = ac; this.loud = volume; const t = ac.currentTime + .03, press = ac.createDynamicsCompressor(); press.threshold.value = -9; press.knee.value = 6; press.ratio.value = 8; press.attack.value = .004; press.release.value = .2; press.connect(ac.destination);
    this.out = this.gain(0, press); this.out.gain.setValueAtTime(0, t); this.out.gain.linearRampToValueAtTime(volume, t + .9); this.bus = this.gain(1, this.out);
    // the towers give things back
    const wait = ac.createDelay(1), dull = this.filter('lowpass', 900, .5, this.gain(.55, this.out)); wait.delayTime.value = .43; wait.connect(dull); dull.connect(this.gain(.4, wait)); this.echo = this.gain(1, wait);
    // wind: one long noise through two filters, the body of it below, the rush above; both swell in two slow beats that never meet twice the same way
    const n = this.noise = ac.createBuffer(2, ac.sampleRate * 5, ac.sampleRate); for (let c = 0; c < 2; c++) { const x = n.getChannelData(c); for (let i = 0; i < x.length; i++) x[i] = Math.random() * 2 - 1; } const s = ac.createBufferSource(); s.buffer = n; s.loop = true; s.start(t);
    this.deep = this.gain(.3, this.bus); this.hiss = this.gain(.02, this.bus); this.low = this.filter('lowpass', 320, .4, this.filter('highpass', 60, .7, this.deep)); this.mid = this.filter('bandpass', 700, .55, this.hiss); s.connect(this.low); s.connect(this.mid);
    for (const [hz, a, b] of [[.13, 90, .16], [.31, 60, .12]]) { const o = ac.createOscillator(); o.frequency.value = hz; o.connect(this.gain(a, this.low.frequency)); o.connect(this.gain(a * 2.4, this.mid.frequency)); o.connect(this.gain(b * .5, this.deep.gain)); o.connect(this.gain(b * .22, this.hiss.gain)); o.start(t); }
    this.town = this.gain(0, this.bus); s.connect(this.filter('lowpass', 210, .5, this.filter('highpass', 55, .5, this.gain(1.5, this.town)))); s.connect(this.filter('bandpass', 520, .6, this.gain(.16, this.town)));
  }
  /** Every frame. t: seconds of the flight, below zero before it begins; v: the camera's speed in m/s; high: metres over the ground; T: when it is over and one looks down the street. */
  fly(t: number, v: number, high: number, T: number) {
    const ac = this.ac; if (!ac || this.done) return; const now = ac.currentTime; if (now - this.last < .045 && now > this.last) return; this.last = now; const set = (p: AudioParam, x: number, tau = .14) => p.setTargetAtTime(x, now, tau), k = clamp(Math.log10(1 + v) / 2.85), near = clamp(1 - high / 130), still = ramp(T - 1, T + 1.2, t);
    set(this.deep.gain, (.16 + .54 * k * k) * (1 - .55 * still)); set(this.low.frequency, 240 + 420 * k); set(this.hiss.gain, .012 + (.085 + .2 * near) * k * k * k * (1 - .6 * still)); set(this.mid.frequency, 480 + 1250 * k + 500 * near * k);
    set(this.town.gain, .3 + .65 * ramp(3, T - 2, t), .4);
    while (this.next < CUES.length && t >= CUES[this.next][0]) { const [at, f] = CUES[this.next++]; if (t - at < 1.5) f(this, now + .02); }
  }
  private side(x: number, back = 0) { const p = this.ac!.createStereoPanner?.() ?? this.ac!.createGain(); if ('pan' in p) p.pan.value = x; p.connect(this.bus); if (back) p.connect(this.gain(back, this.echo)); return p; }
  /** A horn, near or far: plates that buzz, one or two notes. */
  horn(at: number, s: number, notes: number[], loud: number, x: number, bright: number) {
    const ac = this.ac!, g = this.gain(0, this.side(x, .7)), f = this.filter('lowpass', bright, .6, g), body = this.filter('peaking', bright * .55, .8, f); body.gain.value = 8; const e = g.gain; e.setValueAtTime(0, at); e.linearRampToValueAtTime(loud, at + .012); e.setValueAtTime(loud, at + s - .04); e.linearRampToValueAtTime(0, at + s);
    for (const hz of notes) { const o = ac.createOscillator(), q = o.frequency; o.type = 'sawtooth'; q.setValueAtTime(hz * .985, at); q.linearRampToValueAtTime(hz, at + .02); o.connect(body); o.start(at); o.stop(at + s + .05); }
  }
  /** Something big goes by on one side. */
  pass(at: number, up: number, down: number, loud: number, from: number, to: number) {
    const ac = this.ac!, s = ac.createBufferSource(), p = this.side(from), g = this.gain(0, p), f = this.filter('bandpass', 260, .7, g), e = g.gain, q = f.frequency; s.buffer = this.noise; if ('pan' in p) { p.pan.setValueAtTime(from, at); p.pan.linearRampToValueAtTime(to, at + up + down * .5); }
    e.setValueAtTime(.0001, at); e.exponentialRampToValueAtTime(loud, at + up); e.exponentialRampToValueAtTime(.0001, at + up + down); q.setValueAtTime(260, at); q.exponentialRampToValueAtTime(1500, at + up); q.exponentialRampToValueAtTime(240, at + up + down); s.connect(f); s.start(at, 1); s.stop(at + up + down + .05);
  }
  /** A recording, once. */
  call(n: Cut, at: number, loud: number, x: number, rate = 1) { const b = this.tape[n]; if (!b) return; const s = this.ac!.createBufferSource(); s.buffer = b; s.playbackRate.value = rate; s.connect(this.gain(loud, this.side(x, .3))); s.start(at); }
  /** Holds its breath while the flight waits. */
  hush(yes: boolean) { const ac = this.ac; if (!ac || this.done) return; const g = this.out.gain, t = ac.currentTime; g.cancelScheduledValues(t); g.setTargetAtTime(yes ? 0 : this.loud, t, .08); if (!yes) void (ac as AudioContext).resume?.(); }
  /** Dies away; whoever rides hears the city. The context stays, it is the city's too. */
  stop(seconds: number) { if (this.done) return; this.done = true; this.tape = {}; const ac = this.ac; if (!ac) return; const g = this.out.gain, t = ac.currentTime, o = this.out; g.cancelScheduledValues(t); g.setTargetAtTime(0, t, seconds / 4); setTimeout(() => { o.disconnect(); this.ac = null; }, seconds * 1000 + 400); }
}
/** What happens when, in seconds of the flight: towers go by, the streets come nearer, and with them the horns. */
const beep = (a: Air, t: number, notes: number[], loud: number, x: number, how: number[], bright = 2600) => { for (let k = 0, q = t; k < how.length; q += how[k] + (how[k + 1] ?? 0), k += 2) a.horn(q, how[k], notes, loud, x, bright); };
const CUES: [number, (a: Air, t: number) => void][] = [
  [1.6, (a, t) => a.call('crow', t, .7, -.4)], [2.95, (a, t) => a.pass(t, .75, 1.3, .6, .25, .95)], [4.4, (a, t) => beep(a, t, [405, 508], .018, .4, [.12, .1, .16], 1300)], [6.2, (a, t) => a.call('crow', t, .8, .5, 1.05)], [7.4, (a, t) => beep(a, t, [392, 399], .022, -.5, [.1, .08, .1, .08, .24], 1500)], [8.9, (a, t) => a.pass(t, 1.2, 1.5, .4, -.5, .4)],
  [10.4, (a, t) => beep(a, t, [311, 392], .03, .3, [.4], 1600)], [11.6, (a, t) => beep(a, t, [466], .03, -.3, [.1, .1, .15])], [13, (a, t) => a.call('crow', t, .5, .2, .95)], [14.4, (a, t) => beep(a, t, [405, 508], .035, .5, [.1, .1, .3])], [16, (a, t) => beep(a, t, [392, 399], .035, -.4, [.12, .1, .12])]
];
