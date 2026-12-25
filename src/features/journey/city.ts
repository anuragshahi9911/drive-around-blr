/** All of Bangalore on the big map. Far out: one picture of the whole city with its main roads (public/journey/city.webp, city.bin; made by tools/journey/whole.py). Closer in: the maps of the areas one looks at, fetched when they come into view and let go when there are too many. Everything is loaded when the map is first opened.
 *  A place is always given in metres of the area one rides in; `to` and `from` turn it into those of another. */
import { AREAS, ID, AREA, lonlat, owner, xz, type Area } from '../../core/area'; import { Graph } from '../../core/graph'; import { bitmap, lean } from '../../core/image'; import { MIRROR } from '../../core/mirror'; import { bytes } from '../../core/net'; import { loadPacked } from '../../core/pack'; import { Carto, FONT, TIER_LINE, type Chain, type Hood, type View } from './carto'; import type { Place } from './map';
/** The box of the picture: west, east, south, north (tools/journey/whole.py). */
const [LON0, LON1, LAT0, LAT1] = [77.44, 77.81, 12.8, 13.17], at = (a: Area, f: string) => new URL(`a/${a.id}/${f}`, document.baseURI).href;
const [WEST, SOUTH] = xz(LON0, LAT0), [EAST, NORTH] = xz(LON1, LAT1); /** Metres from the area's middle: east-most and west-most x, north-most and south-most z. */
export const BOX = { x0: Math.min(WEST, EAST), x1: Math.max(WEST, EAST), z0: NORTH, z1: SOUTH };
export type Rect = [number, number, number, number];
const around = (a: Area): Rect => { const p = xz(a.core[0], a.core[1]), q = xz(a.core[2], a.core[3]); return [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])]; };
const CORES = AREAS.map(around); /** What is shown of the area one rides in: all it has but its rim, so that a pick just over the border needs no other area. */ const T = 256, RIM = 260, [i0, i1, j0, j1] = AREA.tiles; export const OWN: Rect = [i0 * T + RIM, j0 * T + RIM, i1 * T - RIM, j1 * T - RIM];
const has = (r: Rect, x: number, z: number) => x >= r[0] && x < r[2] && z >= r[1] && z < r[3];
export const own = (x: number, z: number) => has(OWN, x, z);
/** The area that lies there, when it is not the one one rides in. */
export const other = (x: number, z: number): Area | undefined => { if (own(x, z)) return; const [lon, lat] = lonlat(x, z), a = owner(lon, lat); return a && a.id !== ID ? a : undefined; };
export const to = (a: Area, x: number, z: number) => xz(...lonlat(x, z), a); export const from = (a: Area, x: number, z: number) => xz(...lonlat(x, z, a));
/** The map of another area. */
interface Sheet { area: Area; rect: Rect; graph: Graph; carto: Carto; scooters: Int16Array; used: number; far?: Promise<void> }
interface Line { tier: number; path: Path2D; box: Rect }
export interface Spot { p: Place; area?: Area; x: number; z: number }
const INKS = ['', '', '', '#fffdf6', '#fff1cc', '#f0cd94'], WIDE = [0, 0, 0, 12, 17, 22], LEAST = [0, 0, 0, .55, 1.35, 2];
export class City {
  paper: ImageBitmap | null = null; hoods: Hood[] = []; private big: { name: string; x: number; z: number }[] = []; private lakes: Hood[] = []; private lines: Line[] = []; private chains: Chain[] = []; private sheets = new Map<string, Sheet>(); private coming = new Set<string>(); private failed = new Map<string, number>(); private going: Promise<unknown> | null = null; private clock = 0; places: Spot[] = [];
  /** Something new to draw. */ fresh = () => {};
  constructor(private carto: Carto) {}
  load() {
    if (this.going) return; const base = new URL('journey/', document.baseURI).href, x = (v: number) => BOX_X + v * SX, z = (v: number) => BOX_Z + v * SZ, SX = (EAST - WEST) / 60000, BOX_X = WEST + 30000 * SX, SZ = (SOUTH - NORTH) / 60000, BOX_Z = NORTH + 30000 * SZ;
    const picture = bitmap(base + 'city.webp').then(b => { this.paper = b; this.fresh(); }), lines = loadPacked(base + 'city.bin').then(({ meta, a }) => {
      const boxes = new Map<string, Line>(); let o = 0; for (let k = 0; k < a.tier.length; k++) {
        const n = a.n[k], t = a.tier[k], pts: number[] = [], len = [0]; for (let q = 0; q < n; q++) { pts.push(x(a.pts[o + q * 2]), z(a.pts[o + q * 2 + 1])); if (q) len.push(len[q - 1] + Math.hypot(pts[q * 2] - pts[q * 2 - 2], pts[q * 2 + 1] - pts[q * 2 - 1])); } o += n * 2;
        const m = (n >> 1) * 2, key = `${t}_${Math.floor(pts[m] / 6000)}_${Math.floor(pts[m + 1] / 6000)}`; let b = boxes.get(key); if (!b) boxes.set(key, b = { tier: t, path: new Path2D(), box: [1e9, 1e9, -1e9, -1e9] }); for (let q = 0; q < n; q++) { const u = pts[q * 2], w = pts[q * 2 + 1]; q ? b.path.lineTo(u, w) : b.path.moveTo(u, w); b.box[0] = Math.min(b.box[0], u); b.box[1] = Math.min(b.box[1], w); b.box[2] = Math.max(b.box[2], u); b.box[3] = Math.max(b.box[3], w); }
        const name = meta.names[a.name[k]]; if (name && t < 6 && len[n - 1] > 250) this.chains.push(Carto.chain(name, t, pts, len));
      }
      this.lines = [...boxes.values()].sort((p, q) => p.tier - q.tier); this.chains.sort((p, q) => q.tier - p.tier || q.len - p.len); const hood = ([name, u, w, r]: [string, number, number, number]) => ({ name, x: x(u), z: z(w), r }); this.hoods = meta.hoods.map(hood); this.lakes = meta.lakes.map(hood); this.big = meta.big.map(([name, u, w]: [string, number, number]) => ({ name, x: x(u), z: z(w) }));
      this.places = (meta.places as [string, number, number, number, number | null, 1 | null][]).flatMap(([n, k, px, pz, look, free]) => { const area = AREAS.find(v => v.id === meta.areas[k]); if (!area || area.id === ID) return []; const [hx, hz] = from(area, px, pz); return own(hx, hz) ? [] : [{ p: { n, x: px, z: pz, look: look ?? undefined, free: free ?? undefined }, area, x: hx, z: hz }]; }); this.fresh();
    });
    this.going = Promise.all([picture, lines]).catch(e => { console.warn('journey: no map of the whole city', e); this.going = null; });
  }
  /** From here on the maps of the areas are drawn: as soon as no more than about eight are in sight. */
  near(v: View) { return v.k >= Math.max(.1, Math.sqrt(v.w * v.h / 2.05e8)); }
  private seen(r: Rect, v: View, more = 0) { const w = v.w / 2 / v.k + more, h = v.h / 2 / v.k + more; return r[0] < v.x + w && r[2] > v.x - w && r[1] < v.z + h && r[3] > v.z - h; }
  sheet(a: Area) { const s = this.sheets.get(a.id); if (s) s.used = ++this.clock; return s; }
  /** The areas in sight whose maps are here. */
  shown(v: View): Sheet[] { return this.near(v) ? [...this.sheets.values()].filter(s => this.seen(s.rect, v)) : []; }
  /** Fetches what one looks at, the middle first, two at a time. */
  want(a: Area) {
    if (this.sheets.has(a.id) || this.coming.has(a.id) || this.coming.size > 1 || (this.failed.get(a.id) ?? 0) > performance.now()) return; this.coming.add(a.id);
    Promise.all([Graph.load(at(a, 'world/graph.bin'), false), bytes(at(a, 'journey/scooters.bin')).then(b => new Int16Array(b), () => new Int16Array(0))]).then(async ([graph, scooters]) => {
      const carto = new Carto({ graph, far: null }, at(a, 'journey/paper.webp')); await carto.ready; this.sheets.set(a.id, { area: a, rect: CORES[AREAS.indexOf(a)], graph, carto, scooters, used: ++this.clock }); const most = lean.on ? 6 : 12; while (this.sheets.size > most) { const s = [...this.sheets.values()].reduce((p, q) => q.used < p.used ? q : p); s.carto.paper?.close(); this.sheets.delete(s.area.id); }
    }).catch(e => { console.warn(`journey: no map of ${a.name}`, e); this.failed.set(a.id, performance.now() + 15000); }).finally(() => { this.coming.delete(a.id); this.fresh(); });
  }
  /** The same view, seen from the middle of another area: exact in the middle of the screen, and within a dot at its edge. */
  private view(a: Area, v: View): View { const [x, z] = to(a, v.x, v.z); return { ...v, x, z }; }
  land(g: CanvasRenderingContext2D, v: View) {
    const k = v.k, q = k * v.dpr, world = () => g.setTransform(MIRROR * q, 0, 0, q, (v.w / 2 - MIRROR * v.x * k) * v.dpr, (v.h / 2 - v.z * k) * v.dpr), close = this.near(v); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#ece1cc'; g.fillRect(0, 0, v.w * v.dpr, v.h * v.dpr); world(); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.lineCap = g.lineJoin = 'round';
    // the left side of the picture is the west, and x runs west
    if (this.paper) { g.save(); g.translate(WEST, NORTH); g.scale(-1, 1); g.drawImage(this.paper, 0, 0, WEST - EAST, SOUTH - NORTH); g.restore(); } const l = this.lines.filter(b => this.seen(b.box, v, 40));
    if (k > .03) { g.strokeStyle = 'rgba(112,96,76,.34)'; for (const b of l) if (b.tier < 6) { g.lineWidth = Math.max(WIDE[b.tier], LEAST[b.tier] / k) + 1.5 / k; g.stroke(b.path); } } else { g.strokeStyle = 'rgba(112,96,76,.3)'; for (const b of l) if (b.tier === 4 || b.tier === 5) { g.lineWidth = LEAST[b.tier] / k + 1.3 / k; g.stroke(b.path); } }
    for (const b of l) if (b.tier < 6) { g.lineWidth = Math.max(WIDE[b.tier], LEAST[b.tier] / k); g.strokeStyle = INKS[b.tier]; g.stroke(b.path); }
    if (close) for (const [n, a] of AREAS.map((a, n) => [n, a] as const).filter(([n, a]) => a.id !== ID && this.seen(CORES[n], v)).sort((p, r) => this.away(CORES[p[0]], v) - this.away(CORES[r[0]], v))) {
      const s = this.sheet(a); if (!s) { this.want(a); continue; } if (k > .3 && !s.far) s.far = loadPacked(at(a, 'world/far.bin')).then(f => { s.carto.roofs(f); this.fresh(); }, () => {}); world(); g.save(); this.cut(g, CORES[n]); s.carto.land(g, this.view(a, v), true); g.restore();
    }
    if (close) { world(); g.save(); this.cut(g, OWN); this.carto.land(g, v, true); g.restore(); } world();
    for (const b of l) if (b.tier > 5) { const [ink, wide] = TIER_LINE[b.tier]; g.strokeStyle = ink; g.globalAlpha = close ? .5 : 1; g.lineWidth = Math.max(4, wide / k); if (b.tier === 6) g.setLineDash([5 / k, 3 / k]); g.stroke(b.path); g.setLineDash([]); } g.globalAlpha = 1;
    // the picture ends without an edge
    const S = 2600, C = 'rgba(236,225,204,'; for (const [x0, z0, x1, z1, x, z, w, h] of [[BOX.x0, 0, BOX.x0 + S, 0, BOX.x0 - 40, BOX.z0, S + 40, BOX.z1 - BOX.z0], [BOX.x1, 0, BOX.x1 - S, 0, BOX.x1 - S, BOX.z0, S + 40, BOX.z1 - BOX.z0], [0, BOX.z0, 0, BOX.z0 + S, BOX.x0, BOX.z0 - 40, BOX.x1 - BOX.x0, S + 40], [0, BOX.z1, 0, BOX.z1 - S, BOX.x0, BOX.z1 - S, BOX.x1 - BOX.x0, S + 40]]) { if (!this.seen([x, z, x + w, z + h], v)) continue; const f = g.createLinearGradient(x0, z0, x1, z1); f.addColorStop(0, C + '1)'); f.addColorStop(1, C + '0)'); g.fillStyle = f; g.fillRect(x, z, w, h); }
  }
  private away(r: Rect, v: View) { return Math.hypot((r[0] + r[2]) / 2 - v.x, (r[1] + r[3]) / 2 - v.z); }
  private cut(g: CanvasRenderingContext2D, r: Rect) { g.beginPath(); g.rect(r[0], r[1], r[2] - r[0], r[3] - r[1]); g.clip(); }
  names(g: CanvasRenderingContext2D, v: View, taken: number[][]) {
    const k = v.k; if (!this.hoods.length) { this.carto.names(g, v, taken); return; } const X = (x: number) => MIRROR * (x - v.x) * k + v.w / 2, Y = (z: number) => (z - v.z) * k + v.h / 2; g.setTransform(v.dpr, 0, 0, v.dpr, 0, 0); g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; const said = new Set<string>();
    const put = (t: string, x: number, y: number, size: number, ink: string, how = '700') => { if (x < -60 || y < -20 || x > v.w + 60 || y > v.h + 20) return false; g.font = `${how} ${size}px ${FONT}`; const w = g.measureText(t).width / 2, h = size * .62; if (taken.some(b => Math.abs(b[0] - x) < b[2] + w + 5 && Math.abs(b[1] - y) < b[3] + h + 2)) return false; taken.push([x, y, w + 5, h + 2]); g.strokeStyle = 'rgba(247,239,223,.85)'; g.lineWidth = 3.6; g.strokeText(t, x, y); g.fillStyle = ink; g.fillText(t, x, y); said.add(t); return true; };
    if (k < .085) for (const b of this.big) put(b.name, X(b.x), Y(b.z), k > .045 ? 16 : v.w < 760 ? 12 : 14, 'rgba(23,41,44,.95)');
    for (const h of this.lakes) if (h.r * k > 13) put(h.name, X(h.x), Y(h.z), Math.min(14, 9.5 + h.r * k * .03), '#2f6470', 'italic 600');
    this.carto.quarters(g, v, this.hoods.filter(h => !said.has(h.name)), taken); if (!this.near(v)) { this.carto.write(g, v, this.chains, taken, k > .06 ? 3 : k > .035 ? 4 : 5); return; }
    this.carto.streets(g, v, taken, (x, z) => own(x, z)); for (const s of this.shown(v)) this.carto.lend(s.carto).streets(g, this.view(s.area, v), taken, (x, z) => { const [hx, hz] = from(s.area, x, z); return has(s.rect, hx, hz) && !own(hx, hz); });
    this.carto.write(g, v, this.chains, taken, 4, (x, z) => !own(x, z) && !this.shown(v).some(s => has(s.rect, x, z)));
  }
  /** Name of the neighbourhood nearest to a place. */
  hood(x: number, z: number) { let n = '', d = 2600; for (const h of this.hoods) { const q = Math.hypot(h.x - x, h.z - z) - h.r * .6; if (q < d) { d = q; n = h.name; } } return n; }
}
