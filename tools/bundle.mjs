/** 25 tiles to a file, in a finished build (src/core/net.ts reads them). Called by vite.config.ts after the squeezing. */
import { existsSync, readdirSync, readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs'; import { join } from 'node:path';
export function bundle(dist) { for (const id of readdirSync(join(dist, 'a'))) if (existsSync(join(dist, 'a', id, 'world/tiles'))) one(join(dist, 'a', id), id); }
function one(dist, id) {
  const from = join(dist, 'world/tiles'), to = join(dist, 'world/parts'), S = new Map(); mkdirSync(to, { recursive: true });
  for (const f of readdirSync(from)) { const [, k, i, j] = /^((-?\d+)_(-?\d+))\.bin$/.exec(f), s = `${Math.floor(i / 5)}_${Math.floor(j / 5)}`; if (!S.has(s)) S.set(s, []); S.get(s).push([k, readFileSync(join(from, f))]); }
  for (const [s, l] of S) { const at = {}; let o = 0; for (const [k, b] of l) { at[k] = [o, b.length]; o += b.length; } const h = Buffer.from(JSON.stringify(at)), n = Buffer.alloc(4); n.writeUInt32LE(h.length); writeFileSync(join(to, `${s}.bin`), Buffer.concat([n, h, ...l.map(x => x[1])])); }
  rmSync(from, { recursive: true }); console.log(`${id}: tiles in ${S.size} files`);
}
