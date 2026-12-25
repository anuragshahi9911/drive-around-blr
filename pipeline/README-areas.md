# Bangalore in areas

The city is cut into areas of about 9.7 x 5.6 km (38 x 22 tiles of 256 m). Each is a complete world of its own; the page holds one at a time, so memory stays the same however many there are. They overlap: each area **owns** its core box, and what lies round it is also in the neighbour.

## Where things are

| | |
|---|---|
| `public/areas.json` | the list: `id`, `name` ("Entering ..."), `short` (start button), `long` (title), `origin` (lon, lat of x = 0, z = 0), `tiles` (i0, i1, j0, j1), `core` (lon, lat, lon, lat), `start` (x, z, degrees), `tour` (only for a long flight of its own) |
| `public/a/<id>/` | everything the page loads for that area only: world, bridges, furniture (city.bin, boards), ground (marks, humps), light, far, shops (list, letters), places3d, rail (tracks, stations, trains), journey (places, search, stories, scooters, paper), sound/places.bin |
| `public/*` | shared: models, textures, sounds, code; `public/journey/all.bin` = main roads and places of all areas, for the search |
| `raw/city/` | the open map of the whole city (`fetch_city.py`, one Overture release for all) |
| `raw/a/<id>/` | the area's cut of it (`blr/`), neighbourhoods, shop names, caches of the far picture |
| `raw/stage/<id>/` | cached stages; delete a `.pkl` to redo it and what follows it |
| `pipeline/places/<id>.py` | models placed by hand (optional), run inside `x_places3d.py`; `places/hsr.py` shows how |

In the page `src/core/area.ts` says which area it is (`?a=`, else the core that holds `?ll=`, else the first) and gives addresses (`file('world/index.json')`). Every worker that needs the area gets `name: tag()`. Going over to another area: `src/features/journey/cross.ts`.

An area is in a build only when `public/a/<id>/world/index.json` exists and `areas.json` does not say `"open": false` about it (work under way; `BLR_ALL=1 npx vite build` takes it in all the same). Riders stay inside the areas that are in the build. A closed area's folder is left out of the finished build.

## A new area

1. Add it to `public/areas.json`. Keep `tiles` at `[-19, 19, -11, 11]`: the far picture, the paper map and the masks are made for that size. Neighbouring cores must touch without a gap or an overlap (the same number on both sides); keep a core 600 m or more inside its own tiles. `start` can be guessed first; choose it by looking (a wide street, looking along it).
2. Once for the whole city: `python3 pipeline/fetch_city.py`.
3. `pipeline/area.sh <id>`; give a step to begin there: `pipeline/area.sh <id> ground`.
4. Optional: `pipeline/places/<id>.py`, more in `PLACES` and `FINDS` of `tools/journey/blr.py` (each entry only counts in the area whose tiles hold it), then `pipeline/area.sh <id> places`.
5. `npx vite build`; look at it with `?a=<id>&ll=lat,lon,compass`.

## A model made by hand

Two files, both your own, so that several people can work side by side:

1. **The model**: a new file `src/features/places3d/more/<group>.ts`. It is found by itself (glob in `list.ts`); nothing else has to be changed.
   ```ts
   import type { Landmark, Shape } from '../kit'; import type { More } from '../list'; import { plain, text } from '../tools';
   function clocktower(s: Shape, o: Landmark) { s.paint(plain(0xd8c49a)); s.prism(o.ring, 0, o.h as number); if (s.lod) return; /* the fine parts */ s.solid(0, 0, 2); text(s, o.sign, 0, 4, 2.1, 5); }
   export const kinds: Record<string, More> = { clocktower: { build: clocktower, near: 260, mid: 900 } };      // metres; hide: not drawn beyond; land: metres of ground it has to know (s.ground, s.klass)
   ```
   `s.lod`: 0 from the street, 1 some streets away, 2 on the skyline. Keep them near 30 000, 5 000 and 400 triangles. `kit.ts` has the shapes, `parts.ts` columns, arches, roofs, lattices, `tools.ts` walls and letters. A name of a kind may exist only once.
2. **Where it stands**: `pipeline/places/<id>.py` of its area, run inside `x_places3d.py`.
   ```py
   i = near(12.97573, 77.57204)                       # the house of the map at lat, lon
   built('Clock Tower', i, 'clocktower', sign=sign('CLOCK TOWER', 'shop', 'ಗಡಿಯಾರ ಗೋಪುರ'))      # stands on its outline (o.ring, o.holes, o.front) and takes its place
   x, z = ll(12.9761, 77.5725); clear(x, z, 12, 'Clock Tower'); spot('Statue', 'statue', x, z, towards(0, 1), 6, 9)      # free on the ground, houses within 12 m left out
   ```
   `built` and `clear` write `taken.json`, so nothing stands twice; `places_auto.py` keeps away from all of it. Then `pipeline/area.sh <id> places`, and look with `?a=<id>&ll=lat,lon,compass`.

## Neighbourhoods, open ground, checks

