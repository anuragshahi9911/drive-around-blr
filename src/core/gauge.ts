/** Numbers about how smoothly it runs, to be read out by whoever plays: pictures a second, the longest standstills, what the page and the card are busy with. Off until it is asked for (`?speed`, or "Speed numbers" in the pause). Nothing of it is sent anywhere. */
import type { Ctx } from './types';
export class Gauge {
  private box: HTMLElement | null = null; private last = 0; private times: number[] = []; private bad: [number, number][] = []; private next = 0; private t0 = 0; private n = 0; private held = 0; private worst = 0; private lost = 0;
  constructor(private ctx: Ctx) { document.addEventListener('visibilitychange', () => { this.last = 0; }); if (ctx.params.has('speed')) this.show(true); }
  get on() { return !!this.box; }
  show(on: boolean) {
    if (on === this.on) return; if (!on) { this.box!.remove(); this.box = null; return; }
    const b = this.box = document.createElement('div'); b.setAttribute('aria-hidden', 'true'); b.style.cssText = 'position:fixed;z-index:40;right:max(8px,env(safe-area-inset-right));top:calc(max(8px,env(safe-area-inset-top)) + 152px);padding:7px 10px;border-radius:8px;background:rgba(15,29,32,.78);color:#fffaf0;font:600 12px/1.45 ui-monospace,Menlo,monospace;white-space:pre;pointer-events:none;text-align:right'; document.body.append(b);
    this.times.length = 0; this.bad.length = 0; this.last = 0; this.t0 = performance.now(); this.n = this.held = this.worst = this.lost = 0;
  }
  /** Once a picture, at its beginning. ready: false while the city is still behind the title. */
  frame(now: number, ready: boolean) {
    if (!this.box) return; const d = this.last ? now - this.last : 0; this.last = ready ? now : 0; if (!d) return;
    this.times.push(d); if (this.times.length > 180) this.times.shift(); this.n++; if (d > 50) { this.held++; this.lost += d; this.bad.push([now, d]); if (d > this.worst) this.worst = d; } if (now < this.next) return; this.next = now + 500;
    const G = (this.ctx as any).governor, r = this.ctx.renderer as any, i = r.info.render, mean = this.times.reduce((a, b) => a + b, 0) / this.times.length, new_ = this.bad.filter(b => now - b[0] < 10000), mem = (performance as any).memory?.usedJSHeapSize, mins = (now - this.t0) / 6e4;
    this.box.textContent = [`${(1000 / mean).toFixed(0)} a second`, `last 10 s: ${new_.length} stops${new_.length ? `, worst ${Math.max(...new_.map(b => b[1])).toFixed(0)} ms` : ''}`, `all ${mins.toFixed(1)} min: ${this.held} stops`, `worst ${this.worst.toFixed(0)} ms`, `code ${G.now.code.toFixed(1)} card ${G.now.card ? G.now.card.toFixed(1) : '-'} ms`, `${this.ctx.quality} ${(((this.ctx as any).share ?? 1) * 100).toFixed(0)}% ${r.backend.isWebGPUBackend ? 'webgpu' : 'webgl'}`, `${i.drawCalls} draws ${(i.triangles / 1e6).toFixed(2)}M`, `card ${((r.info.memory?.total ?? 0) / 1e6).toFixed(0)} MB${mem ? ` page ${(mem / 1e6).toFixed(0)} MB` : ''}`].join('\n');
  }
}
