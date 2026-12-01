import { calculate } from "./calc";
import {
  KG_PER_LB, L_PER_GAL, newId,
  type Fermentable, type FermentableKind, type Hop, type HopForm, type Recipe,
} from "./model";
import { validateBeerJson } from "./schema";

/* eslint-disable @typescript-eslint/no-explicit-any */
type Json = any;

const BEERJSON_VERSION = 3;

/** Recipe -> BeerJSON 3.0 document (one recipe). Calculated values are written as estimates. */
export function toBeerJson(r: Recipe): Json {
  const s = calculate(r);
  const hasGrain = r.fermentables.some((f) => f.kind === "grain");
  const hasExtract = r.fermentables.some((f) => f.kind === "extract" || f.kind === "dry extract");
  const type = hasExtract ? (hasGrain ? "partial mash" : "extract") : "all grain";

  return {
    beerjson: {
      version: BEERJSON_VERSION,
      recipes: [
        {
          name: r.name,
          type,
          author: r.author || "Brew Lab",
          batch_size: { unit: "l", value: r.batchSizeL },
          efficiency: { brewhouse: { unit: "%", value: r.efficiencyPct } },
          ingredients: {
            fermentable_additions: r.fermentables.map((f) => ({
              name: f.name,
              type: f.kind,
              ...(f.kind === "grain" ? { grain_group: "base" } : {}),
              yield: { potential: { unit: "sg", value: f.potentialSg } },
              color: { unit: "Lovi", value: f.colorLovi },
              amount: { unit: "kg", value: f.amountKg },
            })),
            hop_additions: r.hops.map((h) => ({
              name: h.name,
              form: h.form,
              alpha_acid: { unit: "%", value: h.alphaPct },
              amount: { unit: "g", value: h.amountG },
              timing:
                h.use === "boil"
                  ? { use: "add_to_boil", time: { unit: "min", value: Math.round(h.time) } }
                  : { use: "add_to_fermentation", time: { unit: "day", value: Math.round(h.time) } },
            })),
            culture_additions: [
              {
                name: r.yeast.name,
                type: "ale",
                form: "dry",
                attenuation: { unit: "%", value: r.yeast.attenuationPct },
                amount: { unit: "pkg", value: 1 },
              },
            ],
          },
          original_gravity: { unit: "sg", value: round(s.og, 4) },
          final_gravity: { unit: "sg", value: round(s.fg, 4) },
          alcohol_by_volume: { unit: "%", value: round(s.abv, 2) },
          ibu_estimate: { method: "Tinseth", value: { unit: "IBUs", value: round(s.ibu, 1) } },
          color_estimate: { unit: "SRM", value: round(s.srm, 1) },
          ...(r.notes ? { notes: r.notes } : {}),
        },
      ],
    },
  };
}

function round(v: number, dp: number): number {
  const k = Math.pow(10, dp);
  return Math.round(v * k) / k;
}

export interface ImportResult {
  recipes: Recipe[];
  warnings: string[];
}

const MASS_TO_KG: Record<string, number> = { mg: 1e-6, g: 1e-3, kg: 1, lb: KG_PER_LB, oz: KG_PER_LB / 16 };
const VOL_TO_L: Record<string, number> = {
  ml: 0.001, l: 1, tsp: 0.00492892159375, tbsp: 0.01478676478125, floz: 0.0295735295625, cup: 0.2365882365,
  pt: 0.473176473, qt: 0.946352946, gal: L_PER_GAL, bbl: 117.34777, ifloz: 0.0284130625, ipt: 0.56826125,
  iqt: 1.1365225, igal: 4.54609, ibbl: 163.65924,
};

/**
 * Validate a BeerJSON document against the official schema, then convert its recipes.
 * Throws an Error listing schema problems if the document is not valid BeerJSON.
 * Anything this app cannot represent (mash, boil steps, minerals, ...) is dropped and counted in `warnings`.
 */
export function fromBeerJson(doc: unknown): ImportResult {
  const check = validateBeerJson(doc);
  if (!check.valid) {
    throw new Error("Not valid BeerJSON 3.0:\n" + check.errors.slice(0, 8).join("\n"));
  }
  const warnings: string[] = [];
  const list: Json[] = (doc as Json).beerjson.recipes ?? [];
  const recipes = list.map((j) => convertRecipe(j, warnings));
  if (recipes.length === 0) warnings.push("The file contains no recipes.");
  return { recipes, warnings };
}

