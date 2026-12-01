import "./style.css";
import { fromBeerJson, toBeerJson } from "./beerjson";
import { calculate } from "./calc";
import { blankRecipe, type Fermentable, type Hop, type Recipe } from "./model";
import { referenceRecipe } from "./sample";
import { loadRecipes, saveRecipes } from "./storage";

let recipes: Recipe[] = loadRecipes();
if (recipes.length === 0) recipes = [referenceRecipe()];
let currentId: string = recipes[0]!.id;
let message = "";

const root = document.getElementById("app")!;

const esc = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const num = (n: number) => String(Number(n.toFixed(4)));
const current = () => recipes.find((r) => r.id === currentId)!;
const persist = () => saveRecipes(recipes);

function render(): void {
  const r = current();
  root.innerHTML = `
  <div class="layout">
    <aside>
      <h1>Brew Lab recipes</h1>
      <button data-act="new">New recipe</button>
      <button data-act="delete" class="danger">Delete recipe</button>
      <button data-act="export">Export BeerJSON</button>
      <label class="btn" style="background:#eee;color:#000">Import BeerJSON
        <input type="file" accept=".json,application/json" id="import" hidden></label>
      <ul>${recipes.map((x) => `<li data-id="${esc(x.id)}" class="${x.id === currentId ? "active" : ""}">${esc(x.name)}</li>`).join("")}</ul>
    </aside>
    <main>
      ${message ? `<div class="msg">${esc(message)}</div>` : ""}
      <fieldset><legend>Recipe</legend><div class="row">
        <label>Name<input data-f="name" value="${esc(r.name)}"></label>
        <label>Author<input data-f="author" value="${esc(r.author)}"></label>
        <label>Batch size (L)<input type="number" step="any" data-f="batchSizeL" value="${num(r.batchSizeL)}"></label>
        <label>Brewhouse efficiency (%)<input type="number" step="any" data-f="efficiencyPct" value="${num(r.efficiencyPct)}"></label>
      </div></fieldset>
      <fieldset><legend>Fermentables</legend>
        <table><tr><th>Name</th><th>Type</th><th>Amount (kg)</th><th>Potential (SG)</th><th>Colour (°L)</th><th></th></tr>
        ${r.fermentables.map((f, i) => `<tr>
          <td><input data-fi="${i}" data-k="name" value="${esc(f.name)}"></td>
          <td><select data-fi="${i}" data-k="kind">${["grain", "dry extract", "extract", "sugar"].map((k) => `<option ${k === f.kind ? "selected" : ""}>${k}</option>`).join("")}</select></td>
          <td><input type="number" step="any" data-fi="${i}" data-k="amountKg" value="${num(f.amountKg)}"></td>
          <td><input type="number" step="any" data-fi="${i}" data-k="potentialSg" value="${num(f.potentialSg)}"></td>
          <td><input type="number" step="any" data-fi="${i}" data-k="colorLovi" value="${num(f.colorLovi)}"></td>
          <td><button data-act="rm-ferm" data-i="${i}">✕</button></td></tr>`).join("")}</table>
        <button data-act="add-ferm">+ Fermentable</button></fieldset>
      <fieldset><legend>Hops</legend>
        <table><tr><th>Name</th><th>Form</th><th>Alpha (%)</th><th>Amount (g)</th><th>Use</th><th>Time (min / days)</th><th></th></tr>
        ${r.hops.map((h, i) => `<tr>
          <td><input data-hi="${i}" data-k="name" value="${esc(h.name)}"></td>
          <td><select data-hi="${i}" data-k="form">${["pellet", "leaf", "plug", "powder"].map((k) => `<option ${k === h.form ? "selected" : ""}>${k}</option>`).join("")}</select></td>
          <td><input type="number" step="any" data-hi="${i}" data-k="alphaPct" value="${num(h.alphaPct)}"></td>
          <td><input type="number" step="any" data-hi="${i}" data-k="amountG" value="${num(h.amountG)}"></td>
          <td><select data-hi="${i}" data-k="use">${["boil", "dry hop"].map((k) => `<option ${k === h.use ? "selected" : ""}>${k}</option>`).join("")}</select></td>
          <td><input type="number" step="any" data-hi="${i}" data-k="time" value="${num(h.time)}"></td>
          <td><button data-act="rm-hop" data-i="${i}">✕</button></td></tr>`).join("")}</table>
        <button data-act="add-hop">+ Hop</button></fieldset>
      <fieldset><legend>Yeast</legend><div class="row">
        <label>Name<input data-y="name" value="${esc(r.yeast.name)}"></label>
        <label>Apparent attenuation (%)<input type="number" step="any" data-y="attenuationPct" value="${num(r.yeast.attenuationPct)}"></label>
      </div></fieldset>
      <fieldset><legend>Calculated (Tinseth IBU, Morey SRM)</legend><div class="stats" id="stats"></div></fieldset>
    </main>
  </div>`;
  renderStats();
}

