/* OES workspace tools. Works on top of the page script in index.html through window.OES and the "oes:…" events:
   model finder, favorites and recent models, step bar, DSGE library, data summary, project files, comparison of runs,
   LaTeX / Word / PDF export and chart downloads. It never changes estimates: it only reads the results the engine returns. */
(() => {
"use strict";
const $ = id => document.getElementById(id), O = window.OES, esc = O.esc;
const SMALL = matchMedia("(max-width:700px)");
const read = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } };
const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage blocked: works for this visit only */ } };
let favs = read("oes-favorites", []), recent = read("oes-recent", []), LIB = null, wantDsge = false;
let toastTimer;
function toast(text) {
  let t = document.querySelector(".toast");
  if (!t) { t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); document.body.append(t); }
  t.textContent = text; t.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => t.hidden = true, 3600);
}

// ---------------------------------------------------------------- finder
const GOALS = [
  ["Measure the effect of a policy", ["did", "staggered", "eventstudy", "sdid", "scm", "rdd", "iv", "matching", "its", "lpdid"]],
  ["Test a long-run relationship", ["ardl", "ardl_boot", "nardl", "vecm", "cointegration", "pmg", "csardl", "pcoint", "qardl", "tar_coint"]],
  ["Trace the effect of a shock", ["svar", "lp", "lp_iv", "proxy_svar", "sign_bvar", "var", "bvar", "plp", "favar", "svar_hist"]],
  ["Forecast a series", ["arima", "forecast_eval", "bvar", "dfm_nowcast", "midas", "forecast_race", "forecast_comb", "bsts", "mfbvar"]],
  ["Find an optimal policy", ["opt_loss", "opt_lqr", "opt_control", "opt_newton", "opt_frontier", "opt_zlb", "policy_rule", "policy_tree"]],
  ["Compare policy scenarios", "scenario"],
  ["Build a DSGE model", "maker"],
  ["Work with a DSGE model", "dsge"],
  ["Solve a model with unequal households", "hank"],
  ["Write commands or a script", "cmd"]
];
// other names researchers type for a model
const ALSO = {did: "diff in diff difference in differences", staggered: "did diff in diff callaway", sdid: "did", did_stacked: "did", did_imputation: "did", eventstudy: "did event study", rdd: "rd discontinuity", scm: "scm abadie",
  iv: "2sls tsls instrument", iv_gmm: "iv instrument tsls", diff_gmm: "arellano bond dynamic panel", sys_gmm: "blundell bond dynamic panel", fe: "within lsdv", re: "gls", ols: "linear regression", varsel: "stepwise general to specific autometrics best subset forward backward", saturation: "iis sis impulse step autometrics break dummy outlier detection", figarch: "long memory fractional garch igarch persistence volatility", prophet: "facebook holidays changepoint trend decomposition fourier", x11: "x12 x13 arima seats census deseasonalize seasonally adjusted trading day easter henderson", vecm: "johansen cointegration",
  ardl: "pesaran cointegration", pmg: "pooled mean group", garch: "volatility arch", bvar: "bear minnesota", svar: "cholesky irf impulse response", lp: "jorda irf impulse response", ms_ar: "regime", ms_reg: "regime",
  logit_probit: "binary", rf: "ml", xgb: "gradient boosting ml", lasso: "ml regularization", stat_pca: "principal components", unitroot: "stationarity adf kpss", punitroot: "stationarity", policy_rule: "taylor rule",
  dml_plr: "double machine learning chernozhukov", dml_irm: "double machine learning", dml_iv: "double machine learning", nkpc: "phillips curve", pvar: "panel vector autoregression"};
