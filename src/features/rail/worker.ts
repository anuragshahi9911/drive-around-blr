/** Builds one square of the railway, or one car of a train, at one level of detail and hands back plain arrays. */
import { Shape } from '../places3d/kit'; import { cell, type Cell } from './cell'; import { cars } from './models';
let cells: Cell[] = [], signs: Record<string, number[]> = {};
self.onmessage = (e: MessageEvent) => {
  if (e.data.cells) { cells = e.data.cells; signs = e.data.signs; return; } const { id, n, lod, car, head } = e.data;
  try { const s = new Shape(lod); car ? cars[car](s, head, signs) : cell(s, cells[n], signs); const out = s.done(); (self as any).postMessage({ id, out, solids: lod || car ? null : s.solids }, [out.position, out.normal, out.color, out.kind, out.win, out.uv, out.index].map(b => b.buffer)); } catch (x: any) { (self as any).postMessage({ id, error: String(x?.stack ?? x) }); }
};
