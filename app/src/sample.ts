import { G_PER_OZ, KG_PER_LB, L_PER_GAL, type Recipe } from "./model";

/**
 * Reference recipe "Hallowsteam (Steam Ale)" by Rob Meyer, Brewer's Friend recipe 188679
 * https://www.brewersfriend.com/homebrew/recipe/view/188679/hallowsteam-steam-ale-
 * Published stats: OG 1.054, FG 1.011, ABV 5.7 %, IBU 31.8 (Tinseth), SRM 12.1 (Morey), 75 % brewhouse efficiency.
 * US units from the page, converted to metric exactly.
 *
 * The page lists the yeast's catalogue attenuation as 69 %, but also records a measured FG of 1.011.
 * To make FG/ABV comparable we use the attenuation implied by OG 1.054 -> FG 1.011 (79.63 %).
 */
export function referenceRecipe(): Recipe {
  const lb = (x: number) => x * KG_PER_LB;
  const oz = (x: number) => x * G_PER_OZ;
  return {
    id: "reference-hallowsteam",
    name: "Hallowsteam (Steam Ale)",
    author: "Rob Meyer (Brewer's Friend #188679)",
    batchSizeL: 5 * L_PER_GAL,
    efficiencyPct: 75,
    fermentables: [
      { name: "Briess Pale Ale Malt", kind: "grain", amountKg: lb(9), potentialSg: 1.037, colorLovi: 4 },
      { name: "Caramel/Crystal Malt 80L", kind: "grain", amountKg: lb(0.88), potentialSg: 1.034, colorLovi: 80 },
    ],
    hops: [
      { name: "Northern Brewer", form: "leaf", alphaPct: 10, amountG: oz(0.88), use: "boil", time: 50 },
      { name: "Northern Brewer", form: "leaf", alphaPct: 10, amountG: oz(0.5), use: "boil", time: 5 },
      { name: "Northern Brewer", form: "leaf", alphaPct: 10, amountG: oz(0.5), use: "boil", time: 1 },
    ],
    yeast: { name: "Wyeast 2112 California Lager", attenuationPct: (100 * (1.054 - 1.011)) / 0.054 },
    notes: "Reference recipe used by the unit tests. Source: brewersfriend.com recipe 188679.",
  };
}
