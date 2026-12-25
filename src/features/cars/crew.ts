/** Real people in the autorickshaws close by: a driver in khaki and one or two behind, who move and look about; further off the still figures of the mesh do (Car.crew says which). */
import type { Ctx } from '../../core/types'; import { AUTO } from './kinds'; import type { Car } from './traffic';
interface Crew { car: Car; folk: { g: any; x: number; z: number }[] }
/** Metres at which they get in and out. */ const NEAR = 24, GONE = 30, MOST = 5, crews: Crew[] = [];
const quit = (ctx: Ctx, k: number) => { const c = crews[k]; for (const f of c.folk) ctx.guests!.drop(f.g); c.car.crew = false; crews[k] = crews[crews.length - 1]; crews.pop(); };
/** Every frame, before the fleet is drawn. */
export function crew(ctx: Ctx, cars: Car[]) {
  const g = ctx.guests; if (!g?.ready || !g.has('driver')) return; const e = ctx.camera.position;
  for (let k = crews.length - 1; k >= 0; k--) { const c = crews[k].car; if (!cars.includes(c) || c.k !== AUTO || Math.hypot(c.x - e.x, c.z - e.z) > GONE || c.here < .9) quit(ctx, k); }
  for (const c of cars) { if (crews.length >= MOST) break; if (c.k !== AUTO || c.crew || c.here < .98 || Math.hypot(c.x - e.x, c.z - e.z) > NEAR) continue; const at = { x: c.x, y: c.y, z: c.z, yaw: c.yaw }, driver = g.take({ seed: c.id * 7 + 1, role: 'driver', clip: 'driver', ...at }); if (!driver) break; const folk = [{ g: driver as any, x: 0, z: 0 }]; if (c.id % 5 <= 2) for (const x of c.id % 5 === 0 ? [.27, -.27] : [.05]) { const p = g.take({ seed: c.id * 13 + (x * 100 | 0) + 40, role: 'any', clip: 'passenger', ...at }); if (p) folk.push({ g: p, x, z: -.86 }); } for (const f of folk) f.g.fade = 1; c.crew = true; crews.push({ car: c, folk }); }
  for (const { car: c, folk } of crews) { const q = c.q as any; for (const f of folk) { // the seat, turned with the body of the car
    const x = f.x, z = f.z, tx = 2 * (q[1] * z), ty = 2 * (q[2] * x - q[0] * z), tz = -2 * (q[1] * x), b = f.g; b.x = c.x + x + q[3] * tx + q[1] * tz - q[2] * ty; b.y = c.y + q[3] * ty + q[2] * tx - q[0] * tz; b.z = c.z + z + q[3] * tz + q[0] * ty - q[1] * tx; b.yaw = Math.atan2(2 * (q[0] * q[2] + q[3] * q[1]), 1 - 2 * (q[0] * q[0] + q[1] * q[1])); b.rx = -Math.asin(Math.max(-1, Math.min(1, 2 * (q[1] * q[2] - q[3] * q[0])))); b.rz = Math.atan2(2 * (q[0] * q[1] + q[3] * q[2]), 1 - 2 * (q[0] * q[0] + q[2] * q[2])); b.fade = c.here; } }
}
