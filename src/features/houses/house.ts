/** What others want to know of a house (features/ground: where a car drives in; core/yards.ts): nothing but the gates. blr.ts draws the houses. */
import type { Building } from '../../core/shapes'; import type { TileData } from '../../core/tile'; import type { Plan, Run } from './plan'; import { plan, pavement } from './plan'; import { wallBefore } from './blr';
/** t: 1 a gate for cars. */
export interface Gap { a: number; b: number; t: number } export interface Front { run: Run; cols: never[]; gaps: Gap[]; fire: number }
export class House {
  b!: Building; id = 0; kind = 0; plan!: Plan; pave!: (x: number, z: number) => number; area = 0; fronts: Front[] = []; y1 = 0; gy = 0;
  set(b: Building, t: TileData): boolean {
    this.b = b; this.id = b.id; this.kind = b.kind; this.fronts.length = 0; const pl = this.plan = plan(b, false), m = pl.main; this.pave = pavement(t, b); this.y1 = this.gy = b.lo; if (!m) return false;
    const g = wallBefore(b, m, t); if (g) this.fronts.push({ run: m, cols: [], gaps: [{ a: g.a, b: g.b, t: 1 }], fire: -1 }); return true;
  }
}
