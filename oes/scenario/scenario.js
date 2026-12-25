/* Designed and implemented by Dr Tuhin Al Mamun.
   Equation systems and scenarios: the page around system.py. */
(function () {
"use strict";
const $ = id => document.getElementById(id), esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const BLUE = "#0033a0", ORANGE = "#d9822b", GREY = "#5b6880", box = $("more");
const f = (v, d = 3) => v === null || v === undefined || !isFinite(v) ? "–" : (Math.abs(v) >= 1e5 ? v.toLocaleString("en-US", { maximumFractionDigits: 0 }) : v !== 0 && Math.abs(v) < 0.5 * 10 ** -d ? v.toExponential(1) : v.toFixed(d)).replace(/^-/, "−");
const give = (data, name, type = "text/plain") => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
const store = { get(k) { try { return localStorage.getItem("oes-scenario-" + k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem("oes-scenario-" + k, v); } catch (e) { /* kept for this visit only */ } } };
const YEAR = $("year"); if (YEAR) YEAR.textContent = new Date().getFullYear();

// ---------------------------------------------------------------- the solver
let worker = null, jobs = 0; const waiting = {};
function getWorker() {
  if (worker) return worker; worker = new Worker("scenario-worker.js?v=20261225p");
  worker.onmessage = e => { const m = e.data; if (m.type === "status") { $("status-text").textContent = m.text; return; } const p = waiting[m.job]; if (!p) return; delete waiting[m.job]; m.type === "result" ? p.ok(m.result) : p.bad(new Error(m.error)); };
  worker.onerror = () => { Object.values(waiting).forEach(p => p.bad(new Error("Python could not start."))); worker = null; }; return worker;
}
const ask = m => new Promise((ok, bad) => { const job = ++jobs; waiting[job] = { ok, bad }; getWorker().postMessage({ ...m, job }); });
const netText = e => /fetch|start|importScripts|NetworkError|downloaded/i.test(e.message) ? "Python could not be downloaded. Check the internet connection and try again." : e.message;

// ---------------------------------------------------------------- data and equations
let DATA = null, SYS = null, LAST = null, ROWS = [];
async function load(bytes, name) {
  $("sc-data").textContent = "Reading the data…"; let r; try { r = await ask({ cmd: "look", bytes }); } catch (e) { $("sc-data").textContent = netText(e); return; }
  if (!r.ok) { DATA = null; $("sc-data").innerHTML = `<b style="color:var(--bad)">${esc(r.error)}</b>`; return; }
  DATA = { ...r, name }; $("sc-data").innerHTML = `<b>${esc(name)}</b>: ${r.dates.length} periods from ${esc(r.dates[0])} to ${esc(r.dates[r.dates.length - 1])}, ${r.names.length} variables: ${esc(r.names.slice(0, 30).join(", "))}${r.names.length > 30 ? ", …" : ""}.`;
  const a = r.dates[0], b = r.dates[r.dates.length - 1]; [["sc-e0", a], ["sc-e1", b], ["sc-s0", ""], ["sc-s1", ""]].forEach(([k, v]) => { $(k).value = ""; $(k).placeholder = v || (k === "sc-s0" ? "first possible" : "last period"); }); await check();
}
let timer = 0, asked = 0;
async function check() {
  const t = $("sc-eq").value, me = ++asked; store.set("eq", t); if (!DATA || !t.trim()) { SYS = null; $("sc-check").textContent = !DATA ? "Choose the data first; then the equations are checked while you write." : ""; $("sc-check").className = "hint"; $("sc-chips").innerHTML = ""; return; }
  let r; try { r = await ask({ cmd: "check", equations: t }); } catch (e) { return; } if (me !== asked) return; $("sc-check").className = r.ok ? "hint" : "hint bad";
  if (!r.ok) { SYS = null; $("sc-check").textContent = r.error; $("sc-chips").innerHTML = ""; return; }
  SYS = r; const est = r.equations.filter(e => e.coefficients).length; $("sc-check").textContent = `${r.equations.length} equations (${est} estimated, ${r.equations.length - est} identities) for ${r.endogenous.length} variables. ${r.exogenous.length} variables come from outside the model.`;
  $("sc-chips").innerHTML = r.endogenous.map(v => `<span>${esc(v)}</span>`).join("") + r.exogenous.map(v => `<span class="ex">${esc(v)} (outside)</span>`).join(""); drawRows();
}
$("sc-eq").addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(check, 500); });
$("sc-pick").onclick = () => $("sc-file").click(); $("sc-file").onchange = async e => { const x = e.target.files[0]; e.target.value = ""; if (!x) return; if (x.size > 3e7) { $("sc-data").textContent = "The file is larger than 30 MB."; return; } load(await x.arrayBuffer(), x.name); };
const example = async file => { const r = await fetch(file, { cache: "no-cache" }); if (!r.ok) throw new Error("The example could not be downloaded."); return r; };
$("sc-us").onclick = async () => { try { const b = await (await example("us_quarterly.csv")).arrayBuffer(); if (!$("sc-eq").value.trim()) $("sc-eq").value = await (await example("example.txt")).text(); if (!ROWS.length) ROWS = [{ variable: "realgovt", kind: "add", value: "10", from: "2002Q1", to: "" }]; await load(b, "US quarterly data, 1959–2009 (Bureau of Economic Analysis and Federal Reserve, from FRED)"); } catch (e) { $("sc-data").textContent = e.message; } };
$("sc-ex").onclick = async () => { try { const t = await (await example("example.txt")).text(); if ($("sc-eq").value.trim() && $("sc-eq").value !== t && !confirm("Replace your equations with the example?")) return; $("sc-eq").value = t; if (!DATA) $("sc-us").click(); else check(); } catch (e) { $("sc-check").textContent = e.message; } };
$("sc-open").onclick = () => $("sc-eqfile").click(); $("sc-eqfile").onchange = async e => { const x = e.target.files[0]; e.target.value = ""; if (x) { $("sc-eq").value = await x.text(); check(); } }; $("sc-save").onclick = () => give($("sc-eq").value, "equations.txt");

// ---------------------------------------------------------------- the changes of the scenario
const KINDS = [["add", "add this amount"], ["percent", "change by this percent"], ["set", "set to this value"], ["equation", "add to its equation (residual)"]];
function drawRows() {
  const names = SYS ? [...SYS.exogenous, ...SYS.endogenous] : [...new Set(ROWS.map(r => r.variable))];
  $("sc-rows").innerHTML = ROWS.map((r, i) => `<div class="sc-row" data-i="${i}"><label>Variable<select data-k="variable">${(names.includes(r.variable) || !r.variable ? names : [r.variable, ...names]).map(v => `<option${v === r.variable ? " selected" : ""}>${esc(v)}</option>`).join("")}</select></label><label>Change<select data-k="kind">${KINDS.map(([k, t]) => `<option value="${k}"${k === r.kind ? " selected" : ""}>${t}</option>`).join("")}</select></label>${[["value", "Value"], ["from", "From"], ["to", "To"]].map(([k, t]) => `<label>${t}<input data-k="${k}" value="${esc(r[k])}" autocomplete="off" placeholder="${k === "from" ? "first" : k === "to" ? "last" : ""}"></label>`).join("")}<button type="button" data-del="${i}" aria-label="Remove this change">×</button></div>`).join("");
}
$("sc-rows").addEventListener("input", e => { const r = e.target.closest(".sc-row"); if (r && e.target.dataset.k) ROWS[+r.dataset.i][e.target.dataset.k] = e.target.value; });
$("sc-rows").addEventListener("click", e => { if (e.target.dataset.del !== undefined) { ROWS.splice(+e.target.dataset.del, 1); drawRows(); } });
$("sc-add").onclick = () => { ROWS.push({ variable: SYS ? SYS.exogenous[0] || SYS.endogenous[0] : "", kind: "add", value: "", from: "", to: "" }); drawRows(); };

// ---------------------------------------------------------------- running
$("run").onclick = async () => {
  const err = t => { $("err").innerHTML = `<div class="error">${esc(t)}</div>`; $("err").scrollIntoView({ block: "center" }); }, num = s => parseFloat(String(s).replace(",", ".").replace("−", "-")); $("err").innerHTML = "";
  if (!DATA) return err("Choose the data first."); if (!$("sc-eq").value.trim()) return err("Write the equations of the model first."); const bad = ROWS.findIndex(r => !isFinite(num(r.value))); if (bad >= 0) return err(`Give a number for the change of ${ROWS[bad].variable || "the variable"}, or remove the row.`);
  $("run").disabled = true; $("status").classList.add("on"); $("status-text").textContent = "Estimating and solving…";
  try {
    const r = await ask({ cmd: "run", request: { equations: $("sc-eq").value, sample: [$("sc-e0").value.trim(), $("sc-e1").value.trim()], solve: [$("sc-s0").value.trim(), $("sc-s1").value.trim()], ahead: parseInt($("sc-ahead").value, 10) || 0, exogenous: $("sc-exo").value, residuals: $("sc-res").value, draws: ROWS.length ? +$("sc-draws").value : 0, scenario: ROWS.map(q => ({ ...q, value: num(q.value) })) } });
    if (!r.ok) { $("results").style.display = "none"; return err(r.error); } LAST = r; VIEW.from = null; draw(); $("results").scrollIntoView({ behavior: "smooth" });
  } catch (e) { err(netText(e)); } finally { $("run").disabled = false; $("status").classList.remove("on"); }
};

// ---------------------------------------------------------------- charts (dates on the axis)
let CHARTS = [];
function ticks(lo, hi, n = 4) { const s0 = (hi - lo) / n, m = 10 ** Math.floor(Math.log10(s0)), r = s0 / m, s = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * m, t = []; for (let v = Math.ceil(lo / s - 1e-9) * s; v <= hi + s * 1e-6; v += s) t.push(Math.abs(v) < s * 1e-9 ? 0 : v); return t; }
function chart(lines, dates, o = {}) {
  const W = 320, H = 190, l = 54, r = 10, t = 10, b = 26, n = dates.length, all = [...lines.flatMap(q => q.y), ...(o.band ? [...o.band.low, ...o.band.high] : [])].filter(v => v !== null && isFinite(v)); let lo = Math.min(...all), hi = Math.max(...all); if (!all.length) { lo = 0; hi = 1; }
  if (o.zero) { lo = Math.min(0, lo); hi = Math.max(0, hi); } if (hi - lo < 1e-9 * Math.max(Math.abs(lo), Math.abs(hi), 1e-3)) { const d = Math.max(Math.abs(hi), 1e-3) * 0.05; lo -= d; hi += d; } const pad = (hi - lo) * 0.07; lo -= pad; hi += pad;
  const X = i => l + (W - l - r) * i / Math.max(n - 1, 1), Y = v => t + (H - t - b) * (hi - v) / (hi - lo), ink = o.mono ? "#000" : GREY, lab = v => Math.abs(v) >= 1e4 ? v.toLocaleString("en-US") : String(+v.toPrecision(4)); let g = "";
  if (o.end !== undefined && o.end < n - 1) g += `<rect x="${X(o.end).toFixed(1)}" y="${t}" width="${(X(n - 1) - X(o.end)).toFixed(1)}" height="${H - t - b}" fill="${o.mono ? "#eee" : "#f3f5fa"}"/>`;
  ticks(lo, hi).forEach(v => { g += `${o.mono ? "" : `<line x1="${l}" x2="${W - r}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="#eef1f7"/>`}<text x="${l - 5}" y="${(Y(v) + 3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="${ink}">${lab(v)}</text>`; });
  const k = Math.max(1, Math.ceil(n / 5)); for (let i = 0; i < n; i += k) if (i === 0 || X(i) > l + 62 && X(i) < W - 20) g += `<text x="${X(i).toFixed(1)}" y="${H - 9}" text-anchor="${i ? "middle" : "start"}" font-size="9.5" fill="${ink}">${esc(dates[i])}</text>`;
  if (lo < 0 && hi > 0) g += `<line x1="${l}" x2="${W - r}" y1="${Y(0).toFixed(1)}" y2="${Y(0).toFixed(1)}" stroke="#9aa6bd" stroke-dasharray="3 3"/>`;
  if (o.band) { const p = (y, i) => y[i] === null ? null : `${X(i).toFixed(1)},${Y(y[i]).toFixed(1)}`, at = [...Array(n).keys()].filter(i => o.band.low[i] !== null && o.band.high[i] !== null); g += `<polygon points="${at.map(i => p(o.band.low, i)).concat(at.map(i => p(o.band.high, i)).reverse()).join(" ")}" fill="${o.mono ? "#d4d4d4" : "#0033a022"}"/>`; }
  [...lines].reverse().forEach(q => { let d = "", on = false; q.y.forEach((v, i) => { if (v === null || !isFinite(v)) { on = false; return; } d += `${on ? "L" : "M"}${X(i).toFixed(1)} ${Y(v).toFixed(1)}`; on = true; }); g += `<path d="${d}" fill="none" stroke="${o.mono ? (q.dash ? "#777" : "#000") : q.color}" stroke-width="${o.mono ? 1.3 : q.w || 1.8}"${q.dash ? ' stroke-dasharray="5 3"' : ""}/>`; }); if (o.mono) g += `<path d="M${l} ${t}V${H - b}H${W - r}" fill="none" stroke="#000" stroke-width=".8"/>`;
  if (!o.mono) CHARTS.push({ lines: [...lines, ...(o.band ? [{ name: "5%", y: o.band.low }, { name: "95%", y: o.band.high }] : [])], n, W, l, r, dates });
  return `<svg viewBox="0 0 ${W} ${H}" role="img"${o.mono ? "" : ` data-m="${CHARTS.length - 1}"`}>${g}${o.mono ? "" : `<line class="cross" y1="${t}" y2="${H - b}" stroke="#00205b" stroke-width="1" visibility="hidden"/>`}</svg>`;
}
const cell = (title, lines, dates, o = {}) => `<div class="chart"><h4>${esc(title)}${o.sub ? ` <span class="hint">${esc(o.sub)}</span>` : ""}</h4>${chart(lines, dates, o)}</div>`;
const clear = keep => box.querySelectorAll("svg[data-m]").forEach(s => { if (s === keep) return; const t = s.parentElement.querySelector(".tip"); if (t) t.remove(); s.querySelector(".cross").setAttribute("visibility", "hidden"); });
box.addEventListener("pointermove", e => { const s = e.target.closest("svg[data-m]"); clear(s); if (!s) return; const c = CHARTS[+s.dataset.m], b = s.getBoundingClientRect(), i = Math.round(((e.clientX - b.left) / b.width * c.W - c.l) / (c.W - c.l - c.r) * (c.n - 1)); if (i < 0 || i >= c.n) return clear(); const px = c.l + (c.W - c.l - c.r) * i / Math.max(c.n - 1, 1), cr = s.querySelector(".cross"); cr.setAttribute("x1", px); cr.setAttribute("x2", px); cr.setAttribute("visibility", "visible"); const p = s.parentElement; let t = p.querySelector(".tip"); if (!t) { t = document.createElement("div"); t.className = "tip"; p.append(t); } t.innerHTML = esc(c.dates[i]) + c.lines.map(q => q.y[i] === null || q.y[i] === undefined ? "" : `<br>${esc(q.name)}: <b>${f(q.y[i])}</b>`).join(""); const pb = p.getBoundingClientRect(), x = b.left - pb.left + px / c.W * b.width; t.style.top = b.top - pb.top + 2 + "px"; t.style.left = Math.max(4, x + 12 + t.offsetWidth > p.clientWidth ? x - t.offsetWidth - 12 : x + 12) + "px"; });
box.addEventListener("pointerleave", () => clear());
const key = items => `<p class="hint dl-key">${items.map(([c, n, d]) => `<span><i style="${d === "area" ? `background:${c};height:10px` : `border-top:${d ? "2px dashed" : "3px solid"} ${c}`}"></i>${esc(n)}</span>`).join("")}</p>`;
const table = (head, rows, cls = "") => `<div class="table-wrap"><table class="${cls}"><thead><tr>${head.map((h, i) => `<th class="${i ? "n" : ""}">${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td${i ? ' class="n"' : ""}>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;

// ---------------------------------------------------------------- results
const VIEW = { unit: "auto", from: null };
const hasScenario = r => r.endogenous.some(v => r.series[v].scenario);
const begins = r => { let k = r.last; [...r.endogenous, ...r.exogenous].forEach(v => { const s = r.series[v]; if (s.scenario) for (let i = r.first; i <= r.last; i++) if (Math.abs(s.scenario[i] - s.baseline[i]) > 1e-9 * Math.max(1, Math.abs(s.baseline[i]))) { k = Math.min(k, i); break; } }); return k; };
const percentOk = s => { const b = s.baseline.filter(v => v !== null); return b.length && b.every(v => v > 0) && Math.min(...b) > 0.05 * Math.max(...b) && Math.max(...b) > 30; };     // levels, not rates
const asPct = (s, unit) => unit === "pct" || unit === "auto" && percentOk(s);
const effect = (r, v, unit, key = "scenario") => { const s = r.series[v], p = asPct(s, unit); return s.baseline.map((b, i) => key === "scenario" ? (s.scenario[i] === null || b === null ? null : p ? 100 * (s.scenario[i] / b - 1) : s.scenario[i] - b) : !s[key] || s[key][i] === null || b === null ? null : p ? 100 * s[key][i] / b : s[key][i]); };
const estTable = e => [["Term", "Coefficient", "Std. error", "t-statistic", "p-value"], e.coefficients.map(c => [`${c.name}${c.term ? "  " + c.term : ""}`, f(c.value, 4), f(c.se, 4), f(c.t, 2), c.p < 0.001 ? "<0.001" : f(c.p, 3)])];
const estNote = e => `${e.method[0].toUpperCase() + e.method.slice(1)}, ${e.sample[0]} to ${e.sample[1]}, ${e.n} periods.${e.r2 === null ? "" : ` R² ${f(e.r2, 3)}.`} Standard error of the equation ${f(e.sigma, 4)}. Durbin-Watson ${f(e.dw, 2)}.`;
function horizons(r) { const a = begins(r), n = r.last - a; return [...new Set([0, 1, 4, 8, 12, 20, 40].filter(k => k <= n))].map(k => [a + k, k]); }
function draw() {
  const r = LAST; CHARTS = []; $("results").style.display = "block"; const est = r.equations.filter(e => e.kind === "estimated"), ids = r.equations.filter(e => e.kind === "identity"), sc = hasScenario(r), a = sc ? begins(r) : r.first, lead = Math.max(r.first, a - 4), broken = ids.filter(e => !e.holds);
  $("metrics").innerHTML = [["Status", "Solved", "ok"], ["Estimated equations", est.length], ["Identities", ids.length], ["Solved for", `${r.dates[r.first]} to ${r.dates[r.last]}`], ...(r.draws ? [["Random draws", `${r.draws.done}${r.draws.failed ? ` (${r.draws.failed} without a solution)` : ""}`]] : [])].map(([k, v, c = ""]) => `<div class="metric ${c}"><small>${k}</small><b>${esc(v)}</b></div>`).join("");
  const D = r.dates.slice(lead, r.last + 1), cut = y => y.slice(lead, r.last + 1), full = r.dates.slice(r.first, r.last + 1), whole = y => y.slice(r.first, r.last + 1), endF = r.data_end - r.first, H = sc ? horizons(r) : [];
  box.innerHTML = (broken.length ? `<div class="notes">${broken.map(e => `The identity ${esc(e.name)} does not hold in the data (largest gap ${f(e.gap, 3)}). The gap is kept as a residual, so the baseline still equals the data.`).join("<br>")}</div>` : "") +
    (sc ? `<h3>Effect of the scenario</h3><div class="unit"><label for="v-unit">Show:</label><select id="v-unit"><option value="auto">Percent for levels, difference for rates</option><option value="diff">Difference from the baseline</option><option value="pct">Percent of the baseline</option></select><button class="btn2" id="sc-doc" type="button">Report (Word)</button><button class="btn2" id="sc-tex" type="button">Report (LaTeX)</button><button class="btn2" id="sc-csv" type="button">All series (CSV)</button></div><p class="hint" id="sc-msg" role="status"></p>${key([[BLUE, "Scenario minus baseline"], ...(r.series[r.endogenous[0]].low ? [["#0033a022", "90% band", "area"]] : [])])}
<div class="charts">${r.endogenous.map(v => { const s = r.series[v], y = effect(r, v, VIEW.unit), lo = s.low && effect(r, v, VIEW.unit, "low"), hi = s.high && effect(r, v, VIEW.unit, "high"); return cell(v, [{ y: cut(y), color: BLUE, name: "Effect" }], D, { zero: true, sub: asPct(s, VIEW.unit) ? "percent" : "difference", end: r.data_end - lead, band: lo ? { low: cut(lo), high: cut(hi) } : null }); }).join("")}</div>
${table(["Variable", "Unit", ...H.map(([i, k]) => k ? `${r.dates[i]} (+${k})` : r.dates[i])], r.endogenous.map(v => { const y = effect(r, v, VIEW.unit); return [v, asPct(r.series[v], VIEW.unit) ? "%" : "difference", ...H.map(([i]) => f(y[i], 3))]; }))}` : `<div class="bar"><button class="btn2" id="sc-doc" type="button">Report (Word)</button><button class="btn2" id="sc-tex" type="button">Report (LaTeX)</button><button class="btn2" id="sc-csv" type="button">All series (CSV)</button></div><p class="hint" id="sc-msg" role="status"></p>`) +
    `<h3>${sc ? "Baseline and scenario" : "Baseline"}</h3>${key([[GREY, "Data"], [BLUE, "Baseline"], ...(sc ? [[ORANGE, "Scenario", true]] : []), ...(r.last > r.data_end ? [["#e9edf5", "Beyond the data", "area"]] : [])])}<div class="charts">${r.endogenous.map(v => { const s = r.series[v]; return cell(v, [...(sc ? [{ y: whole(s.scenario), color: ORANGE, dash: true, name: "Scenario" }] : []), { y: whole(s.baseline), color: BLUE, name: "Baseline", w: 1.5 }, { y: whole(s.data), color: GREY, name: "Data", w: 1.2 }], full, { end: endF, band: r.last > r.data_end && s.base_low ? { low: whole(s.base_low), high: whole(s.base_high) } : null }); }).join("")}</div>
<h3>Estimated equations</h3>${est.map(e => { const [h, rows] = estTable(e); return `<p style="margin:14px 0 2px"><b>${esc(e.name)}</b> <span class="hint">${esc(e.text)}</span></p>${table(h, rows)}<p class="hint">${esc(estNote(e))}</p>`; }).join("") || '<p class="hint">The system has identities only.</p>'}
<h3>The model on its own</h3>${r.fit && r.fit.rows ? `<p class="hint">Dynamic solution from ${esc(r.fit.from)} to ${esc(r.fit.to)} without residuals: only the starting values and the outside variables come from the data.</p>${table(["Variable", "Root mean squared error", "In percent", "Mean error", "Theil U"], r.fit.rows.map(q => [q.name, f(q.rmse), q.percent === null ? "–" : f(q.percent, 2), f(q.mean_error), f(q.theil, 4)]))}<div class="charts">${r.endogenous.map(v => cell(v, [{ y: whole(r.series[v].own || []), color: BLUE, dash: true, name: "Model" }, { y: whole(r.series[v].data), color: GREY, name: "Data", w: 1.3 }], full)).join("")}</div>` : `<p class="hint">${esc((r.fit && r.fit.error) || "Not computed: the solution lies beyond the data.")}</p>`}`;
  if (sc) { $("v-unit").value = VIEW.unit; $("v-unit").onchange = e => { VIEW.unit = e.target.value; const y = window.scrollY; draw(); window.scrollTo(0, y); }; } $("sc-csv").onclick = saveCsv; $("sc-doc").onclick = () => write("doc"); $("sc-tex").onclick = () => write("tex");
}
function saveCsv() { const r = LAST, c = [...r.endogenous, ...r.exogenous].flatMap(v => ["data", "baseline", "scenario", "low", "high", "own"].filter(k => r.series[v][k]).map(k => [`${v}_${k === "low" || k === "high" ? "effect_" + k : k === "own" ? "model_only" : k}`, r.series[v][k]])); give([["date", ...c.map(q => q[0])], ...r.dates.map((d, i) => [d, ...c.map(q => q[1][i] === null || q[1][i] === undefined ? "" : q[1][i])])].map(x => x.join(",")).join("\n"), "scenario_series.csv", "text/csv"); }

// ---------------------------------------------------------------- report
let writer = null; const word = () => window.OESReport ? Promise.resolve() : writer = writer || new Promise((ok, no) => { const s = document.createElement("script"); s.src = "../report.js?v=20261225p"; s.onload = ok; s.onerror = () => { writer = null; no(new Error("The file writer could not be downloaded.")); }; document.head.append(s); });
async function picture(items, cols = 3) {
  const w = 320, h = 212, rows = Math.ceil(items.length / cols), W = w * Math.min(cols, items.length), H = h * rows, svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="Times New Roman, Liberation Serif, serif"><rect width="100%" height="100%" fill="#fff"/>${items.map(([t, s], i) => `<g transform="translate(${w * (i % cols)},${h * Math.floor(i / cols)})"><text x="187" y="14" text-anchor="middle" font-size="13">${esc(t)}</text><g transform="translate(0,18)">${s.replace(/^<svg[^>]*>|<\/svg>$/g, "")}</g></g>`).join("")}</svg>`;
  const img = new Image(); await new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); }); const c = document.createElement("canvas"); c.width = W * 3; c.height = H * 3; c.getContext("2d").drawImage(img, 0, 0, c.width, c.height); const b = await new Promise(ok => c.toBlob(ok, "image/png")); return { png: new Uint8Array(await b.arrayBuffer()), w: c.width, h: c.height };
}
async function report() {
  const r = LAST, sc = hasScenario(r), blocks = [], figs = []; let nt = 0, nf = 0; const P = text => blocks.push({ k: "p", text }), T = (title, columns, rows) => blocks.push({ k: "table", n: ++nt, title, columns, rows, foot: [] }), F = async (title, items) => { for (let i = 0; i < items.length; i += 12) { const at = figs.length; figs.push(await picture(items.slice(i, i + 12))); blocks.push({ k: "fig", n: ++nf, index: at, title: title + (i ? " (continued)" : "") }); } };
  const est = r.equations.filter(e => e.kind === "estimated"), ids = r.equations.filter(e => e.kind === "identity"), zero = $("sc-res").value === "zero";
  blocks.push({ k: "h", text: "1. Model" }); P(`The model has ${r.equations.length} equations: ${est.length} are estimated and ${ids.length} are identities. It explains ${r.endogenous.join(", ")}. ${r.exogenous.length ? `The variables ${r.exogenous.join(", ")} come from outside the model.` : ""} Data: ${DATA ? DATA.name : ""}.`); blocks.push({ k: "code", text: $("sc-eq").value.trim() });
  blocks.push({ k: "h", text: "2. Estimates" }); est.forEach(e => { const [h, rows] = estTable(e); T(`${e.name}: dependent variable in ${e.text.split("=")[0].trim()}`, h, rows); P("Notes: " + estNote(e)); });
  blocks.push({ k: "h", text: "3. Solution" }); P(`The system is solved from ${r.dates[r.first]} to ${r.dates[r.last]} with Newton's method in each period; the solution of one period gives the lags of the next. ${zero ? "The residuals are set to zero." : "The residuals of past periods are kept, so the baseline equals the data."}`);
  if (r.fit && r.fit.rows) T(`Dynamic solution without residuals against the data, ${r.fit.from} to ${r.fit.to}`, ["Variable", "Root mean squared error", "In percent", "Mean error", "Theil U"], r.fit.rows.map(q => [q.name, f(q.rmse), q.percent === null ? "–" : f(q.percent, 2), f(q.mean_error), f(q.theil, 4)]));
  if (sc) { const H = horizons(r), a = Math.max(r.first, begins(r) - 4), D = r.dates.slice(a, r.last + 1), cut = y => y.slice(a, r.last + 1); blocks.push({ k: "h", text: "4. Scenario" }); T("Changes in the scenario", ["Variable", "Change", "Value", "From", "To"], ROWS.map(q => [q.variable, KINDS.find(k => k[0] === q.kind)[1], String(q.value), q.from || r.dates[r.first], q.to || r.dates[r.last]]));
    T("Scenario minus baseline", ["Variable", "Unit", ...H.map(([i, k]) => k ? `${r.dates[i]} (+${k})` : r.dates[i])], r.endogenous.map(v => { const y = effect(r, v, VIEW.unit); return [v, asPct(r.series[v], VIEW.unit) ? "%" : "diff.", ...H.map(([i]) => f(y[i], 3))]; }));
    await F(`Scenario minus baseline${r.draws ? ` with 90% bands from ${r.draws.done} draws of residuals and coefficients` : ""}`, r.endogenous.map(v => { const s = r.series[v], lo = s.low && effect(r, v, VIEW.unit, "low"), hi = s.high && effect(r, v, VIEW.unit, "high"); return [`${v} (${asPct(s, VIEW.unit) ? "percent" : "difference"})`, chart([{ y: cut(effect(r, v, VIEW.unit)), name: v }], D, { zero: true, mono: true, band: lo ? { low: cut(lo), high: cut(hi) } : null })]; })); }
  return [{ title: "Equation system" + (sc ? " and scenario" : ""), author: "", blocks }, figs];
}
async function write(kind) { const msg = $("sc-msg"); msg.textContent = "Writing the report…"; try { await word(); const [d, g] = await report(); if (kind === "doc") give(OESReport.docx(d, g), "scenario_report.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"); else give(OESReport.zip([["scenario_report.tex", OESReport.tex(d, g)], ...d.blocks.filter(b => b.k === "fig").map(b => [`figures/figure${b.n}.png`, g[b.index].png])]), "scenario_report_latex.zip", "application/zip"); msg.textContent = ""; } catch (e) { msg.textContent = e.message || "The report could not be written."; } }

// ---------------------------------------------------------------- start
$("sc-eq").value = store.get("eq") || ""; drawRows(); getWorker().postMessage({ cmd: "init" }); check();
})();
