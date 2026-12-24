/* OES paper report. Turns a result into a draft in the order of an empirical paper: data, method, results, diagnostics,
   robustness, replication. It holds the facts of the estimation only (data, equation, settings, tables, figures, code,
   references) and never interprets a result: that is the author's part. The text can be edited in the preview.
   Exports: Word (.docx), LaTeX (.zip) and print or PDF. build() and the writers need no page, so tools can test them. */
(function (root) {
"use strict";
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const isNum = v => typeof v === "number" && isFinite(v);
const stripStep = t => t.replace(/^Step \d+,[^:]*:\s*/, "");
const stepOf = t => +((/^Step (\d+),/.exec(t) || [])[1] || 0);
const minus = s => s.replace(/^-(?=[\d.])/, "−");
const american = s => String(s).replace(/\b((?:un|de|re)?(?:standard|orthogonal|annual|optim|normal|penal|general|regular|local|real|initial|minim|maxim|util|character|summar|random|parametr|winsor|central|recogn|visual|categor|stabil|neutral|polar|factor|linear|discret|bootstrapp?))is(e[ds]?|ing|ations?)\b/gi, "$1iz$2").replace(/\bbehaviour/gi, m => m.replace("our", "or")).replace(/\blabour/gi, m => m.replace("our", "or"));

// ---------------------------------------------------------------- numbers
const comma = v => v.toLocaleString("en-US", {maximumFractionDigits: 2});
function num(v, d = 3) {
  if (v == null) return ""; if (typeof v === "boolean") return v ? "yes" : "no"; if (typeof v !== "number") return american(v);
  if (!isFinite(v)) return ""; if (Number.isInteger(v)) return minus(Math.abs(v) >= 10000 ? comma(v) : String(v));
  const a = Math.abs(v); if (a >= 10000) return minus(comma(+v.toFixed(1)));
  if (a < 0.5 * 10 ** -d) return minus(+v.toPrecision(2) === 0 ? "0" : v.toPrecision(2));
  return minus(v.toFixed(a >= 1000 ? 1 : d));
}
const pval = p => !isNum(p) ? "" : p < 0.001 ? "<0.001" : p.toFixed(3);
const stars = p => !isNum(p) ? "" : p < 0.01 ? "***" : p < 0.05 ? "**" : p < 0.1 ? "*" : "";
const list = a => a.length < 2 ? a.join("") : a.length === 2 ? a.join(" and ") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1];


// ---------------------------------------------------------------- reading tables
const EST = /^(Coef\.|Coefficient|Estimate|Mean)$/, SE = /^(Std\. err\.|Std\. dev\.)$/;
function coefTable(t) {
  const c = t.columns, b = c.findIndex(x => EST.test(x)), s = c.findIndex(x => SE.test(x)), p = c.indexOf("p-value");
  if (b < 1 || s < 0 || c.includes("Obs.") || c.includes("n") || !t.rows.length || !t.rows.some(r => isNum(r[b]))) return null;
  const lo = c.findIndex(x => /low$/i.test(x)), hi = c.findIndex(x => /high$/i.test(x));
  return {b, s, p, lo: hi > 0 ? lo : -1, hi, stat: c.findIndex(x => /^(t|z)$/.test(x))};
}
function place(t) {
  const s = stepOf(t.title), n = stripStep(t.title);
  if (/descriptive|group descriptives/i.test(n) && s < 2) return "data";
  if (s === 1) return "pre"; if (s === 2) return "method"; if (s === 3) return "results"; if (s === 4) return "diag"; if (s === 5) return "robust";
  if (/^lag(-order)? selection|^order selection/i.test(n)) return "method";
  if (/diagnostic|assumption|variance inflation|identification checks|residual/i.test(n) && !coefTable(t)) return "diag";
  return "results";
}

// ---------------------------------------------------------------- the estimated equation, for models where it is standard
const V = (n, s) => ({v: n, s}), G = (g, s) => ({g, s}), X = t => ({t});
function equation(id, sp) {
  const xs = [].concat(sp.x || []).filter(Boolean), y = sp.y, panel = !!sp.unit, i = panel ? "it" : sp.time ? "t" : "i";
  const sum = (sub, first) => xs.length && xs.length <= 5 ? xs.flatMap((x, k) => [X(k || first ? " + " : ""), G("β", String(k + 1)), X(" "), V(x, sub)]) : [X(first ? " + " : ""), G("x", sub), X("′"), G("β")];
  if (typeof y === "string" && xs.length) {
    if (id === "ols" || id === "robreg") return [[V(y, i), X(" = "), G("α"), ...sum(i, true), X(" + "), G("ε", i)]];
    if (["pols", "pcse", "fgls"].includes(id)) return [[V(y, "it"), X(" = "), G("α"), ...sum("it", true), X(" + "), G("ε", "it")]];
    if (id === "fe") return [[V(y, "it"), X(" = "), G("α", "i"), ...(/^(yes|true|1)$/i.test(String(sp.time_effects)) ? [X(" + "), G("λ", "t")] : []), ...sum("it", true), X(" + "), G("ε", "it")]];
    if (id === "re") return [[V(y, "it"), X(" = "), G("α"), ...sum("it", true), X(" + "), G("u", "i"), X(" + "), G("ε", "it")]];
    if (id === "fd") return [[X("Δ"), V(y, "it"), X(" = "), X("Δ"), G("x", "it"), X("′"), G("β"), X(" + Δ"), G("ε", "it")]];
    if (id === "ardl" || id === "ardl_boot") return [[X("Δ"), V(y, "t"), X(" = "), G("c"), X(" + "), G("ρ"), X(" "), V(y, "t−1"), X(" + "), G("θ"), X("′"), G("x", "t−1"), X(" + "), X("Σ"), G("γ", "j"), X(" Δ"), V(y, "t−j"), X(" + "), X("Σ"), G("δ", "j"), X("′Δ"), G("x", "t−j"), X(" + "), G("ε", "t")]];
    if (id === "logit_probit") return [[X("Pr("), V(y, i), X(" = 1 | "), G("x", i), X(") = "), G("F"), X("("), G("x", i), X("′"), G("β"), X(")")]];
    if (id === "quantile") return [[G("Q", "τ"), X("("), V(y, i), X(" | "), G("x", i), X(") = "), G("x", i), X("′"), G("β"), X("("), G("τ"), X(")")]];
  }
  if (id === "var" || id === "granger_ty") return [[G("Y", "t"), X(" = "), G("c"), X(" + "), G("A", "1"), X(" "), G("Y", "t−1"), X(" + … + "), G("A", "p"), X(" "), G("Y", "t−p"), X(" + "), G("u", "t")]];
  if (id === "vecm") return [[X("Δ"), G("Y", "t"), X(" = "), G("α"), X(" "), G("β"), X("′"), G("Y", "t−1"), X(" + "), X("Σ"), G("Γ", "j"), X(" Δ"), G("Y", "t−j"), X(" + "), G("u", "t")]];
  if (id === "lp") return [[G("y", "t+h"), X(" = "), G("α", "h"), X(" + "), G("β", "h"), X(" "), G("s", "t"), X(" + "), G("γ", "h"), X("′"), G("w", "t"), X(" + "), G("ε", "t+h")]];
  return null;
}
const EQ_WORDS = {ardl: "Here Δ is the first difference, x collects the regressors and ρ is the speed of adjustment.", vecm: "Here Y collects the variables, β holds the cointegrating vectors and α the speeds of adjustment.", var: "Here Y collects the variables, p is the lag order and u is the vector of residuals.",
  lp: "The equation is estimated separately for each horizon h; s is the shock, w collects the controls and β at horizon h is the response.", fe: "Here α varies by unit and λ, when included, by period.", quantile: "Here τ is the quantile.", logit_probit: "Here F is the logistic or the normal distribution function."};

// ---------------------------------------------------------------- references for the methods a result uses
const REFS = [
  [/^diff_gmm$|^sys_gmm$/, 0, "Arellano, M., & Bond, S. (1991). Some tests of specification for panel data: Monte Carlo evidence and an application to employment equations. Review of Economic Studies, 58(2), 277–297."],
  [/^sys_gmm$/, 0, "Blundell, R., & Bond, S. (1998). Initial conditions and moment restrictions in dynamic panel data models. Journal of Econometrics, 87(1), 115–143."],
  [/^garch$|^garch_midas$|^dcc$/, 0, "Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. Journal of Econometrics, 31(3), 307–327."],
  [/^staggered$|^did$/, 0, "Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. Journal of Econometrics, 225(2), 200–230."],
  [/^scm$|^gsc$/, 0, "Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. Journal of the American Statistical Association, 105(490), 493–505."],
  [/^dml_/, 0, "Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W., & Robins, J. (2018). Double/debiased machine learning for treatment and structural parameters. The Econometrics Journal, 21(1), C1–C68."],
  [0, /ADF|Dickey/, "Dickey, D. A., & Fuller, W. A. (1979). Distribution of the estimators for autoregressive time series with a unit root. Journal of the American Statistical Association, 74(366), 427–431."],
  [0, /Driscoll/, "Driscoll, J. C., & Kraay, A. C. (1998). Consistent covariance matrix estimation with spatially dependent panel data. Review of Economics and Statistics, 80(4), 549–560."],
  [/^garch$/, /ARCH LM/, "Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. Econometrica, 50(4), 987–1007."],
  [/^ms_(reg|ar)$/, 0, "Hamilton, J. D. (1989). A new approach to the economic analysis of nonstationary time series and the business cycle. Econometrica, 57(2), 357–384."],
  [/^pthresh$/, 0, "Hansen, B. E. (1999). Threshold effects in non-dynamic panels: Estimation, testing, and inference. Journal of Econometrics, 93(2), 345–368."],
  [/^vecm$/, 0, "Johansen, S. (1991). Estimation and hypothesis testing of cointegration vectors in Gaussian vector autoregressive models. Econometrica, 59(6), 1551–1580."],
  [/^lp$|^lp_iv$|^plp$/, 0, "Jordà, Ò. (2005). Estimation and inference of impulse responses by local projections. American Economic Review, 95(1), 161–182."],
  [/^quantile$|^qr$/, 0, "Koenker, R., & Bassett, G. (1978). Regression quantiles. Econometrica, 46(1), 33–50."],
  [0, /KPSS/, "Kwiatkowski, D., Phillips, P. C. B., Schmidt, P., & Shin, Y. (1992). Testing the null hypothesis of stationarity against the alternative of a unit root. Journal of Econometrics, 54(1–3), 159–178."],
  [0, /Newey|HAC/, "Newey, W. K., & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. Econometrica, 55(3), 703–708."],
  [/^ardl(_boot)?$/, 0, "Pesaran, M. H., Shin, Y., & Smith, R. J. (2001). Bounds testing approaches to the analysis of level relationships. Journal of Applied Econometrics, 16(3), 289–326."],
  [/^pmg$/, 0, "Pesaran, M. H., Shin, Y., & Smith, R. P. (1999). Pooled mean group estimation of dynamic heterogeneous panels. Journal of the American Statistical Association, 94(446), 621–634."],
  [0, /Phillips-Perron|\bPP level/, "Phillips, P. C. B., & Perron, P. (1988). Testing for a unit root in time series regression. Biometrika, 75(2), 335–346."],
  [/^var$|^svar$/, 0, "Sims, C. A. (1980). Macroeconomics and reality. Econometrica, 48(1), 1–48."],
  [/^lasso$/, 0, "Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. Journal of the Royal Statistical Society: Series B, 58(1), 267–288."],
  [0, /Robust HC\d|HC1/, "White, H. (1980). A heteroskedasticity-consistent covariance matrix estimator and a direct test for heteroskedasticity. Econometrica, 48(4), 817–838."]
];

// ---------------------------------------------------------------- the report
const DEFAULT = {title: "", author: "", question: "", source: "", labels: {}, digits: 3, pre: true, figures: true, diag: true, robust: true, replication: true};

/* run: {out, model, spec, ops, data, example}; returns {title, author, blocks}. Block kinds: h, p, eq, table, fig, code, ref. */
function build(run, options) {
  const o = {...DEFAULT, ...options}, {out, model, spec} = run, ops = run.ops || spec.ops || [], blocks = [], hdr = Object.fromEntries((out.header || []).map(h => [h.label, String(h.value)]));
  const names = Object.keys(o.labels).filter(k => o.labels[k] && o.labels[k] !== k).sort((a, b) => b.length - a.length);
  const rx = names.length && new RegExp("(?<![\\p{L}\\p{N}_])(" + names.map(n => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")(?![\\p{L}\\p{N}_])", "gu");
  const L = s => rx ? String(s).replace(rx, m => o.labels[m]) : String(s), T = s => american(L(s)), D = o.digits, f = v => num(v, D);
  let nt = 0, nf = 0, sec = 0; const seen = {};
  const id = k => { seen[k] = (seen[k] || 0) + 1; return k + (seen[k] > 1 ? "-" + seen[k] : ""); };
  const H = t => blocks.push({k: "h", id: id("h"), text: `${++sec}. ${t}`});
  const P = (key, text) => { if (text) blocks.push({k: "p", id: id(key), text}); };
  const table = t => { nt++; blocks.push({k: "table", id: id("t"), n: nt, ...t}); return `Table ${nt}`; };

  function paper(t, foot) {      // a result table in the layout journals use
    const c = coefTable(t), title = T(stripStep(t.title)); let columns, rows, note = t.note ? T(t.note) : "";
    if (c) {
      columns = [T(t.columns[0]), "Estimate", t.columns[c.s] === "Std. dev." ? "Std. dev." : "Std. error", ...(c.p > 0 ? ["p-value"] : []), ...(c.hi > 0 ? [t.columns[c.lo].replace(/ low$/i, "").replace(/ CI$/, " confidence interval")] : [])];
      const rest = t.columns.map((_, j) => j).filter(j => j && ![c.b, c.s, c.p, c.lo, c.hi, c.stat].includes(j)); columns.push(...rest.map(j => T(t.columns[j])));
      rows = t.rows.map(r => [T(r[0]), f(r[c.b]) + (c.p > 0 ? stars(r[c.p]) : ""), f(r[c.s]), ...(c.p > 0 ? [pval(r[c.p])] : []), ...(c.hi > 0 ? [isNum(r[c.lo]) ? `[${f(r[c.lo])}, ${f(r[c.hi])}]` : ""] : []), ...rest.map(j => typeof r[j] === "number" ? f(r[j]) : T(r[j] ?? ""))]);
      if (c.p > 0) note = [note.replace(/([^.])$/, "$1."), "* p < 0.10, ** p < 0.05, *** p < 0.01."].filter(Boolean).join(" ");
    } else {
      const isP = t.columns.map(x => /(^|[^a-z])p(-value|$|:)|: p$|^p-value| p$/i.test(x)), blank = t.columns.map((_, j) => j > 0 && t.rows.every(r => r[j] == null || r[j] === "")), keep = t.columns.map((_, j) => j).filter(j => !blank[j]);
      columns = keep.map(j => T(t.columns[j])); rows = t.rows.map(r => keep.map(j => typeof r[j] === "number" ? (isP[j] && r[j] >= 0 && r[j] <= 1 ? pval(r[j]) : f(r[j])) : T(r[j] ?? "")));
    }
    return {title, columns, rows, note, foot: foot || []};
  }
  const groups = {data: [], pre: [], method: [], results: [], diag: [], robust: []};
  out.tables.filter(t => t.rows.length).forEach(t => groups[place(t)].push(t));

  // 1 question, in the author's words
  if (o.question.trim()) { H("Question"); P("question", o.question.trim()); }

  // 2 data
  H("Data");
  const y = hdr["Dependent variable"] || hdr.Outcome, n = (hdr["Observations used"] || (out.nobs || 0).toLocaleString("en-US"));
  if (!(model.nodata && !run.data)) P("data", [`The estimation uses ${n} observations${hdr.Sample ? ` from ${hdr.Sample}` : ""}${hdr["Units in data"] ? ` on ${hdr["Units in data"]} units` : ""}.`, y ? `The dependent variable is ${L(y)}.` : "",
    o.source.trim() ? `Source: ${o.source.trim().replace(/\.$/, "")}.` : ""].filter(Boolean).join(" "));
  if (run.example) P("example", `The file ${run.data} is an example dataset of Open Econometric Systems.`);
  const did = ops.map(q => { const vs = list([].concat(q.vars || q.var || []).map(L)); return {lag: `lags ${[].concat(q.lags || []).join(", ")} of ${vs}`, diff: `first differences of ${vs}`, log: `natural logarithms of ${vs}`, growth: `growth rates (percent) of ${vs}`, demean: `${vs} minus the period mean`, sample: `a sample restricted${q.start ? " from " + q.start : ""}${q.end ? " to " + q.end : ""}`}[q.op || q.kind]; }).filter(x => x && !/of $/.test(x));
  if (did.length) P("ops", `Before estimation the following were prepared: ${list(did)}.`);
  if (groups.data.length) { const a = groups.data.map(t => table(paper(t))); blocks.splice(blocks.length - a.length, 0, {k: "p", id: id("desc"), text: `${list(a)} ${a.length > 1 ? "describe" : "describes"} the ${groups.data.some(t => /group/i.test(t.title)) ? "data" : "variables"}.`}); }
  if (o.pre && groups.pre.length) {
    const at = blocks.length, a = groups.pre.map(t => table(paper(t)));
    blocks.splice(at, 0, {k: "p", id: id("pre"), text: `${list(a)} ${a.length > 1 ? "report" : "reports"} the tests made before estimation.`});
  }

  // 3 method
  H("Method");
  const eq = equation(model.id, spec), named = model.name.replace(/ with diagnostics$/, "");
  P("method", `The model is ${/^[A-Z][a-z]+ |^[A-Z][a-z]+$/.test(named) && !/^(Bayes|Markov|Cox|Fama|Gaussian|Poisson|Hausman|Heckman|Johansen|Mundlak|Pareto|Phillips|Taylor|Kaplan|Mann|Wilcoxon|Kruskal|Friedman|Kendall|Nelson|Newton|Oaxaca|Almost|Lee|Manski|Kalman|Malmquist|Granger)/.test(named) ? named.charAt(0).toLowerCase() + named.slice(1) : named}${hdr["Standard errors"] ? `, with ${(e => /^clustered/i.test(e) ? "standard errors " + e : e + " standard errors")(hdr["Standard errors"].replace(/^(?!Newey|Driscoll|Huber|White|Conley|Efron|Hansen|Bartlett)([A-Z])(?=[a-z])/, m => m.toLowerCase()))}` : ""}.${eq ? " The estimated equation is" : ""}`);
  if (eq) { eq.forEach(e => blocks.push({k: "eq", id: id("eq"), tokens: e.map(t => t.v ? {...t, v: L(t.v)} : t)})); P("eqwords", EQ_WORDS[model.id.replace("ardl_boot", "ardl").replace("granger_ty", "var")]); }
  const skip = /^(Model|Group|Dependent variable|Outcome|Observations used|Sample|Units in data|Standard errors|Time variable|Unit identifier)$/, set = (out.header || []).filter(h => !skip.test(h.label) && String(h.value).trim());
  if (set.length) { const at = blocks.length, a = table({title: "Settings of the estimation", columns: ["Setting", "Value"], rows: set.map(h => [T(h.label), T(h.value)]), note: "", foot: [], text: true}); blocks.splice(at, 0, {k: "p", id: id("settings"), text: `${a} lists the settings.`}); }
  groups.method.forEach(t => table(paper(t)));

  // 4 results
  H("Results");
  const main = groups.results.find(t => { const c = coefTable(t); return c && c.p > 0 && /^(Variable|Coefficient|Parameter)$/.test(t.columns[0]); });
  const fit = (out.summary || []).filter(s => s.value != null && s.value !== "").map(s => [T(s.label), typeof s.value === "number" ? (/p[- ]?value|^prob|\bp\b/i.test(s.label) && s.value >= 0 && s.value <= 1 ? pval(s.value) : f(s.value)) : T(s.value)]);
  let fitDone = !fit.length; const at = blocks.length, a4 = [];
  if (!main && fit.length) { a4.push(table({title: "Main quantities", columns: ["Quantity", "Value"], rows: fit, note: "", foot: [], text: true})); fitDone = true; }
  groups.results.forEach(t => { a4.push(table(paper(t, t === main && !fitDone ? fit : []))); if (t === main) fitDone = true; });
  if (a4.length) blocks.splice(at, 0, {k: "p", id: id("lead"), text: a4.length === 1 ? `${a4[0]} reports the results.` : `${a4.length === 2 ? a4.join(" and ") : a4[0] + " to " + a4[a4.length - 1]} report the results.`});
  if (o.figures && out.charts.length + (out.forest ? 1 : 0)) {
    const figs = [...(out.forest ? [{title: "Forest plot"}] : []), ...out.charts.filter(c => c.series.some(s => s.y.some(isNum)) || c.band)], from = nf + 1;
    figs.forEach((c, i) => { nf++; blocks.push({k: "fig", id: id("f"), n: nf, index: i, title: T(c.title)}); });
    if (figs.length) blocks.splice(blocks.length - figs.length, 0, {k: "p", id: id("figs"), text: figs.length === 1 ? `Figure ${from} plots the results.` : `Figures ${from} ${figs.length === 2 ? "and" : "to"} ${nf} plot the results.`});
  }

  // 5 diagnostics and robustness
  if (o.diag && groups.diag.length) { H("Diagnostics"); const p = blocks.length, a = groups.diag.map(t => table(paper(t))); blocks.splice(p, 0, {k: "p", id: id("diag"), text: `${list(a)} ${a.length > 1 ? "report" : "reports"} the checks of the estimated model.`}); }
  if (o.robust && groups.robust.length) {
    H("Robustness"); const p = blocks.length, a = groups.robust.map(t => table(paper(t)));
    blocks.splice(p, 0, {k: "p", id: id("robust"), text: `${list(a)} ${a.length > 1 ? "repeat" : "repeats"} the estimation with other choices.`});
  }
  if (o.replication) {
    H("Replication"); P("rep", `Estimates, tables and figures were produced with Open Econometric Systems, engine version ${out.engine}, at https://tuhingm.github.io/almamun/oes/. The call below repeats the estimation with the data file ${run.data ? run.data : "used here"}.`);
    blocks.push({k: "code", id: id("code"), text: `import oes_engine\nresult = oes_engine.run("${model.id}", ${run.data ? `open("${run.data}").read()` : '""'},\n    ${py({...Object.fromEntries(Object.entries(spec).filter(([k]) => k !== "ops")), ...(ops.length ? {ops} : {})})})`});
  }
  const text = [out.log || "", JSON.stringify(out.tables.map(t => [t.title, t.columns, t.note])), hdr["Standard errors"] || ""].join(" ");
  const refs = REFS.filter(r => (r[0] && r[0].test(model.id)) || (r[1] && r[1].test(text))).map(r => r[2]);
  refs.push("Al Mamun, T. G. M. (2026). Open Econometric Systems (OES): Reference manual, version 1.4 (OES Technical Documentation 1). Open Econometric Systems.");
  blocks.push({k: "h", id: "h-ref", text: "References"}); refs.sort().forEach(r => blocks.push({k: "ref", id: id("ref"), text: r}));
  return {title: o.title.trim() || L(american(out.title)), author: o.author.trim(), blocks};
}
function py(v) { return v === null || v === undefined ? "None" : v === true ? "True" : v === false ? "False" : Array.isArray(v) ? "[" + v.map(py).join(", ") + "]" : typeof v === "object" ? "{" + Object.entries(v).map(([k, x]) => JSON.stringify(k) + ": " + py(x)).join(", ") + "}" : JSON.stringify(v); }

// ---------------------------------------------------------------- HTML (preview and print)
const eqHTML = ts => ts.map(t => t.t !== undefined ? esc(t.t) : `<i>${esc(t.v || t.g)}</i>${t.s ? `<sub>${esc(t.s)}</sub>` : ""}`).join("");
function html(doc, fig, edit) {
  const e = edit ? ' contenteditable="true" spellcheck="true"' : "";
  return `<h1>${esc(doc.title)}</h1>${doc.author ? `<p class="by">${esc(doc.author)}</p>` : ""}` + doc.blocks.map(b => {
    if (b.k === "h") return `<h2>${esc(b.text)}</h2>`;
    if (b.k === "p") return `<p data-id="${b.id}"${e}>${esc(b.text)}</p>`;
    if (b.k === "eq") return `<p class="eq">${eqHTML(b.tokens)}</p>`;
    if (b.k === "ref") return `<p class="ref">${esc(b.text)}</p>`;
    if (b.k === "code") return `<pre>${esc(b.text)}</pre>`;
    if (b.k === "fig") return `<figure>${fig(b)}<figcaption>Figure ${b.n}. ${esc(b.title)}</figcaption></figure>`;
    return `<div class="tb"><p class="cap">Table ${b.n}. ${esc(b.title)}</p><div class="tw"><table class="${b.text ? "txt" : ""}"><thead><tr>${b.columns.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${b.rows.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}${b.foot.map((r, i) => `<tr${i ? "" : ' class="rule"'}><td>${esc(r[0])}</td><td>${esc(r[1])}</td>${"<td></td>".repeat(Math.max(0, b.columns.length - 2))}</tr>`).join("")}</tbody></table></div>${b.note ? `<p class="nt">Note: ${esc(b.note)}</p>` : ""}</div>`;
  }).join("\n");
}

// ---------------------------------------------------------------- LaTeX
const GREEK = {α: "\\alpha", β: "\\beta", γ: "\\gamma", δ: "\\delta", ε: "\\varepsilon", θ: "\\theta", λ: "\\lambda", ρ: "\\rho", τ: "\\tau", Γ: "\\Gamma", σ: "\\sigma", μ: "\\mu", ω: "\\omega", φ: "\\phi", χ: "\\chi", η: "\\eta", κ: "\\kappa", π: "\\pi", ψ: "\\psi", ν: "\\nu", ξ: "\\xi", ζ: "\\zeta", Δ: "\\Delta", Σ: "\\sum", Φ: "\\Phi", Π: "\\Pi", Ω: "\\Omega", Λ: "\\Lambda", Θ: "\\Theta", Ψ: "\\Psi"};
const SYM = {"\\": "\\textbackslash{}", "~": "\\textasciitilde{}", "^": "\\textasciicircum{}", "<": "$<$", ">": "$>$", "|": "$|$", "−": "$-$", "–": "--", "—": "---", "×": "$\\times$", "≤": "$\\le$", "≥": "$\\ge$", "≠": "$\\neq$", "≈": "$\\approx$", "±": "$\\pm$", "→": "$\\rightarrow$", "←": "$\\leftarrow$", "²": "$^2$", "³": "$^3$", "′": "$'$", "∞": "$\\infty$", "·": "$\\cdot$", "…": "\\ldots{}", "“": "``", "”": "''", "’": "'", "‘": "`", "√": "$\\surd$", "∈": "$\\in$", "∑": "$\\sum$", "∆": "$\\Delta$", "Σ": "$\\Sigma$", "ˆ": "\\textasciicircum{}", "\u00a0": "~", "₀": "$_0$", "₁": "$_1$", "₂": "$_2$", "₃": "$_3$", "½": "1/2", "½": "1/2", "†": "\\dag{}", "✓": "yes", "✗": "no", "Ò": "\\`O"};
const tex = s => String(s).replace(/[&%$#_{}]/g, "\\$&").replace(/\\(?![&%$#_{}])/g, SYM["\\"]).replace(/[~^<>|]|[^\x00-\x7f]/g, c => SYM[c] || (GREEK[c] ? `$${GREEK[c]}$` : c)).replace(/\*{1,3}$/, m => `$^{${m}}$`);
const texMath = s => String(s).split("").map(c => GREEK[c] ? GREEK[c] + " " : ({"−": "-", "′": "'", "…": "\\cdots "}[c] || c)).join("");
function texDoc(doc, figs) {
  const eq = ts => ts.map(t => t.t !== undefined ? (/[a-z]{2,}/i.test(t.t) ? `\\text{${t.t.replace(/[Δ′]/g, "")}}` : texMath(t.t)) : (t.v ? `\\text{${tex(t.v)}}` : texMath(t.g)) + (t.s ? `_{${texMath(t.s)}}` : "")).join("");
  const body = doc.blocks.map(b => {
    if (b.k === "h") return b.text === "References" ? "\\section*{References}" : `\\section{${tex(b.text.replace(/^\d+\. /, ""))}}`;
    if (b.k === "p") return tex(b.text) + "\n";
    if (b.k === "eq") {
      let len = 0; const parts = [[]]; b.tokens.forEach(t => { const n = (t.t || t.v || t.g).length + (t.s ? 1 : 0); if (/^ \+ /.test(t.t || "") && len > 45) { parts.push([]); len = 0; } parts[parts.length - 1].push(t); len += n; });
      return parts.length === 1 ? `\\begin{equation}\n${eq(b.tokens)}\n\\end{equation}` : `\\begin{equation}\n\\begin{split}\n${parts.map((x, i) => i ? "&\\quad " + eq(x) : eq(x).replace("=", "&=")).join(" \\\\\n")}\n\\end{split}\n\\end{equation}`;
    }
    if (b.k === "ref") return `\\noindent\\hangindent=1.5em ${tex(b.text)}\\par\\smallskip`;
    if (b.k === "code") return `\\begin{Verbatim}[breaklines=true,breakanywhere=true,fontsize=\\small]\n${b.text}\n\\end{Verbatim}`;
    if (b.k === "fig") return figs[b.index] ? `\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=0.8\\linewidth]{figures/figure${b.n}.png}\n\\caption{${tex(b.title)}}\n\\end{figure}` : "";
    const row = r => r.map(tex).map(c => /^\s*\[/.test(c) ? "{}" + c : c).join(" & ") + " \\\\", w = b.columns.length;
    const wide = b.columns.map((_, j) => Math.max(...b.rows.map(r => String(r[j] ?? "").length))), total = wide.reduce((a, c) => a + Math.max(c, 8), 0);
    const spec = b.columns.map((_, j) => wide[j] > (total > 80 ? 24 : 44) ? `>{\\raggedright\\arraybackslash}p{${Math.min(j ? 0.5 : 0.34, wide[j] / Math.max(total, 95)).toFixed(3)}\\linewidth}` : j && !b.text ? "r" : "l").join("");
    const top = b.columns.map((h, j) => { const lines = [], lim = Math.max(12, Math.min(wide[j], 24)); String(h).split(/\s+/).forEach(x => { const l = lines[lines.length - 1]; l !== undefined && (l + " " + x).length <= lim ? lines[lines.length - 1] = l + " " + x : lines.push(x); }); return lines.length > 1 ? `\\makecell[b${j ? "r" : "l"}]{${lines.map(tex).join(" \\\\ ")}}` : tex(h); }).join(" & ") + " \\\\";
    const inner = `\\begin{tabular}{${spec}}\n\\toprule\n${top}\n\\midrule\n${b.rows.map(row).join("\n")}${b.foot.length ? "\n\\midrule\n" + b.foot.map(r => row([r[0], r[1], ...Array(Math.max(0, w - 2)).fill("")])).join("\n") : ""}\n\\bottomrule\n\\end{tabular}`;
    return `\\begin{table}[htbp]\n\\centering\n\\caption{${tex(b.title)}}\n\\begin{adjustbox}{max width=\\linewidth,max totalheight=0.82\\textheight}\n${inner}\n\\end{adjustbox}${b.note ? `\n\n\\smallskip\n\\begin{minipage}{\\linewidth}\\footnotesize Note: ${tex(b.note)}\\end{minipage}` : ""}\n\\end{table}`;
  }).join("\n\n");
  return `\\documentclass[12pt]{article}\n\\usepackage[T1]{fontenc}\n\\usepackage[utf8]{inputenc}\n\\usepackage{amsmath,amssymb,array,makecell,booktabs,graphicx,adjustbox,fvextra}\n\\usepackage[margin=1in]{geometry}\n\\usepackage[hidelinks]{hyperref}\n\\setcounter{topnumber}{4}\\setcounter{totalnumber}{6}\\renewcommand{\\topfraction}{0.9}\\renewcommand{\\floatpagefraction}{0.75}\n\n\\title{${tex(doc.title)}}\n\\author{${tex(doc.author)}}\n\\date{\\today}\n\n\\begin{document}\n\\maketitle\n\n${body}\n\n\\end{document}\n`;
}

// ---------------------------------------------------------------- ZIP (stored) and Word
const enc = new TextEncoder(); let CRC;
function crc(b) { if (!CRC) CRC = Array.from({length: 256}, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; }); let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
function zip(files) {        // [[name, string | Uint8Array]]
  const parts = [], dir = []; let at = 0; const now = new Date(), time = now.getHours() << 11 | now.getMinutes() << 5, date = (now.getFullYear() - 1980) << 9 | (now.getMonth() + 1) << 5 | now.getDate();
  for (const [name, data] of files) {
    const n = enc.encode(name), d = typeof data === "string" ? enc.encode(data) : data, c = crc(d), h = new DataView(new ArrayBuffer(30)), e = new DataView(new ArrayBuffer(46));
    [[0, 0x04034b50, 4], [4, 20, 2], [6, 0x800, 2], [10, time, 2], [12, date, 2], [14, c, 4], [18, d.length, 4], [22, d.length, 4], [26, n.length, 2]].forEach(([o, v, s]) => s === 4 ? h.setUint32(o, v, true) : h.setUint16(o, v, true));
    [[0, 0x02014b50, 4], [4, 20, 2], [6, 20, 2], [8, 0x800, 2], [12, time, 2], [14, date, 2], [16, c, 4], [20, d.length, 4], [24, d.length, 4], [28, n.length, 2], [42, at, 4]].forEach(([o, v, s]) => s === 4 ? e.setUint32(o, v, true) : e.setUint16(o, v, true));
    parts.push(new Uint8Array(h.buffer), n, d); dir.push(new Uint8Array(e.buffer), n); at += 30 + n.length + d.length;
  }
  const size = dir.reduce((s, x) => s + x.length, 0), end = new DataView(new ArrayBuffer(22)); end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, size, true); end.setUint32(16, at, true);
  const all = [...parts, ...dir, new Uint8Array(end.buffer)], out = new Uint8Array(all.reduce((s, x) => s + x.length, 0)); let o = 0; all.forEach(x => { out.set(x, o); o += x.length; }); return out;
}
const xml = s => esc(String(s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "")).replace(/&#39;/g, "'");
function docx(doc, figs) {      // figs[index] = {png: Uint8Array, w, h}
  const R = (t, pr = "") => `<w:r>${pr ? `<w:rPr>${pr}</w:rPr>` : ""}<w:t xml:space="preserve">${xml(t)}</w:t></w:r>`, Pp = (style, runs, pr = "") => `<w:p><w:pPr><w:pStyle w:val="${style}"/>${pr}</w:pPr>${runs}</w:p>`;
  const media = [], WIDTH = 9360, line = (s, z) => `<w:${s} w:val="single" w:sz="${z}" w:space="0" w:color="000000"/>`;
  const cell = (t, w, o = {}) => `<w:tc><w:tcPr><w:tcW w:w="${w}" w:type="dxa"/>${o.top || o.bottom ? `<w:tcBorders>${o.top ? line("top", o.top) : ""}${o.bottom ? line("bottom", o.bottom) : ""}</w:tcBorders>` : ""}</w:tcPr>${Pp("TableText", R(t, (o.bold ? "<w:b/>" : "") + (o.size ? `<w:sz w:val="${o.size}"/>` : "")), o.right ? '<w:jc w:val="right"/>' : "")}</w:tc>`;
  const body = doc.blocks.map(b => {
    if (b.k === "h") return Pp("Heading1", R(b.text));
    if (b.k === "p") return Pp("BodyText", R(b.text));
    if (b.k === "ref") return Pp("Reference", R(b.text));
    if (b.k === "code") return b.text.split("\n").map(l => Pp("Code", R(l))).join("");
    if (b.k === "eq") return Pp("Equation", b.tokens.map(t => t.t !== undefined ? R(t.t) : R(t.v || t.g, "<w:i/>") + (t.s ? R(t.s, '<w:i/><w:vertAlign w:val="subscript"/>') : "")).join(""));
    if (b.k === "fig") {
      const f = figs[b.index]; if (!f) return ""; media.push(f); const n = media.length, cx = Math.round(5.2 * 914400), cy = Math.round(cx * f.h / f.w);
      return Pp("Figure", `<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${cx}" cy="${cy}"/><wp:docPr id="${n}" name="Figure ${b.n}" descr="${xml(b.title)}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="${n}" name="figure${n}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rImg${n}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${cx}" cy="${cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>`) + Pp("Caption", R(`Figure ${b.n}. ${b.title}`), '<w:jc w:val="center"/><w:spacing w:before="40" w:after="240"/>');
    }
    const k = b.columns.length, all = [b.columns, ...b.rows, ...b.foot], len = b.columns.map((h, j) => Math.min(j ? 26 : 34, Math.max(6, ...h.split(/[\s]+/).map(w => w.length + 4), ...all.map((r, i) => i ? String(r[j] ?? "").length : Math.ceil(h.length / 2))))), tot = len.reduce((a, c) => a + c, 0), ws = len.map(l => Math.floor(WIDTH * l / tot)), size = k > 7 || tot > 105 ? 16 : k > 5 || tot > 85 ? 17 : 0;
    const right = j => j > 0 && !b.text && b.rows.every(r => String(r[j] ?? "").length < 30), tr = (r, o = {}, head) => `<w:tr><w:trPr><w:cantSplit/>${head ? "<w:tblHeader/>" : ""}</w:trPr>${b.columns.map((_, j) => cell(r[j] ?? "", ws[j], {...o, size, right: right(j)})).join("")}</w:tr>`;
    const rows = [...b.rows.map(r => [r, {}]), ...b.foot.map((r, i) => [r, i ? {} : {top: 4}])]; rows[rows.length - 1][1] = {...rows[rows.length - 1][1], bottom: 8};
    return Pp("Caption", R(`Table ${b.n}. ${b.title}`), "<w:keepNext/>") + `<w:tbl><w:tblPr><w:tblW w:w="${WIDTH}" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>${ws.map(w => `<w:gridCol w:w="${w}"/>`).join("")}</w:tblGrid>${tr(b.columns, {top: 8, bottom: 4, bold: true}, true)}${rows.map(([r, o]) => tr(r, o)).join("")}</w:tbl>` + Pp("TableNote", b.note ? R("Note: " + b.note) : "");
  }).join("");
  const style = (id, name, ppr, rpr, based = "Normal") => `<w:style w:type="paragraph" w:styleId="${id}"${/^(Title|Heading1|Caption|BodyText)$/.test(id) ? "" : ' w:customStyle="1"'}><w:name w:val="${name}"/><w:basedOn w:val="${based}"/><w:qFormat/><w:pPr>${ppr}</w:pPr><w:rPr>${rpr}</w:rPr></w:style>`;
  const styles = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault><w:pPrDefault/></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>` +
    style("Title", "Title", '<w:spacing w:before="0" w:after="160"/><w:jc w:val="center"/>', '<w:b/><w:sz w:val="34"/>') + style("Author", "Author", '<w:spacing w:after="360"/><w:jc w:val="center"/>', "") + style("Heading1", "heading 1", '<w:keepNext/><w:spacing w:before="320" w:after="120"/><w:outlineLvl w:val="0"/>', '<w:b/><w:sz w:val="28"/>') +
    style("BodyText", "Body Text", '<w:spacing w:after="140" w:line="300" w:lineRule="auto"/>', "") + style("Equation", "Equation", '<w:spacing w:before="80" w:after="180"/><w:jc w:val="center"/>', "") + style("Caption", "caption", '<w:spacing w:before="200" w:after="80"/>', '<w:b/><w:sz w:val="21"/>') + style("TableText", "Table Text", '<w:spacing w:before="20" w:after="20"/>', '<w:sz w:val="19"/>') +
    style("TableNote", "Table Note", '<w:spacing w:before="60" w:after="240"/>', '<w:sz w:val="18"/>') + style("Figure", "Figure", '<w:keepNext/><w:spacing w:before="160"/><w:jc w:val="center"/>', "") + style("Code", "Code", '<w:spacing w:after="0"/>', '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:sz w:val="18"/>') + style("Reference", "Reference", '<w:spacing w:after="100"/><w:ind w:left="480" w:hanging="480"/>', "") + "</w:styles>";
  const NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"', head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
  return zip([["[Content_Types].xml", `${head}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>`],
    ["_rels/.rels", `${head}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="${REL}/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>`],
    ["docProps/core.xml", `${head}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>${xml(doc.title)}</dc:title><dc:creator>${xml(doc.author)}</dc:creator></cp:coreProperties>`],
    ["word/document.xml", `${head}<w:document ${NS}><w:body>${Pp("Title", R(doc.title))}${doc.author ? Pp("Author", R(doc.author)) : ""}${body}<w:sectPr><w:footerReference w:type="default" r:id="rFoot"/><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr></w:body></w:document>`],
    ["word/footer1.xml", `${head}<w:ftr ${NS}><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>`],
    ["word/styles.xml", styles], ["word/_rels/document.xml.rels", `${head}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rSty" Type="${REL}/styles" Target="styles.xml"/><Relationship Id="rFoot" Type="${REL}/footer" Target="footer1.xml"/>${media.map((_, i) => `<Relationship Id="rImg${i + 1}" Type="${REL}/image" Target="media/figure${i + 1}.png"/>`).join("")}</Relationships>`],
    ...media.map((f, i) => [`word/media/figure${i + 1}.png`, f.png])]);
}
root.OESReport = {build, html, tex: texDoc, docx, zip, DEFAULT};
})(typeof window === "undefined" ? globalThis : window);
