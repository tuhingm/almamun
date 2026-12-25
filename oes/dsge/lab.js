/* The engine that the DSGE Lab (oes/dsge/) and the DSGE Model Maker (oes/model-maker.html) share: the editor, the equation form, the saved
   models, the solver and the results. <body data-page="maker"> is the Model Maker. Designed and implemented by Dr Tuhin Al Mamun. */
(() => {
"use strict";
// Models are solved by Dynare 6 on GNU Octave (oes-dynare in render.yaml) when that server answers, and in the browser by solver.py.
// ?api=... names another server.
const HERE = new URL(".", document.currentScript.src).href, HOME = new URL("../../", HERE).href;       // this folder, and the root of the site
const MAKER = document.body.dataset.page === "maker", MAKER_URL = HOME + "oes/model-maker.html", LAB_URL = HOME + "oes/dsge/index.html", FORMS = ["designer", "agents", "builder"];
const API = (new URLSearchParams(location.search).get("api") || "https://oes-dynare.onrender.com").replace(/\/$/, "");

// Guide models of the lab. Add one: put its .mod file in dsge-guide/models/<id>/ and add a line here.
const GUIDE = [
  { id: "rbc", name: "Real business cycle (RBC)", file: HOME + "dsge-guide/models/rbc/rbc.mod",
    guide: HOME + "dsge-guide/rbc.html", units: "x100", kind: "textbook", unit: "log", match: { y: "y", c: "c", i: "i" },
    blurb: "Households, firms, capital and a productivity shock. The starting point of every DSGE course.",
    tips: [
      "Make the shock die out faster: set <code>rho = 0.5;</code> and compare output and investment.",
      "Make labour supply less elastic: set <code>phi = 3;</code>. Hours respond less, and so does output.",
      "Raise the capital share: <code>alpha = 0.40;</code>. Watch the steady state and the persistence of output.",
      "Look at the raw responses: delete <code>hp_filter=1600</code> to get moments of the unfiltered series."
    ] },
];
// The other models come from library.json (written by tools/dsge_library.py): course and guide models that solve in this service.
let LIB = [], TOPIC = "";
const OWN = MAKER ? [
  { id: "designer", name: "Choose the features", blurb: "Switch on sticky prices, banks, energy, trade and more. The equations and the Dynare file are written while you choose." },
  { id: "agents", name: "Write the problems of your agents", blurb: "Say what each agent maximizes and its constraints. OES takes the derivatives and writes the model and its text." },
  { id: "builder", name: "Write the equations", blurb: "Type your own variables, parameters and equations. The form writes the Dynare file." }
] : [
  { id: "blank", name: "Blank Dynare file", blurb: "An empty editor: write your whole model in Dynare code yourself." },
  { id: "open", name: "Open a .mod file", blurb: "Load a Dynare model file from your computer and run it here." }
];
const BLANK = `// My DSGE model
// A complete small example: replace it with your own model and press Run.

// ---- 1. Declarations ----
var y x;              // endogenous variables
varexo e;             // shocks
parameters rho a;     // parameters

// ---- 2. Parameter values ----
rho = 0.9;
a   = 0.5;

// ---- 3. Equations: one per endogenous variable ----
// x(-1) = last period, y(+1) = expected next period
model;
  x = rho*x(-1) + e;
  y = a*y(+1) + x;
end;

// ---- 4. Starting values for the steady-state solver ----
initval;
  x = 0;
  y = 0;
end;

// ---- 5. Shocks ----
shocks;
  var e; stderr 0.01;
end;

// ---- 6. Solve and simulate ----
steady;
check;
stoch_simul(order=1, irf=20) y x;
`;
const NK_EXAMPLE = {
  name: "3-equation New Keynesian model", vars: "y pi r v rn", exo: "e_v e_a",
  pars: [["sigma", "1"], ["beta", "0.99"], ["kappa", "0.1"], ["phi_pi", "1.5"], ["phi_y", "0.125"], ["rho_v", "0.5"], ["rho_a", "0.8"]],
  eqs: "y = y(+1) - (1/sigma)*(r - pi(+1) - rn);   // IS curve\npi = beta*pi(+1) + kappa*y;               // Phillips curve\nr = phi_pi*pi + phi_y*y + v;              // Taylor rule\nv = rho_v*v(-1) + e_v;                    // monetary policy shock\nrn = rho_a*rn(-1) + e_a;                  // natural-rate shock",
  ssMode: "init", init: {}, ssm: "", sd: { e_v: "0.0025", e_a: "0.01" }, irf: "20", order: "1", hp: false, show: "y pi r"
};
const EMPTY_B = { name: "", vars: "", exo: "", pars: [["", ""]], eqs: "", ssMode: "init", init: {}, ssm: "", sd: {}, irf: "40", order: "1", hp: false, show: "" };
const FUNCS = new Set(["exp", "log", "ln", "log10", "sqrt", "abs", "sign", "sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh",
  "min", "max", "normcdf", "normpdf", "erf", "erfc", "steady_state", "expectation", "diff", "adl", "STEADY_STATE"]);
const SAMPLE = {};
let current = null, last = null, PIN = null, SWEEP = null, wokeUp = false, B = JSON.parse(JSON.stringify(EMPTY_B)), editedByHand = false;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fmt = (v, d = 4) => (v === null || v === undefined || !isFinite(v)) ? "–" :
  (Math.abs(v) >= 1e6 || (Math.abs(v) < 1e-4 && v !== 0)) ? Number(v).toExponential(3) : Number(v).toFixed(d);
const words = s => (s || "").split(/[\s,;]+/).filter(Boolean);
const slug = s => (s || "model").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").replace(/^(?=\d)/, "m_") || "model";
$("year").textContent = new Date().getFullYear();

// ---------- My models (localStorage; may be unavailable) ----------
const KEY = "oes-dsge-mine";
function mine() { try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; } }
function setMine(list) { try { localStorage.setItem(KEY, JSON.stringify(list)); return true; } catch (e) { return false; } }

// ---------- how far a model is meant to match real data ----------
const KIND = { textbook: "Textbook calibration", experiment: "Experiment", estimated: "Estimated on US data" };
const reality = m => !m || !m.kind ? "" : m.kind === "estimated" ? "<b>Estimated on US data.</b> The parameters and shock sizes are posterior means from US data for 1966–2007."
  : m.kind === "experiment" ? `<b>Experiment.</b> It shows the effect of ${esc(m.shock)}. Its moments do not describe a whole business cycle.`
  : "<b>Textbook calibration.</b> It uses standard parameter values and round shock sizes to show a mechanism. It is not fitted to the data of a country.";
// ---------- model picker ----------
const card = (m, cls = "") => m.soon
  ? `<button type="button" class="soon" disabled><b>${esc(m.name)}</b><small>${esc(m.blurb)}</small></button>`
  : `<button type="button" class="${cls}" data-id="${esc(m.id)}" aria-pressed="${!!(current && current.id === m.id)}"><b>${esc(m.name)}</b><small>${esc(m.blurb)}</small>${m.kind ? `<em class="${m.kind}">${KIND[m.kind]}</em>` : ""}</button>`;
function drawModels() {
  $("m-own").innerHTML = OWN.map(m => card(m, "own")).join("");
  if (!MAKER) drawLibrary();
  const my = mine();
  $("m-mine-wrap").style.display = my.length ? "block" : "none";
  $("m-mine").innerHTML = my.map(m => `<div class="mine">${card({ id: m.id, name: m.name, blurb: `${m.design ? "Chosen features" : m.form ? "Problems of the agents" : m.builder ? "Equation form" : "Dynare file"} · saved ${new Date(m.saved).toLocaleDateString()}` }, "own")}<button type="button" class="del" data-del="${esc(m.id)}" title="Delete from My models" aria-label="Delete ${esc(m.name)}">×</button></div>`).join("");
  document.querySelectorAll("#s-model button[data-id]").forEach(b => b.onclick = () => choose(b.dataset.id));
  document.querySelectorAll("#m-mine .del").forEach(b => b.onclick = () => {
    const m = mine().find(x => x.id === b.dataset.del);
    if (m && confirm(`Delete "${m.name}" from My models? This cannot be undone.`)) { setMine(mine().filter(x => x.id !== m.id)); if (current && current.id === m.id) current = null; drawModels(); }
  });
}
const ALL = () => MAKER ? [] : GUIDE.map(m => ({ topic: "Growth and business cycles", ref: "DSGE Guide", ...m })).concat(LIB);
function drawLibrary() {
  const all = ALL(), topics = [...new Set(all.map(m => m.topic))], q = $("lib-q").value.trim().toLowerCase();
  const show = all.filter(m => q ? q.split(/\s+/).every(w => (m.name + " " + m.blurb + " " + m.topic + " " + m.ref).toLowerCase().includes(w)) : !TOPIC || m.topic === TOPIC);
  $("lib-count").textContent = all.length > 1 ? `(${all.length} examples, all checked against Dynare 6)` : "";
  $("lib-topics").innerHTML = topics.length < 2 ? "" : [["", "All"], ...topics.map(t => [t, t])].map(([v, n]) =>
    `<button type="button" data-t="${esc(v)}" aria-pressed="${!q && TOPIC === v}">${esc(n)} <span class="hint">${v ? all.filter(m => m.topic === v).length : all.length}</span></button>`).join("");
  $("lib-topics").querySelectorAll("button").forEach(b => b.onclick = () => { TOPIC = b.dataset.t; $("lib-q").value = ""; drawModels(); });
  $("m-guide").innerHTML = show.map(m => card({ ...m, blurb: m.blurb + " " + m.ref + "." })).join("") || `<p class="hint">No ready model matches. Try another word, or write the model with the builder.</p>`;
}
if (!MAKER) $("lib-q").oninput = drawModels;
function setContext(m) { if (window.DSGELab) DSGELab.before = null;
  $("guide-link").innerHTML = m.guide ? `Explained in ${m.ref && m.ref !== "DSGE Guide" ? esc(m.ref) + " of the course" : "the guide"}: <a href="${m.guide}" style="color:var(--navy);font-weight:700">${esc(m.name)} →</a>` : "";
  $("tips").innerHTML = m.tips ? `<b>Try this</b><ul>${m.tips.map(t => `<li>${t}</li>`).join("")}</ul>` : "";
  $("tips").style.display = m.tips ? "block" : "none";
  $("reality").innerHTML = reality(m); $("reality").className = "reality " + (m.kind || ""); $("reality").hidden = !m.kind;
  $("units").value = m.units || "raw";
  if ($("builder")) $("builder").style.display = m.builder ? "block" : "none"; if (LAB.designer && !m.designer) LAB.designer.show(false); if (LAB.agents && !m.agents) LAB.agents.show(false);
  $("sync-note").textContent = m.builder || m.designer || m.agents ? `This file is written by the ${m.designer ? "designer" : "form"} above: changes typed here are replaced when you change something there.` : "";
}
let LOADING = null;       // the model file being fetched; Run waits for it
async function choose(id) {
  if (id === "open") { $("file").click(); return; }
  const my = mine().find(m => m.id === id);
  if (!MAKER && (FORMS.includes(id) || my && (my.design || my.form || my.builder))) { location.href = MAKER_URL + location.search + "#model=" + id; return; }        // the forms are on the page of the Model Maker
  const form = id === "designer" || my && my.design ? "designer" : id === "agents" || my && my.form ? "agents" : "";
  if (form) { if (LAB[form]) { my ? LAB[form].open(my.design || my.form) : LAB[form].show(true); $(form).scrollIntoView({ behavior: "smooth" }); } return; }
  const g = ALL().find(m => m.id === id);
  if (g) {
    current = { ...g }; setContext(current); drawModels();
    if (!SAMPLE[id]) {
      $("mod").value = "Loading…";
      const mine = current, job = LOADING = fetch(g.file, { cache: "no-cache" }).then(r => { if (!r.ok) throw new Error(r.status); return r.text(); })
        .then(t => { t = (g.prefix || "") + t; for (const [k, v] of Object.entries(g.set || {})) { const a = assignment(t, k); if (a) t = t.slice(0, a.from) + " " + v + t.slice(a.to); } return t; });      // values the Lab opens this file with
      let text; try { text = SAMPLE[id] = await job; } catch (e) { text = "// Could not load the model file (" + e.message + "). Check the connection and choose the model again."; }
      if (LOADING === job) LOADING = null;
      if (current !== mine) return;                       // another model was chosen in the meantime
      if (!SAMPLE[id]) { $("mod").value = text; return; }
    }
    $("mod").value = SAMPLE[id];
    if (/^#model=/.test(location.hash) || g.file.startsWith(HOME + "teaching")) history.replaceState(null, "", "#model=" + id);
  } else if (id === "blank") {
    current = { id: "blank", name: "My model", units: "raw", original: "" }; setContext(current); drawModels(); $("mod").value = ""; $("mod").focus();
  } else if (id === "builder") {
    current = { id: "builder", name: B.name || "My model", builder: true, units: "raw" }; setContext(current); drawModels(); fillBuilder(); gen();
    $("builder").scrollIntoView({ behavior: "smooth" });
  } else if (my) {
    current = { id: my.id, name: my.name, units: my.units || "raw", builder: !!my.builder, original: my.mod, mine: true };
    setContext(current); drawModels();
    if (my.builder) { B = JSON.parse(JSON.stringify(my.builder)); fillBuilder(); }
    $("mod").value = my.mod;
  }
  editedByHand = false;
}

// ---------- model builder ----------
function fillBuilder() {
  $("b-name").value = B.name; $("b-var").value = B.vars; $("b-exo").value = B.exo; $("b-eq").value = B.eqs; $("b-ssm").value = B.ssm;
  $("b-irf").value = B.irf; $("b-order").value = B.order; $("b-hp").checked = B.hp; $("b-show").value = B.show;
  document.querySelectorAll("input[name=b-ssm]").forEach(r => r.checked = r.value === B.ssMode);
  drawPars(); drawVarInputs();
}
function drawPars() {
  if (!B.pars.length) B.pars.push(["", ""]);
  $("b-par").innerHTML = B.pars.map((p, i) => `<div class="prow"><input type="text" data-p="${i}" data-k="0" value="${esc(p[0])}" placeholder="name, e.g. beta" aria-label="Parameter name"><input type="text" data-p="${i}" data-k="1" value="${esc(p[1])}" placeholder="value, e.g. 0.99" aria-label="Parameter value"><button type="button" data-rm="${i}" title="Remove" aria-label="Remove parameter">×</button></div>`).join("");
  $("b-par").querySelectorAll("input").forEach(el => el.oninput = () => { B.pars[+el.dataset.p][+el.dataset.k] = el.value.trim(); gen(); });
  $("b-par").querySelectorAll("button[data-rm]").forEach(el => el.onclick = () => { B.pars.splice(+el.dataset.rm, 1); drawPars(); gen(); });
}
function drawVarInputs() {
  const vs = words(B.vars), xs = words(B.exo);
  $("b-init").innerHTML = vs.map(v => `<label><span>${esc(v)}</span><input type="number" step="any" data-init="${esc(v)}" value="${esc(B.init[v] ?? "0")}"></label>`).join("") || '<span class="hint">Add endogenous variables first.</span>';
  $("b-sd").innerHTML = xs.map(x => `<label><span>${esc(x)}</span><input type="number" step="any" min="0" data-sd="${esc(x)}" value="${esc(B.sd[x] ?? "0.01")}"></label>`).join("") || '<span class="hint">Add shocks first.</span>';
  $("b-init").querySelectorAll("input").forEach(el => el.oninput = () => { B.init[el.dataset.init] = el.value; gen(); });
  $("b-sd").querySelectorAll("input").forEach(el => el.oninput = () => { B.sd[el.dataset.sd] = el.value; gen(); });
  $("b-init").style.display = B.ssMode === "init" ? "grid" : "none";
  $("b-ssm-box").style.display = B.ssMode === "ssm" ? "grid" : "none";
}
function readBuilder() {
  B.name = $("b-name").value; B.vars = $("b-var").value; B.exo = $("b-exo").value; B.eqs = $("b-eq").value; B.ssm = $("b-ssm").value;
  B.irf = $("b-irf").value; B.order = $("b-order").value; B.hp = $("b-hp").checked; B.show = $("b-show").value;
  B.ssMode = (document.querySelector("input[name=b-ssm]:checked") || {}).value || "init";
}
const eqLines = t => (t || "").split("\n").map(l => l.replace(/\/\/.*$/, "").trim()).filter(Boolean)
  .join("\n").split(";").map(l => l.replace(/\s+/g, " ").trim()).filter(Boolean);
function checkBuilder() {
  const vs = words(B.vars), xs = words(B.exo), ps = B.pars.map(p => p[0]).filter(Boolean), eqs = eqLines(B.eqs), msgs = [];
  const bad = [...vs, ...xs, ...ps].filter(n => !/^[A-Za-z_]\w*$/.test(n));
  if (bad.length) msgs.push("Names must start with a letter and use only letters, digits and _: " + bad.join(", "));
  const all = [...vs, ...xs, ...ps], dup = all.filter((n, i) => all.indexOf(n) !== i);
  if (dup.length) msgs.push("Used twice: " + [...new Set(dup)].join(", "));
  const known = new Set(all), unknown = new Set();
  eqs.forEach(e => (e.match(/[A-Za-z_]\w*/g) || []).forEach(w => { if (!known.has(w) && !FUNCS.has(w)) unknown.add(w); }));
  if (unknown.size) msgs.push("Not declared: " + [...unknown].join(", ") + " (add to variables, shocks or parameters)");
  const miss = B.pars.filter(p => p[0] && !p[1]).map(p => p[0]);
  if (miss.length) msgs.push("Parameters without a value: " + miss.join(", "));
  if (!vs.length && !eqs.length && !xs.length) { $("b-check").className = "check"; $("b-check").textContent = "Start by typing your endogenous variables, shocks, parameters and equations."; return; }
  const eqOk = vs.length > 0 && eqs.length === vs.length;
  const head = `${eqs.length} equation${eqs.length === 1 ? "" : "s"} for ${vs.length} endogenous variable${vs.length === 1 ? "" : "s"}` + (eqOk ? " ✓" : vs.length ? " (they must be equal)" : "");
  $("b-check").className = "check " + (eqOk && !msgs.length ? "ok" : "bad");
  $("b-check").innerHTML = esc(head) + (msgs.length ? "<br>" + msgs.map(esc).join("<br>") : eqOk ? "<br>Ready to run." : "");
}
function gen() {
  if (!current || !current.builder) return;
  readBuilder(); drawVarInputs(); checkBuilder();
  current.name = B.name || "My model";
  const vs = words(B.vars), xs = words(B.exo), ps = B.pars.filter(p => p[0]);
  if (!vs.length && !xs.length && !ps.length && !B.eqs.trim()) { $("mod").value = ""; editedByHand = false; return; }
  const L = [`// ${B.name || "My DSGE model"}`, "// Written with the OES model builder", ""];
  if (vs.length) L.push(`var ${vs.join(" ")};`);
  if (xs.length) L.push(`varexo ${xs.join(" ")};`);
  if (ps.length) { L.push(`parameters ${ps.map(p => p[0]).join(" ")};`, ""); ps.forEach(p => L.push(`${p[0]} = ${p[1] || "NaN"};`)); }
  L.push("", "model;");
  B.eqs.split("\n").forEach(l => { const t = l.trim(); if (!t) return; const code = t.replace(/\/\/.*$/, "").trim(), cm = t.slice(code.length).trim();
    L.push("  " + (code && !code.endsWith(";") ? code + ";" : code) + (cm ? "   " + cm : "")); });
  L.push("end;", "");
  if (B.ssMode === "ssm") { L.push("steady_state_model;"); B.ssm.split("\n").forEach(l => { const t = l.trim(); if (t) L.push("  " + (t.endsWith(";") || t.startsWith("//") ? t : t + ";")); }); L.push("end;", ""); }
  else if (vs.length) { L.push("initval;"); vs.forEach(v => L.push(`  ${v} = ${B.init[v] ?? 0};`)); L.push("end;", ""); }
  if (xs.length) { L.push("shocks;"); xs.forEach(x => L.push(`  var ${x}; stderr ${B.sd[x] ?? 0.01};`)); L.push("end;", ""); }
  const opts = [`order=${Math.max(1, Math.min(3, parseInt(B.order) || 1))}`, `irf=${Math.max(0, parseInt(B.irf) || 0)}`];
  if (B.hp) opts.push("hp_filter=1600");
  L.push("steady;", "check;", `stoch_simul(${opts.join(", ")})${words(B.show).length ? " " + words(B.show).join(" ") : ""};`);
  $("mod").value = L.join("\n") + "\n";
  editedByHand = false;
}
if ($("builder")) {
  ["b-name", "b-var", "b-exo", "b-eq", "b-ssm", "b-irf", "b-order", "b-hp", "b-show"].forEach(id => $(id).addEventListener("input", gen));
  document.querySelectorAll("input[name=b-ssm]").forEach(r => r.onchange = gen);
  $("b-addpar").onclick = () => { readBuilder(); B.pars.push(["", ""]); drawPars(); gen(); };
  $("b-example").onclick = () => { B = JSON.parse(JSON.stringify(NK_EXAMPLE)); fillBuilder(); gen(); };
  $("b-clear").onclick = () => { if (confirm("Clear the builder?")) { B = JSON.parse(JSON.stringify(EMPTY_B)); fillBuilder(); gen(); } };
}

// ---------- editor helpers ----------
$("mod").addEventListener("keydown", e => {
  if (e.key === "Tab") { e.preventDefault(); const t = e.target, s = t.selectionStart; t.setRangeText("  ", s, t.selectionEnd, "end"); }
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); }
});
$("mod").addEventListener("input", () => { editedByHand = true; emptyHint(); });
function emptyHint() { $("empty-hint").style.display = $("mod").value.trim() ? "none" : "block"; }
$("ins-template").onclick = () => { $("mod").value = BLANK; emptyHint(); };
setInterval(emptyHint, 800);
$("reset").onclick = () => {
  if (!current) return;
  if (current.builder) gen();
  else if (SAMPLE[current.id]) $("mod").value = SAMPLE[current.id];
  else if (current.original !== undefined) $("mod").value = current.original;
};
$("upload").onclick = () => $("file").click();
$("file").onchange = async e => {
  const f = e.target.files[0]; e.target.value = ""; if (!f) return;
  const text = await f.text();
  current = { id: "file", name: f.name.replace(/\.(mod|txt)$/i, ""), units: "raw", original: text }; setContext(current); drawModels();
  $("mod").value = text; $("s-edit").scrollIntoView({ behavior: "smooth" });
};
const save = (text, name) => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: "text/plain" })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
$("download").onclick = () => save($("mod").value, slug(current && current.name) + ".mod");
$("dl-log").onclick = () => last && save(last.log || "", slug(current && current.name) + "_dynare_log.txt");
/* a model of a form is kept with the settings of the form, so that it opens there again */
function saveMine() {
  const list = mine(), mod = $("mod").value, design = LAB.designer && LAB.designer.state(mod), form = !design && LAB.agents && LAB.agents.state(mod), name = (prompt("Name for this model:", (current && current.name) || "My model") || "").trim();
  if (!name) return false;
  const old = list.find(m => current && current.mine ? m.id === current.id : m.name.toLowerCase() === name.toLowerCase()), builder = current && current.builder && !editedByHand ? JSON.parse(JSON.stringify(B)) : null;
  const entry = { id: old ? old.id : "mine-" + Date.now(), name, mod, units: $("units").value, builder, ...(design ? { design: { ...design, n: name } } : form ? { form: { ...form, name } } : {}), saved: Date.now() };
  if (old) list[list.indexOf(old)] = entry; else list.unshift(entry);
  if (!setMine(list)) { alert("This browser does not allow saving. Use Download .mod instead."); return false; }
  if (!design && !form) { current = { id: entry.id, name, units: entry.units, builder: !!builder, original: mod, mine: true }; if (builder) B = JSON.parse(JSON.stringify(builder)); setContext(current); }
  drawModels(); note("Saved to My models."); return true;
}
$("save-mine").onclick = saveMine;
const b64 = s => btoa(unescape(encodeURIComponent(s))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const unb64 = s => decodeURIComponent(escape(atob(s.replace(/-/g, "+").replace(/_/g, "/"))));
$("share").onclick = async () => {
  const url = LAB_URL + "#m=" + b64(JSON.stringify({ n: (current && current.name) || "Shared model", m: $("mod").value, u: $("units").value }));
  try { await navigator.clipboard.writeText(url); note("Share link copied. Anyone who opens it gets this model in the editor."); }
  catch (e) { prompt("Copy this link:", url); }
};
function note(t) { $("server-note").textContent = t; setTimeout(idle, 4000); }
function loadShared() {
  const m = location.hash.match(/^#m=([\w-]+)/); if (!m) return false;
  try {
    const d = JSON.parse(unb64(m[1]));
    current = { id: "shared", name: d.n || "Shared model", units: d.u || "raw", original: d.m }; setContext(current); drawModels();
    $("mod").value = d.m; $("guide-link").innerHTML = `<b>Shared model:</b> ${esc(current.name)}. Press ★ Save to keep a copy.`;
    return true;
  } catch (e) { return false; }
}

// ---------- solver ----------
let worker = null, jobs = 0; const waiting = {};
const idle = () => { $("server-note").textContent = "Ctrl+Enter also runs the model."; };
function getWorker() {
  if (worker) return worker;
  worker = new Worker(HERE + "solver-worker.js?v=20261225f");
  worker.onmessage = e => {
    const m = e.data;
    if (m.type === "status") { $("status-text").textContent = m.text; return; }
    if (m.type === "ready") return;
    if (m.type === "progress") { $("status-text").textContent = m.text; $("stop").hidden = !m.stop; return; }
    const p = waiting[m.job]; if (!p) return; delete waiting[m.job];
    m.type === "result" ? p.ok(m.result) : p.bad(new Error(m.error));
  };
  worker.onerror = () => { Object.values(waiting).forEach(p => p.bad(new Error("Python could not start."))); worker = null; };
  worker.postMessage({ cmd: "init" });
  return worker;
}
const ask = m => new Promise((ok, bad) => { const job = ++jobs; waiting[job] = { ok, bad }; getWorker().postMessage({ ...m, job }); });
const solveHere = (mod, more) => new Promise((ok, bad) => { const job = ++jobs; waiting[job] = { ok, bad }; getWorker().postMessage({ cmd: "run", job, mod, ...more }); });
$("stop").onclick = () => { $("stop").hidden = true; $("status-text").textContent = "Finishing with the draws so far…"; getWorker().postMessage({ cmd: "stop" }); };
let SERVER = false, giveUp = null;        // SERVER: the Dynare server answers. It sleeps when nobody uses it; the first question wakes it
const withDynare = () => SERVER && document.querySelector("input[name=engine]:checked").value === "dynare";
document.querySelectorAll("input[name=engine]").forEach(r => r.onchange = () => { try { localStorage.setItem("oes-dsge-engine", r.value); } catch (e) { /* the choice holds for this visit */ } });
fetch(API + "/health").then(r => r.ok ? r.json() : null).then(d => {
  if (!d || d.service !== "oes-dynare") return; SERVER = true; $("engine").hidden = false; let v = null; try { v = localStorage.getItem("oes-dsge-engine"); } catch (e) { /* no storage */ }
  if (v === "here") document.querySelector("input[name=engine][value=here]").checked = true;
}).catch(() => { /* no server: the site solver does the work */ });
async function askDynare(mod) {
  const t0 = Date.now(), stop = new AbortController(), tick = setInterval(() => { const s = Math.round((Date.now() - t0) / 1000); $("status-text").textContent = `Dynare is solving the model… ${s} s`; if (s > 8) $("skip").hidden = false; }, 1000); giveUp = () => stop.abort();
  try {
    const r = await fetch(API + "/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mod }), signal: stop.signal }), d = await r.json().catch(() => ({}));
    if (!r.ok) { const e = new Error(typeof d.detail === "string" ? d.detail : "Server error " + r.status); e.refused = r.status === 422; throw e; }
    return d;
  } finally { clearInterval(tick); $("skip").hidden = true; giveUp = null; }
}
$("skip").onclick = () => { if (giveUp) giveUp(); };
async function solve(mod, main) {
  const more = LAB.needs ? await LAB.needs(mod) : {};
  if (main && withDynare() && !more.estimation) {
    $("status-text").textContent = "Dynare is solving the model…"; let why = "";
    try { const d = await askDynare(mod); if (d.ok || !/longer than \d+ s/.test(d.error || "")) return d; why = "The model takes longer than the Dynare server allows"; }
    catch (e) { why = e.name === "AbortError" ? "You chose the site solver" : e.refused ? "The Dynare server does not run this file. " + e.message.replace(/ Rename it.*$/, "") : "The Dynare server did not answer (" + e.message + ")"; }
    $("status-text").textContent = "Solving the model in your browser…"; const j = await solveHere(mod, more); j.notes = [`${why.replace(/\.$/, "")}. This result comes from the site solver.`, ...(j.notes || [])]; return j;
  }
  const j = await solveHere(mod, more);
  if (!j.needs_dynare || !SERVER || more.estimation) return j;
  $("status-text").textContent = "Solving the model in Dynare…"; return askDynare(mod);
}
function wake() { idle(); getWorker(); }
async function busy(text, work) {
  $("err").innerHTML = ""; $("run").disabled = $("sw-run").disabled = true; $("status").classList.add("on"); $("status-text").textContent = text;
  try { await work(); }
  catch (e) { $("err").innerHTML = `<div class="error">${esc(/fetch|start|importScripts|NetworkError/i.test(e.message) ? "Python could not be downloaded. Check the internet connection and run the model again." : e.message)}</div>`; $("err").scrollIntoView({ block: "center" }); }
  finally { $("stop").hidden = true; $("run").disabled = $("sw-run").disabled = false; $("status").classList.remove("on"); }
}
const run = () => busy("Starting the solver…", async () => {
  while (LOADING) { await LOADING.catch(() => {}); await new Promise(r => setTimeout(r)); }
  const j = await solve($("mod").value, true);
  if (!j.ok) {
    $("err").innerHTML = `<div class="error"><b>${j.needs_dynare ? "This file needs Dynare on your computer." : "The model was not solved."}</b> ${esc(j.error || "See the output below.")}${j.needs_dynare ? " Use Download .mod above and run it there." : ""}${showLine(j.error)}${LAB.before ? ' <button type="button" class="btn2" data-back="1" style="margin-left:6px">Bring back the file before the change</button>' : ""}</div>`;
    $("results").style.display = "none";                    // these belong to the model that was solved before
    $("err").scrollIntoView({ block: "center" }); return;
  }
  last = j; SWEEP = null; show(j); drawSweepForm(); advise(j);
  $("results").scrollIntoView({ behavior: "smooth" });
});
$("run").onclick = run;
// an error with a line number gets a button that marks the line in the editor
function showLine(t) { const m = /\bline (\d+)/i.exec(t || ""); return m ? ` <button type="button" class="btn2" data-line="${m[1]}" style="margin-left:6px">Show line ${m[1]}</button>` : ""; }
$("err").addEventListener("click", e => {
  if (e.target.closest("[data-back]")) { LAB.restore(); return; }
  const b = e.target.closest("[data-line]"); if (!b) return;
  const ed = $("mod"), rows = ed.value.split("\n"), k = Math.min(+b.dataset.line, rows.length) - 1, from = rows.slice(0, k).join("\n").length + (k ? 1 : 0);
  ed.scrollIntoView({ block: "center" }); ed.focus({ preventScroll: true }); ed.setSelectionRange(from, from + rows[k].length);
  ed.scrollTop = Math.max(0, ed.scrollHeight * k / rows.length - ed.clientHeight / 2);
});
// a hint when a designed model has no unique solution
function advise(j) {
  const b = j.blanchard_kahn; if (!b || b.satisfied || !current || !current.designer) return; const m = $("mod").value, tips = [];
  if (/^lam = /m.test(m)) tips.push("lower the share of hand-to-mouth households, or use sticky wages"); if (/^phipi = /m.test(m) && b.n_unstable < b.n_forward) tips.push("raise the reaction to inflation above 1"); if (/^phib = /m.test(m)) tips.push("raise the reaction of taxes to debt"); if (/Balanced trade|no trade in assets/i.test(m)) tips.push(`allow trade in assets, because trade must balance in every quarter without it${/^kappam = /m.test(m) ? ", or lower the cost of changing imports and raise the elasticity between home and foreign goods" : ""}`);
  $("res-notes").innerHTML += `<p style="margin:3px 0"><b>What to try:</b> ${tips.join("; ") || "change the policy rule or the shares of sticky prices and wages"}. The stability map below shows which values work.</p>`; $("res-notes").hidden = false;
}
const HEARD = []; let WORDS = [null, {}];
const LAB = window.DSGELab = { esc, fmt, assignment, run: () => run(), mod: () => $("mod").value, setMod(t) { $("mod").value = t; editedByHand = true; }, current: () => current, last: () => last, unit: d => [scale(d), $("units").value], quick: mods => ask({ cmd: "quick", mods }), solve: mod => ask({ cmd: "run", mod }), scenario: spec => ask({ cmd: "scenario", spec }), equations: (mod, values) => ask({ cmd: "equations", mod, values }), designer: null, agents: null, onResult: null,
  /* a variable or a shock in words: from the designer, or from long_name in the file; the name itself when there is none */
  words(mod) { if (WORDS[0] !== mod) { let W = [LAB.designer, LAB.agents].map(q => q && q.words && q.words(mod)).find(Boolean); if (W) { WORDS = [mod, W]; return W; } { W = {}; for (const m of String(mod).matchAll(/([A-Za-z_]\w*)\s*(?:\$[^$]*\$)?\s*\((?:[^()'"]|'[^'\n]*'|"[^"\n]*")*?\blong_name\s*=\s*(?:'([^'\n]*)'|"([^"\n]*)")/g)) W[m[1]] = (m[2] || m[3] || "").trim(); } const n = {}; Object.values(W).forEach(v => n[v] = (n[v] || 0) + 1); WORDS = [mod, Object.fromEntries(Object.entries(W).filter(([, v]) => v && n[v] === 1))]; } return WORDS[1]; },
  title: (n, mod) => LAB.words(mod || (last && last.mod) || $("mod").value)[n] || n, label: (n, mod) => { const t = LAB.title(n, mod); return t === n ? n : `${t} (${n})`; },
  before: null, restore() { if (!LAB.before) return; LAB.setMod(LAB.before); LAB.before = null; LAB.run(); },      // before: the file as it was before a form under the results rewrote it
  open(m, text) { current = { ...m, original: text }; setContext(current); $("mod").value = text; editedByHand = false; drawModels(); },
  keepAs(name) { if (last && (last.irfs || []).length) PIN = { name, irfs: last.irfs, from: last }; },
  async compare(name, other) { let o = null; await busy("Solving both models…", async () => { o = await solve(other); if (!o.ok) throw new Error(`${name}: ${o.error}`); if (!(o.irfs || []).length) throw new Error(`${name} has no unique stable solution, so there is nothing to compare.`); }); if (!o || !o.ok || !(o.irfs || []).length) return; await run(); PIN = { name, irfs: o.irfs, from: o }; drawIrfs(); },
  at: p => new URL(p, HERE).href, save: () => saveMine(), choose: id => choose(id) };       // at: the address of a file, seen from this folder

// ---------- results ----------
function table(id, head, rows, numFrom = 1) {
  $(id).innerHTML = `<thead><tr>${head.map((h, i) => `<th class="${i >= numFrom ? "n" : ""}">${esc(h)}</th>`).join("")}</tr></thead><tbody>` +
    rows.map(r => `<tr>${r.map((c, i) => i >= numFrom ? `<td class="n">${c}</td>` : `<td>${esc(c)}</td>`).join("")}</tr>`).join("") + "</tbody>";
}
function show(j) {
  $("results").style.display = "block";
  $("log").textContent = j.log || "";
  const bk = j.blanchard_kahn, ss = j.steady_state || [], mod = $("mod").value;
  $("res-sub").textContent = j.solver === "browser" ? "Solved in your browser" + (j.simulation ? (j.simulation.kind === "occbin" ? " with the piecewise-linear method of Guerrieri and Iacoviello (2015)." : " for all periods together (Newton method).") : ` by a ${j.second_order ? "second" : "first"}-order approximation around the steady state.`) : "Solved with Dynare 6 on GNU Octave.";
  $("res-notes").innerHTML = (j.notes || []).map(t => `<p style="margin:3px 0">${esc(t)}</p>`).join(""); $("res-notes").hidden = !(j.notes || []).length;
  $("metrics").innerHTML = [
    ["Status", j.ok ? "Solved" : "Error", j.ok ? "ok" : "bad"],
    ["Blanchard-Kahn", bk ? (bk.satisfied ? "Satisfied" : "Not satisfied") : "–", bk ? (bk.satisfied ? "ok" : "bad") : ""],
    ["Endogenous variables", ss.length || "–", ""],
    ["Shocks", (j.shocks || []).length > 3 ? j.shocks.length : (j.shocks || []).map(s => LAB.title(s, mod)).join(", ") || "–", ""],
    j.simulation && !(j.irfs || []).length ? ["Simulation", j.simulation.periods + " periods", ""] : ["Impulse responses", (j.irfs || []).length ? (j.irfs[0].values.length + " quarters") : "–", ""]
  ].map(([k, v, c]) => `<div class="metric ${c}"><small>${k}</small><b>${esc(v)}</b></div>`).join("");
  table("t-ss", ["Variable", "Steady state"], ss.map(d => [LAB.label(d.name, mod), fmt(d.value)]));
  table("t-par", ["Parameter", "Value"], (j.parameters || []).map(d => [LAB.label(d.name, mod), fmt(d.value)]));
  if (bk) {
    $("bk-text").textContent = `${bk.n_unstable} eigenvalue(s) larger than 1 in modulus for ${bk.n_forward} forward-looking variable(s): ` +
      (bk.satisfied ? "the model has a unique stable solution." : bk.n_unstable > bk.n_forward ? "no stable solution (explosive)." : "many stable solutions (indeterminacy).");
    table("t-eig", ["#", "Modulus", "Stable?"], bk.eigenvalue_moduli.map((m, i) => [String(i + 1), m === null ? "∞" : fmt(m), m === null || m > 1 ? "no" : "yes"]));
  } else { $("bk-text").textContent = "Not computed (add check; or stoch_simul to the model file)."; $("t-eig").innerHTML = ""; }
  const M = j.moments;
  $("mom-block").style.display = M ? "block" : "none";
  if (M) {
    const hp = /hp_filter\s*=/.test($("mod").value);
    $("mom-note").textContent = (hp ? "Theoretical moments of HP-filtered series (λ = 1600). " : "Theoretical moments. ") + "Relative std = std of the variable / std of the first variable." + (M.std.includes(null) ? " A dash means the variable has a unit root, so its variance is not finite." : "");
    const s0 = M.std[0], rel = v => v === null || !s0 ? "–" : fmt(v / s0, 3);
    table("t-mom", ["Variable", "Std. dev.", "Variance", "Relative std", "Autocorr. lag 1"],
      M.variables.map((v, i) => [LAB.label(v, mod), fmt(M.std[i]), fmt(M.variance[i], 6), rel(M.std[i]), M.autocorrelation ? fmt(M.autocorrelation[i][0], 3) : "–"]));
    table("t-corr", ["", ...M.variables], M.variables.map((v, i) => [LAB.label(v, mod), ...M.correlation[i].map(c => fmt(c, 3))]));
  }
  if (LAB.extra) LAB.extra(j);
  drawMatch(j); drawIrfs(); if (LAB.onResult) { j.mod = $("mod").value; LAB.onResult(j); }
}

// ---------- model against US data ----------
let US = null; const PAIR = {};        // PAIR: the choice of variables, kept per model while the page is open
const WHAT = { y: "Output", c: "Consumption", i: "Investment", pi: "Inflation", R: "Policy rate" };
const usData = fetch(HERE + "us-moments.json").then(r => r.ok ? r.json() : null).then(d => { US = d; }).catch(() => {});
function guess(names, mod, ss, sd) {       // for the user's own files: only names that leave no doubt
  const find = (...l) => l.map(n => names.find(v => v.toLowerCase() === n)).find(Boolean) || "";
  const y = find("y", "gdp", "output", "yhat", "y_hat"), c = find("c", "consumption", "chat", "c_hat"), i = find("inv", "invest", "investment", "ihat", "i_hat"), at = ss[y || c];
  return { y, c, i, pi: find("pi", "infl", "inflation", "pihat", "pi_hat"), R: find("r_nom", "rnom", "ffr", "nominal_rate", "int_rate"),
    unit: y && new RegExp("exp\\(\\s*" + y + "\\b").test(mod) ? "log" : at && Math.abs(at) > 1e-8 ? "level" : sd[names.indexOf(y)] > 0.2 ? "percent" : "log" };
}
async function drawMatch(j, chosen) {
  await usData;
  const H = j.hp_moments, box = $("us-block"); box.hidden = !US || !H; if (box.hidden || last !== j) return;
  const ss = Object.fromEntries(j.steady_state.map(d => [d.name, d.value])), key = (current && current.id) || "", lib = current && current.match ? { y: "", c: "", i: "", pi: "", R: "", ...current.match, unit: current.unit } : null;
  let P = PAIR[key] || lib || guess(H.variables, $("mod").value, ss, H.std);
  P = { ...P }; Object.keys(WHAT).forEach(k => { if (P[k] && !H.variables.includes(P[k])) P[k] = ""; });
  $("us-match").innerHTML = Object.entries(WHAT).map(([k, t]) => `<label>${t}<select data-k="${k}"><option value="">Not in the model</option>${H.variables.map(v => `<option value="${esc(v)}"${v === P[k] ? " selected" : ""}>${esc(LAB.label(v))}</option>`).join("")}</select></label>`).join("") +
    `<label>Units of the model<select data-k="unit">${[["log", "Logs: 0.01 is 1%"], ["percent", "Percent: 1 is 1%"], ["level", "Levels"]].map(([v, t]) => `<option value="${v}"${v === P.unit ? " selected" : ""}>${t}</option>`).join("")}</select></label>`;
  $("us-match").querySelectorAll("select").forEach(el => el.onchange = () => { PAIR[key] = { ...P, [el.dataset.k]: el.value }; drawMatch(j, true); });
  const at = k => H.variables.indexOf(P[k]), has = k => at(k) >= 0 && H.std[at(k)] !== null;
  // percent deviations; inflation and the policy rate as annual rates
  const sd = k => { const s = H.std[at(k)], z = Math.abs(ss[P[k]] || 0), u = H.loglinear ? "log" : P.unit; return k === "pi" || k === "R" ? 4 * s * (u === "percent" ? 1 : 100 / (z > 0.5 ? z : 1)) : s * (u === "percent" ? 1 : u === "log" ? 100 : z > 1e-8 ? 100 / z : NaN); };
  const cor = (a, b) => H.correlation[at(a)][at(b)], rows = [], gap = current && current.gap && P.y === (current.match || {}).y, out = gap ? "output gap" : "output";
  const row = (t, m, d, dig = 2, ratio = true) => { if (m !== null && isFinite(m)) rows.push([t, fmt(m, dig), fmt(d, dig), ratio && d ? fmt(m / d, 2) : "–"]); };
  if (has("y")) row(`Std. dev. of ${out}, %`, sd("y"), US.std.y);
  ["c", "i"].forEach(k => { if (!has(k)) return; has("y") && sd("y") > 0 ? row(`Std. dev. of ${WHAT[k].toLowerCase()} relative to ${out}`, sd(k) / sd("y"), US.std[k] / US.std.y) : row(`Std. dev. of ${WHAT[k].toLowerCase()}, %`, sd(k), US.std[k]); });
  ["pi", "R"].forEach(k => { if (has(k)) row(`Std. dev. of ${k === "pi" ? "inflation" : "the policy rate"}, annual %`, sd(k), US.std[k]); });
  if (has("y")) ["c", "i", "pi", "R"].forEach(k => { if (has(k)) row(`Correlation of ${k === "R" ? "the policy rate" : WHAT[k].toLowerCase()} with ${out}`, cor(k, "y"), US.corr_y[k], 2, false); });
  if (has("y")) row(`Autocorrelation of ${out}, one quarter`, H.autocorrelation[at("y")], US.ac1.y, 2, false);
  $("t-us").parentElement.hidden = !rows.length; if (!chosen) $("us-form").open = !rows.length;
  $("us-note").innerHTML = (current && current.kind ? reality(current) + " " : "") + (rows.length ? "" : "Choose below which model variables are output, consumption, investment, inflation and the policy rate.");
  if (rows.length) table("t-us", ["Moment", "Model", "US data", "Model / data"], rows);
  $("us-foot").textContent = `${US.source}, ${US.first} to ${US.last}. Model and data are both HP-filtered (λ = 1600).` + (gap ? " The model has an output gap; the data column uses HP-filtered output." : "") + (current && current.topic === "Open economy" ? " US data are only a reference point for an open-economy model." : "");
}
function scale(d) {
  // rounding noise (a variable that does not respond) is zero; drawn as it is, it would give an axis of 1e-19
  if (d.values.every(v => v === null || Math.abs(v) < 1e-12)) return d.values.map(() => 0);
  const u = $("units").value;
  if (u === "x100") return d.values.map(v => 100 * v);
  if (u === "pss" && d.steady_state) return d.values.map(v => 100 * v / Math.abs(d.steady_state));
  return d.values;
}
function niceTicks(lo, hi, n = 4) {
  if (lo === hi) { lo -= 1; hi += 1; }
  const step0 = (hi - lo) / n, mag = Math.pow(10, Math.floor(Math.log10(step0))), r = step0 / mag;
  const step = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * mag, t = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) t.push(Math.abs(v) < step * 1e-9 ? 0 : v);
  return { t, lo: Math.min(lo, t[0]), hi: Math.max(hi, t[t.length - 1]) };
}
const CHARTS = [];
function svgChart(lines, label) {      // lines: [{ y, color, dash, name }]; label: what the chart shows, for screen readers
  const W = 320, H = 190, L = 46, R = 10, T = 10, B = 28, n = Math.max(...lines.map(l => l.y.length)), every = lines.flatMap(l => l.y);
  let lo = Math.min(0, ...every), hi = Math.max(0, ...every); const pad = (hi - lo) * 0.08 || 0.1; lo -= lo < 0 ? pad : 0; hi += pad;
  const tk = niceTicks(lo, hi); lo = tk.lo; hi = tk.hi;
  const X = i => L + (W - L - R) * i / Math.max(n - 1, 1), Y = v => T + (H - T - B) * (hi - v) / (hi - lo);
  let g = "";
  tk.t.forEach(v => { g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="#eef1f7"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end" font-size="10" fill="#5b6880">${v && Math.max(...tk.t.map(Math.abs)) < 1e-3 ? (+v.toPrecision(2)).toExponential().replace("-", "−").replace("e-", "e−") : +v.toPrecision(3)}</text>`; });
  for (let q = 0; q < n; q += n > 60 ? 20 : n > 20 ? 10 : 5) g += `<text x="${X(q)}" y="${H - 10}" text-anchor="middle" font-size="10" fill="#5b6880">${q}</text>`;
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#9aa6bd" stroke-dasharray="3 3"/>`;
  const pts = y => y.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(" ");
  if (lines.length === 1) g += `<polygon points="${X(0)},${Y(0)} ${pts(lines[0].y)} ${X(n - 1)},${Y(0)}" fill="#0033a014"/>`;
  lines.slice().reverse().forEach(l => { g += `<polyline points="${pts(l.y)}" fill="none" stroke="${l.color}" stroke-width="2"${l.dash ? ' stroke-dasharray="5 3"' : ""}/>`; });
  CHARTS.push({ lines, n, W, L, R });
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" data-c="${CHARTS.length - 1}">${g}<line class="cross" y1="${T}" y2="${H - B}" stroke="#00205b" stroke-width="1" visibility="hidden"/></svg>`;
}
$("irfs").addEventListener("pointermove", e => {
  const svg = e.target.closest("svg[data-c]"); clearTip(svg); if (!svg) return;
  const c = CHARTS[+svg.dataset.c], b = svg.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * c.W;
  const i = Math.round((x - c.L) / (c.W - c.L - c.R) * (c.n - 1)); if (i < 0 || i >= c.n) return clearTip();
  const px = c.L + (c.W - c.L - c.R) * i / Math.max(c.n - 1, 1), cr = svg.querySelector(".cross"); cr.setAttribute("x1", px); cr.setAttribute("x2", px); cr.setAttribute("visibility", "visible");
  const box = svg.parentElement; let t = box.querySelector(".tip"); if (!t) { t = document.createElement("div"); t.className = "tip"; box.append(t); }
  t.innerHTML = `Quarter ${i}` + c.lines.map(l => l.y[i] === undefined ? "" : `<br>${c.lines.length > 1 ? esc(l.name) + ": " : ""}<b>${fmt(l.y[i])}</b>`).join("");
  const at = b.left - box.getBoundingClientRect().left + px / c.W * b.width;
  t.style.top = b.top - box.getBoundingClientRect().top + 2 + "px"; t.style.left = Math.max(4, at + 12 + t.offsetWidth > box.clientWidth ? at - t.offsetWidth - 12 : at + 12) + "px";
});
function clearTip(keep) { $("irfs").querySelectorAll("svg[data-c]").forEach(s => { if (s === keep) return; const t = s.parentElement.querySelector(".tip"); if (t) t.remove(); s.querySelector(".cross").setAttribute("visibility", "hidden"); }); }
$("irfs").addEventListener("pointerleave", () => clearTip());
function drawIrfs() {
  if (!last) return;
  if (!(last.irfs || []).length) { $("irfs").innerHTML = '<p class="hint">No impulse responses. Use stoch_simul with irf&gt;0.</p>'; return; }
  CHARTS.length = 0;
  if (SWEEP) return drawSweep();
  const by = {}, kept = d => { const o = PIN && PIN.irfs.find(x => x.variable === d.variable && x.shock === d.shock); return o ? scale(o) : null; };
  $("unpin").hidden = !PIN;
  if (PIN) {
    const hits = last.irfs.filter(d => kept(d)).length;
    $("pin-note").innerHTML = PIN.from === last ? `Kept: <b>${esc(PIN.name)}</b>. Change the model and run it again to compare.`
      : hits ? `<b style="color:#0033a0">Solid: this run.</b> <b style="color:#b5651d">Dashed: ${esc(PIN.name)}.</b> ${hits} of ${last.irfs.length} responses have the same variable and shock names.`
      : `No response of this run has the same variable and shock names as ${esc(PIN.name)}, so nothing can be compared.`;
  }
  last.irfs.forEach(d => (by[d.shock] = by[d.shock] || []).push(d));
  $("irfs").innerHTML = Object.entries(by).map(([s, ds]) =>
    `<p class="hint" style="margin:12px 0 0"><b>Shock: ${esc(LAB.title(s))}</b>${LAB.title(s) === s ? "" : ` ${esc(s)}`}</p><div class="charts">` +
    ds.map(d => `<div class="chart"><h4>${esc(LAB.title(d.variable))} <span class="hint">${LAB.title(d.variable) === d.variable ? "" : esc(d.variable) + " "}· impact ${fmt(scale(d)[0], 3)}</span></h4>${svgChart([{ y: scale(d), color: "#0033a0", name: (current && current.name) || "This run" }, ...(d.first_order && !(PIN && PIN.from !== last) ? [{ y: scale({ ...d, values: d.first_order }), color: "#5b6880", dash: true, name: "First order" }] : []), ...(PIN && PIN.from !== last && kept(d) ? [{ y: kept(d), color: "#d9822b", dash: true, name: PIN.name }] : [])], `Response of ${LAB.title(d.variable)} to a shock: ${LAB.title(s)}`)}</div>`).join("") + "</div>").join("");
}
$("units").onchange = drawIrfs;

// ---------- vary a parameter ----------
const LINES = ["#0033a0", "#d9822b", "#0f7a4f", "#a12a2a", "#6e4bb5", "#2a8fbd"];
// where the file gives the parameter its value: the first "name = ...;" before the model block, comments skipped
function assignment(text, name) {
  const bare = text.replace(/\/\*[\s\S]*?\*\/|(\/\/|%)[^\n]*/g, m => m.replace(/[^\n]/g, " ")), end = bare.search(/\bmodel\b\s*(\([^)]*\))?\s*;/);
  const m = new RegExp("(^|[;\\n])(\\s*" + name + "\\s*=)(?!=)([^;]*);").exec(end < 0 ? bare : bare.slice(0, end));
  return m && { from: m.index + m[1].length + m[2].length, to: m.index + m[0].length - 1 };
}
function drawSweepForm() {
  const mod = last.mod = $("mod").value, old = $("sw-par").value;
  const ps = (last.parameters || []).filter(p => p.value !== null && assignment(mod, p.name));
  $("sweep").hidden = !ps.length || !(last.irfs || []).length;
  $("sw-par").innerHTML = ps.map(p => `<option value="${esc(p.name)}">${esc(LAB.label(p.name, mod))} = ${+p.value.toPrecision(5)}</option>`).join("");
  $("sw-par").value = ps.some(p => p.name === old) ? old : (ps.find(p => /^phi_?pi$/.test(p.name)) || ps.find(p => /^rho/.test(p.name)) || ps[0] || {}).name || "";
  $("sw-out").innerHTML = ""; suggest();
}
function suggest() {
  const p = (last.parameters || []).find(x => x.name === $("sw-par").value); if (!p) return;
  const v = p.value, f = v === 0 ? [0, 0.25, 0.5] : v > 0.5 && v < 1 ? [v - (1 - v), v, v + (1 - v) / 2] : [v * 0.5, v, v * 1.5];
  $("sw-val").value = f.map(x => +x.toPrecision(4)).join(", ");
}
$("sw-par").onchange = suggest;
$("sw-val").onkeydown = e => { if (e.key === "Enter") $("sw-run").click(); };
$("sw-run").onclick = () => {
  const name = $("sw-par").value, vals = [...new Set($("sw-val").value.split(/[,;\s]+/).filter(Boolean).map(Number))];
  if (!vals.length || vals.some(v => !isFinite(v))) { $("sw-out").innerHTML = '<p class="hint">Enter numbers separated by commas, for example 1.1, 1.5, 2.</p>'; return; }
  const at = assignment(last.mod, name);
  busy("Solving the model for each value…", async () => {
    const runs = [];
    for (const v of vals.slice(0, 6)) { const j = await solve(last.mod.slice(0, at.from) + " " + v + last.mod.slice(at.to)); runs.push({ v, j }); }
    SWEEP = { name, runs }; drawIrfs();
  });
};
function drawSweep() {
  const why = j => !j.ok ? j.error : j.blanchard_kahn.n_unstable > j.blanchard_kahn.n_forward ? "no stable solution" : j.blanchard_kahn.n_unstable < j.blanchard_kahn.n_forward ? "many stable solutions (indeterminacy)" : "no unique stable solution";
  const all = SWEEP.runs.map((r, i) => ({ ...r, color: LINES[i], name: `${SWEEP.name} = ${r.v}` })), good = all.filter(r => r.j.ok && r.j.irfs.length);
  $("sw-out").innerHTML = `<div class="keys">${all.map(r => good.includes(r) ? `<span><i style="background:${r.color}"></i>${esc(r.name)}</span>` : `<span class="no">${esc(r.name)}: ${esc(why(r.j))}</span>`).join("")}</div><div class="bar"><button class="btn2" id="sw-off" type="button">Back to the single run</button></div>`;
  $("sw-off").onclick = () => { SWEEP = null; $("sw-out").innerHTML = ""; drawIrfs(); };
  if (!good.length) { $("irfs").innerHTML = '<p class="hint">None of these values has a unique stable solution, so there are no impulse responses.</p>'; return; }
  const by = {}; good[0].j.irfs.forEach(d => (by[d.shock] = by[d.shock] || []).push(d));
  $("irfs").innerHTML = Object.entries(by).map(([s, ds]) => `<p class="hint" style="margin:12px 0 0"><b>Shock: ${esc(LAB.title(s))}</b></p><div class="charts">` + ds.map((d, k) =>
    `<div class="chart"><h4>${esc(LAB.label(d.variable))}</h4>${svgChart(good.map(r => { const x = r.j.irfs.find(z => z.variable === d.variable && z.shock === s); return { y: scale(x), color: r.color, name: r.name }; }), `Response of ${LAB.title(d.variable)} to a shock: ${LAB.title(s)}, for each value of ${SWEEP.name}`)}</div>`).join("") + "</div>").join("");
}
$("pin").onclick = () => { if (!last || !(last.irfs || []).length) return; PIN = { name: (current && current.name) || "Earlier run", irfs: last.irfs, from: last }; drawIrfs(); };
$("unpin").onclick = () => { PIN = null; $("pin-note").textContent = "Comparison cleared."; drawIrfs(); };
$("dl-irf").onclick = () => {
  if (!last || !(last.irfs || []).length) return;
  const n = Math.max(...last.irfs.map(d => d.values.length));
  save(["quarter," + last.irfs.map(d => `${d.variable}_${d.shock}`).join(",")].concat(Array.from({ length: n }, (_, i) => [i, ...last.irfs.map(d => d.values[i] ?? "")].join(","))).join("\n") + "\n", slug(current && current.name) + "_irf.csv");
};

drawModels();
const want = () => (location.hash.match(/^#model=([\w-]+)/) || [])[1], known = id => !!id && id !== "open" && (OWN.some(m => m.id === id) || mine().some(m => m.id === id));
// all scripts of the page have run by now: open what the link asks for, or a first model
document.addEventListener("DOMContentLoaded", () => {
  const first = want();
  if (MAKER) { if (known(first) && first !== "designer") choose(first); else LAB.designer.show(true); return; }
  const shared = loadShared(), ready = () => ALL().some(m => m.id === first);
  if (!shared && !first) choose("rbc"); else if (!shared && known(first)) choose(first);
  fetch(HERE + "library.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : { models: [] }).then(d => {
    LIB = d.models.concat(d.methods || []).map(m => ({ ...m, file: HOME + m.file, guide: m.page ? HOME + m.page : "", units: "raw" })); drawModels();
  }).catch(() => { /* the RBC model and your own files still work */ }).finally(() => { if (first && !shared && !known(first)) choose(ready() ? first : "rbc").then(() => { if (ready()) $("s-edit").scrollIntoView(); }); });
});
addEventListener("hashchange", () => { const id = want(); if (known(id) || FORMS.includes(id) || ALL().some(m => m.id === id) && (!current || current.id !== id)) choose(id); });
wake();
})();
