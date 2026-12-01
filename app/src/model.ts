/** Internal recipe model. Everything is stored in metric units. */

export type FermentableKind = "grain" | "dry extract" | "extract" | "sugar";

export interface Fermentable {
  name: string;
  kind: FermentableKind;
  /** Mass in kilograms. */
  amountKg: number;
  /** Potential gravity as a specific gravity, e.g. 1.037 (= 37 points per lb per gal). */
  potentialSg: number;
  /** Colour in degrees Lovibond. */
  colorLovi: number;
}

export type HopUse = "boil" | "dry hop";
export type HopForm = "pellet" | "leaf" | "plug" | "powder";

export interface Hop {
  name: string;
  form: HopForm;
  /** Alpha acid, percent by weight (e.g. 10 for 10 %). */
  alphaPct: number;
  /** Mass in grams. */
  amountG: number;
  use: HopUse;
  /** Minutes before the end of the boil (use "boil"), or days in fermenter (use "dry hop"). */
  time: number;
}

export interface Yeast {
  name: string;
  /** Apparent attenuation, percent. */
  attenuationPct: number;
}

export interface Recipe {
  id: string;
  name: string;
  author: string;
  /** Volume into the fermenter, litres. */
  batchSizeL: number;
  /** Brewhouse efficiency, percent. Applies to grain only; extracts and sugars count as 100 %. */
  efficiencyPct: number;
  fermentables: Fermentable[];
  hops: Hop[];
  yeast: Yeast;
  notes: string;
}

export const LB_PER_KG = 1 / 0.45359237;
export const KG_PER_LB = 0.45359237;
export const L_PER_GAL = 3.785411784;
export const G_PER_OZ = 28.349523125;

export function newId(): string {
  return globalThis.crypto?.randomUUID?.() ?? `r-${Date.now()}-${Math.floor(Math.random() * 1e9)}`;
}

export function blankRecipe(): Recipe {
  return {
    id: newId(),
    name: "New recipe",
    author: "",
    batchSizeL: 20,
    efficiencyPct: 72,
    fermentables: [{ name: "Pale malt", kind: "grain", amountKg: 4, potentialSg: 1.037, colorLovi: 2 }],
    hops: [{ name: "Hop", form: "pellet", alphaPct: 10, amountG: 20, use: "boil", time: 60 }],
    yeast: { name: "Ale yeast", attenuationPct: 75 },
    notes: "",
  };
}
