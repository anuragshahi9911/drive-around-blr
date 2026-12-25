/** The small stories: which are found, which one is near. */
import { file } from '../../core/area'; import { json } from '../../core/net';
export interface Find { t: string; s: string; x: number; z: number; r: number; found?: boolean }
export interface Keep { finds?: string[]; used?: string[]; quality?: string; volume?: number; hour?: number }
export const keep: Keep = (() => { try { return JSON.parse(localStorage.getItem('drivearoundblr') ?? '{}'); } catch { return {}; } })();
export const save = () => { try { localStorage.setItem('drivearoundblr', JSON.stringify(keep)); } catch { /* private windows */ } };
export class Finds {
  all: Find[] = []; count = 0; private rest = 0; ready: Promise<void>;
  constructor() { this.ready = json(file('journey/finds.json')).then((l: Find[]) => { const had = new Set(keep.finds ?? []); this.all = l; for (const f of l) if (had.has(f.t)) { f.found = true; this.count++; } }).catch(e => console.error('journey: no finds', e)); }
  /** Call a few times a second. Gives a story when one is near and the last one has had its time. */
  look(dt: number, x: number, z: number): Find | null { this.rest -= dt; if (this.rest > 0) return null; let best: Find | null = null, d = 1; for (const f of this.all) { if (f.found) continue; const q = Math.hypot(f.x - x, f.z - z) / f.r; if (q < d) { d = q; best = f; } } if (!best) return null; best.found = true; this.count++; this.rest = 9; keep.finds = [...new Set([...keep.finds ?? [], best.t])]; /* those of other areas stay */ save(); return best; }
  /** The nearest one still to be found. */
  next(x: number, z: number, max = 900): Find | null { let best: Find | null = null, d = max; for (const f of this.all) { if (f.found) continue; const q = Math.hypot(f.x - x, f.z - z); if (q < d) { d = q; best = f; } } return best; }
}