const plain = t => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/&/g, " and ").replace(/[-–/,.()]/g, " ");
let INDEX = [];
function buildIndex() {
  INDEX = O.models.map(m => ({kind: "model", id: m.id, name: m.name, tag: m.group, text: plain(`${m.name} ${m.group} ${m.id.replace(/_/g, " ")} ${ALSO[m.id] || ""}`)}));
  INDEX.push({kind: "link", id: "scenario/index.html", url: "scenario/index.html", name: "Equation systems and scenarios", tag: "Macro models", text: plain("equation systems scenarios simulation simulate macroeconometric model structural identities simultaneous equations eviews model object baseline policy scenario what if forecast two stage least squares 2sls klein multiplier")});
  INDEX.push({kind: "link", id: "hank/index.html", url: "hank/index.html", name: "HANK Lab: models with unequal households", tag: "Macro models", text: plain("hank heterogeneous agent new keynesian tank rank propensity to consume mpc income risk wealth distribution bewley aiyagari huggett sequence space jacobian multiplier")});
  INDEX.push({kind: "link", id: "hank/index.html#est", url: "hank/index.html#est", name: "Estimate a HANK model with your data", tag: "Macro models", text: plain("estimate estimation bayesian hank rank tank heterogeneous agent likelihood sequence space posterior shocks historical decomposition forecast")});
  if (!LIB) return;
  const add = (name, tag, url, more) => INDEX.push({kind: "link", id: url, url, name, tag, text: plain(`${name} ${tag} dsge dynare ${more || ""}`)});
  add("DSGE Model Maker: build a model from features", "DSGE", "model-maker.html", "designer builder maker create design your own new model sticky prices banks trade tariffs countries tank energy carbon tax money"); add("Write your own DSGE equations in a form", "Model Maker", "model-maker.html#model=builder", "equation form builder variables parameters"); add("DSGE Lab: run ready models and your own Dynare files", "DSGE", "dsge/index.html", "mod open upload");
  add("Write the problems of your agents: OES takes the first-order conditions", "Model Maker", "model-maker.html#model=agents", "own dsge model household firm objective utility budget constraint lagrangian multiplier derivative foc first order conditions write dynare file"); add("Derivation of a DSGE model in Word, PDF or LaTeX", "Model Maker", "model-maker.html", "derive derivation lagrangian first order conditions optimization problem equations report paper appendix download"); add("Equations and linearized form of a .mod file", "DSGE Lab", "dsge/index.html", "typeset equations word latex linearize linearise log-linear report");
  LIB.models.forEach(m => add(m.name, "DSGE Lab", "dsge/index.html#model=" + m.id, `${m.topic} ${m.blurb}`));
  LIB.guide.forEach(g => add(g.name, "DSGE Guide", "../" + g.url));
  LIB.lectures.forEach(l => add(l.name, "DSGE lecture " + l.n, "../" + l.url, l.part));
  LIB.other.forEach(l => add(l.name, l.part, "../" + l.url));
  add("From Decision to Dynamics (book)", "DSGE book", "../dsge-book/index.html");
}
function search(q) {
  const words = plain(q).split(/\s+/).filter(Boolean), whole = words.join(" ");
  if (!words.length) return [];
  return INDEX.map(x => {
    let s = 0; const name = plain(x.name);
    for (const w of words) {
      const at = x.text.indexOf(w); if (at < 0) return null;
      s += new RegExp("(^|\\s)" + w.replace(/[^\p{L}\p{N}]/gu, "\\$&") + "(\\s|$)", "u").test(x.text) ? 4 : new RegExp("(^|\\s)" + w.replace(/[^\p{L}\p{N}]/gu, "\\$&"), "u").test(x.text) ? 2 : 0;
      if (name.includes(w)) s += 2;
    }
    if (x.id === whole.replace(/ /g, "_")) s += 8;
    if (name.startsWith(whole)) s += 4;
    if (x.kind === "model") s += 1;
    return {x, s: s - name.length / 200};
  }).filter(Boolean).sort((a, b) => b.s - a.s).map(r => r.x);
}
const dlg = document.createElement("dialog");
dlg.className = "finddlg"; dlg.setAttribute("aria-label", "Find a model");
dlg.innerHTML = `<header><input type="text" role="combobox" aria-expanded="true" aria-controls="find-list" aria-label="Search models" placeholder="Model, method or question" autocomplete="off" spellcheck="false" enterkeyhint="go"><button class="x" type="button">Close</button></header><div class="list" id="find-list" role="listbox"></div>`;
document.body.append(dlg);
const box = dlg.querySelector("input"), list = dlg.querySelector(".list");
let hits = [], at = 0;
function draw(preset, title) {
  const q = box.value.trim(), find = id => INDEX.find(x => x.id === id);
  let sets;
  if (q) { const r = search(q); sets = [[r.length ? `${r.length} result${r.length > 1 ? "s" : ""}` : "", r.slice(0, 60)]]; }
  else if (preset) sets = [[title, preset.map(find).filter(Boolean)]];
  else sets = [["Favorites", favs.map(find).filter(Boolean)], ["Recent", recent.map(find).filter(Boolean)],
    ["Common starting points", ["ols", "fe", "ardl", "var", "lp", "did", "iv", "garch", "logit_probit", "bvar"].map(find).filter(Boolean)]];
  hits = sets.flatMap(s => s[1]); at = 0;
  const words = q ? q.split(/\s+/).filter(w => w.length > 1) : [];
  const mark = n => { let h = esc(n); if (words.length) h = h.replace(new RegExp("(" + words.map(w => esc(w).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")", "gi"), "<mark>$1</mark>"); return h; };
  let i = 0;
  list.innerHTML = sets.filter(s => s[1].length).map(([t, xs]) => (t ? `<h4>${esc(t)}</h4>` : "") + xs.map(x => `<button type="button" class="hit" role="option" id="hit-${i}" data-i="${i}" aria-selected="${i++ === 0}"><span>${mark(x.name)}</span><small>${esc(x.tag)}</small></button>`).join("")).join("")
    || `<p class="none">No model matches “${esc(q)}”. Try a shorter word, such as “panel”, “threshold” or “forecast”.</p>`;
  list.scrollTop = 0; box.setAttribute("aria-activedescendant", hits.length ? "hit-0" : "");
}
function move(d) {
  if (!hits.length) return;
  at = (at + d + hits.length) % hits.length;
  list.querySelectorAll(".hit").forEach((b, i) => b.setAttribute("aria-selected", i === at));
  $("hit-" + at).scrollIntoView({block: "nearest"}); box.setAttribute("aria-activedescendant", "hit-" + at);
}
function go(x) {
  if (!x) return;
  dlg.close();
  if (x.kind === "link") { location.href = x.url; return; }
  wantDsge = false; O.choose(x.id, true);
}
function openFinder(preset, title) { box.value = ""; draw(preset, title); if (!dlg.open) dlg.showModal(); box.focus(); }
box.oninput = () => draw();
box.onkeydown = e => {
  if (e.key === "ArrowDown") { e.preventDefault(); move(1); } else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
  else if (e.key === "Enter") { e.preventDefault(); go(hits[at]); }
};
list.onclick = e => { const b = e.target.closest(".hit"); if (b) go(hits[+b.dataset.i]); };
dlg.onclick = e => { if (e.target === dlg) dlg.close(); };
dlg.querySelector(".x").onclick = () => dlg.close();
const findButton = label => `<button type="button" class="findbtn" data-find><svg width="17" height="17" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="7.5" cy="7.5" r="5.5"/><path d="m12 12 4.5 4.5"/></svg>${label}<kbd>/</kbd></button>`;
$("finder").innerHTML = `<h2>What do you want to do?</h2>${findButton("Search every model")}<div class="goals">${GOALS.map((g, i) => `<button type="button" data-goal="${i}">${esc(g[0])}<span aria-hidden="true">›</span></button>`).join("")}</div>`;
$("find-row").innerHTML = findButton("Search all models");
document.addEventListener("click", e => {
  if (e.target.closest("[data-find]")) openFinder();
  const g = e.target.closest("[data-goal]");
  if (g) { const [t, ids] = GOALS[+g.dataset.goal]; if (ids === "maker") location.href = "model-maker.html"; else if (ids === "scenario" || ids === "hank") location.href = ids + "/index.html"; else if (ids === "cmd") $("s-cmd").scrollIntoView({behavior: "smooth"}); else if (ids === "dsge") { showDsge(); $("s-model").scrollIntoView({behavior: "smooth"}); } else openFinder(ids, t); }
});
document.addEventListener("keydown", e => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
  if (((e.key === "k" || e.key === "K") && (e.ctrlKey || e.metaKey)) || (e.key === "/" && !typing && !e.ctrlKey && !e.metaKey)) { e.preventDefault(); if (!dlg.open) openFinder(); }
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && !dlg.open && !$("run").disabled && $("s-spec").contains(e.target)) { e.preventDefault(); $("run").click(); }
});

// ---------------------------------------------------------------- step bar
const STEPS = [["s-model", "Model"], ["s-data", "Data"], ["s-ops", "Variables"], ["s-spec", "Specification"], ["s-results", "Results"], ["s-runs", "Compare"], ["s-cmd", "Commands"]];
const bar = document.createElement("div");
bar.className = "stepbar";
bar.innerHTML = `<div class="wrap"><nav aria-label="Steps">${STEPS.map(s => `<a href="#${s[0]}" data-s="${s[0]}">${s[1]}</a>`).join("")}</nav><span class="now" id="now"></span><span class="acts"><button type="button" id="proj-save" disabled aria-label="Save project">Save<span> project</span></button><button type="button" id="proj-open" aria-label="Open a saved project">Open</button><input type="file" id="proj-file" accept=".json,application/json" hidden></span></div>`;
document.querySelector("section.hero").after(bar);
bar.querySelector("nav").onclick = e => { const a = e.target.closest("a"); if (!a) return; e.preventDefault(); $(a.dataset.s).scrollIntoView({behavior: "smooth"}); };   // keeps #model in the address
function steps() {
  const m = O.model, d = O.data, done = {"s-model": m, "s-data": d || (m && m.nodata), "s-spec": !$("s-results").hidden && O.result, "s-results": false};
  bar.querySelectorAll("nav a").forEach(a => {
    const el = $(a.dataset.s), off = el.hidden;
    a.classList.toggle("done", !!done[a.dataset.s]);
    if (a.dataset.s === "s-results") a.setAttribute("aria-disabled", off); else a.hidden = off, a.style.display = off ? "none" : "";
  });
  $("now").textContent = m ? m.name + (d && !m.nodata ? " with " + d.name : "") : "No model chosen yet";
  $("proj-save").disabled = !m;
}
let ticking = false;
addEventListener("scroll", () => { if (ticking) return; ticking = true; requestAnimationFrame(() => {
  ticking = false; let here = null;
  STEPS.forEach(([id]) => { const el = $(id); if (!el.hidden && el.getBoundingClientRect().top < 220) here = id; });
  bar.querySelectorAll("nav a").forEach(a => { const on = a.dataset.s === here; if (on !== a.classList.contains("here")) { a.classList.toggle("here", on); if (on) { const n = a.parentElement; n.scrollTo({left: a.offsetLeft - n.offsetLeft - 40, behavior: "smooth"}); } } });
}); }, {passive: true});
new MutationObserver(steps).observe($("s-results"), {attributes: true, attributeFilter: ["hidden"]});

