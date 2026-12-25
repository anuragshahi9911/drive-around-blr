/** Underpasses with upright walls. The land has a height every 4 m only, too coarse for a wall, so a dip is a thing of its own: a strip along the line of one carriageway that is taken out of the ground (features/ground/build.ts), with a floor and walls (features/bridges/underpass.ts). In the middle, under the lid, the ground stays as it is, with all streets on it, and the strip runs on below.
 *  Lines in degrees as OpenStreetMap has them (© OpenStreetMap contributors), so a place that two areas share is the same in both. No three.js in here: workers use it too. */
import { AREA, xz } from './area'; import { T } from './tile';
interface Plan { name: string; /** Lon, lat along the carriageway, further than the ramps reach. */ line: [number, number][]; /** The points of the line between which it is covered (OSM: tunnel=yes). */ lid: [number, number]; /** Metres: floor below the street, half the width between the walls, length of a ramp. */ deep: number; half: number; ramp: number; lanes: number }
const PLANS: Plan[] = [
  // OSM ways 376784366, 380704970, 380704971
  { name: 'Marathahalli Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [8, 9], line: [[77.7003591, 12.954278], [77.7005975, 12.9552616], [77.7006431, 12.9554367], [77.7006887, 12.9555883], [77.7007423, 12.955753], [77.7008432, 12.9560428], [77.7009354, 12.9563176], [77.7009998, 12.9565607], [77.701043, 12.9567742], [77.7011116, 12.9571351], [77.7011248, 12.9572987], [77.7011436, 12.9575326], [77.701157, 12.9578227], [77.701165, 12.9581443], [77.7011516, 12.958667], [77.701157, 12.958918]] },
  // OSM ways 380787520, 380787521, 380787519
  { name: 'Marathahalli Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [6, 7], line: [[77.7012988, 12.9589304], [77.7012835, 12.9586934], [77.70129, 12.9580066], [77.7012865, 12.9578177], [77.7012766, 12.9575752], [77.7012505, 12.9573319], [77.7012291, 12.9571244], [77.7011743, 12.9567622], [77.7010685, 12.9563408], [77.7009853, 12.9560611], [77.7009132, 12.9558492], [77.700861, 12.9556621], [77.7008196, 12.9555166], [77.70078, 12.9553652], [77.7007318, 12.9551885]] },
  // both ways each; lines and covered part from the streets of the map (Overture, OpenStreetMap: tunnel=yes), chosen because no street joins on the ramps
  { name: 'Mekhri Circle Underpass', deep: 5.9, half: 5.1, ramp: 95, lanes: 3, lid: [1, 2], line: [[77.5838756, 13.0132419], [77.5838978, 13.014254], [77.5839098, 13.014798], [77.5839227, 13.0152094], [77.5839251, 13.0158102]] },
  { name: 'Mekhri Circle Underpass', deep: 5.9, half: 5.1, ramp: 95, lanes: 3, lid: [2, 3], line: [[77.584036, 13.0158031], [77.5840361, 13.0157825], [77.5840139, 13.014791], [77.5840038, 13.014252], [77.5839753, 13.01324]] },
  { name: 'Banaswadi Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [1, 2], line: [[77.6622369, 13.014534], [77.66229, 13.013523], [77.6623232, 13.0130049], [77.6623923, 13.0119948]] },
  { name: 'Banaswadi Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [1, 2], line: [[77.6622847, 13.0119821], [77.6622112, 13.0129919], [77.6621817, 13.013508], [77.6621183, 13.0145184]] },
  { name: 'Kuvempu Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [2, 3], line: [[77.5582274, 13.0435962], [77.5580823, 13.0436095], [77.557203, 13.0437229], [77.556754, 13.043796], [77.5557358, 13.0439642]] },
  { name: 'Kuvempu Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [1, 2], line: [[77.5557546, 13.0440757], [77.5567719, 13.0439026], [77.557222, 13.0438367], [77.5580555, 13.0437243], [77.5582458, 13.0437061]] },
  { name: 'Horamavu Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [1, 2], line: [[77.6566918, 13.0185178], [77.6557474, 13.018927], [77.6553789, 13.0190828], [77.6544616, 13.0194325], [77.6544165, 13.0194492]] },
  { name: 'Horamavu Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [2, 3], line: [[77.6544796, 13.0195649], [77.6545178, 13.0195491], [77.6554409, 13.0191958], [77.6558052, 13.0190304], [77.6567468, 13.0186153]] },
  { name: 'Nagarabhavi Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [5, 9], line: [[77.5177365, 12.958651], [77.5178442, 12.9586192], [77.5182424, 12.9585117], [77.5184442, 12.9584457], [77.5185843, 12.9583887], [77.518711, 12.9583251], [77.5187318, 12.9583146], [77.5188166, 12.958264], [77.5189005, 12.9582043], [77.5189944, 12.9581204], [77.5190138, 12.9581031], [77.5191235, 12.9579955], [77.5192138, 12.9578762], [77.5193235, 12.9577162], [77.5193982, 12.9575644], [77.5194627, 12.9573935], [77.519486, 12.957253]] },
  { name: 'Nagarabhavi Underpass', deep: 5.9, half: 5.2, ramp: 95, lanes: 3, lid: [8, 12], line: [[77.5193939, 12.9571561], [77.5193742, 12.9572498], [77.5193419, 12.9573836], [77.5192839, 12.9575273], [77.5192147, 12.957671], [77.5191373, 12.9577867], [77.5190405, 12.9579142], [77.5189355, 12.9580163], [77.5189172, 12.9580312], [77.5188442, 12.9580905], [77.5187429, 12.9581646], [77.5186664, 12.9582098], [77.5186478, 12.9582196], [77.5185548, 12.9582685], [77.5184341, 12.9583228], [77.5182931, 12.958368], [77.5181558, 12.9584095], [77.5177696, 12.9585126], [77.5176727, 12.9585429]] },
];
export interface Dip { name: string; deep: number; half: number; ramp: number; lanes: number; pts: number[]; at: number[]; /** Metres along: where the lid begins and ends, where the ramps meet the street. */ lid0: number; lid1: number; s0: number; s1: number; box: [number, number, number, number] }
export const DIPS: Dip[] = !AREA ? [] : PLANS.map(p => {
  const pts = p.line.flatMap(([lon, lat]) => xz(lon, lat)), at = [0]; for (let k = 2; k < pts.length; k += 2) at.push(at[at.length - 1] + Math.hypot(pts[k] - pts[k - 2], pts[k + 1] - pts[k - 1])); const lid0 = at[p.lid[0]], lid1 = at[p.lid[1]], xs = pts.filter((_, k) => !(k & 1)), zs = pts.filter((_, k) => k & 1), m = p.half + 3;
  return { ...p, pts, at, lid0, lid1, s0: Math.max(0, lid0 - p.ramp), s1: Math.min(at[at.length - 1], lid1 + p.ramp), box: [Math.min(...xs) - m, Math.min(...zs) - m, Math.max(...xs) + m, Math.max(...zs) + m] as [number, number, number, number] };
}).filter(d => { const [i0, i1, j0, j1] = AREA.tiles; return d.box[2] > i0 * T && d.box[0] < i1 * T && d.box[3] > j0 * T && d.box[1] < j1 * T; });
/** How far the floor lies below the street, s metres along: flat under the lid, up again in a soft curve. */
export const depth = (d: Dip, s: number) => { const f = Math.min(1, Math.max(0, 1 - Math.max(d.lid0 - s, s - d.lid1, 0) / d.ramp)); return d.deep * f * f * (3 - 2 * f); };
/** The point s metres along, and the way there; `rx, rz`: the direction to the side that counts as positive. At a bend the sides turn evenly, so that walls have no gap. */
export function along(d: Dip, s: number) {
  let k = 0; while (k < d.at.length - 2 && d.at[k + 1] < s) k++; const p = d.pts, way = (q: number) => { const i = Math.min(Math.max(q, 0), d.at.length - 2), x = p[i * 2 + 2] - p[i * 2], z = p[i * 2 + 3] - p[i * 2 + 1], l = Math.hypot(x, z) || 1; return [x / l, z / l]; }, [ux, uz] = way(k), l = d.at[k + 1] - d.at[k] || 1, f = (s - d.at[k]) / l, n = f < .5 ? way(k - 1) : way(k + 1), w = Math.abs(f - .5); let dx = ux * (1 - w) + n[0] * w, dz = uz * (1 - w) + n[1] * w; const q = Math.hypot(dx, dz) || 1; dx /= q; dz /= q;
  return { x: p[k * 2] + ux * f * l, z: p[k * 2 + 1] + uz * f * l, dx, dz, rx: -dz, rz: dx };
}
export interface In { dip: Dip; s: number; /** Metres off the middle. */ side: number; deep: number; /** Under the lid: there are two floors here. */ lid: boolean; /** Direction to the positive side. */ rx: number; rz: number }
/** The dip at a place, `more` metres beyond its walls counted in; null where there is none. */
export function dipAt(x: number, z: number, more = 0): In | null {
  let r: In | null = null; for (const d of DIPS) {
    const b = d.box; if (x < b[0] || x > b[2] || z < b[1] || z > b[3]) continue; const p = d.pts; let best = d.half + more, s = -1, side = 0, rx = 0, rz = 0;
    for (let k = 0; k < d.at.length - 1; k++) { const ax = p[k * 2], az = p[k * 2 + 1], ex = p[k * 2 + 2] - ax, ez = p[k * 2 + 3] - az, L = Math.hypot(ex, ez) || 1, t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (L * L))), ox = x - ax - ex * t, oz = z - az - ez * t, h = Math.hypot(ox, oz); if (h >= best) continue; best = h; s = d.at[k] + t * L; const v = (oz * ex - ox * ez) / L; side = v < 0 ? -h : h; if (h > 1e-3) { rx = ox / side; rz = oz / side; } else { rx = -ez / L; rz = ex / L; } }
    if (s < d.s0 || s > d.s1 || s < 0) continue; const deep = depth(d, s); if (deep > 0 && (!r || Math.abs(side) - d.half < Math.abs(r.side) - r.dip.half)) r = { dip: d, s, side, deep, lid: s > d.lid0 && s < d.lid1, rx, rz };
  }
  return r;
}
/** Metres by which the open part of a dip lies below the street at a place; 0 under the lid, where the street itself is on top. */
export const sunk = (x: number, z: number) => { if (!DIPS.length) return 0; const q = dipAt(x, z); return q && !q.lid ? q.deep : 0; };
/** The same under the lid, for whoever drives through below. */
export const below = (x: number, z: number) => { if (!DIPS.length) return 0; const q = dipAt(x, z); return q?.lid ? q.deep : 0; };
/** Where sections stand: every 4 m, and at the ends of the lid. */
export const stops = (d: Dip, from: number, to: number) => { const n = Math.max(1, Math.ceil((to - from) / 4)); return Array.from({ length: n + 1 }, (_, k) => from + (to - from) * k / n); };
/** What the ground of a tile has to leave out: four corners each, metres from the tile's corner. */
export function holes(x0: number, z0: number): number[][] {
  const out: number[][] = []; for (const d of DIPS) { if (d.box[2] < x0 || d.box[0] > x0 + T || d.box[3] < z0 || d.box[1] > z0 + T) continue; for (const [a, b] of [[d.s0, d.lid0], [d.lid1, d.s1]]) { const S = stops(d, a, b).map(s => along(d, s)); for (let k = 1; k < S.length; k++) { const p = S[k - 1], q = S[k], h = d.half, c = [p.x - p.rx * h - x0, p.z - p.rz * h - z0, q.x - q.rx * h - x0, q.z - q.rz * h - z0, q.x + q.rx * h - x0, q.z + q.rz * h - z0, p.x + p.rx * h - x0, p.z + p.rz * h - z0]; if (Math.max(c[0], c[2], c[4], c[6]) > 0 && Math.min(c[0], c[2], c[4], c[6]) < T && Math.max(c[1], c[3], c[5], c[7]) > 0 && Math.min(c[1], c[3], c[5], c[7]) < T) out.push(c); } } }
  return out;
}
