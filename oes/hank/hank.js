// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* Designed and implemented by Dr Tuhin Al Mamun.
   HANK Lab: the page around hank.py. */
(function () {
"use strict";
const $ = id => document.getElementById(id), esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const BLUE = "#0033a0", ORANGE = "#d9822b", GREEN = "#0f7a4f", GREY = "#5b6880", PAL = [BLUE, ORANGE, GREEN, "#a12a2a", "#6b4fa0", GREY, "#6ec1e4", "#b0892f"], box = $("more");
const f = (v, d = 3) => v === null || v === undefined || !isFinite(v) ? "–" : (Math.abs(v) >= 1e4 ? v.toExponential(2) : v.toFixed(d)).replace(/^-(?=0\.?0*$)/, "").replace(/^-/, "−");
const num = v => v === null || v === undefined ? "–" : String(+(+v).toPrecision(6)).replace("-", "−");
const give = (data, name, type = "text/plain") => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
const YEAR = $("year"); if (YEAR) YEAR.textContent = new Date().getFullYear();

// ---------------------------------------------------------------- the model: groups of settings [key, label, help, choices]
const GROUPS = [
  ["Households", "income risk, saving and spending", [
    ["sigma", "Risk aversion", "Curvature of the utility of consumption; 1 is logarithmic."],
    ["nu", "Inverse Frisch elasticity", "How fast work becomes more costly."],
    ["rho_e", "Persistence of productivity", "Autocorrelation from quarter to quarter."],
    ["sd_e", "Spread of productivity", "Standard deviation of log productivity across households."],
    ["limit", "Borrowing limit", "The largest debt of a household, in quarters of average GDP per person; 0 means no debt."],
    ["hand", "More hand-to-mouth households", "Households without any assets that spend their whole income.", [["none", "None"], ["share", "A share that I choose"], ["mpc", "So many that the average propensity to consume is right"]]],
    ["htm", "Their share, percent", ""], ["mpc", "Average propensity to consume, percent a quarter", "Out of a small transfer to everyone."]]],
  ["Government and assets", "debt is the asset that households hold", [
    ["r", "Real interest rate, percent a year", "The discount factor follows from it, so that households hold the public debt."],
    ["debt", "Public debt, percent of annual GDP", "More assets mean fewer households at the limit."],
    ["gov", "Government purchases, percent of GDP", ""], ["transfers", "Transfers to households, percent of GDP", "The same amount for everyone."],
    ["tax", "Taxes", "", [["income", "By income"], ["lump", "Equal for everyone"]]],
    ["phi_b", "Reaction of taxes to debt", "Taxes a quarter for one more unit of debt. Small values spread the cost of a deficit over many years."],
    ["now", "Share of new spending paid with taxes at once", "0: all with debt; 1: balanced budget."]]],
  ["Prices and wages", "how fast they move", [
    ["wage", "Wages", "", [["sticky", "Sticky"], ["flexible", "Flexible"]]], ["kappa_w", "Slope of the wage Phillips curve", "Small values: wages move slowly."],
    ["price", "Prices", "", [["flexible", "Flexible"], ["sticky", "Sticky"]]], ["kappa_p", "Slope of the price Phillips curve", ""],
    ["profits", "Profits go to households", "Wages go to them by productivity.", [["labor", "By productivity"], ["equal", "In equal parts"]]]]],
  ["Central bank", "the interest rate", [
    ["rule", "Policy", "", [["taylor", "Taylor rule"], ["real", "Sets the real interest rate"]]],
    ["phi_pi", "Reaction to inflation", ""], ["phi_y", "Reaction to output", "Quarterly rate for one percent of output."], ["rho_i", "Interest-rate smoothing", ""],
    ["bonds", "Public debt pays", "With a nominal rate, a surprise in inflation moves wealth between households and the government.", [["nominal", "A nominal rate"], ["real", "A real rate"]]]]]];
const START = { sigma: 1, nu: 1, rho_e: 0.966, sd_e: 0.5, limit: 0, hand: "none", htm: 10, mpc: 25, r: 2, debt: 60, gov: 20, transfers: 5, tax: "income", phi_b: 0.1, now: 0, wage: "sticky", kappa_w: 0.03, price: "flexible", kappa_p: 0.1, profits: "labor", rule: "taylor", phi_pi: 1.5, phi_y: 0, rho_i: 0, bonds: "nominal" };
const PRESETS = [["Sticky wages", "The standard case: wages move slowly, prices follow costs.", {}], ["Sticky prices and wages", "Both move slowly, and the central bank smooths the rate.", { price: "sticky", rho_i: 0.7 }],
  ["Little liquid wealth", "Few assets: many households live from one income to the next.", { debt: 25 }], ["Constant real rate", "The central bank keeps the real rate: the spending multiplier alone.", { rule: "real", bonds: "real", phi_b: 0.05 }]];
const SHOCKS = [["m", "Monetary policy", "points a year", 1, 0.6, true], ["g", "Government purchases", "% of GDP", 1, 0.8, true], ["tr", "Transfers to households", "% of GDP", 1, 0.8, false], ["a", "Productivity", "%", 1, 0.9, false],
  ["b", "Patience (less demand)", "%", 0.5, 0.8, false], ["up", "Price markup", "%", 1, 0.8, false], ["uw", "Wage markup", "%", 1, 0.8, false]];
const VARS = [["y", "GDP", "%"], ["c", "Consumption", "% of GDP"], ["pi", "Inflation", "points a year"], ["r", "Real interest rate", "points a year"], ["i", "Nominal interest rate", "points a year"], ["n", "Hours", "%"], ["w", "Real wage", "%"], ["g", "Government purchases", "% of GDP"], ["tax", "Taxes", "% of GDP"], ["debt", "Public debt", "% of annual GDP"]];
const NAME = Object.fromEntries(GROUPS.flatMap(g => g[2]).map(q => [q[0], q[1]])), CHOICE = Object.fromEntries(GROUPS.flatMap(g => g[2]).filter(q => q[3]).map(q => [q[0], Object.fromEntries(q[3])]));
let S = { ...START }, LAST = null, VIEW = { shock: 0, len: 40 }, SWEEP = null;
const off = k => k === "htm" ? S.hand !== "share" : k === "mpc" ? S.hand !== "mpc" : k === "kappa_w" ? S.wage !== "sticky" : k === "kappa_p" ? S.price !== "sticky" : ["phi_pi", "phi_y", "rho_i"].includes(k) ? S.rule !== "taylor" : false;

function form() {
  $("hk-presets").innerHTML = PRESETS.map(([n, t, v], i) => `<button type="button" data-p="${i}" aria-pressed="${Object.keys(START).every(k => String(S[k]) === String(k in v ? v[k] : START[k]))}"><b>${esc(n)}</b><small>${esc(t)}</small></button>`).join("");
  const open = [...document.querySelectorAll("#hk-form details")].map(d => d.open);
  $("hk-form").innerHTML = GROUPS.map(([g, t, q], i) => `<details class="dz-group"${(open.length ? open[i] : i === 1) ? " open" : ""}><summary>${esc(g)} <span class="hint">${esc(t)}</span></summary><div class="sc-set">${q.map(([k, l, h, c]) => off(k) ? "" : `<label>${esc(l)}${c ? `<select data-k="${k}">${c.map(([v, n]) => `<option value="${v}"${S[k] === v ? " selected" : ""}>${esc(n)}</option>`).join("")}</select>` : `<input data-k="${k}" inputmode="decimal" autocomplete="off" value="${esc(S[k])}">`}${h ? `<span class="hint">${esc(h)}</span>` : ""}</label>`).join("")}</div></details>`).join("");
}
$("hk-form").addEventListener("input", e => { const k = e.target.dataset.k; if (!k || e.target.tagName === "SELECT") return; S[k] = e.target.value; });
$("hk-form").addEventListener("change", e => { const k = e.target.dataset.k; if (!k) return; S[k] = e.target.value; form(); });
$("hk-presets").addEventListener("click", e => { const b = e.target.closest("[data-p]"); if (b) { S = { ...START, ...PRESETS[+b.dataset.p][2] }; form(); } });
$("hk-shocks").innerHTML = SHOCKS.map(([k, n, u, z, r, on]) => `<div class="hk-row"><label class="hk-on"><input type="checkbox" data-s="${k}"${on ? " checked" : ""}> <span>${esc(n)}</span></label><label>Size, ${esc(u)}<input data-z="${k}" inputmode="decimal" autocomplete="off" value="${z}"></label><label>Persistence<input data-r="${k}" inputmode="decimal" autocomplete="off" value="${r}"></label></div>`).join("");
const val = s => parseFloat(String(s).replace(",", ".").replace("−", "-"));
function request(change = {}) {
  const q = { ...S, ...change }, p = {}; for (const k of Object.keys(START)) { if (["limit", "hand", "htm", "mpc"].includes(k)) continue; if (typeof START[k] === "string") { p[k] = q[k]; continue; } const v = val(q[k]); if (!isFinite(v)) throw new Error(`Give a number for: ${NAME[k]}.`); p[k] = v; }
  const need = k => { const v = val(q[k]); if (!isFinite(v) || v < 0) throw new Error(`Give a number for: ${NAME[k]}.`); return v; }; p.a_min = -need("limit"); p.htm = q.hand === "share" ? need("htm") : 0; p.mpc = q.hand === "mpc" ? need("mpc") : null; return p;
}
function shocks() {
  const L = SHOCKS.filter(([k]) => document.querySelector(`[data-s="${k}"]`).checked).map(([k, n]) => { const z = val(document.querySelector(`[data-z="${k}"]`).value), r = val(document.querySelector(`[data-r="${k}"]`).value); if (!isFinite(z) || !z) throw new Error(`Give the size of the shock: ${n}.`); if (!isFinite(r) || r < 0 || r > 0.99) throw new Error(`The persistence must lie between 0 and 0.99: ${n}.`); return { name: k, size: z, rho: r }; });
  if (!L.length) throw new Error("Choose at least one shock."); return L;
}

// ---------------------------------------------------------------- the solver
let worker = null, jobs = 0; const waiting = {};
function getWorker() {
  if (worker) return worker; worker = new Worker("hank-worker.js?v=20261226a");
  worker.onmessage = e => { const m = e.data; if (m.type === "status") { $("status-text").textContent = m.text; return; } if (m.type === "progress") { if (window.HANKLab.onProgress) window.HANKLab.onProgress(m); return; } const p = waiting[m.job]; if (!p) return; delete waiting[m.job]; m.type === "result" ? p.ok(m.result) : p.bad(new Error(m.error)); };
  worker.onerror = () => { Object.values(waiting).forEach(p => p.bad(new Error("Python could not start."))); worker = null; }; return worker;
}
const solve = (request, text) => new Promise((ok, bad) => { const job = ++jobs; waiting[job] = { ok, bad }; getWorker().postMessage({ cmd: "run", job, request, text }); });
async function busy(text, work) {
  const show = t => { $("err").innerHTML = `<div class="error">${esc(t)}</div>`; $("err").scrollIntoView({ block: "center" }); }; $("err").innerHTML = ""; $("run").disabled = true; $("status").classList.add("on"); $("status-text").textContent = text;
  try { await work(); } catch (e) { show(/fetch|start|importScripts|NetworkError|downloaded/i.test(e.message) ? "Python could not be downloaded. Check the internet connection and try again." : e.message); } finally { $("run").disabled = false; $("status").classList.remove("on"); }
}
$("run").onclick = () => busy("Starting…", async () => {
  const q = { parameters: request(), shocks: shocks(), horizon: 60 }, r = await solve(q); if (!r.ok) { $("results").style.display = "none"; throw new Error(r.error); }
  r.settings = { ...S }; LAST = r; SWEEP = null; VIEW.shock = Math.min(VIEW.shock, r.shocks.length - 1); draw(); $("results").scrollIntoView({ behavior: "smooth" });
});

// ---------------------------------------------------------------- charts
let CHARTS = [];
function ticks(lo, hi, n = 4) { if (!(hi > lo)) { const d = Math.abs(lo) * 0.1 || 1; lo -= d; hi += d; } const s0 = (hi - lo) / n, m = 10 ** Math.floor(Math.log10(s0)), r = s0 / m, s = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * m, t = []; for (let v = Math.ceil(lo / s - 1e-9) * s; v <= hi + s * 1e-6; v += s) t.push(Math.abs(v) < s * 1e-9 ? 0 : v); return { t, lo, hi }; }
/* lines: [{x?, y, color, dash, name, w}]; o: {band: {low, high}, shade: [0/1 per point], zero, from, mono, unit, stack: [{name, y, color}]} */
function chart(lines, o = {}) {
  const quiet = y => y.every(v => v === null || Math.abs(v) < 1e-12) ? y.map(v => v === null ? null : 0) : y; lines = lines.map(q => ({ ...q, y: quiet(q.y) })); if (o.band) o = { ...o, band: { low: quiet(o.band.low), high: quiet(o.band.high) } };      // rounding noise is zero
  const J = !!o.irf, W = o.wide ? 1000 : J ? (o.mono ? 160 : 240) : 320, H = o.wide ? 260 : J ? (o.mono ? 122 : 170) : 190, l = J ? (o.mono ? 36 : 42) : 50, r = J ? (o.mono ? 9 : 8) : 10, t = J ? 4 : 10, b = J ? (o.mono ? 16 : 22) : 26, stack = o.stack || [], all = [...lines.flatMap(q => q.y), ...(o.band ? [...o.band.low, ...o.band.high] : [])].filter(v => v !== null && isFinite(v)), num = lines.some(q => q.x), n = Math.max(...lines.map(q => q.y.length), ...stack.map(q => q.y.length));
  if (stack.length) for (let i = 0; i < n; i++) { let up = 0, dn = 0; stack.forEach(q => { const v = q.y[i] || 0; v > 0 ? up += v : dn += v; }); all.push(up, dn); }
  let lo = Math.min(...all), hi = Math.max(...all); if (!all.length) { lo = 0; hi = 1; } if (o.zero || stack.length) { lo = Math.min(0, lo); hi = Math.max(0, hi); } const wide = Math.max(Math.abs(lo), Math.abs(hi)); if (hi - lo < 1e-9 * Math.max(wide, 1e-3)) { const d = wide * 0.05 || 0.5; lo -= d; hi += d; } const pad = (hi - lo) * 0.07; if (!(o.zero && lo === 0)) lo -= pad; hi += pad;
  const tk = ticks(lo, hi), xs = num ? lines.flatMap(q => q.x || []) : [], x0 = num ? Math.min(...xs) : 0, x1 = num ? Math.max(...xs) : Math.max(n - 1, 1), X = v => l + (W - l - r) * (v - x0) / (x1 - x0 || 1), Y = v => t + (H - t - b) * (hi - v) / (hi - lo), ink = o.mono || J ? "#000" : "#5b6880", lab = v => Math.abs(v) >= 1e5 || (v && Math.abs(v) < 1e-4) ? v.toExponential(1) : String(+v.toPrecision(4)); let g = "";
  if (o.shade) { const w = (W - l - r) / x1; o.shade.forEach((v, i) => { if (v) g += `<rect x="${Math.max(l, X(i) - w / 2).toFixed(1)}" y="${t}" width="${Math.min(w, W - r - X(i) + w / 2).toFixed(1)}" height="${H - t - b}" fill="${o.mono ? "#ddd" : "#fbe7cf"}"/>`; }); }
  tk.t.forEach(v => { g += `${J ? `<line x1="${l}" x2="${l + 3}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="#000" stroke-width=".6"/>` : o.mono ? "" : `<line x1="${l}" x2="${W - r}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="#eef1f7"/>`}<text x="${l - (J ? 3 : 5)}" y="${(Y(v) + 3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="${ink}">${lab(v)}</text>`; });
  (num ? ticks(x0, x1, 4).t.filter(v => v >= x0 && v <= x1) : Array.from({ length: Math.floor(x1 / (x1 > 200 ? 100 : x1 > 100 ? 40 : x1 > 60 ? 20 : x1 > 20 ? 10 : 5)) + 1 }, (_, i) => i * (x1 > 200 ? 100 : x1 > 100 ? 40 : x1 > 60 ? 20 : x1 > 20 ? 10 : 5))).forEach(v => { g += `<text x="${X(v).toFixed(1)}" y="${H - (J ? (o.mono ? 5 : 9) : 9)}" text-anchor="middle" font-size="10" fill="${ink}">${num ? lab(v) : v + (o.from || 0)}</text>`; });
  if (J) g += `<line x1="${l}" x2="${W - r}" y1="${Y(0).toFixed(1)}" y2="${Y(0).toFixed(1)}" stroke="#000" stroke-width=".5"/><rect x="${l}" y="${t}" width="${W - l - r}" height="${H - t - b}" fill="none" stroke="#000" stroke-width=".7"/>`; else if (lo < 0 && hi > 0) g += `<line x1="${l}" x2="${W - r}" y1="${Y(0).toFixed(1)}" y2="${Y(0).toFixed(1)}" stroke="#9aa6bd" stroke-dasharray="3 3"/>`;
  if (o.base !== undefined && o.base !== null) g += `<line x1="${l}" x2="${W - r}" y1="${Y(o.base).toFixed(1)}" y2="${Y(o.base).toFixed(1)}" stroke="#9aa6bd" stroke-dasharray="3 3"/>`;
  if (stack.length) { const w = Math.max(0.8, (W - l - r) / n * 0.86); for (let i = 0; i < n; i++) { let up = 0, dn = 0; stack.forEach(q => { const v = q.y[i] || 0; if (!v) return; const a = v > 0 ? up : dn, e = a + v; v > 0 ? up = e : dn = e; g += `<rect x="${(X(i) - w / 2).toFixed(1)}" y="${Math.min(Y(a), Y(e)).toFixed(1)}" width="${w.toFixed(1)}" height="${Math.abs(Y(a) - Y(e)).toFixed(1)}" fill="${q.color}"/>`; }); } }
  if (o.band) g += `<polygon points="${o.band.low.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).concat(o.band.high.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).reverse()).join(" ")}" fill="${o.mono ? "#d4d4d4" : "#0033a022"}"/>`;
  [...lines].reverse().forEach(q => { let d = "", on = false; q.y.forEach((v, i) => { if (v === null || !isFinite(v)) { on = false; return; } d += `${on ? "L" : "M"}${X(q.x ? q.x[i] : i).toFixed(1)} ${Y(v).toFixed(1)}`; on = true; }); g += `<path d="${d}" fill="none" stroke="${o.mono ? (q.dash ? "#777" : "#000") : q.color}" stroke-width="${q.w || (J && o.mono ? 1.1 : o.mono ? 1.4 : 1.8)}"${q.dash ? ' stroke-dasharray="5 3"' : q.dot ? ' stroke-dasharray="1.5 2.5"' : ""}/>`; });
  if (o.mono && !J) g += `<path d="M${l} ${t}V${H - b}H${W - r}" fill="none" stroke="#000" stroke-width=".8"/>`;
  if (!o.mono) CHARTS.push({ lines: [...lines, ...(o.band ? [{ name: "Low", y: o.band.low }, { name: "High", y: o.band.high }] : []), ...stack], n, W, l, r, num, from: o.from || 0, x0, x1, word: o.word || "Period" });
  return `<svg viewBox="0 0 ${W} ${H}" role="img"${o.mono ? "" : ` data-m="${CHARTS.length - 1}"`}>${g}${o.mono ? "" : `<line class="cross" y1="${t}" y2="${H - b}" stroke="#00205b" stroke-width="1" visibility="hidden"/>`}</svg>`;
}
const clear = keep => document.querySelectorAll("svg[data-m]").forEach(s => { if (s === keep) return; const t = s.parentElement.querySelector(".tip"); if (t) t.remove(); s.querySelector(".cross").setAttribute("visibility", "hidden"); });
const hover = el => { el.addEventListener("pointerleave", () => clear()); el.addEventListener("pointermove", e => {
  const s = e.target.closest("svg[data-m]"); clear(s); if (!s) return; const c = CHARTS[+s.dataset.m]; if (!c) return; const b = s.getBoundingClientRect(), px = (e.clientX - b.left) / b.width * c.W, f = (px - c.l) / (c.W - c.l - c.r); if (f < -0.02 || f > 1.02) return clear();
  const main = c.lines[0], i = c.num ? null : Math.max(0, Math.min(c.n - 1, Math.round(f * (c.n - 1)))), at = c.num ? c.x0 + f * (c.x1 - c.x0) : i, cr = s.querySelector(".cross"), cx = c.num ? px : c.l + (c.W - c.l - c.r) * i / Math.max(c.n - 1, 1); cr.setAttribute("x1", cx); cr.setAttribute("x2", cx); cr.setAttribute("visibility", "visible");
  const near = q => { let k = 0; q.x.forEach((v, j) => { if (Math.abs(v - at) < Math.abs(q.x[k] - at)) k = j; }); return at < q.x[0] - 1e-9 || at > q.x[q.x.length - 1] + 1e-9 ? 0 : q.y[k]; }, p = s.parentElement; let t = p.querySelector(".tip"); if (!t) { t = document.createElement("div"); t.className = "tip"; p.append(t); }
  t.innerHTML = (c.num ? f(at, 4) : `${c.word} ${i + c.from}`) + c.lines.map(q => { const v = q.x ? near(q) : q.y[i]; return v === undefined || v === null ? "" : `<br>${esc(q.name || main.name || "")}: <b>${f(v)}</b>`; }).join(""); const pb = p.getBoundingClientRect(), x = b.left - pb.left + cx / c.W * b.width; t.style.top = b.top - pb.top + 2 + "px"; t.style.left = Math.max(4, x + 12 + t.offsetWidth > p.clientWidth ? x - t.offsetWidth - 12 : x + 12) + "px";
}); };
hover(box);
const cell = (title, lines, o = {}) => `<div class="chart"><h4>${esc(title)}${o.sub ? ` <span class="hint">${esc(o.sub)}</span>` : ""}</h4>${chart(lines, o)}</div>`;
function bars(groups, o = {}) {                      // groups: [[label, value]]
  const W = 320, H = 190, l = 46, r = 10, t = 10, b = 26, V = groups.map(g => g[1]); let lo = Math.min(0, ...V), hi = Math.max(0, ...V); if (hi - lo < 1e-12) hi = 1; const pad = (hi - lo) * 0.08; if (lo < 0) lo -= pad; if (hi > 0) hi += pad; const Y = v => t + (H - t - b) * (hi - v) / (hi - lo), w = (W - l - r) / groups.length, ink = o.mono ? "#000" : GREY; let g = "";
  ticks(lo, hi).t.forEach(v => { g += `${o.mono ? "" : `<line x1="${l}" x2="${W - r}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" stroke="#eef1f7"/>`}<text x="${l - 5}" y="${(Y(v) + 3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="${ink}">${+v.toPrecision(4)}</text>`; });
  groups.forEach(([n, v], i) => { const a = Y(Math.max(v, 0)), h = Math.abs(Y(v) - Y(0)); g += `<rect x="${(l + w * i + w * 0.14).toFixed(1)}" y="${a.toFixed(1)}" width="${(w * 0.72).toFixed(1)}" height="${Math.max(h, 0.5).toFixed(1)}" rx="2" fill="${o.mono ? "#8a8a8a" : BLUE}"><title>${esc(n)}: ${f(v, 2)}</title></rect><text x="${(l + w * (i + 0.5)).toFixed(1)}" y="${H - 9}" text-anchor="middle" font-size="${groups.length > 6 ? 9.5 : 10}" fill="${ink}">${esc(n)}</text>`; });
  g += `<line x1="${l}" x2="${W - r}" y1="${Y(0).toFixed(1)}" y2="${Y(0).toFixed(1)}" stroke="${o.mono ? "#000" : "#9aa6bd"}"/>`; return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}
const barCell = (title, groups, sub) => `<div class="chart"><h4>${esc(title)}${sub ? ` <span class="hint">${esc(sub)}</span>` : ""}</h4>${bars(groups)}</div>`;

// ---------------------------------------------------------------- results
const steadyRows = s => [["Discount factor, a year", f(s.beta, 4)], ["Real interest rate, percent a year", f(s.rate, 2)], ["Assets of households, percent of annual GDP", f(s.assets, 1)], ["Consumption, percent of GDP", f(s.consumption, 1)], ["Taxes, percent of GDP", f(s.tax, 1)],
  ["Average propensity to consume, percent in the quarter of the transfer", f(s.mpc, 1)], ["Average propensity to consume, percent in the first year", f(s.mpc_year, 1)], ["Households without assets or at the limit, percent", f(s.limit, 1)], ...(s.htm > 0 ? [["Hand-to-mouth households added, percent", f(s.htm, 1)]] : []), ["Gini index of wealth", f(s.gini, 3)], ["Wealth of the richest 10%, percent", f(s.top10, 1)], ["Wealth of the richest 1%, percent", f(s.top1, 1)], ["Wealth of the poorer half, percent", f(s.bottom50, 1)]];
const WHO = [["hank", "HANK", BLUE], ["rank", "Representative household (RANK)", ORANGE], ["tank", "Savers and hand-to-mouth (TANK)", GREEN]], cut = y => y.slice(0, VIEW.len + 1), who = d => WHO.filter(([k]) => d.irf.y[k]), size = d => { const s = SHOCKS.find(x => x[0] === d.name); return `${num(d.size)} ${Math.abs(d.size) === 1 ? s[2].replace("points", "point") : s[2]}, persistence ${num(d.rho)}`.replace(" % ", "% ").replace(" %,", "%,"); };
const quint = ["Poorest fifth", "2nd", "3rd", "4th", "Richest fifth"], deciles = v => v.map((x, i) => [String(i + 1), x]);
const profile = s => [0, 4, 8, 16].map((q, i) => ({ y: s.impc_income[i], color: PAL[i], name: q ? `Income in ${q} quarters` : "Income now" }));
const table = (head, rows, first = 1) => `<div class="table-wrap"><table><thead><tr>${head.map((h, i) => `<th class="${i >= first ? "n" : ""}">${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td class="${i >= first ? "n" : ""}">${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
const key = items => `<p class="hint dl-key">${items.map(([c, n, d]) => `<span><i style="${d === "area" ? `background:${c};height:10px` : `border-top:${d ? "2px dashed" : "3px solid"} ${c}`}"></i>${esc(n)}</span>`).join("")}</p>`;
const irfTable = d => [["Variable", "Unit", ...[0, 1, 4, 8, 20].map(h => h ? `Quarter ${h}` : "Impact")], VARS.map(([k, n, u]) => [n, u, ...[0, 1, 4, 8, 20].map(h => f(d.irf[k].hank[h]))])];
const multTable = d => [["Model", "Impact", "First year", "Present value"], who(d).map(([k, n]) => [n, f(d.multiplier[k].impact, 2), f(d.multiplier[k].year, 2), f(d.multiplier[k].total, 2)])];
function draw() {
  const r = LAST, s = r.steady_state, d = r.shocks[VIEW.shock]; $("results").style.display = "block"; $("res-notes").hidden = !r.notes.length; $("res-notes").innerHTML = r.notes.map(esc).join("<br>");
  $("metrics").innerHTML = [["Propensity to consume", f(s.mpc, 0) + "% a quarter"], ["In the first year", f(s.mpc_year, 0) + "%"], ["Without assets or at the limit", f(s.limit, 0) + "%"], ["Gini index of wealth", f(s.gini, 2)], ["Discount factor", f(s.beta, 3) + " a year"]].map(([k, v]) => `<div class="metric"><small>${k}</small><b>${esc(v)}</b></div>`).join("");
  const parts = Object.entries(d.decomposition);
  box.innerHTML = `<h3>Download the model and its results</h3><div id="hk-get"></div>
<h3>Responses of the economy</h3><div class="unit"><label for="v-shock">Shock:</label><select id="v-shock">${r.shocks.map((x, i) => `<option value="${i}"${i === VIEW.shock ? " selected" : ""}>${esc(x.label)}</option>`).join("")}</select><label for="v-len">Quarters:</label><select id="v-len">${[20, 40, 60].map(k => `<option${k === VIEW.len ? " selected" : ""}>${k}</option>`).join("")}</select><span class="hint">${esc(size(d))}${s.tank_share ? `. TANK: ${f(s.tank_share, 0)}% of households are hand-to-mouth.` : ""}</span></div>
${key(who(d).map(([, n, c], i) => [c, n, i > 0]))}<div class="charts irf">${VARS.map(([k, n, u]) => cell(n, who(d).map(([m, t, c], i) => ({ y: cut(d.irf[k][m]), color: c, name: t.replace(/.*\((.*)\)/, "$1"), dash: i > 0, w: i ? 1.2 : 1.8 })), { zero: true, sub: u, irf: true })).join("")}</div>
${table(...irfTable(d), 2)}
${d.multiplier ? `<h3>Multiplier</h3><p class="hint">GDP for one unit of ${d.name === "g" ? "government purchases" : "transfers"}.</p>${table(...multTable(d))}` : ""}
<h3>Why consumption moves</h3><p class="hint">The response of consumption, split into what households react to. Percent of GDP.</p>${key(parts.map(([k], i) => [PAL[i], k, "area"]).concat([["#111", "Consumption"]]))}<div class="charts"><div class="chart"><h4>Consumption, by channel</h4>${chart([{ y: cut(d.irf.c.hank), color: "#111", name: "Consumption", w: 1.4 }], { stack: parts.map(([k, y], i) => ({ name: k, y: cut(y), color: PAL[i] })) })}</div>${barCell("Consumption on impact, by wealth", quint.map((q, i) => [q, d.by_wealth[i]]), "percent")}</div>
<h3>Households in the steady state</h3><div class="charts">${barCell("Propensity to consume, by wealth", deciles(s.mpc_by_wealth), "percent a quarter; tenths of households")}${cell("Lorenz curve of wealth", [{ x: s.lorenz.map((_, i) => i), y: s.lorenz.map(v => 100 * v), color: BLUE, name: "Wealth" }, { x: [0, 100], y: [0, 100], color: GREY, dash: true, name: "Equality", w: 1.2 }], { sub: "percent of wealth, percent of households", word: "Households" })}${cell("Spending out of income in one quarter", profile(s), { sub: "percent of the income", zero: true })}</div>${key(profile(s).map(q => [q.color, q.name]))}
${table(["", "Value"], steadyRows(s))}
<details class="rx" id="hk-vary"${SWEEP ? " open" : ""}><summary>Vary a setting</summary><p class="hint" style="margin:8px 0">Solves the economy once for each value and draws the responses together.</p><div class="sweepform"><label>Setting<select id="sw-k">${Object.keys(START).filter(k => typeof START[k] === "number" && !off(k) && !["htm", "mpc"].includes(k)).map(k => `<option value="${k}"${(SWEEP ? SWEEP.k : "debt") === k ? " selected" : ""}>${esc(NAME[k])}</option>`).join("")}</select></label><label>Values<input id="sw-v" autocomplete="off" value="${esc(SWEEP ? SWEEP.text : "30, 60, 120")}"></label><button class="btn" id="sw-run" type="button">Compare</button></div><div id="sw-out">${SWEEP ? sweepView() : ""}</div></details>`;
  $("v-shock").onchange = e => { VIEW.shock = +e.target.value; keepPlace(draw); }; $("v-len").onchange = e => { VIEW.len = +e.target.value; keepPlace(draw); }; OESDownloads.mount($("hk-get"), { build: report, name: () => "hank_model", sheets: () => LAST.shocks.flatMap(d => OESDownloads.series(d.label, "Quarter", who(d).flatMap(([m, , ], i) => VARS.map(([k, n, u]) => [`${n}, ${u}, ${["HANK", "RANK", "TANK"][i]}`, d.irf[k][m]])))), file: { label: "Python program", name: () => "hank.py", text: program, about: "the program that solves this model. Type: python hank.py" } });
  $("sw-run").onclick = sweep;
  $("sw-k").onchange = e => { const v = val(LAST.settings[e.target.value]); $("sw-v").value = (v ? [v / 2, v, v * 2] : [0, 0.25, 0.5]).map(x => +x.toPrecision(3)).join(", "); };
}
const keepPlace = go => { const y = window.scrollY; go(); window.scrollTo(0, y); };
const sweep = () => busy("Starting…", async () => {
  const k = $("sw-k").value, text = $("sw-v").value, V = text.split(/[;\s]+|,\s+|,(?=\d+(?:,|$))/).map(x => x.replace(/,$/, "")).filter(Boolean).map(val); if (!V.length || V.some(v => !isFinite(v))) throw new Error("Write the values with commas between them, for example 30, 60, 120."); if (V.length > 8) throw new Error("Use at most 8 values.");
  const sh = LAST.shocks.map(d => ({ name: d.name, size: d.size, rho: d.rho })), R = [], keep = S; S = { ...LAST.settings };
  try { for (const v of V) { const r = await solve({ parameters: request({ [k]: v }), shocks: sh, horizon: 60, compare: false }, `Solving for ${NAME[k]}: ${v}…`); R.push([v, r]); } } finally { S = keep; }
  if (R.every(([, r]) => !r.ok)) throw new Error(R[0][1].error); SWEEP = { k, text, R }; keepPlace(draw);
});
function sweepView() {
  const ok = SWEEP.R.filter(([, r]) => r.ok), bad = SWEEP.R.filter(([, r]) => !r.ok), n = NAME[SWEEP.k];
  return `${bad.map(([v, r]) => `<p class="hint">${esc(n)} ${num(v)}: ${esc(r.error)}</p>`).join("")}${key(ok.map(([v], i) => [PAL[i], `${n}: ${num(v)}`]))}<div class="charts irf">${VARS.slice(0, 4).concat([VARS[9]]).map(([k, t, u]) => cell(t, ok.map(([v, r], i) => ({ y: cut(r.shocks[VIEW.shock].irf[k].hank), color: PAL[i], name: num(v) })), { zero: true, sub: u, irf: true })).join("")}</div>${table([n, "Propensity to consume, % a quarter", "Without assets or at the limit, %", "GDP on impact, %", "GDP, sum of the first year, %"], ok.map(([v, r]) => { const y = r.shocks[VIEW.shock].irf.y.hank; return [num(v), f(r.steady_state.mpc, 1), f(r.steady_state.limit, 1), f(y[0]), f(y[0] + y[1] + y[2] + y[3])]; }))}`;
}
async function program() {
  const r = await fetch("hank.py?v=20261226a"); if (!r.ok) throw new Error("The program could not be downloaded."); const code = await r.text(), at = code.indexOf('if __name__ == "__main__":'), keep = S; S = { ...LAST.settings }; const p = request(); S = keep; const py = v => v === null ? "None" : typeof v === "string" ? `"${v}"` : String(v);
    return `${code.slice(0, at)}if __name__ == "__main__":                                 # python hank.py: the economy of the page\n    z = run({"parameters": {${Object.entries(p).map(([k, v]) => `"${k}": ${py(v)}`).join(", ")}},\n             "shocks": [${LAST.shocks.map(d => `{"name": "${d.name}", "size": ${d.size}, "rho": ${d.rho}}`).join(", ")}], "horizon": 40})\n    for k, v in z["steady_state"].items():\n        if isinstance(v, float):\n            print(f"{k:14}{v:12.4f}")\n    for d in z["shocks"]:\n        print(d["label"], "GDP:", [round(v, 4) for v in d["irf"]["y"]["hank"][:9]])\n    # every response is in z["shocks"][j]["irf"][variable]["hank" | "rank" | "tank"]\n`;
}

// ---------------------------------------------------------------- the equations and the report
const EQS = q => [["Households choose consumption c and savings a. Productivity e follows a Markov chain, and debt cannot exceed the limit.", ["V_t(e,a_{t-1}) = \\max_{c,a} \\frac{c^{1-\\sigma}}{1-\\sigma} + \\beta E_t V_{t+1}(e_{t+1},a)", ], ["c + a = (1+r_t) a_{t-1} + Z_t e + T_t , a ≥ a_{min}"]],
  [`${q.profits === "equal" ? "Z is the wage income after taxes; profits are paid in equal parts." : `Z is income ${q.tax === "income" ? "after taxes" : "before taxes"}; wages and profits go to households in proportion to their productivity.`} D is the distribution of households, and C is aggregate consumption.`, ["C_t = ∫ c_t(e,a) dD_t(e,a)"]],
  ["Firms", ["Y_t = A_t N_t"], [q.price === "sticky" ? "\\pi_t = \\kappa_p (\\tilde w_t - \\tilde A_t + u^p_t) + \\frac{1}{1+r} E_t \\pi_{t+1}" : "w_t = \\frac{A_t}{1+u^p_t}"]],
  ["Unions set hours and wages for all households. A tilde marks the relative distance from the steady state, and τ is the tax rate.", [q.wage === "sticky" ? "\\pi^w_t = \\kappa_w (\\nu \\tilde N_t + \\sigma \\tilde C_t - \\tilde w_t" + (q.tax === "income" ? " + \\frac{\\tau_t-\\bar \\tau}{1-\\bar \\tau}" : "") + " + u^w_t) + \\frac{1}{1+r} E_t \\pi^w_{t+1}" : "\\tilde w_t = \\nu \\tilde N_t + \\sigma \\tilde C_t" + (q.tax === "income" ? " + \\frac{\\tau_t-\\bar \\tau}{1-\\bar \\tau}" : "") + " + u^w_t"]],
  ["Central bank and the return on assets", [q.rule === "taylor" ? "i_t = \\rho_i i_{t-1} + (1-\\rho_i)(r + \\phi_\\pi \\pi_t + \\phi_y \\tilde Y_t) + m_t" : "i_t = r + E_t \\pi_{t+1} + m_t"], [q.bonds === "nominal" ? "1+r_t = \\frac{1+i_{t-1}}{1+\\pi_t}" : "1+r_t = \\frac{1+i_{t-1}}{1+E_{t-1} \\pi_t}"]],
  ["Government: B is debt, X are taxes, G are purchases and T are transfers.", ["B_t = (1+r_t) B_{t-1} + G_t + T_t - X_t"], ["X_t = \\bar X + \\phi_b (B_{t-1}-\\bar B) + s (G_t-\\bar G+T_t-\\bar T)"]], ["Goods market", ["Y_t = C_t + G_t"]]];
function showEquations() { if (window.OESModelMath && window.HANKPaper) $("hk-eqs").innerHTML = `<div class="dz-paper">${OESModelMath.html(HANKPaper.write(S, SHOCKS.map(q => q[0])))}</div>`; }
$("hk-model").addEventListener("toggle", () => { if ($("hk-model").open) showEquations(); });
async function picture(items, cols = 3) {      // items: [title, svg text]; one black-and-white figure as PNG
  const w = +/viewBox="0 0 ([\d.]+)/.exec(items[0][1])[1], tall = +/viewBox="0 0 [\d.]+ ([\d.]+)/.exec(items[0][1])[1], fs = w < 200 ? 10.5 : 13, wrap = t => { const out = [""]; t.split(" ").forEach(x => { const a = out[out.length - 1]; (a + " " + x).length * fs * 0.45 > (w < 200 ? 114 : w - 8) && a ? out.push(x) : out[out.length - 1] = a ? a + " " + x : x; }); return out.slice(0, 3); };
  const names = items.map(([t]) => wrap(t)), top = Math.max(...names.map(q => q.length)) * (fs + 1.5) + 3, h = tall + top + 4, mid = w < 200 ? 93 : 185, rows = Math.ceil(items.length / cols), W = w * cols, H = h * rows, left = w * Math.max(0, cols - items.length) / 2, svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="Times New Roman, Liberation Serif, serif"><rect width="100%" height="100%" fill="#fff"/>${items.map(([t, s], i) => `<g transform="translate(${left + w * (i % cols)},${h * Math.floor(i / cols)})">${names[i].map((q, k) => `<text x="${mid}" y="${(top - 4 - (names[i].length - 1 - k) * (fs + 1.5)).toFixed(1)}" text-anchor="middle" font-size="${fs}">${esc(q)}</text>`).join("")}<g transform="translate(0,${top})">${s.replace(/^<svg[^>]*>|<\/svg>$/g, "")}</g></g>`).join("")}</svg>`;
  const img = new Image(); await new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg); }); const c = document.createElement("canvas"); const z = w < 200 ? 6 : 3; c.width = W * z; c.height = H * z; const x = c.getContext("2d"); x.drawImage(img, 0, 0, c.width, c.height); const b = await new Promise(ok => c.toBlob(ok, "image/png")); return { png: new Uint8Array(await b.arrayBuffer()), w: c.width, h: c.height, svg, full: w < 200 && items.length > 2 };
}
async function report() {
  const r = LAST, q = r.settings, s = r.steady_state, blocks = [], figs = []; let nt = 0, nf = 0, ns = 0, ne = 0; const H = t => blocks.push({ k: "h", text: `${++ns}. ${t}` }), P = text => blocks.push({ k: "p", text }), T = (title, columns, rows) => blocks.push({ k: "table", n: ++nt, title, columns, rows, foot: [] }), F = async (title, items, cols = 3) => { const most = cols * 4; for (let i = 0; i < items.length; i += most) { const at = figs.length; figs.push(await picture(items.slice(i, i + most), cols)); blocks.push({ k: "fig", n: ++nf, index: at, title: title + (i ? " (continued)" : "") }); } };
  const paper = HANKPaper.write(q, r.shocks.map(d => d.name)); H("Model"); blocks.push(...paper.blocks); H("Calibration"); P("The model is calibrated at quarterly frequency, and Table 1 reports the parameter values. The discount factor is internally calibrated: it is the value at which household savings are equal to public debt. The basis of the other values has to be documented for the country under study. What do these values imply for the distribution of wealth and the propensity to consume?");
  blocks.push({ ...OESModelMath.wordDoc({ blocks: [{ k: "table", title: "Parameters", columns: ["Symbol", "Description", "Value", "Basis/source"], rows: [[{ tex: "\\beta" }, "Discount factor in a quarter", num(s.beta_quarter), "Internally calibrated"], ...HANKPaper.rows(GROUPS.flatMap(g => g[2]).filter(([k]) => !hidden(q, k)).map(([k, n]) => [k, n, CHOICE[k] ? CHOICE[k][q[k]] : num(val(q[k]))]))], note: "One period is a quarter. Percentages and ratios are measured as stated in the description." }] }).blocks[0], n: ++nt });
  H("Steady state"); T("Households in the steady state", ["", "Value"], steadyRows(s)); await F("Households in the steady state", [["Propensity to consume by tenth of wealth, percent", bars(deciles(s.mpc_by_wealth), { mono: true })], ["Lorenz curve of wealth, percent", chart([{ x: s.lorenz.map((_, i) => i), y: s.lorenz.map(v => 100 * v) }, { x: [0, 100], y: [0, 100], dash: true }], { mono: true })], ["Spending out of a transfer, percent", chart([{ y: s.impc }], { mono: true, zero: true })]]);
  for (const d of r.shocks) {
    H(d.label); P(`Shock of ${size(d)}. Solid: HANK. ${d.irf.y.rank ? "Dashed: representative household. Dotted: savers and hand-to-mouth households, with the share that gives the same average propensity to consume." : ""}`);
    await F(`Responses to the shock: ${d.label.toLowerCase()}`, VARS.map(([k, n, u]) => [`${n}, ${u}`, chart(who(d).map(([m], i) => ({ y: cut(d.irf[k][m]), dash: i === 1, dot: i === 2 })), { mono: true, zero: true, irf: true })]), 4); T(`Responses to the shock: ${d.label.toLowerCase()}, HANK`, ...irfTable(d)); if (d.multiplier) T("Multiplier of GDP", ...multTable(d));
    const p = Object.entries(d.decomposition), at = [0, 1, 4, 8, 20]; T("Consumption by channel, percent of GDP", ["Channel", ...at.map(h => h ? `Quarter ${h}` : "Impact")], [...p.map(([k, y]) => [k, ...at.map(h => f(y[h]))]), ["Consumption", ...at.map(h => f(d.irf.c.hank[h]))]]); T("Consumption on impact by wealth, percent", quint, [d.by_wealth.map(v => f(v))]);
  }
  blocks.push({ k: "h", text: "References" }, ...paper.refs.map(text => ({ k: "ref", text })));
  return [{ title: "Heterogeneous-agent New Keynesian model", author: "", blocks }, figs];
}
const hidden = (q, k) => { const keep = S; S = q; const h = off(k); S = keep; return h; };
const texed = t => t.replace(/≥/g, "\\geq ").replace(/∫/g, "\\int ").replace(/ , /g, ",\\quad ");
const estimate = request => new Promise((ok, bad) => { const job = ++jobs; waiting[job] = { ok, bad }; getWorker().postMessage({ cmd: "estimate", job, request }); });
/* new values for the settings and the shocks, for example from an estimation */
function set(values, sizes) { S = { ...S, ...values }; form(); sizes.forEach(z => { document.querySelector(`[data-s="${z.name}"]`).checked = true; document.querySelector(`[data-z="${z.name}"]`).value = z.size; document.querySelector(`[data-r="${z.name}"]`).value = z.rho; }); }
window.HANKLab = { esc, f, num, val, chart, cell, key, table, picture, hover, busy, request, estimate, set, texed, stop: () => getWorker().postMessage({ cmd: "stop" }), settings: () => S, equations: () => EQS(S), hidden, SHOCKS, VARS, NAME, CHOICE, PAL, onProgress: null,
  parameters: () => GROUPS.flatMap(g => g[2]).filter(([k]) => !off(k)).map(([k, n]) => [n, CHOICE[k] ? CHOICE[k][S[k]] : num(val(S[k]))]) };
form(); getWorker().postMessage({ cmd: "init" });
})();
