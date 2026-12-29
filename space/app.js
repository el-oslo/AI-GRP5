"use strict";

const API = window.HOUSEPREDICT_API_URL;
const TIMEOUT_MS = 30000;
const DEFAULTS = {
  GrLivArea: 1600, OverallQual: 7, YearBuilt: 2005, BedroomAbvGr: 3, FullBath: 2,
  GarageCars: 2, Neighborhood: "NAmes", LotArea: 8500, TotalBsmtSF: 900,
};
const LABELS = {
  GrLivArea: "Surface habitable hors sous-sol (pieds carrés)", OverallQual: "Qualité générale",
  YearBuilt: "Année de construction", BedroomAbvGr: "Chambres hors sous-sol",
  FullBath: "Salles de bains complètes", GarageCars: "Places de garage", Neighborhood: "Quartier",
  LotArea: "Surface du terrain (pieds carrés)", TotalBsmtSF: "Surface du sous-sol (pieds carrés)",
};
const NEIGHBORHOODS = {
  Blmngtn: "Bloomington Heights", Blueste: "Bluestem", BrDale: "Briardale", BrkSide: "Brookside",
  ClearCr: "Clear Creek", CollgCr: "College Creek", Crawfor: "Crawford", GrnHill: "Green Hills",
  IDOTRR: "Iowa DOT and Rail Road", Landmrk: "Landmark", MeadowV: "Meadow Village", Mitchel: "Mitchell",
  NAmes: "North Ames", NPkVill: "Northpark Villa", NWAmes: "Northwest Ames", NoRidge: "Northridge",
  NridgHt: "Northridge Heights", OldTown: "Old Town", SWISU: "Sud et ouest de l'université d'État de l'Iowa",
  SawyerW: "Sawyer West", Somerst: "Somerset", StoneBr: "Stone Brook", Timber: "Timberland",
};
const $ = (id) => document.getElementById(id);
const number = (value) => value.toLocaleString("fr-FR");
let schema;
let busy = false;

function addField(name, field) {
  const box = document.createElement("div");
  box.className = field.enum ? "field wide" : "field";
  const label = document.createElement("label");
  label.htmlFor = name;
  label.textContent = LABELS[name] ?? field.title;
  let input;
  const hint = document.createElement("span");
  hint.className = "hint";
  hint.id = `${name}-hint`;
  if (field.enum) {
    input = document.createElement("select");
    const options = field.enum.map((code) => new Option(NEIGHBORHOODS[code] ?? code, code));
    options.sort((a, b) => a.text.localeCompare(b.text, "fr"));
    input.append(...options);
  } else {
    input = document.createElement("input");
    input.inputMode = field.type === "integer" ? "numeric" : "decimal";
    input.autocomplete = "off";
    const format = name === "YearBuilt" ? String : number;
    hint.textContent = `De ${format(field.minimum)} à ${format(field.maximum)}`;
  }
  input.id = input.name = name;
  input.value = DEFAULTS[name];
  const error = document.createElement("span");
  error.className = "error";
  error.id = `${name}-error`;
  input.setAttribute("aria-describedby", `${hint.id} ${error.id}`);
  input.addEventListener("input", () => { showError(name, ""); clearResult(); draw(); });
  box.append(label, hint, input, error);
  $("fields").append(box);
}

function showError(name, message) {
  $(`${name}-error`).textContent = message;
  if (message) $(name).setAttribute("aria-invalid", "true");
  else $(name).removeAttribute("aria-invalid");
}

function read(name) {
  const field = schema[name];
  const text = $(name).value.trim();
  if (field.enum) return field.enum.includes(text) ? { value: text } : { error: "Choisissez un quartier." };
  // Spaces group thousands in French, and a comma marks decimals.
  const value = Number(text.replace(/\s/g, "").replace(",", "."));
  if (text === "" || !Number.isFinite(value)) return { error: "Saisissez un nombre." };
  if (field.type === "integer" && !Number.isInteger(value)) return { error: "Saisissez un nombre entier." };
  if (value < field.minimum || value > field.maximum) {
    return { error: `Saisissez une valeur ${$(`${name}-hint`).textContent.toLowerCase()}.` };
  }
  return { value };
}

function clearResult() {
  $("problem").textContent = "";
  if ($("result").dataset.empty !== "true") {
    $("result").dataset.empty = "true";
    $("result").textContent = "Décrivez la maison, puis estimez son prix.";
  }
}

function showResult({ prediction_usd: price, model_version: version }) {
  const amount = document.createElement("p");
  amount.className = "price";
  amount.textContent = `${number(Math.round(price))}\u00a0$`;
  const detail = document.createElement("p");
  detail.textContent = `Prix de vente estimé, en dollars américains de 2006 à 2010. Version du modèle\u00a0: ${version}.`;
  $("result").dataset.empty = "false";
  $("result").replaceChildren(amount, detail);
  $("result").scrollIntoView({ block: "nearest" });
}

