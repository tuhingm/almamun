/* Designed and implemented by Dr Tuhin Al Mamun. OES paper report. Turns a result into a draft in the order of an empirical paper: data, method, results, diagnostics,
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

// ---------------------------------------------------------------- references for the methods a result uses: [model ids, words in tables or tests, reference]
const REFS = [
  [/^diff_gmm$|^sys_gmm$/, 0, "Arellano, M., & Bond, S. (1991). Some tests of specification for panel data: Monte Carlo evidence and an application to employment equations. Review of Economic Studies, 58(2), 277–297."],
  [/^sys_gmm$/, 0, "Blundell, R., & Bond, S. (1998). Initial conditions and moment restrictions in dynamic panel data models. Journal of Econometrics, 87(1), 115–143."],
  [/^(fe|re|fd|pols)$/, 0, "Wooldridge, J. M. (2010). Econometric analysis of cross section and panel data (2nd ed.). MIT Press."],
  [/^cre$/, /Mundlak/, "Mundlak, Y. (1978). On the pooling of time series and cross section data. Econometrica, 46(1), 69–85."],
  [/^pcse$/, 0, "Beck, N., & Katz, J. N. (1995). What to do (and not to do) with time-series cross-section data. American Political Science Review, 89(3), 634–647."],
  [/^garch$|^garch_midas$|^dcc$/, 0, "Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. Journal of Econometrics, 31(3), 307–327."],
  [/^staggered$|^did$/, 0, "Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. Journal of Econometrics, 225(2), 200–230."],
  [/^scm$|^gsc$/, 0, "Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. Journal of the American Statistical Association, 105(490), 493–505."],
  [/^dml_/, 0, "Chernozhukov, V., Chetverikov, D., Demirer, M., Duflo, E., Hansen, C., Newey, W., & Robins, J. (2018). Double/debiased machine learning for treatment and structural parameters. The Econometrics Journal, 21(1), C1–C68."],
  [/^x11$/, 0, "Findley, D. F., Monsell, B. C., Bell, W. R., Otto, M. C., & Chen, B.-C. (1998). New capabilities and methods of the X-12-ARIMA seasonal-adjustment program. Journal of Business & Economic Statistics, 16(2), 127–152."],
  [/^x11$/, 0, "Ladiray, D., & Quenneville, B. (2001). Seasonal adjustment with the X-11 method. Springer."],
  [/^figarch$/, 0, "Baillie, R. T., Bollerslev, T., & Mikkelsen, H. O. (1996). Fractionally integrated generalized autoregressive conditional heteroskedasticity. Journal of Econometrics, 74(1), 3–30."],
  [/^prophet$/, 0, "Taylor, S. J., & Letham, B. (2018). Forecasting at scale. The American Statistician, 72(1), 37–45."],
  [/^varsel$|^saturation$/, 0, "Pretis, F., Reade, J. J., & Sucarrat, G. (2018). Automated general-to-specific (GETS) regression modeling and indicator saturation for outliers and structural breaks. Journal of Statistical Software, 86(3), 1–44."],
  [/^saturation$/, 0, "Castle, J. L., Doornik, J. A., Hendry, D. F., & Pretis, F. (2015). Detecting location shifts during model selection by step-indicator saturation. Econometrics, 3(2), 240–264."],
  [/^saturation$/, 0, "Hendry, D. F., Johansen, S., & Santos, C. (2008). Automatic selection of indicators in a fully saturated regression. Computational Statistics, 23(2), 317–335."],
  [/^heckman$/, 0, "Heckman, J. J. (1979). Sample selection bias as a specification error. Econometrica, 47(1), 153–161."],
  [/^stat_cox$/, 0, "Cox, D. R. (1972). Regression models and life-tables. Journal of the Royal Statistical Society: Series B, 34(2), 187–220."],
  [/^iv_gmm$/, /Hansen J/, "Hansen, L. P. (1982). Large sample properties of generalized method of moments estimators. Econometrica, 50(4), 1029–1054."],
  [/^granger_ty$/, /Toda-Yamamoto/, "Toda, H. Y., & Yamamoto, T. (1995). Statistical inference in vector autoregressions with possibly integrated processes. Journal of Econometrics, 66(1–2), 225–250."],
  [0, /ADF|Dickey/, "Dickey, D. A., & Fuller, W. A. (1979). Distribution of the estimators for autoregressive time series with a unit root. Journal of the American Statistical Association, 74(366), 427–431."],
  [0, /Driscoll/, "Driscoll, J. C., & Kraay, A. C. (1998). Consistent covariance matrix estimation with spatially dependent panel data. Review of Economics and Statistics, 80(4), 549–560."],
  [/^garch$/, /ARCH LM|ARCH \(/, "Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. Econometrica, 50(4), 987–1007."],
  [/^ms_(reg|ar)$/, 0, "Hamilton, J. D. (1989). A new approach to the economic analysis of nonstationary time series and the business cycle. Econometrica, 57(2), 357–384."],
  [/^pthresh$/, 0, "Hansen, B. E. (1999). Threshold effects in non-dynamic panels: Estimation, testing, and inference. Journal of Econometrics, 93(2), 345–368."],
  [/^vecm$/, 0, "Johansen, S. (1991). Estimation and hypothesis testing of cointegration vectors in Gaussian vector autoregressive models. Econometrica, 59(6), 1551–1580."],
  [/^lp$|^lp_iv$|^plp$/, 0, "Jordà, Ò. (2005). Estimation and inference of impulse responses by local projections. American Economic Review, 95(1), 161–182."],
  [/^quantile$|^qr$/, 0, "Koenker, R., & Bassett, G. (1978). Regression quantiles. Econometrica, 46(1), 33–50."],
  [0, /KPSS/, "Kwiatkowski, D., Phillips, P. C. B., Schmidt, P., & Shin, Y. (1992). Testing the null hypothesis of stationarity against the alternative of a unit root. Journal of Econometrics, 54(1–3), 159–178."],
  [0, /Newey|HAC/, "Newey, W. K., & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. Econometrica, 55(3), 703–708."],
  [/^ardl(_boot)?$/, 0, "Pesaran, M. H., Shin, Y., & Smith, R. J. (2001). Bounds testing approaches to the analysis of level relationships. Journal of Applied Econometrics, 16(3), 289–326."],
  [/^pmg$/, 0, "Pesaran, M. H., Shin, Y., & Smith, R. P. (1999). Pooled mean group estimation of dynamic heterogeneous panels. Journal of the American Statistical Association, 94(446), 621–634."],
  [0, /Pesaran CD/, "Pesaran, M. H. (2004). General diagnostic tests for cross section dependence in panels (Cambridge Working Papers in Economics No. 0435). University of Cambridge."],
  [0, /CIPS/, "Pesaran, M. H. (2007). A simple panel unit root test in the presence of cross-section dependence. Journal of Applied Econometrics, 22(2), 265–312."],
  [0, /Phillips-Perron|\bPP level/, "Phillips, P. C. B., & Perron, P. (1988). Testing for a unit root in time series regression. Biometrika, 75(2), 335–346."],
  [/^var$|^svar$/, 0, "Sims, C. A. (1980). Macroeconomics and reality. Econometrica, 48(1), 1–48."],
  [/^lasso$/, 0, "Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. Journal of the Royal Statistical Society: Series B, 58(1), 267–288."],
  [0, /Granger/, "Granger, C. W. J. (1969). Investigating causal relations by econometric models and cross-spectral methods. Econometrica, 37(3), 424–438."],
  [0, /Breusch-Pagan/, "Breusch, T. S., & Pagan, A. R. (1979). A simple test for heteroscedasticity and random coefficient variation. Econometrica, 47(5), 1287–1294."],
  [0, /Jarque-Bera/, "Jarque, C. M., & Bera, A. K. (1987). A test for normality of observations and regression residuals. International Statistical Review, 55(2), 163–172."],
  [0, /Ljung-Box/, "Ljung, G. M., & Box, G. E. P. (1978). On a measure of lack of fit in time series models. Biometrika, 65(2), 297–303."],
  [0, /RESET/, "Ramsey, J. B. (1969). Tests for specification errors in classical linear least-squares regression analysis. Journal of the Royal Statistical Society: Series B, 31(2), 350–371."],
  [0, /Robust HC\d|HC1|White \(/, "White, H. (1980). A heteroskedasticity-consistent covariance matrix estimator and a direct test for heteroskedasticity. Econometrica, 48(4), 817–838."]
];
const OES_REF = "Al Mamun, T. G. M. (2026). Open Econometric Systems (OES): Reference manual, version 1.4 (OES Technical Documentation 1). Open Econometric Systems. https://tuhingm.github.io/almamun/oes/";
function cite(ref) {       // "Arellano and Bond (1991)", "Pesaran et al. (2001)"
  const [, who, year] = /^(.*?) \((\d{4})\)/.exec(ref), a = [...who.matchAll(/(?:^|, (?:& )?)([^,]+), (?=\p{Lu}\.)/gu)].map(m => m[1].replace(/^& /, ""));
  return `${a.length > 2 ? a[0] + " et al." : a.join(" and ")} (${year})`;
}

// ---------------------------------------------------------------- sentences. They state numbers and test decisions, never what a result means
const PROPER = /^(Bayes|Markov|Cox|Fama|Gaussian|Poisson|Hausman|Heckman|Johansen|Mundlak|Pareto|Phillips|Taylor|Kaplan|Mann|Wilcoxon|Kruskal|Friedman|Kendall|Nelson|Newton|Oaxaca|Almost|Lee|Manski|Kalman|Malmquist|Granger|Newey|Driscoll|Huber|White|Conley|Efron|Hansen|Bartlett|Pesaran|Wooldridge|Breusch|Durbin|Ljung|Jarque|Ramsey|Shapiro|Toda|Dunn|Diebold|Mardia|Rotemberg|Engle|Pedroni|Kao|Westerlund|Holm|Bonferroni|Benjamini|Geweke|Cholesky|Minnesota|Monte|Student|Gini|Lorenz|Swamy|Levene|Welch|Shapley|Sobel|Hodrick|Hamilton|Baxter|Epanechnikov|Tukey|Box|Fisher|Pearson|Spearman|DerSimonian|Paule|Wald|Gibbs|Egger|Cochran|Begg|Metropolis|Laplace|Gumbel|Clayton|Frank|Weibull|Gompertz|Cobb|Dickey|Zellner|Nickell|Arellano|Blundell|Sargan|Kleibergen|Cragg|Stock|Anderson|Akaike|Hill|Euler|Lagrange|Nash|Bai|Fourier|Zivot|Goodman|Callaway|Sun|Borusyak|Mincer|Christoffersen|Kupiec|Litterman|Hosking|Brown|Moran|Theil|Mahalanobis|Nadaraya|Horn|Kolmogorov|Greenhouse|Huynh|Mauchly|Bland|January|February|March|April|May|June|July|August|September|October|November|December|Korea|European|American|Okun|Nelder|Gregory|Bohn|Kuhn|Riccati|Enders|Ackerberg|Dumitrescu|Fine-Gray|Wilks|Marshallian|California|[A-Z][a-z]+[A-Z])/;
const lc = s => /^[A-Z][a-z]/.test(s) && !PROPER.test(s) || /^A [a-z]/.test(s) ? s.charAt(0).toLowerCase() + s.slice(1) : s;
const plain = s => String(s || "").split(/(?<=\.)\s+/).filter(x => !/\bcalls? for\b|\bprefer\b|\bconsider\b|\bshould\b|\bmust\b|\bthe guide\b|\byou\b|\bsuggests?\b|looks? too|^Use |\bto be cautious\b/i.test(x)).join(" ");
const nullOf = h => { h = String(h).replace(/^H0:\s*/, "").replace(/;\s*H1.*$/, "").replace(/\. A rejection.*$/i, "").trim(); if (h.split("(").length !== h.split(")").length) h = h.replace(/\s*\([^()]*$/, ""); return h.replace(/^unit root/, "a unit root").replace(/^normal$/, "normality").trim(); };
const level = p => p < 0.01 ? "1%" : p < 0.05 ? "5%" : p < 0.1 ? "10%" : "";
const clause = h => /\b(is|are|does|do|has|have|equals|follows?|cannot|holds?)\b/i.test(h) ? ` that ${h}` : /^(none|not)\b/i.test(h) ? ` (${h})` : /^(no|equal|normal|a unit|unit|stationar|homo|zero|constant|linear|independen|exogen|common|slope|correct|parallel)/i.test(h) ? ` of ${h}` : ` (${h})`;

