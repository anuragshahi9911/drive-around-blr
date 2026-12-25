/** Everything the air does to the picture: the table of sky colours, warm haze. Used by scene.fogNode, by the sky and by the light on every surface. */
import * as THREE from 'three/webgpu'; import * as TSL from 'three/tsl'; import { SW, SH } from './air'; import { uniform } from '../../core/uniform';
const { Fn, float, vec2, vec3, vec4, texture, dot, exp, max, min, clamp, length, positionWorld, cameraPosition, output, pow, sqrt } = TSL as any;
/** Numbers to play with. Metres. haze: share of light lost per metre in red, green, blue: the dust and smoke of a dry afternoon on the plateau, which take away nearly as much red as blue; tint: that dust in the light that the haze sends back by day. */
export const TUNE = { haze: [.00034, .00038, .00047], hazeTop: 620, tint: [1.07, 1, .885], drift: [5.5, 1.6] };
export class Veil {
  sky = new THREE.DataTexture(new Uint16Array(SW * SH * 4), SW, SH, THREE.RGBAFormat, THREE.HalfFloatType);
  sunDir: any; sun = uniform(new THREE.Vector3(1, 1, 1)); high = uniform(new THREE.Vector3(1, 1, 1)); glow = uniform(new THREE.Vector3(1, 1, 1)); flat = uniform(new THREE.Vector3(.3, .4, .5)); gain = uniform(1); night = uniform(0); /** The night sky: overhead, towards the horizon, and the glow of the city just above it. */ dark = uniform(new THREE.Vector3()); low = uniform(new THREE.Vector3()); town = uniform(new THREE.Vector3()); hazy = uniform(1); /** Strength of the haze's glow round the sun. */ halo = uniform(1); drift = uniform(new THREE.Vector2()); tint = uniform(new THREE.Vector3(1, 1, 1)); keyDir = uniform(new THREE.Vector3(0, 1, 0));
  constructor(sunDir: any, public grain: THREE.DataTexture) { this.sunDir = sunDir; const s = this.sky; s.magFilter = s.minFilter = THREE.LinearFilter; s.wrapS = s.wrapT = THREE.ClampToEdgeWrapping; s.generateMipmaps = false; }
  /** Sky without clouds in a direction (y >= 0). glare: how much of the haze's glow around the sun. */
  air = (dir: any, glare = 1) => { const y = max(dir.y, 0), f = dir.xz.div(max(length(dir.xz), 1e-4)), sf = this.sunDir.xz.div(max(length(this.sunDir.xz), 1e-4)), c = dot(f, sf), u = c.oneMinus().mul(.5), v = sqrt(y), t = texture(this.sky, vec2(u.mul((SW - 1) / SW).add(.5 / SW), v.mul((SH - 1) / SH).add(.5 / SH))), m = clamp(dot(dir, this.sunDir), -1, 1), g = .78, ph = m.mul(m).add(1).mul(3 / (8 * Math.PI) * (1 - g * g) / (2 + g * g)).div(pow(m.mul(-2 * g).add(1 + g * g), 1.5)); return t.rgb.add(this.glow.mul(t.a.mul(min(ph, 2.6)).mul(glare).mul(this.halo))).mul(this.gain).add(this.dark.add(this.low.mul(exp(y.mul(-3.2)))).add(this.town.mul(exp(y.mul(-11))))); };
  /** Share of the direct sun that gets through the heaps of cloud (cast.ts), when there are any. Set before the first material is made. */ cast: ((p: any) => any) | null = null;
  /** scene.fogNode */
  fog() {
    return Fn(() => {
      const ro = cameraPosition, v = positionWorld.sub(ro), d = length(v).toVar(), rd = v.div(d.max(.001)).toVar(), k = rd.y.mul(d).div(TUNE.hazeTop).toVar(), kk = k.abs().lessThan(.001).select(float(1).sub(k.mul(.5)), exp(k.negate()).oneMinus().div(k)), tau = d.mul(exp(ro.y.max(0).div(-TUNE.hazeTop))).mul(kk).mul(this.hazy), T = exp(vec3(...TUNE.haze as [number, number, number]).mul(tau.negate())).toVar();
      const S = this.air(vec3(rd.x, max(rd.y, .012), rd.z), .55).mul(this.tint), c = output.rgb.mul(T).add(S.mul(T.oneMinus())); return vec4(c, output.a);
    })();
  }
}