function draw() {
  const get = (name) => {
    const { value } = read(name);
    return value === undefined ? DEFAULTS[name] : value;
  };
  const ground = 270;
  const wall = 95 + get("OverallQual") * 3;
  const width = 130 + 170 * Math.sqrt((get("GrLivArea") - 334) / 5308);
  const cars = get("GarageCars");
  const garage = cars * 34 + (cars ? 14 : 0);
  const left = (640 - width - garage) / 2;
  const top = ground - wall;
  const depth = get("TotalBsmtSF") ? 24 + 70 * Math.sqrt(get("TotalBsmtSF") / 6110) : 0;
  const yard = 330 + 300 * Math.sqrt((get("LotArea") - 1300) / 213945);
  const rect = (x, y, w, h, fill) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`;
  const parts = [
    rect(0, ground, 640, 130, "#5d4a3c"),
    rect(320 - yard / 2, ground, yard, 12, "#7fa65a"),
    depth && rect(left + 6, ground, width - 12, depth, "#b9c0c6"),
    depth && rect(left + 14, ground + 6, width - 28, depth - 14, "#8d979f"),
    rect(left, top, width, wall, "#ffffff"),
    `<polygon points="${left - 14},${top} ${left + width / 2},${top - 62} ${left + width + 14},${top}" fill="#41566b"/>`,
  ];
  if (cars) {
    const x = left + width;
    parts.push(rect(x, ground - 66, garage, 66, "#e6ecf0"), rect(x, ground - 74, garage + 8, 10, "#41566b"));
    for (let i = 0; i < cars; i += 1) parts.push(rect(x + 9 + i * 34, ground - 46, 28, 46, "#8fa3b5"));
  }
  parts.push(rect(left + width / 2 - 13, ground - 50, 26, 50, "#f5c02c"));
  const beds = get("BedroomAbvGr");
  const slot = width / Math.max(beds, 1);
  const pane = Math.min(26, slot * 0.6);
  for (let i = 0; i < beds; i += 1) {
    parts.push(rect(left + slot * (i + 0.5) - pane / 2, top + 14, pane, 30, "#5b8fb0"));
  }
  $("house").innerHTML = parts.filter(Boolean).join("");
}

async function estimate(event) {
  event.preventDefault();
  if (busy) return;
  clearResult();
  const values = {};
  let first;
  for (const name of Object.keys(schema)) {
    const { value, error } = read(name);
    showError(name, error ?? "");
    if (error) first ??= name;
    else values[name] = value;
  }
  if (first) {
    $(first).focus();
    return;
  }
  busy = true;
  $("submit").disabled = true;
  $("submit").textContent = "Estimation en cours…";
  const slow = setTimeout(() => {
    $("result").textContent = "Le service d'estimation démarre. Cela peut prendre quelques secondes.";
  }, 3000);
  const submitted = JSON.stringify(values);
  let problem = "";
  try {
    const response = await fetch(`${API}/api/v1/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: submitted,
      credentials: "same-origin", // Carries Vercel's access cookie when the site is protected.
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (response.status === 422) {
      const { detail } = await response.json();
      for (const item of detail) {
        const name = item.loc.at(-1);
        if (schema[name]) showError(name, "Cette valeur n'est pas acceptée.");
      }
      problem = "Le service d'estimation n'a pas accepté ces informations. Vérifiez les valeurs et réessayez.";
    } else if (response.status === 500) {
      // The API answers 500 when the model gives an impossible price, which happens for some unusual homes.
      problem = "Le modèle n'a pas pu donner de prix cohérent pour cette maison. Cela arrive avec des combinaisons inhabituelles\u00a0: essayez de modifier une valeur.";
    } else if (!response.ok) {
      problem = "Le service d'estimation est indisponible pour le moment. Réessayez plus tard.";
    } else {
      const result = await response.json();
      if (!Number.isFinite(result.prediction_usd) || result.prediction_usd < 0) {
        throw new SyntaxError("Invalid price");
      }
      const current = JSON.stringify(Object.fromEntries(Object.keys(schema).map((name) => [name, read(name).value])));
      if (current === submitted) showResult(result);
      else problem = "Les informations ont changé pendant l'estimation. Relancez-la pour la mettre à jour.";
    }
  } catch (error) {
    if (error.name === "TimeoutError") {
      problem = "Le service d'estimation a mis trop de temps à répondre. Réessayez.";
    } else if (error instanceof SyntaxError) {
      problem = "Le service d'estimation a renvoyé une réponse inutilisable. Réessayez plus tard.";
    } else {
      problem = "Impossible de joindre le service d'estimation. Vérifiez votre connexion et réessayez.";
    }
  } finally {
    clearTimeout(slow);
    busy = false;
    $("submit").disabled = false;
    $("submit").textContent = "Estimer le prix de vente";
  }
  if (problem) {
    $("result").dataset.empty = "false";
    clearResult();
    $("problem").textContent = problem;
  }
}

async function start() {
  try {
    const response = await fetch("schema.json");
    if (!response.ok) throw new Error("Missing schema");
    schema = await response.json();
  } catch {
    $("problem").textContent = "Le formulaire n'a pas pu être chargé. Rechargez la page pour réessayer.";
    return;
  }
  for (const [name, field] of Object.entries(schema)) addField(name, field);
  clearResult();
  draw();
  $("form").addEventListener("submit", estimate);
  $("submit").disabled = false;
}

start();
