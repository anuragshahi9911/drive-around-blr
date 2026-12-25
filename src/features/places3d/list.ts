/** Who builds what: the `kind` of a place in public/places3d/places.json. */
import type { Landmark, Shape } from './kit'; import { tech } from './office'; import { arch, bda, booth, bunk, club, police, store } from './town'; import { hanuman } from './hanuman'; import { shore } from './shore'; import { entry, metro, station } from './metro';
export type Builder = (s: Shape, o: Landmark, boards: number[][]) => void;
/** A model of a file in more/: what builds it, and the metres that KIND of index.ts gives for the others (near, mid, hide, land). */
export interface More extends Partial<Landmark> { build: Builder }
export const builders: Record<string, Builder> = { tech, arch, bda, booth, bunk, club, police, store, hanuman, shore, metro, station, entry };
// every more/*.ts brings its own kinds: export const kinds: Record<string, More>. Nothing else has to know of them (pipeline/README-areas.md)
export const more: Record<string, Partial<Landmark>> = {};
for (const m of Object.values(import.meta.glob('./more/*.ts', { eager: true })) as { kinds?: Record<string, More> }[]) for (const [k, { build, ...far }] of Object.entries(m.kinds ?? {})) { if (builders[k]) throw new Error(`places3d: two kinds are called ${k}`); builders[k] = build; more[k] = far; }
