// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* Model Canvas: solves a Dynare file to first order at once, in plain JavaScript, while the model is being drawn.
   It reads the files of the Model Maker and edited copies of them: var, varexo, parameters, model (with # variables),
   steady_state_model, initval and shocks with stderr. Dynare stays the reference; tools/test_canvas_solver.py compares.
   Method: automatic derivatives, static variables removed first, cyclic reduction (Bini and Meini) for the stable solution. */
(function (G) {
"use strict";
const FN = {exp: [Math.exp, (x, y) => y], log: [Math.log, x => 1 / x], ln: [Math.log, x => 1 / x], sqrt: [Math.sqrt, (x, y) => .5 / y], sin: [Math.sin, Math.cos], cos: [Math.cos, x => -Math.sin(x)], abs: [Math.abs, x => Math.sign(x)],
  normcdf: [cdf, x => pdf(x)], normpdf: [pdf, (x, y) => -x * y], erf: [x => 2 * cdf(x * Math.SQRT2) - 1, x => 2 / Math.sqrt(Math.PI) * Math.exp(-x * x)]};
function pdf(x) { return Math.exp(-x * x / 2) / Math.sqrt(2 * Math.PI); }
function cdf(x) { // series near zero, continued fraction in the tails: about 1e-15
  if (Math.abs(x) < 3) { let s = x, t = x; for (let i = 1; i < 120; i++) { t *= x * x / (2 * i + 1); s += t; if (Math.abs(t) < 1e-17) break; } return .5 + s * pdf(x); }
  let f = 0; for (let i = 80; i > 0; i--) f = i / (Math.abs(x) + f); const q = pdf(x) / (Math.abs(x) + f); return x > 0 ? 1 - q : q; }
class Stop extends Error {}
function parse(src) { // a small parser, so that no text is ever run as code
  const tk = src.match(/\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|[A-Za-z_]\w*|\S/g) || []; let i = 0;
  const bad = () => { throw new Stop(`Cannot read “${src.trim().slice(0, 70)}”` + (tk[i] ? ` near “${tk[i]}”.` : ".")); }, eat = x => { if (tk[i] !== x) bad(); i++; };
  const sum = () => { let e = term(); while (tk[i] === "+" || tk[i] === "-") e = {o: tk[i++], a: e, b: term()}; return e; };
  const term = () => { let e = un(); while (tk[i] === "*" || tk[i] === "/") e = {o: tk[i++], a: e, b: un()}; return e; };
  const un = () => tk[i] === "-" ? (i++, {o: "~", a: un()}) : tk[i] === "+" ? (i++, un()) : pw();
  const pw = () => { let b = at(); while (tk[i] === "^") { i++; const s = tk[i] === "-" ? (i++, true) : false, p = at(); b = {o: "^", a: b, b: s ? {o: "~", a: p} : p}; } return b; };
  const at = () => { const x = tk[i++]; if (x === undefined) bad(); if (x === "(") { const e = sum(); eat(")"); return e; } if (/^[\d.]/.test(x)) return {n: +x};
    if (/^[A-Za-z_]/.test(x)) { if (tk[i] === "(") { if (/^[-+]$/.test(tk[i + 1]) && /^\d+$/.test(tk[i + 2]) && tk[i + 3] === ")") { const l = +(tk[i + 1] + tk[i + 2]); i += 4; return {v: x, l}; }
        if (x === "max" || x === "min") { i++; const a = sum(); eat(","); const b = sum(); eat(")"); return {o: x, a, b}; }
        if (x === "STEADY_STATE") { i++; const a = sum(); eat(")"); return {o: "ss", a}; }
        if (!FN[x]) { i--; bad(); } i++; const a = sum(); eat(")"); return {f: x, a}; } return {v: x, l: 0}; } i--; return bad(); };
  const e = sum(); if (i < tk.length) bad(); return e;
}
const inside = (t, name) => { const m = new RegExp(`(?:^|;|\\s)${name}\\s*(?:\\([^)]*\\))?\\s*;([\\s\\S]*?)\\bend\\s*;`).exec(t); return m ? m[1] : null; };
const names = (t, w) => [...t.matchAll(new RegExp(`(?:^|;)\\s*${w}\\s+([^;=]*);`, "g"))].flatMap(m => m[1].replace(/\$[^$]*\$|\([^)]*\)/g, " ").split(/[\s,]+/).filter(Boolean));
function read(text) {
  const t0 = text.replace(/\/\*[\s\S]*?\*\//g, " ").replace(/(\/\/|%)[^\n]*/g, " ");
  if (/@#|\b(ramsey_model|planner_objective|estimated_params|predetermined_variables|heterogeneity)\b/.test(t0)) throw new Stop("This file uses Dynare commands that the instant solver does not cover. Run it in Dynare.");
  const model = inside(t0, "model"), ssm = inside(t0, "steady_state_model"), init = inside(t0, "initval"), sh = inside(t0, "shocks") || ""; if (model === null) throw new Stop("The file has no model block.");
  const top = t0.replace(/\b(model|steady_state_model|initval|shocks)\s*(\([^)]*\))?\s*;[\s\S]*?\bend\s*;/g, ";"), m = {vars: names(top, "var"), exo: names(top, "varexo"), pars: names(top, "parameters"), set: [], eqs: [], loc: new Map(), sd: {}};
  const as = s => { const k = s.indexOf("="); return [s.slice(0, k).trim(), parse(s.slice(k + 1))]; };
  top.split(";").forEach(s => { if (/^\s*[A-Za-z_]\w*\s*=/.test(s)) m.set.push(as(s)); });
  model.split(";").map(s => s.replace(/^\s*\[[^\]]*\]/, "").trim()).filter(Boolean).forEach(s => { if (s[0] === "#") { const [n, e] = as(s.slice(1)); m.loc.set(n, e); return; } const k = s.indexOf("="); m.eqs.push({e: k < 0 ? parse(s) : {o: "-", a: parse(s.slice(0, k)), b: parse(s.slice(k + 1))}, text: s}); });
  m.ssm = ssm === null ? null : ssm.split(";").filter(s => s.trim()).map(as); m.init = init === null ? [] : init.split(";").filter(s => s.trim()).map(as);
  for (const q of sh.matchAll(/var\s+(\w+)\s*;\s*stderr\s+([^;]+);/g)) m.sd[q[1]] = parse(q[2]); for (const q of sh.matchAll(/var\s+(\w+)\s*=\s*([^;]+);/g)) m.sd[q[1]] = {f: "sqrt", a: parse(q[2])};
  if (/corr\s|var\s+\w+\s*,/.test(sh)) m.note = "Correlated shocks are read as independent here.";
  if (m.eqs.length !== m.vars.length) throw new Stop(`${m.eqs.length} equations for ${m.vars.length} variables.`);
  return m;
}
function num(e, g) {
  if ("n" in e) return e.n; if (e.v) { const x = g(e.v, e.l); if (x === undefined) throw new Stop(`“${e.v}” is not defined.`); return x; } if (e.f) return FN[e.f][0](num(e.a, g));
  const a = num(e.a, g); if (e.o === "~") return -a; if (e.o === "ss") return a; const b = num(e.b, g); return e.o === "+" ? a + b : e.o === "-" ? a - b : e.o === "*" ? a * b : e.o === "/" ? a / b : e.o === "^" ? Math.pow(a, b) : e.o === "max" ? Math.max(a, b) : Math.min(a, b);
}
/* value and derivatives: d is a Map from variable@lead to the derivative */
const mix = (a, x, b, y) => { const m = new Map(); if (a) for (const [k, v] of a) m.set(k, v * x); if (b) for (const [k, v] of b) m.set(k, (m.get(k) || 0) + v * y); return m; };
function der(e, g, L, s) { // L: # variables, s: shift in time
  if ("n" in e) return [e.n, null];
  if (e.v) { if (L.has(e.v)) return der(L.get(e.v), g, L, s + e.l); const [x, id] = g(e.v); if (x === undefined) throw new Stop(`“${e.v}” is not defined.`); return [x, id ? new Map([[e.v + "@" + (s + e.l), 1]]) : null]; }
  const [a, da] = der(e.a, g, L, s); if (e.o === "ss") return [a, L.move ? da : null]; if (e.o === "~") return [-a, da && mix(da, -1)];
  if (e.f) { const y = FN[e.f][0](a); return [y, da && mix(da, FN[e.f][1](a, y))]; }
  const [b, db] = der(e.b, g, L, s); switch (e.o) {
    case "+": return [a + b, da || db ? mix(da, 1, db, 1) : null]; case "-": return [a - b, da || db ? mix(da, 1, db, -1) : null];
    case "*": return [a * b, da || db ? mix(da, b, db, a) : null]; case "/": return [a / b, da || db ? mix(da, 1 / b, db, -a / (b * b)) : null];
    case "^": { const y = Math.pow(a, b); return [y, da || db ? mix(da, b === 0 ? 0 : b * Math.pow(a, b - 1), db, db ? y * Math.log(a) : 0) : null]; }
    case "max": return a >= b ? [a, da] : [b, db]; default: return a <= b ? [a, da] : [b, db]; }
}
// ---------- dense matrices in one array, row by row
const M = (r, c) => ({r, c, a: new Float64Array(r * c)});
function mul(A, B) { const C = M(A.r, B.c), n = B.c; for (let i = 0; i < A.r; i++) for (let k = 0; k < A.c; k++) { const x = A.a[i * A.c + k]; if (x === 0) continue; const o = i * n, p = k * n; for (let j = 0; j < n; j++) C.a[o + j] += x * B.a[p + j]; } return C; }
const lin = (A, x, B, y) => { const C = M(A.r, A.c); for (let i = 0; i < C.a.length; i++) C.a[i] = x * A.a[i] + y * B.a[i]; return C; }, big = A => { let m = 0; for (const x of A.a) { const y = Math.abs(x); if (!(y <= m)) m = y; } return m; };
const beside = (A, B) => { const C = M(A.r, A.c + B.c); for (let i = 0; i < A.r; i++) { C.a.set(A.a.subarray(i * A.c, (i + 1) * A.c), i * C.c); C.a.set(B.a.subarray(i * B.c, (i + 1) * B.c), i * C.c + A.c); } return C; };
const cols = (A, f, n) => { const C = M(A.r, n); for (let i = 0; i < A.r; i++) for (let j = 0; j < n; j++) C.a[i * n + j] = A.a[i * A.c + f + j]; return C; };
function solve(A0, B0) { const n = A0.r, A = A0.a.slice(), B = {r: n, c: B0.c, a: B0.a.slice()}, m = B.c;
  for (let c = 0; c < n; c++) { let p = c, v = 0; for (let i = c; i < n; i++) { const y = Math.abs(A[i * n + c]); if (y > v) { v = y; p = i; } } if (!(v > 1e-14)) return null;
    if (p !== c) { for (let j = c; j < n; j++) { const t = A[c * n + j]; A[c * n + j] = A[p * n + j]; A[p * n + j] = t; } for (let j = 0; j < m; j++) { const t = B.a[c * m + j]; B.a[c * m + j] = B.a[p * m + j]; B.a[p * m + j] = t; } }
    const d = 1 / A[c * n + c]; for (let i = c + 1; i < n; i++) { const f = A[i * n + c] * d; if (f === 0) continue; for (let j = c + 1; j < n; j++) A[i * n + j] -= f * A[c * n + j]; for (let j = 0; j < m; j++) B.a[i * m + j] -= f * B.a[c * m + j]; } }
  for (let c = n - 1; c >= 0; c--) { const d = 1 / A[c * n + c]; for (let j = 0; j < m; j++) B.a[c * m + j] *= d; for (let i = 0; i < c; i++) { const f = A[i * n + c]; if (f !== 0) for (let j = 0; j < m; j++) B.a[i * m + j] -= f * B.a[c * m + j]; } } return B; }
const radius = A => { if (!A.r) return 0; let g = 0, w = 1; for (let i = 0; i < 26; i++) { const s = big(A); if (!(s > 1e-250)) return 0; g += Math.log(s) * w; A = lin(A, 1 / s, A, 0); if (i < 25) { A = mul(A, A); w /= 2; } } return Math.exp(g); };

/* Newton steps with a line search from the starting values. When they stall, the first residuals are removed little by little (homotopy). */
function steady(m, P, X) {
  const n = m.vars.length, at = new Map(m.vars.map((v, i) => [v, i])), exo = new Set(m.exo), g = x => v => at.has(v) ? [x[at.get(v)], true] : v in P ? [P[v]] : exo.has(v) ? [0] : [undefined];
  const F = x => { const f = M(n, 1), q = g(x), h = v => q(v)[0], full = (e) => num(e, (v, l) => m.loc.has(v) ? full(m.loc.get(v)) : h(v)); m.eqs.forEach((k, i) => { f.a[i] = full(k.e); }); return f; };
  const jac = x => { const J = M(n, n), q = g(x); m.loc.move = true; m.eqs.forEach((k, i) => { const d = der(k.e, q, m.loc, 0)[1]; if (d) for (const [w, z] of d) J.a[i * n + at.get(w.slice(0, w.indexOf("@")))] += z; }); return J; };
  const pos = new Uint8Array(n), seek = (e, on) => { if (!e || "n" in e) return; if (e.v) { if (m.loc.has(e.v)) seek(m.loc.get(e.v), on); else if (on && at.has(e.v)) pos[at.get(e.v)] = 1; return; } if (e.f) return seek(e.a, on || /^(log|ln|sqrt)$/.test(e.f)); if (e.o === "^") { seek(e.a, true); seek(e.b, false); } else if (e.o === "/") { seek(e.a, on); seek(e.b, true); } else { const k = on && e.o !== "+" && e.o !== "-"; seek(e.a, k); seek(e.b, k); } };
  m.eqs.forEach(k => seek(k.e, false));
  const x0 = Float64Array.from(m.vars, v => X[v] === undefined ? 0 : X[v]), P0 = pos.map((p, i) => p && x0[i] > 0 ? 1 : 0), move = (x, d, t) => x.map((v, i) => P0[i] ? v * Math.exp(Math.max(-2, Math.min(2, t * d.a[i] / v))) : v + t * d.a[i]);
  const step = (J, f) => { const r = lin(f, -1, f, 0); let d = solve(J, r); if (d && big(lin(mul(J, d), 1, r, -1)) < 1e-6 * (1 + big(r)) && big(d) < 1e8) return d; const T = M(n, n); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) T.a[j * n + i] = J.a[i * n + j]; const Q = mul(J, T), e = 1e-13 * big(Q) + 1e-300; for (let i = 0; i < n; i++) Q.a[i * n + i] += e; d = solve(Q, r); return d && mul(T, d); };
  const ss = f => { let q = 0; for (const v of f.a) q += v * v; return q; }, good = f => big(f) < 1e-9, one = (x, ok, most, t0) => { let f = F(x), slow = 0; if (!isFinite(ss(f))) return null; for (let k = 0; k < most; k++) { if (ok(f)) break; if (performance.now() - t0 > 6000) return null; const d = step(jac(x), f); if (!d) return null; let t = 1, y, q; for (; t > 1e-10; t /= 2) { y = move(x, d, t); q = F(y); const z = ss(q); if (z < ss(f) * (1 - 1e-4 * t) || ok(q)) break; } if (t <= 1e-10) return null; x = y; f = q; slow = t < .02 ? slow + 1 : 0; if (slow > 25) return null; } if (!ok(f)) return null; const d = step(jac(x), f); if (d) { const y = move(x, d, 1); if (big(F(y)) <= big(f)) x = y; } return x; };
  const t0 = performance.now(); let x = one(x0, good, 300, t0), r0 = F(x0);
  if (!x && isFinite(ss(r0))) { let y = x0, a = 0, h = .1; while (a < 1 && h > 1e-3 && performance.now() - t0 < 9000) { const to = Math.min(1, a + h); let z = y, done = false; for (let k = 0; k < 20; k++) { const r = lin(F(z), 1, r0, to - 1); if (!isFinite(ss(r))) break; if (to === 1 ? good(r) : big(r) < 1e-7) { done = true; break; } const d = step(jac(z), r); if (!d) break; z = move(z, d, 1); } if (done) { y = z; a = to; h *= 1.7; } else h /= 2; } if (a === 1) x = y; }
  for (const s of [.1, 1]) if (!x) x = one(x0.map(v => v === 0 ? s : v), good, 300, t0);
  m.loc.move = false; if (!x) throw new Stop("The steady state was not found for these settings and values."); m.vars.forEach((v, i) => { X[v] = Math.abs(x[i]) < 1e-15 ? 0 : x[i]; });
}
function run(text, T = 40) {
  const m = read(text), n = m.vars.length, P = {}, X = {}, get = v => v in X ? X[v] : P[v]; m.set.forEach(([k, e]) => { P[k] = num(e, get); });
  const isv = new Set(m.vars); if (m.ssm) m.ssm.forEach(([k, e]) => { const x = num(e, get); if (isv.has(k)) X[k] = x; else P[k] = x; }); else m.init.forEach(([k, e]) => { X[k] = num(e, get); });
  if (m.ssm) m.vars.forEach(v => { if (!(v in X)) throw new Stop(`The steady state does not give “${v}”.`); }); else steady(m, P, X);
  const at = new Map(m.vars.map((v, i) => [v, i])), ex = new Map(m.exo.map((v, i) => [v, i])), g = v => at.has(v) ? [X[v], true] : ex.has(v) ? [0, true] : [P[v]];
  const J = {"1": M(n, n), "0": M(n, n), "-1": M(n, n)}, D = M(n, m.exo.length);
  m.eqs.forEach((q, i) => { const [y, d] = der(q.e, g, m.loc, 0); if (!(Math.abs(y) < 1e-6)) throw new Stop(isFinite(y) ? `The steady state does not satisfy: ${q.text.slice(0, 90)}` : `This equation has no value in the steady state: ${q.text.slice(0, 90)}`);
    if (d) for (const [k, z] of d) { const c = k.indexOf("@"), v = k.slice(0, c), l = k.slice(c + 1); if (ex.has(v)) { if (l !== "0") throw new Stop("Shocks with leads or lags need Dynare."); D.a[i * D.c + ex.get(v)] += z; } else { if (!J[l]) throw new Stop("Leads and lags of more than one quarter need Dynare."); J[l].a[i * n + at.get(v)] += z; } } });
  // static variables first: rows are reduced so that the others stand alone
  const used = (A, j) => { for (let i = 0; i < n; i++) if (A.a[i * n + j]) return true; return false; }, st = [], dy = []; for (let j = 0; j < n; j++) (used(J[1], j) || used(J[-1], j) ? dy : st).push(j);
  const W = 3 * n + D.c, R = M(n, W), s = st.length, d = dy.length, ord = [...st, ...dy]; for (let i = 0; i < n; i++) { ord.forEach((c, j) => { R.a[i * W + j] = J[0].a[i * n + c]; R.a[i * W + n + j] = J[1].a[i * n + c]; R.a[i * W + 2 * n + j] = J[-1].a[i * n + c]; }); for (let j = 0; j < D.c; j++) R.a[i * W + 3 * n + j] = D.a[i * D.c + j]; }
  for (let c = 0; c < s; c++) { let p = c, v = 0; for (let i = c; i < n; i++) { const y = Math.abs(R.a[i * W + c]); if (y > v) { v = y; p = i; } } if (!(v > 1e-13)) throw new Stop("Two equations say the same, so the model cannot be solved.");
    if (p !== c) for (let j = 0; j < W; j++) { const t = R.a[c * W + j]; R.a[c * W + j] = R.a[p * W + j]; R.a[p * W + j] = t; } const q = 1 / R.a[c * W + c]; for (let i = c + 1; i < n; i++) { const f = R.a[i * W + c] * q; if (f) for (let j = c; j < W; j++) R.a[i * W + j] -= f * R.a[c * W + j]; } }
  const cut = (r0, r, c0, c) => { const C = M(r, c); for (let i = 0; i < r; i++) for (let j = 0; j < c; j++) C.a[i * c + j] = R.a[(r0 + i) * W + c0 + j]; return C; };
  const B = cut(s, d, s, d), A = cut(s, d, n + s, d), C = cut(s, d, 2 * n + s, d), E = cut(s, d, 3 * n, D.c);
  const none = () => { throw new Stop("No unique stable solution: the Blanchard-Kahn conditions do not hold for these settings and values."); }, many = () => { throw new Stop("Many stable solutions: the Blanchard-Kahn conditions do not hold. Often the central bank reacts too little to inflation."); };
  // the middle matrix can be singular; a map of the unit disk onto itself, X = (Y - s)(1 - sY)^-1, then gives an equivalent equation where it is not
  const reduce = s => { const C0 = lin(lin(A, s * s, B, -s), 1, C, 1), B0 = lin(lin(A, -2 * s, B, 1 + s * s), 1, C, -2 * s), A9 = lin(lin(A, 1, B, -s), 1, C, s * s); let H = B0, A0 = C0, A1 = B0, A2 = A9, best = Infinity;
    for (let it = 0; it < 60; it++) { const Q = solve(A1, beside(A0, A2)); if (!Q) return null; const Q0 = cols(Q, 0, d), Q2 = cols(Q, d, d), up = mul(A2, Q0); H = lin(H, 1, up, -1); A1 = lin(lin(A1, 1, up, -1), 1, mul(A0, Q2), -1); A0 = lin(mul(A0, Q0), -1, Q0, 0); A2 = lin(mul(A2, Q2), -1, Q2, 0); const z = big(up) / (1 + big(H)); if (!isFinite(z) || z > 1e30) return null; if (z < 1e-15 || z < 1e-11 && z >= best) break; best = Math.min(best, z); if (it === 59) return null; }
    const Y = solve(H, lin(C0, -1, C0, 0)); if (!Y || !isFinite(big(Y))) return null; if (!s) return Y; const I = M(d, d); for (let i = 0; i < d; i++) I.a[i * d + i] = 1; const T = (Z, r, c) => { const o = M(c, r); for (let i = 0; i < r; i++) for (let j = 0; j < c; j++) o.a[j * r + i] = Z.a[i * c + j]; return o; }; const Z = solve(T(lin(I, 1, Y, -s), d, d), T(lin(Y, 1, I, -s), d, d)); return Z && T(Z, d, d); };
  const fits = X => X && isFinite(big(X)) && big(lin(mul(lin(mul(A, X), 1, B, 1), X), 1, C, 1)) < 1e-7 * (1 + big(B) + big(C)); const alone = X => { const F = solve(lin(mul(A, X), 1, B, 1), A); return !!F && radius(F) < 1 - 1e-7; }; let X1 = null;
  // Newton steps on the matrix equation remove rounding errors: each correction is a sum F^k G X^k, added up by doubling
  const polish = X => { for (let r = 0; r < 8 && X && isFinite(big(X)); r++) { const V = lin(mul(A, X), 1, B, 1), Q = solve(V, beside(lin(mul(V, X), 1, C, 1), A)); if (!Q) return null; let Z = lin(cols(Q, 0, d), -1, C, 0), F = lin(cols(Q, d, d), -1, C, 0), P1 = X; for (let k = 0; k < 40; k++) { const U = mul(mul(F, Z), P1); Z = lin(Z, 1, U, 1); if (!isFinite(big(Z))) return null; if (big(U) < 1e-17 * (1 + big(Z))) break; F = mul(F, F); P1 = mul(P1, P1); } X = lin(X, 1, Z, 1); if (big(Z) < 1e-13 * (1 + big(X))) break; } return X; };
  for (const q of [0, .3, -.45, .6, -.2, .8]) { X1 = polish(reduce(q)); if (fits(X1) && radius(X1) <= 1 + 1e-6 && alone(X1)) break; X1 = null; }
  // last resort: go through time one quarter after another until the rule stops changing
  for (let q = 0, t0 = performance.now(); q < 3 && !X1; q++) { let X = M(d, d); for (let i = 0; i < d; i++) X.a[i * d + i] = [.5, .9, .2][q] + .01 * (i % 7); for (let k = 0; k < 4000 && X && performance.now() - t0 < 5000; k++) { const Y = solve(lin(mul(A, X), 1, B, 1), lin(C, -1, C, 0)); if (!Y || !isFinite(big(Y))) { X = null; break; } const z = big(lin(Y, 1, X, -1)); X = Y; if (z < 1e-11 * (1 + big(X))) break; } X = X && polish(X); if (X && fits(X) && radius(X) <= 1 + 1e-6 && (alone(X) || q === 2)) X1 = X; }
  if (!X1) none();
  const AX = lin(mul(A, X1), 1, B, 1), res = big(lin(mul(AX, X1), 1, C, 1)), r1 = radius(X1), F2 = solve(AX, A); if (!(res < 1e-6 * (1 + big(B) + big(C)))) none(); if (r1 > 1 + 1e-6) none(); if (!F2 || radius(F2) > 1 - 1e-7) many();
  const Hd = solve(AX, lin(E, -1, E, 0)), sd = m.exo.map(v => m.sd[v] ? num(m.sd[v], get) : 0), irf = {};
  const S1 = cut(0, s, s, d), Sp = cut(0, s, n + s, d), Sm = cut(0, s, 2 * n + s, d), Se = cut(0, s, 3 * n, D.c), K = lin(S1, 1, mul(Sp, X1), 1);
  m.exo.forEach((v, k) => { if (!sd[k]) return; const o = Object.fromEntries(m.vars.map(q => [q, new Array(T)])); let z = M(d, 1), last = M(d, 1); for (let t = 0; t < T; t++) { if (!t) for (let i = 0; i < d; i++) z.a[i] = Hd.a[i * Hd.c + k] * sd[k]; else { last = z; z = mul(X1, z); }
      const a = mul(K, z), b = mul(Sm, last); for (let i = s - 1; i >= 0; i--) { let y = a.a[i] + b.a[i] + (t ? 0 : Se.a[i * D.c + k] * sd[k]); for (let j = i + 1; j < s; j++) y += R.a[i * W + j] * (o[m.vars[st[j]]][t]); o[m.vars[st[i]]][t] = -y / R.a[i * W + i]; }
      // back substitution stores the values themselves
      dy.forEach((c, i) => { o[m.vars[c]][t] = z.a[i]; }); } irf[v] = o; });
  return {ok: true, steady: X, params: P, irf, vars: m.vars, shocks: m.exo.filter((v, k) => sd[k]), unit: r1 > 1 - 1e-6, note: m.note || ""};
}
G.OESCanvasSolver = {run(t, T) { try { return run(t, T); } catch (e) { return {ok: false, error: e instanceof Stop ? e.message : "This file could not be solved: " + e.message}; } }};
})(typeof self === "undefined" ? globalThis : self);
