/** From one area of the city into the next (core/area.ts). The page is loaded anew, because only that surely gives back all memory of the old area: fog comes over the picture, the address says where one was, how fast and at what hour, and the fog opens at the same spot in the other area. */
import type { Ctx } from '../../core/types'; import { AREA, AREAS, ID, beyond, lonlat, owner, xz, type Area } from '../../core/area'; import { picked } from '../../core/tiers';
/** Metres past the line at which one goes over, so that nobody who rides along it goes to and fro. */ const PAST = 40;
const asked = new URLSearchParams(location.search), num = (k: string) => { const v = Number(asked.get(k)); return asked.has(k) && Number.isFinite(v) ? v : undefined; };
/** How one has come in: null when not from another area. */
export const came = asked.has('from') && (asked.has('at') || asked.has('ll')) ? (() => { let [x, z, yaw] = (asked.get('at') ?? '0,0,0').split(',').map(Number); if (!asked.has('at')) { const [la, lo, c] = asked.get('ll')!.split(',').map(Number); [x, z] = xz(lo, la, AREA); yaw = -(c || 0); /* a place pressed on the title page */ } return { x, z, yaw: (yaw || 0) * Math.PI / 180, y: num('y'), v: Math.max(-3, Math.min(25, num('v') ?? 0)), day: num('day'), /** What the fog says one enters. */ name: (asked.get('name') ?? '').slice(0, 60), foot: asked.has('foot'), third: asked.has('third'), /** Not a line that was crossed but a place that was picked: the nearest street there. */ pick: asked.has('pick') || asked.has('ll') }; })() : null;
/** It did not work here once: then the edge is the edge. */ let shut = false; export const closed = () => shut;
/** The area that a rider at this place should go over to. */
export function next(x: number, z: number): Area | null { if (shut || AREAS.length < 2 || beyond(x, z) < PAST) return null; const o = owner(...lonlat(x, z)); return o && o !== AREA ? o : null; }
/** Whether this page can load itself again: not when it was written into its frame and has no address of its own. */
const able = () => /^(https?|file):$/.test(location.protocol);
/** Goes. `day`: seconds of the day's clock, below 0 when it stands. `name`: the neighbourhood, for the fog on the other side. `then`: called if after a while we are still here. */
export function over(ctx: Ctx, to: Area, at: { x: number; z: number; yaw: number }, day: number, pick: boolean, name: string, then: () => void) {
  const fail = () => { shut = true; then(); }; if (!able()) return fail(); const r = ctx.ride, f = ctx.foot, u = new URLSearchParams(), [lon, lat] = lonlat(at.x, at.z), [x, z] = pick ? [at.x, at.z] : xz(lon, lat, to), own = (ctx as any).eyes, hour = (ctx as any).hour, n = (v: number, d: number) => v.toFixed(d);
  u.set('a', to.id); u.set('from', ID); u.set('at', [n(x, 2), n(z, 2), n(at.yaw * 180 / Math.PI, 1)].join()); if (name !== to.name) u.set('name', name); if (pick) u.set('pick', '1'); else { u.set('v', n(r.speed, 2)); u.set('y', n(r.y, 2)); if (f?.on) u.set('foot', '1'); }
  if (own?.third) u.set('third', '1'); if (day >= 0) u.set('day', n(day, 0)); if (hour !== undefined) u.set('hour', n(hour, 2)); if (picked.q) u.set('q', picked.q); for (const k of ['only', 'skip', 'webgl', 'webgpu', 'aa']) if (ctx.params.has(k) && asked.has(k)) u.set(k, asked.get(k)!);
  try { location.replace(`?${u}`); } catch (e) { console.warn('no way over', e); return fail(); } setTimeout(fail, 12000);
}
/** Nobody should pass on, or load again, an address that throws them into the middle of a street at 30 km/h. */
export function tidy() { try { history.replaceState(null, '', `${location.pathname}?a=${ID}`); } catch { /* a frame that may not */ } }
