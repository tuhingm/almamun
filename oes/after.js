/* Designed and implemented by Dr Tuhin Al Mamun.
   OES after estimation: Wald tests of any restriction on the coefficients (linear or nonlinear, one or several together), estimates of
   any combination of coefficients with delta-method standard errors, and predictions. It uses the coefficients and the covariance matrix
   that the engine returns with a result, so nothing is estimated again. compute() needs no page, so tools can test it. */
(function (root) {
"use strict";
// ---------------------------------------------------------------- distributions
function lgamma(x) { if (x < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * x)) - lgamma(1 - x);
  const g = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7]; x -= 1; let a = g[0]; for (let i = 1; i < 9; i++) a += g[i] / (x + i); const t = x + 7.5; return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a); }
function ibeta(x, a, b) {         // regularized incomplete beta
  if (x <= 0) return 0; if (x >= 1) return 1; const front = Math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * Math.log(x) + b * Math.log(1 - x)); if (x > (a + 1) / (a + b + 2)) return 1 - ibeta(1 - x, b, a);
  let f = 1, c = 1, d = 0; for (let i = 0; i <= 400; i++) { const m = i >> 1, n = i === 0 ? 1 : i % 2 === 0 ? m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)) : -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1)); d = 1 + n * d; d = 1 / (Math.abs(d) < 1e-300 ? 1e-300 : d); c = 1 + n / c; c = Math.abs(c) < 1e-300 ? 1e-300 : c; const k = c * d; f *= k; if (i && Math.abs(1 - k) < 1e-15) break; } return front * (f - 1) / a; }
function gammaq(a, x) {           // upper regularized incomplete gamma
  if (x <= 0) return 1; const e = Math.exp(-x + a * Math.log(x) - lgamma(a)); if (x < a + 1) { let s = 1 / a, t = s; for (let n = 1; n < 1000; n++) { t *= x / (a + n); s += t; if (t < s * 1e-16) break; } return 1 - s * e; }
  let b = x + 1 - a, c = 1e300, d = 1 / b, h = d; for (let i = 1; i < 1000; i++) { const an = -i * (i - a); b += 2; d = an * d + b; if (Math.abs(d) < 1e-300) d = 1e-300; c = b + an / c; if (Math.abs(c) < 1e-300) c = 1e-300; d = 1 / d; const k = d * c; h *= k; if (Math.abs(k - 1) < 1e-15) break; } return h * e; }
const pF = (F, q, n) => ibeta(n / (n + q * F), n / 2, q / 2), pChi = (x, q) => gammaq(q / 2, x / 2), pT = (t, n) => n ? ibeta(n / (n + t * t), n / 2, 0.5) : pChi(t * t, 1);
function crit(n, level = 0.95) { let lo = 0, hi = 1e4; for (let i = 0; i < 200; i++) { const m = (lo + hi) / 2; pT(m, n) > 1 - level ? lo = m : hi = m; } return (lo + hi) / 2; }

