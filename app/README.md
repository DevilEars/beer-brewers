# Brew Lab recipe app (v1)

A small static web app (TypeScript + Vite, no backend) for creating and editing beer recipes.

- Create, edit and delete recipes: fermentables, hops, yeast, batch size, brewhouse efficiency.
- Recipes are saved in your browser (`localStorage`); nothing leaves your machine.
- **BeerJSON** import and export (format 3.0). Files are validated against the official schema, vendored in [`schema/beerjson/`](schema/beerjson/).
- Calculated: OG, FG (from yeast attenuation), ABV, IBU (**Tinseth**, boil additions only) and SRM (**Morey**).
- BeerXML is **not** supported in v1 (see [ADR 0001](../docs/adr/0001-recipe-format.md)).

![Reference recipe and its calculated numbers](docs/screenshot-reference-recipe.png)

## Use

```
cd app
npm ci
npm run dev        # development server
npm run build      # static build in dist/
npm run preview    # serve the build
npm run typecheck
npm test
```

Node 24 or newer.

## How the numbers are calculated

All values are estimates; other programs will differ slightly.

| Value | Method |
|---|---|
| OG | sum of (lb x potential points) x efficiency (grain only; extracts and sugars count as 100 %) / gallons |
| FG | OG minus the yeast's apparent attenuation |
| ABV | (OG - FG) x 131.25 |
| IBU | Tinseth, using OG as boil gravity and the batch size as volume; dry hops count as 0 |
| SRM | Morey: 1.4922 x MCU^0.6859 |

## Tests

`tests/calc.test.ts` checks every calculation against one published recipe (Brewer's Friend #188679, source and tolerances stated in the file). `tests/beerjson.test.ts` validates exported files against the official BeerJSON schema with Ajv, and checks an export/import round trip.

## Known limits (v1)

- Mash, boil steps, water and fermentation schedules in imported BeerJSON are dropped, with a warning.
- Hop additions to the mash or package are skipped on import; whirlpool/hop-stand temperature is not modelled.
- Colour from SRM or EBC on import is converted to Lovibond approximately.
- Styling is minimal on purpose.
