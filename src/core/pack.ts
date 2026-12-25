/** Packed files (see unpack.ts). In a worker they are unpacked right there, for the page a worker does it. */
import { unpack, type Packed } from './unpack'; import { hire } from './net'; import { lean } from './image'; export type { Arr, Packed } from './unpack';
let hand: Worker | undefined, ids = 0; const waiting = new Map<number, [(m: Packed) => void, (e: Error) => void]>();
/** On a phone the worker goes home when nothing has been asked for a while: what it unpacked lies in its memory until some later clean-up, and iOS counts that against the page. The next file hires another. */
let bell: ReturnType<typeof setTimeout> | undefined; const rest = () => { if (!lean.on || waiting.size) return; clearTimeout(bell); bell = setTimeout(() => { if (waiting.size) return; hand?.terminate(); hand = undefined; }, 400); };
export function loadPacked(url: string): Promise<Packed> {
  if (typeof document === 'undefined') return unpack(url);
  if (!hand) { hand = hire(() => new Worker(new URL('./pack.worker.ts', import.meta.url), { type: 'module' })); hand.onmessage = ({ data: { id, m, error } }) => { const [ok, no] = waiting.get(id)!; waiting.delete(id); m ? ok(m) : no(new Error(error)); rest(); }; hand.onerror = e => { for (const [, no] of waiting.values()) no(new Error(`unpacking: ${e.message}`)); waiting.clear(); }; }
  return new Promise((ok, no) => { waiting.set(++ids, [ok, no]); hand!.postMessage({ id: ids, url: new URL(url, document.baseURI).href }); });
}
