# Drive Around BLR

[![Drawing of Bangalore Palace, Lalbagh Glass House, ISKCON Temple, Vidhana Soudha and UB City under the title Drive Around BLR](public/card.jpg)](https://drivearoundblr.in)

**Ride a scooter around the real Bangalore, in your browser: [drivearoundblr.in](https://drivearoundblr.in)**

The streets, houses, lakes, trees and metro lines come from open maps and satellite data. The city is cut into 25 areas, from Yelahanka to Electronic City and from Peenya to Whitefield, and you can ride from one into the next. (The picture above is the title drawing, not a view from the game.)

## Built on Ride Around SF

This game exists because **[Asadbek Noyibjonov](https://github.com/asadbekdev)** made **[Ride Around SF](https://github.com/asadbekdev/ride-around-sf)** and gave it away under the MIT licence. The engine, the ride, the light, the streets and much of the art are that work. If you like this game, go and ride [the original](https://ridearoundsf.com) and give it a star.

Ride Around SF was itself inspired by [bikearoundnyc.com](https://bikearoundnyc.com) by [@anmoltukrel](https://x.com/anmoltukrel); no code or models were taken from it.

Everybody else whose work is in here is under [Thanks](#thanks).

## Is your street wrong? Tell us

Nobody knows your street better than you. If something is wrong or missing, **[report your street](https://github.com/anuragshahi9911/drive-around-blr/issues/new?template=my-street.yml)**: the place and one sentence are enough, no code needed. Reports are public, so please leave out private details, and send only photos you took yourself.

Raise an issue and it gets fixed. An AI agent helps with the fixes, and a person reviews every change.

## Run it

**The city itself is not in this repository.** The finished map data (`public/a/`, 1.3 GB) is too large for Git, so a fresh clone cannot show Bangalore yet. You need [Node.js](https://nodejs.org) 22 or newer.

    npm ci
    npm run check          # types
    npm run build          # types, then the game into dist/
    npm run dev            # the game on your own machine

| | without `public/a/` | with it |
|---|---|---|
| read and change the code, `npm run check` | works | works |
| `npm run build` | works, and says "this build has no city in it" | works |
| `npm run dev` | the title page, then "The city did not load" | the game |

[How the data is made](#how-the-data-is-made) says what it takes to make it yourself. The game needs a browser with WebGPU or WebGL 2.

## Keys

| | on the scooter | on foot |
|---|---|---|
| W, A, S, D | go, steer, brake and back up | walk |
| Space | brake | jump |
| Shift | kick, for a push | run |
| E | get off | get on, beside a scooter |
| C | step back with the camera | your own eyes |
| R | back on the road | back on the pavement |
| B | horn | |

Click to look around, M map (type there to search), F photograph, P or Esc pause. Phones get touch controls.

## How it is organised

three.js (WebGPU, with WebGL 2 as fallback), TypeScript, Vite. No game engine.

| | |
|---|---|
| `src/core/` | the world, the ride, loading, keeping it smooth |
| `src/features/` | one folder for each part: houses, shops, traffic, people, trees, metro, map ... |
| `public/` | models, textures, sounds, and the map of the whole city |
| `pipeline/` | Python that turns open maps into the city |
| `tools/` | pictures, measurements, and scripts that make models |
| `docs/` | a page for each part, most of them still about San Francisco |

Start with [AGENT-NOTES.md](AGENT-NOTES.md), for people as much as for AI agents. It holds the traps, such as that the world is mirrored on purpose to get left-hand traffic. Then read [docs/HOW.md](docs/HOW.md).

Parts of the original stay in the tree but are not used here: `pipeline_sf/`, `server/`, and features such as cable cars and driverless taxis, which `src/main.ts` leaves out. This game counts no visits and keeps no record of rides.

## How the data is made

1. `python3 pipeline/fetch_city.py` fetches roads, buildings, land, water and places of the whole city from Overture Maps.
2. `pipeline/area.sh <id>` makes one area out of it, step by step, into `public/a/<id>/`. The areas are listed in [public/areas.json](public/areas.json).

This repository alone is not enough for step 2. It also needs a list of trees taken from canopy heights, ground heights, Kannada fonts and a few files kept from the original game, and nothing here makes the tree list. [pipeline/README-areas.md](pipeline/README-areas.md) names what is needed and explains every step, also how to add an area or a landmark.

## Known limits

- Six underpasses are dug: Marathahalli, Mekhri Circle, Banaswadi, Horamavu, Kuvempu (at BEL Road) and Nagarabhavi. Most others are still missing.
- Many building heights are estimates. Fronts are designed, not copies of the real ones, and potholes are invented.
- Some Kannada on signs is made by rule from the English name and can be wrong.
- Outside the 25 areas you can look at the map but not ride.
- Metro lines are drawn as the open map has them, so some may not be open yet.
- How fast it runs on real phones has not been measured.

## Contributing

[Report a street](https://github.com/anuragshahi9911/drive-around-blr/issues/new?template=my-street.yml), fix the map on [OpenStreetMap](https://www.openstreetmap.org), or send code: [CONTRIBUTING.md](CONTRIBUTING.md).

## Thanks

- **The map:** [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), and the [Overture Maps Foundation](https://docs.overturemaps.org/attribution/) with its sources, among them Google Open Buildings, Microsoft and Meta. Some of it came as an extract from [BBBike](https://www.bbbike.org).
- **Heights, trees and land:** Google (Open Buildings 2.5D Temporal, and the ground model GEM-15, packed for Bengaluru by [Rajasivaranjan](https://github.com/Rajasivaranjan/bengaluru-15m-dem)), Meta and the World Resources Institute (canopy heights), and ESA WorldCover (contains modified Copernicus Sentinel data, 2021).
- **People and animals:** Microsoft Rocketbox, tomkranis.
- **Vehicles:** Comrade1280, Daniel Zhabotinsky, Antonis_zks, David_Holiday.
- **The rider:** DJMaesen, cahendricks, assetfactory, abazibiz, MR.Sirapop, Alexander Antipov, AlvaWong.
- **Surfaces, leaves and bark:** ambientCG.
- **Sounds:** the recordists of radio aporee, LibriVox volunteers, Joseph Sardin (BigSoundBank), Work With Sounds, Lingua Libre speakers on Wikimedia Commons, Fantozzi.
- **Letters:** Commissioner, Noto Sans Kannada, Overpass, Big Shoulders, Liberation Sans and the makers of the fonts on the shop signs.
- **Software:** three.js, earcut, TypeScript, Vite and Playwright; Python with NumPy, SciPy, Shapely, Pillow, PyArrow, Requests, Osmium, mapbox_earcut and scikit-learn.

Every model, texture, sound and font is listed with its author, address and licence in [public/credits.json](public/credits.json). The game shows the same list under "Thanks to".

## Licences

- **Code:** [MIT](LICENSE), © 2026 Asadbek Noyibjonov for Ride Around SF, © 2026 Anurag Shahi for the changes and additions for Bangalore.
- **City data:** [ODbL](DATA-LICENSE.md), because it is made from OpenStreetMap (© OpenStreetMap contributors).
- **Models, textures, sounds and fonts:** each keeps its own open licence.

Not connected with any scooter maker, with Namma Metro, or with the city or state government.