// ---------------------------------------------------------------- project files
$("proj-save").onclick = () => {
  const st = O.state();
  O.download(`oes_${st.model}_project.json`, JSON.stringify({format: "oes-project", version: 1, saved: new Date().toISOString(), ...st}), "application/json");
  toast(st.data ? "Project saved with its model, settings and data." : "Project saved. No data was loaded.");
};
$("proj-open").onclick = () => { $("proj-file").value = ""; $("proj-file").click(); };
$("proj-file").onchange = async e => {
  const f = e.target.files[0]; if (!f) return;
  try {
    const st = JSON.parse(await f.text());
    if (st.format !== "oes-project" || !O.models.some(m => m.id === st.model)) throw new Error();
    wantDsge = false; O.open(st); toast("Project opened. Press Estimate to run it."); $("s-spec").scrollIntoView({behavior: "smooth"});
  } catch (err) { toast("This is not an OES project file. Choose a file made with Save project."); }
};

// ---------------------------------------------------------------- models step: DSGE tab, favorites, long lists on phones
let topic = null;
function showDsge() { wantDsge = true; groups(); }
function groups() {
  const divs = $("divs"); if (!divs.children.length) return;
  let b = divs.querySelector("[data-d=dsge]");
  if (!b) {
    b = document.createElement("button"); b.type = "button"; b.dataset.d = "dsge"; divs.append(b);
    b.onclick = showDsge;
    divs.querySelectorAll("button:not([data-d=dsge])").forEach(x => x.addEventListener("click", () => { wantDsge = false; }, true));
  }
  b.innerHTML = `DSGE <span class="hint">${LIB ? LIB.models.length + 1 + " + your own" : ""}</span>`;
  b.setAttribute("aria-pressed", wantDsge); divs.classList.toggle("is-dsge", wantDsge);
  if (wantDsge) divs.querySelectorAll("button:not([data-d=dsge])").forEach(x => x.setAttribute("aria-pressed", "false"));
  $("groups").hidden = $("models").hidden = wantDsge; $("groups").style.display = $("models").style.display = wantDsge ? "none" : "";
  $("dsge-panel").hidden = !wantDsge;
  $("chosen").hidden = wantDsge || !O.model;
  if (wantDsge) { document.querySelector(".moremodels")?.remove(); drawDsge(); } else shorten();
}
function shorten() {      // phones: the first 10 models of a long group, the rest on request
  const box = $("models"), all = [...box.children].filter(x => x.dataset.id), old = document.querySelector(".moremodels"); if (old) old.remove();
  if (!SMALL.matches || all.length <= 12) return;
  const extra = all.slice(10).filter(x => x.getAttribute("aria-pressed") !== "true");
  extra.forEach(x => x.style.display = "none");
  const b = document.createElement("button"); b.type = "button"; b.className = "btn2 moremodels"; b.textContent = `Show all ${all.length} models`;
  b.onclick = () => { extra.forEach(x => x.style.display = ""); b.remove(); }; box.after(b);
}
function drawDsge() {
  const p = $("dsge-panel");
  if (!LIB) { p.innerHTML = `<p class="hint">The DSGE library could not be loaded. <a href="dsge/index.html" style="text-decoration:underline">Open the DSGE Lab</a> instead.</p>`; return; }
  const cards = xs => `<div class="models">${xs.map(x => `<a href="${esc(x.url)}">${esc(x.name)}<small>${esc(x.sub)}</small></a>`).join("")}</div>`;
  const group = (xs, key) => [...new Set(xs.map(x => x[key]))].map(k => `<h3>${esc(k)}</h3>` + cards(xs.filter(x => x[key] === k))).join("");
  const rbc = {topic: "Growth and business cycles", name: "Real business cycle (RBC)", sub: "Households, firms, capital and a productivity shock. DSGE Guide. Textbook calibration.", url: "dsge/index.html#model=rbc"};
  const views = {
    run: ["Models to run", LIB.models.length + 1, () => `<p class="sub">Each model opens in the DSGE Lab, ready to run in your browser. Every one gives the same results as Dynare 6. The label says whether a model is a textbook calibration, an experiment with one special shock, or estimated on US data.</p>` + group([rbc, ...LIB.models.map(m => ({topic: m.topic, name: m.name, sub: `${m.blurb} ${m.ref}.${m.kind ? ` ${{textbook: "Textbook calibration", experiment: "Experiment", estimated: "Estimated on US data"}[m.kind]}.` : ""}`, url: "dsge/index.html#model=" + m.id}))], "topic")],
    guide: ["Research guide", LIB.guide.length, () => `<p class="sub">Worked models from raw data to a finished paper.</p>` + cards(LIB.guide.map(g => ({name: g.name, sub: "DSGE Guide", url: "../" + g.url})))],
    lec: ["Lectures", LIB.lectures.length + LIB.other.length, () => group(LIB.lectures.map(l => ({part: l.part.replace(" · ", ": "), name: l.name, sub: "Lecture " + l.n, url: "../" + l.url})), "part") + `<h3>In other courses</h3>` + cards(LIB.other.map(l => ({name: l.name, sub: l.part, url: "../" + l.url})))]
  };
  const v = views[topic] ? topic : "run";
  p.innerHTML = `<div class="chosen" style="margin-bottom:14px"><span><b>Build your own model</b> with a form that gives more than 150 trillion designs, from the problems of your agents, or in Dynare code.</span><a href="model-maker.html">Open the Model Maker</a></div><div class="tabs" role="group" aria-label="DSGE resources">${Object.entries(views).map(([k, x]) => `<button type="button" data-v="${k}" aria-pressed="${k === v}">${x[0]} <span class="hint">${x[1]}</span></button>`).join("")}</div>` + views[v][2]() +
    `<div class="chosen"><span>The DSGE Lab opens every model and your own Dynare files. The book teaches the whole course.</span><a href="dsge/index.html">Open the DSGE Lab</a><a href="../dsge-book/index.html">Read the book</a></div>`;
  p.querySelectorAll("[data-v]").forEach(b => b.onclick = () => { topic = b.dataset.v; drawDsge(); });
}
function model() {
  const m = O.model; if (!m) return;
  recent = [m.id, ...recent.filter(x => x !== m.id)].slice(0, 6);
  const b = document.createElement("button"); b.type = "button"; b.className = "btn2";
  const label = () => { const on = favs.includes(m.id); b.textContent = on ? "Remove from favorites" : "Add to favorites"; b.setAttribute("aria-pressed", on); };
  b.onclick = () => { favs = favs.includes(m.id) ? favs.filter(x => x !== m.id) : [m.id, ...favs]; write("oes-favorites", favs); label(); };
  label(); $("chosen").append(b);
  if (!wantDsge) $("chosen").hidden = false;
  steps();
}

