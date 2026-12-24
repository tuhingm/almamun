/* Designed and implemented by Dr Tuhin Al Mamun.
   OES commands: a small script language for the page. Data commands work on the loaded table; every OES model is a command with its own
   id (ols, fe, ardl, ...). The first part needs no page, so tools/test_commands.js can run it. */
(function (root) {
"use strict";
const ALIAS = {reg: "ols", regress: "ols", xtreg: "fe", areg: "fe", ivregress: "iv", ivreg2: "iv", "2sls": "iv", logit: "logit_probit", probit: "logit_probit", ologit: "ordered", oprobit: "ordered", mlogit: "multinomial", poisson: "count", nbreg: "count",
  qreg: "quantile", xtabond: "diff_gmm", abond: "diff_gmm", xtabond2: "sys_gmm", bbond: "sys_gmm", xtgls: "fgls", xtpcse: "pcse", xtunitroot: "punitroot", dfuller: "unitroot", vecrank: "cointegration", rdrobust: "rdd", csdid: "staggered", synth: "scm", arch: "garch", stcox: "stat_cox", anova: "stat_anova1", gets: "varsel", stepwise: "varsel", stl: "seasonal"};
const DATA_CMDS = {use: "use example ols", tsset: "tsset date", xtset: "xtset firm year", gen: "gen lx = log(x)", replace: "replace x = . if x < 0", keep: "keep if year >= 2000", drop: "drop x1 x2", rename: "rename old new", sum: "sum y x", corr: "corr y x1 x2", tab: "tab region", list: "list y x in 1/10",
  plot: "plot y x", test: "test x1 = x2", store: "store m1", esttab: "esttab m1 m2", display: "display 2 * 3", foreach: "foreach v in x1 x2 {", help: "help ols"};
const SAME = {generate: "gen", egen: "gen", g: "gen", summarize: "sum", su: "sum", correlate: "corr", pwcorr: "corr", tabulate: "tab", describe: "sum", l: "list", di: "display", graph: "plot", scatter: "plot", line: "plot", lincom: "test", estimates: "store", eststo: "store", forvalues: "foreach", sort: "tsset", clear: "use"};
const TIME = ["time", "year", "date"], UNIT = ["unit", "id", "firm", "entity", "panel"];
const fail = m => { throw new Error(m); }, num = v => v === null || v === "" || v === undefined ? null : isFinite(+v) ? +v : null;
const near = (w, list) => { const d = (a, b) => { const r = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { let p = r[0]; r[0] = i; for (let j = 1; j <= b.length; j++) { const t = r[j]; r[j] = Math.min(r[j] + 1, r[j - 1] + 1, p + (a[i - 1] !== b[j - 1])); p = t; } } return r[b.length]; }; const x = list.map(n => [d(w.toLowerCase(), n.toLowerCase()), n]).sort((a, b) => a[0] - b[0])[0]; return x && x[0] <= Math.max(1, Math.floor(w.length / 3)) ? ` Did you mean "${x[1]}"?` : ""; };

// ---------------------------------------------------------------- the data table
class Table {
  constructor(names, cols, name) { this.names = names; this.cols = cols; this.name = name || "data"; this.n = names.length ? cols[names[0]].length : 0; this.unit = this.time = null; }
  static from(cols, body, name) { const c = {}; cols.forEach((k, j) => c[k] = body.map(r => { const v = (r[j] === undefined ? "" : String(r[j])).trim(); return v === "" || /^(na|nan|null|\.)$/i.test(v) ? null : v; }));
    const t = new Table(cols.slice(), c, name); cols.forEach(k => { if (c[k].every(v => v === null || isFinite(+v))) c[k] = c[k].map(v => v === null ? null : +v); }); return t; }
  copy() { const t = new Table(this.names.slice(), {...this.cols}, this.name); t.unit = this.unit; t.time = this.time; return t; }
  has(k) { return Object.prototype.hasOwnProperty.call(this.cols, k); }
  get(k) { return this.has(k) ? this.cols[k] : fail(`There is no variable "${k}".${near(k, this.names)}`); }
  numeric(k) { return this.get(k).every(v => v === null || typeof v === "number"); }
  set(k, v) { if (!this.has(k)) this.names.push(k); this.cols[k] = v; }
  rows(f) { const ix = []; for (let i = 0; i < this.n; i++) if (f(i)) ix.push(i); return this.pick(ix); }
  pick(ix) { const t = this.copy(); t.names.forEach(k => t.cols[k] = ix.map(i => this.cols[k][i])); t.n = ix.length; return t; }
  csv() { const q = v => { const s = v === null || v === undefined || (typeof v === "number" && !isFinite(v)) ? "" : String(v); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; }; return [this.names.map(q).join(",")].concat(Array.from({length: this.n}, (_, i) => this.names.map(k => q(this.cols[k][i])).join(","))).join("\n") + "\n"; }
}
// a number for each date, so that lags look for the right period; null when the dates have no regular step
function clock(v) {
  const r = [[/^\d+(\.\d+)?$/, s => +s], [/^(\d{4})[\s:-]*[Qq]([1-4])$/, (s, m) => +m[1] * 4 + +m[2] - 1], [/^(\d{4})[-/.mM:](\d{1,2})$/, (s, m) => +m[1] * 12 + +m[2] - 1]].find(([p]) => v.every(x => x !== null && p.test(String(x))));
  return r ? v.map(x => r[1](String(x), r[0].exec(String(x)))) : null;
}
const before = (a, b) => a === b ? 0 : a === null ? 1 : b === null ? -1 : typeof a === "number" && typeof b === "number" ? a - b : String(a) < String(b) ? -1 : 1;
function setTime(t, unit, time) {
  const u = unit && t.get(unit), z = t.get(time), ix = [...Array(t.n).keys()].sort((a, b) => (u ? before(u[a], u[b]) : 0) || before(z[a], z[b]) || a - b), s = t.pick(ix); s.unit = unit || null; s.time = time;
  for (let i = 1; i < s.n; i++) if (s.cols[time][i] !== null && s.cols[time][i] === s.cols[time][i - 1] && (!unit || s.cols[unit][i] === s.cols[unit][i - 1])) fail(unit ? `${time} repeats within ${unit}: ${s.cols[unit][i]}, ${s.cols[time][i]}.` : `${time} has repeated values (${s.cols[time][i]}). For a panel, write: xtset unit ${time}`);
  return s;
}
function shift(t, v, k) {           // the value k periods earlier (later when k is negative)
  if (!t.time) fail("Lags and differences need the time order first. Write: tsset time   or   xtset unit time");
  const z = t.cols[t.time], u = t.unit && t.cols[t.unit], c = clock(z), out = new Array(t.n).fill(null);
  if (!c) { for (let i = 0; i < t.n; i++) { const j = i - k; if (j >= 0 && j < t.n && (!u || u[j] === u[i])) out[i] = v[j]; } return out; }
  let step = Infinity; for (let i = 1; i < t.n; i++) if ((!u || u[i] === u[i - 1]) && c[i] > c[i - 1]) step = Math.min(step, c[i] - c[i - 1]);
  for (let i = 0; i < t.n; i++) { let j = i; const want = c[i] - k * step, dir = k > 0 ? -1 : 1; while (j >= 0 && j < t.n && (!u || u[j] === u[i]) && (dir < 0 ? c[j] > want + 1e-9 : c[j] < want - 1e-9)) j += dir; if (j >= 0 && j < t.n && (!u || u[j] === u[i]) && Math.abs(c[j] - want) < 1e-9) out[i] = v[j]; }
  return out;
}

// ---------------------------------------------------------------- expressions
const F1 = {log: x => x > 0 ? Math.log(x) : null, ln: x => x > 0 ? Math.log(x) : null, log10: x => x > 0 ? Math.log10(x) : null, exp: Math.exp, sqrt: x => x >= 0 ? Math.sqrt(x) : null, abs: Math.abs, round: Math.round, floor: Math.floor, ceil: Math.ceil, sign: Math.sign, sin: Math.sin, cos: Math.cos, int: Math.trunc};
const mean = a => a.reduce((s, v) => s + v, 0) / a.length, sdev = a => { const m = mean(a); return Math.sqrt(a.reduce((s, v) => s + (v - m) ** 2, 0) / (a.length - 1)); }, quant = (a, p) => { const s = a.slice().sort((x, y) => x - y), h = (s.length - 1) * p, i = Math.floor(h); return s[i] + (h - i) * ((s[i + 1] ?? s[i]) - s[i]); };
const FA = {mean, sd: sdev, total: a => a.reduce((s, v) => s + v, 0), min: a => a.reduce((s, v) => Math.min(s, v), Infinity), max: a => a.reduce((s, v) => Math.max(s, v), -Infinity), median: a => quant(a, 0.5), count: a => a.length};
function lex(s) {
  const out = [], P = [[/^\s+/, null], [/^(\d+\.?\d*|\.\d+)(e[+-]?\d+)?(?![\p{L}_])/iu, m => ({n: +m[0]})], [/^"([^"]*)"|^'([^']*)'/, m => ({s: m[1] ?? m[2]})], [/^([LDFSldfs])(\d*)\.(?=[\p{L}_(])/u, m => ({lag: m[1].toUpperCase(), k: m[2] === "" ? 1 : +m[2]})], [/^[\p{L}_][\p{L}\p{N}_]*/u, m => ({v: m[0]})], [/^\[([^\]]+)\]/, m => ({v: m[1].trim(), name: true})], [/^(==|!=|~=|>=|<=|&&|\|\||[-+*/^()<>&|!,.])/, m => m[0]]];
  while (s) { let hit = null; for (const [p, f] of P) { const m = p.exec(s); if (m) { hit = m; if (f) out.push(f(m)); break; } } if (!hit) fail(s[0] === "=" ? 'Use "==" to compare two values.' : `The sign "${s[0]}" cannot be read here.`); s = s.slice(hit[0].length); } return out;
}
function evaluate(t, text, by) {    // one value for every row
  const T = lex(text); let p = 0; const n = t.n, fill = v => new Array(n).fill(v), peek = () => T[p], eat = x => T[p] === x ? p++ : fail(x === ")" ? "A closing bracket is missing." : `"${x}" is missing.`);
  const two = (a, b, f) => a.map((v, i) => { const w = b[i]; if (v === null || w === null) return null; if (typeof v === "string" || typeof w === "string") fail("Text cannot be used in arithmetic."); const r = f(v, w); return isFinite(r) ? r : null; });
  const cmp = (a, b, op) => a.map((v, i) => { const w = b[i]; if (v === null || w === null) return op === "==" ? +(v === w) : op === "!=" ? +(v !== w) : null; const x = typeof v === typeof w ? [v, w] : [String(v), String(w)]; return +({"==": x[0] === x[1], "!=": x[0] !== x[1], ">": x[0] > x[1], "<": x[0] < x[1], ">=": x[0] >= x[1], "<=": x[0] <= x[1]}[op]); });
  const truth = a => a.map(v => v === null ? 0 : +(v !== 0 && v !== ""));
  const atom = () => {
    const x = T[p++]; if (x === undefined) fail("The expression ends too early.");
    if (x === "(") { const a = or(); eat(")"); return a; } if (x === "-") return power().map(v => v === null ? null : -v); if (x === "+") return power(); if (x === "!") return truth(atom()).map(v => 1 - v); if (x === ".") return fill(null);
    if (typeof x !== "object") fail(`"${x}" is not expected here.`); if ("n" in x) return fill(x.n); if ("s" in x) return fill(x.s);
    if (x.lag) { let a = atom(); if (x.lag === "L") return shift(t, a, x.k); if (x.lag === "F") return shift(t, a, -x.k); if (x.lag === "S") return two(a, shift(t, a, x.k), (u, v) => u - v); for (let i = 0; i < x.k; i++) a = two(a, shift(t, a, 1), (u, v) => u - v); return a; }
    if (peek() === "(" && !x.name) {
      p++; const f = x.v.toLowerCase(), a = [or()]; while (peek() === ",") { p++; a.push(or()); } eat(")");
      if (F1[f] && a.length === 1) return a[0].map(v => { if (v === null) return null; if (typeof v === "string") fail(`${f}() needs numbers.`); const r = F1[f](v); return r !== null && isFinite(r) ? r : null; });
      if ((f === "min" || f === "max") && a.length > 1) return a[0].map((_, i) => { const w = a.map(z => z[i]).filter(v => v !== null); return w.length ? Math[f](...w) : null; });
      if (f === "missing") return a[0].map(v => +(v === null)); if (f === "cond" && a.length === 3) return truth(a[0]).map((v, i) => v ? a[1][i] : a[2][i]);
      if (FA[f] && a.length === 1) { const g = by ? by.map(k => t.get(k)) : [], key = i => g.map(c => c[i]).join("\u0001"), m = new Map(); a[0].forEach((v, i) => { if (typeof v === "string" && f !== "count") fail(`${f}() needs numbers.`); if (v !== null) { const k = key(i); m.has(k) ? m.get(k).push(v) : m.set(k, [v]); } }); m.forEach((v, k) => { const r = FA[f](v); m.set(k, isFinite(r) ? r : null); }); return fill(0).map((_, i) => m.get(key(i)) ?? (f === "count" ? 0 : null)); }
      fail(`There is no function "${x.v}".${near(f, [...Object.keys(F1), ...Object.keys(FA), "cond", "missing"])}`);
    }
    if (x.v === "_n") return fill(0).map((_, i) => i + 1); if (x.v === "_N") return fill(n); return t.get(x.v);
  };
  const power = () => { const a = atom(); if (peek() !== "^") return a; p++; return two(a, power(), Math.pow); };
  const unary = () => { if (peek() === "-") { p++; return unary().map(v => v === null ? null : typeof v === "string" ? fail("Text cannot be used in arithmetic.") : -v); } return power(); };
  const prod = () => { let a = unary(); while (peek() === "*" || peek() === "/") { const o = T[p++]; a = two(a, unary(), o === "*" ? (u, v) => u * v : (u, v) => u / v); } return a; };
  const add = () => { let a = prod(); while (peek() === "+" || peek() === "-") { const o = T[p++]; a = two(a, prod(), o === "+" ? (u, v) => u + v : (u, v) => u - v); } return a; };
  const rel = () => { let a = add(); while (["==", "!=", "~=", ">", "<", ">=", "<="].includes(peek())) { const o = T[p++]; a = cmp(a, add(), o === "~=" ? "!=" : o); } return a; };
  const and = () => { let a = rel(); while (peek() === "&" || peek() === "&&") { p++; const b = truth(rel()); a = truth(a).map((v, i) => v & b[i]); } return a; };
  const or = () => { let a = and(); while (peek() === "|" || peek() === "||") { p++; const b = truth(and()); a = truth(a).map((v, i) => v | b[i]); } return a; };
  const r = or(); if (p < T.length) fail(`The expression could not be read after "${T.slice(0, p).map(q => typeof q === "object" ? q.v ?? q.n ?? q.s ?? "" : q).join(" ").slice(-30)}".`); return r;
}

// ---------------------------------------------------------------- lines
function scan(s, f) { let d = 0, q = ""; for (let i = 0; i < s.length; i++) { const c = s[i]; if (q) { if (c === q) q = ""; continue; } if (c === '"') { q = c; continue; } if (c === "(" || c === "[") d++; else if (c === ")" || c === "]") d--; if (f(c, i, d) === true) return i; } return -1; }
function split(s, sep) { const out = []; let a = 0; scan(s, (c, i, d) => { if (d === 0 && (sep === " " ? /\s/.test(c) : c === sep)) { out.push(s.slice(a, i)); a = i + 1; } }); out.push(s.slice(a)); return out.map(x => x.trim()).filter(Boolean); }
function command(line) {            // name, body, condition and options of one line
  const m = /^([\p{L}_][\p{L}\p{N}_]*|2sls)\b\s*/u.exec(line); if (!m) fail("A line starts with the name of a command."); let rest = line.slice(m[0].length), cond = null, opts = {};
  const c = m[1] === "test" || m[1] === "lincom" ? -1 : scan(rest, (x, i, d) => d === 0 && x === ","); let tail = ""; if (c >= 0) { tail = rest.slice(c + 1); rest = rest.slice(0, c); }
  const i = scan(rest, (x, k, d) => d === 0 && /^if[\s(]/.test(rest.slice(k)) && (k === 0 || /\s/.test(rest[k - 1]))); if (i >= 0) { cond = rest.slice(i + 2).trim(); rest = rest.slice(0, i); if (!cond) fail('A condition is missing after "if".'); }
  let r = null; const inn = /\sin\s+(\d+)(?:\s*\/\s*(\d+))?\s*$/.exec(" " + rest); if (inn && m[1] !== "foreach") { r = [+inn[1], +(inn[2] || inn[1])]; rest = (" " + rest).slice(0, inn.index).trim(); }
  tail = outside(tail, x => x.replace(/\s*=\s*/g, "=").replace(/([\p{L}\p{N}_])\s+\(/gu, "$1(")); for (const o of split(split(tail, ",").join(" "), " ")) { const z = /^([\p{L}_][\p{L}\p{N}_]*)(?:\((.*)\)|=(.*))?$/su.exec(o); if (!z) fail(`The option "${o}" could not be read. Write name(value).`); opts[z[1]] = z[2] !== undefined ? z[2].trim() : z[3] !== undefined ? z[3] : true; }
  return {name: m[1], body: rest.trim(), cond, range: r, opts};
}
const outside = (s, f) => s.split(/("[^"]*")/).map((x, i) => i % 2 ? x : f(x)).join("");
const unquote = s => { const m = /^"([\s\S]*)"$/.exec(s); return m ? m[1].replace(/\\n/g, "\n") : s; };
function program(text) {            // lines with their numbers; loops become lists of lines
  const raw = text.replace(/\r/g, "").split("\n"), L = []; for (let i = 0; i < raw.length; i++) { const at = i + 1; let s = raw[i]; while (/\/\/\/\s*$/.test(s) && i + 1 < raw.length) s = s.replace(/\/\/\/\s*$/, " ") + raw[++i]; s = s.replace(/(^|\s)\/\/.*$/, "").trim(); if (s && !/^[*#]/.test(s)) L.push({at, text: s}); }
  let p = 0; const block = inside => { const out = []; while (p < L.length) { const l = L[p++]; if (l.text === "}") { if (inside) return out; throw Object.assign(new Error('This "}" closes nothing.'), {line: l.at}); }
    const m = /^(foreach|forvalues)\s+([\p{L}_]\w*)\s*(?:in|=|of\s+\w+)\s*(.*?)\s*\{$/u.exec(l.text); if (m) { const r = /^(-?\d+)\s*(?:\((-?\d+)\)|\/)\s*(-?\d+)$/.exec(m[3]), v = []; if (r) { const st = +(r[2] || 1); if (!st) throw Object.assign(new Error("The step cannot be zero."), {line: l.at}); for (let k = +r[1]; st > 0 ? k <= +r[3] : k >= +r[3]; k += st) v.push(String(k)); } else v.push(...split(m[3], " ")); out.push({at: l.at, name: m[2], values: v, body: block(true)}); }
    else if (/^(foreach|forvalues)\b/.test(l.text)) throw Object.assign(new Error("Write a loop as: foreach v in x1 x2 x3 {   then the lines, then }"), {line: l.at}); else out.push(l); }
    if (inside) throw Object.assign(new Error('A loop is not closed with "}".'), {line: L.length ? L[L.length - 1].at : 1}); return out; };
  const out = [], walk = (b, env) => b.forEach(l => { if (l.body) l.values.forEach(v => walk(l.body, {...env, [l.name]: v})); else { let s = l.text; Object.entries(env).forEach(([k, v]) => s = s.split("`" + k + "'").join(v).split("{" + k + "}").join(v)); out.push({at: l.at, text: s}); } });
  walk(block(false), {}); if (out.length > 2000) fail("The loops make more than 2,000 lines."); return out;
}

// ---------------------------------------------------------------- variables in a model line
function terms(t, words) {          // names, making the columns that lags, dummies, products and functions need
  const out = [], put = (n, v) => { if (!t.has(n)) t.set(n, v); if (!out.includes(n)) out.push(n); };
  for (let w of words) {
    let m; w = w.replace(/^"(.*)"$/, "$1");
    if (w === "_all") { out.push("_all"); continue; }
    if (t.has(w)) { if (!out.includes(w)) out.push(w); continue; }
    if (/^[\p{L}\p{N}_]*[*?][\p{L}\p{N}_*?]*$/u.test(w)) { const re = new RegExp("^" + w.replace(/\*/g, ".*").replace(/\?/g, ".") + "$"), hit = t.names.filter(n => re.test(n)); if (!hit.length) fail(`No variable matches "${w}".`); hit.forEach(n => out.includes(n) || out.push(n)); continue; }
    if ((m = /^([LF])\((-?\d+)\/(\d+)\)\.([\p{L}\p{N}_]+)$/iu.exec(w))) { const L = m[1].toUpperCase() === "L"; for (let k = +m[2]; k <= +m[3]; k++) k === 0 ? put(m[4], t.get(m[4])) : put(`${m[4]}_${L ? "l" : "f"}${k}`, shift(t, t.get(m[4]), L ? k : -k)); continue; }
    if ((m = /^([LDFS])(\d*)\.([\p{L}\p{N}_]+)$/iu.exec(w))) { const o = m[1].toUpperCase(), k = m[2] || "1", n = m[3]; put(o === "L" ? `${n}_l${k}` : o === "F" ? `${n}_f${k}` : o === "S" ? `s${k}_${n}` : k === "1" ? `d_${n}` : `d${k}_${n}`, evaluate(t, w)); continue; }
    if ((m = /^i\.([\p{L}\p{N}_]+)$/iu.exec(w))) { const v = t.get(m[1]), lv = [...new Set(v.filter(x => x !== null))].sort(before); if (lv.length < 2) fail(`${m[1]} has fewer than two groups.`); if (lv.length > 200) fail(`${m[1]} has ${lv.length} groups. Use a fixed effects model instead of dummies.`); lv.slice(1).forEach(g => put(`${m[1]}_${String(g).replace(/[^\p{L}\p{N}]+/gu, "_")}`, v.map(x => x === null ? null : +(x === g)))); continue; }
    if (/#/.test(w)) { const full = /##/.test(w), pr = w.split(/##?/).map(x => x.replace(/^[ci]\./, "")); if (pr.some(x => !x)) fail(`"${w}" could not be read.`); const nm = terms(t, pr); if (full) nm.forEach(n => out.includes(n) || out.push(n)); put(nm.join("_x_"), t.cols[nm[0]].map((_, i) => nm.reduce((s, n) => { const v = t.cols[n][i]; if (typeof v === "string") fail(`${n} is text and cannot be multiplied.`); return s === null || v === null ? null : s * v; }, 1))); continue; }
    if ((m = /^(log|ln|sqrt|exp|abs)\((.+)\)$/i.exec(w))) { put(`${m[1].toLowerCase()}_${m[2].replace(/[^\p{L}\p{N}]+/gu, "_").replace(/^_|_$/g, "")}`, evaluate(t, w)); continue; }
    t.get(w);
  }
  return out;
}
const isCol = f => f.type === "col" || f.type === "cols";
function modelSpec(model, c, t) {   // the settings the model form would send
  const F = model.fields, by = k => F.find(f => f.key === k), spec = {}; F.forEach(f => { if (isCol(f)) return; const d = f.default ?? (f.type === "select" ? f.options[0][0] : ""); if (d !== "" && d !== null && d !== undefined) spec[f.key] = d; });
  const auto = f => f.type === "col" && (t.time && TIME.includes(f.key) || t.unit && UNIT.includes(f.key)); F.filter(auto).forEach(f => spec[f.key] = TIME.includes(f.key) ? t.time : t.unit);
  let body = c.body; const iv = /\(([^()=]+)=([^()=]+)\)/.exec(body);
  if (iv) { const en = ["endog", "treat", "endogenous", "d"].map(by).find(f => f && isCol(f)) || fail(`${model.id} has no instruments. Use iv or iv_gmm.`), zf = ["instruments", "instrument", "inst", "z"].map(by).find(f => f && isCol(f)) || fail(`${model.id} has no instruments. Use iv or iv_gmm.`), a = terms(t, split(iv[1], " ")), z = terms(t, split(iv[2], " ")); if (en.type === "col" && a.length > 1) fail(`${model.id} takes one endogenous variable. Use iv_gmm for more.`); spec[en.key] = en.type === "col" ? a[0] : a; spec[zf.key] = zf.type === "col" ? z[0] : z; body = body.replace(iv[0], " "); }
  for (let [k, v] of Object.entries(c.opts)) {
    if (k === "robust" || k === "r") { const f = by("cov") || by("se") || fail(`${model.id} has no option for robust standard errors.`), o = (f.options || []).find(x => /^HC1$|^robust$|^HC/i.test(x[0])) || fail(`${model.id} has no robust standard errors.`); spec[f.key] = o[0]; continue; }
    if (k === "vce") { k = by("cov") ? "cov" : by("se") ? "se" : k; if (v === "robust") { const o = (by(k).options || []).find(x => /^HC1$|^robust$/i.test(x[0])); if (o) v = o[0]; } }
    const f = by(k) || F.find(q => q.key.toLowerCase() === k.toLowerCase()) || fail(`${model.id} has no option "${k}".${near(k, F.map(q => q.key))} Write: help ${model.id}`);
    if (v === true) { const y = (f.options || []).find(o => /^(yes|true|1)$/i.test(o[0])) || fail(`Give the option a value: ${f.key}(...)`); v = y[0]; }
    if (f.type === "cols") { const w = terms(t, split(split(v, ",").join(" "), " ")); spec[f.key] = w; }
    else if (f.type === "col") { const w = terms(t, [v]); if (w.length !== 1) fail(`${f.key} takes one variable.`); spec[f.key] = w[0]; }
    else if (f.type === "select") { v = unquote(v); const o = f.options.find(x => String(x[0]) === v) || f.options.find(x => String(x[0]).toLowerCase() === v.toLowerCase() || String(x[1]).toLowerCase() === v.toLowerCase()) || fail(`"${v}" is not a choice of ${f.key}. Choices: ${f.options.map(x => x[0]).join(", ")}.`); spec[f.key] = o[0]; }
    else { v = unquote(v); spec[f.key] = f.type === "num" && v !== "" && isFinite(+v) ? +v : v; }
  }
  const words = terms(t, split(body, " ")), open = F.filter(f => isCol(f) && spec[f.key] === undefined && !(TIME.includes(f.key) && !f.required)), main = open.filter(f => f.required), list = main.find(f => f.type === "cols") || open.find(f => f.type === "cols");
  for (const f of open) { if (!words.length) break; if (f.type === "col" && f.required) spec[f.key] = words.shift(); else if (f === list) { const later = main.slice(main.indexOf(f) + 1).filter(g => g.type === "col"); if (main.includes(f) && later.length && words.length) fail(`${model.id} also needs ${later.map(g => `${g.key}(...)`).join(", ")}. Write it as an option after a comma${later.some(g => TIME.includes(g.key) || UNIT.includes(g.key)) ? ", or write tsset or xtset first" : ""}.`); spec[f.key] = words.splice(0); } }
  if (words.length) { const o = open.filter(f => f.type === "col" && !f.required && spec[f.key] === undefined); fail(`Too many variables: ${words.join(", ")}.${o.length ? ` ${model.id} has the options ${o.map(f => f.key + "(...)").join(", ")}.` : ""}`); }
  F.filter(f => f.type === "cols" && Array.isArray(spec[f.key]) && spec[f.key].includes("_all")).forEach(f => { const used = new Set(F.filter(g => g !== f && isCol(g)).flatMap(g => spec[g.key] || [])); spec[f.key] = t.names.filter(n => !used.has(n) && t.numeric(n)); });
  const miss = F.filter(f => f.required && (spec[f.key] === undefined || spec[f.key] === "" || (Array.isArray(spec[f.key]) && !spec[f.key].length))); if (miss.length) fail(`${model.id} still needs: ${miss.map(f => `${f.label.replace(/ \(.*/, "")} (${f.key})`).join("; ")}.${miss.some(f => TIME.includes(f.key) || UNIT.includes(f.key)) ? " Write tsset or xtset first, or give it as an option." : ""}`);
  return spec;
}

/* The command that gives the same settings as a run of the model form. */
const word = n => /^[\p{L}_][\p{L}\p{N}_]*$/u.test(n), lagName = n => n;
function usage(model) {
  const F = model.fields.filter(isCol), req = F.filter(f => f.required && !TIME.includes(f.key) && !UNIT.includes(f.key)), pos = []; let list = false; for (const f of req) { if (list) break; pos.push(f.type === "cols" ? `${f.key}1 ${f.key}2 ...` : f.key); if (f.type === "cols") list = true; }
  return `${model.id} ${pos.join(" ")}`.trim();
}
function toCommand(model, spec, ops, src) {
  const L = [], F = model.fields, q = v => typeof v === "number" ? String(v) : /^[\p{L}\p{N}_.+-]+$/u.test(v) ? v : `"${String(v).replace(/\n/g, "\\n")}"`, un = F.find(f => f.type === "col" && UNIT.includes(f.key) && spec[f.key]), ti = F.find(f => f.type === "col" && TIME.includes(f.key) && spec[f.key]); if (src) L.push(src);
  let set = ""; const order = (u, z) => { const s = u ? `xtset ${u} ${z}` : `tsset ${z}`; if (z && s !== set) { L.push(s); set = s; } };
  for (const o of ops || []) { if (o.op === "sample") { const v = x => x !== "" && isFinite(+x) ? x : `"${x}"`, a = [o.start !== undefined && o.start !== "" && `${o.time} >= ${v(o.start)}`, o.end !== undefined && o.end !== "" && `${o.time} <= ${v(o.end)}`].filter(Boolean); if (a.length) L.push(`keep if ${a.join(" & ")}`); continue; }
    if (o.op !== "demean" && o.op !== "log") order(o.unit, o.time); for (const v of o.vars) { if (o.op === "lag") (o.lags || [1]).forEach(k => L.push(`gen ${v}_l${k} = L${k}.${v}`)); else if (o.op === "diff") L.push(`gen d_${v} = D.${v}`); else if (o.op === "log") L.push(`gen ln_${v} = log(${v})`); else if (o.op === "growth") L.push(`gen g_${v} = 100 * D.log(${v})`); else if (o.op === "demean") L.push(`gen dm_${v} = ${v} - mean(${v}), by(${o.time})`); } }
  const taken = new Set(); if (ti && un && word(spec[un.key]) && word(spec[ti.key])) { order(spec[un.key], spec[ti.key]); taken.add(ti.key).add(un.key); } const setT = !!set, pos = [], opt = []; let list = false;
  for (const f of F) { const v = spec[f.key]; if (v === undefined || v === "" || (Array.isArray(v) && !v.length) || (taken.has(f.key) && setT)) continue; if (isCol(f)) { const w = [].concat(v).map(n => n === "__all__" ? "_all" : n); if (w.some(n => /["\n]/.test(n))) return null; w.forEach((n, i) => { if (!word(n)) w[i] = `"${n}"`; }); const laterCol = F.slice(F.indexOf(f) + 1).some(g => g.type === "col" && g.required && spec[g.key] && !taken.has(g.key)); if (f.required && !list && !(f.type === "cols" && laterCol) && !opt.some(o => o.req)) { pos.push(...w); if (f.type === "cols") list = true; } else opt.push({s: `${f.key}(${w.join(" ")})`, req: f.required && f.type === "col" && !TIME.includes(f.key)}); }
    else { const d = f.default ?? (f.type === "select" ? f.options[0][0] : ""); if (String(v) !== String(d)) opt.push({s: `${f.key}(${q(v)})`}); } }
  L.push(`${model.id} ${pos.join(" ")}`.trim() + (opt.length ? ", " + opt.map(o => o.s).join(" ") : "")); return L.join("\n");
}

// ---------------------------------------------------------------- running a script
const COEF = /^(coef\.?|estimate|coefficient|b)$/i, SE = /^(std\. ?err\.?|std\. error|se)$/i;
function coefs(out) {               // names, estimates, standard errors and p-values of the main table
  const f4 = i => i; void f4; for (const t of out.tables.filter(t => !/^Step [1245]/.test(t.title))) { const c = t.columns, b = c.findIndex(x => COEF.test(x)), s = c.findIndex(x => SE.test(x)), p = c.findIndex(x => /^(P>\|[tz]\||p-value|p)$/i.test(x)); if (b > 0 && s > 0 && t.rows.some(r => typeof r[b] === "number" && typeof r[s] === "number")) return t.rows.filter(r => typeof r[b] === "number").map(r => ({name: String(r[0]), b: r[b], se: typeof r[s] === "number" ? r[s] : null, p: p > 0 && typeof r[p] === "number" ? r[p] : typeof r[s] === "number" && r[s] > 0 && root.OESAfter ? root.OESAfter.pT(r[b] / r[s], null) : null, title: t.title})); }
  return null;
}
function mainTables(out) { const a = out.tables.filter(t => /^Step 3/.test(t.title)), b = a.length ? a : out.tables.filter(t => !/^Step /.test(t.title)); return (b.length ? b : out.tables).filter(t => t.rows.length <= 80).slice(0, 1); }
const stars = p => p === null ? "" : p < 0.01 ? "***" : p < 0.05 ? "**" : p < 0.1 ? "*" : "", short = v => v === null || v === undefined ? "" : typeof v !== "number" ? String(v) : Math.abs(v) >= 1e5 || (Math.abs(v) < 1e-4 && v !== 0) ? v.toExponential(2) : String(+v.toFixed(Math.abs(v) >= 100 ? 2 : 4));

class Session {
  /* env: models, estimate(model, csv, spec) -> {result, seconds}, load(file) -> text, parse(text) -> {cols, body}, data() -> {name, text} or null */
  constructor(env) { this.env = env; this.t = null; this.last = null; this.saved = []; }
  table() { if (!this.t) { const d = this.env.data(); if (!d) fail("No data yet. Load a file in step 2, or write: use example ols"); const p = this.env.parse(d.text); this.t = Table.from(p.cols, p.body, d.name); } return this.t; }
  model(id) { return this.env.models.find(m => m.id === id) || this.env.models.find(m => m.id === ALIAS[id]); }
  filter(c, t) { let r = t; if (c.cond) { const w = evaluate(t, c.cond); r = r.rows(i => w[i] !== null && w[i] !== 0 && w[i] !== ""); } if (c.range) r = r.rows(i => i + 1 >= c.range[0] && i + 1 <= c.range[1]); if (!r.n) fail("No rows are left."); return r; }
  async run(text, emit) { let k = 0; for (const l of program(text)) { emit({type: "cmd", text: l.text, at: l.at}); try { for (const o of [].concat(await this.line(l.text) || [])) emit(o); } catch (e) { e.line = e.line || l.at; throw e; } k++; } return k; }
  async line(text) {
    const c = command(text), id = c.name, n = SAME[id] && !this.model(id) ? SAME[id] : id;
    if (DATA_CMDS[n] && !(this.model(n) && n !== "use")) return this[n === "foreach" ? "help" : n](c, id);
    const m = this.model(id) || fail(`There is no command "${id}".${near(id, [...Object.keys(DATA_CMDS), ...Object.keys(ALIAS), ...this.env.models.map(x => x.id)])} Write "help" for a list.`); return this.estimate(m, c, id, text);
  }
  async use(c) {
    const w = split(c.body, " "); if (!w.length) { this.t = null; this.table(); return {type: "text", text: `${this.t.name}: ${this.t.n} rows, ${this.t.names.length} variables.`}; }
    const id = w[0] === "example" ? w[1] : w[0], m = this.model(id), f = m ? m.example.file : (this.env.models.find(x => x.example.file && x.example.file.split("/").pop().replace(/\.csv$/, "") === String(id).replace(/\.csv$/, "")) || {example: {}}).example.file;
    if (!f) { const d = this.env.data(); if (d && d.name.replace(/\.\w+$/, "") === unquote(c.body).replace(/\.\w+$/, "")) { this.t = null; this.table(); return {type: "text", text: `${this.t.name}: ${this.t.n} rows, ${this.t.names.length} variables.`}; } fail(`There is no example "${id}". Write "use example" and the name of a model, or load your own file in step 2 and write "use".`); }
    const p = this.env.parse(await this.env.load(f)); this.t = Table.from(p.cols, p.body, f.split("/").pop()); return {type: "text", text: `${this.t.name}: ${this.t.n} rows, ${this.t.names.length} variables (${this.t.names.slice(0, 12).join(", ")}${this.t.names.length > 12 ? ", ..." : ""}).`};
  }
  tsset(c, id) { const w = split(c.body, " "); if (id === "sort") { if (!w.length) fail("Write the variable to sort by."); const t = this.table(), v = w.map(k => t.get(k)), z = [t.unit, t.time]; this.t = t.pick([...Array(t.n).keys()].sort((a, b) => v.reduce((r, x) => r || before(x[a], x[b]), 0) || a - b)); [this.t.unit, this.t.time] = z; return []; }
    if (w.length === 2) return this.xtset(c); if (w.length !== 1) fail("Write: tsset time"); this.t = setTime(this.table(), null, w[0]); return {type: "text", text: `Time series: ${w[0]} from ${this.t.cols[w[0]][0]} to ${this.t.cols[w[0]][this.t.n - 1]}, ${this.t.n} rows.`}; }
  xtset(c) { const w = split(c.body, " "); if (w.length !== 2) fail("Write: xtset unit time"); this.t = setTime(this.table(), w[0], w[1]); const k = new Map(); this.t.cols[w[0]].forEach(u => k.set(u, (k.get(u) || 0) + 1)); const s = [...k.values()], lo = Math.min(...s), hi = Math.max(...s); return {type: "text", text: `Panel: ${k.size} units (${w[0]}), ${lo === hi ? lo : `${lo} to ${hi}`} periods each (${w[1]}), ${this.t.n} rows.`}; }
  gen(c, id) { const m = /^([\p{L}_][\p{L}\p{N}_]*)\s*=(?!=)\s*([\s\S]+)$/u.exec(c.body) || fail("Write: gen new = expression"), t = this.table().copy(); if (id !== "replace" && t.has(m[1])) fail(`${m[1]} exists already. Write "replace" to change it.`); if (id === "replace" && !t.has(m[1])) fail(`There is no variable "${m[1]}" to replace.`);
    const by = c.opts.by ? split(String(c.opts.by), " ") : null, v = evaluate(t, m[2], by), w = c.cond ? evaluate(t, c.cond) : null, old = id === "replace" ? t.cols[m[1]] : null, x = v.map((q, i) => !w || w[i] ? q : old ? old[i] : null); t.set(m[1], x); this.t = t; const miss = x.filter(q => q === null).length; return {type: "text", text: `${m[1]}: ${t.n - miss} values${miss ? `, ${miss} missing` : ""}.`}; }
  replace(c) { return this.gen(c, "replace"); }
  keep(c, id) { const t = this.table(), drop = id === "drop"; if (c.body && (c.cond || c.range)) fail(`Write either ${id} and variables, or ${id} if and a condition.`); if (c.cond || c.range) { const w = c.cond ? evaluate(t, c.cond) : null, yes = i => (!w || (w[i] !== null && w[i] !== 0)) && (!c.range || (i + 1 >= c.range[0] && i + 1 <= c.range[1])), r = t.rows(i => yes(i) !== drop); if (!r.n) fail("No rows would be left."); this.t = r; return {type: "text", text: `${r.n} rows kept, ${t.n - r.n} dropped.`}; }
    if (/^missing\b/.test(c.body) && drop && !t.has("missing")) { const v = split(c.body.slice(7), " "), k = v.length ? terms(t, v) : t.names, r = t.rows(i => k.every(q => t.cols[q][i] !== null)); if (!r.n) fail("No rows would be left."); this.t = r; return {type: "text", text: `${r.n} rows kept, ${t.n - r.n} with missing values dropped.`}; }
    const v = terms(t, split(c.body, " ")); if (!v.length) fail(`Write: ${id} x1 x2   or   ${id} if x > 0`); const r = t.copy(); r.names = r.names.filter(k => v.includes(k) !== drop); if (!r.names.length) fail("No variables would be left."); if (t.time && !r.names.includes(t.time)) r.time = null; if (t.unit && !r.names.includes(t.unit)) r.unit = null; Object.keys(r.cols).forEach(k => { if (!r.names.includes(k)) delete r.cols[k]; }); this.t = r; return {type: "text", text: `${r.names.length} variables kept.`}; }
  drop(c) { return this.keep(c, "drop"); }
  rename(c) { const w = split(c.body, " ").filter(x => x !== "="); if (w.length !== 2) fail("Write: rename old new"); const t = this.table().copy(); t.get(w[0]); if (t.has(w[1])) fail(`${w[1]} exists already.`); if (!word(w[1])) fail(`"${w[1]}" cannot be a name.`); t.names[t.names.indexOf(w[0])] = w[1]; t.cols[w[1]] = t.cols[w[0]]; delete t.cols[w[0]]; if (t.time === w[0]) t.time = w[1]; if (t.unit === w[0]) t.unit = w[1]; this.t = t; return []; }
  sum(c) { const t0 = this.table().copy(), v = c.body ? terms(t0, split(c.body, " ")) : t0.names, t = this.filter(c, t0); return {type: "table", table: {title: "Summary statistics", columns: ["Variable", "Obs.", "Mean", "Std. dev.", "Min", "Median", "Max", "Missing"], rows: v.map(k => { const x = t.get(k), a = x.filter(q => q !== null); return !a.length || typeof a[0] === "string" || !t.numeric(k) ? [k, a.length, "text", null, null, null, `${new Set(a).size} different`, t.n - a.length] : [k, a.length, mean(a), a.length > 1 ? sdev(a) : null, FA.min(a), quant(a, 0.5), FA.max(a), t.n - a.length]; })}}; }
  corr(c) { const t0 = this.table().copy(), v = terms(t0, split(c.body, " ")); if (v.length < 2) fail("Write at least two variables."); const t = this.filter(c, t0); v.forEach(k => t.numeric(k) || fail(`${k} is text.`)); const ok = [...Array(t.n).keys()].filter(i => v.every(k => t.cols[k][i] !== null)); if (ok.length < 3) fail("Fewer than three complete rows."); const X = v.map(k => { const a = ok.map(i => t.cols[k][i]), m = mean(a), s = sdev(a); return a.map(q => (q - m) / s); }); return {type: "table", table: {title: "Correlations", columns: ["", ...v], rows: v.map((k, i) => [k, ...v.map((_, j) => j > i ? null : X[i].reduce((s, q, r) => s + q * X[j][r], 0) / (ok.length - 1))]), note: `${ok.length} complete rows.`}}; }
  tab(c) { const t = this.filter(c, this.table()), v = split(c.body, " "); if (!v.length || v.length > 2) fail("Write one or two variables."); const a = t.get(v[0]), L = [...new Set(a.filter(x => x !== null))].sort(before), n = a.filter(x => x !== null).length; if (L.length > 200) fail(`${v[0]} has ${L.length} different values.`);
    if (v.length === 1) return {type: "table", table: {title: `Frequencies of ${v[0]}`, columns: [v[0], "Count", "Percent"], rows: L.map(k => { const q = a.filter(x => x === k).length; return [String(k), q, +(100 * q / n).toFixed(2)]; }).concat([["Total", n, 100]])}};
    const b = t.get(v[1]), K = [...new Set(b.filter(x => x !== null))].sort(before); if (K.length > 30) fail(`${v[1]} has ${K.length} different values.`); return {type: "table", table: {title: `${v[0]} by ${v[1]}`, columns: [v[0], ...K.map(String), "Total"], rows: L.map(k => { const r = K.map(j => a.filter((x, i) => x === k && b[i] === j).length); return [String(k), ...r, r.reduce((s, x) => s + x, 0)]; })}}; }
  list(c) { const t0 = this.table().copy(), v = c.body ? terms(t0, split(c.body, " ")) : t0.names.slice(0, 12), t = this.filter(c, t0), m = Math.min(t.n, c.range || c.cond ? 200 : 20); return {type: "table", table: {title: "Data", columns: ["Row", ...v], rows: Array.from({length: m}, (_, i) => [i + 1, ...v.map(k => t.cols[k][i])]), note: m < t.n ? `The first ${m} of ${t.n} rows.` : undefined}}; }
  plot(c, id) { const t0 = this.table().copy(), v = terms(t0, split(c.body, " ")); if (!v.length) fail("Write: plot y   or   plot y x"); const t = this.filter(c, t0); v.forEach(k => t.numeric(k) || fail(`${k} is text.`));
    if (id === "scatter" || (v.length === 2 && !t.time && id !== "line")) { if (v.length !== 2) fail("Write: scatter y x"); const ix = [...Array(t.n).keys()].filter(i => v.every(k => t.cols[k][i] !== null)).slice(0, 5000); return {type: "chart", chart: {title: `${v[0]} and ${v[1]}`, x: ix.map(i => t.cols[v[1]][i]), series: [{name: v[0], y: ix.map(i => t.cols[v[0]][i])}], xlabel: v[1], ylabel: v[0], kind: "scatter"}}; }
    if (t.unit) fail(`This is a panel. Choose one unit, for example: plot ${v.join(" ")} if ${t.unit} == ${typeof t.cols[t.unit][0] === "number" ? t.cols[t.unit][0] : `"${t.cols[t.unit][0]}"`}   after: tsset ${t.time}`); return {type: "chart", chart: {title: v.join(", "), x: t.time ? t.cols[t.time].map(String) : t.cols[v[0]].map((_, i) => String(i + 1)), series: v.map(k => ({name: k, y: t.cols[k]})), xlabel: "", ylabel: "", kind: "line"}}; }
  display(c) { const v = evaluate(new Table(["_"], {_: [0]}), c.body.replace(/^"(.*)"$/, '"$1"')); return {type: "text", text: short(v[0]) || "."}; }
  help(c) { const id = c.body.trim(); if (!id) return {type: "table", table: {title: "Commands", columns: ["Command", "Example"], rows: Object.entries(DATA_CMDS).map(([k, e]) => [k, e]).concat([["any model", "ols y x1 x2 if year > 2000, cov(HC3)"]]), note: `All ${this.env.models.length} models are commands. Write "help" and the name of a model for its options.`}};
    const m = this.model(id); if (!m) { if (DATA_CMDS[SAME[id] || id]) return {type: "text", text: `Example: ${DATA_CMDS[SAME[id] || id]}`}; const w = id.toLowerCase(), hit = this.env.models.filter(x => x.name.toLowerCase().includes(w)); if (hit.length) return {type: "table", table: {title: `Models with "${id}"`, columns: ["Command", "Model"], rows: hit.map(x => [x.id, x.name])}}; fail(`There is no command or model "${id}".`); }
    return {type: "table", table: {title: `${m.id}: ${m.name}`, columns: ["Option", "Meaning", "Values", "Default"], rows: m.fields.map(f => [f.key, f.label, f.type === "col" ? "variable" : f.type === "cols" ? "variables" : f.type === "select" ? f.options.map(o => o[0]).join(", ") : f.type === "num" ? "number" : "text", f.required ? "needed" : f.default ?? (f.type === "select" ? f.options[0][0] : "")]), note: `Write: ${usage(m)}, option(value)`}}; }
  async estimate(m, c, id, text) {
    let t = m.nodata ? new Table([], {}) : this.table().copy(); if (id === "probit" || id === "logit" || id === "poisson" || id === "nbreg") { const f = m.fields.find(q => q.type === "select" && q.options.some(o => String(o[0]).toLowerCase().includes(id === "nbreg" ? "neg" : id))); if (f && c.opts[f.key] === undefined) c.opts[f.key] = String(f.options.find(o => String(o[0]).toLowerCase().includes(id === "nbreg" ? "neg" : id))[0]); }
    const spec = m.nodata ? modelSpec(m, c, new Table([], {})) : modelSpec(m, c, t); if (!m.nodata) t = this.filter(c, t); const csv = m.nodata ? "" : t.csv(), r = await this.env.estimate(m, csv, {...spec, ops: []}); if (r.result.error) fail(r.result.error);
    this.last = {model: m, spec: {...spec, ops: []}, data: t.name, csv, out: r.result, seconds: r.seconds, command: text}; return {type: "run", run: this.last}; }
  test(c, id) { if (!this.last) fail("Estimate a model first."); const E = this.last.out.equations; if (!E || !E.length) fail(`Tests of restrictions are not available for ${this.last.model.id}.`); if (!c.body) fail("Write a restriction, for example: test x1 = x2"); let err; for (const e of E) { try { const a = root.OESAfter.compute(e, id === "lincom" || /[=,]/.test(c.body) ? c.body : split(c.body, " ").map(v => v + " = 0").join(", ")); return {type: "table", table: a.kind === "test" ? {title: `Test: ${a.text}`, columns: ["Null hypothesis", "Statistic", "Distribution", "p-value"], rows: [[a.text, a.stat, a.dist, a.p]]} : {title: `Estimate: ${a.text}`, columns: ["Expression", "Estimate", "Std. err.", "p-value", "Lower 95%", "Upper 95%"], rows: [[a.text, a.est, a.se, a.p, a.lo, a.hi]]}, value: a}; } catch (x) { err = err || x; } } throw err; }
  store(c) { if (!this.last) fail("Estimate a model first."); const w = split(c.body, " "), n = w[0] === "store" ? w[1] : w[0] || `m${this.saved.length + 1}`; if (!coefs(this.last.out)) fail(`${this.last.model.id} has no table of coefficients to store.`); this.saved = this.saved.filter(s => s.name !== n).concat([{name: n, run: this.last}]); return {type: "text", text: `Stored as ${n}.`}; }
  esttab(c) { const w = split(c.body, " "), S = w.length ? w.map(n => this.saved.find(s => s.name === n) || fail(`Nothing is stored as "${n}".`)) : this.saved; if (!S.length) fail("Nothing is stored yet. Write \"store m1\" after a model."); const C = S.map(s => coefs(s.run.out)), names = [...new Set(C.flatMap(x => x.map(r => r.name)))], K = names.filter(n => !/^(const|_cons|constant|intercept)$/i.test(n)).concat(names.filter(n => /^(const|_cons|constant|intercept)$/i.test(n))), rows = [];
    K.forEach(n => { const r = C.map(x => x.find(q => q.name === n)); rows.push([n, ...r.map(q => q ? short(q.b) + stars(q.p) : "")], ["", ...r.map(q => q && q.se !== null ? `(${short(q.se)})` : "")]); }); const st = k => S.map(s => { const x = s.run.out.summary.find(q => k.test(q.label)); return x ? short(x.value) : ""; }); rows.push(["Observations", ...S.map(s => String(s.run.out.nobs))]); const r2 = st(/^R-?squared$|^R2$|^Within R/i); if (r2.some(Boolean)) rows.push(["R-squared", ...r2]);
    return {type: "table", table: {title: "Models side by side", columns: ["", ...S.map(s => s.name)], rows: [["Command", ...S.map(s => s.run.model.id)], ["Dependent variable", ...S.map(s => String(s.run.spec.y ?? s.run.spec.outcome ?? ""))], ...rows], note: "Standard errors are in parentheses. *** p < 0.01, ** p < 0.05, * p < 0.1."}}; }
}
root.OESCommands = {Table, Session, evaluate, command, program, terms, modelSpec, toCommand, usage, coefs, mainTables, setTime, shift};
if (typeof document === "undefined") return;

// ---------------------------------------------------------------- the command window
const $ = id => document.getElementById(id), O = root.OES, esc = O.esc, box = $("s-cmd"); if (!box) return;
const KEY = "oes-commands", read = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } }, keep = v => { try { localStorage.setItem(KEY, v); } catch (e) { /* storage blocked */ } };
const SAMPLES = [["Regression, step by step", `// Everything after two slashes is a comment.
use example iv
sum lwage educ exper
gen exper2 = exper^2
ols lwage educ exper exper2, cov(HC3)
test exper = 0, exper2 = 0
store ols
ols lwage educ exper exper2 black south, cov(HC3)
store more
esttab`], ["Panel data with lags", `use example fe
xtset nr year
fe lwage union married expersq
store fe
fe lwage L.lwage union married expersq
store lag
esttab fe lag`], ["Time series and seasonal adjustment", `use example x11
tsset month
gen growth = 100 * D.log(passengers)
plot passengers
x11 passengers
prophet passengers, ahead(12)`], ["Many models in a loop", `use example ols
foreach v in ip_growth d_fedfunds d_credit_spread {
  ols sp500_return {v}
  store {v}
}
esttab`]];
box.innerHTML = `<span class="stepno">Commands</span><h2>Write commands</h2>
<p class="sub">Run several models from one script, make variables, and repeat work with loops. Every OES model is a command. Your data from step 2 are used, or load an example with <code>use example ols</code>.</p>
<div class="cmdbar"><label class="cmdex">Start from an example <select id="cmd-ex"><option value="">Choose</option>${SAMPLES.map((x, i) => `<option value="${i}">${esc(x[0])}</option>`).join("")}</select></label><button class="btn2" type="button" id="cmd-open">Open</button><button class="btn2" type="button" id="cmd-save">Save</button><input type="file" id="cmd-file" accept=".txt,.do,.oes" hidden></div>
<textarea id="cmd-text" class="cmdtext" rows="11" spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="Commands, one on each line" placeholder="use example ols&#10;ols sp500_return ip_growth d_fedfunds"></textarea>
<div class="row cmdrun"><button class="btn" type="button" id="cmd-run">Run all</button><button class="btn2" type="button" id="cmd-sel">Run selected lines</button><button class="btn2" type="button" id="cmd-stop" hidden>Stop</button><span class="hint" id="cmd-msg" role="status"></span></div>
<div id="cmd-out" class="cmdout" hidden></div>
<details class="rx" id="cmd-help"><summary>Command list</summary><div class="table-wrap"><table><thead><tr><th>To do this</th><th>Write</th></tr></thead><tbody>${[["Load an example", "use example ols"], ["Go back to your file from step 2", "use"], ["Set the time order", "tsset date"], ["Set the panel", "xtset firm year"], ["Make a variable", "gen lx = log(x)"], ["Lag, difference, lead", "gen a = L.x      gen b = D.x      gen c = F.x"], ["Mean by group", "gen m = mean(x), by(region)"], ["Change values", "replace x = . if x < 0"], ["Keep or drop rows", "keep if year >= 2000 & region == \"north\""], ["Drop rows with missing values", "drop missing x y"], ["Summary, correlations, counts", "sum x y      corr x y      tab region"], ["Look at the data", "list x y in 1/10"], ["Chart", "plot x      scatter y x"], ["Estimate a model", "ols y x1 x2 if year > 2000, cov(HC3)"], ["Lags, dummies, products in a model", "ols y L(1/4).x i.region x1#x2"], ["Instruments", "iv y x1 (educ = nearc4)"], ["Test coefficients", "test x1 = x2      test x1 x2"], ["Compare models", "store m1      esttab m1 m2"], ["Repeat lines", "foreach v in x1 x2 {   ...  {v}  ...   }"], ["Options of a model", "help fe"], ["Find a model", "help cointegration"]].map(([a, b]) => `<tr><td>${esc(a)}</td><td><code>${esc(b)}</code></td></tr>`).join("")}</tbody></table></div>
<p class="hint">Common Stata names such as reg, xtreg, logit, poisson, summarize and estimates store also work. Ctrl+Enter runs the selected lines, or the line with the cursor.</p></details>`;
const text = $("cmd-text"), outBox = $("cmd-out"), msg = $("cmd-msg"); text.value = read() || SAMPLES[0][1]; text.oninput = () => keep(text.value);
const env = {get models() { return O.models; }, parse: t => O.parse(t), data: () => O.data, estimate: (m, csv, spec) => O.estimate(m, csv, spec), load: async f => { const r = await fetch("../" + f); if (!r.ok) throw new Error(`The example could not be downloaded (${r.status}).`); return r.text(); }};
let session = null, busy = false, stop = false; const runs = [];
const wide = t => O.table({...t, columns: t.columns.map(c => c === "p-value" ? "P-value" : c), rows: t.rows.map(r => r.map((v, j) => /^(p-value|P>\|[tz]\|)$/i.test(t.columns[j]) && typeof v === "number" && v < 0.0001 ? "< 0.0001" : v))});
function show(o) {
  const d = document.createElement("div"); d.className = "co-" + o.type;
  if (o.type === "cmd") d.innerHTML = `<code>${esc(o.text)}</code>`; else if (o.type === "text") d.textContent = o.text; else if (o.type === "table") d.innerHTML = wide(o.table); else if (o.type === "chart") d.innerHTML = `<div class="charts">${O.chart(o.chart)}</div>`; else if (o.type === "error") d.innerHTML = `<b>Line ${o.line}</b> ${esc(o.text)}`;
  else { const r = o.run, k = runs.push(r) - 1; d.innerHTML = `<h3>${esc(r.out.title)}</h3><p class="co-sum">${r.out.summary.slice(0, 6).map(s => `<span>${esc(s.label)} <b>${esc(O.num(s.value))}</b></span>`).join("")}</p>${mainTables(r.out).map(t => wide({...t, title: t.title.replace(/^Step 3, [^:]*: /, "")}).replace(/<h3>/, "<h4>").replace(/<\/h3>/, "</h4>")).join("")}<button type="button" class="btn2" data-full="${k}">Show all tables, graphs and the report</button>`; }
  outBox.append(d); return d;
}
outBox.onclick = e => { const b = e.target.closest("[data-full]"); if (!b) return; const r = runs[+b.dataset.full]; O.open({model: r.model.id, spec: r.spec, ops: [], data: r.model.nodata ? null : {name: r.data, text: r.csv}}); O.show(r); };
async function go(code, fresh, offset) {
  if (busy) return; if (!code.trim()) { msg.textContent = "Write a command first."; return; } busy = true; stop = false; if (fresh || !session) { session = new Session(env); } if (fresh) { outBox.innerHTML = ""; runs.length = 0; } outBox.hidden = false; $("cmd-run").disabled = $("cmd-sel").disabled = true; $("cmd-stop").hidden = false; const t0 = Date.now(); let first = null;
  try { const n = await session.run(code, o => { if (stop && o.type === "cmd") throw new Error("Stopped."); if (o.type === "cmd") msg.textContent = `Line ${o.at + offset}: ${o.text.slice(0, 60)}`; const d = show(o); first = first || d; }); msg.textContent = `Done: ${n} ${n === 1 ? "line" : "lines"} in ${((Date.now() - t0) / 1000).toFixed(1)} s.`; }
  catch (e) { const line = (e.line || 1) + offset; first = show({type: "error", line, text: e.message}); msg.textContent = e.message === "Stopped." ? "Stopped." : `Stopped at line ${line}.`; first.scrollIntoView({behavior: "smooth", block: "nearest"}); }
  busy = false; $("cmd-run").disabled = $("cmd-sel").disabled = false; $("cmd-stop").hidden = true;
}
const selected = () => { const v = text.value, a = v.lastIndexOf("\n", text.selectionStart - 1) + 1, e0 = v.indexOf("\n", Math.max(text.selectionStart, text.selectionEnd - (text.selectionEnd > text.selectionStart ? 1 : 0))), b = e0 < 0 ? v.length : e0; return [v.slice(a, b), false, v.slice(0, a).split("\n").length - 1]; };
$("cmd-run").onclick = () => go(text.value, true, 0); $("cmd-sel").onclick = () => go(...selected()); $("cmd-stop").onclick = () => { stop = true; msg.textContent = "Stopping after this line."; };
text.onkeydown = e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); e.stopPropagation(); go(...selected()); } };
let before0 = null; $("cmd-ex").onchange = e => { const x = SAMPLES[+e.target.value]; if (e.target.value === "" || !x) return; before0 = text.value; text.value = x[1]; keep(text.value); e.target.value = ""; msg.innerHTML = `Example loaded. <button type="button" class="linkish" id="cmd-undo">Undo</button>`; $("cmd-undo").onclick = () => { text.value = before0; keep(before0); msg.textContent = "Your commands are back."; }; };
$("cmd-save").onclick = () => O.download("oes-commands.txt", text.value, "text/plain"); $("cmd-open").onclick = () => $("cmd-file").click(); $("cmd-file").onchange = async e => { const f = e.target.files[0]; if (f) { text.value = await f.text(); keep(text.value); msg.textContent = `${f.name} opened.`; } e.target.value = ""; };

// the same run as a command, below the Python code in the results
$("code").insertAdjacentHTML("afterend", `<div id="as-cmd" hidden><h3>The same result as commands</h3><p class="sub">Run these lines in the command window to repeat this result.</p><pre class="code" id="as-cmd-text"></pre><button class="btn2" type="button" id="as-cmd-put">Add to the command window</button></div>`);
document.addEventListener("oes:result", () => { const r = O.result, s = r && toCommand(r.model, r.spec, r.spec.ops, r.model.nodata ? null : r.data === O.exampleName(r.model) && !(r.csv) ? `use example ${r.model.id}` : `use "${r.data}"`); $("as-cmd").hidden = !s; $("as-cmd-text").textContent = s || ""; });
$("as-cmd-put").onclick = () => { text.value = (text.value.trim() ? text.value.replace(/\s*$/, "\n\n") : "") + $("as-cmd-text").textContent + "\n"; keep(text.value); box.scrollIntoView({behavior: "smooth"}); msg.textContent = "Added at the end."; text.scrollTop = text.scrollHeight; };
})(typeof window === "undefined" ? globalThis : window);
