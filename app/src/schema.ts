import Ajv2020 from "ajv/dist/2020";
import beer from "../schema/beerjson/beer.json";
import boil from "../schema/beerjson/boil.json";
import boilStep from "../schema/beerjson/boil_step.json";
import culture from "../schema/beerjson/culture.json";
import equipment from "../schema/beerjson/equipment.json";
import fermentable from "../schema/beerjson/fermentable.json";
import fermentation from "../schema/beerjson/fermentation.json";
import fermentationStep from "../schema/beerjson/fermentation_step.json";
import hop from "../schema/beerjson/hop.json";
import mash from "../schema/beerjson/mash.json";
import mashStep from "../schema/beerjson/mash_step.json";
import units from "../schema/beerjson/measureable_units.json";
import misc from "../schema/beerjson/misc.json";
import packaging from "../schema/beerjson/packaging.json";
import packagingGraphic from "../schema/beerjson/packaging_graphic.json";
import packagingVessel from "../schema/beerjson/packaging_vessel.json";
import recipe from "../schema/beerjson/recipe.json";
import style from "../schema/beerjson/style.json";
import timing from "../schema/beerjson/timing.json";
import water from "../schema/beerjson/water.json";

/**
 * Validator for the official BeerJSON 3.0 JSON Schema (draft 2020-12), vendored
 * from https://github.com/beerjson/beerjson (see schema/beerjson/README.md).
 * The same validator is used when importing files and in the unit tests.
 */
const ajv = new Ajv2020({ allErrors: true });
for (const s of [
  boil, boilStep, culture, equipment, fermentable, fermentation, fermentationStep, hop, mash, mashStep,
  units, misc, packaging, packagingGraphic, packagingVessel, recipe, style, timing, water,
]) {
  ajv.addSchema(s);
}
const validateFn = ajv.compile(beer);

export function validateBeerJson(doc: unknown): { valid: boolean; errors: string[] } {
  const valid = validateFn(doc) as boolean;
  const errors = (validateFn.errors ?? []).map((e) => `${e.instancePath || "/"} ${e.message ?? "invalid"}`);
  return { valid, errors };
}