// ---------------------------------------------------------------- expressions in the coefficients, with exact derivatives
function parse(text, names) {
  const byLen = [...names].sort((a, b) => b.length - a.length), word = c => c !== undefined && /[\p{L}\p{N}_.]/u.test(c), toks = []; let i = 0; text = text.replace(/[−–]/g, "-").replace(/×/g, "*").replace(/÷/g, "/");
  while (i < text.length) {
    if (/\s/.test(text[i])) { i++; continue; }
    const nm = byLen.find(n => text.startsWith(n, i) && !(word(n[0]) && word(text[i - 1])) && !(word(n[n.length - 1]) && word(text[i + n.length]))); if (nm !== undefined && !/^\d+(\.\d+)?$/.test(nm)) { toks.push({c: names.indexOf(nm)}); i += nm.length; continue; }
    const num = /^(\d+\.?\d*|\.\d+)(e[+-]?\d+)?/i.exec(text.slice(i)); if (num) { toks.push({n: +num[0]}); i += num[0].length; continue; }
    const fn = /^(exp|log|ln|sqrt|abs)\s*(?=\()/i.exec(text.slice(i)); if (fn) { toks.push({f: fn[1].toLowerCase()}); i += fn[0].length; continue; }
    if ("+-*/^()=".includes(text[i])) { toks.push(text[i]); i++; continue; }
    const bad = /^[\p{L}\p{N}_.]+/u.exec(text.slice(i)); throw new Error(bad ? `"${bad[0]}" is not a coefficient of this equation.` : `The sign "${text[i]}" cannot be used here.`);
  }
  let p = 0; const K = names.length, con = v => ({v, g: new Float64Array(K)}), map = (a, f, d) => ({v: f(a.v), g: a.g.map(x => x * d(a.v))}), peek = () => toks[p], eat = t => { if (toks[p] !== t) throw new Error(t === ")" ? "A closing bracket is missing." : "The expression is not complete."); p++; };
  const atom = b => { const t = toks[p++]; if (t === undefined) throw new Error("The expression is not complete."); if (t === "(") { const e = sum(b); eat(")"); return e; } if (t === "-") { const e = power(b); return map(e, v => -v, () => -1); } if (t === "+") return power(b);
    if (t.c !== undefined) { const r = con(b[t.c]); r.g[t.c] = 1; return r; } if (t.n !== undefined) return con(t.n);
    if (t.f) { eat("("); const e = sum(b); eat(")"); return t.f === "exp" ? map(e, Math.exp, Math.exp) : t.f === "sqrt" ? map(e, Math.sqrt, v => 0.5 / Math.sqrt(v)) : t.f === "abs" ? map(e, Math.abs, Math.sign) : map(e, Math.log, v => 1 / v); } throw new Error("The expression is not complete."); };
  const power = b => { const a = atom(b); if (peek() !== "^") return a; p++; const e = power(b), v = Math.pow(a.v, e.v); return {v, g: a.g.map((x, k) => (x ? e.v * Math.pow(a.v, e.v - 1) * x : 0) + (e.g[k] ? v * Math.log(a.v) * e.g[k] : 0))}; };
  const prod = b => { let a = power(b); for (;;) { const t = peek(); if (t === "*" || t !== undefined && typeof t === "object" || t === "(") { if (t === "*") p++; const e = power(b), x = a; a = {v: x.v * e.v, g: x.g.map((z, k) => z * e.v + x.v * e.g[k])}; } else if (t === "/") { p++; const e = power(b), x = a; a = {v: x.v / e.v, g: x.g.map((z, k) => (z * e.v - x.v * e.g[k]) / (e.v * e.v))}; } else return a; } };
  const sum = b => { let a = prod(b); while (peek() === "+" || peek() === "-") { const s = toks[p++] === "+" ? 1 : -1, e = prod(b), x = a; a = {v: x.v + s * e.v, g: x.g.map((z, k) => z + s * e.g[k])}; } return a; };
  return b => { p = 0; const sides = [sum(b)]; while (peek() === "=") { p++; sides.push(sum(b)); } if (p < toks.length) throw new Error("The expression could not be read near its end."); return sides; };
}
function solve(A, y) {            // Cholesky; null when the restrictions overlap
  const n = A.length, L = A.map(r => r.slice()), s = A.map((r, i) => Math.sqrt(r[i])); if (s.some(v => !(v > 0))) return null;
  for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) { let t = A[i][j] / (s[i] * s[j]); for (let k = 0; k < j; k++) t -= L[i][k] * L[j][k]; if (i === j) { if (t < 1e-11) return null; L[i][i] = Math.sqrt(t); } else L[i][j] = t / L[j][j]; }
  const z = []; for (let i = 0; i < n; i++) { let t = y[i] / s[i]; for (let k = 0; k < i; k++) t -= L[i][k] * z[k]; z[i] = t / L[i][i]; } return z.reduce((a, v) => a + v * v, 0);
}
const quad = (g, h, V) => { let s = 0; for (let i = 0; i < g.length; i++) if (g[i]) for (let j = 0; j < h.length; j++) if (h[j]) s += g[i] * V[i][j] * h[j]; return s; };

