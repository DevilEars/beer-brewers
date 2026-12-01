import { describe, expect, it } from "vitest";
import { calculate, ibuTinseth, originalGravity, srmMorey } from "../src/calc";
import { referenceRecipe } from "../src/sample";

/**
 * REFERENCE RECIPE (the one published source for all calculation tests)
 *   "Hallowsteam (Steam Ale)" by Rob Meyer, Brewer's Friend recipe #188679 (created 2012-09-06)
 *   https://www.brewersfriend.com/homebrew/recipe/view/188679/hallowsteam-steam-ale-
 *   Inputs: 5 gal, 75 % brewhouse efficiency; 9 lb Briess Pale Ale Malt (37 ppg, 4 L);
 *   0.88 lb Crystal 80L (34 ppg, 80 L); Northern Brewer 10 % AA leaf: 0.88 oz @ 50 min, 0.5 oz @ 5 min, 0.5 oz @ 1 min.
 *   Published outputs (Brewer's Friend, accessed 2026-12-01):
 *     OG 1.054 | FG 1.011 | ABV 5.7 % | IBU 31.8 (Tinseth) | SRM 12.1 (Morey)
 *
 * Notes on comparability:
 *  - FG: the page records a measured FG of 1.011 (yeast catalogue attenuation 69 % is not what produced it).
 *    The sample recipe therefore uses the attenuation implied by 1.054 -> 1.011 (79.63 %), so the FG and ABV
 *    checks verify the formulas, not an independent prediction of FG.
 *  - Published values are rounded to the digits shown, so tolerances are set at about that rounding plus a
 *    little slack for Brewer's Friend's own internals (it does not publish its exact formulas).
 *
 * Tolerances: OG +/-0.001 | FG +/-0.001 | ABV +/-0.1 % | IBU +/-0.5 | SRM +/-0.2
 */
const published = { og: 1.054, fg: 1.011, abv: 5.7, ibu: 31.8, srm: 12.1 };

describe("calculations vs Brewer's Friend #188679", () => {
  const r = referenceRecipe();
  const s = calculate(r);

  it("OG", () => expect(Math.abs(s.og - published.og)).toBeLessThanOrEqual(0.001));
  it("FG", () => expect(Math.abs(s.fg - published.fg)).toBeLessThanOrEqual(0.001));
  it("ABV", () => expect(Math.abs(s.abv - published.abv)).toBeLessThanOrEqual(0.1));
  it("IBU (Tinseth)", () => expect(Math.abs(s.ibu - published.ibu)).toBeLessThanOrEqual(0.5));
  it("SRM (Morey)", () => expect(Math.abs(s.srm - published.srm)).toBeLessThanOrEqual(0.2));

  it("prints computed vs published", () => {
    console.log(JSON.stringify({ computed: s, published }, null, 1));
  });
});

describe("edge cases", () => {
  it("dry hops add no bitterness", () => {
    const r = referenceRecipe();
    r.hops = [{ name: "d", form: "pellet", alphaPct: 10, amountG: 50, use: "dry hop", time: 5 }];
    expect(ibuTinseth(r)).toBe(0);
  });
  it("extracts ignore brewhouse efficiency", () => {
    const r = referenceRecipe();
    r.fermentables = [{ name: "DME", kind: "dry extract", amountKg: 1, potentialSg: 1.045, colorLovi: 3 }];
    const a = originalGravity(r);
    r.efficiencyPct = 50;
    expect(originalGravity(r)).toBeCloseTo(a, 10);
  });
  it("empty grist gives SG 1.000 and SRM 0", () => {
    const r = referenceRecipe();
    r.fermentables = [];
    expect(originalGravity(r)).toBe(1);
    expect(srmMorey(r)).toBe(0);
  });
});
