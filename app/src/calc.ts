import { L_PER_GAL, LB_PER_KG, type Recipe } from "./model";

/** Gravity points (OG - 1) * 1000 for the whole batch, before dividing by volume. */
export function originalGravity(r: Recipe): number {
  const gal = r.batchSizeL / L_PER_GAL;
  if (gal <= 0) return 1;
  let points = 0; // points x gallons
  for (const f of r.fermentables) {
    const eff = f.kind === "grain" ? r.efficiencyPct / 100 : 1;
    points += f.amountKg * LB_PER_KG * (f.potentialSg - 1) * 1000 * eff;
  }
  return 1 + points / gal / 1000;
}

/** Final gravity from the yeast's apparent attenuation. */
export function finalGravity(r: Recipe, og = originalGravity(r)): number {
  return 1 + (og - 1) * (1 - r.yeast.attenuationPct / 100);
}

/** Standard ABV approximation: (OG - FG) * 131.25. */
export function abv(og: number, fg: number): number {
  return (og - fg) * 131.25;
}

/**
 * Tinseth IBU, summed over boil additions. Dry hops add 0.
 * Uses the wort OG as the boil gravity and the batch size as the volume.
 * Source: Glenn Tinseth, http://www.realbeer.com/hops/research.html
 *   IBU = (alpha% / 100 * grams * 1000 / litres) * bigness * boilTimeFactor
 *   bigness = 1.65 * 0.000125^(gravity - 1)
 *   boilTimeFactor = (1 - e^(-0.04 * minutes)) / 4.15
 */
export function ibuTinseth(r: Recipe, og = originalGravity(r)): number {
  if (r.batchSizeL <= 0) return 0;
  const bigness = 1.65 * Math.pow(0.000125, og - 1);
  let ibu = 0;
  for (const h of r.hops) {
    if (h.use !== "boil") continue;
    const mgPerL = ((h.alphaPct / 100) * h.amountG * 1000) / r.batchSizeL;
    const timeFactor = (1 - Math.exp(-0.04 * h.time)) / 4.15;
    ibu += mgPerL * bigness * timeFactor;
  }
  return ibu;
}

/**
 * Morey SRM: SRM = 1.4922 * MCU^0.6859, MCU = sum(lb * Lovibond) / gallons.
 * Source: Daniels, Designing Great Beers (1996), via Morey's formula.
 */
export function srmMorey(r: Recipe): number {
  const gal = r.batchSizeL / L_PER_GAL;
  if (gal <= 0) return 0;
  let mcu = 0;
  for (const f of r.fermentables) mcu += (f.amountKg * LB_PER_KG * f.colorLovi) / gal;
  return 1.4922 * Math.pow(mcu, 0.6859);
}

export interface Stats {
  og: number;
  fg: number;
  abv: number;
  ibu: number;
  srm: number;
}

export function calculate(r: Recipe): Stats {
  const og = originalGravity(r);
  const fg = finalGravity(r, og);
  return { og, fg, abv: abv(og, fg), ibu: ibuTinseth(r, og), srm: srmMorey(r) };
}