function convertRecipe(j: Json, warnings: string[]): Recipe {
  const name: string = j.name;
  const volL = toLitres(j.batch_size);
  const fermentables: Fermentable[] = (j.ingredients?.fermentable_additions ?? []).flatMap((f: Json) => {
    const kg = toKg(f.amount);
    if (kg === undefined) {
      warnings.push(`${name}: fermentable "${f.name}" is measured by volume; skipped.`);
      return [];
    }
    return [{
      name: f.name,
      kind: (["grain", "dry extract", "extract", "sugar"].includes(f.type) ? f.type : "sugar") as FermentableKind,
      amountKg: kg,
      potentialSg: potentialSg(f.yield),
      colorLovi: colorToLovi(f.color),
    }];
  });
  const hops: Hop[] = (j.ingredients?.hop_additions ?? []).flatMap((h: Json) => {
    const g = toKg(h.amount);
    if (g === undefined) {
      warnings.push(`${name}: hop "${h.name}" is measured by volume; skipped.`);
      return [];
    }
    const use = h.timing?.use;
    if (use === "add_to_boil") {
      return [hop(h, g * 1000, "boil", toMinutes(h.timing?.time) ?? 0)];
    }
    if (use === "add_to_fermentation") {
      return [hop(h, g * 1000, "dry hop", (toMinutes(h.timing?.time) ?? 0) / 1440)];
    }
    warnings.push(`${name}: hop "${h.name}" is added to ${use ?? "an unspecified step"}; skipped.`);
    return [];
  });
  const cult: Json = j.ingredients?.culture_additions?.[0];
  if ((j.ingredients?.culture_additions?.length ?? 0) > 1) warnings.push(`${name}: only the first culture is kept.`);
  for (const k of ["mash", "boil", "fermentation", "packaging", "style"]) {
    if (j[k]) warnings.push(`${name}: "${k}" details are not supported in v1 and were dropped.`);
  }
  return {
    id: newId(),
    name,
    author: j.author ?? "",
    batchSizeL: volL ?? 20,
    efficiencyPct: j.efficiency?.brewhouse?.value ?? 72,
    fermentables,
    hops,
    yeast: { name: cult?.name ?? "Yeast", attenuationPct: cult?.attenuation?.value ?? 75 },
    notes: j.notes ?? "",
  };
}

function hop(h: Json, grams: number, use: "boil" | "dry hop", time: number): Hop {
  const form = (["pellet", "leaf", "plug", "powder"].includes(h.form) ? h.form : h.form === "leaf (wet)" ? "leaf" : "pellet") as HopForm;
  return { name: h.name, form, alphaPct: h.alpha_acid.value, amountG: grams, use, time };
}

function toKg(m: Json): number | undefined {
  const k = m && MASS_TO_KG[m.unit];
  return k === undefined || k === false ? undefined : m.value * k;
}
function toLitres(m: Json): number | undefined {
  const k = m && VOL_TO_L[m.unit];
  return k === undefined || k === false ? undefined : m.value * k;
}
function toMinutes(t: Json): number | undefined {
  if (!t) return undefined;
  const per: Record<string, number> = { sec: 1 / 60, min: 1, hr: 60, day: 1440, week: 10080 };
  const k = per[t.unit];
  return k === undefined ? undefined : t.value * k;
}
/** Potential gravity as SG. Falls back to a percent yield (vs sucrose, 46.2 points/lb/gal). */
function potentialSg(y: Json): number {
  if (y?.potential?.unit === "sg") return y.potential.value;
  const pct = y?.fine_grind?.value ?? y?.coarse_grind?.value;
  if (pct !== undefined) return 1 + (46.21 * pct) / 100 / 1000;
  return 1.037;
}
/** Lovibond. SRM -> Lovibond uses the inverse of the Daniels relation; EBC -> SRM divides by 1.97. */
function colorToLovi(c: Json): number {
  if (!c) return 0;
  if (c.unit === "Lovi") return c.value;
  const srm = c.unit === "EBC" ? c.value / 1.97 : c.value;
  return (srm + 0.76) / 1.3546;
}