- `locality.py`: which quarter is of which character (petes, cantonment, old layouts, crowded quarters, villages, industry, tech parks, wide streets) and what follows from it: the look of single houses (`look`, drawn by `src/features/houses/blr.ts`), how many shops and which, the trees. A quarter that comes out wrong: add a circle to `KNOWN`. `python3 pipeline/locality.py` counts.
- `s4_buildings.py`: `marks()` finds temples, mosques, churches, schools, hospitals, malls and cinemas in the list of places; every front keeps a footpath; houses are cut back from roads, rails, lakes and each other.
- `places_auto.py` (inside `x_places3d.py`): parks, playgrounds, walls of schools and burial grounds, shrines, drains, building sites, empty sites, bus stands, water towers, masts, pylons. Drawn by `more/auto.ts`, one mesh for a square of 128 m; `MOST` holds how much a square may carry.
- `audit_place.py`: what stands where it cannot. After any change to the outlines run the area again from `world` (all later steps count houses by number).

The metro and the railway: `rails.py` holds the lines, every station with its Kannada name, and which tracks of the map belong to what. `x_places3d.py` makes the viaducts, stations and ways down of the metro (all lines, open or being built), step `rail` (`x_rail.py`, after it) everything on the ground and all trains; `x_bridges.py` keeps decks 6.2 m over the rails, `x_tidy.py` takes trees, poles, carts and wires off the tracks (`rails.on(points, metres)`). When a line opens, change `OPEN` in `rails.py`. More in `docs/rail.md`.

Single scripts: `BLR_AREA=<id> python3 -W ignore pipeline/x_....py`. Without `BLR_AREA` it is HSR.

Needs from outside: `BLR_OV` (default `/home/user/ov`: `trees.npy` = every tree of the city, `bld.pq`, `infra.pq` ... for the distance), `BLR_DEM` (heights, 15 m; `s1_read.py`), and Noto Sans Kannada as `/tmp/kn/kn700.ttf`, `kn900.ttf`.

### Street names
`names.py build` (once for the city, about 5 minutes, needs 4 GB) writes `raw/city/names.pkl`; `s2_streets.graph()` puts the names on every area by itself (`e['name']` shown, `e['map']` what the map says, `e['sure']`). In an area made before that: `x_hoods.py`, `names.py again`, `x_furniture.py`, `x_tidy.py`, `x_low.py`, `x_search.py`. `x_all.py` makes the city-wide search and does not wait for the areas. Neighbourhood names come from `x_hoods.city()` (`raw/city/hoods.pkl`; delete it after a change).

## The extra map file
A BBBike extract of OpenStreetMap, called "the owner's map file" in the scripts and not in Git (24 December 2026, 77.462-77.761 E, 12.861-13.061 N, one `.gpkg`). `python3 -I pipeline/extra.py <file.gpkg>` (75 s, needs `raw/city/*.pq`) writes `raw/city/extra.pkl` with what is new or more exact in it; every stage takes it from there if it exists and does as before if not (`BLR_NOEXTRA=1`: as if it did not). `gpkg_compare.py` prints how it differs from Overture. Tag values are checked against what they may be (`clean()`); a name from it is a mapped name (`e['sure']` 1), one that `names.py` worked out never replaces it.

| what | where it goes |
|---|---|
| 329 stretches of road that no road of Overture runs along (no construction, proposed, corridor), 19 names | `s1_read.read_osm()`; road numbers from 900000 |
| surface, smoothness, lanes, width of roads (the value that holds for most of an Overture road) | `s1_read.more_tags()`; `x_ground.py`: earth roads (bed 9 = stuff 10 of `shader.ts`), concrete, blocks, potholes by `ROUGH` |
| other names of streets | only to be found by: `streets` in `search.bin`, `alts` in `all.bin` |
| speed breakers, tables, rumble strips | `CALM` in `x_ground.py`: across their street; an invented breaker within 70 m on the same piece goes |
| temples, churches, mosques, schools, hospitals, hotels, cinemas, police ... | `s4_buildings.mapped_marks()`, before the list of places; what is mapped as something else is never a place of worship, nor what is called a hotel or a clinic (`NOTHOLY`) |
| shops, offices, places to eat | `s4_buildings.stalls()`, `merged()`: one shop in both lists stands where the map has it |
| Kannada names | `x_shops_kn.REAL`, before the dictionary, for all signs; left out where the Kannada does not say the same as the English (`_fits`) |
| single trees and rows | `s5_things.mapped()`: exactly there, kind from the species, height from the tag, else what the satellite saw; others within 4 m go |
| grounds (markets, petrol bunks, temples ...), houses Overture lacks, storeys, colours, names of houses | `read_osm()`; market stalls in `places_auto.py`; bunks first in `x_places3d.py` |

In an area made before: delete `osm graph road parcels decks places buildings covers ground things` `.pkl` in `raw/stage/<id>/` (and `dem.pkl`, for new lakes; `dem_raw.pkl` and `metro.pkl` stay), then `pipeline/area.sh <id> world`. `lit` and the denomination are read and not used yet; no shop has its own look or logo from it. Street names and search of the whole city: `x_all.py` once.
