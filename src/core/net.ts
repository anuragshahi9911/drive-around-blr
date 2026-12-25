/** Everything the game asks the server for. A line that drops, or a server that does not answer for a moment (22 Dec: a phone got 504 three times within one second and stood before a broken start), must not leave a hole in the city or end the start: it is asked for again for about ten seconds, each time a little later. No three.js in here: workers use it too. */
const WAIT = [300, 700, 1500, 3000, 5000], again = (n: number) => new Promise<void>(ok => setTimeout(ok, WAIT[n] * (.8 + Math.random() * .4)));
/** What will not change by asking again: the file is not there, or not for us. */
const lasting = (status: number) => status < 500 && ![408, 425, 429].includes(status);
/** Fetches and reads. `read` runs within the tries too, because a line can also drop in the middle of a file. */
export async function get<X>(url: string | URL, read: (r: Response) => Promise<X>, how: RequestInit = {}): Promise<X> {
  for (let n = 0; ; n++) { let over = n >= WAIT.length; try { const r = await fetch(url, n ? { ...how, cache: 'reload' } : how); if (!r.ok) { over ||= lasting(r.status); throw new Error(`${url}: ${r.status}`); } return await read(r); } catch (e) { if (over) throw e; await again(n); } }
}
export const json = (url: string | URL): Promise<any> => get(url, r => r.json());
const whole = (url: string | URL, how?: RequestInit): Promise<ArrayBuffer> => get(url, r => r.arrayBuffer(), how);
/** In the finished build 25 tiles lie in one file, world/parts/<i>_<j>.bin (tools/bundle.mjs): u32 length of a list, the list {"i_j": [from, length]}, the tiles. Only the list and the tiles that are wanted are fetched (a street needs a few dozen of 1,200), and kept on the device: browsers do not keep pieces of a file by themselves. KEPT: another number when the tiles themselves have changed. */
const PACK = 5, HEAD = 4096, KEPT = 'drivearoundblr-tiles-1'; type Sheet = { at: Record<string, [number, number]>; from: number; /** The whole file, where a server knows no pieces. */ b?: ArrayBuffer }; const sheets = new Map<string, Promise<Sheet>>();
let store: Promise<Cache | null> | undefined; const kept = () => store ??= (async () => { try { return await caches.open(KEPT); } catch { return null; /* private windows, plain http */ } })();
/** Bytes a to b of a file (b not included), from the device if they have been here before; `all` when the server sent the whole file instead. */
async function piece(url: string, a: number, b: number): Promise<{ b: ArrayBuffer; all: boolean }> {
  const c = await kept(), key = `${url}?${a}-${b}`; try { const r = await c?.match(key); if (r) return { b: await r.arrayBuffer(), all: false }; } catch { /* then from the server */ }
  let all = false; const got = await get(url, r => { all = r.status !== 206; return r.arrayBuffer(); }, { headers: { Range: `bytes=${a}-${b - 1}` } }); if (!all) void c?.put(key, new Response(got.slice(0))).catch(() => { /* no room */ }); return { b: got, all };
}
const list = (b: ArrayBuffer, n: number) => ({ at: JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), from: 4 + n });
async function sheet(url: string): Promise<Sheet> { let { b, all } = await piece(url, 0, HEAD); const n = new DataView(b).getUint32(0, true); if (!all && 4 + n > b.byteLength) ({ b, all } = await piece(url, 0, 4 + n)); return { ...list(b, n), b: all ? b : undefined }; }
export const bytes = async (url: string | URL, how?: RequestInit): Promise<ArrayBuffer> => {
  const m = import.meta.env.PROD ? /^(.*\/world\/)tiles\/((-?\d+)_(-?\d+))\.bin$/.exec(String(url)) : null; if (!m) return whole(url, how);
  const k = `${m[1]}parts/${Math.floor(+m[3] / PACK)}_${Math.floor(+m[4] / PACK)}.bin`; let p = sheets.get(k); if (!p) { p = sheet(k); sheets.set(k, p); p.catch(() => sheets.delete(k)); if (sheets.size > 12) sheets.delete(sheets.keys().next().value!); }
  const { b, at, from } = await p, q = at[m[2]]; if (!q) throw new Error(`${url}: 404`); const a = from + q[0]; if (b) return b.slice(a, a + q[1]); const r = await piece(k, a, a + q[1]); return r.all ? r.b.slice(a, a + q[1]) : r.b;
};
/** A piece of the game's code (`import()`): asked for again in the same way. */
export async function code<X>(load: () => Promise<X>): Promise<X> { for (let n = 0; ; n++) try { return await load(); } catch (e) { if (n >= WAIT.length || !(e instanceof TypeError)) throw e; await again(n); } }
/** A worker. If its code does not come, it is asked for again and told everything once more that it was told; the browser reports that with a bare event, while a mistake in the code comes with a message and is passed on. Until the first answer, what is sent is copied and not handed over, so that it is still here for a second try. */
export function hire(make: () => Worker): Worker {
  const sent: any[] = []; let w: Worker, n = 0, up = false, gone = false; const me: any = { onmessage: null, onerror: null, postMessage(m: any, move?: Transferable[]) { if (up) return w.postMessage(m, move ?? []); sent.push(m); w.postMessage(m); }, terminate() { gone = true; w.terminate(); sent.length = 0; } };
  const start = () => { w = make(); w.onmessage = e => { up = true; sent.length = 0; me.onmessage?.(e); }; w.onerror = e => { if (up || e.message !== undefined || n >= WAIT.length) return me.onerror?.(e); w.terminate(); void again(n++).then(() => { if (gone) return; start(); for (const m of sent) w.postMessage(m); }); }; };
  start(); return me as Worker;
}