// ---------------------------------------------------------------- the report
const DEFAULT = {title: "", author: "", question: "", source: "", labels: {}, digits: 3, words: true, links: true, own: false, grey: true, pre: true, datafig: true, extra: true, figures: true, diag: true, robust: true, replication: true};

/* run: {out, model, spec, ops, data, example}; returns {title, author, blocks}. Block kinds: h (l: level), p, eq, table, fig, code, ref. */
function build(run, options) {
  const o = {...DEFAULT, ...options}, {out, model, spec} = run, ops = run.ops || spec.ops || [], blocks = [], hdr = Object.fromEntries((out.header || []).map(h => [h.label, String(h.value)])), sum = Object.fromEntries((out.summary || []).map(h => [h.label, h.value]));
  const names = Object.keys(o.labels).filter(k => o.labels[k] && o.labels[k] !== k).sort((a, b) => b.length - a.length);
  const rx = names.length && new RegExp("(?<![\\p{L}\\p{N}_])(" + names.map(n => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")(?![\\p{L}\\p{N}_])", "gu");
  const L = s => rx ? String(s).replace(rx, m => o.labels[m]) : String(s), T = s => american(L(s)), D = o.digits, f = v => num(v, D), cols = new Set(run.cols || []);
  const low = s => T(cols.has(String(s).split(/[ .:]/)[0]) ? s : lc(String(s)));      // lower case at the start, except for variable and proper names
  let nt = 0, nf = 0, sec = 0, sub = 0; const seen = {};
  const id = k => { seen[k] = (seen[k] || 0) + 1; return k + (seen[k] > 1 ? "-" + seen[k] : ""); };
  const H = t => { sub = 0; blocks.push({k: "h", id: id("h"), text: `${++sec}. ${t}`}); }, H2 = t => blocks.push({k: "h", l: 2, id: id("h"), text: `${sec}.${++sub} ${t}`});
  const P = (key, text) => { text = [].concat(text).filter(Boolean).join(" ").trim().replace(/ (=|<) (?=[\d−])/g, "\u00a0$1\u00a0"); if (text) blocks.push({k: "p", id: id(key), text}); };
  const table = t => { nt++; blocks.push({k: "table", id: id("t"), n: nt, ...t}); return `Table ${nt}`; }, next = () => `Table ${nt + 1}`;
  const y = hdr["Dependent variable"] || hdr.Outcome, n = (hdr["Observations used"] || (out.nobs || 0).toLocaleString("en-US")), se = hdr["Standard errors"] ? lc(hdr["Standard errors"]) : "";
  const seText = se && (/^clustered/i.test(se) ? "standard errors " + se : se + " standard errors"), span = hdr.Sample ? hdr.Sample.replace(/\s*\(.*$/, "") : "";
  const sampleNote = [y ? `The dependent variable is ${T(y)}.` : "", `The sample has ${n} observations${span ? ` (${span})` : ""}${hdr["Units in data"] ? ` on ${hdr["Units in data"]} units` : ""}.`].filter(Boolean).join(" ");

  function paper(t, foot) {      // a result table in the layout journals use
    const c = coefTable(t), title = T(stripStep(t.title)); let columns, rows, note = t.note ? T(plain(t.note)) : "";
    if (c) {
      columns = [T(t.columns[0]), "Estimate", t.columns[c.s] === "Std. dev." ? "Std. dev." : "Std. error", ...(c.p > 0 ? ["p-value"] : []), ...(c.hi > 0 ? [t.columns[c.lo].replace(/ low$/i, "").replace(/ CI$/, " confidence interval")] : [])];
      const rest = t.columns.map((_, j) => j).filter(j => j && ![c.b, c.s, c.p, c.lo, c.hi, c.stat].includes(j)); columns.push(...rest.map(j => T(t.columns[j])));
      rows = t.rows.map(r => [T(r[0]), f(r[c.b]) + (c.p > 0 ? stars(r[c.p]) : ""), f(r[c.s]), ...(c.p > 0 ? [pval(r[c.p])] : []), ...(c.hi > 0 ? [isNum(r[c.lo]) ? `[${f(r[c.lo])}, ${f(r[c.hi])}]` : ""] : []), ...rest.map(j => typeof r[j] === "number" ? f(r[j]) : T(r[j] ?? ""))]);
      if (seText && c.p > 0) note = note.replace(/^Standard errors: [^.]*\.\s*/i, "");
      note = [sampleNote, note.replace(/([^.])$/, "$1."), seText && c.p > 0 && !/standard errors/i.test(note) ? T(seText.charAt(0).toUpperCase() + seText.slice(1)) + (/^standard errors/.test(seText) ? "." : ".") : "", c.p > 0 ? "* p < 0.10, ** p < 0.05, *** p < 0.01." : ""].filter(Boolean).join(" ").replace("Standard errors clustered", "Standard errors are clustered");
    } else {
      const isP = t.columns.map(x => /(^|[^a-z])p(-value|$|:)|: p$|^p-value| p$/i.test(x)), blank = t.columns.map((_, j) => j > 0 && t.rows.every(r => r[j] == null || r[j] === "")), keep = t.columns.map((_, j) => j).filter(j => !blank[j]);
      columns = keep.map(j => T(t.columns[j])); rows = t.rows.map(r => keep.map(j => typeof r[j] === "number" ? (isP[j] && r[j] >= 0 && r[j] <= 1 ? pval(r[j]) : f(r[j])) : T(r[j] ?? "")));
      if (/^Descriptive statistics$/.test(stripStep(t.title))) note = [note, "Obs. is the number of observations and Std. dev. the standard deviation. A normal distribution has skewness 0 and kurtosis 3."].filter(Boolean).join(" ");
    }
    return {title, columns, rows, note, foot: foot || []};
  }

  // ---- facts of one table in words
  const reports = (out.test_reports || []).map(r => ({...r, from: (r.extra.find(e => e[0] === "Reported in") || [])[1] || (/^Step \d+,|^Panel unit-root/.test(r.name) ? r.name.slice(0, r.name.lastIndexOf(": ")) : "")})), src = new Map();
  if (o.extra) (run.extra || []).forEach(x => x.out.tables.forEach(t => src.set(t, x)));
  const own1 = t => { const x = src.get(t); if (!x) return reports.filter(r => r.from === t.title); return (x.out.test_reports || []).filter(r => (r.extra.find(e => e[0] === "Reported in") || [])[1] === t.title); };
  const tellOne = (r, x) => `${isNum(x.stat) ? `statistic = ${f(x.stat)}, ` : ""}p ${pval(x.p).startsWith("<") ? "< 0.001" : "= " + pval(x.p)}`;
  function tests(rs, title, note) {          // decisions grouped by null hypothesis
    const bare = s => { let x = String(s); if (title && x.startsWith(title + ": ")) x = x.slice(title.length + 2); return stripStep(x).trim(); }, h0n = [...plain(note).matchAll(/H0: ([^.;(]+)/g)], common = h0n.length === 1 ? h0n[0][1].trim() : "";
    const items = rs.flatMap(r => { const pick = r.rows.filter(x => x.label === "Obs*R-squared"), use = pick.length ? pick : r.rows; return use.filter(x => isNum(x.p)).map(x => ({name: bare(r.name) + (use.length < 2 ? "" : /level$/.test(x.label) ? " in levels" : /first difference$/.test(x.label) ? " in first differences" : `, ${x.label}`), h: nullOf(r.h0 || common), x})); });
    if (!items.length) return "";
    if (items.length > 14) return `Of the ${items.length} tests, ${items.filter(i => i.x.p < 0.05).length} reject their null hypothesis at the 5% level.`;
    const by = new Map(); items.forEach(i => by.set(i.h, [...(by.get(i.h) || []), i]));
    return [...by].map(([h, g]) => {
      const nul = `null hypothesis${h ? low(h) === h || /^[A-Z][a-z]/.test(h) ? clause(low(h)) : clause(T(h)) : ""}`;
      if (g.length === 1) { const {name, x} = g[0], own = h && name.split(/ -> /).every(w => h.includes(w)); return `The ${nul} is ${x.p < 0.1 ? "" : "not "}rejected at the ${level(x.p) || "10%"} level (${own ? "" : T(name) + ": "}${tellOne(0, x)}).`; }
      const pre = g.map(i => i.name.split(": ")), same = pre.every(q => q.length > 1 && q[0] === pre[0][0]), nm = i => T(same ? i.name.slice(pre[0][0].length + 2) : i.name), say = a => list(a.map(i => `${nm(i)} (${tellOne(0, i.x)})`)), yes = g.filter(i => i.x.p < 0.05), no = g.filter(i => i.x.p >= 0.05);
      return `${same ? `With the ${T(pre[0][0])} test, the` : "The"} ${nul} ${yes.length ? `is rejected at the 5% level for ${say(yes)}` : `is not rejected at the 5% level for ${say(no)}`}${yes.length && no.length ? `, and is not rejected for ${say(no)}` : ""}.`;
    }).join(" ");
  }
  function coefs(t) {
    const c = coefTable(t), first = t.columns[0], rows = t.rows.filter(r => isNum(r[c.b]) && r[0] !== "" && r[0] != null), word = /^Coef/.test(t.columns[c.b]) ? "coefficient" : t.columns[c.b] === "Mean" ? "mean" : "estimate";
    const vars = /^(Variable|Coefficient|Regressor|Covariate|Term|Predictor|Factor|Parameter)$/.test(first), what = r => /^(const|_cons|constant|intercept|\(intercept\))$/i.test(r[0]) ? "the constant" : vars ? T(r[0]) : first ? `${lc(T(first))} ${T(r[0])}` : T(r[0]), dev = t.columns[c.s] === "Std. dev." ? "standard deviation" : "standard error";
    const inside = r => [isNum(r[c.s]) ? `${dev} = ${f(r[c.s])}` : "", c.p > 0 && isNum(r[c.p]) ? `p ${r[c.p] < 0.001 ? "< 0.001" : "= " + pval(r[c.p])}` : "", c.hi > 0 && isNum(r[c.lo]) ? `${t.columns[c.lo].replace(/ low$/i, "").replace(/ CI$/, " confidence interval")} [${f(r[c.lo])}, ${f(r[c.hi])}]` : ""].filter(Boolean).join("; ");
    if (!rows.length) return "";
    if (rows.length > 7) { if (!(c.p > 0)) return `It has ${rows.length} estimates.`; const s = rows.filter(r => isNum(r[c.p]) && r[c.p] < 0.05); return `Of the ${rows.length} estimates, ${s.length} ${s.length === 1 ? "is" : "are"} statistically significant at the 5% level${s.length && s.length < 9 ? `: ${list(s.map(r => `${what(r)} (${f(r[c.b])}, p ${r[c.p] < 0.001 ? "< 0.001" : "= " + pval(r[c.p])})`))}` : ""}.`; }
    return rows.map((r, i) => {
      const sig = c.p > 0 && isNum(r[c.p]) ? level(r[c.p]) : null, v = f(r[c.b]), sign = r[c.b] > 0 ? "positive" : "negative", tail = sig === null ? "" : sig ? `${sign} and statistically significant at the ${sig} level` : "not statistically significant at the 10% level", b = inside(r) ? ` (${inside(r)})` : "";
      const isVar = String(r[0]).split(/[^\p{L}\p{N}_]+/u).some(w => cols.has(w)) || what(r) === "the constant", wd = vars && word === "coefficient" && !isVar ? "estimate" : word, lead = wd === "coefficient" && vars ? "The coefficient on" : `The ${wd} for`;
      return i % 3 === 1 ? `For ${what(r)}, the ${wd} is ${v}${b}${tail ? `, which is ${tail}` : ""}.` : `${lead} ${what(r)} is ${v}${b}${tail ? ` and is ${tail}` : ""}.`;
    }).join(" ");
  }
  function units(t) {        // unit-root table with the order of integration
    const i = t.columns.indexOf("Order of integration"), a = t.columns.findIndex(x => /^ADF level/.test(x)), d = t.columns.findIndex(x => /first difference/.test(x)); if (i < 0) return "";
    const by = new Map(); t.rows.forEach(r => by.set(r[i], [...(by.get(r[i]) || []), r])); if (t.rows.length > 12) return "";
    const say = (rs, j) => list(rs.map(r => `${T(r[0])} (p ${r[j] < 0.001 ? "< 0.001" : "= " + pval(r[j])})`)), test = (j, where) => { const ok = t.rows.filter(r => isNum(r[j])), yes = ok.filter(r => r[j] < 0.05), no = ok.filter(r => r[j] >= 0.05); return !ok.length ? "" : `${where}, the unit root hypothesis of the ADF test ${yes.length ? `is rejected at the 5% level for ${say(yes, j)}` : `is not rejected at the 5% level for ${say(no, j)}`}${yes.length && no.length ? `, and is not rejected for ${say(no, j)}` : ""}.`; };
    return [a > 0 ? test(a, "In levels") : "", d > 0 ? test(d, "In first differences") : "", `The tests classify ${list([...by].filter(([k]) => k).map(([k, rs]) => `${list(rs.map(r => T(r[0])))} as ${k}`))}.`].filter(Boolean).join(" ");
  }
  function describe(t) {
    const j = k => t.columns.indexOf(k), m = j("Mean"), s = j("Std. dev."), a = j("Min"), b = j("Max"); if (m < 0 || a < 0 || t.rows.length > 8) return "";
    return t.rows.map((r, i) => i % 2 ? `${T(r[0])} averages ${f(r[m])} (standard deviation ${f(r[s])}), with a minimum of ${f(r[a])} and a maximum of ${f(r[b])}.` : `The mean of ${T(r[0])} is ${f(r[m])} with a standard deviation of ${f(r[s])}, and its values range from ${f(r[a])} to ${f(r[b])}.`).join(" ");
  }
  function decomposition(t) {
    if (!/variance decomposition/i.test(t.title) || t.rows.length > 6 || t.columns.length > 7 || !t.rows.every(r => r.slice(1).every(isNum))) return "";
    const k = /%/.test(t.title) ? 1 : t.rows.every(r => r.slice(1).reduce((q, v) => q + v, 0) < 1.05) ? 100 : 0; if (!k || !/^(Variable|Response)$/.test(t.columns[0])) return "";
    return t.rows.map(r => `The forecast error variance of ${T(r[0])} is attributed ${list(r.slice(1).map((v, i) => `${(v * k).toFixed(1)}% to ${T(t.columns[i + 1])}`))}.`).join(" ");
  }
  function robustness(t) {
    if (t.columns[0] !== "Specification" || t.rows.length < 2) return "";
    const base = t.rows.find(r => /^Baseline/.test(String(r[0]))), others = t.rows.filter(r => r !== base).map(r => low(r[0])), out = [];
    out.push(others.length <= 9 ? `${base ? "Besides the baseline, the" : "The"} specifications are: ${others.join("; ")}.` : `It covers ${t.rows.length} specifications.`);
    t.columns.forEach((c, j) => {
      if (!j || out.length > 7 || /^(Observations|n|Obs\.|Note|Lags?|Draws|Units|Detail)$|s\.e\.|: SE$|std\. err/i.test(c)) return;
      const v = t.rows.map(r => r[j]).filter(isNum); if (v.length < 2) return;
      if (/p-value$|: p$|^p$|^p-value: /i.test(c)) { if (v.every(p => p >= 0 && p <= 1)) out.push(`The p-value${/^p(-value)?$/i.test(c) ? "" : ` for ${T(c.replace(/^p-value: |:? ?p(-value)?$/gi, "").replace(" -> ", " → "))}`} is below 0.05 in ${v.every(p => p < 0.05) ? "all" : v.some(p => p < 0.05) ? v.filter(p => p < 0.05).length + " of the" : "none of the"} ${v.length} specifications that report it.`); return; }
      const b = base && isNum(base[j]) ? base[j] : null, mn = Math.min(...v), mx = Math.max(...v), keep = b ? v.filter(z => Math.sign(z) === Math.sign(b)).length : 0, signed = b && (mn < 0 || b < 0);
      const what = /^(Estimate|Coef\.)$/.test(c) ? "estimate" : `${/^Coefficient: /.test(c) ? "coefficient" : "value"} ${/^Coefficient: /.test(c) ? "on" : "for"} ${T(c.replace(/: (Estimate|Coef\.|Mean)$|^Coefficient: /g, ""))}`;
      out.push(f(mn) === f(mx) ? `The ${what} is ${f(mn)} in ${v.length === t.rows.length ? "every specification" : `all ${v.length} specifications that report it`}.` : `The ${what} lies between ${f(mn)} and ${f(mx)}${b != null ? `, against ${f(b)} in the baseline` : ""}${signed || (b && keep < v.length) ? `, and has the sign of the baseline in ${keep === v.length ? "all" : `${keep} of the`} ${v.length} specifications` : ""}.`);
    });
    return out.join(" ");
  }
  const isTests = t => own1(t).length > 0;
  const facts = t => { if (!o.words) return ""; if (/unit-root tests$/i.test(t.title) && t.columns.includes("Order of integration")) return units(t); if (/^Descriptive statistics$/.test(stripStep(t.title))) return describe(t); return coefTable(t) && !isTests(t) || coefTable(t) && coefTable(t).p > 0 && /^(Variable|Coefficient|Parameter)$/.test(t.columns[0]) ? coefs(t) : isTests(t) ? tests(own1(t), t.title, t.note) : decomposition(t); };
  const name = t => { const s = stripStep(t.title).replace(/^For comparison: (.*)$/, "$1, for comparison").replace(/ \((?:H0|largest)[^)]*\)$/, ""), eq = /^Equation: (.+)$/.exec(s); return eq ? `the estimates of the equation for ${T(eq[1])}` : /^the /i.test(s) ? low(s) : /^(Choosing|Reading|Pooling|Which|Against|By|With|All|How|Several|What)\b/.test(s) && !/\?$/.test(s) ? `further results (${low(s)})` : cols.has(s.split(/[ :]/)[0]) || /^\S+'s /.test(s) ? T(s) : `the ${low(s)}`; };
  const put = (t, key, foot, extra) => { P(key, [/\?$/.test(t.title) ? `${next()} addresses the question: ${T(stripStep(t.title))}` : `${next()} reports ${name(t)}.`, facts(t), extra]); table(paper(t, foot)); };

  const groups = {data: [], pre: [], method: [], results: [], diag: [], robust: []}; out.tables.filter(t => t.rows.length && !/, all observations$/.test(t.title)).forEach(t => groups[place(t)].push(t));      // full series stay in the CSV file
  const loose = reports.filter(r => !r.from && !/^Step \d/.test(r.name)), hasDiag = o.diag && (groups.diag.length || loose.length), hasRob = o.robust && groups.robust.length > 0, link = (key, t) => { if (o.links) P(key, t); };

  // parts that only the author can write
  if (o.own) {
    blocks.push({k: "h", id: id("h"), text: "Abstract"}); P("own", "[TO WRITE: problem, method, data and period, main results with magnitudes, conclusion, policy implication; 200 to 300 words]"); P("own", "Keywords: [TO WRITE]. JEL classification: [TO WRITE].");
    H("Introduction"); if (o.question.trim()) P("question", o.question.trim()); P("own", "[TO WRITE: motivation, gap, objective, main results, mechanism, method, robustness, contributions and roadmap]"); H("Literature review"); P("own", "[TO WRITE: themes, methods, gaps, recent work, conflicting findings and the place of this study]");
  } else if (o.question.trim()) { H("Question"); P("question", o.question.trim()); }

  // data
  H("Data"); H2("Sample and variables");
  const U = sum.Units, Tn = sum.Periods, xs = [].concat(spec.x || []).filter(v => typeof v === "string" && v);
  if (!(model.nodata && !run.data)) P("data", [`${o.links && o.question.trim() ? "To answer this question, the" : "The"} estimation uses ${n} observations${hdr.Sample ? ` from ${hdr.Sample}` : ""}${hdr["Units in data"] ? ` on ${hdr["Units in data"]} units` : ""}.`,
    isNum(U) && isNum(Tn) && U * Tn === out.nobs ? `The panel is balanced, with ${comma(U)} units observed over ${Tn} periods.` : "", y ? `The dependent variable is ${T(y)}${xs.length && xs.length < 13 && spec.y ? `, and the explanatory ${xs.length > 1 ? "variables are" : "variable is"} ${list(xs.map(T))}` : ""}.` : Array.isArray(spec.vars) && spec.vars.length > 1 && spec.vars.length < 13 ? `The variables are ${list(spec.vars.map(T))}.` : "",
    o.source.trim() ? `Source: ${o.source.trim().replace(/\.$/, "")}.` : ""]);
  if (run.example) P("example", `The file ${run.data} is an example dataset of Open Econometric Systems.`);
  const did = ops.map(q => { const vs = list([].concat(q.vars || q.var || []).map(L)); return {lag: `lags ${[].concat(q.lags || []).join(", ")} of ${vs}`, diff: `first differences of ${vs}`, log: `natural logarithms of ${vs}`, growth: `growth rates (percent) of ${vs}`, demean: `${vs} minus the period mean`, sample: `a sample restricted${q.start ? " from " + q.start : ""}${q.end ? " to " + q.end : ""}`}[q.op || q.kind]; }).filter(x => x && !/of $/.test(x));
  if (did.length) P("ops", `Before estimation the following were prepared: ${list(did)}.`);
  const rank = k => k === spec.y || k === y ? -1 : xs.includes(k) ? xs.indexOf(k) : 99, shown = names.filter(k => xs.includes(k) || k === spec.y || k === y || k === spec.unit || k === spec.time).sort((a, b) => rank(a) - rank(b));
  if (shown.length) { P("vars", `${next()} matches the variable names of this paper to the columns of the data file.`); table({title: "Variables", columns: ["Variable", "Column in the data file", "Role"], rows: shown.map(k => [o.labels[k], k, k === spec.y || k === y ? "Dependent variable" : xs.includes(k) ? "Explanatory variable" : k === spec.unit ? "Unit identifier" : "Time variable"]), note: "", foot: [], text: true}); }
  if (groups.data.length) { H2("Descriptive statistics"); groups.data.forEach(t => put(t, "desc")); }
  if (o.datafig && run.data1 && run.data1.charts.length) {
    const d = run.data1, C = d.charts; nf++; const say = c => { const y1 = c.series[0].y, k = y1.map((v, i) => i).filter(i => isNum(y1[i])); if (k.length < 3) return ""; const a = k[0], b = k[k.length - 1], hi = k.reduce((m, i) => y1[i] > y1[m] ? i : m, a), lo = k.reduce((m, i) => y1[i] < y1[m] ? i : m, a); return `${T(c.v)} is ${f(y1[a])} in ${c.x[a]} and ${f(y1[b])} in ${c.x[b]}, with a minimum of ${f(y1[lo])} in ${c.x[lo]} and a maximum of ${f(y1[hi])} in ${c.x[hi]}.`; };
    P("datafig", [`Figure ${nf} plots ${d.kind === "time" ? `the ${C.length > 1 ? "variables" : "variable"} over time${d.many ? ", as the average across units in each period" + (C.some(c => c.band) ? ", with the range between the 25th and 75th percentiles shaded" : "") : ""}` : `the distribution of the ${C.length > 1 ? "variables" : "variable"}`}.`, o.words && d.kind === "time" ? C.slice(0, 5).map(say).filter(Boolean).join(" ") : ""]);
    blocks.push({k: "fig", id: id("f"), n: nf, index: run.dataIndex, title: d.kind === "time" ? (C.length > 1 ? "The variables over time" : `${T(C[0].v)} over time`) : C.length > 1 ? "Distribution of the variables" : `Distribution of ${T(C[0].v)}`});
  }
  if (o.pre && groups.pre.length) { H2("Preliminary tests"); groups.pre.forEach(t => put(t, "pre")); }
  link("link", `${model.nodata && !run.data ? "With the inputs described" : "With the data described"}, which specification${seText ? " and which standard errors are" : " is"} used for estimation?`);

  // method
  H("Method"); H2("Specification");
  const eq = equation(model.id, spec), named = model.name.replace(/ with diagnostics$/, "").replace(/ workflow\b/, "");
  const xs1 = o.extra ? run.extra || [] : [], text = [JSON.stringify(out.tables.concat(...xs1.map(x => x.out.tables)).map(t => [t.title, t.columns, t.rows.map(r => r[0])])), JSON.stringify(reports.concat(...xs1.map(x => x.out.test_reports || [])).map(r => r.name)), hdr["Standard errors"] || ""].join(" ");
  const own = REFS.filter(r => r[0] && r[0].test(model.id)).map(r => r[2]).sort(), tested = REFS.filter(r => !(r[0] && r[0].test(model.id)) && (r[1] && r[1].test(text) || r[0] && xs1.some(x => r[0].test(x.model.id)))).map(r => r[2]).sort();
  P("method", [`The method is ${/ (test|model|filter|estimator)$/.test(named) ? "the " : ""}${low(named)}${seText ? `, with ${seText}` : ""}.`, own.length ? `The estimator follows ${list(own.map(cite))}.` : "", eq ? "The estimated equation is" : ""]);
  if (eq) { eq.forEach((e, i) => blocks.push({k: "eq", id: id("eq"), n: i + 1, tokens: e.map(t => t.v ? {...t, v: L(t.v)} : t)})); P("eqwords", EQ_WORDS[model.id.replace("ardl_boot", "ardl").replace("granger_ty", "var")]); }
  const skip = /^(Model|Group|Dependent variable|Outcome|Observations used|Sample|Units in data|Standard errors|Time variable|Unit identifier)$/, set = (out.header || []).filter(h => !skip.test(h.label) && String(h.value).trim());
  if (set.length) { P("settings", `${next()} lists the settings.`); table({title: "Settings of the estimation", columns: ["Setting", "Value"], rows: set.map(h => [T(h.label), T(h.value)]), note: "", foot: [], text: true}); }
  groups.method.forEach(t => put(t, "select"));
  if (tested.length) { H2("Inference and tests"); P("tests", `The ${seText ? "standard errors and " : ""}tests follow ${list(tested.map(cite))}. Test decisions are stated at the 1%, 5% and 10% levels.`); }
  H2("Implementation"); P("oes", `Data checks, descriptive statistics, estimation and tests were carried out in Open Econometric Systems, engine version ${out.engine} (Al Mamun, 2026).`);
  link("link", "Given this specification, what do the estimates show?");

  // results
  H("Results");
  const main = groups.results.find(t => { const c = coefTable(t); return c && c.p > 0 && /^(Variable|Coefficient|Parameter)$/.test(t.columns[0]); });
  const fit = (out.summary || []).filter(s => s.value != null && s.value !== "").map(s => [T(s.label), typeof s.value === "number" ? (/p[- ]?value|^prob|\bp\b/i.test(s.label) && s.value >= 0 && s.value <= 1 ? pval(s.value) : f(s.value)) : T(s.value)]);
  const figs = o.figures ? [...(out.forest ? [{title: "Forest plot"}] : []), ...out.charts.filter(c => c.series.some(s => s.y.some(isNum)) || c.band)] : [], parts = groups.results.length + (!main && fit.length ? 1 : 0), fitLine = o.words && main && fit.length ? `The regression statistics are: ${fit.map(([a, b]) => `${low(a)} ${b}`).join("; ")}.` : "";
  if (parts > 1 || figs.length) H2("Estimates");
  if (!main && fit.length) { P("lead", [`${next()} reports the main quantities.`, o.words && fit.length < 13 ? `They are: ${fit.map(([a, b]) => `${low(a)}, ${b}`).join("; ")}.` : ""]); table({title: "Main quantities", columns: ["Quantity", "Value"], rows: fit, note: sampleNote, foot: [], text: true}); }
  groups.results.forEach(t => put(t, "lead", t === main ? fit : [], t === main ? fitLine : ""));
  if ((run.after || []).length) {
    H2("Tests of restrictions"); const A = run.after, W = A.filter(a => a.kind === "test"), S = A.filter(a => a.kind !== "test"), many = new Set(A.map(a => a.eq)).size > 1, on = a => many ? ` (equation for ${T(a.eq)})` : "";
    if (W.length) { P("wald", [`${next()} reports Wald tests of restrictions on the coefficients.`, o.words ? W.map(a => `The null hypothesis that ${T(a.text).replace(/\s*,\s*/g, " and ")}${on(a)} is ${a.p < 0.1 ? "" : "not "}rejected at the ${level(a.p) || "10%"} level (${tellOne(0, a)}).`).join(" ") : ""]); table({title: "Tests of restrictions on the coefficients", columns: ["Null hypothesis", "Statistic", "Distribution", "p-value"], rows: W.map(a => [T(a.text) + on(a), f(a.stat), a.dist, pval(a.p)]), note: "Wald tests with the covariance matrix of the estimates.", foot: []}); }
    if (S.length) { P("combo", [`${next()} reports estimates computed from the coefficients.`, o.words ? S.map(a => `The estimate of ${T(a.text).replace(/^Expected/, "expected")}${on(a)} is ${f(a.est)} (standard error = ${f(a.se)}; 95% confidence interval [${f(a.lo)}, ${f(a.hi)}]).`).join(" ") : ""]); table({title: "Estimates computed from the coefficients", columns: ["Expression", "Estimate", "Std. error", "p-value", "95% confidence interval"], rows: S.map(a => [T(a.text) + on(a), f(a.est) + stars(a.p), f(a.se), pval(a.p), `[${f(a.lo)}, ${f(a.hi)}]`]), note: `Standard errors from the covariance matrix of the estimates${S.some(a => a.nl) ? ", by the delta method for nonlinear expressions" : ""}. * p < 0.10, ** p < 0.05, *** p < 0.01.`, foot: []}); }
  }
  if (figs.length) {
    H2("Figures"); const from = nf + 1, at = blocks.length;
    figs.forEach((c, i) => { nf++; blocks.push({k: "fig", id: id("f"), n: nf, index: i, title: T(c.title)}); });
    const irf = !o.words ? [] : figs.map((c, i) => { const m = /^(Responses? of .+)$/.exec(c.title), s = c.series && c.series[0]; if (!m || c.kind !== "line" || !s || !/horizon/i.test(c.xlabel || "") || !c.x.every(isNum)) return ""; const q = s.y.map((v, k) => [c.x[k], v]).filter(z => isNum(z[1])); if (q.length < 3) return "";
      const pk = q.reduce((a, b) => Math.abs(b[1]) > Math.abs(a[1]) ? b : a), end = q[q.length - 1], out0 = c.band ? c.x.filter((_, k) => isNum(c.band.lo[k]) && isNum(c.band.hi[k]) && c.band.lo[k] * c.band.hi[k] > 0) : null, runs = out0 && out0.reduce((a, h) => { const l = a[a.length - 1]; l && c.x.indexOf(h) === c.x.indexOf(l[1]) + 1 ? l[1] = h : a.push([h, h]); return a; }, []);
      return `In Figure ${from + i}, the ${low(m[1])} is ${f(q[0][1])} at horizon ${q[0][0]}, reaches ${pk === q[0] ? "its largest absolute value at that horizon" : `its largest absolute value, ${f(pk[1])}, at horizon ${pk[0]}`} and is ${f(end[1])} at horizon ${end[0]}.${!runs ? "" : runs.length ? runs.length < 5 ? ` The band excludes zero at horizon${out0.length > 1 ? "s" : ""} ${list(runs.map(r => r[0] === r[1] ? String(r[0]) : `${r[0]} to ${r[1]}`))}.` : "" : " The band includes zero at every horizon."}`; }).filter(Boolean).slice(0, 9);
    blocks.splice(at, 0, {k: "p", id: id("figs"), text: [figs.length === 1 ? `Figure ${from} shows ${/^the /i.test(figs[0].title) ? "" : "the "}${low(figs[0].title)}.` : `Figures ${from} ${figs.length === 2 ? "and" : "to"} ${nf} plot the results.`, ...irf].join(" ")});
  }
  link("link", hasDiag ? "Do these estimates meet the assumptions behind the method?" : hasRob ? "Do these estimates change when the specification changes?" : "");

  // diagnostics and robustness
  if (hasDiag) {
    H("Diagnostics"); groups.diag.forEach(t => put(t, "diag"));
    if (loose.length) { P("diag", [`${next()} reports further tests of the estimated model.`, o.words ? tests(loose, "", "") : ""]); table({title: "Further specification and residual tests", columns: ["Test", "Statistic", "Distribution", "p-value", "Null hypothesis"], rows: loose.flatMap(r => r.rows.map((x, i) => [T(r.name) + (r.rows.length > 1 ? `: ${x.label}` : ""), f(x.stat), x.dist === "not stated" ? "" : x.dist, pval(x.p), T(r.h0)])), note: "", foot: []}); }
    if (hasRob) link("link", "Do the estimates change when the specification changes?");
  }
  if (hasRob) { H("Robustness"); groups.robust.forEach(t => { P("robust", [`${next()} repeats the estimation with other choices.`, o.words ? robustness(t) || (isTests(t) ? "" : facts(t)) : ""]); table(paper(t)); }); }
  if (o.extra && (run.extra || []).length) {
    H("Additional tests"); let last = ""; run.extra.forEach(x => { if (x.label !== last) H2(american(x.label)); last = x.label; x.out.tables.filter(t => t.rows.some(r => r.slice(1).some(v => v != null && v !== "")) && !/^Step \d/.test(t.title)).forEach(t => { P("extra", [`${next()} reports ${name(t)}${x.sub && !t.title.includes(x.sub) ? ` for ${T(x.sub)}` : ""}.`, facts(t)]); const q = paper(t); table({...q, title: x.sub && !t.title.includes(x.sub) ? `${q.title}: ${T(x.sub)}` : q.title, note: q.note.replace(sampleNote + " ", "").replace(/(Robust|Clustered|Standard errors are clustered)[^.]*\.\s*(?=\* p)/i, "")}); }); });
  }
  if (o.own) { H("Conclusion"); P("own", "[TO WRITE: answer to the opening question, contribution, strengths and limitations, what is missing, future research and policy implications]"); }
  if (o.replication) {
    H("Replication"); P("rep", `The call below repeats the estimation with the data file ${run.data ? run.data : "used here"}. The platform is available at https://tuhingm.github.io/almamun/oes/.`);
    blocks.push({k: "code", id: id("code"), text: `# Designed and implemented by Dr Tuhin Al Mamun.\nimport oes_engine\nresult = oes_engine.run("${model.id}", ${run.data ? `open("${run.data}").read()` : '""'},\n    ${py({...Object.fromEntries(Object.entries(spec).filter(([k]) => k !== "ops")), ...(ops.length ? {ops} : {})})})`});
  }
  blocks.push({k: "h", id: "h-ref", text: "References"}); [...own, ...tested, OES_REF].sort().forEach(r => blocks.push({k: "ref", id: id("ref"), text: r}));
  return {title: o.title.trim() || L(american(out.title)), author: o.author.trim(), blocks};
}
function py(v) { return v === null || v === undefined ? "None" : v === true ? "True" : v === false ? "False" : Array.isArray(v) ? "[" + v.map(py).join(", ") + "]" : typeof v === "object" ? "{" + Object.entries(v).map(([k, x]) => JSON.stringify(k) + ": " + py(x)).join(", ") + "}" : JSON.stringify(v); }

// ---------------------------------------------------------------- HTML (preview and print)
const eqHTML = ts => ts.map(t => t.t !== undefined ? esc(t.t) : `<i>${esc(t.v || t.g)}</i>${t.s ? `<sub>${esc(t.s)}</sub>` : ""}`).join("");
function html(doc, fig, edit) {
  const e = edit ? ' contenteditable="true" spellcheck="true"' : "";
  return `<h1>${esc(doc.title)}</h1>${doc.author ? `<p class="by">${esc(doc.author)}</p>` : ""}` + doc.blocks.map(b => {
    if (b.k === "h") return b.l ? `<h3>${esc(b.text)}</h3>` : `<h2>${esc(b.text)}</h2>`;
    if (b.k === "p" && b.math) return `<p>${root.OESModelMath.mixed(b, esc, root.OESModelMath.inline)}</p>`;
    if (b.k === "p") return `<p data-id="${b.id}"${e}>${esc(b.text)}</p>`;
    if (b.k === "eq" && b.mathml) return `<div class="eq"><span>${b.mathml}</span>${b.n ? `<span class="no">(${b.n})</span>` : ""}</div>`;
    if (b.k === "eq") return `<p class="eq"><span>${eqHTML(b.tokens)}</span><span class="no">(${b.n})</span></p>`;
    if (b.k === "ref") return `<p class="ref">${esc(b.text)}</p>`;
    if (b.k === "code") return `<pre>${esc(b.text)}</pre>`;
    if (b.k === "fig") return `<figure>${fig(b)}<figcaption>Figure ${b.n}. ${esc(b.title)}</figcaption></figure>`;
    return `<div class="tb"><p class="cap">Table ${b.n}. ${esc(b.title)}</p><div class="tw"><table class="${b.text ? "txt" : ""}"><thead><tr>${b.columns.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${b.rows.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}${b.foot.map((r, i) => `<tr${i ? "" : ' class="rule"'}><td>${esc(r[0])}</td><td>${esc(r[1])}</td>${"<td></td>".repeat(Math.max(0, b.columns.length - 2))}</tr>`).join("")}</tbody></table></div>${b.note ? `<p class="nt">Notes: ${esc(b.note)}</p>` : ""}</div>`;
  }).join("\n");
}

// ---------------------------------------------------------------- LaTeX
const GREEK = {α: "\\alpha", β: "\\beta", γ: "\\gamma", δ: "\\delta", ε: "\\varepsilon", θ: "\\theta", λ: "\\lambda", ρ: "\\rho", τ: "\\tau", Γ: "\\Gamma", σ: "\\sigma", μ: "\\mu", ω: "\\omega", φ: "\\phi", χ: "\\chi", η: "\\eta", κ: "\\kappa", π: "\\pi", ψ: "\\psi", ν: "\\nu", ξ: "\\xi", ζ: "\\zeta", Δ: "\\Delta", Σ: "\\sum", Φ: "\\Phi", Π: "\\Pi", Ω: "\\Omega", Λ: "\\Lambda", Θ: "\\Theta", Ψ: "\\Psi"};
const SYM = {"\\": "\\textbackslash{}", "~": "\\textasciitilde{}", "^": "\\textasciicircum{}", "<": "$<$", ">": "$>$", "|": "$|$", "−": "$-$", "–": "--", "—": "---", "×": "$\\times$", "≤": "$\\le$", "≥": "$\\ge$", "≠": "$\\neq$", "≈": "$\\approx$", "±": "$\\pm$", "→": "$\\rightarrow$", "←": "$\\leftarrow$", "²": "$^2$", "³": "$^3$", "′": "$'$", "∞": "$\\infty$", "·": "$\\cdot$", "…": "\\ldots{}", "“": "``", "”": "''", "’": "'", "‘": "`", "√": "$\\surd$", "∈": "$\\in$", "∑": "$\\sum$", "∆": "$\\Delta$", "Σ": "$\\Sigma$", "ˆ": "\\textasciicircum{}", "\u00a0": "~", "₀": "$_0$", "₁": "$_1$", "₂": "$_2$", "₃": "$_3$", "½": "1/2", "½": "1/2", "†": "\\dag{}", "✓": "yes", "✗": "no", "Ò": "\\`O"};
const tex = s => String(s).replace(/[&%$#_{}]/g, "\\$&").replace(/\\(?![&%$#_{}])/g, SYM["\\"]).replace(/[~^<>|]|[^\x00-\x7f]/g, c => SYM[c] || (GREEK[c] ? `$${GREEK[c]}$` : c)).replace(/\*{1,3}$/, m => `$^{${m}}$`);
const texMath = s => String(s).split("").map(c => GREEK[c] ? GREEK[c] + " " : ({"−": "-", "′": "'", "…": "\\cdots "}[c] || c)).join("");
function split(tokens) { let len = 0; const parts = [[]]; tokens.forEach(t => { const n = (t.t || t.v || t.g).length + (t.s ? 1 : 0); if (/^ \+ /.test(t.t || "") && len > 45) { parts.push([]); len = 0; } parts[parts.length - 1].push(t); len += n; }); return parts; }      // long equations break at a plus sign
function texDoc(doc, figs) {
  const eq = ts => ts.map(t => t.t !== undefined ? (/[a-z]{2,}/i.test(t.t) ? `\\text{${t.t.replace(/[Δ′]/g, "")}}` : texMath(t.t)) : (t.v ? `\\text{${tex(t.v)}}` : texMath(t.g)) + (t.s ? `_{${texMath(t.s)}}` : "")).join("");
  let floats = 0; const flush = () => ++floats % 8 ? "" : "\n\n\\clearpage";      // TeX keeps only a limited number of figures and tables waiting
  const body = doc.blocks.map(b => {
    if (b.k === "h") return b.l ? `\\subsection{${tex(b.text.replace(/^[\d.]+ /, ""))}}` : /^\d/.test(b.text) ? `\\section{${tex(b.text.replace(/^\d+\. /, ""))}}` : `\\section*{${tex(b.text)}}`;
    if (b.k === "p") return (b.math ? root.OESModelMath.mixed(b, tex, x => `$${x}$`) : tex(b.text)) + "\n";
    if (b.k === "eq" && b.lines) {                        // TeX is ready; lines that are too long for the page are made smaller
      const s = b.n ? "" : "*", one = b.lines.length === 1 ? `{${b.lines[0]}}` : `\\begin{aligned}\n${b.lines.map((l, i) => (i ? "&\\quad " : "&") + l).join(" \\\\\n")}\n\\end{aligned}`;
      return `\\begin{equation${s}}\n\\begin{adjustbox}{max width=0.9\\linewidth}$\\displaystyle\n${one}\n$\\end{adjustbox}\n\\end{equation${s}}`;
    }
    if (b.k === "eq") {
      const parts = split(b.tokens);
      return parts.length === 1 ? `\\begin{equation}\n${eq(b.tokens)}\n\\end{equation}` : `\\begin{equation}\n\\begin{split}\n${parts.map((x, i) => i ? "&\\quad " + eq(x) : eq(x).replace("=", "&=")).join(" \\\\\n")}\n\\end{split}\n\\end{equation}`;
    }
    if (b.k === "ref") return `\\noindent\\hangindent=1.5em ${b.text.split(/(https?:\/\/[^\s]+[^\s.,;)])/).map((t, i) => i % 2 ? `\\url{${t}}` : tex(t)).join("")}\\par\\smallskip`;
    if (b.k === "code") return `\\begin{Verbatim}[breaklines=true,breakanywhere=true,fontsize=\\small]\n${b.text}\n\\end{Verbatim}`;
    if (b.k === "fig") return figs[b.index] ? `\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=${figs[b.index].full ? 1 : 0.8}\\linewidth]{figures/figure${b.n}.png}\n\\caption{${tex(b.title)}}\n\\end{figure}${flush()}` : "";
    const row = r => r.map(c => c && c.tex ? `$${c.tex}$` : tex(c)).map(c => /^\s*\[/.test(c) ? "{}" + c : c).join(" & ") + " \\\\", w = b.columns.length;
    const wide = b.columns.map((_, j) => Math.max(...b.rows.map(r => String(r[j] ?? "").length))), total = wide.reduce((a, c) => a + Math.max(c, 8), 0);
    const spec = b.columns.map((_, j) => wide[j] > (total > 80 ? 24 : 44) ? `>{\\raggedright\\arraybackslash}p{${Math.min(j ? 0.5 : 0.34, wide[j] / Math.max(total, 95)).toFixed(3)}\\linewidth}` : j && !b.text && !(b.words || []).includes(j) ? "r" : "l").join("");
    const top = b.columns.map((h, j) => { const lines = [], lim = Math.max(12, Math.min(wide[j], 24)); String(h).split(/\s+/).forEach(x => { const l = lines[lines.length - 1]; l !== undefined && (l + " " + x).length <= lim ? lines[lines.length - 1] = l + " " + x : lines.push(x); }); return lines.length > 1 ? `\\makecell[b${j ? "r" : "l"}]{${lines.map(tex).join(" \\\\ ")}}` : tex(h); }).join(" & ") + " \\\\";
    const inner = `\\begin{tabular}{${spec}}\n\\toprule\n${top}\n\\midrule\n${b.rows.map(row).join("\n")}${b.foot.length ? "\n\\midrule\n" + b.foot.map(r => row([r[0], r[1], ...Array(Math.max(0, w - 2)).fill("")])).join("\n") : ""}\n\\bottomrule\n\\end{tabular}`;
    return `\\begin{table}[htbp]\n\\centering\n\\caption{${tex(b.title)}}\n\\begin{adjustbox}{max width=\\linewidth,max totalheight=0.82\\textheight}\n${inner}\n\\end{adjustbox}${b.note ? `\n\n\\smallskip\n\\begin{minipage}{\\linewidth}\\footnotesize Notes: ${tex(b.note)}\\end{minipage}` : ""}\n\\end{table}${flush()}`;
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
  // equations are native Word equations (Insert, Equation), so they can be edited in Word
  const mr = (t, p = "") => `<m:r>${p ? `<m:rPr>${p}</m:rPr>` : ""}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">${xml(t)}</m:t></m:r>`, UP = '<m:sty m:val="p"/>', TEXT = "<m:nor/>";
  const base = t => t.v && t.v.length > 1 ? mr(t.v, TEXT) : mr(t.v || t.g), low = s => /^[a-z]{2}$/.test(s) ? mr(s[0]) + mr(s[1]) : mr(s), M = t => t.t !== undefined ? (t.t.trim() ? mr(t.t.trim().replace("Σ", "∑"), UP) : "") : t.s ? `<m:sSub><m:e>${base(t)}</m:e><m:sub>${low(t.s)}</m:sub></m:sSub>` : base(t);
  const media = [], WIDTH = 9360, line = (s, z) => `<w:${s} w:val="single" w:sz="${z}" w:space="0" w:color="000000"/>`;
  const cell = (t, w, o = {}) => `<w:tc><w:tcPr><w:tcW w:w="${w}" w:type="dxa"/>${o.top || o.bottom ? `<w:tcBorders>${o.top ? line("top", o.top) : ""}${o.bottom ? line("bottom", o.bottom) : ""}</w:tcBorders>` : ""}</w:tcPr>${Pp("TableText", t && t.tex && root.OESModelMath ? `<m:oMath>${root.OESModelMath.omml(root.OESModelMath.nodes(t.tex))}</m:oMath>` : R(t, (o.bold ? "<w:b/>" : "") + (o.size ? `<w:sz w:val="${o.size}"/>` : "")), (o.keep ? "<w:keepNext/>" : "") + (o.right ? '<w:jc w:val="right"/>' : ""))}</w:tc>`;
  const body = doc.blocks.map((b, at) => {
    const next = doc.blocks[at + 1], tie = next && next.k === "eq" ? "<w:keepNext/>" : "";      // the sentence before an equation stays on its page
    if (b.k === "h") return Pp(b.l ? "Heading2" : "Heading1", R(b.text));
    if (b.k === "p") return Pp("BodyText", b.math ? root.OESModelMath.mixed(b, t => R(t), x => `<m:oMath>${root.OESModelMath.omml(root.OESModelMath.nodes(x))}</m:oMath>`) : R(b.text), tie);
    if (b.k === "ref") return Pp("Reference", R(b.text));
    if (b.k === "code") return b.text.split("\n").map(l => Pp("Code", R(l))).join("");
    if (b.k === "eq" && b.omml) return b.omml.map((l, i) => Pp("Equation", `<w:r><w:tab/></w:r><m:oMath>${l}</m:oMath>${b.n && i === b.omml.length - 1 ? `<w:r><w:tab/></w:r>${R(`(${b.n})`)}` : ""}`, i < b.omml.length - 1 ? "<w:keepNext/>" : "")).join("");
    if (b.k === "eq") { const lines = split(b.tokens); return lines.map((l, i) => Pp("Equation", `<w:r><w:tab/></w:r><m:oMath>${l.map(M).join("")}</m:oMath>${i === lines.length - 1 ? `<w:r><w:tab/></w:r>${R(`(${b.n})`)}` : ""}`)).join(""); }
    if (b.k === "fig") {
      const f = figs[b.index]; if (!f) return ""; media.push(f); const n = media.length, cx = Math.round((f.full ? 6.3 : 5.2) * 914400), cy = Math.round(cx * f.h / f.w);
      return Pp("Figure", `<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${cx}" cy="${cy}"/><wp:docPr id="${n}" name="Figure ${b.n}" descr="${xml(b.title)}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="${n}" name="figure${n}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rImg${n}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${cx}" cy="${cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>`) + Pp("Caption", R(`Figure ${b.n}. ${b.title}`), '<w:jc w:val="center"/><w:spacing w:before="40" w:after="240"/>');
    }
    const k = b.columns.length, all = [b.columns, ...b.rows, ...b.foot], len = b.columns.map((h, j) => Math.min(j ? 26 : 34, Math.max(6, ...h.split(/[\s]+/).map(w => w.length + 4), ...all.map((r, i) => i ? String(r[j] ?? "").length : Math.ceil(h.length / 2))))), tot = len.reduce((a, c) => a + c, 0), ws = len.map(l => Math.floor(WIDTH * l / tot)), size = k > 7 || tot > 105 ? 16 : k > 5 || tot > 85 ? 17 : 0;
    const right = j => j > 0 && !b.text && !(b.words || []).includes(j) && b.rows.every(r => String(r[j] ?? "").length < 30), tr = (r, o = {}, head) => `<w:tr><w:trPr><w:cantSplit/>${head ? "<w:tblHeader/>" : ""}</w:trPr>${b.columns.map((_, j) => cell(r[j] ?? "", ws[j], {...o, size, right: right(j)})).join("")}</w:tr>`;
    const rows = [...b.rows.map(r => [r, {}]), ...b.foot.map(r => [r, {}])];
    return Pp("Caption", R(`Table ${b.n}. ${b.title}`), "<w:keepNext/>") + `<w:tbl><w:tblPr><w:tblW w:w="${WIDTH}" w:type="dxa"/><w:tblBorders>${["top", "left", "bottom", "right", "insideH", "insideV"].map(s => line(s, 4)).join("")}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>${ws.map(w => `<w:gridCol w:w="${w}"/>`).join("")}</w:tblGrid>${tr(b.columns, {bold: true, keep: true}, true)}${rows.map(([r, o], i) => tr(r, {...o, keep: rows.length < 26 && (i < rows.length - 1 || !!b.note)})).join("")}</w:tbl>` + Pp("TableNote", b.note ? R("Notes: " + b.note) : "");
  }).join("");
  const style = (id, name, ppr, rpr, based = "Normal") => `<w:style w:type="paragraph" w:styleId="${id}"${/^(Title|Heading1|Heading2|Caption|BodyText)$/.test(id) ? "" : ' w:customStyle="1"'}><w:name w:val="${name}"/><w:basedOn w:val="${based}"/><w:qFormat/><w:pPr>${ppr}</w:pPr><w:rPr>${rpr}</w:rPr></w:style>`;
  const styles = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault><w:pPrDefault/></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>` +
    style("Title", "Title", '<w:spacing w:before="0" w:after="160"/><w:jc w:val="center"/>', '<w:b/><w:sz w:val="34"/>') + style("Author", "Author", '<w:spacing w:after="360"/><w:jc w:val="center"/>', "") + style("Heading1", "heading 1", '<w:keepNext/><w:spacing w:before="320" w:after="120"/><w:outlineLvl w:val="0"/>', '<w:b/><w:sz w:val="28"/>') +
    style("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="200" w:after="80"/><w:outlineLvl w:val="1"/>', '<w:b/><w:i/><w:sz w:val="25"/>') + style("BodyText", "Body Text", '<w:spacing w:after="140" w:line="300" w:lineRule="auto"/>', "") + style("Equation", "Equation", '<w:tabs><w:tab w:val="center" w:pos="4680"/><w:tab w:val="right" w:pos="9360"/></w:tabs><w:spacing w:before="80" w:after="140"/>', "") + style("Caption", "caption", '<w:spacing w:before="200" w:after="80"/>', '<w:b/><w:sz w:val="21"/>') + style("TableText", "Table Text", '<w:spacing w:before="20" w:after="20"/>', '<w:sz w:val="19"/>') +
    style("TableNote", "Table Note", '<w:spacing w:before="60" w:after="240"/>', '<w:sz w:val="18"/>') + style("Figure", "Figure", '<w:keepNext/><w:spacing w:before="160"/><w:jc w:val="center"/>', "") + style("Code", "Code", '<w:spacing w:after="0"/>', '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:sz w:val="18"/>') + style("Reference", "Reference", '<w:spacing w:after="100"/><w:ind w:left="480" w:hanging="480"/>', "") + "</w:styles>";
  const NS = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"', head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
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
