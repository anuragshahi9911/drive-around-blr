/** What an office can wear (clothes() in build.ts). */
import type { StyleName } from './styles';
/** All parts are optional; what is left out comes from the family `f` (F in build.ts). Colours '#rrggbb'. Lengths in metres. */
export interface Look {
  /** Who draws it: tower (default), flats, loft, old, works, civic; h = homes: flats up to 40 m, a tower above. */ m?: 't' | 'f' | 'l' | 'o' | 'w' | 'c' | 'h'; /** Family. */ f?: string; /** Wall. */ c?: string; /** Second colour: panels, spandrels. */ t?: string; /** Colour of the glass, a number of GLASS. */ g?: number;
  /** Width of a bay, height of a floor, blank ends of a wall. */ b?: number; h?: number; e?: number; /** Opening in a cell, shares of 1. */ o?: [number, number, number, number]; st?: StyleName; blank?: StyleName;
  /** Balconies: 1 stacks, 2 corners, 3 all along, 4 many. */ y?: number; /** Piers in front of the wall: width, depth. */ pier?: [number, number]; /** Wall folded into bays: width, depth, windows on the front. */ d?: [number, number, number]; /** Folds shift every so many floors. */ dn?: number;
  /** Ground floor: 1 = flush glass, 2 = plain wall. */ r?: number; /** Its colour. */ lc?: string; /** Height of the ground floor. */ lh?: number;
  /** Top: 'screen' glass goes up past the roof, 'louvre', 'plain', 'band'. */ k?: 'screen' | 'louvre' | 'plain' | 'band'; /** Height of it. */ kh?: number; /** The top edge slopes: metres it falls, and the compass bearing towards which it falls. */ z?: [number, number];
  /** Steps in: [metres above the pavement (from the top when negative), metres in]. */ s?: [number, number][]; /** Sloping cap: height, how far it comes in, colour, style. */ cap?: [number, number, string, StyleName]; /** Mast on the roof, m. */ x?: number;
  /** Lower part in other clothes: up to this height; `in` = how far the tower stands back on it. */ pod?: Look & { up: number; in?: number }; /** Braces every so many floors. */ a?: number; /** Scheme of flats 0-3. */ v?: number; /** Machine floor half way up. */ mech?: boolean;
}
