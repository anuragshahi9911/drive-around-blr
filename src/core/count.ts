/** Nothing is counted and nothing is sent: this copy keeps no record of anybody. Only the two answers the start needs are left (ride-around-sf had its counter here). */
import { start as begin } from './begin'; import type { Ctx } from './types';
export function count(_name: string, _facts?: Record<string, unknown>) {}
export function counting(_ctx: Ctx) {}
/** The graphics card goes away, now or later, also while all still loads (what the player sees then: lost.ts). */
export function losing(r: any, _quality: string) { const lost = r.onDeviceLost, mine = r.onDeviceLost = (i: any) => { lost?.call(r, i); if (r.onDeviceLost === mine) begin()?.fail('graphics lost'); }; }
/** The start broke. Is it because nothing can be drawn here at all? Then no second try helps. */
export function cannot(_e: unknown) { try { return !document.createElement('canvas').getContext('webgl2'); } catch { return true; } }
