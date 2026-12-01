import { describe, expect, it } from "vitest";
import { fromBeerJson, toBeerJson } from "../src/beerjson";
import { calculate } from "../src/calc";
import { blankRecipe } from "../src/model";
import { referenceRecipe } from "../src/sample";
import { validateBeerJson } from "../src/schema";

describe("BeerJSON export validates against the official schema", () => {
  it("reference recipe", () => {
    const res = validateBeerJson(toBeerJson(referenceRecipe()));
    expect(res.errors).toEqual([]);
    expect(res.valid).toBe(true);
  });
  it("blank recipe and extract recipe", () => {
    expect(validateBeerJson(toBeerJson(blankRecipe())).errors).toEqual([]);
    const r = referenceRecipe();
    r.fermentables[0]!.kind = "dry extract";
    r.hops[0]!.use = "dry hop";
    expect(validateBeerJson(toBeerJson(r)).errors).toEqual([]);
  });
  it("the validator rejects garbage", () => {
    expect(validateBeerJson({ beerjson: { version: 3, recipes: [{ name: "x" }] } }).valid).toBe(false);
  });
});

describe("round trip", () => {
  it("export -> import keeps the numbers", () => {
    const a = referenceRecipe();
    const { recipes, warnings } = fromBeerJson(JSON.parse(JSON.stringify(toBeerJson(a))));
    expect(warnings).toEqual([]);
    const b = recipes[0]!;
    const sa = calculate(a);
    const sb = calculate(b);
    expect(sb.og).toBeCloseTo(sa.og, 6);
    expect(sb.ibu).toBeCloseTo(sa.ibu, 2); // boil times are rounded to whole minutes in BeerJSON
    expect(sb.srm).toBeCloseTo(sa.srm, 6);
  });
  it("import refuses invalid files", () => {
    expect(() => fromBeerJson({ foo: 1 })).toThrow(/Not valid BeerJSON/);
  });
});