/* One line of text. With "=" it is a test (parts separated by commas are tested together); without it, an estimate. */
function compute(eq, line) {
  const parts = line.split(/[,;]/).map(s => s.trim()).filter(Boolean); if (!parts.length) throw new Error("Write a restriction, for example " + (eq.names[1] || eq.names[0]) + " = 0.");
  const read = parts.map(t => parse(t, eq.names)), res = read.map(f => f(eq.b)), moved = eq.b.map(v => v * 1.1 + 0.01), nl = read.some((f, i) => f(moved).some((s, k) => s.g.some((z, j) => Math.abs(z - res[i][k].g[j]) > 1e-9 * (1 + Math.abs(z))))), df = eq.dist === "t" ? eq.df : null, tests = res.some(s => s.length > 1);
  if (!tests && parts.length > 1) throw new Error("Write one estimate per line, or add = to each part to test them together.");
  const combo = d => { const se = Math.sqrt(quad(d.g, d.g, eq.V)); if (!isFinite(d.v) || !(se > 0)) throw new Error(d.g.some(v => v) ? "This expression cannot be computed at the estimates." : "The expression has no coefficient in it."); const c = crit(df); return {est: d.v, se, t: d.v / se, p: pT(d.v / se, df), lo: d.v - c * se, hi: d.v + c * se}; };
  if (!tests) return {kind: "estimate", text: line.trim(), nl, ...combo(res[0][0])};
  const r = res.flatMap(s => s.length > 1 ? s.slice(1).map((x, i) => ({v: s[i].v - x.v, g: s[i].g.map((z, k) => z - x.g[k])})) : [s[0]]);
  if (r.some(d => !d.g.some(v => v))) throw new Error("Each part needs at least one coefficient."); if (r.some(d => !isFinite(d.v))) throw new Error("This expression cannot be computed at the estimates.");
  const Q = r.length, W = solve(r.map(a => r.map(b => quad(a.g, b.g, eq.V))), r.map(d => d.v)); if (W === null) throw new Error("These restrictions overlap: at least one follows from the others.");
  const stat = df ? W / Q : W; return {kind: "test", text: line.trim(), nl, q: Q, stat, df, dist: df ? `F(${Q}, ${+df.toFixed(1)})` : `chi2(${Q})`, p: df ? pF(stat, Q, df) : pChi(stat, Q), ...(Q === 1 ? {diff: combo(r[0])} : {})};
}
root.OESAfter = {compute, parse, pF, pChi, pT, crit};
if (typeof document === "undefined") return;

