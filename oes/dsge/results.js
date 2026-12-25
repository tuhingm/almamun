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
let EST = { series: "", span: 0 };
function posterior(e) {
  const mc = !!e.draws, B = e.method === "Bayesian", ci = Math.round(100 * e.conf);
  if (!B) return [["Parameter", "Start", "Estimate", "Std. error", "t-statistic"], e.rows.map(r => [r.name, f(r.start), f(r.mode), f(r.mode_std), f(r.mode / r.mode_std, 2)])];
  const prior = r => [r.name, SHAPE[r.prior] || r.prior, f(r.prior_mean), r.prior_std === null ? "∞" : f(r.prior_std)];
  return mc ? [["Parameter", "Prior", "Prior mean", "Prior std.", "Mode", "Mean", "Std.", `${ci}% low`, `${ci}% high`, "R-hat", "Effective draws"], e.rows.map(r => [...prior(r), f(r.mode), f(r.mean), f(r.std), f(r.low), f(r.high), f(r.rhat), r.ess === null ? "–" : Math.round(r.ess).toLocaleString("en-US")])]
    : [["Parameter", "Prior", "Prior mean", "Prior std.", "Mode", "Std. at the mode"], e.rows.map(r => [...prior(r), f(r.mode), f(r.mode_std)])];
}
const facts = e => [["Data", `${e.file}, ${e.periods} periods${e.missing ? `, ${e.missing} missing values` : ""}`], ["Observed variables", e.observed.join(", ")], [`Log likelihood at the ${e.at}`, f(e.log_likelihood)], ...(e.method === "Bayesian" ? [["Log posterior at the mode", f(e.log_posterior_mode)], ["Log data density, Laplace approximation", f(e.laplace)]] : []), ...(e.draws ? [["Log data density, modified harmonic mean", f(e.harmonic_mean)], ["Draws", `${e.chains} chain${e.chains > 1 ? "s" : ""} of ${e.draws.toLocaleString("en-US")}, the first ${e.burn.toLocaleString("en-US")} of each dropped`], ["Acceptance rate", e.acceptance.map(v => f(100 * v, 1) + "%").join(", ")]] : []), ["Model evaluations", e.evaluations.toLocaleString("en-US")], ["Time", e.seconds < 90 ? `${Math.round(e.seconds)} s` : `${(e.seconds / 60).toFixed(1)} min`]];
const dens = (r, o = {}) => cell(r.name, [...(r.density ? [{ x: r.density[0], y: r.density[1], color: BLUE, name: "Posterior" }] : []), ...(r.prior_density ? [{ x: r.prior_density[0], y: r.prior_density[1], color: ORANGE, dash: true, name: "Prior" }] : [])], { zero: true, ...o });
function estimation(j) {
  const e = j.estimation, [head, rows] = posterior(e), S = e.observed.includes(EST.series) ? EST.series : e.observed[0], hist = e.history[S], n = e.periods, names = Object.keys(hist), ci = Math.round(100 * e.conf), from = 1, cut = EST.span && EST.span < n ? n - EST.span : 0, irf = {}; (e.irfs || []).forEach(d => (irf[d.shock] = irf[d.shock] || []).push(d));
  return `<h3>${e.method === "Bayesian" ? "Prior and posterior" : "Maximum likelihood estimates"}</h3>${table(head, rows, e.method === "Bayesian" ? 2 : 1)}
<div class="bar"><button class="btn2" id="es-doc" type="button">Report (Word)</button><button class="btn2" id="es-tex" type="button">Report (LaTeX)</button><button class="btn2" id="es-csv" type="button">Table (CSV)</button><button class="btn2" id="es-series" type="button">Shocks and history (CSV)</button><button class="btn2" id="es-use" type="button">Put the estimates into the file</button></div><p class="hint" id="es-msg" role="status"></p>
<div class="dl-facts">${table(["", "Value"], facts(e))}</div>
${e.rows.some(r => r.density) ? `<h3>Prior and posterior densities</h3>${key([[BLUE, "Posterior"], [ORANGE, "Prior", true]])}<div class="charts">${e.rows.map(r => dens(r)).join("")}</div>` : ""}
${e.irfs ? Object.entries(irf).map(([s, D], i) => `${i ? "" : `<h3>Impulse responses with ${ci}% bands</h3><p class="hint">Mean and ${ci}% interval over draws from the posterior, for a shock of one standard deviation, in the units of the model.</p>`}<p class="hint" style="margin:12px 0 0"><b>Shock: ${esc(s)}</b></p><div class="charts">${D.map(d => cell(d.variable, [{ y: d.values, color: BLUE, name: "Mean" }], { band: { low: d.low, high: d.high }, zero: true, word: "Quarter" })).join("")}</div>`).join("") : ""}
<h3>Data and one-step-ahead prediction</h3>${key([["#5b6880", "Data"], [BLUE, "Prediction one period ahead", true]])}<div class="charts">${e.observed.map(v => cell(v, [{ y: e.fitted[v], color: BLUE, dash: true, name: "Prediction", w: 1.3 }, { y: e.data[v], color: "#5b6880", name: "Data", w: 1.3 }], { from, sub: `root mean squared error ${f(e.rmse[v])}` })).join("")}</div>
<h3>Smoothed shocks</h3><div class="charts">${Object.entries(e.smoothed_shocks).map(([v, y]) => cell(v, [{ y, color: BLUE, name: v, w: 1.3 }], { from })).join("")}</div>
<h3>Historical decomposition</h3><div class="unit"><label for="es-ser">Series:</label><select id="es-ser">${e.observed.map(v => `<option${v === S ? " selected" : ""}>${esc(v)}</option>`).join("")}</select><label for="es-span">Periods:</label><select id="es-span"><option value="0">All ${n}</option>${[40, 80].filter(k => k < n).map(k => `<option value="${k}"${EST.span === k ? " selected" : ""}>Last ${k}</option>`).join("")}</select></div>
${key(names.map((k, i) => [PAL[i % PAL.length], k, "area"]).concat([["#111", `${S}, deviation from its mean in the model`]]))}<div class="chart dl-wide">${chart([{ y: e.data[S].slice(cut).map(v => v === null ? null : v - e.constant[S]), color: "#111", name: S, w: 1.2 }], { stack: names.map((k, i) => ({ name: k, y: hist[k].slice(cut), color: PAL[i % PAL.length] })), from: from + cut, wide: window.innerWidth > 700 })}</div>
${e.rows.some(r => r.trace) ? `<details class="rx"><summary>Trace of the draws</summary><div class="charts">${e.rows.map(r => cell(r.name, r.trace.map((y, i) => ({ y, color: PAL[i], name: `Chain ${i + 1}`, w: 0.9 })), { sub: `R-hat ${f(r.rhat)}` })).join("")}</div><p class="hint">Every line is one chain${e.burn ? `; the first ${Math.round(100 * e.burn / e.draws)}% of the draws are not used` : ""}.</p></details>` : ""}`;
}
let writer = null; const word = () => window.OESReport ? Promise.resolve() : writer = writer || new Promise((ok, no) => { const s = document.createElement("script"); s.src = "../report.js?v=20261224i"; s.onload = ok; s.onerror = () => { writer = null; no(new Error("The file writer could not be downloaded.")); }; document.head.append(s); });
async function picture(items, cols = 3) {      // items: [title, svg text]; one black-and-white figure as PNG
  const w = 320, h = 212, rows = Math.ceil(items.length / cols), W = w * Math.min(cols, items.length), H = h * rows, svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="Times New Roman, Liberation Serif, serif"><rect width="100%" height="100%" fill="#fff"/>${items.map(([t, s], i) => `<g transform="translate(${w * (i % cols)},${h * Math.floor(i / cols)})"><text x="185" y="14" text-anchor="middle" font-size="13">${esc(t)}</text><g transform="translate(0,18)">${s.replace(/^<svg[^>]*>|<\/svg>$/g, "")}</g></g>`).join("")}</svg>`;
  const img = new Image(); await new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); }); const c = document.createElement("canvas"); c.width = W * 3; c.height = H * 3; const x = c.getContext("2d"); x.drawImage(img, 0, 0, c.width, c.height); const b = await new Promise(ok => c.toBlob(ok, "image/png")); return { png: new Uint8Array(await b.arrayBuffer()), w: c.width, h: c.height };
}
async function report(j) {
  const e = j.estimation, [columns, rows] = posterior(e), ci = Math.round(100 * e.conf), name = ((L.current() || {}).name) || "DSGE model", blocks = [], figs = [], Bay = e.method === "Bayesian"; let nt = 0, nf = 0; const P = text => blocks.push({ k: "p", text }), T = (title, columns, rows, note) => blocks.push({ k: "table", n: ++nt, title, columns, rows, foot: [], note }), F = async (title, items, cols) => { const at = figs.length; figs.push(await picture(items, cols)); blocks.push({ k: "fig", n: ++nf, index: at, title }); };
  blocks.push({ k: "h", text: "1. Data and estimation" });
  P(`The model has ${j.steady_state.length} endogenous variables and ${j.shocks.length} shocks. It is solved by a first-order approximation around its steady state. The observed variables are ${e.observed.join(", ")} (file ${e.file}, ${e.periods} periods${e.missing ? `, ${e.missing} missing values` : ""}). The Kalman filter gives the likelihood; it starts from the stationary distribution of the states.`);
  P(Bay ? `The posterior mode is found with a quasi-Newton method. The log posterior at the mode is ${f(e.log_posterior_mode)}.${e.draws ? ` The posterior is sampled with the random-walk Metropolis-Hastings algorithm: ${e.chains} chain${e.chains > 1 ? "s" : ""} of ${e.draws.toLocaleString("en-US")} draws, of which the first ${e.burn.toLocaleString("en-US")} are dropped. The proposals are normal in unbounded coordinates (the logarithm or the logit of a parameter with bounds). Their covariance matrix starts from the inverse Hessian at the mode and is updated only while the dropped draws are made. The acceptance rate is ${e.acceptance.map(v => f(100 * v, 1) + "%").join(" and ")}.` : ""} The log data density is ${f(e.laplace)} (Laplace approximation)${e.draws ? ` and ${f(e.harmonic_mean)} (modified harmonic mean)` : ""}.` : `The parameters are estimated by maximum likelihood. The log likelihood is ${f(e.log_likelihood)}. The standard errors come from the inverse Hessian of the log likelihood.`);
  blocks.push({ k: "h", text: "2. Estimates" });
  if (e.draws) { T("Prior distributions", columns.slice(0, 4), rows.map(r => r.slice(0, 4))); T("Posterior distributions", ["Parameter", ...columns.slice(4)], rows.map(r => [r[0], ...r.slice(4)])); P(`Notes: ${ci}% low and high are the limits of the highest posterior density interval. R-hat compares the variance between and within the chains.`); } else T(Bay ? "Prior distributions and posterior mode" : "Maximum likelihood estimates", columns, rows);
  T("Fit", ["Observed variable", "Root mean squared error, one step ahead"], e.observed.map(v => [v, f(e.rmse[v])]));
  if (e.draws) await F("Prior (dashed) and posterior (solid) densities", e.rows.map(r => [r.name, dens(r, { mono: true }).match(/<svg[\s\S]*<\/svg>/)[0]]), 3);
  if (e.irfs) { const by = {}; e.irfs.forEach(d => (by[d.shock] = by[d.shock] || []).push(d)); for (const [s, D] of Object.entries(by)) await F(`Responses to a shock ${s} of one standard deviation: posterior mean and ${ci}% interval`, D.map(d => [d.variable, chart([{ y: d.values, name: "" }], { band: { low: d.low, high: d.high }, zero: true, mono: true })]), 3); }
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
  $("es-series").onclick = () => { const c = [...e.observed.flatMap(v => [[v, e.data[v]], [v + "_predicted", e.fitted[v]]]), ...Object.entries(e.smoothed_shocks), ...e.observed.flatMap(v => Object.entries(e.history[v]).map(([k, y]) => [`${v}_from_${k.replace(/\s+/g, "_").toLowerCase()}`, y]))]; give(csv(["period", ...c.map(q => q[0])], Array.from({ length: e.periods }, (_, i) => [i + 1, ...c.map(q => q[1][i])])), slug() + "_shocks_history.csv", "text/csv"); };
  const write = (kind, go) => async () => { msg.textContent = "Writing the report…"; try { await word(); const [doc, figs] = await report(j); go(doc, figs); msg.textContent = ""; } catch (x) { msg.textContent = x.message || "The report could not be written."; } };
  $("es-doc").onclick = write("doc", (d, g) => give(OESReport.docx(d, g), slug() + "_estimation.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"));
  $("es-tex").onclick = write("tex", (d, g) => give(OESReport.zip([["estimation.tex", OESReport.tex(d, g)], ...d.blocks.filter(b => b.k === "fig").map(b => [`figures/figure${b.n}.png`, g[b.index].png])]), slug() + "_estimation_latex.zip", "application/zip"));
  $("es-use").onclick = () => { const left = useEstimates(j); msg.textContent = `The ${e.draws ? "posterior means" : "estimates"} are now in the model file.${left.length ? ` Not written: ${left.join(", ")}.` : ""}`; };
}

// ---------------------------------------------------------------- policy and second order
const policy = p => p.kind === "osr" ? `<h3>Optimal simple rule</h3>${table(["Parameter", ...(p.parameters[0].start === undefined ? [] : ["Start"]), "Optimum"], p.parameters.map(q => [q.name, ...(q.start === undefined ? [] : [f(q.start, 4)]), f(q.value, 4)]))}${table(["", "Value"], [...(p.loss_start === undefined ? [] : [["Loss at the start", fmt(p.loss_start, 6)]]), ["Loss at the optimum", fmt(p.loss, 6)], ...(p.weights || []).map(w => [`Weight on the ${/,/.test(w.name) ? "covariance" : "variance"} of ${w.name}`, fmt(w.value, 4)])])}` : `<h3>Optimal policy without commitment</h3><p class="hint">The policy maker chooses ${esc((p.instruments || []).join(", ") || "the instrument")} again in every period (Markov-perfect equilibrium).</p>`;
const second = s => `<h3>Second-order approximation</h3>${table(["Variable", "Steady state", "Mean", "Mean minus steady state", "Effect of risk, constant term"], s.variables.map((v, i) => [v, fmt(s.steady_state[i], 6), s.mean[i] === null ? "–" : fmt(s.mean[i], 6), s.mean[i] === null ? "–" : fmt(s.mean[i] - s.steady_state[i], 6), fmt(s.risk[i], 6)]))}`;

// ---------------------------------------------------------------- everything together
function draw(j, stay) {
  const y = stay ? window.scrollY : 0; CHARTS = [];
  box.innerHTML = [j.simulation && simulation(j), j.estimation && estimation(j), j.policy && policy(j.policy), j.second_order && second(j.second_order)].filter(Boolean).join(""); box.hidden = !box.innerHTML;
  if (j.simulation) wireSimulation(j); if (j.estimation) wireEstimation(j); if (stay) window.scrollTo(0, y);
  $("irf-block").hidden = !!((j.simulation || j.second_order) && !(j.irfs || []).length); $("irf-title").textContent = j.estimation ? `Impulse responses at the ${j.estimation.at}` : "Impulse responses"; $("irf-order").hidden = !(j.irfs || []).some(d => d.first_order);
}
L.extra = j => { SIM.all = false; draw(j); };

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
  return { estimation: true, files: { [d.name]: d.bytes }, settings: { draws: $("eb-mode").checked ? 0 : int("eb-draws", 100, 200000), chains: int("eb-chains", 1, 8) } };
};
})();