// ---------------------------------------------------------------- data summary
function data() {
  steps();
  if (pendingSpec && O.model && O.model.id === pendingSpec.id) { const p = pendingSpec; pendingSpec = null; setTimeout(() => O.open({model: p.id, spec: p.spec, ops: p.ops, data: {name: O.data.name, text: O.data.text}}), 0); }
  const el = $("data-summary"), d = O.data; if (!d) return;
  el.innerHTML = `<details class="sumtable"><summary>Summary statistics for all ${d.cols.length} columns</summary><div></div></details>`;
  el.firstChild.ontoggle = ev => {
    const out = ev.target.lastElementChild; if (out.innerHTML) return;
    const p = O.parse(d.text), n = v => O.esc(O.num(+v.toPrecision(5)));
    out.innerHTML = `<div class="table-wrap"><table><thead><tr><th>Variable</th><th>Obs.</th><th>Missing</th><th>Mean</th><th>Std. dev.</th><th>Min</th><th>Median</th><th>Max</th></tr></thead><tbody>${p.cols.map((c, j) => {
      const raw = p.body.map(r => (r[j] || "").trim()).filter(v => v !== ""), miss = p.body.length - raw.length, x = raw.map(Number);
      const head = `<tr><td>${esc(c)}</td><td>${raw.length}</td><td>${miss}</td>`;
      if (!x.length || x.some(v => !isFinite(v))) return head + `<td colspan="5">text or date, ${new Set(raw).size} different values</td></tr>`;
      const mean = x.reduce((a, b) => a + b, 0) / x.length, sd = x.length > 1 ? Math.sqrt(x.reduce((a, b) => a + (b - mean) ** 2, 0) / (x.length - 1)) : NaN;
      x.sort((a, b) => a - b); const k = x.length >> 1, med = x.length % 2 ? x[k] : (x[k - 1] + x[k]) / 2;
      return head + `<td>${n(mean)}</td><td>${isNaN(sd) ? "" : n(sd)}</td><td>${n(x[0])}</td><td>${n(med)}</td><td>${n(x[x.length - 1])}</td></tr>`;
    }).join("")}</tbody></table></div>`;
  };
}