// ---------------------------------------------------------------- the panel in the results
const $ = id => document.getElementById(id), O = window.OES, esc = O.esc, n4 = v => O.num(+v.toFixed(Math.abs(v) < 0.001 ? 7 : 4)), pv = p => p < 0.0001 ? "< 0.0001" : p.toFixed(4), WITH_X = /^(ols|pols|re|pcse|fgls)$/;
const isConst = n => /^(const|_cons|constant|intercept|\(intercept\)|c)$/i.test(n), label = e => e.title.replace(/^Equation: /, "");
$("tables").insertAdjacentHTML("beforebegin", `<details class="rx" id="after" open hidden><summary>Test your own equation</summary><div class="abody"></div></details>`);
function values(r) {               // means of the regressors, for predictions
  if (!WITH_X.test(r.model.id) || !window.OESGraphs || !O.data || O.data.name !== r.data) return null; const eq = r.out.equations[0], xs = eq.names.filter(n => !isConst(n)); if (xs.length === eq.names.length) return null;
  const f = OESGraphs.frame(r.spec.ops); if (!f || !xs.every(x => f.num[x])) return null; return xs.map(x => { const a = f.num[x].filter(v => v !== null); return [x, a.reduce((s, v) => s + v, 0) / a.length]; });
}
function show() {
  const r = O.result, box = $("after"), E = r && r.out.equations || []; box.hidden = !E.length; if (!E.length) return; r.after = r.after || []; let cur = 0;
  const body = box.querySelector(".abody"), X = values(r);
  body.innerHTML = `<p class="hint">Write what you want to test, using the names below. Separate several conditions with commas to test them together. Leave out "=" to get an estimate with its interval.</p>${E.length > 1 ? `<label class="aeq">Equation <select>${E.map((e, i) => `<option value="${i}">${esc(label(e))}</option>`).join("")}</select></label>` : ""}
<div class="aq"></div><div class="anames" role="group" aria-label="Names to insert"></div><form class="arow"><input type="text" id="after-in" aria-label="Restriction or expression" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="btn" type="submit">Test</button></form><p class="mkmsg" role="alert"></p>${X ? `<details class="apred"><summary>Predict a value</summary><p class="hint">The boxes start at the mean of each variable. Change any of them.</p><div class="grid2">${X.map(([x, m], i) => `<div class="field"><label for="ap-${i}">${esc(x)}</label><input id="ap-${i}" data-x="${esc(x)}" value="${+m.toPrecision(5)}" inputmode="decimal"></div>`).join("")}</div><button type="button" class="btn2">Predict</button></details>` : ""}<div class="aout" aria-live="polite"></div>`;
  const input = body.querySelector("#after-in"), msg = body.querySelector(".mkmsg"), put = t => { const a = input.selectionStart ?? input.value.length, b = input.selectionEnd ?? a, l = input.value.slice(0, a), s = (l && !/\s$/.test(l) ? " " : "") + t + " "; input.value = l + s + input.value.slice(b); input.focus({preventScroll: true}); const at = a + s.length; input.setSelectionRange(at, at); };
  const names = () => {
    const e = E[cur], xs = e.names.filter(n => !isConst(n)), two = xs.slice(0, 2), ready = [[xs.length > 1 ? "All slopes are zero" : `${xs[0]} is zero`, xs.map(x => `${x} = 0`).join(", ")], ...(two.length > 1 ? [["First two are equal", `${two[0]} = ${two[1]}`], ["First two add to one", `${two[0]} + ${two[1]} = 1`]] : [])]; input.placeholder = two.length > 1 ? `${two[0]} = ${two[1]}` : `${xs[0] || e.names[0]} = 0`;
    body.querySelector(".aq").innerHTML = xs.length ? ready.map(([t, v]) => `<button type="button" data-v="${esc(v)}">${esc(t)}</button>`).join("") : ""; body.querySelectorAll(".aq button").forEach(b => b.onclick = () => { input.value = b.dataset.v; run(); });
    body.querySelector(".anames").innerHTML = e.names.slice(0, 40).map(n => `<button type="button">${esc(n)}</button>`).join(""); body.querySelectorAll(".anames button").forEach(b => b.onclick = () => put(b.textContent));
  };
  const draw = () => {
    const T = r.after.filter(a => a.kind === "test"), S = r.after.filter(a => a.kind !== "test"), eqn = a => E.length > 1 ? `<small>${esc(a.eq)}</small>` : "", del = a => `<button type="button" data-del="${r.after.indexOf(a)}" aria-label="Remove ${esc(a.text)}">Remove</button>`;
    body.querySelector(".aout").innerHTML = (T.length ? `<div class="table-wrap" tabindex="0" role="region" aria-label="Tests"><table><thead><tr><th>Null hypothesis</th><th>Statistic</th><th>Distribution</th><th>p-value</th><th>Decision at 5%</th><th></th></tr></thead><tbody>${T.map(a => `<tr><td>${esc(a.text)}${eqn(a)}</td><td>${esc(n4(a.stat))}</td><td>${esc(a.dist)}</td><td>${pv(a.p)}</td><td>${a.p < 0.05 ? "Rejected" : "Not rejected"}</td><td>${del(a)}</td></tr>`).join("")}</tbody></table></div>` : "") +
      (S.length ? `<div class="table-wrap" tabindex="0" role="region" aria-label="Estimates"><table><thead><tr><th>Expression</th><th>Estimate</th><th>Std. err.</th><th>p-value</th><th>95% interval</th><th></th></tr></thead><tbody>${S.map(a => `<tr><td>${esc(a.text)}${eqn(a)}</td><td>${esc(n4(a.est))}</td><td>${esc(n4(a.se))}</td><td>${pv(a.p)}</td><td>${esc(n4(a.lo))} to ${esc(n4(a.hi))}</td><td>${del(a)}</td></tr>`).join("")}</tbody></table></div>` : "") + (r.after.length ? `<p class="tnote">Wald tests with the covariance matrix of the estimates${r.after.some(a => a.nl) ? "; nonlinear expressions use the delta method" : ""}. They are added to the paper report.</p>` : "");
    body.querySelectorAll("[data-del]").forEach(b => b.onclick = () => { r.after.splice(+b.dataset.del, 1); draw(); });
  };
  const run = () => { msg.textContent = ""; try { const a = compute(E[cur], input.value); r.after.push({...a, eq: label(E[cur])}); input.value = ""; draw(); } catch (e) { msg.textContent = e.message; } };
  body.querySelector("form").onsubmit = e => { e.preventDefault(); run(); };
  if (E.length > 1) body.querySelector(".aeq select").onchange = e => { cur = +e.target.value; names(); };
  if (X) body.querySelector(".apred button").onclick = () => { msg.textContent = ""; const e = E[0], v = {}; for (const i of body.querySelectorAll(".apred input")) { const z = i.value.trim().replace("−", "-"); if (z === "" || !isFinite(+z)) { msg.textContent = `Write a number for ${i.dataset.x}.`; return; } v[i.dataset.x] = +z; }
    const g = Float64Array.from(e.names, n => isConst(n) ? 1 : v[n]), est = e.b.reduce((s, b, k) => s + b * g[k], 0), se = Math.sqrt(quad(g, g, e.V)), c = crit(e.dist === "t" ? e.df : null); r.after.push({kind: "prediction", eq: label(e), text: `Expected ${r.spec.y} at ${Object.entries(v).map(([k, z]) => `${k} = ${z}`).join(", ")}`, est, se, p: pT(est / se, e.dist === "t" ? e.df : null), lo: est - c * se, hi: est + c * se}); draw(); };
  names(); draw();
}
document.addEventListener("oes:result", show);
})(typeof window === "undefined" ? globalThis : window);
