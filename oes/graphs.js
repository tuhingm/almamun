/* Designed and implemented by Dr Tuhin Al Mamun.
   OES graphs and additional tests. (1) Graphs of the chosen variables before estimation: over time, by group, distribution, scatter,
   correlation, autocorrelation. (2) Graphs added to every result: estimates with intervals, robustness, the data. (3) Additional tests
   that the user ticks: each one is another OES model run on the same data and variables. Nothing here changes the main estimates. */
(() => {
"use strict";
const $ = id => document.getElementById(id), O = window.OES, esc = O.esc, q = (s, el = document) => [...el.querySelectorAll(s)];
const list = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1], fin = v => typeof v === "number" && isFinite(v), mean = a => a.reduce((s, v) => s + v, 0) / a.length;

// ---------------------------------------------------------------- the data with the created variables, as the engine builds them
let base = {text: null, f: null};
const numOf = v => { v = (v ?? "").trim(); return v === "" || !isFinite(+v) ? null : +v; };
function key(v) {                 // sorts years, 1990Q1, 1990M3, 1990-01, 1990-01-31 and 31/01/1990
  v = String(v ?? "").trim(); if (v !== "" && isFinite(+v)) return +v; let m;
  if ((m = /^(\d{4})[- ]?[Qq](\d)$/.exec(v))) return +m[1] + (m[2] - 1) / 4; if ((m = /^(\d{4})[- ]?[Mm](\d{1,2})$/.exec(v))) return +m[1] + (m[2] - 1) / 12;
  if ((m = /^(\d{4})[-/](\d{1,2})(?:[-/](\d{1,2}))?/.exec(v))) return +m[1] + (m[2] - 1) / 12 + ((m[3] || 1) - 1) / 372; const d = Date.parse(v); return isNaN(d) ? v : 1970 + d / 31557600000;
}
const cmp = (a, b) => typeof a === "number" && typeof b === "number" ? a - b : String(a).localeCompare(String(b));
function frame(ops) {
  const d = O.data; if (!d || d.text.length > 12e6) return null;
  if (base.text !== d.text) { try { const p = O.parse(d.text), f = {n: p.body.length, raw: {}, num: {}}; p.cols.forEach((c, j) => { f.raw[c] = p.body.map(r => r[j]); f.num[c] = f.raw[c].map(numOf); }); base = {text: d.text, f}; } catch (e) { return null; } }
  let f = {n: base.f.n, raw: {...base.f.raw}, num: {...base.f.num}};
  for (const o of ops || []) {
    const t = o.time && f.raw[o.time], u = o.unit && f.raw[o.unit], idx = Array.from({length: f.n}, (_, i) => i), tk = t && t.map(key);
    if (o.op === "sample") { if (!t) continue; const a = o.start ? key(o.start) : null, b = o.end ? key(o.end) : null, on = idx.filter(i => (a === null || cmp(tk[i], a) >= 0) && (b === null || cmp(tk[i], b) <= 0)); const cut = x => on.map(i => x[i]); f = {n: on.length, raw: Object.fromEntries(Object.entries(f.raw).map(([k, x]) => [k, cut(x)])), num: Object.fromEntries(Object.entries(f.num).map(([k, x]) => [k, cut(x)]))}; continue; }
    if (tk) idx.sort((a, b) => cmp(tk[a], tk[b]) || a - b);
    const back = k => { const last = new Map(), out = Array(f.n).fill(-1); idx.forEach(i => { const g = u ? u[i] : 0, h = last.get(g) || []; if (h.length >= k) out[i] = h[h.length - k]; h.push(i); last.set(g, h); }); return out; };
    for (const v of o.vars || []) {
      const x = f.num[v]; if (!x) continue; const put = (n, y) => { f.num[n] = y.map(z => fin(z) ? z : null); f.raw[n] = f.num[n].map(z => z === null ? "" : String(z)); }, L = w => w !== null && w > 0 ? Math.log(w) : null;
      if (o.op === "log") put("ln_" + v, x.map(L));
      else if (o.op === "lag") (o.lags || [1]).forEach(k => { const b = back(k); put(`${v}_l${k}`, x.map((_, i) => b[i] < 0 ? null : x[b[i]])); });
      else if (o.op === "diff" || o.op === "growth") { const b = back(1), z = o.op === "diff" ? x : x.map(L), m = o.op === "diff" ? 1 : 100; put((m === 1 ? "d_" : "g_") + v, z.map((w, i) => b[i] < 0 || w === null || z[b[i]] === null ? null : m * (w - z[b[i]]))); }
      else if (o.op === "demean" && t) { const g = {}; x.forEach((w, i) => { if (w !== null) (g[t[i]] = g[t[i]] || []).push(w); }); const mm = Object.fromEntries(Object.entries(g).map(([k, a]) => [k, mean(a)])); put("dm_" + v, x.map((w, i) => w === null ? null : w - mm[t[i]])); }
    }
  }
  return f;
}

// ---------------------------------------------------------------- the role of each chosen column
const SKIP = /^(unit|time|id|label|name|reference|regime|nest|product|market|study|sample|cluster|weights|stratum|strata)$/;
function context(model, spec, f) {
  if (!model || !f) return null; const stat = model.division === "statistics", has = c => typeof c === "string" && f.num[c], isNum = c => has(c) && f.num[c].some(v => v !== null) && f.raw[c].every((v, i) => (v ?? "").trim() === "" || f.num[c][i] !== null);
  const all = []; model.fields.forEach(l => { if ((l.type === "col" || l.type === "cols") && !(SKIP.test(l.key) && !(l.key === "market" && l.label.match(/return/i)))) { let v = spec[l.key]; if (v === "__all__") v = Object.keys(f.num); [].concat(v || []).forEach(c => { if (isNum(c) && !all.includes(c)) all.push(c); }); } });
  if (!all.length) { const words = Object.values(spec).filter(v => typeof v === "string").join(" ").split(/[^\p{L}\p{N}_.]+/u); Object.keys(f.num).forEach(c => { if (words.includes(c) && isNum(c)) all.push(c); }); }      // models written as equations
  const time = !stat && has(spec.time) ? spec.time : null, unit = has(spec.unit) ? spec.unit : null, id = [time, unit], vars = all.filter(c => !id.includes(c));
  const y = [spec.y, spec.outcome, spec.balance, spec.inflation, spec.investment].find(c => typeof c === "string" && vars.includes(c)) || vars[0], group = [spec.group, spec.cluster].find(has) || null;
  const two = c => { const s = new Set(f.num[c].filter(v => v !== null)); return s.size === 2; }, treat = [spec.treat, spec.treatment, spec.treated].find(c => typeof c === "string" && vars.includes(c) && two(c)) || null;
  const nT = time ? new Set(f.raw[time]).size : 0, nU = unit ? new Set(f.raw[unit]).size : 0;
  return {f, stat, time, unit, group, treat, vars, y, xs: vars.filter(c => c !== y), two, nT, nU, repeated: !!time && !unit && nT < f.n * 0.9};
}

// ---------------------------------------------------------------- chart objects (index.html draws them)
const quant = (a, p) => { const s = [...a].sort((x, y) => x - y), h = (s.length - 1) * p, k = Math.floor(h); return s[k] + (h - k) * ((s[k + 1] ?? s[k]) - s[k]); };
const G = {};
function periods(c) { const m = new Map(); c.f.raw[c.time].forEach((t, i) => { t = (t ?? "").trim(); if (t === "") return; m.has(t) ? m.get(t).push(i) : m.set(t, [i]); }); return [...m].sort((a, b) => cmp(key(a[0]), key(b[0]))); }
G.time = {label: "Over time", ok: c => c.time && c.nT > 2, make(c, o) {
  const P = periods(c), x = P.map(p => p[0]), one = o && o.unit, many = c.unit || c.repeated, U = c.unit && c.f.raw[c.unit];
  return c.vars.map(v => { const z = c.f.num[v], at = P.map(([, r]) => r.filter(i => z[i] !== null && (!one || U[i] === one)).map(i => z[i]));
    const y = at.map(a => a.length ? mean(a) : null), band = many && !one && at.some(a => a.length > 3) && !c.two(v) ? {lo: at.map(a => a.length ? quant(a, .25) : null), hi: at.map(a => a.length ? quant(a, .75) : null)} : null;
    return {title: v, sub: !many ? "" : one ? `${c.unit} ${one}` : band ? "average, with the middle half of the units shaded" : "average across units", x, xlabel: c.time, kind: "line", series: [{name: v, y}], ...(band ? {band} : {}), v}; });
}};
G.treat = {label: "Treated and untreated", ok: c => c.treat && c.time && c.nT > 2 && c.unit && c.y !== c.treat, make(c) {
  const P = periods(c), tr = c.f.num[c.treat], U = c.f.raw[c.unit], hi = Math.max(...tr.filter(v => v !== null)), ever = new Set(U.filter((_, i) => tr[i] === hi)), z = c.f.num[c.y];
  const line = on => P.map(([, r]) => { const a = r.filter(i => ever.has(U[i]) === on && z[i] !== null).map(i => z[i]); return a.length ? mean(a) : null; }), A = line(true), B = line(false);
  return [{title: `${c.y}: treated and untreated units`, sub: "average by period; treated means treated at any time", x: P.map(p => p[0]), xlabel: c.time, kind: "line", series: [{name: "Treated", y: A}, {name: "Never treated", y: B}].filter(s => s.y.some(fin))}];
}};
G.dist = {label: "Distribution", ok: c => c.vars.length > 0, make: c => c.vars.map(v => {
  const a = c.f.num[v].filter(x => x !== null), lo = Math.min(...a), hi = Math.max(...a), d = new Set(a); if (!a.length || hi === lo) return null;
  if (d.size <= 12 && a.every(Number.isInteger)) { const k = [...d].sort((p, r) => p - r); return {title: v, sub: "share of observations, %", x: k.map(String), kind: "bar", series: [{name: "Share, %", y: k.map(w => 100 * a.filter(z => z === w).length / a.length)}], v, labels: true}; }
  const n = Math.max(8, Math.min(30, Math.ceil(Math.log2(a.length) + 1) * 2)), w = (hi - lo) / n, y = Array(n).fill(0); a.forEach(z => y[Math.min(n - 1, Math.floor((z - lo) / w))]++);
  return {title: v, sub: "share of observations, %", x: y.map((_, i) => O.num(+(lo + (i + .5) * w).toPrecision(3))), kind: "bar", series: [{name: "Share, %", y: y.map(z => 100 * z / a.length)}], v, labels: true}; }).filter(Boolean)};
G.scatter = {label: "Relationship", ok: c => c.xs.length > 0 && !c.two(c.y), make: c => c.xs.filter(v => !c.two(v)).slice(0, 12).map(v => {
  const a = c.f.num[v], b = c.f.num[c.y]; let I = a.map((_, i) => i).filter(i => a[i] !== null && b[i] !== null); if (I.length < 3) return null; const X = I.map(i => a[i]), Y = I.map(i => b[i]), mx = mean(X), my = mean(Y), sxx = X.reduce((s, x) => s + (x - mx) ** 2, 0); if (!sxx) return null;
  const s = X.reduce((t, x, i) => t + (x - mx) * (Y[i] - my), 0) / sxx, lo = Math.min(...X), hi = Math.max(...X), step = Math.ceil(I.length / 900); I = I.filter((_, i) => i % step === 0);
  return {title: `${c.y} and ${v}`, sub: `each dot is one observation; the line is a simple linear fit${step > 1 ? "; a regular sample of the dots is shown" : ""}`, x: I.map(i => a[i]), xlabel: v, kind: "scatter", series: [{name: c.y, y: I.map(i => b[i])}], fit: [lo, my + s * (lo - mx), hi, my + s * (hi - mx)]}; }).filter(Boolean)};
G.group = {label: "By group", ok: c => { const g = c.group || c.vars.find(v => v !== c.y && c.two(v)); return g && c.y && c.y !== g && new Set(c.f.raw[g]).size <= 20; }, make(c) {
  const by = c.group ? [c.group] : c.vars.filter(v => v !== c.y && c.two(v)).slice(0, 8); return by.map(g => { const k = [...new Set(c.f.raw[g])].filter(v => (v ?? "").trim() !== "").sort((a, b) => cmp(key(a), key(b))), z = c.f.num[c.y];
    const A = k.map(v => z.filter((w, i) => w !== null && c.f.raw[g][i] === v)), se = a => a.length > 1 ? 1.96 * Math.sqrt(a.reduce((s, v) => s + (v - mean(a)) ** 2, 0) / (a.length - 1) / a.length) : 0;
    return {title: `Mean of ${c.y} by ${g}`, sub: "with 95% intervals", x: k, kind: "coef", series: [{name: "Mean", y: A.map(a => a.length ? mean(a) : null)}], band: {lo: A.map(a => a.length ? mean(a) - se(a) : null), hi: A.map(a => a.length ? mean(a) + se(a) : null)}, free: true}; }); }};
G.corr = {label: "Correlation", ok: c => c.vars.length > 1, make(c) {
  const v = c.vars.slice(0, 12), r = (a, b) => { const I = a.map((_, i) => i).filter(i => a[i] !== null && b[i] !== null), X = I.map(i => a[i]), Y = I.map(i => b[i]); if (I.length < 3) return null; const mx = mean(X), my = mean(Y), s = (P, m) => Math.sqrt(P.reduce((t, x) => t + (x - m) ** 2, 0)), d = s(X, mx) * s(Y, my); return d ? X.reduce((t, x, i) => t + (x - mx) * (Y[i] - my), 0) / d : null; };
  return [{title: "Correlation between the variables", x: v, kind: "heat", series: v.map(a => ({name: a, y: v.map(b => r(c.f.num[a], c.f.num[b]))}))}]; }};
G.acf = {label: "Autocorrelation", ok: c => c.time && !c.unit && !c.repeated && c.nT > 20, make(c) {
  const P = periods(c); return c.vars.map(v => { const a = P.map(p => c.f.num[v][p[1][0]]).filter(x => x !== null), m = mean(a), d = a.reduce((s, x) => s + (x - m) ** 2, 0), K = Math.min(24, Math.floor(a.length / 4)); if (!d || K < 4) return null;
    const y = Array.from({length: K}, (_, k) => { let s = 0; for (let i = k + 1; i < a.length; i++) s += (a[i] - m) * (a[i - k - 1] - m); return s / d; }), z = 1.96 / Math.sqrt(a.length);
    return {title: v, sub: "autocorrelation by lag; dashed lines are 95% bounds for no autocorrelation", x: y.map((_, i) => i + 1), xlabel: "lag", kind: "bar", series: [{name: "Autocorrelation", y}], rules: [z, -z], labels: true}; }).filter(Boolean); }};
const ORDER = ["time", "treat", "scatter", "dist", "group", "corr", "acf"];

// ---------------------------------------------------------------- graphs before estimation
$("ready").insertAdjacentHTML("beforebegin", `<details class="rx" id="graphs" hidden open><summary>Graphs of your variables <small></small></summary><div class="gtabs" role="group" aria-label="Kind of graph"></div><div class="gopt"></div><div class="charts"></div></details>
<details class="rx" id="extra" hidden><summary>Additional tests (optional) <small></small></summary><p class="hint">Tick any test. It runs after the main estimation, on the same data and variables, and its results are added below the main ones.</p><div class="ticks"></div></details>`);
const box = $("graphs"); let tab = null, unitOf = "", more = false, wait;
const card = c => { const d = document.createElement("div"); d.innerHTML = O.chart(c); const el = d.firstElementChild; if (!el) return null; if (c.sub) el.querySelector("h4").insertAdjacentHTML("beforeend", ` <small>${esc(c.sub)}</small>`); el.querySelector("svg")._chart = c; return el; };
function current() { const st = O.state(), f = O.model && !O.model.nodata ? frame(st.ops) : null; return f ? context(O.model, st.spec, f) : null; }
function drawGraphs() {
  const c = current(), kinds = c ? ORDER.filter(k => G[k].ok(c)) : []; box.hidden = !kinds.length; if (box.hidden) return;
  if (!kinds.includes(tab)) tab = kinds[0];
  box.querySelector(".gtabs").innerHTML = kinds.map(k => `<button type="button" data-k="${k}" aria-pressed="${k === tab}">${G[k].label}</button>`).join("");
  q(".gtabs button", box).forEach(b => b.onclick = () => { tab = b.dataset.k; more = false; drawGraphs(); box.querySelector(`[data-k="${tab}"]`).focus({preventScroll: true}); });
  const opt = box.querySelector(".gopt"); opt.innerHTML = "";
  if (tab === "time" && c.unit) {
    const us = [...new Set(c.f.raw[c.unit])].filter(v => (v ?? "").trim() !== "").sort((a, b) => cmp(key(a), key(b))); if (!us.includes(unitOf)) unitOf = "";
    opt.innerHTML = `<label>Show <select><option value="">Average of all units</option>${us.slice(0, 1500).map(u => `<option ${u === unitOf ? "selected" : ""}>${esc(u)}</option>`).join("")}</select></label>`; opt.querySelector("select").onchange = e => { unitOf = e.target.value; drawGraphs(); };
  }
  if (!box.open) return;
  const out = box.querySelector(".charts"), all = G[tab].make(c, {unit: tab === "time" ? unitOf : ""}), show = more ? all.slice(0, 24) : all.slice(0, 6); out.replaceChildren(...show.map(card).filter(Boolean));
  O.chartTools(out, `oes_${O.model.id}_${tab}`);
  if (all.length > show.length && !more) { out.insertAdjacentHTML("beforeend", `<button type="button" class="btn2 gmore">Show ${Math.min(24, all.length) - show.length} more</button>`); out.querySelector(".gmore").onclick = () => { more = true; drawGraphs(); }; }
  if (!show.length) out.innerHTML = `<p class="hint">There are no numbers to plot for this choice.</p>`;
}
box.addEventListener("toggle", () => { if (box.open) drawGraphs(); });

// ---------------------------------------------------------------- additional tests
const ser = c => [c.y, ...c.xs], TS = c => c.time && !c.unit && !c.repeated && c.nT > 24, PN = c => c.unit && c.time && c.nU > 2, few = (a, n) => a.slice(0, n), cont = (c, a) => a.filter(v => !c.two(v));
const each = (c, n, f) => few(cont(c, ser(c)), n).map(v => ({sub: v, spec: f(v)})), reg = (c, extra) => [{sub: "", spec: {y: c.y, x: few(c.xs, 12), ...extra}}], cs = c => c.xs.length > 0 && !c.two(c.y);
const TESTS = [
  {id: "unitroot", group: "Time series", label: "Unit roots, with and without a break", why: "ADF, DF-GLS, PP, KPSS and Zivot-Andrews for each variable", ok: c => TS(c) && cont(c, ser(c)).length, specs: c => each(c, 4, v => ({y: v, time: c.time}))},
  {id: "kss_ur", group: "Time series", label: "Nonlinear unit root", why: "KSS and Fourier KSS for each variable", ok: c => TS(c) && c.nT > 54 && cont(c, ser(c)).length, specs: c => each(c, 4, v => ({y: v, time: c.time}))},
  {id: "cointegration", group: "Time series", label: "Cointegration", why: "Engle-Granger, Johansen and Gregory-Hansen", ok: c => TS(c) && cont(c, c.xs).length && !c.two(c.y), specs: c => [{sub: "", spec: {y: c.y, x: few(cont(c, c.xs), 4), time: c.time}}]},
  {id: "fourier_coint", group: "Time series", label: "Fourier cointegration", why: "allows for smooth changes in the long-run relation", ok: c => TS(c) && cont(c, c.xs).length && !c.two(c.y), specs: c => [{sub: "", spec: {y: c.y, x: few(cont(c, c.xs), 3), time: c.time}}]},
  {id: "bp", group: "Time series", label: "Structural breaks", why: "Bai-Perron: number and dates of the breaks", ok: c => TS(c) && c.nT > 40 && !c.two(c.y), specs: c => [{sub: "", spec: {y: c.y, x: few(cont(c, c.xs), 3), time: c.time}}]},
  {id: "granger_ty", group: "Time series", label: "Granger causality", why: "Toda-Yamamoto, in both directions", ok: c => TS(c) && cont(c, ser(c)).length > 1, specs: c => [{sub: "", spec: {x: few(cont(c, ser(c)), 5), time: c.time}}]},
  {id: "tar", group: "Time series", label: "Threshold nonlinearity", why: "does the behavior change above a threshold?", ok: c => TS(c) && c.nT > 60 && !c.two(c.y), specs: c => [{sub: c.y, spec: {y: c.y, time: c.time}}]},
  {id: "persistence", group: "Time series", label: "Persistence and half-life", why: "how long a shock to the dependent variable lasts", ok: c => TS(c) && !c.two(c.y), specs: c => [{sub: c.y, spec: {y: c.y, time: c.time}}]},
  {id: "longmemory", group: "Time series", label: "Long memory", why: "GPH and local Whittle", ok: c => TS(c) && c.nT > 80 && !c.two(c.y), specs: c => [{sub: c.y, spec: {y: c.y, time: c.time}}]},
  {id: "garch", group: "Time series", label: "Changing volatility", why: "ARCH tests and GARCH models", ok: c => TS(c) && c.nT > 150 && !c.two(c.y), specs: c => [{sub: c.y, spec: {y: c.y, time: c.time}}]},
  {id: "punitroot", group: "Panel", label: "Panel unit roots", why: "LLC type, IPS, Fisher and Hadri for each variable", ok: c => PN(c) && c.nT >= 12 && cont(c, ser(c)).length, specs: c => each(c, 4, v => ({y: v, unit: c.unit, time: c.time}))},
  {id: "pcoint", group: "Panel", label: "Panel cointegration", why: "Kao, Westerlund type and CIPS", ok: c => PN(c) && c.nT >= 15 && cont(c, c.xs).length && !c.two(c.y), specs: c => [{sub: "", spec: {y: c.y, x: few(cont(c, c.xs), 4), unit: c.unit, time: c.time}}]},
  {id: "dh_causality", group: "Panel", label: "Panel Granger causality", why: "Dumitrescu-Hurlin, from each regressor", ok: c => PN(c) && c.nT >= 10 && cont(c, c.xs).length && !c.two(c.y), specs: c => few(cont(c, c.xs), 3).map(v => ({sub: `${v} → ${c.y}`, spec: {y: c.y, x: v, unit: c.unit, time: c.time}}))},
  {id: "cre", group: "Panel", label: "Fixed or random effects", why: "Mundlak and robust Hausman test", ok: c => PN(c) && cs(c), specs: c => reg(c, {unit: c.unit, time: c.time, time_effects: "yes"})},
  {id: "mg", group: "Panel", label: "Different slopes across units", why: "mean group estimates and the spread of the slopes", ok: c => PN(c) && c.nT >= 12 && cont(c, c.xs).length && c.xs.length < 5 && !c.two(c.y), specs: c => [{sub: "", spec: {y: c.y, x: few(cont(c, c.xs), 4), unit: c.unit, time: c.time}}]},
  {id: "wildboot", group: "Panel", label: "Wild cluster bootstrap", why: "p-values that hold with few clusters", ok: c => PN(c) && cs(c), specs: c => reg(c, {cluster: c.unit})},
  {id: "ols", group: "Regression", label: "Linear regression with full diagnostics", why: "heteroskedasticity, normality, functional form, collinearity", ok: cs, specs: c => reg(c, TS(c) ? {time: c.time, cov: "HAC"} : {cov: "HC1"})},
  {id: "robreg", group: "Regression", label: "Outliers", why: "robust regression and the most influential observations", ok: cs, specs: c => reg(c, {})},
  {id: "quantile", group: "Regression", label: "Quantile regression", why: "does the relation differ between low and high values?", ok: c => cs(c) && c.f.n > 60, specs: c => reg(c, c.time && !c.unit ? {time: c.time} : {})},
  {id: "sensitivity", group: "Regression", label: "Omitted variables", why: "Oster and Cinelli-Hazlett, for the first regressor or treatment", ok: c => cs(c) && c.xs.length > 1, specs: c => { const t = c.treat || c.xs[0]; return [{sub: t, spec: {y: c.y, treat: t, x: few(c.xs.filter(v => v !== t), 12)}}]; }},
  {id: "spec_curve", group: "Regression", label: "Specification curve", why: "the estimate under every set of controls", ok: c => cs(c) && c.xs.length > 2, specs: c => { const t = c.treat || c.xs[0]; return [{sub: t, spec: {y: c.y, treat: t, x: few(c.xs.filter(v => v !== t), 6), ...(PN(c) ? {unit: c.unit, time: c.time} : {})}}]; }},
  {id: "stat_kruskal", group: "Statistics", label: "Rank test across groups", why: "Kruskal-Wallis, no normality needed", ok: c => c.stat && c.group && !c.two(c.y) && c.y !== c.group && new Set(c.f.raw[c.group]).size > 2, specs: c => [{sub: "", spec: {y: c.y, group: c.group}}]},
  {id: "stat_mann_whitney", group: "Statistics", label: "Rank test of two groups", why: "Mann-Whitney U, no normality needed", ok: c => c.stat && c.group && !c.two(c.y) && c.y !== c.group && new Set(c.f.raw[c.group].filter(v => (v ?? "").trim() !== "")).size === 2, specs: c => [{sub: "", spec: {y: c.y, group: c.group}}]},
  {id: "stat_kendall", group: "Statistics", label: "Rank correlation", why: "Kendall's tau, Spearman and Pearson", ok: c => cont(c, c.xs).length > 0 && !c.two(c.y), specs: c => few(cont(c, c.xs), 3).map(v => ({sub: `${c.y} and ${v}`, spec: {y: c.y, x: v}}))},
  {id: "stat_bootstrap", group: "Statistics", label: "Bootstrap interval of the mean", why: "no assumption about the distribution", ok: c => c.vars.length > 0, specs: c => [{sub: c.y, spec: {y: c.y, statistic: "mean"}}]}
];
let ticked = new Set(), forModel = null;
const target = t => O.models.find(m => m.id === t.id), usable = c => !c ? [] : TESTS.filter(t => t.id !== O.model.id && target(t) && c.y && t.ok(c));
const ticksHTML = ts => [...new Set(ts.map(t => t.group))].map(g => `<fieldset><legend>${g}</legend>${ts.filter(t => t.group === g).map(t => `<label><input type="checkbox" value="${t.id}" ${ticked.has(t.id) ? "checked" : ""}><span class="vn"><b>${esc(t.label)}</b><small>${esc(t.why)}${target(t).slow ? " (takes longer)" : ""}</small></span></label>`).join("")}</fieldset>`).join("");
const note = () => { const n = q("#extra input:checked").length; $("extra").querySelector("small").textContent = n ? `${n} chosen` : `${q("#extra input").length} available for this model and data`; };
function drawTicks() {
  if (O.model && O.model.id !== forModel) { ticked = new Set(); forModel = O.model.id; }
  const ts = usable(current()), el = $("extra"); el.hidden = !ts.length; if (!ts.length) return;
  el.querySelector(".ticks").innerHTML = ticksHTML(ts); el.querySelector(".ticks").onchange = e => { e.target.checked ? ticked.add(e.target.value) : ticked.delete(e.target.value); note(); }; note();
}
const defaults = m => Object.fromEntries(m.fields.filter(f => ["num", "select", "str"].includes(f.type) && f.default !== undefined && f.default !== null && f.default !== "").map(f => [f.key, f.default]));
const plan = (t, c, ops) => t.specs(c).map(s => ({test: t.id, label: t.label, sub: s.sub, model: target(t), spec: {...defaults(target(t)), ...s.spec, ops: ops || []}}));
function showExtra(r) {
  let el = $("extra-out"); if (!el) { $("tables").insertAdjacentHTML("afterend", `<div id="extra-out"></div><details class="rx" id="extra-more"><summary>Add tests to this result</summary><div class="ticks"></div><p class="row"><button type="button" class="btn">Run the chosen tests</button> <span class="hint" role="status"></span></p></details>`); el = $("extra-out"); }
  const X = r.extra || []; el.innerHTML = X.length ? `<h3>Additional tests</h3>` : "";
  X.forEach(x => { const d = document.createElement("section"); d.className = "xt"; const main = x.out ? x.out.tables.filter(t => t.rows.some(r => r.slice(1).some(v => v != null && v !== "")) && !/^Step \d/.test(t.title)) : [], rest = x.out ? x.out.tables.filter(t => t.rows.length && /^Step \d/.test(t.title)) : [];
    d.innerHTML = `<h4>${esc(x.label)}${x.sub ? `: ${esc(x.sub)}` : ""}</h4>` + (x.error ? `<p class="hint">This test could not be run: ${esc(x.error)}</p>` : `${main.map(O.table).join("")}<div class="charts"></div>${rest.length ? `<details><summary>Checks of this test (${rest.length} tables)</summary>${rest.map(O.table).join("")}</details>` : ""}${x.model.guide ? `<p class="hint"><a href="../${esc(x.model.guide)}">Read the guide to this test</a></p>` : ""}`);
    q(".table-wrap", d).forEach(w => { w.tabIndex = 0; w.setAttribute("role", "region"); w.setAttribute("aria-label", "Table, scrolls sideways"); }); el.append(d); if (x.out) { const g = d.querySelector(".charts"); g.replaceChildren(...x.out.charts.map(card).filter(Boolean)); O.chartTools(g, `oes_${x.model.id}`); } });
  const c = r.model.nodata || !O.data || O.data.name !== r.data ? null : context(r.model, r.spec, frame(r.spec.ops)), done = new Set(X.map(x => x.test)), ts = !c ? [] : TESTS.filter(t => t.id !== r.model.id && target(t) && c.y && t.ok(c) && !done.has(t.id)), m = $("extra-more");
  m.hidden = !ts.length; const old = ticked; ticked = new Set(); m.querySelector(".ticks").innerHTML = ticksHTML(ts); ticked = old;
  const b = m.querySelector("button"), s = m.querySelector("[role=status]"); s.textContent = "";
  b.onclick = async () => { const ids = q("input:checked", m).map(i => i.value); if (!ids.length) { s.textContent = "Tick at least one test."; return; } b.disabled = true; await runTests(r, ids, t => s.textContent = t); b.disabled = false; if (O.result === r) { showExtra(r); $("extra-out").lastElementChild.scrollIntoView({block: "nearest"}); } };
}
async function runTests(r, ids, tell) {       // one after another; a test that fails says why and the others go on
  const text = O.data.text, c = context(r.model, r.spec, frame(r.spec.ops)), jobs = TESTS.filter(t => ids.includes(t.id) && t.ok(c)).flatMap(t => plan(t, c, r.spec.ops)); r.extra = r.extra || [];
  for (let i = 0; i < jobs.length; i++) {
    const j = jobs[i]; tell(`Test ${i + 1} of ${jobs.length}: ${j.label}${j.sub ? ", " + j.sub : ""}…`);
    try { const m = await O.estimate(j.model, text, j.spec); if (m.result.error) throw new Error(m.result.error); r.extra.push({...j, out: m.result}); } catch (e) { r.extra.push({...j, error: e.message}); }
  }
  tell("");
}

// ---------------------------------------------------------------- graphs added to every result
function mainTable(out) {
  const T = out.tables.filter(t => !/^Step 1|^Step 5|OLS for comparison/.test(t.title)).map(t => { const c = t.columns, b = c.findIndex(x => /^(Coef\.|Coefficient|Estimate|Mean)$/.test(x)), s = c.findIndex(x => /^(Std\. err\.|Std\. dev\.)$/.test(x)), lo = c.findIndex(x => /low$/i.test(x)), hi = c.findIndex(x => /high$/i.test(x)); return {t, b, s, lo, hi}; });
  return T.find(x => x.b > 0 && !x.t.columns.includes("Obs.") && !/descriptive/i.test(x.t.title) && (x.lo > 0 && x.hi > 0 || x.s > 0) && x.t.rows.filter(r => fin(r[x.b])).length > 0);
}
function added(out) {
  const res = [], m = mainTable(out), seen = /coefficient|estimates|event study|forest|effects? by/i;
  if (m && !out.forest && !out.charts.some(c => seen.test(c.title))) {
    const rows = m.t.rows.filter(r => fin(r[m.b]) && !/^(const|_cons|constant|intercept|\(intercept\)|c)$/i.test(String(r[0]))).slice(0, 24), own = m.lo > 0 && m.hi > 0, lo = r => own ? r[m.lo] : r[m.b] - 1.96 * r[m.s], hi = r => own ? r[m.hi] : r[m.b] + 1.96 * r[m.s], pct = own ? (/\d+%/.exec(m.t.columns[m.lo]) || ["95%"])[0] : "95%";
    if (rows.length && rows.some(r => fin(lo(r)))) res.push({title: `Estimates with ${pct} ${/Mean/.test(m.t.columns[m.b]) ? "credible" : "confidence"} intervals`, x: rows.map(r => String(r[0])), kind: "coef", series: [{name: "Estimate", y: rows.map(r => r[m.b])}], band: {lo: rows.map(r => fin(lo(r)) ? lo(r) : null), hi: rows.map(r => fin(hi(r)) ? hi(r) : null)}, added: true});
  }
  const s = out.tables.find(t => /^Step 5/.test(t.title) && t.columns[0] === "Specification" && t.rows.length > 2);
  if (s) { const j = s.columns.findIndex((c, i) => i && !/^(Observations|n|Obs\.|Note|Lags?|Draws|Units|Detail|Stable)$|s\.e\.|: SE$|std\. err|p-value|: p$/i.test(c) && s.rows.filter(r => fin(r[i])).length > 2 && new Set(s.rows.map(r => r[i])).size > 1);
    if (j > 0) { const rows = s.rows.filter(r => fin(r[j])), se = s.columns.findIndex(c => c === "s.e. " + s.columns[j].replace(/^Coefficient: /, "") || c === "Std. err." && s.columns[j] === "Estimate"), iv = se > 0; res.push({title: `Robustness: ${s.columns[j].replace(/^Coefficient: |: (Estimate|Coef\.|Mean)$/g, "")} by specification`, x: rows.map(r => String(r[0])), kind: "coef", series: [{name: "Value", y: rows.map(r => r[j])}], band: {lo: rows.map(r => iv && fin(r[se]) ? r[j] - 1.96 * r[se] : null), hi: rows.map(r => iv && fin(r[se]) ? r[j] + 1.96 * r[se] : null)}, ref: /^Baseline/.test(String(rows[0][0])) ? rows[0][j] : null, added: true}); } }
  return res;
}
window.OESGraphs = {
  frame, context, kinds: G, added, tests: TESTS, plan, card,
  extend(r) {       // called once for a new result
    if (r.out.added) return; r.out.added = true; const own = r.out.charts.length + (r.out.forest ? 1 : 0); r.out.charts.push(...added(r.out));
    if (r.model.nodata || !O.data) return; const f = frame(r.spec.ops), c = f && context(r.model, r.spec, f); if (!c || !c.vars.length) return;
    const k = ["treat", "time", "dist"].filter(k => G[k].ok(c)); if (!own && r.out.charts.length < 2 && k.length) { const g = G[k[0]].make(c)[0]; if (g) r.out.charts.push({...g, title: g.title === g.v ? `${g.v} ${k[0] === "time" ? "over time" : ": distribution"}`.replace(" :", ":") : g.title, added: true}); }
    const kind = k.includes("time") ? "time" : "dist"; r.data1 = {kind, time: c.time, many: !!(c.unit || c.repeated), charts: G[kind].make(c).slice(0, 8)};
  },
  after: async (r, tell) => { if (ticked.size && !r.model.nodata && O.data) await runTests(r, [...ticked], tell); }
};
const redo = () => { clearTimeout(wait); wait = setTimeout(() => { drawGraphs(); drawTicks(); }, 160); };
document.addEventListener("oes:fields", redo); $("fields").addEventListener("change", redo); $("fields").addEventListener("click", e => { if (e.target.closest(".mini,.ordered button")) redo(); });
document.addEventListener("oes:result", () => showExtra(O.result)); redo();
})();