function renderStats(): void {
  const s = calculate(current());
  const box = (label: string, v: string) => `<div class="stat"><b>${v}</b><span>${label}</span></div>`;
  document.getElementById("stats")!.innerHTML =
    box("OG", s.og.toFixed(3)) + box("FG", s.fg.toFixed(3)) + box("ABV", s.abv.toFixed(1) + " %") +
    box("IBU (Tinseth)", s.ibu.toFixed(1)) + box("SRM (Morey)", s.srm.toFixed(1));
}

root.addEventListener("input", (e) => {
  const el = e.target as HTMLInputElement | HTMLSelectElement;
  const r = current();
  const val = el.type === "number" ? parseFloat(el.value) || 0 : el.value;
  const d = el.dataset;
  if (d.f) (r as unknown as Record<string, unknown>)[d.f] = val;
  else if (d.y) (r.yeast as unknown as Record<string, unknown>)[d.y] = val;
  else if (d.fi) (r.fermentables[Number(d.fi)] as unknown as Record<string, unknown>)[d.k!] = val;
  else if (d.hi) (r.hops[Number(d.hi)] as unknown as Record<string, unknown>)[d.k!] = val;
  else return;
  persist();
  if (d.f === "name") root.querySelector(`li[data-id="${r.id}"]`)!.textContent = String(val);
  renderStats();
});

root.addEventListener("change", (e) => {
  const el = e.target as HTMLInputElement;
  if (el.id !== "import" || !el.files?.[0]) return;
  void el.files[0].text().then((text) => {
    try {
      const { recipes: imported, warnings } = fromBeerJson(JSON.parse(text));
      recipes.push(...imported);
      if (imported[0]) currentId = imported[0].id;
      persist();
      message = `Imported ${imported.length} recipe(s).` + (warnings.length ? "\n" + warnings.join("\n") : "");
    } catch (err) {
      message = "Import failed: " + (err instanceof Error ? err.message : String(err));
    }
    render();
  });
});

root.addEventListener("click", (e) => {
  const t = e.target as HTMLElement;
  const li = t.closest("li[data-id]") as HTMLElement | null;
  if (li) { currentId = li.dataset.id!; message = ""; render(); return; }
  const act = t.dataset.act;
  if (!act) return;
  const r = current();
  const i = Number(t.dataset.i);
  if (act === "new") { const n = blankRecipe(); recipes.push(n); currentId = n.id; }
  else if (act === "delete") {
    if (!confirm(`Delete "${r.name}"?`)) return;
    recipes = recipes.filter((x) => x.id !== r.id);
    if (recipes.length === 0) recipes = [blankRecipe()];
    currentId = recipes[0]!.id;
  }
  else if (act === "add-ferm") r.fermentables.push({ name: "Fermentable", kind: "grain", amountKg: 0.5, potentialSg: 1.035, colorLovi: 2 } satisfies Fermentable);
  else if (act === "rm-ferm") r.fermentables.splice(i, 1);
  else if (act === "add-hop") r.hops.push({ name: "Hop", form: "pellet", alphaPct: 5, amountG: 20, use: "boil", time: 15 } satisfies Hop);
  else if (act === "rm-hop") r.hops.splice(i, 1);
  else if (act === "export") {
    const blob = new Blob([JSON.stringify(toBeerJson(r), null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${r.name.replace(/[^\w.-]+/g, "_") || "recipe"}.beerjson.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    return;
  }
  message = "";
  persist();
  render();
});

render();
