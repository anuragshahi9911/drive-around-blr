/** Where people ride in Bengaluru, and on which part of the street. */
import { kerbside, type Edge, type Graph } from '../../core/graph'; export { kerbside };
/** How many two-wheelers a road carries, by its class; the big ones are never without. */
const CLASS: Record<string, number> = { trunk: 1, primary: 1, secondary: 1, tertiary: .8, residential: .13, unclassified: .1, living_street: .07 };
export function busy(g: Graph) { const p = new Float32Array(g.edges.length); for (const e of g.edges) if (e.ride && !e.tunnel && e.len >= 4) p[e.id] = CLASS[e.cls] ?? 0;
  return p; }
/** By the hour: to work, home from work, few at night. */
export const hourly = (h: number) => h < 5 ? .2 : h < 7 ? .5 : h < 21.5 ? 1 : h < 23 ? .7 : .4;
const PARK = 2.2, NOCAR = new Set(['motorway', 'motorway_link', 'trunk', 'trunk_link', 'busway', 'service']);
/** Metres right of the middle line, riding that way: the bicycle lane where one is painted (pipeline/x_ground.py, layout), else clear of the doors of parked cars. */
export function side(e: Edge, way: number) {
  if (kerbside(e)) return (way > 0 ? e.wr : e.wl) - .85;
  const w = way > 0 ? e.wr : e.wl, spare = e.wl + e.wr - e.lanes * 3 - (e.bike ? 1.7 : 0) - (e.rail === 1 && e.lanes < 3 ? 3 : 0), cars = !e.bridge && !NOCAR.has(e.cls) && spare >= (way > 0 ? 1.9 : 3.8) ? PARK : 0;
  const o = e.bike ? w - cars - (cars ? .825 : 1.175) : w - cars - (cars ? 1.05 : .95); return e.oneway ? Math.max(o, -e.wl + 1) : Math.max(o, Math.min(w * .42, 1.1));
}
/** How far from the middle line (to the right) somebody rides who shares the whole carriageway: u 0 at the kerb .. 1 beside the middle line, or beyond it when nobody minds. */
export function share(e: Edge, way: number, u: number) { const o = side(e, way), w = way > 0 ? e.wr : e.wl, inner = e.oneway ? -(way > 0 ? e.wl : e.wr) + 1.1 : Math.min(.9, w * .4); return o + (Math.min(inner, o) - o) * u; }
/** The wrong side: along the kerb over there, against everybody. */ export const against = (e: Edge, way: number) => -((way > 0 ? e.wl : e.wr) - .75);
/** On the footpath. */ export const path = (e: Edge, way: number) => (way > 0 ? e.wr : e.wl) + Math.min(1.1, Math.max(.7, e.walk * .5));
