/** Who stands behind the carts, borrowed from ctx.guests: only the nearest ones are there. */
import type { Ctx } from '../../core/types'; import type { Guest } from '../../core/guests'; import { rnd } from '../../core/shapes';
interface Post { key: string; x: number; z: number; yaw: number; seed: number; g: Guest | null; away: boolean; next: number; score: number }
const DO = ['idle', 'take', 'look', 'talk', 'bent', 'idle'], IN = 60, OUT = 78;
export class Sellers {
  posts: Post[] = []; count = 0; private tick = 0; constructor(private ctx: Ctx) { }
  add(key: string, L: number[]) { for (let k = 0; k < L.length; k += 3) this.posts.push({ key, x: L[k], z: L[k + 1], yaw: L[k + 2], seed: Math.round(Math.abs(L[k] * 13 + L[k + 1] * 7)), g: null, away: false, next: 0, score: 1e9 }); }
  remove(key: string) { this.posts = this.posts.filter(p => { if (p.key === key) this.leave(p); return p.key !== key; }); }
  private leave(p: Post) { if (p.g) { this.ctx.guests!.drop(p.g); p.g = null; this.count--; } p.away = false; }
  frame(dt: number, most: number) {
    const G = this.ctx.guests; if (!G?.ready || !this.posts.length) return; const now = this.ctx.time, c = this.ctx.camera.position;
    for (const p of this.posts) { const g = p.g; if (!g) continue; g.fade = Math.max(0, Math.min(1, g.fade + (p.away ? -dt : dt) / .6)); if (p.away && g.fade <= 0) { this.leave(p); continue; } if (now > p.next) { const n = DO[Math.random() * DO.length | 0], clip = G.has(n) ? n : 'idle'; if (clip !== g.clip) G.play(g, clip, .4); g.talking = clip === 'talk'; p.next = now + 4 + Math.random() * 7; } }
    if (this.tick++ % 13) return; let a: Post | null = null, z: Post | null = null;
    for (const p of this.posts) { const d = Math.hypot(p.x - c.x, p.z - c.z, (c.y - 2) * .3); p.score = d > OUT || rnd(p.seed, 1) < .06 ? 1e9 : d - (p.g ? 7 : 0); if (p.g) { p.away = p.score > 1e8; if (!p.away && (!z || p.score > z.score)) z = p; } else if (p.score < IN && (!a || p.score < a.score)) a = p; }
    if (this.count > most && z) { z.away = true; return; } if (!a) return; if (this.count >= most) { if (z && z.score > a.score + 9) z.away = true; return; }
    const g = G.take({ seed: a.seed, role: 'vendor', clip: 'idle', x: a.x, y: this.ctx.world.ground(a.x, a.z).y, z: a.z, yaw: a.yaw }); if (!g) return; g.fade = 0; a.g = g; a.away = false; a.next = now + 1 + Math.random() * 5; this.count++;
  }
}
