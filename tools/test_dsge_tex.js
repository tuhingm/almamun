#!/usr/bin/env node
/* Test of the typeset equations. Designed and implemented by Dr Tuhin Al Mamun.

     node tools/test_dsge_tex.js [number of random expressions] [folder with .mod files]

   Writes random expressions as TeX, reads the TeX again and compares the values: order of the factors, fractions, signs and brackets
   must not change what an equation says. */
const path = require("path"), D = path.join(__dirname, "../oes/dsge/"); require(D + "modelmath.js"); require(D + "modequations.js");
const M = OESModelMath, Q = OESModEquations; let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, pick = a => a[Math.floor(rnd() * a.length)];
const VAR = "ycnkwiqxrm".split(""), PAR = ["alpha", "beta", "theta", "phi", "h"], val = {}; VAR.forEach(v => [-1, 0, 1].forEach(t => { val[v + t] = .6 + rnd(); })); PAR.forEach(p => { val[p] = .2 + .6 * rnd(); });
const atom = () => { const r = rnd(); if (r < .5) { const v = pick(VAR), t = pick([0, 0, 0, -1, 1]); return v + (t ? `(${t > 0 ? "+" : ""}${t})` : ""); } return r < .85 ? pick(PAR) : pick(["1", "2", "0.5", "3"]); };
const make = d => { if (d < 1) return atom(); const r = rnd(), a = () => make(d - 1 - (rnd() < .4 ? 1 : 0)); return r < .26 ? `(${a()} + ${a()})` : r < .42 ? `(${a()} - ${a()})` : r < .66 ? `${a()}*${a()}` : r < .8 ? `${a()}/(${a()})` : r < .87 ? `(-${a()})` : r < .93 ? `(${a()})^${pick(["2", "(-1)", "alpha", "(1-alpha)", "(1+phi)"])}` : r < .97 ? `log(2+(${a()})^2)` : `exp(-(${a()})^2)`; };
// ---- reads the TeX: a product is what stands next to each other
const name = (n, t, at) => PAR.includes(n) ? `<${n}>` : at === "none" ? `<${n}0>` : `<${n}${t || 0}>_{t}`;
function read(s) {
  let p = 0; const ws = () => { for (;;) { const m = /^( |\\,|\\cdot |\\mathbb\{E\}_t)/.exec(s.slice(p)); if (!m) return; p += m[0].length; } }, eat = q => { if (!s.startsWith(q, p)) throw new Error("expected " + q + " at " + s.slice(p, p + 30)); p += q.length; };
  const group = () => { eat("{"); const v = sum(); ws(); eat("}"); return v; }, sum = () => { ws(); let v = 0, g = 1, first = true; for (;;) { ws(); if (s[p] === "-") { g = -1; p++; } else if (s[p] === "+") { g = 1; p++; } else if (!first) return v; first = false; v += g * product(); g = 1; } };
  const product = () => { let v = factor(); for (;;) { ws(); if (p >= s.length || /^[-+=}]/.test(s[p]) || s.startsWith("\\right", p)) return v; v *= factor(); } };
  const factor = () => { ws(); let v; if (s.startsWith("\\frac", p)) { p += 5; const a = group(); v = a / group(); } else if (s.startsWith("\\left", p)) { p += 6; v = sum(); ws(); eat("\\right"); p++; } else if (s.startsWith("\\log ", p)) { p += 5; return Math.log(factor()); } else if (s.startsWith("\\exp", p)) { p += 4; return Math.exp(factor()); } else if (s[p] === "<") { const e = s.indexOf(">", p); v = val[s.slice(p + 1, e)]; p = e + 1; if (s.startsWith("_{t}", p)) p += 4; } else { const m = /^[\d.]+/.exec(s.slice(p)); if (!m) throw new Error("not read: " + s.slice(p, p + 30)); v = +m[0]; p += m[0].length; } if (s.startsWith("^", p)) { p++; v = v ** group(); } return v; };
  const v = sum(); ws(); if (p < s.length) throw new Error("rest: " + s.slice(p)); return v;
}
let n = 0, bad = 0; const N = +process.argv[2] || 20000, seen = {};
for (let i = 0; i < N; i++) {
  const code = make(1 + Math.floor(rnd() * 4)), tree = Q.read("y = " + code), want = Q.value(tree.r || tree, (v, t) => val[PAR.includes(v) ? v : v + (t || 0)]); if (!isFinite(want) || Math.abs(want) > 1e8) continue; n++; let got, t = "";
  try { t = M.tex(tree, name, {width: 1e9}).join(" "); got = read(t.slice(t.indexOf("=") + 1)); } catch (e) { got = NaN; seen[e.message.slice(0, 40)] = 1; }
  if (!(Math.abs(got - want) <= 1e-8 * Math.max(1, Math.abs(want)))) { if (++bad <= 6) console.log(code, "\n  ", t, "\n  ", got, want); }
}
console.log(`${n} expressions, ${bad} differ`, Object.keys(seen).slice(0, 5)); process.exit(bad ? 1 : 0);
