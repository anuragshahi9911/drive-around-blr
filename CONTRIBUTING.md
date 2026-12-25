# Make your street right

Nobody knows your street better than you. There is something to do for everybody, with or without code.

## Without code

- **Something is wrong or missing?** [Report your street](https://github.com/anuragshahi9911/drive-around-blr/issues/new?template=my-street.yml). The place and one sentence are enough, for example "Indiranagar, 12th Main: this road is one-way". Reports are public: please don't say where you live, leave out private details about people and homes, and send only your own photos.
- **A shop closed, a house is new, a street changed?** Fix it on [OpenStreetMap](https://www.openstreetmap.org). It helps every map that uses it, and can come into this game when the city is built again from newer data.

Raise an issue and it gets fixed. An AI agent helps with the fixes, and a person reviews every change.

## With code

- **The city data is not in Git**, so a fresh clone can be read, checked and built, but shows no city: see [Run it](README.md#run-it). Say so in your pull request if you could not look at your change in the game.
- **A landmark:** one file for the model and a few lines for where it stands. See "A model made by hand" in [pipeline/README-areas.md](pipeline/README-areas.md).
- **Working with an AI agent?** Good, this game was built that way. Let it read [AGENT-NOTES.md](AGENT-NOTES.md), [docs/HOW.md](docs/HOW.md) and the page of the part you change, and look at the result yourself before you send it.

Something about San Francisco, or bringing the game to another city, belongs to the original: [Ride Around SF](https://github.com/asadbekdev/ride-around-sf).

## Before you send a pull request

1. `npm run check` finds nothing, and `npm run build` works.
2. You rode past it yourself with `npm run dev`, if you have the city data.
3. One thing in one pull request, with a picture from before and one from after if you can.

## What fits in

- **Your own work, or openly licensed** (CC0, CC BY, public domain, OFL, MIT). Not from Google Maps, Street View, Google Earth or Apple Maps: their terms don't allow it. Your own photos are the best source. Add what you used to `public/credits.json`.
- **No logos.** Real shop names are fine, in our own plain lettering: no logos, brand colours or brand lettering, and no names of single people.
- **No real people**, no names of residents, nothing about who lives where.
- **With respect.** These are people's neighbourhoods. Show what is there, plainly, as part of the city and never as a joke.

By sending something you agree that code is under the [MIT licence](LICENSE), city data under the [ODbL](DATA-LICENSE.md), and your own pictures, models and sounds under CC0, unless you say otherwise in the pull request.
