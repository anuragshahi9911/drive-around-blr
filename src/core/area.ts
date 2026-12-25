/** The city comes in areas of about ten by five and a half kilometres that overlap; one of them is loaded at a time. What belongs to one area only lies under public/a/<id>/ (pipeline/README-areas.md), everything else is shared.
 *  Which one: `?a=`, else the one whose own part holds `?ll=`, else the first. Workers are told by their name (`tag()`), because they have no address with a question in it. No three.js in here. */
export interface Area {
  id: string; /** On the title and on the map. */ name: string; /** For the line under the title. */ long: string; /** Longitude and latitude of x = 0, z = 0. */ origin: [number, number]; /** Tiles that exist: first and last+1 west, first and last+1 south. */ tiles: [number, number, number, number]; /** Lon, lat, lon, lat: the part this area owns; the rest it shares with its neighbours. */ core: [number, number, number, number];
  /** Where the first ride starts: x, z, the way one looks (degrees). */ start: [number, number, number]; /** The long flight in: seconds, eye x y z, looked at x y z. The first one is where it begins. */ tour?: number[][]
}
declare const __AREAS__: Area[];
interface Circle { x: number; z: number; r: number; open?: boolean }
export const AREAS: Area[] = typeof __AREAS__ === 'undefined' ? [] : __AREAS__;
const page = typeof document !== 'undefined', node = !page && typeof (globalThis as any).self?.name !== 'string';
/** What the page has told this worker. */
const told: { id: string; base: string; taken: Circle[] } | null = page || node ? null : (() => { try { return JSON.parse((self as any).name); } catch { return null; } })();
const inside = (b: number[], lon: number, lat: number) => lon >= b[0] && lon < b[2] && lat >= b[1] && lat < b[3];
/** The area that owns a place. */
export const owner = (lon: number, lat: number) => AREAS.find(a => inside(a.core, lon, lat));
function choose(): string {
  if (told) return told.id; if (node) return (globalThis as any).process?.env?.BLR_AREA ?? 'hsr'; const q = new URLSearchParams(location.search), a = q.get('a'); if (a && AREAS.some(v => v.id === a)) return a;
  const [lat, lon] = (q.get('ll') ?? '').split(',').map(Number); return (lon ? owner(lon, lat)?.id : undefined) ?? AREAS[0]?.id ?? 'hsr';
}
export const ID = choose(), AREA = AREAS.find(a => a.id === ID)!;
const base = page ? document.baseURI : told?.base ?? '';
/** The address of one of this area's files. For the tools in Node: what is in it, as an address. */
export const file = (f: string): string => {
  if (!node) return new URL(`a/${ID}/${f}`, base).href; const here = decodeURIComponent(new URL(import.meta.url).pathname), fs = (globalThis as any).process.getBuiltinModule('node:fs'); return 'data:application/octet-stream;base64,' + fs.readFileSync(`${here.slice(0, here.lastIndexOf('/src/'))}/public/a/${ID}/${f}`).toString('base64');
};
/** Houses for which a place of this area has a model of its own (places3d/taken.json). The page is given them by main.ts before anything asks; workers have them from the start. */
export const places: Circle[] = told?.taken ?? []; if (node) try { places.push(...JSON.parse(atob(file('places3d/taken.json').split(',')[1]))); } catch { /* none here */ }
/** The name for a worker: all it has to know. */
export const tag = () => JSON.stringify({ id: ID, base, taken: places });
/** Metres to the west and to the south of the area's middle, as pipeline/common.py has them, and back. */
const K = new Map<string, [number, number]>(), k = (a: Area) => { let v = K.get(a.id); if (!v) { const p = a.origin[1] * Math.PI / 180; K.set(a.id, v = [-(111412.84 * Math.cos(p) - 93.5 * Math.cos(3 * p)), 111132.92 - 559.82 * Math.cos(2 * p) + 1.175 * Math.cos(4 * p)]); } return v; };
export const xz = (lon: number, lat: number, a = AREA): [number, number] => [(lon - a.origin[0]) * k(a)[0], -(lat - a.origin[1]) * k(a)[1]];
export const lonlat = (x: number, z: number, a = AREA): [number, number] => [a.origin[0] + x / k(a)[0], a.origin[1] - z / k(a)[1]];
/** Metres by which a place lies outside the part an area owns; 0 inside. */
export const beyond = (x: number, z: number, a = AREA): number => { const [x1, z1] = xz(a.core[0], a.core[1], a), [x0, z0] = xz(a.core[2], a.core[3], a); return Math.max(x0 - x, x - x1, z0 - z, z - z1, 0); };
