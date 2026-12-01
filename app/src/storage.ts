import type { Recipe } from "./model";

const KEY = "brewlab.recipes.v1";

export function loadRecipes(store: Pick<Storage, "getItem"> = localStorage): Recipe[] {
  try {
    const raw = store.getItem(KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as Recipe[]) : [];
  } catch {
    return [];
  }
}

export function saveRecipes(recipes: Recipe[], store: Pick<Storage, "setItem"> = localStorage): void {
  store.setItem(KEY, JSON.stringify(recipes));
}