// ---------------------------------------------------------------- runs of this session and the comparison table
let RUNS = [], nrun = 0, reopening = false;
function coefficients(out) {   // the main coefficient table(s): the first one, or every equation of a system
  const isCoef = t => /^(Variable|Parameter|Coefficient)$/.test(t.columns[0]) && !/^Step 1|OLS for comparison/.test(t.title) && !t.columns.includes("Obs.") && t.columns.some(c => /^(Coef\.|Mean|Estimate)$/.test(c)) && t.columns.some(c => /^(Std\. err\.|Std\. dev\.)$/.test(c));
  const all = out.tables.filter(isCoef); if (!all.length) return null;
  const eq = all.filter(t => /^Equation: /.test(t.title)), use = eq.length > 1 ? eq : [all[0]];
  const rows = [];
  use.forEach(t => {
    const c = t.columns.findIndex(x => /^(Coef\.|Mean|Estimate)$/.test(x)), s = t.columns.findIndex(x => /^(Std\. err\.|Std\. dev\.)$/.test(x)), p = t.columns.indexOf("p-value");
    t.rows.forEach(r => { if (typeof r[c] === "number") rows.push({name: (eq.length > 1 ? t.title.slice(10) + ": " : "") + r[0], b: r[c], se: r[s], p: p < 0 ? null : r[p]}); });
  });
  return {rows, title: use.length > 1 ? "All equations" : use[0].title, posterior: use[0].columns.includes("Mean")};
}
const three = v => typeof v !== "number" ? "" : v === 0 ? "0.000" : Math.abs(v) < 0.001 || Math.abs(v) >= 1e6 ? v.toExponential(2) : v.toFixed(3);
const stars = p => typeof p !== "number" ? "" : p < 0.01 ? "***" : p < 0.05 ? "**" : p < 0.1 ? "*" : "";
const depvar = r => (((r.out.header || []).find(h => h.label === "Dependent variable") || {}).value) || r.spec.y || r.spec.outcome || "";
const pick = (r, re) => { const s = r.out.summary.find(x => re.test(x.label)); return s ? O.num(s.value) : ""; };
function comparison() {
  const use = RUNS.filter(r => r.on && r.coef); if (use.length < 2) return null;
  const names = [...new Set(use.flatMap(r => r.coef.rows.map(x => x.name)))], const0 = names.filter(n => /^(const|constant|intercept)$/i.test(n));
  const rows = names.filter(n => !const0.includes(n)).concat(const0).map(n => [n, ...use.map(r => { const c = r.coef.rows.find(x => x.name === n); return c ? {b: three(c.b) + stars(c.p), se: typeof c.se === "number" ? `(${three(c.se)})` : ""} : null; })]);
  const foot = [["Observations", ...use.map(r => r.run.out.nobs.toLocaleString("en-US"))], ["R-squared", ...use.map(r => pick(r.run, /^(R-squared|Within R-squared|R-squared \(within\)|Pseudo R-squared.*)$/i))], ["Data", ...use.map(r => r.run.data)], ["Estimates from", ...use.map(r => r.coef.title)]].filter(f => f.slice(1).some(Boolean));
  const post = use.some(r => r.coef.posterior);
  return {heads: use.map(r => ({n: `(${r.n})`, y: depvar(r.run), m: r.run.model.name})), rows, foot, note: `Standard errors in parentheses. * p < 0.10, ** p < 0.05, *** p < 0.01.${post ? " Bayesian columns show posterior means with posterior standard deviations and no stars." : ""}`};
}
function drawRuns() {
  const box = $("s-runs"); box.hidden = !RUNS.length; if (!RUNS.length) { steps(); return; }
  const c = comparison(), able = RUNS.filter(r => r.coef).length;
  box.innerHTML = `<span class="stepno">This session</span><h2>Compare your runs</h2><p class="sub">Every estimation in this visit is kept here until you close the page. Tick two or more to put their coefficients side by side.</p>
<div class="runs">${RUNS.map(r => `<div class="run"><label><input type="checkbox" data-on="${r.n}" ${r.on && r.coef ? "checked" : ""} ${r.coef ? "" : "disabled"}><span><b>(${r.n}) ${esc(r.run.model.name)}</b><small>${esc([depvar(r.run), r.run.data, r.run.out.nobs.toLocaleString("en-US") + " observations"].filter(Boolean).join(", "))}${r.coef ? "" : ". No coefficient table to compare"}</small></span></label><button type="button" data-show="${r.n}">Open</button><button type="button" data-del="${r.n}" aria-label="Remove run ${r.n}">Remove</button></div>`).join("")}</div>` +
    (c ? `<div class="table-wrap" style="max-height:none"><table class="cmp"><thead><tr><th></th>${c.heads.map(h => `<th>${esc(h.n)} ${esc(h.y)}<br><span style="font-weight:500">${esc(h.m)}</span></th>`).join("")}</tr></thead><tbody>${c.rows.map(r => `<tr><td>${esc(r[0])}</td>${r.slice(1).map(x => `<td>${x ? `${esc(x.b)}<span>${esc(x.se)}</span>` : ""}</td>`).join("")}</tr>`).join("")}${c.foot.map((f, i) => `<tr${i ? "" : ' class="rule"'}>${f.map(x => `<td>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div><p class="tnote">${esc(c.note)}</p>
<div class="row"><button class="btn2" type="button" id="cmp-tex">Copy LaTeX table</button><button class="btn2" type="button" id="cmp-doc">Download for Word (.doc)</button><button class="btn2" type="button" id="cmp-csv">Download table (CSV)</button></div>`
      : `<p class="hint">${able < 2 ? "Run another model, or the same model with a different specification, to compare." : "Tick at least two runs."}</p>`);
  box.querySelectorAll("[data-on]").forEach(i => i.onchange = () => { RUNS.find(r => r.n === +i.dataset.on).on = i.checked; drawRuns(); });
  box.querySelectorAll("[data-del]").forEach(b => b.onclick = () => { RUNS = RUNS.filter(r => r.n !== +b.dataset.del); drawRuns(); });
  box.querySelectorAll("[data-show]").forEach(b => b.onclick = () => { reopening = true; O.show(RUNS.find(r => r.n === +b.dataset.show).run); reopening = false; });
  if (c) {
    $("cmp-tex").onclick = () => copy(texComparison(c), "LaTeX table copied.");
    $("cmp-doc").onclick = () => O.download("oes_comparison.doc", word("Comparison of estimates", box.querySelector(".cmp").outerHTML + `<p>${esc(c.note)}</p>`), "application/msword");
    $("cmp-csv").onclick = () => O.download("oes_comparison.csv", "\ufeff" + [["", ...c.heads.map(h => `${h.n} ${h.y} ${h.m}`)], ...c.rows.flatMap(r => [[r[0], ...r.slice(1).map(x => x ? x.b : "")], ["", ...r.slice(1).map(x => x ? x.se.replace("(", "[").replace(")", "]") : "")]]), ...c.foot].map(r => r.map(v => /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v).join(",")).join("\n"), "text/csv");
  }
  steps();
}
function result() {
  if (!O.result.cols && O.data) O.result.cols = O.data.cols;      // the report needs the variable names of this run later
  if (!reopening) { RUNS.push({n: ++nrun, run: O.result, coef: coefficients(O.result.out), on: true}); RUNS.forEach(r => { if (r.run.data !== O.result.data || depvar(r.run) !== depvar(O.result)) r.on = false; }); if (RUNS.length > 12) RUNS.shift(); }
  if (O.model) write("oes-recent", recent);
  drawRuns(); chartButtons();
  setTimeout(() => $("s-results").scrollIntoView({behavior: "smooth"}), 90);     // the status line above has closed by now, so the title lands below the step bar
}

// ---------------------------------------------------------------- exports
async function copy(text, done) {
  try { await navigator.clipboard.writeText(text); toast(done); }
  catch (e) { O.download("oes_table.tex", text, "text/plain"); toast("Copying is blocked in this browser, so the table was downloaded."); }
}
const tex = v => String(v).replace(/[\\&%$#_{}~^<>]/g, c => ({"\\": "\\textbackslash{}", "~": "\\textasciitilde{}", "^": "\\textasciicircum{}", "<": "$<$", ">": "$>$"}[c] || "\\" + c)).replace(/→/g, "$\\rightarrow$").replace(/[−–]/g, "--").replace(/λ/g, "$\\lambda$");
const texNum = v => tex(v).replace(/(\*+)$/, "$^{$1}$").replace(/^(\(?)-(?=\d)/, "$1$-$");
function texTable(caption, cols, head, body, note) {
  return `% needs \\usepackage{booktabs}\n\\begin{table}[htbp]\n\\centering\n\\caption{${tex(caption)}}\n\\begin{tabular}{l${"c".repeat(cols - 1)}}\n\\toprule\n${head}\n\\midrule\n${body}\n\\bottomrule\n\\end{tabular}${note ? `\n\n\\smallskip\n{\\footnotesize ${tex(note)}}` : ""}\n\\end{table}\n`;
}
function texComparison(c) {
  const row = r => r.join(" & ") + " \\\\";
  return texTable("Comparison of estimates", c.heads.length + 1, row(["", ...c.heads.map(h => tex(h.n))]) + "\n" + row(["", ...c.heads.map(h => tex(h.y))]),
    c.rows.map(r => row([tex(r[0]), ...r.slice(1).map(x => x ? texNum(x.b) : "")]) + "\n" + row(["", ...r.slice(1).map(x => x ? texNum(x.se) : "")])).join("\n") + "\n\\midrule\n" +
    c.foot.filter(f => /^(Obs|R-)/.test(f[0])).map(f => row(f.map(tex))).join("\n"), c.heads.map(h => `${h.n} ${h.m}`).join("; ") + ". " + c.note);
}
const tablesOf = out => (out.estimation_output || []).concat(out.tables);
const texResults = r => `% ${r.out.title}. Open Econometric Systems, engine ${r.out.engine}\n\n` + tablesOf(r.out).map(t => texTable(t.title, t.columns.length, t.columns.map(tex).join(" & ") + " \\\\", t.rows.map(x => x.map(v => typeof v === "number" ? texNum(O.num(v)) : tex(v == null ? "" : v)).join(" & ") + " \\\\").join("\n"), t.note)).join("\n");
const word = (title, body) => `\ufeff<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word"><head><meta charset="utf-8"><title>${esc(title)}</title><style>body{font:11pt "Times New Roman",serif}h1{font-size:15pt}h2{font-size:12pt;margin:14pt 0 4pt}table{border-collapse:collapse;font-size:10pt}th{text-align:left}th,td{padding:2pt 6pt;border:.5pt solid #000}.n{white-space:nowrap}p{font-size:10pt}</style></head><body><h1>${esc(title)}</h1>${body.replace(/<table(?=[ >])/g, '<table border="1" cellspacing="0" cellpadding="4"')}</body></html>`;
$("export-row").innerHTML = `<button class="btn" type="button" id="x-report">Build paper report</button><button class="btn2" type="button" id="x-tex">Download LaTeX tables</button><button class="btn2" type="button" id="x-doc">Download for Word (.doc)</button><button class="btn2" type="button" id="x-pdf">Print or save as PDF</button>`;
$("x-tex").onclick = () => { const r = O.result; if (r) O.download(`oes_${r.model.id}.tex`, texResults(r), "text/plain"); };
$("x-doc").onclick = () => {
  const r = O.result; if (!r) return;
  O.download(`oes_${r.model.id}.doc`, word(r.out.title, `<p>${esc($("res-sub").textContent)}</p>` + tablesOf(r.out).map(t => `<h2>${esc(t.title)}</h2><table><tr>${t.columns.map(c => `<th>${esc(c)}</th>`).join("")}</tr>${t.rows.map(x => `<tr>${x.map(v => `<td${typeof v === "number" ? ' class="n"' : ""}>${esc(typeof v === "number" ? O.num(v).replace(/^-/, "\u2212") : O.num(v))}</td>`).join("")}</tr>`).join("")}</table>${t.note ? `<p>${esc(t.note)}</p>` : ""}`).join("") + r.out.notes.map(n => `<p>${esc(n)}</p>`).join("")), "application/msword");
};
$("x-pdf").onclick = () => { document.body.classList.add("print-results"); window.print(); };
addEventListener("afterprint", () => document.body.classList.remove("print-results"));
function chartButtons(root = $("charts"), stem = `oes_${O.result.model.id}`) {
  root.querySelectorAll(".chart").forEach((c, i) => {
    const svg = c.querySelector("svg"); if (!svg || c.querySelector(".get")) return;
    const name = `${stem}_chart${i + 1}`, div = document.createElement("div"); div.className = "get";
    div.innerHTML = `<button type="button">PNG</button><button type="button" data-big>Enlarge</button><button type="button">SVG</button>`; c.append(div);
    const title = (c.querySelector("h4") || {}).textContent || "chart";
    div.firstChild.setAttribute("aria-label", `Download ${title} as PNG`); div.lastChild.setAttribute("aria-label", `Download ${title} as SVG`);
    const source = () => { const s = svg.cloneNode(true), v = svg.viewBox.baseVal; s.setAttribute("xmlns", "http://www.w3.org/2000/svg"); s.setAttribute("width", v.width); s.setAttribute("height", v.height); s.setAttribute("font-family", "DM Sans, Arial, sans-serif"); s.removeAttribute("style"); return new XMLSerializer().serializeToString(s); };
    div.lastChild.onclick = () => O.download(name + ".svg", source(), "image/svg+xml");
    div.firstChild.onclick = () => {
      const v = svg.viewBox.baseVal, img = new Image(), cv = document.createElement("canvas"); cv.width = v.width * 4; cv.height = v.height * 4;
      img.onload = () => { const g = cv.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, cv.width, cv.height); g.drawImage(img, 0, 0, cv.width, cv.height); cv.toBlob(b => O.download(name + ".png", b, "image/png")); };
      img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(source());
    };
  });
}

O.chartTools = chartButtons;

// ---------------------------------------------------------------- paper report (report.js, loaded on first use)
const repDlg = document.createElement("dialog"); repDlg.className = "repdlg"; repDlg.setAttribute("aria-label", "Paper report"); document.body.append(repDlg);
let REP = null, repRun = null; const repKeep = read("oes-report-names", {});      // variable names are remembered in this browser
const loadReport = () => window.OESReport ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement("script"); s.src = "report.js?v=20261225j"; s.onload = ok; s.onerror = no; document.head.append(s); });
const pngOf = svg => new Promise((ok, no) => {
  const v = svg.viewBox.baseVal, s = svg.cloneNode(true), img = new Image(), c = document.createElement("canvas"), k = 6; c.width = v.width * k; c.height = v.height * k;
  s.setAttribute("xmlns", "http://www.w3.org/2000/svg"); s.setAttribute("width", v.width); s.setAttribute("height", v.height); s.setAttribute("font-family", REP.o.grey ? "'Times New Roman', Times, 'Liberation Serif', serif" : "Arial, sans-serif");
  img.onload = () => { const g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height); c.toBlob(async b => ok({png: new Uint8Array(await b.arrayBuffer()), w: v.width, h: v.height}), "image/png"); };
  img.onerror = no; img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(new XMLSerializer().serializeToString(s));
});
function repVariables(run) {       // columns that this result mentions, in the order of the settings
  const text = JSON.stringify([run.spec, run.out.header, run.out.tables.map(t => [t.columns, t.rows.map(r => r[0])])]), cols = new Set([...(run.cols || []), ...Object.values(run.spec).flat().filter(v => typeof v === "string" && /^[\p{L}_][\p{L}\p{N}_.]*$/u.test(v) && (run.cols || []).some(c => v.includes(c)))]);
  return [...cols].filter(c => c && new RegExp("(?<![\\p{L}\\p{N}_])" + c.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?![\\p{L}\\p{N}_])", "u").test(text)).slice(0, 40);
}
// journal figures: black and grey, series told apart by line type, no background grid, thin axes
const INKS = ["#000000", "#6b6b6b", "#000000", "#9a9a9a", "#444444", "#7f7f7f"], DASH = ["", "7 3", "1.5 3", "", "8 3 1.5 3", "3 3"], FILLS = ["#4d4d4d", "#b5b5b5", "#1a1a1a", "#8a8a8a", "#d2d2d2", "#6b6b6b"], HUES = ["#0033a0", "#d9822b", "#0f7a4f", "#a12a2a", "#6e4bb5", "#2a8fbd"];
function greyed(s) {
  const at = (e, k) => (e.getAttribute(k) || "").toLowerCase(), luma = c => { const m = /^#([0-9a-f]{6})$/.exec(c); if (!m) return c; const n = parseInt(m[1], 16), v = Math.round(0.299 * (n >> 16) + 0.587 * (n >> 8 & 255) + 0.114 * (n & 255)).toString(16).padStart(2, "0"); return "#" + v + v + v; };
  s.querySelectorAll("*").forEach(e => {
    const st = at(e, "stroke"), fi = at(e, "fill"), a = HUES.indexOf(st), b = HUES.indexOf(fi);
    if (st === "#e6ebf3") return e.remove(); if (e.tagName === "text") return e.setAttribute("fill", "#000");
    if (a >= 0) { e.setAttribute("stroke", INKS[a]); if (DASH[a] && e.tagName === "path") e.setAttribute("stroke-dasharray", DASH[a]); e.setAttribute("stroke-width", "1.3"); } else if (st && st !== "none") e.setAttribute("stroke", luma(st));
    if (b >= 0) e.setAttribute("fill", e.tagName === "circle" ? INKS[b] : FILLS[b]); else if (fi === "#9fd3f0") { e.setAttribute("fill", "#d9d9d9"); e.setAttribute("opacity", "1"); } else if (fi && fi !== "none") e.setAttribute("fill", luma(fi));
  });
  const box = (s.dataset.box || "").split(" ").map(Number);
  if (box.length === 4) {      // axes with inward ticks at the labels
    const [l, top, r, b] = box; let t = `<path d="M${l} ${top}V${b}H${r}" fill="none" stroke="#000" stroke-width=".8"/>`; s.querySelectorAll("text").forEach(e => { const x = +e.getAttribute("x"), y = +e.getAttribute("y"); if (e.getAttribute("text-anchor") === "end") t += `<path d="M${l} ${y - 3}h4" stroke="#000" stroke-width=".8"/>`; else if (y > b + 4 && y < b + 22) t += `<path d="M${x} ${b}v-4" stroke="#000" stroke-width=".8"/>`; });
    const g = document.createElementNS("http://www.w3.org/2000/svg", "g"); g.innerHTML = t; s.append(g);
  }
  return s;
}
function repFigures() {            // clones of the charts on the page, with the chosen variable names
  const names = Object.entries(REP.o.labels).filter(([k, v]) => v && v !== k).sort((a, b) => b[0].length - a[0].length);
  return [...$("charts").querySelectorAll("svg")].map(svg => { const s = svg.cloneNode(true); s.querySelectorAll("text").forEach(t => names.forEach(([k, v]) => { if (t.textContent.trim() === k) t.textContent = v; })); return REP.o.grey ? greyed(s) : s; }).concat(dataFigure() || []);
}
function dataFigure() {           // the variables in one figure, one panel each: A, B, C
  const d = repRun.data1; if (!d || !REP.o.datafig || !d.charts.length) return null;
  const n = d.charts.length, two = n > 1, pw = two ? 310 : 520, ph = two ? 205 : 250, top = two ? 20 : 0, g = document.createElementNS("http://www.w3.org/2000/svg", "svg"); g.setAttribute("viewBox", `0 0 ${two ? 640 : 520} ${Math.ceil(n / 2) * (ph + top + 6)}`);
  d.charts.forEach((c, i) => {
    const t = document.createElement("div"); t.innerHTML = O.chart({...c, xlabel: c.xlabel ? REP.o.labels[c.xlabel] || c.xlabel : "", ...(two ? {W: pw, H: ph} : {})}); let s = t.querySelector("svg"); if (!s) return; if (REP.o.grey) s = greyed(s);
    const x = (i % 2) * 330, y = Math.floor(i / 2) * (ph + top + 6); s.setAttribute("x", x); s.setAttribute("y", y + top); s.setAttribute("width", pw); s.setAttribute("height", ph); g.append(s);
    if (two) { const l = document.createElementNS("http://www.w3.org/2000/svg", "text"); l.setAttribute("x", x + 52); l.setAttribute("y", y + 14); l.setAttribute("font-size", "12"); l.setAttribute("font-weight", "700"); l.setAttribute("fill", "#000"); l.textContent = `${String.fromCharCode(65 + i)}. ${REP.o.labels[c.v] || c.v}`; g.append(l); }
  });
  return [g];
}
function legendOf(i) { const c = $("charts").querySelectorAll("svg")[i]?.closest(".chart")?.querySelector(".legend"); return c ? [...c.querySelectorAll("span")].map(x => [(x.querySelector("i") || x).style.background, REP.o.labels[x.textContent.trim()] || x.textContent.trim()]) : []; }
function withLegend(svg, i) {      // a chart outside its card needs its legend inside the picture
  const items = legendOf(i); if (items.length < 2) return svg;
  const v = svg.viewBox.baseVal, W = v.width, H = v.height, g = document.createElementNS("http://www.w3.org/2000/svg", "svg"); let x = 52; const row = 20;
  g.setAttribute("viewBox", `0 0 ${W} ${H + row}`); svg.setAttribute("y", row); svg.setAttribute("width", W); svg.setAttribute("height", H); svg.removeAttribute("style");
  g.innerHTML = items.map(([c, t]) => { const rgb = (c.match(/\d+/g) || []).slice(0, 3).map(v => (+v).toString(16).padStart(2, "0")).join(""), h = HUES.indexOf(c[0] === "#" ? c.toLowerCase() : "#" + rgb), bars = svg.querySelector("rect") && !svg.querySelector('path[stroke-width="1.3"]'), grey = REP.o.grey && h >= 0;
    const o = (grey && !bars ? `<path d="M${x} 8.5h18" stroke="${INKS[h]}" stroke-width="1.5" ${DASH[h] ? `stroke-dasharray="${DASH[h]}"` : ""}/>` : `<rect x="${x}" y="7" width="16" height="${bars ? 6 : 3}" fill="${esc(grey ? FILLS[h] : c)}"/>`) + `<text x="${x + 21}" y="12.5" font-size="10.5" fill="${REP.o.grey ? "#000" : "#1b2437"}">${esc(t)}</text>`; x += 40 + t.length * 5.8; return o; }).join(""); g.append(svg); return g;
}
function repDoc() { const d = window.OESReport.build(repRun, REP.o); d.blocks.forEach(b => { if (b.k === "p" && REP.edits[b.id] !== undefined) b.text = REP.edits[b.id]; }); d.blocks = d.blocks.filter(b => b.k !== "p" || b.text.trim()); return d; }
function repDraw() {
  const page = repDlg.querySelector(".paper"), figs = repFigures().map(withLegend), y = page.scrollTop;
  page.innerHTML = window.OESReport.html(repDoc(), b => figs[b.index] ? figs[b.index].outerHTML : "", true); page.scrollTop = y;
  page.querySelectorAll("[data-id]").forEach(p => { p.oninput = () => { REP.edits[p.dataset.id] = p.innerText.replace(/\s*\n\s*/g, " "); }; });
}
async function openReport() {
  if (!O.result) return;
  try { await loadReport(); } catch (e) { toast("The report builder could not be downloaded. Check the connection and try again."); return; }
  const r = O.result, m = O.models.find(x => x.id === r.model.id) || r.model;
  repRun = {out: r.out, model: r.model, spec: r.spec, ops: r.spec.ops || [], data: r.data === "(no data)" ? "" : r.data, example: !!(m.example && m.example.file && r.data === O.exampleName(m)), cols: (r.cols || (O.data ? O.data.cols : [])), extra: (r.extra || []).filter(x => x.out), after: r.after || [], data1: r.data1, dataIndex: $("charts").querySelectorAll("svg").length};
  const keepText = REP ? {author: REP.o.author} : {}; if (!r.report) r.report = {o: {...window.OESReport.DEFAULT, ...keepText, labels: {}}, edits: {}};
  REP = r.report; const vars = repVariables(repRun); vars.forEach(v => { if (REP.o.labels[v] === undefined && repKeep[v]) REP.o.labels[v] = repKeep[v]; });
  const part = (k, t, has) => has ? `<label class="tick"><input type="checkbox" data-part="${k}" ${REP.o[k] ? "checked" : ""}>${t}</label>` : "", steps = n => r.out.tables.some(t => t.title.startsWith("Step " + n));
  repDlg.innerHTML = `<header><h2>Paper report</h2><div class="get"><button class="btn" type="button" data-get="docx">Word (.docx)</button><button class="btn2" type="button" data-get="tex">LaTeX (.zip)</button><button class="btn2" type="button" data-get="pdf">Print or PDF</button><button class="x" type="button" data-get="close">Close</button></div></header>
<div class="cols"><form><p class="hint">Data, method, tests, estimates, figures and code from this estimation, reported in words and tables. The interpretation is yours to write.</p>
<label>Title<input data-o="title" value="${esc(REP.o.title)}" placeholder="${esc(r.out.title)}"></label><label>Author<input data-o="author" value="${esc(REP.o.author)}" autocomplete="name"></label>
<label>Research question (optional)<textarea data-o="question" rows="3">${esc(REP.o.question)}</textarea></label><label>Data source (optional)<input data-o="source" value="${esc(REP.o.source)}" placeholder="World Bank, World Development Indicators"></label>
<fieldset><legend>Include</legend>${part("pre", "Pre-tests", steps(1))}${part("datafig", "Graph of the variables", r.data1)}${part("extra", "Additional tests", (r.extra || []).some(x => x.out))}${part("figures", "Figures", r.out.charts.length || r.out.forest)}${part("diag", "Diagnostics", true)}${part("robust", "Robustness", steps(5))}${part("replication", "Replication code", true)}</fieldset>
<fieldset><legend>Style</legend>${part("words", "Report the numbers in words", true)}${part("links", "Linking questions between sections", true)}${part("own", "Headings for the sections you write", true)}${part("grey", "Black and grey figures", r.out.charts.length || r.out.forest)}</fieldset>
<label>Decimals<select data-o="digits">${[2, 3, 4].map(n => `<option ${n === REP.o.digits ? "selected" : ""}>${n}</option>`).join("")}</select></label>
${vars.length ? `<fieldset><legend>Variable names in the paper</legend>${vars.map(v => `<label class="var"><span>${esc(v)}</span><input data-v="${esc(v)}" value="${esc(REP.o.labels[v] || "")}" placeholder="${esc(v)}" aria-label="Name for ${esc(v)}"></label>`).join("")}</fieldset>` : ""}</form>
<div class="paper" tabindex="0" role="region" aria-label="Preview. Paragraphs can be edited."></div></div>`;
  let wait; const later = () => { clearTimeout(wait); wait = setTimeout(repDraw, 220); };
  repDlg.querySelector("form").onsubmit = e => e.preventDefault();
  repDlg.querySelectorAll("[data-o]").forEach(i => i.oninput = () => { REP.o[i.dataset.o] = i.dataset.o === "digits" ? +i.value : i.value; if (i.dataset.o === "question") delete REP.edits.question; if (i.dataset.o === "source") delete REP.edits.data; later(); });
  repDlg.querySelectorAll("[data-part]").forEach(i => i.onchange = () => { REP.o[i.dataset.part] = i.checked; later(); });
  repDlg.querySelectorAll("[data-v]").forEach(i => i.oninput = () => { const v = i.value.trim(); REP.o.labels[i.dataset.v] = v; if (v) repKeep[i.dataset.v] = v; else delete repKeep[i.dataset.v]; write("oes-report-names", repKeep); later(); });
  repDlg.querySelectorAll("[data-get]").forEach(b => b.onclick = () => repGet(b.dataset.get, b));
  repDraw(); repDlg.showModal();
}
async function repGet(kind, b) {
  if (kind === "close") return repDlg.close();
  const d = repDoc(), name = "oes_" + repRun.model.id + "_paper";
  if (kind === "pdf") { const area = document.createElement("div"); area.className = "paper printpaper"; area.innerHTML = repDlg.querySelector(".paper").innerHTML; area.querySelectorAll("[contenteditable]").forEach(x => x.removeAttribute("contenteditable")); repDlg.close(); document.body.append(area); document.body.classList.add("print-paper");
    const old = document.title; document.title = d.title; addEventListener("afterprint", () => { area.remove(); document.body.classList.remove("print-paper"); document.title = old; }, {once: true}); return window.print(); }
  b.disabled = true;
  try {
    const figs = REP.o.figures || REP.o.datafig ? await Promise.all(repFigures().map(withLegend).map(pngOf)) : [], R = window.OESReport;
    if (kind === "docx") O.download(name + ".docx", R.docx(d, figs), "application/vnd.openxmlformats-officedocument.wordprocessingml.document");
    else O.download(name + ".zip", R.zip([["paper/main.tex", R.tex(d, figs)], ...d.blocks.filter(x => x.k === "fig" && figs[x.index]).map(x => [`paper/figures/figure${x.n}.png`, figs[x.index].png])]), "application/zip");
    toast(kind === "docx" ? "Word file downloaded." : "LaTeX folder downloaded. Compile main.tex.");
  } catch (e) { toast("The file could not be made. Close other tabs and try again."); }
  b.disabled = false;
}
$("x-report").onclick = openReport;

// ---------------------------------------------------------------- charts: read values, enlarge
// index.html draws charts on a 520 x 250 grid with the plot between x = 52 and x = 508; the data come from the result itself
const BOX = {W: 520, L: 52, w: 456};
function chartOf(svg) {
  const title = svg.getAttribute("aria-label"), all = O.result ? O.result.out.charts.filter(c => c.title === title) : [];
  const twins = [...$("charts").querySelectorAll("svg")].filter(x => x.getAttribute("aria-label") === title);
  return all[Math.max(0, twins.indexOf(svg))] || all[0];
}
function readout(e) {
  const svg = e.target.closest && e.target.closest(".chart svg, .bigchart svg"), old = document.querySelector(".tip");
  if (!svg) { if (old) old.remove(); return; }
  const c = svg._chart || chartOf(svg); if (!c || (["scatter", "coef", "heat"].includes(c.kind) || !svg.dataset.box)) { if (old) old.remove(); return; }
  const b = svg.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * BOX.W, n = c.x.length, bar = c.kind === "bar";
  const i = bar ? Math.floor((x - BOX.L) / BOX.w * n) : Math.round((x - BOX.L) / BOX.w * (n - 1));
  if (i < 0 || i >= n) { if (old) old.remove(); return; }
  const t = old || document.createElement("div"); t.className = "tip";
  t.innerHTML = `${esc(c.xlabel ? c.xlabel + " " : "")}${esc(c.x[i])}` + c.series.map(s => s.y[i] == null ? "" : `<br>${esc(s.name)}: <b>${esc(O.num(s.y[i]))}</b>`).join("") +
    (c.band && c.band.lo[i] != null ? `<br>Band: <b>${esc(O.num(c.band.lo[i]))}</b> to <b>${esc(O.num(c.band.hi[i]))}</b>` : "");
  (svg.closest("dialog") || document.body).append(t);
  t.style.left = Math.max(8, Math.min(e.clientX + 14, innerWidth - t.offsetWidth - 8)) + "px"; t.style.top = Math.max(8, e.clientY - t.offsetHeight - 14) + "px";
}
document.addEventListener("pointermove", readout, {passive: true});
document.addEventListener("scroll", () => { const t = document.querySelector(".tip"); if (t) t.remove(); }, {passive: true, capture: true});
const big = document.createElement("dialog"); big.className = "bigchart"; document.body.append(big);
big.onclick = e => { if (e.target === big || e.target.closest("[data-shut]")) big.close(); };
document.addEventListener("click", e => {
  const b = e.target.closest("[data-big]"); if (!b) return;
  const c = b.closest(".chart"), svg = c.querySelector("svg"), legend = c.querySelector(".legend");
  big.innerHTML = `<header><h3>${esc((c.querySelector("h4") || {}).textContent)}</h3><button type="button" data-shut>Close</button></header>${legend ? legend.outerHTML : ""}`;
  const copy = svg.cloneNode(true); copy._chart = svg._chart || chartOf(svg); big.append(copy); big.showModal();
});

// ---------------------------------------------------------------- set-up links shared earlier still open; work is kept through a refresh
const unb64 = s => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0)));
async function openSetup(code) {
  try {
    const d = JSON.parse(unb64(code)), m = O.models.find(x => x.id === d.m); if (!m) throw new Error();
    let data = null;
    if (d.x && m.example.file) { const r = await fetch("../" + m.example.file); if (r.ok) data = {name: O.exampleName(m), text: await r.text()}; }
    O.open({model: m.id, spec: d.s, ops: d.o, data}); $("s-spec").scrollIntoView();
    toast(data || m.nodata ? "Setup opened. Press Estimate to run it." : "Setup opened. Load the data, and the model is ready.");
    if (!data && !m.nodata) pendingSpec = {id: m.id, spec: d.s, ops: d.o};
  } catch (e) { toast("This setup link is incomplete. Copy it again from OES."); }
}
let pendingSpec = null, restoring = false;
const KEEP = "oes-work";
function keep() {      // this tab only (sessionStorage): gone when the tab is closed
  if (restoring || !O.model || (!O.data && !O.model.nodata)) return;
  const st = O.state(); if (st.data && st.data.text.length > 2e6) return;
  try { sessionStorage.setItem(KEEP, JSON.stringify(st)); } catch (e) { /* storage full or blocked */ }
}
addEventListener("pagehide", keep);
document.addEventListener("visibilitychange", () => { if (document.hidden) keep(); });
function restore() {
  let st; try { st = JSON.parse(sessionStorage.getItem(KEEP)); } catch (e) { return; }
  if (!st || !O.models.some(m => m.id === st.model) || O.data) return;
  const h = location.hash.slice(1); if (h && h !== st.model) return;     // the address asks for something else
  restoring = true; O.open(st); restoring = false;
  toast("Your last model, settings and data are back.");
}
let started = false;
function begin() {
  if (started || !O.models.length) return; started = true;
  const s = location.hash.match(/^#setup=([\w-]+)/);
  if (s) openSetup(s[1]); else setTimeout(restore, 500);                 // after a hand-over from the Data Cleaning Lab, which takes priority
}

// ---------------------------------------------------------------- start
const on = (name, f) => document.addEventListener("oes:" + name, f);
on("groups", groups); on("model", model); on("data", data); on("result", result);
on("ready", () => { buildIndex(); groups(); begin(); });
SMALL.addEventListener("change", groups);
const lib = fetch("dsge/library.json", {cache: "no-cache"}).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => { d.models = d.models.concat(d.methods || []); LIB = d; }).catch(() => {});
lib.then(() => { buildIndex(); if (location.hash === "#dsge") { showDsge(); $("s-model").scrollIntoView(); } else groups(); });
if (O.models.length) { buildIndex(); groups(); if (O.model) model(); begin(); }     // the catalogue may load before this script
steps();
})();
