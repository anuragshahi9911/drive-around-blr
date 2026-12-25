# The railway and all trains

`src/features/rail` draws Indian Railways on the ground and every train, also those of the metro (its viaducts and stations are places, `src/features/places3d/metro.ts`). Data: `public/a/<id>/rail/rail.json` and `signs.webp`, made by `pipeline/x_rail.py` after `x_places3d.py`.

- **From the open map (Overture):** tracks, stretches on bridges, platforms, the metro's tracks with their levels, piers where the map has them, stations and most of their places.
- **Worked out:** the height of the bed (a smooth surface for all tracks, 1.6 in 100 at most, raised where a rail bridge crosses a street, level at a crossing), masts, wires, walls, where a train can run through. Decks of roads keep 6.2 m over the rails (`x_bridges.py`) as far as their ramps have room.
- **Guessed:** kinds, number and speed of the trains, which ones stand; station houses, roofs of platforms; platforms where the map has none; places of the Blue Line's stations north of Kadubeesanahalli and of the Pink Line's stations in the tunnel (`guess` in `pipeline/rails.py`, laid onto the line; on the Blue Line moved to where the map shows a row of short spans); the ways down to stations in the tunnel; the ramps at the tunnel mouths (the ground is not dug: the line comes down to it and enters a concrete box; `viaduct()` in `x_places3d.py` moves the mouth along the line or up to 9 m to its side until no street passes under the trough where it hangs lower than 5.5 m).
- **Gates** close 16 s before a train and open behind it (`shut()` in `index.ts`); while they are down, things in `world.moving` stand across the street, so traffic and rider wait.
- **Heights** come from `rails.profile(E, H)`: the same for `x_rail.py`, `x_bridges.py` (decks: 6.2 m over the rails) and the metro.
- **Left out:** points, signals, the metro's third rail, lines only planned.

A train's place comes from the time alone (`Train.at`), so nothing is kept for trains nobody sees. Metro: about one train every 170 s each way, 24 s at each platform. Lines being built have no trains.
