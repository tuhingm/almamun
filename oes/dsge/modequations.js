// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* Designed and implemented by Dr Tuhin Al Mamun.
   DSGE Lab: the equations of any .mod file as mathematics for the Word, LaTeX and PDF reports, and the tables as an Excel file.
   Needs modelmath.js for the step from TeX to MathML and Word. No page is needed. */
(function (root) {
"use strict";
const M = root.OESModelMath, FN = new Set("exp ln log log2 log10 sqrt cbrt abs sign max min sin cos tan asin acos atan sinh cosh tanh asinh acosh atanh normcdf normpdf erf erfc steady_state expectation".split(" "));

// ---------------------------------------------------------------- an expression of a Dynare file to the tree of modelmath.js
function read(code) {
  const T = code.match(/(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?|[A-Za-z_]\w*|[<>=!]=|[-+*/^(),=<>]|\S/g) || []; let p = 0; const need = x => { if (T[p++] !== x) throw new Error(`Expected ${x}`); };
  const atom = () => {
    const x = T[p++]; if (x === "(") { const a = sum(); need(")"); return {k: "par", a}; } if (/^[\d.]/.test(x || "")) return {k: "num", v: number(x)}; if (!/^[A-Za-z_]/.test(x || "")) throw new Error("Cannot read " + x); const low = x.toLowerCase();
    if (FN.has(low) && T[p] === "(") {
      p++; if (low === "expectation") { const s = T[p] === "-" || T[p] === "+" ? T[p++] : "", n = +T[p++]; need(")"); need("("); const a = sum(); need(")"); return {k: "exp_t", t: s === "-" ? -n : n, a}; }
      const L = [sum()]; while (T[p] === ",") { p++; L.push(sum()); } need(")"); if (low === "sqrt") return {k: "pow", a: {k: "par", a: L[0]}, b: {k: "div", a: {k: "num", v: "1"}, b: {k: "num", v: "2"}}}; if (low === "steady_state") return {k: "ss", a: L[0]}; return {k: "fn", n: low === "ln" ? "log" : low, a: L[0], more: L.slice(1)};
    }
    if (T[p] === "(") { const s = T[p + 1] === "-" || T[p + 1] === "+" ? T[p + 1] : "", n = T[p + 1 + (s ? 1 : 0)]; if (/^\d+$/.test(n || "") && T[p + 2 + (s ? 1 : 0)] === ")") { p += 3 + (s ? 1 : 0); return {k: "sym", n: x, t: s === "-" ? -n : +n}; } throw new Error("Unknown function " + x); }
    return {k: "sym", n: x, t: 0};
  };
  const sign = () => { if (T[p] === "-") { p++; return {k: "neg", a: sign()}; } if (T[p] === "+") { p++; return sign(); } return pow(); };
  const pow = () => { let a = atom(); while (T[p] === "^") { p++; const b = T[p] === "-" || T[p] === "+" ? sign1() : atom(); a = {k: "pow", a: a.k === "pow" ? {k: "par", a} : a, b}; } return a; }, sign1 = () => { const m = T[p++] === "-"; const a = T[p] === "-" || T[p] === "+" ? sign1() : atom(); return m ? {k: "neg", a} : a; };
  const prod = () => { let a = sign(); while (T[p] === "*" || T[p] === "/") { const o = T[p++], b = sign(); a = {k: o === "*" ? "mul" : "div", a, b: b.k === "neg" ? {k: "par", a: b} : b}; } return a; };
  const sum = () => { const L = [[1, prod()]]; while (T[p] === "+" || T[p] === "-") { const s = T[p++] === "+" ? 1 : -1; L.push([s, prod()]); } if (L[0][1].k === "neg" && L.length === 1) return L[0][1]; return L.length === 1 ? L[0][1] : {k: "sum", L}; };
  const l = sum(); if (p >= T.length) return {k: "row", l}; need("="); const r = sum(); if (p < T.length) throw new Error("Cannot read " + T[p]); return {k: "eq", l, r};
}
const number = v => { const m = /^(.*?)[eE]([+-]?\d+)$/.exec(v); return (m ? `${m[1]}\\cdot 10^{${+m[2]}}` : v).replace(/^\./, "0."); };
/* value of a tree, for the test tools/test_dsge_equations.js */
function value(x, at) {
  const f = y => value(y, at); switch (x.k) {
    case "num": return +x.v.replace(/\\cdot 10\^\{(-?\d+)\}/, "e$1"); case "sym": return at(x.n, x.t); case "par": return f(x.a); case "neg": return -f(x.a); case "pow": return Math.pow(f(x.a), f(x.b)); case "mul": return f(x.a) * f(x.b); case "div": return f(x.a) / f(x.b); case "sum": return x.L.reduce((s, [g, y]) => s + g * f(y), 0);
    case "row": return f(x.l); case "eq": return f(x.l) - f(x.r); case "ss": return value(x.a, n => at(n, 0, true)); case "exp_t": return f(x.a); case "fn": return x.n === "log" ? Math.log(f(x.a)) : Math[x.n](f(x.a), ...(x.more || []).map(f)); } throw new Error(x.k);
}

// ---------------------------------------------------------------- names
const GR = {alpha: "alpha", alf: "alpha", beta: "beta", betta: "beta", bet: "beta", gamma: "gamma", gam: "gamma", delta: "delta", del: "delta", epsilon: "varepsilon", eps: "varepsilon", zeta: "zeta", eta: "eta", theta: "theta", thet: "theta", iota: "iota", kappa: "kappa", kap: "kappa", lambda: "lambda", lam: "lambda", mu: "mu", nu: "nu", xi: "xi", rho: "rho", sigma: "sigma", sig: "sigma", tau: "tau", upsilon: "upsilon", phi: "phi", varphi: "varphi", chi: "chi", psi: "psi", omega: "omega", pi: "pi", pie: "pi", Gamma: "Gamma", Lambda: "Lambda", Omega: "Omega", Phi: "Phi", Psi: "Psi", Sigma: "Sigma", Theta: "Theta", Pi: "Pi", PI: "Pi"}, LONG = Object.keys(GR).filter(k => k.length > 2 && !["bet", "del", "pie"].includes(k)).sort((a, b) => b.length - a.length);
/* a name without its own TeX: Greek letters, and what follows them, digits and underscores as an index */
function pretty(n) {
  const top = /^([A-Za-z]+?\d*)_?(bar|hat|tilde)(_.*)?$/.exec(n); if (top && !GR[n]) { const [b, i] = pretty(top[1] + (top[3] || "")); return [`\\${{bar: "overline", hat: "hat", tilde: "tilde"}[top[2]]}{${b}}`, i]; }
  const bits = n.split("_").filter(Boolean); if (!bits.length) return ["\\mathrm{" + n + "}", ""]; let head = bits.shift(); const low = [], one = s => GR[s] ? "\\" + GR[s] : s.length === 1 ? s : `\\mathrm{${s}}`, m = /^([A-Za-z]+?)(\d+)$/.exec(head); if (m) { head = m[1]; low.push(m[2]); }
  if (!GR[head]) { const g = LONG.find(k => head.startsWith(k) && (head.length - k.length <= 2 || GR[head.slice(k.length)])); if (g) { low.unshift(one(head.slice(g.length))); head = g; } } return [one(head), low.concat(bits.map(b => /^\d+$/.test(b) ? b : one(b))).join(",")];
}
function names(q) {
  const V = new Set(q.variables.concat(q.shocks)), D = new Set(),  split = n => { const t = (q.names[n] || {}).tex; if (!t) return pretty(n); const s = t.replace(/^\{(.*)\}$/, "$1"), m = /^([^_]*)_(?:\{([^{}]*)\}|([A-Za-z0-9]))$/.exec(s); return m && m[1] ? [m[1], m[2] || m[3]] : /_/.test(s) ? [`{${s}}`, ""] : [s, ""]; };
  q.definitions.forEach(([n, e]) => { if ((e.match(/[A-Za-z_]\w*/g) || []).some(v => V.has(v) || D.has(v))) D.add(n); });                  // the others are constants
  const sym = (n, t, at) => { const [b, i] = split(n), when = (V.has(n) || D.has(n)) && at !== "none" ? (at || "t") + (t ? (t > 0 ? "+" : "-") + Math.abs(t) : "") : "", low = [i, when].filter(Boolean).join(","); return b + (low ? `_{${low}}` : ""); }; sym.hat = (n, t) => { const [b, i] = split(n), sup = /^(.*?)(\^.*)$/.exec(b); return `\\hat{${sup ? sup[1] : b}}${sup ? sup[2] : ""}_{${[i, "t" + (t ? (t > 0 ? "+" : "-") + Math.abs(t) : "")].filter(Boolean).join(",")}}`; }; return sym;
}

// ---------------------------------------------------------------- the blocks of the report
const short = v => { const a = Math.abs(v); return a !== 0 && (a < 1e-4 || a >= 1e6) ? v.toExponential(3).replace(/e([+-])(\d+)/, (_, s, d) => `\\cdot 10^{${s === "-" ? "-" : ""}${d}}`) : String(+v.toPrecision(5)); };
function lines(code, sym, o) { return M.tex(read(code), sym, o); }
/* q: what equations_json gives; o: {plain: no expectations (perfect foresight), n: number of the last equation} */
function blocks(q, o = {}) {
  const B = [], sym = names(q), known = new Set(q.predetermined), say = text => B.push({k: "p", text}); let n = o.n || 0; const put = (code, note, numbered = true, opt = {}) => { let L; try { L = lines(code, sym, {plain: o.plain, known, ...opt}); } catch (e) { B.push({k: "code", text: code}); return; } B.push({k: "eq", tokens: [], lines: L, omml: L.map(l => M.omml(M.nodes(l))), n: numbered ? ++n : 0, note, code}); }, sub = text => B.push({k: "h", l: 1, text});
  const sorts = [["Variable", q.variables], ["Shock", q.shocks], ["Parameter", q.parameters]], told = sorts.flatMap(([w, L]) => L.filter(v => (q.names[v] || {}).long).map(v => [v, w, q.names[v].long])); if (told.length) B.push({k: "table", title: "Names of the model", columns: ["Name in the file", "Type", "Meaning"], rows: told, foot: [], text: true});
  if (q.definitions.length) { sub("Definitions used in the equations"); q.definitions.forEach(([v, e]) => put(`${v} = ${e}`, "", false)); }
  sub("Equations"); say(`${q.linear ? "The equations are linear; the variables are deviations from the steady state. " : ""}${q.predetermined.length ? `The stock variable${q.predetermined.length > 1 ? "s" : ""} ${q.predetermined.join(", ")} ${q.predetermined.length > 1 ? "are" : "is"} dated at the beginning of the period. ` : ""}${o.plain ? "The future is known." : "Expectations are formed with the information of period t."}`);
  let part = ""; q.equations.forEach(e => { if (e.block && e.block !== part) sub(part = e.block); if (e.name) B.push({k: "p", text: e.name + ":"}); put(e.code, e.name); });      // the comments of the file give the blocks
  if (q.objective) { sub("Objective of the policy maker"); put(q.objective, "", false); }
  if (q.steady.length) { sub("Steady state"); say("The file computes the steady state in this order. Variables without a time index are at their steady state."); q.steady.forEach(([v, e]) => put(`${v} = ${e}`, "", false, {at: "none"})); }
  if (q.terms && !q.linear) { sub("Linearized model"); B.push(...linear(q, {sym, n, plain: o.plain})); }
  return B;
}
/* the first-order terms of every equation at the steady state; o: {sym with sym.hat, n: number of the last equation, plain} */
function linear(q, o) {
  const V = new Set(q.variables), known = new Set(q.predetermined), sym = o.sym; let n = o.n || 0;
  return [{k: "p", text: "Each equation is replaced by its first derivatives at the steady state. A hat marks the deviation of a variable from its steady state."}, ...q.terms.map(L => {
    const T = L.map(([c, v, t], i) => { const a = Math.abs(c), s = V.has(v) ? sym.hat(v, t) : sym(v, t); return (c < 0 ? i ? " - " : "-" : i ? " + " : "") + (Math.abs(a - 1) < 1e-10 ? "" : short(a) + "\\,") + (V.has(v) && t > (known.has(v) ? 1 : 0) && !o.plain ? `\\mathbb{E}_t\\left[${s}\\right]` : s); }), out = []; let cur = "", k = 0;
    T.forEach(z => { const w = z.replace(/\\[a-zA-Z]+|[{}\\_,\s]/g, "").length; if (k && k + w > 58) { out.push(cur); cur = ""; k = 0; } cur += z; k += w; }); out.push(cur + " = 0"); return {k: "eq", tokens: [], lines: out, omml: out.map(l => M.omml(M.nodes(l))), n: ++n}; })];
}
/* the symbols of the designer with a hat on the letter */
const hatted = sym0 => { const sym = (n, t, at) => sym0(n, t, at); sym.hat = (n, t) => sym0(n, t).replace(/^(\\(?!mathrm|tilde|bar)[a-zA-Z]+|\\(?:mathrm|tilde|bar)\{[^{}]*\}|[A-Za-z])/, "\\hat{$1}"); return sym; };
const html = B => B.map(b => b.k === "h" ? `<h4>${esc(b.text)}</h4>` : b.k === "p" ? `<p>${esc(b.text)}</p>` : b.k === "eq" ? `<div class="meq"><div class="mscroll">${M.math(b.lines)}</div>${b.n ? `<span class="mnum">(${b.n})</span>` : ""}</div>` : b.k === "code" ? `<p><code>${esc(b.text)}</code></p>` : b.k === "table" ? `<div class="table-wrap"><table><thead><tr>${b.columns.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${b.rows.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>` : "").join(""), esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// ---------------------------------------------------------------- an Excel file: [[sheet name, [[cell, …], …]], …], numbers stay numbers
function xlsx(sheets, zip) {
  const col = i => (i >= 26 ? col(Math.floor(i / 26) - 1) : "") + String.fromCharCode(65 + i % 26), clean = s => esc(String(s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "")), used = new Set(), head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n', X = "http://schemas.openxmlformats.org/";
  const name = s => { const b = s.replace(/[\\/?*[\]:']/g, " ").replace(/\s+/g, " ").trim().slice(0, 31) || "Sheet"; let n = b, i = 2; while (used.has(n.toLowerCase())) n = b.slice(0, 28) + " " + i++; used.add(n.toLowerCase()); return n; }, S = sheets.map(([n, R]) => [name(n), R]);
  const cell = (v, r, c) => v === null || v === undefined || v === "" ? "" : typeof v === "number" ? isFinite(v) ? `<c r="${col(c)}${r + 1}"${r ? "" : ' s="1"'}><v>${v}</v></c>` : "" : `<c r="${col(c)}${r + 1}"${r ? "" : ' s="1"'} t="inlineStr"><is><t xml:space="preserve">${clean(v)}</t></is></c>`;
  const page = R => { const w = []; R.forEach(r => r.forEach((v, i) => { w[i] = Math.min(48, Math.max(w[i] || 9, String(typeof v === "number" ? +v.toPrecision(8) : v ?? "").length + 2)); })); return `${head}<worksheet xmlns="${X}spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${w.map((v, i) => `<col min="${i + 1}" max="${i + 1}" width="${v}" customWidth="1"/>`).join("")}</cols><sheetData>${R.map((r, i) => `<row r="${i + 1}">${r.map((v, k) => cell(v, i, k)).join("")}</row>`).join("")}</sheetData></worksheet>`; };
  return zip([["[Content_Types].xml", `${head}<Types xmlns="${X}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${S.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join("")}</Types>`],
    ["_rels/.rels", `${head}<Relationships xmlns="${X}package/2006/relationships"><Relationship Id="rId1" Type="${X}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>`], ["xl/workbook.xml", `${head}<workbook xmlns="${X}spreadsheetml/2006/main" xmlns:r="${X}officeDocument/2006/relationships"><sheets>${S.map(([n], i) => `<sheet name="${clean(n)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join("")}</sheets></workbook>`],
    ["xl/_rels/workbook.xml.rels", `${head}<Relationships xmlns="${X}package/2006/relationships">${S.map((_, i) => `<Relationship Id="rId${i + 1}" Type="${X}officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join("")}<Relationship Id="rId${S.length + 1}" Type="${X}officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`],
    ["xl/styles.xml", `${head}<styleSheet xmlns="${X}spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf fontId="0"/><xf fontId="1" applyFont="1"/></cellXfs></styleSheet>`], ...S.map(([, R], i) => [`xl/worksheets/sheet${i + 1}.xml`, page(R)])]);
}
root.OESModEquations = {read, value, names, pretty, blocks, linear, hatted, html, xlsx};
})(typeof window === "undefined" ? globalThis : window);
