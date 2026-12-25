# Drive Around BLR: notes for a coding agent

Written 25 Dec 2026 for the code of the version released on drivearoundblr.in.
Points marked (not verified) come from earlier work notes and were not re-checked for this file.

## What it is
- A browser ride in three.js 0.188 (WebGPU, falls back to WebGL 2), TypeScript and Vite. The map pipeline is Python plus some Node.
- Built on https://github.com/asadbekdev/ride-around-sf (MIT). Most of docs/ still describes San Francisco. For Bangalore, read README.md and `pipeline/README-areas.md` first, then `docs/HOW.md`.

## Where the data came from
| Data | Source | Licence |
|---|---|---|
| Roads, buildings, land, water, shops and places | Overture Maps, release 2026-12-16.0 (includes OpenStreetMap, Google Open Buildings, Microsoft, Meta). Fetched by `pipeline/fetch_city.py`, box 77.440 to 77.810 E, 12.800 to 13.170 N | ODbL 1.0; places CDLA Permissive 2.0 / Apache 2.0 |
| Extra roads, mapped trees, shop spots, Kannada names, speed breakers, surfaces | OpenStreetMap, from a BBBike extract (a `.gpkg` file). Read by `pipeline/extra.py` | ODbL 1.0 |
| Building heights | Google Open Buildings 2.5D Temporal, 2023 | CC BY 4.0 |
| Trees | Meta / WRI High Resolution Canopy Height Maps | CC BY 4.0 |
| Ground height | Google GEM-15 v1, 15 m, via GitHub Rajasivaranjan/bengaluru-15m-dem | CC BY 4.0 |
| Far land colours | ESA WorldCover 2021 | CC BY 4.0 |
| Textures, models, sounds, fonts | Listed one by one in `public/credits.json` | per item |

No Google Maps or Street View content is used in this version. Building fronts are designed, not copies. Many heights are estimates, some Kannada is rule-made, and potholes are simulated.
Keep the OpenStreetMap credit visible. A changed version of the ODbL map data that you publish must stay under ODbL.

## What is not in Git
- `public/a/`: the finished city data, 1.3 GB. The type check and the build work without it, the game does not. Models, textures and sounds in the rest of `public/` are here.
- `raw/`: downloaded map data and cached stages. Needed only to regenerate the map.
- The build compresses the data files. It also accepts data that has been through that already (tiles in `world/parts`) and leaves it as it is; `tools/squeeze.mjs` by itself refuses such files.
- To regenerate an area you also need the city tree file and canopy map (`BLR_OV`), the heights (`BLR_DEM`), and Kannada fonts `kn700.ttf` and `kn900.ttf` in `/tmp/kn`. The default paths in the scripts belong to the old build machine, so set your own.

## Commands (`dev` and `preview` need `public/a/` to show a city)
    npm install
    npm run dev
    npx vite preview               # shows what is in dist/
    npm run check                  # types
    npm run build                  # types, then the game into dist/
    pipeline/area.sh <id> [step]   # rebuild one area; `python3 pipeline/fetch_city.py` once first
Open a spot with `?a=<area id>&ll=lat,lon,compass`. Pause menu > Speed numbers, or `?speed`, shows performance.

## Traps
- **The world is mirrored on purpose.** x is metres WEST, and the canvas is flipped back with CSS. This gives left-hand traffic. See `src/core/mirror.ts` before touching steering, letters, sound pan or the map.
- The city is 25 overlapping areas in `public/areas.json`. Only one is loaded at a time. Crossing over is in `src/features/journey/cross.ts`.
- Never import a value from a worker file into page code. It caused an endless 404 loop; `vite.config.ts` now fails the build if it happens.
- Cached stages live in `raw/stage/<id>/`. Delete a `.pkl` to redo that stage.

## Known problems
1. "Entering ..." names: fixed 25 Dec 2026, they now show the neighbourhood. Jumps from the map show it too.
2. **Most underpasses are missing.** Marathahalli, Mekhri Circle, Banaswadi, Horamavu, Kuvempu (at BEL Road) and Nagarabhavi are done, both ways, in code, without changing the map data: `src/core/dips.ts` holds the lines (from OpenStreetMap), `src/features/bridges/underpass.ts` draws road, walls and roof, `src/features/ground/build.ts` cuts the ground. Depth and ramp length there are estimates. Add another underpass as an entry in `PLANS`, and check each by hand: roads on top, pillars, side roads joining the ramps. None of 76 larger underpasses in OpenStreetMap was found dug in the released map. The older way is `pipeline/dig.py` with `raw/city/dig.json`; automatic digging made craters at junctions. The name "Marathahalli Underpass" shows about 200 m before the ramp, because the road there is one long piece.
3. **Metro station sheds stand in Outer Ring Road** where the map outlines a station.
4. Some NICE Road ramps are too low, under 4 m of clearance (not verified).
5. The map check covered 19 of 25 areas. Outside the BBBike file: gottigere, ecity, chikkabanavara, jakkur, kothanur, yelahanka.
6. Real speed on an iPhone or a Mac was never measured. Tests ran in a simulated browser.

## The big map
It shows all of Bangalore (box 77.44 to 77.81 E, 12.80 to 13.17 N). `src/features/journey/city.ts` draws it: far out from `public/journey/city.webp` and `city.bin`, closer in from the files of each area in view (streets, paper, scooters, houses), fetched as one looks there. Make the two files again with `tools/journey/whole.py` after a change of the map; it needs `raw/city/` (`pipeline/fetch_city.py`) and Python with numpy, pillow, shapely, pyarrow, scipy. Outside the 25 areas one can look but not ride. The airport lies north of the box. Metro lines are drawn as OpenStreetMap tags them, so some may not be open yet.

## Hosting
Build output is static, with `index.html` at the root: any static host can serve it. Upload `index.html` last and serve it with `Cache-Control: no-cache`, so that nobody gets a page whose files are not there yet.
The city map `public/a/` is not in Git (1.3 GB).
