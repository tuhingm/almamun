/* Designed and implemented by Dr Tuhin Al Mamun.
   DSGE Lab: results beyond impulse responses. Simulated paths (perfect foresight, occasionally binding constraints), estimation
   (data, settings, prior and posterior, fit, shocks, history), policy search and the second-order approximation. */
(function () {
"use strict";
const L = window.DSGELab, $ = id => document.getElementById(id), { esc, fmt } = L;
const box = $("more"), BLUE = "#0033a0", ORANGE = "#d9822b", PAL = ["#0033a0", "#d9822b", "#0f7a4f", "#a12a2a", "#6b4fa0", "#5b6880", "#6ec1e4", "#b5891d", "#c2568a", "#2f8f9d"];
const give = (data, name, type = "text/plain") => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
const slug = () => (((L.current() || {}).name) || "model").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "") || "model";
const csv = (head, rows) => [head, ...rows].map(r => r.map(v => v === null || v === undefined ? "" : typeof v === "string" && /[",]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v).join(",")).join("\n");

// ---------------------------------------------------------------- charts
let CHARTS = [];
function ticks(lo, hi, n = 4) { if (!(hi > lo)) { const d = Math.abs(lo) * 0.1 || 1; lo -= d; hi += d; } const s0 = (hi - lo) / n, m = 10 ** Math.floor(Math.log10(s0)), r = s0 / m, s = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * m, t = []; for (let v = Math.ceil(lo / s - 1e-9) * s; v <= hi + s * 1e-6; v += s) t.push(Math.abs(v) < s * 1e-9 ? 0 : v); return { t, lo, hi }; }
/* lines: [{x?, y, color, dash, name, w}]; o: {band: {low, high}, shade: [0/1 per point], zero, from, mono, unit, stack: [{name, y, color}]} */
function chart(lines, o = {}) {
  const quiet = y => y.every(v => v === null || Math.abs(v) < 1e-12) ? y.map(v => v === null ? null : 0) : y; lines = lines.map(q => ({ ...q, y: quiet(q.y) })); if (o.band) o = { ...o, band: { low: quiet(o.band.low), high: quiet(o.band.high) } };      // rounding noise is zero
  const W = o.wide ? 1000 : 320, H = o.wide ? 260 : 190, l = 50, r = 10, t = 10, b = 26, stack = o.stack || [], all = [...lines.flatMap(q => q.y), ...(o.band ? [...o.band.low, ...o.band.high] : [])].filter(v => v !== null && isFinite(v)), num = lines.some(q => q.x), n = Math.max(...lines.map(q => q.y.length), ...stack.map(q => q.y.length));
  if (stack.length) for (let i = 0; i < n; i++) { let up = 0, dn = 0; stack.forEach(q => { const v = q.y[i] || 0; v > 0 ? up += v : dn += v; }); all.push(up, dn); }
  let lo = Math.min(...all), hi = Math.max(...all); if (!all.length) { lo = 0; hi = 1; } if (o.zero || stack.length) { lo = Math.min(0, lo); hi = Math.max(0, hi); } const wide = Math.max(Math.abs(lo), Math.abs(hi)); if (hi - lo < 1e-9 * Math.max(wide, 1e-3)) { const d = wide * 0.05 || 0.5; lo -= d; hi += d; } const pad = (hi - lo) * 0.07; if (!(o.zero && lo === 0)) lo -= pad; hi += pad;
  const tk = ticks(lo, hi), xs = num ? lines.flatMap(q => q.x || []) : [], x0 = num ? Math.min(...xs) : 0, x1 = num ? Math.max(...xs) : Math.max(n - 1, 1), X = v => l + (W - l - r) * (v - x0) / (x1 - x0 || 1), Y = v => t + (H - t - b) * (hi - v) / (hi - lo), ink = o.mono ? "#000" : "#5b6880", lab = v => Math.abs(v) >= 1e5 || (v && Math.abs(v) < 1e-4) ? v.toExponential(1) : String(+v.toPrecision(4)); let g = "";
  if (o.shade) { const w = (W - l - r) / x1; o.shade.forEach((v, i) => { if (v) g += `<rect x="${Math.max(l, X(i) - w / 2).toFixed(1)}" y="${t}" width="${Math.min(w, W - r - X(i) + w / 2).toFixed(1)}" height="${H - t - b}" fill="${o.mono ? "#ddd" : "#fbe7cf"}"/>`; }); }
  tk.t.forEach(v => { g += `${o.mono ? "" : `<line x1="${l}" x2="${W - r}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="#eef1f7"/>`}<text x="${l - 5}" y="${(Y(v) + 3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="${ink}">${lab(v)}</text>`; });
  (num ? ticks(x0, x1, 4).t.filter(v => v >= x0 && v <= x1) : Array.from({ length: Math.floor(x1 / (x1 > 200 ? 100 : x1 > 100 ? 40 : x1 > 60 ? 20 : x1 > 20 ? 10 : 5)) + 1 }, (_, i) => i * (x1 > 200 ? 100 : x1 > 100 ? 40 : x1 > 60 ? 20 : x1 > 20 ? 10 : 5))).forEach(v => { g += `<text x="${X(v).toFixed(1)}" y="${H - 9}" text-anchor="middle" font-size="10" fill="${ink}">${num ? lab(v) : v + (o.from || 0)}</text>`; });
  if (lo < 0 && hi > 0) g += `<line x1="${l}" x2="${W - r}" y1="${Y(0).toFixed(1)}" y2="${Y(0).toFixed(1)}" stroke="#9aa6bd" stroke-dasharray="3 3"/>`;
  if (o.base !== undefined && o.base !== null) g += `<line x1="${l}" x2="${W - r}" y1="${Y(o.base).toFixed(1)}" y2="${Y(o.base).toFixed(1)}" stroke="#9aa6bd" stroke-dasharray="3 3"/>`;
  if (stack.length) { const w = Math.max(0.8, (W - l - r) / n * 0.86); for (let i = 0; i < n; i++) { let up = 0, dn = 0; stack.forEach(q => { const v = q.y[i] || 0; if (!v) return; const a = v > 0 ? up : dn, e = a + v; v > 0 ? up = e : dn = e; g += `<rect x="${(X(i) - w / 2).toFixed(1)}" y="${Math.min(Y(a), Y(e)).toFixed(1)}" width="${w.toFixed(1)}" height="${Math.abs(Y(a) - Y(e)).toFixed(1)}" fill="${q.color}"/>`; }); } }
  if (o.band) g += `<polygon points="${o.band.low.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).concat(o.band.high.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).reverse()).join(" ")}" fill="${o.mono ? "#d4d4d4" : "#0033a022"}"/>`;
  [...lines].reverse().forEach(q => { let d = "", on = false; q.y.forEach((v, i) => { if (v === null || !isFinite(v)) { on = false; return; } d += `${on ? "L" : "M"}${X(q.x ? q.x[i] : i).toFixed(1)} ${Y(v).toFixed(1)}`; on = true; }); g += `<path d="${d}" fill="none" stroke="${o.mono ? (q.dash ? "#777" : "#000") : q.color}" stroke-width="${q.w || (o.mono ? 1.4 : 1.8)}"${q.dash ? ' stroke-dasharray="5 3"' : ""}/>`; });
  if (o.mono) g += `<path d="M${l} ${t}V${H - b}H${W - r}" fill="none" stroke="#000" stroke-width=".8"/>`;
  if (!o.mono) CHARTS.push({ lines: [...lines, ...(o.band ? [{ name: "Low", y: o.band.low }, { name: "High", y: o.band.high }] : []), ...stack], n, W, l, r, num, from: o.from || 0, x0, x1, word: o.word || "Period" });
  return `<svg viewBox="0 0 ${W} ${H}" role="img"${o.mono ? "" : ` data-m="${CHARTS.length - 1}"`}>${g}${o.mono ? "" : `<line class="cross" y1="${t}" y2="${H - b}" stroke="#00205b" stroke-width="1" visibility="hidden"/>`}</svg>`;
}
const cell = (title, lines, o = {}) => `<div class="chart"><h4>${esc(title)}${o.sub ? ` <span class="hint">${esc(o.sub)}</span>` : ""}</h4>${chart(lines, o)}</div>`;
const clear = keep => box.querySelectorAll("svg[data-m]").forEach(s => { if (s === keep) return; const t = s.parentElement.querySelector(".tip"); if (t) t.remove(); s.querySelector(".cross").setAttribute("visibility", "hidden"); });
box.addEventListener("pointermove", e => {
  const s = e.target.closest("svg[data-m]"); clear(s); if (!s) return; const c = CHARTS[+s.dataset.m]; if (!c) return; const b = s.getBoundingClientRect(), px = (e.clientX - b.left) / b.width * c.W, f = (px - c.l) / (c.W - c.l - c.r); if (f < -0.02 || f > 1.02) return clear();
  const main = c.lines[0], i = c.num ? null : Math.max(0, Math.min(c.n - 1, Math.round(f * (c.n - 1)))), at = c.num ? c.x0 + f * (c.x1 - c.x0) : i, cr = s.querySelector(".cross"), cx = c.num ? px : c.l + (c.W - c.l - c.r) * i / Math.max(c.n - 1, 1); cr.setAttribute("x1", cx); cr.setAttribute("x2", cx); cr.setAttribute("visibility", "visible");
  const near = q => { let k = 0; q.x.forEach((v, j) => { if (Math.abs(v - at) < Math.abs(q.x[k] - at)) k = j; }); return at < q.x[0] - 1e-9 || at > q.x[q.x.length - 1] + 1e-9 ? 0 : q.y[k]; }, p = s.parentElement; let t = p.querySelector(".tip"); if (!t) { t = document.createElement("div"); t.className = "tip"; p.append(t); }
  t.innerHTML = (c.num ? fmt(at, 4) : `${c.word} ${i + c.from}`) + c.lines.map(q => { const v = q.x ? near(q) : q.y[i]; return v === undefined || v === null ? "" : `<br>${esc(q.name || main.name || "")}: <b>${fmt(v)}</b>`; }).join(""); const pb = p.getBoundingClientRect(), x = b.left - pb.left + cx / c.W * b.width; t.style.top = b.top - pb.top + 2 + "px"; t.style.left = Math.max(4, x + 12 + t.offsetWidth > p.clientWidth ? x - t.offsetWidth - 12 : x + 12) + "px";
});
box.addEventListener("pointerleave", () => clear());
const key = (items) => `<p class="hint dl-key">${items.map(([c, n, d]) => `<span><i style="${d === "area" ? `background:${c};height:10px` : `border-top:${d ? "2px dashed" : "3px solid"} ${c}`}"></i>${esc(n)}</span>`).join("")}</p>`;
const table = (head, rows, first = 1) => `<div class="table-wrap"><table><thead><tr>${head.map((h, i) => `<th class="${i >= first ? "n" : ""}">${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td${i >= first ? ' class="n"' : ""}>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;

// ---------------------------------------------------------------- simulated paths
let SIM = { view: "level", len: 0, all: false };
function simulation(j) {
  const s = j.simulation, occ = s.kind === "occbin", T = s.periods, names = s.variables.map(v => v.name), opts = [...new Set([20, 40, 80, 150].filter(k => k < T).concat(T))], len = opts.includes(SIM.len) ? SIM.len : opts.find(k => k >= 40) || T;
  const tr = (y, a) => y.slice(0, len + 1).map(v => v === null ? null : SIM.view === "level" ? v : SIM.view === "pct" && Math.abs(a) > 1e-10 ? 100 * (v - a) / Math.abs(a) : v - a), on = occ ? Object.entries(s.binding) : [], shade = occ ? Array.from({ length: len + 1 }, (_, i) => on.some(([, b]) => b[i])) : null, moved = s.shocks.filter(x => Math.max(...x.values) - Math.min(...x.values) > 1e-14), many = s.variables.length > 24 && !SIM.all, spells = b => { const out = []; let a = null; [...b, 0].forEach((v, i) => { if (v && a === null) a = i; if (!v && a !== null) { out.push(a === i - 1 ? String(a) : `${a}–${i - 1}`); a = null; } }); return out.join(", ") || "never"; };
  return `<h3>${occ ? "Simulation with occasionally binding constraints" : "Perfect-foresight simulation"}</h3>
<div class="unit"><label for="sm-view">Show:</label><select id="sm-view"><option value="level">Levels</option><option value="dev">Change from the starting point</option><option value="pct">Percent change from the starting point</option></select><label for="sm-len">Periods:</label><select id="sm-len">${opts.map(k => `<option value="${k}"${k === len ? " selected" : ""}>${k}</option>`).join("")}</select><button class="btn2" id="sm-csv" type="button">Download paths (CSV)</button></div>
${occ ? key([[BLUE, "With the constraint"], [ORANGE, "Linear model, without the constraint", true], ["#fbe7cf", "The constraint binds", "area"]]) + table(["Constraint", "Binds in periods", "Number of periods"], on.map(([n, b]) => [n, spells(b), String(b.reduce((a, v) => a + v, 0))])) : `<p class="hint">Period 0 is the economy before the simulation. The dashed line is the steady state at the end.</p>`}
<div class="charts">${s.variables.slice(0, many ? 24 : undefined).map(v => cell(v.name, [{ y: tr(v.values, v.start), color: BLUE, name: occ ? "With the constraint" : v.name }, ...(occ ? [{ y: tr(v.linear, v.start), color: ORANGE, dash: true, name: "Linear" }] : [])], { shade, base: occ ? undefined : tr([v.end], v.start)[0] })).join("")}</div>
${many ? `<button class="btn2" id="sm-all" type="button">Show all ${s.variables.length} variables</button>` : ""}
${moved.length ? `<h3>Shocks of the simulation</h3><div class="charts">${moved.map(x => cell(x.name, [{ y: x.values.slice(0, len + 1), color: "#5b6880", name: x.name }])).join("")}</div>` : ""}`;
}
function wireSimulation(j) {
  const s = j.simulation; $("sm-view").value = SIM.view; $("sm-view").onchange = e => { SIM.view = e.target.value; draw(j); }; $("sm-len").onchange = e => { SIM.len = +e.target.value; draw(j); }; if ($("sm-all")) $("sm-all").onclick = () => { SIM.all = true; draw(j); };
  $("sm-csv").onclick = () => { const c = s.variables.flatMap(v => [[v.name, v.values], ...(v.linear ? [[v.name + "_linear", v.linear]] : [])]).concat(s.shocks.map(x => [x.name, x.values]), Object.entries(s.binding || {}).map(([k, b]) => ["binds_" + k, b])); give(csv(["period", ...c.map(q => q[0])], Array.from({ length: s.periods + 1 }, (_, i) => [i, ...c.map(q => q[1][i])])), slug() + "_simulation.csv", "text/csv"); };
}

// ---------------------------------------------------------------- estimation
const SHAPE = { beta: "Beta", gamma: "Gamma", normal: "Normal", uniform: "Uniform", inv_gamma: "Inverse gamma", inv_gamma2: "Inverse gamma (type 2)" };
const f = (v, d = 3) => v === null || v === undefined || !isFinite(v) ? "–" : Math.abs(v) >= 1e4 ? v.toExponential(2) : v.toFixed(d).replace(/^-/, "−");
let EST = { series: "", span: 0 }; const RUNS = [];      // the estimations of this visit, for the comparison of models
function posterior(e) {
  const mc = !!e.draws, B = e.method === "Bayesian", ci = Math.round(100 * e.conf);
  if (!B) return [["Parameter", "Start", "Estimate", "Std. error", "t-statistic"], e.rows.map(r => [r.name, f(r.start), f(r.mode), f(r.mode_std), f(r.mode / r.mode_std, 2)])];
  const prior = r => [r.name, SHAPE[r.prior] || r.prior, f(r.prior_mean), r.prior_std === null ? "∞" : f(r.prior_std)];
  return mc ? [["Parameter", "Prior", "Prior mean", "Prior std.", "Mode", "Mean", "Std.", `${ci}% low`, `${ci}% high`, "R-hat", "Effective draws"], e.rows.map(r => [...prior(r), f(r.mode), f(r.mean), f(r.std), f(r.low), f(r.high), f(r.rhat), r.ess === null ? "–" : Math.round(r.ess).toLocaleString("en-US")])]
    : [["Parameter", "Prior", "Prior mean", "Prior std.", "Mode", "Std. at the mode"], e.rows.map(r => [...prior(r), f(r.mode), f(r.mode_std)])];
}
const facts = e => [["Data", `${e.file}, ${e.periods} periods${e.missing ? `, ${e.missing} missing values` : ""}`], ["Observed variables", e.observed.join(", ")], [`Log likelihood at the ${e.at}`, f(e.log_likelihood)], ...(e.method === "Bayesian" ? [["Log posterior at the mode", f(e.log_posterior_mode)], ["Log data density, Laplace approximation", f(e.laplace)]] : []), ...(e.draws ? [["Log data density, modified harmonic mean", f(e.harmonic_mean)], ["Draws", `${e.chains} chain${e.chains > 1 ? "s" : ""} of ${e.draws.toLocaleString("en-US")}, the first ${e.burn.toLocaleString("en-US")} of each dropped`], ["Acceptance rate", e.acceptance.map(v => f(100 * v, 1) + "%").join(", ")]] : []), ...(e.modes ? [["Where the searches ended", e.modes.map(v => f(v, 2)).join(", ")]] : []), ["Model evaluations", e.evaluations.toLocaleString("en-US")], ["Time", e.seconds < 90 ? `${Math.round(e.seconds)} s` : `${(e.seconds / 60).toFixed(1)} min`]];
const dens = (r, o = {}) => cell(r.name, [...(r.density ? [{ x: r.density[0], y: r.density[1], color: BLUE, name: "Posterior" }] : []), ...(r.prior_density ? [{ x: r.prior_density[0], y: r.prior_density[1], color: ORANGE, dash: true, name: "Prior" }] : [])], { zero: true, ...o });
// log data densities of models estimated on the same data, with equal prior weights
function compared(e) {
  const S = RUNS.filter(r => r.key === keyOf(e)); if (S.length < 2) return ""; const v = r => r.mhm === undefined || r.mhm === null ? r.laplace : r.mhm, top = Math.max(...S.map(v)), w = S.map(r => Math.exp(v(r) - top)), all = w.reduce((a, b) => a + b, 0);
  return `<h3>Models estimated on these data</h3><p class="hint">Every estimation of this visit with the same series and periods. The posterior probability gives each model the same weight before the data.</p>${table(["Model", "Parameters", "Log data density, Laplace", "Log data density, harmonic mean", "Log Bayes factor against the best", "Posterior probability"], S.map((r, i) => [r.name, String(r.n), f(r.laplace, 2), f(r.mhm, 2), f(v(r) - top, 2), f(w[i] / all, 3)]))}<button class="btn2" id="es-clear" type="button">Clear this list</button>`;
}
const keyOf = e => [e.file, e.periods, ...[...e.observed].sort()].join("|");
function remember(j) { const e = j.estimation; if (e.method !== "Bayesian" || e.laplace === null || e.laplace === undefined || !e.file) return; const base = (L.current() || {}).name || "Model"; let name = base, i = 2; while (RUNS.some(r => r.name === name && r.key === keyOf(e))) name = `${base} (${i++})`; RUNS.push({ name, key: keyOf(e), n: e.rows.length, laplace: e.laplace, mhm: e.harmonic_mean }); }
function estimation(j) {
  const e = j.estimation, [head, rows] = posterior(e), S = e.observed.includes(EST.series) ? EST.series : e.observed[0], hist = e.history[S], n = e.periods, names = Object.keys(hist), ci = Math.round(100 * e.conf), from = 1, cut = EST.span && EST.span < n ? n - EST.span : 0, irf = {}; (e.irfs || []).forEach(d => (irf[d.shock] = irf[d.shock] || []).push(d));
  return `<h3>${e.method === "Bayesian" ? "Prior and posterior" : "Maximum likelihood estimates"}</h3>${table(head, rows, e.method === "Bayesian" ? 2 : 1)}
<div class="bar"><button class="btn2" id="es-doc" type="button">Report (Word)</button><button class="btn2" id="es-tex" type="button">Report (LaTeX)</button><button class="btn2" id="es-csv" type="button">Table (CSV)</button><button class="btn2" id="es-series" type="button">Shocks and history (CSV)</button>${e.forecast ? `<button class="btn2" id="es-fc" type="button">Forecast (CSV)</button>` : ""}<button class="btn2" id="es-use" type="button">Put the estimates into the file</button></div><p class="hint" id="es-msg" role="status"></p>
<div class="dl-facts">${table(["", "Value"], facts(e))}</div>
${compared(e)}
${e.rows.some(r => r.density) ? `<h3>Prior and posterior densities</h3>${key([[BLUE, "Posterior"], [ORANGE, "Prior", true]])}<div class="charts">${e.rows.map(r => dens(r)).join("")}</div>` : ""}
${e.irfs ? Object.entries(irf).map(([s, D], i) => `${i ? "" : `<h3>Impulse responses with ${ci}% bands</h3><p class="hint">Mean and ${ci}% interval over draws from the posterior, for a shock of one standard deviation, in the units of the model.</p>`}<p class="hint" style="margin:12px 0 0"><b>Shock: ${esc(s)}</b></p><div class="charts">${D.map(d => cell(d.variable, [{ y: d.values, color: BLUE, name: "Mean" }], { band: { low: d.low, high: d.high }, zero: true, word: "Quarter" })).join("")}</div>`).join("") : ""}
<h3>Data and one-step-ahead prediction</h3>${key([["#5b6880", "Data"], [BLUE, "Prediction one period ahead", true]])}<div class="charts">${e.observed.map(v => cell(v, [{ y: e.fitted[v], color: BLUE, dash: true, name: "Prediction", w: 1.3 }, { y: e.data[v], color: "#5b6880", name: "Data", w: 1.3 }], { from, sub: `root mean squared error ${f(e.rmse[v])}` })).join("")}</div>
${future(e, ci)}${pathForm(j)}<div id="cf-out">${onPath(j.conditional_forecast)}</div>
<h3>Smoothed shocks</h3><div class="charts">${Object.entries(e.smoothed_shocks).map(([v, y]) => cell(v, [{ y, color: BLUE, name: v, w: 1.3 }], { from })).join("")}</div>
<h3>Historical decomposition</h3><div class="unit"><label for="es-ser">Series:</label><select id="es-ser">${e.observed.map(v => `<option${v === S ? " selected" : ""}>${esc(v)}</option>`).join("")}</select><label for="es-span">Periods:</label><select id="es-span"><option value="0">All ${n}</option>${[40, 80].filter(k => k < n).map(k => `<option value="${k}"${EST.span === k ? " selected" : ""}>Last ${k}</option>`).join("")}</select></div>
${key(names.map((k, i) => [PAL[i % PAL.length], k, "area"]).concat([["#111", `${S}, deviation from its mean in the model`]]))}<div class="chart dl-wide">${chart([{ y: e.data[S].slice(cut).map(v => v === null ? null : v - e.constant[S]), color: "#111", name: S, w: 1.2 }], { stack: names.map((k, i) => ({ name: k, y: hist[k].slice(cut), color: PAL[i % PAL.length] })), from: from + cut, wide: window.innerWidth > 700 })}</div>
${e.rows.some(r => r.trace) ? `<details class="rx"><summary>Trace of the draws</summary><div class="charts">${e.rows.map(r => cell(r.name, r.trace.map((y, i) => ({ y, color: PAL[i], name: `Chain ${i + 1}`, w: 0.9 })), { sub: `R-hat ${f(r.rhat)}` })).join("")}</div><p class="hint">Every line is one chain${e.burn ? `; the first ${Math.round(100 * e.burn / e.draws)}% of the draws are not used` : ""}.</p></details>` : ""}`;
}
// the last periods of the data and the forecast in one chart: [lines, options]
function outlook(e, v, i) {
  const past = e.data[e.observed[i]].slice(-24), k = past.length, gap = Array(k - 1).fill(null), join = [...past].reverse().find(x => x !== null), low = [...past.map(x => x === null ? join : x), ...v.low], high = [...past.map(x => x === null ? join : x), ...v.high];
  return [[{ y: [...gap, join, ...v.mean], color: BLUE, name: "Forecast", dash: true }, { y: past, color: "#5b6880", name: "Data", w: 1.3 }], { band: { low, high }, from: e.periods - k + 1 }];
}
const future = (e, ci) => !e.forecast ? "" : `<h3>Forecast of the next ${e.forecast.periods} periods</h3><p class="hint">Mean and ${ci}% interval: the shocks of the future${e.draws ? ", the state of the economy and the parameters are" : " and the state of the economy are"} uncertain. The option forecast=12 of estimation sets another horizon.</p>${key([["#5b6880", "Data"], [BLUE, "Forecast", true]])}<div class="charts">${e.forecast.variables.map((v, i) => cell(v.name, ...outlook(e, v, i))).join("")}</div>`;
// a forecast on a path that the user fixes: from the end of the data (after an estimation) or from the steady state (conditional_forecast in the file)
const least = v => v.toLocaleString("en-US", { maximumFractionDigits: 4 }).replace("-", "−");
function charted(c, v) {
  const D = c.data || {}, past = D[v.name], end = c.data ? c.first + Object.values(D)[0].length : 1;
  if (!past) return [[{ y: v.mean, color: BLUE, name: "On the path" }, { y: v.without, color: ORANGE, name: "Without the path", dash: true, w: 1.4 }], { band: { low: v.low, high: v.high }, from: end }];
  const k = past.length, gap = Array(k - 1).fill(null), join = [...past].reverse().find(x => x !== null) ?? null, fill = a => [...past.map(x => x ?? join ?? a[0]), ...a];
  return [[{ y: [...gap, join, ...v.mean], color: BLUE, name: "On the path" }, { y: [...gap, join, ...v.without], color: ORANGE, name: "Without the path", dash: true, w: 1.4 }, { y: past, color: "#5b6880", name: "Data", w: 1.3 }], { band: { low: fill(v.low), high: fill(v.high) }, from: c.first }];
}
const pathText = c => `${Object.entries(c.paths).map(([v, p]) => `${v} follows ${p.length > 8 ? p.slice(0, 8).map(least).join(", ") + ", …" : p.map(least).join(", ")}`).join("; ")}. The shock${c.shocks.length > 1 ? "s" : ""} ${c.shocks.join(", ")} bring${c.shocks.length > 1 ? "" : "s"} ${Object.keys(c.paths).length > 1 ? "them" : "it"} there, a surprise in every period.`;
const implied = c => { const n = Math.max(...Object.values(c.paths).map(p => p.length)); return [["Period", ...c.implied.flatMap(q => [q.name, `${q.name}, in standard deviations`])], Array.from({ length: n }, (_, t) => [String(t + 1), ...c.implied.flatMap(q => [f(q.values[t]), q.std ? f(q.values[t] / q.std, 2) : "–"])])]; };
const onPath = c => !c ? "" : `<h3>Conditional forecast from ${esc(c.start)}</h3><p class="hint">${esc(pathText(c))} Shaded: ${Math.round(100 * c.conf)}% interval from the other shocks${c.random_after === false ? "" : "; after the path ends all shocks are random again"}.</p>${key([...(c.data ? [["#5b6880", "Data"]] : []), [BLUE, "On the path"], [ORANGE, "Without the path", true]])}<div class="charts">${c.variables.map(v => cell(v.name, ...charted(c, v))).join("")}</div>${table(...implied(c))}<div class="bar"><button class="btn2" id="cf-csv" type="button">Conditional forecast (CSV)</button></div>`;
const guess = (list, re) => list.find(v => re.test(v)) || list[list.length - 1];
function pathForm(j) {
  const e = j.estimation; if (j.solver !== "browser" || !e.forecast) return ""; const v = guess(e.observed, /^(int(erest)?|rate|ffr|fedfunds|policy.*|[ri](_?(obs|an|ann|n|t))?)$/i), sh = guess(Object.keys(e.smoothed_shocks), /(^|_)(r|i|m|mp|em|er)$/i), opt = (a, d) => a.map(x => `<option${x === d ? " selected" : ""}>${esc(x)}</option>`).join("");
  return `<h3>What if one series follows a path that you choose?</h3><div class="matchform"><label>Series<select id="cf-var">${opt(e.observed, v)}</select></label><label>Values, one per period<input type="text" id="cf-path" autocomplete="off" placeholder="0.5, 0.5, 0.25, 0"></label><label>Shock that moves it<select id="cf-shock">${opt(Object.keys(e.smoothed_shocks), sh)}</select></label><label>Periods to show<input id="cf-n" inputmode="numeric" autocomplete="off" placeholder="12"></label></div><div class="bar"><button class="btn2" id="cf-go" type="button">Compute the conditional forecast</button></div><p class="hint" id="cf-msg" role="status">In the units of the data. The last value of ${esc(v)} is ${least(+([...e.data[v]].reverse().find(x => x !== null) ?? 0).toPrecision(4))}.</p>`;
}
function wirePath(j) {
  const c = j.conditional_forecast; if ($("cf-csv")) $("cf-csv").onclick = () => give(csv(["variable", "period", "mean", "low", "high", "without_path"], c.variables.flatMap(v => v.mean.map((x, h) => [v.name, (c.data ? c.first + c.data[Object.keys(c.data)[0]].length - 1 : 0) + h + 1, x, v.low[h], v.high[h], v.without[h]]))), slug() + "_conditional_forecast.csv", "text/csv");
  if (!$("cf-go")) return; const msg = $("cf-msg"), last = () => { const y = j.estimation.data[$("cf-var").value]; msg.textContent = `In the units of the data. The last value of ${$("cf-var").value} is ${least(+([...y].reverse().find(x => x !== null) ?? 0).toPrecision(4))}.`; };
  $("cf-var").onchange = last; if (c && c.typed) { $("cf-var").value = c.typed[0]; $("cf-path").value = c.typed[1]; $("cf-shock").value = c.typed[2]; $("cf-n").value = c.typed[3]; }
  $("cf-go").onclick = async () => {
    const typed = [$("cf-var").value, $("cf-path").value, $("cf-shock").value, $("cf-n").value], path = typed[1].replace(/[−–]/g, "-").split(/[;,\s]+/).filter(Boolean).map(Number);
    if (!path.length || path.some(v => !isFinite(v)) || path.length > 100) { msg.textContent = "Write one number for each period, separated by commas, for example 0.5, 0.5, 0.25."; $("cf-path").focus(); return; }
    msg.textContent = "Computing…"; $("cf-go").disabled = true;
    try { const q = await L.scenario({ paths: { [typed[0]]: path }, shocks: [typed[2]], periods: parseInt(typed[3], 10) || 12 }); if (!q.ok) throw new Error(q.error); j.conditional_forecast = { ...q.conditional_forecast, typed }; draw(j, true); $("cf-out").scrollIntoView({ block: "nearest", behavior: "smooth" }); }
    catch (x) { msg.textContent = x.message; $("cf-go").disabled = false; }
  };
}
const futureTable = (e, ci) => [["Variable", "Periods ahead", "Mean", `${ci}% low`, `${ci}% high`], e.forecast.variables.flatMap(v => v.mean.map((x, h) => [v.name, String(h + 1), f(x), f(v.low[h]), f(v.high[h])]))];
let writer = null; const word = () => window.OESReport ? Promise.resolve() : writer = writer || new Promise((ok, no) => { const s = document.createElement("script"); s.src = "../report.js?v=20261224i"; s.onload = ok; s.onerror = () => { writer = null; no(new Error("The file writer could not be downloaded.")); }; document.head.append(s); });
async function picture(items, cols = 3) {      // items: [title, svg text]; one black-and-white figure as PNG
  const w = 320, h = 212, rows = Math.ceil(items.length / cols), W = w * cols, H = h * rows, left = w * Math.max(0, cols - items.length) / 2, svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="Times New Roman, Liberation Serif, serif"><rect width="100%" height="100%" fill="#fff"/>${items.map(([t, s], i) => `<g transform="translate(${left + w * (i % cols)},${h * Math.floor(i / cols)})"><text x="185" y="14" text-anchor="middle" font-size="13">${esc(t)}</text><g transform="translate(0,18)">${s.replace(/^<svg[^>]*>|<\/svg>$/g, "")}</g></g>`).join("")}</svg>`;
  const img = new Image(); await new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); }); const c = document.createElement("canvas"); c.width = W * 3; c.height = H * 3; const x = c.getContext("2d"); x.drawImage(img, 0, 0, c.width, c.height); const b = await new Promise(ok => c.toBlob(ok, "image/png")); return { png: new Uint8Array(await b.arrayBuffer()), w: c.width, h: c.height };
}
async function report(j) {
  const e = j.estimation, [columns, rows] = posterior(e), ci = Math.round(100 * e.conf), name = ((L.current() || {}).name) || "DSGE model", blocks = [], figs = [], Bay = e.method === "Bayesian"; let nt = 0, nf = 0; const P = text => blocks.push({ k: "p", text }), T = (title, columns, rows, note) => blocks.push({ k: "table", n: ++nt, title, columns, rows, foot: [], note }), F = async (title, items, cols) => { const at = figs.length; figs.push(await picture(items, cols)); blocks.push({ k: "fig", n: ++nf, index: at, title }); };
  blocks.push({ k: "h", text: "1. Data and estimation" });
  P(`The model has ${j.steady_state.length} endogenous variables and ${j.shocks.length} shocks. It is solved by a first-order approximation around its steady state. The observed variables are ${e.observed.join(", ")} (file ${e.file}, ${e.periods} periods${e.missing ? `, ${e.missing} missing values` : ""}). The Kalman filter gives the likelihood; ${e.diffuse ? "the states with a unit root start with an infinite variance, the others from their stationary distribution" : e.wide ? "every variable has a variance of 10 in the first period" : "it starts from the stationary distribution of the states"}.${e.presample ? ` The first ${e.presample} periods only start the filter.` : ""}`);
  P(Bay ? `The posterior mode is found with a quasi-Newton method. ${e.modes ? `The search starts from ${e.modes.length} points: the values of the file and draws from the prior. ` : ""}The log posterior at the mode is ${f(e.log_posterior_mode)}.${e.draws ? ` The posterior is sampled with the random-walk Metropolis-Hastings algorithm: ${e.chains} chain${e.chains > 1 ? "s" : ""} of ${e.draws.toLocaleString("en-US")} draws, of which the first ${e.burn.toLocaleString("en-US")} are dropped. The proposals are normal in unbounded coordinates (the logarithm or the logit of a parameter with bounds). Their covariance matrix starts from the inverse Hessian at the mode and is updated only while the dropped draws are made. The acceptance rate is ${e.acceptance.map(v => f(100 * v, 1) + "%").join(" and ")}.` : ""} The log data density is ${f(e.laplace)} (Laplace approximation)${e.draws ? ` and ${f(e.harmonic_mean)} (modified harmonic mean)` : ""}.` : `The parameters are estimated by maximum likelihood. The log likelihood is ${f(e.log_likelihood)}. The standard errors come from the inverse Hessian of the log likelihood.`);
  blocks.push({ k: "h", text: "2. Estimates" });
  if (e.draws) { T("Prior distributions", columns.slice(0, 4), rows.map(r => r.slice(0, 4))); T("Posterior distributions", ["Parameter", ...columns.slice(4)], rows.map(r => [r[0], ...r.slice(4)])); P(`Notes: ${ci}% low and high are the limits of the highest posterior density interval. R-hat compares the variance between and within the chains.`); } else T(Bay ? "Prior distributions and posterior mode" : "Maximum likelihood estimates", columns, rows);
  T("Fit", ["Observed variable", "Root mean squared error, one step ahead"], e.observed.map(v => [v, f(e.rmse[v])]));
  if (e.draws) await F("Prior (dashed) and posterior (solid) densities", e.rows.map(r => [r.name, dens(r, { mono: true }).match(/<svg[\s\S]*<\/svg>/)[0]]), 3);
  if (e.irfs) { const by = {}; e.irfs.forEach(d => (by[d.shock] = by[d.shock] || []).push(d)); for (const [s, D] of Object.entries(by)) await F(`Responses to a shock ${s} of one standard deviation: posterior mean and ${ci}% interval`, D.map(d => [d.variable, chart([{ y: d.values, name: "" }], { band: { low: d.low, high: d.high }, zero: true, mono: true })]), 3); }
  if (e.forecast) { await F(`Forecast of the next ${e.forecast.periods} periods (dashed) with ${ci}% interval`, e.forecast.variables.map((v, i) => { const [a, o] = outlook(e, v, i); return [v.name, chart(a, { ...o, mono: true })]; }), 3); T("Forecast", ...futureTable(e, ci)); }
  const c = j.conditional_forecast; if (c) { P(`Conditional forecast from ${c.start}: ${pathText(c)} The other shocks give the ${Math.round(100 * c.conf)}% interval.`); await F("Conditional forecast (solid, with interval) and forecast without the path (dashed)", c.variables.map(v => { const [a, o] = charted(c, v); return [v.name, chart(a, { ...o, mono: true })]; }), 3); T("Shocks that bring the series on the path", ...implied(c)); }
  await F("Smoothed shocks", Object.entries(e.smoothed_shocks).map(([v, y]) => [v, chart([{ y, name: v, w: 1 }], { mono: true, from: 1 })]), 3);
  const v = j.variance_decomposition; if (v) { blocks.push({ k: "h", text: "3. Properties of the estimated model" }); T("Share of the variance explained by each shock, in percent (HP-filtered, λ = 1600)", ["Variable", ...v.shocks], v.variables.map((x, i) => [x, ...v.share[i].map(q => f(100 * q, 1))])); }
  blocks.push({ k: "h", text: "Dynare file" }, { k: "code", text: j.mod || L.mod() });
  return [{ title: `${Bay ? "Bayesian" : "Maximum likelihood"} estimation: ${name}`, author: "", blocks }, figs];
}
// the estimated values as numbers in the calibration of the file
function useEstimates(j) {
  let mod = L.mod(); const left = [], e = j.estimation, val = r => e.draws ? r.mean : r.mode;
  e.rows.forEach(r => { const v = +val(r).toPrecision(8); if (r.kind === "param") { const a = L.assignment(mod, r.name); if (a) mod = mod.slice(0, a.from) + " " + v + mod.slice(a.to); else left.push(r.name); } else if (r.kind === "stderr") { const n = r.name.replace("stderr ", ""), re = new RegExp(`(\\bvar\\s+${n}\\s*;\\s*stderr\\s+)([^;]+)(;)`); if (re.test(mod)) mod = mod.replace(re, `$1${v}$3`); else left.push(r.name); } else left.push(r.name); });
  L.setMod(mod); return left;
}
function wireEstimation(j) {
  const e = j.estimation, msg = $("es-msg"), [head, rows] = posterior(e); $("es-ser").onchange = q => { EST.series = q.target.value; draw(j, true); }; $("es-span").onchange = q => { EST.span = +q.target.value; draw(j, true); };
  $("es-csv").onclick = () => give(csv(head, e.rows.map(r => e.method !== "Bayesian" ? [r.name, r.start, r.mode, r.mode_std, r.mode / r.mode_std] : e.draws ? [r.name, r.prior, r.prior_mean, r.prior_std, r.mode, r.mean, r.std, r.low, r.high, r.rhat, r.ess] : [r.name, r.prior, r.prior_mean, r.prior_std, r.mode, r.mode_std])), slug() + "_estimates.csv", "text/csv");
  if ($("es-fc")) $("es-fc").onclick = () => give(csv(["variable", "period", "mean", "low", "high"], e.forecast.variables.flatMap(v => v.mean.map((x, h) => [v.name, e.periods + h + 1, x, v.low[h], v.high[h]]))), slug() + "_forecast.csv", "text/csv");
  $("es-series").onclick = () => { const c = [...e.observed.flatMap(v => [[v, e.data[v]], [v + "_predicted", e.fitted[v]]]), ...Object.entries(e.smoothed_shocks), ...e.observed.flatMap(v => Object.entries(e.history[v]).map(([k, y]) => [`${v}_from_${k.replace(/\s+/g, "_").toLowerCase()}`, y]))]; give(csv(["period", ...c.map(q => q[0])], Array.from({ length: e.periods }, (_, i) => [i + 1, ...c.map(q => q[1][i])])), slug() + "_shocks_history.csv", "text/csv"); };
  const write = (kind, go) => async () => { msg.textContent = "Writing the report…"; try { await word(); const [doc, figs] = await report(j); go(doc, figs); msg.textContent = ""; } catch (x) { msg.textContent = x.message || "The report could not be written."; } };
  $("es-doc").onclick = write("doc", (d, g) => give(OESReport.docx(d, g), slug() + "_estimation.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"));
  $("es-tex").onclick = write("tex", (d, g) => give(OESReport.zip([["estimation.tex", OESReport.tex(d, g)], ...d.blocks.filter(b => b.k === "fig").map(b => [`figures/figure${b.n}.png`, g[b.index].png])]), slug() + "_estimation_latex.zip", "application/zip"));
  if ($("es-clear")) $("es-clear").onclick = () => { RUNS.length = 0; draw(j, true); };
  $("es-use").onclick = () => { const left = useEstimates(j); msg.textContent = `The ${e.draws ? "posterior means" : "estimates"} are now in the model file.${left.length ? ` Not written: ${left.join(", ")}.` : ""}`; };
}

// ---------------------------------------------------------------- policy and second order
const policy = p => p.kind === "osr" ? `<h3>Optimal simple rule</h3>${table(["Parameter", ...(p.parameters[0].start === undefined ? [] : ["Start"]), "Optimum"], p.parameters.map(q => [q.name, ...(q.start === undefined ? [] : [f(q.start, 4)]), f(q.value, 4)]))}${table(["", "Value"], [...(p.loss_start === undefined ? [] : [["Loss at the start", fmt(p.loss_start, 6)]]), ["Loss at the optimum", fmt(p.loss, 6)], ...(p.weights || []).map(w => [`Weight on the ${/,/.test(w.name) ? "covariance" : "variance"} of ${w.name}`, fmt(w.value, 4)])])}` : `<h3>Optimal policy without commitment</h3><p class="hint">The policy maker chooses ${esc((p.instruments || []).join(", ") || "the instrument")} again in every period (Markov-perfect equilibrium).</p>`;
const welfare = w => `<h3>Welfare under optimal policy</h3><p class="hint">Discounted sum of the planner's objective, ${w.order === 2 ? "second" : "first"}-order approximation.</p>${table(["", "Value"], [["At the steady state without shocks", fmt(w.steady, 6)], ["Unconditional mean", fmt(w.mean, 6)], ["Starting from the steady state", fmt(w.from_steady, 6)], ["Starting from the steady state, without past commitments (multipliers at zero)", fmt(w.from_zero, 6)]])}`;
const second = s => `<h3>Second-order approximation</h3>${table(["Variable", "Steady state", "Mean", "Mean minus steady state", "Effect of risk, constant term"], s.variables.map((v, i) => [v, fmt(s.steady_state[i], 6), s.mean[i] === null ? "–" : fmt(s.mean[i], 6), s.mean[i] === null ? "–" : fmt(s.mean[i] - s.steady_state[i], 6), fmt(s.risk[i], 6)]))}`;

const identification = q => `<h3>Identification</h3><p class="hint">Local identification at the ${esc(q.at)}, with ${esc(q.observed.join(", "))} observed. The standard error is the smallest one that ${q.periods} periods of data allow (from the information matrix, without the prior).</p>${table(["Parameter", "Value", "In the solution", "In the observed series", "Smallest std. error", ...(q.rows.some(r => r.prior_std !== null) ? ["Prior std."] : []), "Closest parameter", "Correlation of the estimates"], q.rows.map(r => [r.name, fmt(r.value), r.solution ? "identified" : "not identified", r.observed ? "identified" : "not identified", r.std === null ? "–" : fmt(r.std), ...(q.rows.some(x => x.prior_std !== null) ? [r.prior_std === null ? "∞" : fmt(r.prior_std)] : []), r.partner || "–", r.correlation === null ? "–" : f(r.correlation, 2)]))}${q.sets.length ? `<ul class="hint" style="margin:8px 0;padding-left:18px">${q.sets.map(s => `<li>${s.length > 1 ? `Only a combination of these is identified: <b>${esc(s.join(", "))}</b>.` : `<b>${esc(s[0])}</b> is not identified.`}</li>`).join("")}</ul>` : `<p class="hint">All ${q.rows.length} parameters are identified.</p>`}`;

// ---------------------------------------------------------------- report of any solved model: numbers and figures, no interpretation
const num = v => v === null || v === undefined || !isFinite(v) ? "–" : Math.abs(v) < 5e-13 ? "0" : String(+v.toPrecision(6)).replace("e-", "e−").replace(/^-/, "−");
async function resultReport(j) {
  const name = ((L.current() || {}).name) || "DSGE model", blocks = [], figs = []; let nt = 0, nf = 0, ns = 0; const H = t => blocks.push({ k: "h", text: `${++ns}. ${t}` }), P = text => blocks.push({ k: "p", text }), T = (title, columns, rows) => blocks.push({ k: "table", n: ++nt, title, columns, rows, foot: [] }), svg = h => h.match(/<svg[\s\S]*<\/svg>/)[0];
  const F = async (title, items) => { for (let i = 0; i < items.length; i += 12) { const at = figs.length; figs.push(await picture(items.slice(i, i + 12), 3)); blocks.push({ k: "fig", n: ++nf, index: at, title: title + (i ? " (continued)" : "") }); } };
  const s = j.simulation, occ = s && s.kind === "occbin", b = j.blanchard_kahn || {}, w = j.welfare, c = j.conditional_forecast, o = j.policy, q = j.identification, m = j.moments, v = j.variance_decomposition, irfs = j.irfs || [];
  H("Model");
  P(`The model has ${j.steady_state.length} endogenous variable${j.steady_state.length === 1 ? "" : "s"} and ${j.shocks.length} exogenous variable${j.shocks.length === 1 ? "" : "s"} (${j.shocks.join(", ")}). ${occ ? "It is simulated with the piecewise-linear method of Guerrieri and Iacoviello (2015)." : s ? `The nonlinear equations of all ${s.periods} periods are solved together (perfect foresight, Newton method).` : `It is solved by a ${j.second_order ? "second" : "first"}-order approximation around the steady state.`}${b.satisfied !== undefined && (b.eigenvalue_moduli || []).length ? ` ${b.n_unstable} eigenvalue${b.n_unstable === 1 ? " is" : "s are"} larger than one in modulus, for ${b.n_forward} forward-looking variable${b.n_forward === 1 ? "" : "s"}: the Blanchard-Kahn conditions are ${b.satisfied ? "" : "not "}satisfied.` : ""} Computations: ${j.solver === "browser" ? "OES site solver" : "Dynare 6 on GNU Octave"}.`);
  if (j.parameters.length) T("Parameters", ["Parameter", "Value"], j.parameters.map(x => [x.name, num(x.value)]));
  T("Steady state", ["Variable", "Value"], j.steady_state.map(x => [x.name, num(x.value)]));
  if (o || w || q) {
    H(q ? "Identification" : "Optimal policy");
    if (o && o.kind === "osr") { T("Optimal simple rule", ["Parameter", ...(o.parameters[0].start === undefined ? [] : ["Start"]), "Optimum"], o.parameters.map(x => [x.name, ...(x.start === undefined ? [] : [num(x.start)]), num(x.value)])); P(`${o.loss_start === undefined ? "" : `The loss is ${num(o.loss_start)} at the start and `}${o.loss_start === undefined ? "The loss is " : ""}${num(o.loss)} at the optimum.${(o.weights || []).length ? ` Weights: ${o.weights.map(x => `${x.name} ${num(x.value)}`).join("; ")}.` : ""}`); }
    else if (o) P(`The policy maker chooses ${(o.instruments || []).join(", ") || "the instrument"} again in every period (discretion, Markov-perfect equilibrium).`);
    if (w) T("Welfare: discounted sum of the planner's objective", ["", "Value"], [...(w.steady === null ? [] : [["Steady state without shocks", f(w.steady, 6)]]), ["Unconditional mean", f(w.mean, 6)], ["From the steady state", f(w.from_steady, 6)], ["From the steady state, multipliers at zero", f(w.from_zero, 6)]]);
    if (q) T(`Local identification, ${q.observed.join(", ")} observed`, ["Parameter", "Value", "In the solution", "In the observed series", "Smallest std. error"], q.rows.map(r => [r.name, num(r.value), r.solution ? "yes" : "no", r.observed ? "yes" : "no", num(r.std)]));
  }
  if (s) {
    H("Simulation"); if (occ) T("Periods in which a constraint binds", ["Constraint", "Number of periods", "First", "Last"], Object.entries(s.binding).map(([n, x]) => [n, String(x.reduce((a, y) => a + y, 0)), x.includes(1) ? String(x.indexOf(1)) : "–", x.includes(1) ? String(x.lastIndexOf(1)) : "–"]));
    const len = SIM.len && SIM.len < s.periods ? SIM.len : Math.min(s.periods, 80), cut = y => y.slice(0, len + 1), moved = s.shocks.filter(x => Math.max(...x.values) - Math.min(...x.values) > 1e-14);
    await F(occ ? "Simulated paths with the constraint (solid) and without it (dashed)" : "Simulated paths; dashed: steady state at the end", s.variables.slice(0, 48).map(x => [x.name, chart([{ y: cut(x.values) }, ...(occ ? [{ y: cut(x.linear), dash: true }] : [])], { mono: true, base: occ ? undefined : x.end })]));
    if (moved.length) await F("Exogenous variables of the simulation", moved.map(x => [x.name, chart([{ y: cut(x.values) }], { mono: true })]));
    if (!occ) T("Start and end of the simulation", ["Variable", "Start", "End"], s.variables.map(x => [x.name, num(x.start), num(x.end)]));
  }
  if (c) { H("Conditional forecast"); P(`Forecast from ${c.start}: ${pathText(c)} The other shocks give the ${Math.round(100 * c.conf)}% interval.`); await F("Conditional forecast (solid, with interval) and forecast without the path (dashed)", c.variables.map(x => { const [a, k] = charted(c, x); return [x.name, chart(a, { ...k, mono: true })]; })); T("Shocks that bring the variables on the path", ...implied(c)); }
  if (irfs.length) {
    H("Impulse responses"); const by = {}; let unit = ""; irfs.forEach(d => (by[d.shock] = by[d.shock] || []).push(d)); const S = d => { const [y, u] = L.unit(d); unit = u; return y; }; S(irfs[0]);
    P(`Responses to a shock of one standard deviation, ${unit === "x100" ? "multiplied by 100" : unit === "pss" ? "in percent of the steady state" : "in deviations from the steady state"}.${irfs.some(d => d.first_order) ? " Solid: second order. Dashed: first order." : ""}`);
    for (const [k, ds] of Object.entries(by).slice(0, 20)) await F(`Responses to ${k}`, ds.map(d => [d.variable, chart([{ y: S(d) }, ...(d.first_order ? [{ y: S({ ...d, values: d.first_order }), dash: true }] : [])], { mono: true, zero: true })]));
  }
  if (j.second_order) T("Second-order approximation", ["Variable", "Steady state", "Mean", "Mean minus steady state"], j.second_order.variables.map((x, i) => [x, f(j.second_order.steady_state[i], 6), f(j.second_order.mean[i], 6), j.second_order.mean[i] === null ? "–" : num(j.second_order.mean[i] - j.second_order.steady_state[i])]));
  if (m && m.variables) {
    H("Moments"); T("Theoretical moments", ["Variable", "Standard deviation", "Variance", "Autocorrelation, lag 1"], m.variables.map((x, i) => [x, num(m.std[i]), num(m.variance[i]), m.autocorrelation && m.autocorrelation[i] ? f(m.autocorrelation[i][0]) : "–"]));
    if (m.variables.length > 1 && m.variables.length <= 9) T("Correlations", ["", ...m.variables], m.variables.map((x, i) => [x, ...m.correlation[i].map(y => f(y))]));
    if (v && v.shocks.length <= 9) T("Share of the variance explained by each shock, in percent (HP-filtered, λ = 1600)", ["Variable", ...v.shocks], v.variables.map((x, i) => [x, ...v.share[i].map(y => f(100 * y, 1))]));
  }
  blocks.push({ k: "h", text: "Dynare file" }, { k: "code", text: j.mod || L.mod() });
  return [{ title: name === "DSGE model" ? "DSGE model: results" : `${name}: results`, author: "", blocks }, figs];
}
function wireReport(j) {
  $("rep-bar").hidden = !!j.estimation; const msg = $("rep-msg"); msg.textContent = ""; j.mod = j.mod || L.mod();
  const write = go => async () => { msg.textContent = "Writing the report…"; try { await word(); const [doc, figs] = await resultReport(j); go(doc, figs); msg.textContent = ""; } catch (x) { msg.textContent = x.message || "The report could not be written."; } };
  $("rep-doc").onclick = write((d, g) => give(OESReport.docx(d, g), slug() + "_results.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"));
  $("rep-tex").onclick = write((d, g) => give(OESReport.zip([["results.tex", OESReport.tex(d, g)], ...d.blocks.filter(b => b.k === "fig").map(b => [`figures/figure${b.n}.png`, g[b.index].png])]), slug() + "_results_latex.zip", "application/zip"));
}

// ---------------------------------------------------------------- optimal policy in place of the policy rule: the same file with ramsey_model
// comments become blanks, so that every position in the masked text is the same position in the file
const masked = t => t.replace(/\/\*[\s\S]*?\*\/|\/\/[^\n]*|%[^\n]*/g, c => c.replace(/[^\n]/g, " "));
function modelEquations(mod) {
  const t = masked(mod), m = /(^|[;\s])model\s*(\([^)]*\))?\s*;/.exec(t); if (!m) return null; const from = m.index + m[0].length, out = []; let a = from, depth = 0, quote = "";
  for (let i = from; i < t.length; i++) {
    const c = t[i]; if (quote) { if (c === quote) quote = ""; continue; } if ((c === "'" || c === '"') && depth) { quote = c; continue; } if (c === "[") depth++; if (c === "]") depth--; if (c !== ";" || depth) continue;
    const raw = t.slice(a, i), text = raw.replace(/\[[^\]]*\]/g, " ").replace(/\s+/g, " ").trim(); if (/^end$/i.test(text)) return { list: out, start: m.index + m[1].length, end: i + 1, linear: /linear/.test(m[2] || "") };
    if (text && text[0] !== "#") out.push({ from: a + raw.length - raw.trimStart().length, to: i + 1, text }); a = i + 1;
  }
  return null;
}
function planned(mod, k, { instrument, beta, goal }) {
  const q = modelEquations(mod), e = q.list[k], cuts = [[e.from, e.to, `// the policy rule was here: ${e.text.slice(0, 160)}`]], t = masked(mod), rest = t.slice(q.start, e.from) + t.slice(e.to, q.end), left = [];
  // shocks that only the rule used
  for (const m of t.matchAll(/(^|[;\s])varexo\b([^;]*);/g)) { const body = m[2].replace(/\([^()]*\)|\$[^$]*\$|'[^']*'/g, " "), names = body.split(/[\s,]+/).filter(Boolean), gone = names.filter(n => !new RegExp(`\\b${n}\\b`).test(rest)); if (!gone.length) continue; left.push(...gone); const from = m.index + m[1].length, stay = names.filter(n => !gone.includes(n)); cuts.push([from, m.index + m[0].length, stay.length ? `varexo ${stay.join(" ")};` : ""]); }
  for (const m of t.matchAll(/(^|[;\s])shocks\s*(\([^)]*\))?\s*;([\s\S]*?)(^|[;\s])end\s*;/g)) { const at = m.index + m[0].indexOf(";", m[1].length) + 1; for (const x of m[3].matchAll(/\b(var|corr)\s+([^;=]*)(=[^;]*)?;(\s*(stderr|periods)[^;]*;(\s*values[^;]*;)?)?/g)) if (left.some(n => new RegExp(`\\b${n}\\b`).test(x[2]))) cuts.push([at + x.index, at + x.index + x[0].length, ""]); }
  // steady_state_model gives the steady state of the rule: its values are now starting values
  const pars = (/(^|[;\s])parameters\b([^;]*);/.exec(t) || ["", "", ""])[2].split(/[\s,]+/), b = /(^|[;\s])steady_state_model\s*;([\s\S]*?)(^|[;\s])end\s*;/.exec(t);
  if (b && !b[2].split(";").some(x => pars.includes(x.split("=")[0].trim()))) { const at = b.index + b[1].length; cuts.push([at, at + "steady_state_model".length, "initval"]); }
  const next = /(^|[;\s])(steady|check|stoch_simul)\b/g; next.lastIndex = q.end; const s = next.exec(t), at = s ? s.index + s[1].length : mod.length; cuts.push([at, at, `planner_objective(${goal});\nramsey_model(planner_discount=${beta}, instruments=(${instrument}));\n`]);
  return cuts.sort((x, y) => y[0] - x[0]).reduce((a, [from, to, by]) => a.slice(0, from) + by + a.slice(to), mod) + (s && /\bstoch_simul\b/.test(t.slice(at)) ? "" : "\nsteady;\nstoch_simul(order=1, irf=40);\n");
}
function optimal(j) {
  const O = $("opt-box"), mod = j.mod || L.mod(), q = modelEquations(mod), t = masked(mod); O.hidden = !q || !q.list.length || !!j.estimation || !!j.simulation || !!j.identification || !!j.policy || /\b(ramsey_model|planner_objective)\b/.test(t) || !(j.irfs || []).length; O.innerHTML = ""; if (O.hidden) return;
  const V = j.steady_state.map(v => v.name), ss = Object.fromEntries(j.steady_state.map(v => [v.name, v.value])), m = (L.current() || {}).match || {}, find = (k, re) => V.includes(m[k]) ? m[k] : V.find(x => re.test(x)) || "";
  const isRule = e => /\b(phi|psi|gamma|alpha|r|rho)_?(pi|p|infl)\w*\b/i.test(e.text) && /\b(R|i|r|rn|inom|rnom|int|ffr)(_\w+)?\b/.test(e.text); let k = q.list.findIndex(isRule); const lhs = k < 0 ? "" : (q.list[k].text.match(/[A-Za-z_]\w*/g) || []).find(x => V.includes(x)), rate = lhs || find("R", /^(R|i|r)$/) || V[0], pi = find("pi", /^(pi|infl)/i), y = find("y", /^(ygap|x|y)$/i), part = v => Math.abs(ss[v]) < 1e-9 ? v : `(${v}/${+ss[v].toPrecision(10)}-1)`, beta = (j.parameters.find(p => /^(beta|betta|bet)$/i.test(p.name)) || {}).name || "0.99", goal = pi && y ? `${part(pi)}^2 + 0.05*${part(y)}^2` : "";
  if (k < 0) k = q.list.length - 1;
  O.innerHTML = `<details class="rx" id="op"><summary>Optimal policy instead of the rule</summary><p class="hint" style="margin:8px 0">Takes the policy rule out of the file and solves for the policy that is best for the objective, with commitment (ramsey_model). The responses under the rule stay in the charts. The objective can be a loss, as here, or the utility of households; it may use every variable of the model without leads and lags.</p><div class="matchform"><label style="grid-column:1/-1">Equation that is taken out<select id="op-eq">${q.list.map((e, i) => `<option value="${i}"${i === k ? " selected" : ""}>${esc(e.text.length > 110 ? e.text.slice(0, 107) + "…" : e.text)}</option>`).join("")}</select></label><label style="grid-column:1/-1">Objective in each period<input type="text" id="op-goal" autocomplete="off" value="${esc(goal)}"></label><label>Policy instrument<select id="op-i">${V.map(v => `<option${v === rate ? " selected" : ""}>${esc(v)}</option>`).join("")}</select></label><label>Discount factor<input type="text" id="op-b" autocomplete="off" value="${esc(beta)}"></label></div><div class="bar"><button class="btn2" id="op-run" type="button">Solve with optimal policy</button></div><p class="hint" id="op-msg" role="status">The new file replaces the one in the editor.</p></details>`;
  $("op-run").onclick = () => { const goal = $("op-goal").value.trim().replace(/;+$/, ""); if (!goal) { $("op-msg").textContent = "Write the objective, for example pi^2 + 0.25*y^2."; $("op-goal").focus(); return; } L.keepAs("Policy rule"); L.setMod(planned(mod, +$("op-eq").value, { instrument: $("op-i").value, beta: $("op-b").value.trim() || "0.99", goal })); L.run(); };
}

// ---------------------------------------------------------------- everything together
function draw(j, stay) {
  const y = stay ? window.scrollY : 0; CHARTS = [];
  box.innerHTML = [j.simulation && simulation(j), j.estimation && estimation(j), !j.estimation && onPath(j.conditional_forecast), j.policy && policy(j.policy), j.identification && identification(j.identification), j.welfare && welfare(j.welfare), j.second_order && second(j.second_order)].filter(Boolean).join(""); box.hidden = !box.innerHTML;
  if (j.simulation) wireSimulation(j); if (j.estimation) wireEstimation(j); if (j.estimation || j.conditional_forecast) wirePath(j); if (stay) window.scrollTo(0, y);
  $("irf-block").hidden = !!((j.simulation || j.second_order || j.identification) && !(j.irfs || []).length); $("irf-title").textContent = j.estimation ? `Impulse responses at the ${j.estimation.at}` : "Impulse responses"; $("irf-order").hidden = !(j.irfs || []).some(d => d.first_order);
}
L.extra = j => { SIM.all = false; if (j.estimation) remember(j); draw(j); wireReport(j); optimal(j); };

// ---------------------------------------------------------------- data and settings of an estimation
const panel = $("est-box"), SITE = "../../", KNOWN = { us_small_demeaned: ["dsge-guide/data/us_small_demeaned.csv", "US data of the DSGE Guide, 1966–2007"], us_medium_demeaned: ["dsge-guide/data/us_medium_demeaned.csv", "US data of the DSGE Guide, 1966–2007"], est_data: ["teaching/dsge-modelling/code/data/est_data.csv", "simulated data of the DSGE course"], hab_data: ["teaching/dsge-modelling/code/data/hab_data.csv", "simulated data of the DSGE course"] };
let DATA = null, seen = null, want = null; const FETCHED = {};
const plain = t => t.replace(/\/\*[\s\S]*?\*\//g, " ").replace(/(\/\/|%)[^\n]*/g, " ");
function read(mod) {
  const t = plain(mod), m = /(^|;|\s)estimation\s*(\(([^;]*?)\))?[^;()]*;/.exec(t); if (!m) return null; const o = m[3] || "", g = k => (new RegExp(`(?:^|[,\\s])${k}\\s*=\\s*([^,\\s)]+)`).exec(o) || [])[1], file = (g("datafile") || "").replace(/['"]/g, ""), obs = ((/(?:^|;|\s)varobs\s+([^;]+);/.exec(t) || [])[1] || "").trim().split(/[\s,]+/).filter(Boolean), at = t.indexOf("estimated_params"), prior = /_pdf\b/i.test(t.slice(at < 0 ? 0 : at));
  return { file, base: file.split("/").pop().replace(/\.\w+$/, ""), obs, prior, draws: +(g("mh_replic") || 20000), chains: +(g("mh_nblocks") || 2) };
}
function rowsOf(text) { const l = text.trim().split(/\r?\n/), s = [",", ";", "\t"].sort((a, b) => l[0].split(b).length - l[0].split(a).length)[0]; return { head: l[0].split(s).map(c => c.trim().replace(/^"|"$/g, "")), n: l.length - 1 }; }
function paint() {
  const w = want; panel.hidden = !w; if (!w) return; const k = KNOWN[w.base], b = $("eb-info"); let t;
  if (DATA) { let ok = ""; if (DATA.text) { const r = rowsOf(DATA.text), miss = w.obs.filter(v => !r.head.includes(v)); ok = miss.length ? ` <b style="color:var(--bad)">No column named ${esc(miss.join(", "))}.</b> The file has: ${esc(r.head.slice(0, 12).join(", "))}.` : ` ${r.n} periods, with ${esc(w.obs.join(", "))}.`; } t = `<b>${esc(DATA.name)}</b>.${ok}`; }
  else if (k) t = `<b>${esc(w.file)}</b>: ${esc(k[1])}, loaded from this site. You can choose your own file instead.`;
  else t = `Choose the file <b>${esc(w.file || "with your data")}</b> from your computer. The first row must hold the names ${esc(w.obs.join(", ") || "given in varobs")}. CSV, Excel (.xlsx), .mat and .m files work.`;
  b.innerHTML = t; $("eb-draws").placeholder = String(w.draws); $("eb-chains").placeholder = String(w.chains); $("eb-draws").disabled = $("eb-chains").disabled = !w.prior || $("eb-mode").checked; $("eb-mode").disabled = !w.prior;
}
setInterval(() => { const m = $("mod").value; if (m === seen) return; seen = m; const w = read(m); if (w && want && w.base !== want.base) DATA = null; want = w; paint(); }, 400);
$("eb-mode").onchange = paint; $("eb-pick").onclick = () => $("eb-file").click();
$("eb-file").onchange = async e => { const x = e.target.files[0]; e.target.value = ""; if (!x) return; if (x.size > 2e7) { $("eb-info").textContent = "The file is larger than 20 MB."; return; } const bytes = await x.arrayBuffer(); DATA = { name: x.name, bytes, text: /\.(csv|txt|tsv)$/i.test(x.name) ? new TextDecoder().decode(bytes) : "" }; paint(); };
// from the designer: a first estimation with few draws; the fields under the file change that
L.estimate = mod => { L.setMod(mod); if (!$("eb-draws").value) $("eb-draws").value = "2000"; want = read(mod); DATA = null; paint(); L.run(); };
L.needs = async mod => {
  const w = read(mod); if (!w) return {}; want = w; paint(); let d = DATA; const int = (id, lo, hi) => { const v = parseInt($(id).value.replace(/[,\s]/g, ""), 10); return isFinite(v) ? Math.min(hi, Math.max(lo, v)) : undefined; };
  if (!d && KNOWN[w.base]) { if (!FETCHED[w.base]) { const r = await window.fetch(SITE + KNOWN[w.base][0]); if (!r.ok) throw new Error("The data file could not be downloaded."); FETCHED[w.base] = { name: w.base + ".csv", bytes: await r.arrayBuffer() }; } d = FETCHED[w.base]; }
  if (!d) { panel.scrollIntoView({ block: "center" }); throw new Error(`This model is estimated with data. Choose the file ${w.file || "with your data"} above, then run the model again.`); }
  return { estimation: true, files: { [d.name]: d.bytes }, settings: { draws: $("eb-mode").checked ? 0 : int("eb-draws", 100, 200000), chains: int("eb-chains", 1, 8), starts: int("eb-starts", 1, 20) } };
};
})();
