/* OES Data Cleaning Lab: shaping tools for modelling.
   Transformations, merging, reshaping, frequency change, gap filling, ISO3 country codes and a codebook.
   Pure functions on arrays of row objects; everything runs locally in the browser. */
(function (root) {
"use strict";

const MISSING_CODES = new Set(["..", "...", "…", "-", "--", "—", "n/a", "na", "nan", "null", "none", "#n/a", ":", "x"]);
const isMissing = v => v === null || v === undefined || (typeof v === "number" && !Number.isFinite(v)) || (typeof v === "string" && v.trim() === "");
function num(v) {
  if (typeof v === "number") return Number.isFinite(v) ? v : null;
  if (typeof v === "boolean" || isMissing(v)) return null;
  const s = String(v).trim().replace(/,/g, "");
  if (!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/.test(s)) return null;
  const n = Number(s);
  return Number.isFinite(n) ? n : null;
}
const columnsOf = rows => { const seen = new Set(), out = []; for (const r of rows) for (const k of Object.keys(r)) if (!seen.has(k)) { seen.add(k); out.push(k); } return out; };
function uniqueName(base, used) { let s = base, k = 2; while (used.has(s)) s = base + "_" + k++; used.add(s); return s; }
// the rule OES uses for plain column names (letters, digits and underscores, not starting with a digit)
function plainName(raw, i) {
  const keep = String(raw == null ? "" : raw).trim();
  if (/^[\p{L}_][\p{L}\p{N}_]*$/u.test(keep)) return keep;
  let s = keep.normalize("NFC").toLowerCase().replace(/%/g, " pct ").replace(/&/g, " and ").replace(/[^\p{L}\p{N}]+/gu, "_").replace(/^_+|_+$/g, "");
  if (!s) s = "col_" + ((i || 0) + 1);
  if (/^\d/.test(s)) s = "v_" + s;
  return s;
}

// ------------------------------------------------------------------ periods
// returns {freq: "A"|"Q"|"M", index, y} or null. Daily dates map to their month.
function parsePeriod(v) {
  if (isMissing(v)) return null;
  if (typeof v === "number") { if (Number.isInteger(v) && v >= 1000 && v <= 3000) return {freq: "A", index: v, y: v}; return null; }
  const s = String(v).trim();
  let m;
  if ((m = s.match(/^(\d{4})(?:\.0+)?$/))) return {freq: "A", index: +m[1], y: +m[1]};
  if ((m = s.match(/^(\d{4})\s*[-/ ]?\s*[Qq]([1-4])$/)) || (m = s.match(/^(\d{4})[-/ ]?0?([1-4])[Qq]$/))) return {freq: "Q", index: +m[1] * 4 + +m[2] - 1, y: +m[1]};
  if ((m = s.match(/^[Qq]([1-4])[-/ ]?(\d{4})$/))) return {freq: "Q", index: +m[2] * 4 + +m[1] - 1, y: +m[2]};
  if ((m = s.match(/^(\d{4})\s*[-/ ]?\s*[Mm](0?[1-9]|1[0-2])$/)) || (m = s.match(/^(\d{4})[-/.](0?[1-9]|1[0-2])$/)) || (m = s.match(/^(\d{4})(0[1-9]|1[0-2])$/)))
    return {freq: "M", index: +m[1] * 12 + +m[2] - 1, y: +m[1]};
  if ((m = s.match(/^(\d{4})[-/.](0?[1-9]|1[0-2])[-/.](0?[1-9]|[12]\d|3[01])(?:[T ].*)?$/))) return {freq: "M", index: +m[1] * 12 + +m[2] - 1, y: +m[1], daily: true};
  return null;
}
function formatPeriod(freq, index) {
  if (freq === "A") return index;
  if (freq === "Q") return Math.floor(index / 4) + "Q" + (index % 4 + 1);
  const y = Math.floor(index / 12), mo = index % 12 + 1;
  return y + "-" + String(mo).padStart(2, "0");
}
const FREQ_NAME = {A: "annual", Q: "quarterly", M: "monthly"};
const PER_YEAR = {A: 1, Q: 4, M: 12};

// Works out how to order observations within an entity and how to find "k periods earlier".
function timeIndex(rows, time) {
  if (!time) return {kind: "order", key: () => null, note: "row order (no time variable chosen)"};
  const parsed = rows.map(r => parsePeriod(r[time]));
  const ok = parsed.filter(Boolean);
  if (ok.length && ok.length === rows.filter(r => !isMissing(r[time])).length) {
    const freqs = new Set(ok.map(p => p.freq));
    if (freqs.size === 1 && !ok.some(p => p.daily)) {
      const f = ok[0].freq;
      return {kind: "period", freq: f, step: 1, key: i => parsed[i] ? parsed[i].index : null, note: FREQ_NAME[f] + " periods of " + time};
    }
  }
  const nums = rows.map(r => num(r[time]));
  if (nums.some(v => v !== null) && rows.every((r, i) => isMissing(r[time]) || nums[i] !== null)) {
    const u = [...new Set(nums.filter(v => v !== null))].sort((a, b) => a - b);
    const diffs = u.slice(1).map((v, i) => v - u[i]).filter(d => d > 0);
    const step = diffs.length ? Math.min(...diffs) : 1;
    return {kind: "numeric", step, key: i => nums[i] === null ? null : Math.round(nums[i] / step), note: "numeric " + time + " (step " + step + ")"};
  }
  const dates = rows.map(r => { if (isMissing(r[time])) return null; const t = Date.parse(String(r[time])); return Number.isNaN(t) ? null : t; });
  if (dates.some(v => v !== null) && rows.every((r, i) => isMissing(r[time]) || dates[i] !== null))
    return {kind: "sortonly", key: i => dates[i], note: "dates in " + time + " (previous observation in date order)"};
  return {kind: "sortonly", key: i => isMissing(rows[i][time]) ? null : String(rows[i][time]), note: "text order of " + time};
}

// groups row indices by entity and sorts each group in time order
function groupsByEntity(rows, id, ti) {
  const g = new Map();
  rows.forEach((r, i) => { const e = id ? (isMissing(r[id]) ? null : String(r[id])) : "__all__"; if (e === null) return; if (!g.has(e)) g.set(e, []); g.get(e).push(i); });
  if (ti.kind !== "order") for (const ix of g.values()) ix.sort((a, b) => { const x = ti.key(a), y = ti.key(b); if (x === y) return a - b; if (x === null) return 1; if (y === null) return -1; return x < y ? -1 : 1; });
  return g;
}
function duplicateKeys(rows, id, time) {
  if (!time) return 0;
  const seen = new Set(); let d = 0;
  for (const r of rows) { if (isMissing(r[time])) continue; const k = JSON.stringify([id ? String(r[id] ?? "") : "", String(r[time])]); if (seen.has(k)) d++; else seen.add(k); }
  return d;
}

// ------------------------------------------------------------------ 1. transformations
const PREFIX = {log: "ln_", diff: "d_", growth: "g_", dlog: "dl_", percap: "pc_", real: "real_", std: "z_"};
function transformName(op, v, o) {
  const k = o.k && o.k > 1 ? o.k : "";
  if (op === "diff") return "d" + k + "_" + v;
  if (op === "growth") return "g" + k + "_" + v;
  if (op === "dlog") return "dl" + k + "_" + v;
  return PREFIX[op] + v;
}
const OP_LABEL = {
  log: v => "Natural log of " + v,
  diff: (v, o) => (o.k > 1 ? o.k + "-period difference of " : "First difference of ") + v,
  growth: (v, o) => "Growth rate of " + v + " in percent over " + (o.k > 1 ? o.k + " periods" : "one period"),
  dlog: (v, o) => "Log difference of " + v + " times 100 over " + (o.k > 1 ? o.k + " periods" : "one period"),
  lag: (v, o, k) => "Lag " + k + " of " + v,
  lead: (v, o, k) => "Lead " + k + " of " + v,
  percap: (v, o) => v + " divided by " + o.population + (o.scale && o.scale !== 1 ? ", times " + o.scale : ""),
  real: (v, o) => v + " in constant prices: " + v + " / " + o.deflator + " × " + (o.base ?? 100),
  std: (v, o) => "Standardized " + v + " (mean 0, SD 1" + (o.id && o.within ? " within each " + o.id : "") + ")"
};
function transform(rows0, o) {
  const op = o.op, vars = o.vars || [], id = o.id || "", time = o.time || "";
  if (!vars.length) throw new Error("Choose at least one variable.");
  const rows = rows0.map(r => ({...r})), cols = columnsOf(rows0), used = new Set(cols), created = [], labels = {}, notes = [], made = [];
  const needsTime = ["diff", "growth", "dlog", "lag", "lead"].includes(op);
  let ti = null, groups = null;
  if (needsTime) {
    const d = duplicateKeys(rows0, id, time);
    if (d) throw new Error(d + " repeated " + (id ? id + "-" : "") + time + " keys. Remove duplicates before taking lags or differences.");
    ti = timeIndex(rows0, time); groups = groupsByEntity(rows0, id, ti);
    notes.push("Ordered by " + ti.note + (id ? ", within each " + id : ""));
    if (ti.kind === "period" || ti.kind === "numeric") notes.push("A missing period gives a missing value rather than using an older observation.");
  }
  // value k periods away (negative k = lead) for row i, or null
  const shifted = (i, v, k) => {
    if (ti.kind === "period" || ti.kind === "numeric") {
      const t = ti.key(i); if (t === null) return null;
      const e = id ? String(rows0[i][id]) : "__all__";
      const target = groups.__byKey.get(e + "|" + (t - k));
      return target === undefined ? null : num(rows0[target][v]);
    }
    const e = id ? String(rows0[i][id] ?? "") : "__all__", ix = groups.get(e); if (!ix) return null;
    const p = groups.__pos.get(i) - k;
    return p >= 0 && p < ix.length ? num(rows0[ix[p]][v]) : null;
  };
  if (needsTime) {
    groups.__byKey = new Map(); groups.__pos = new Map();
    for (const [e, ix] of groups) ix.forEach((i, p) => { groups.__pos.set(i, p); const t = ti.key(i); if (t !== null) groups.__byKey.set(e + "|" + t, i); });
  }
  const k = Math.max(1, parseInt(o.k || 1, 10) || 1);
  for (const v of vars) {
    if (!cols.includes(v)) throw new Error("Variable " + v + " is not in the data.");
    const vals = rows0.map(r => num(r[v]));
    if (!vals.some(x => x !== null)) { notes.push(v + " has no numeric values and was skipped."); continue; }
    const make = (name, label, fn, kk) => { const nm = uniqueName(name, used); made.push({name: nm, v, k: kk === undefined ? k : kk}); let miss = 0; rows.forEach((r, i) => { const x = fn(i); r[nm] = x === null || !Number.isFinite(x) ? null : x; if (r[nm] === null) miss++; }); created.push(nm); labels[nm] = label; return miss; };
    if (op === "log") {
      const bad = vals.filter(x => x !== null && x <= 0).length;
      make(transformName(op, v, o), OP_LABEL.log(v), i => vals[i] !== null && vals[i] > 0 ? Math.log(vals[i]) : null);
      if (bad) notes.push(v + ": " + bad + " zero or negative values have no log and were left missing.");
    } else if (op === "diff") make(transformName(op, v, {k}), OP_LABEL.diff(v, {k}), i => { const a = vals[i], b = shifted(i, v, k); return a === null || b === null ? null : a - b; });
    else if (op === "growth") make(transformName(op, v, {k}), OP_LABEL.growth(v, {k}), i => { const a = vals[i], b = shifted(i, v, k); return a === null || b === null || b === 0 ? null : 100 * (a / b - 1); });
    else if (op === "dlog") make(transformName(op, v, {k}), OP_LABEL.dlog(v, {k}), i => { const a = vals[i], b = shifted(i, v, k); return a === null || b === null || a <= 0 || b <= 0 ? null : 100 * (Math.log(a) - Math.log(b)); });
    else if (op === "lag" || op === "lead") {
      const ks = (o.lags && o.lags.length ? o.lags : [1]).map(x => parseInt(x, 10)).filter(x => x > 0);
      for (const kk of ks) make(v + (op === "lag" ? "_l" : "_f") + kk, OP_LABEL[op](v, o, kk), i => shifted(i, v, op === "lag" ? kk : -kk), kk);
    } else if (op === "percap") {
      if (!o.population || !cols.includes(o.population)) throw new Error("Choose the population column.");
      const pop = rows0.map(r => num(r[o.population])), sc = Number(o.scale) || 1;
      make(transformName(op, v, o), OP_LABEL.percap(v, {population: o.population, scale: sc}), i => vals[i] === null || !pop[i] ? null : vals[i] / pop[i] * sc);
    } else if (op === "real") {
      if (!o.deflator || !cols.includes(o.deflator)) throw new Error("Choose the price index (deflator) column.");
      const def = rows0.map(r => num(r[o.deflator])), base = o.base === "" || o.base == null ? 100 : Number(o.base);
      if (!Number.isFinite(base) || base <= 0) throw new Error("The base value of the price index must be a positive number.");
      make(transformName(op, v, o), OP_LABEL.real(v, {deflator: o.deflator, base}), i => vals[i] === null || !def[i] ? null : vals[i] / def[i] * base);
    } else if (op === "std") {
      const within = !!(id && o.within), grp = new Map();
      rows0.forEach((r, i) => { const e = within ? String(r[id] ?? "") : "__all__"; if (!grp.has(e)) grp.set(e, []); if (vals[i] !== null) grp.get(e).push(vals[i]); });
      const st = new Map([...grp].map(([e, a]) => { const m = a.reduce((s, x) => s + x, 0) / Math.max(1, a.length), sd = Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / Math.max(1, a.length - 1)); return [e, {m, sd}]; }));
      make(transformName(op, v, o), OP_LABEL.std(v, {id, within}), i => { const s = st.get(within ? String(rows0[i][id] ?? "") : "__all__"); return vals[i] === null || !s || !s.sd ? null : (vals[i] - s.m) / s.sd; });
    } else throw new Error("Unknown transformation " + op + ".");
  }
  return {rows, created, labels, notes, made, timeKind: ti ? ti.kind : null, freq: ti ? ti.freq || null : null, step: ti ? ti.step || null : null};
}

// ------------------------------------------------------------------ 2. merge
function normKey(v) {
  if (isMissing(v)) return null;
  if (typeof v === "number") return String(v);
  const s = String(v).trim().replace(/\s+/g, " ");
  const n = num(s);
  if (n !== null && /^[+-]?\d+(\.0+)?$/.test(s)) return String(n);
  return s.toLowerCase();
}
function merge(left, right, o) {
  const lk = o.leftKeys || [], rk = o.rightKeys || lk, how = o.how || "left";
  if (!lk.length || lk.length !== rk.length) throw new Error("Choose the same number of key columns in both files.");
  const lcols = columnsOf(left), rcols = columnsOf(right);
  lk.forEach(k => { if (!lcols.includes(k)) throw new Error("Key " + k + " is not in the current data."); });
  rk.forEach(k => { if (!rcols.includes(k)) throw new Error("Key " + k + " is not in the second file."); });
  const keyOf = (r, ks) => { const parts = ks.map(k => normKey(r[k])); return parts.some(p => p === null) ? null : JSON.stringify(parts); };
  const rmap = new Map(); let rDup = 0, rNoKey = 0; const dupExamples = [];
  right.forEach((r, i) => { const k = keyOf(r, rk); if (k === null) { rNoKey++; return; } if (rmap.has(k)) { rDup++; if (dupExamples.length < 5) dupExamples.push(rk.map(c => r[c]).join(" / ")); } else rmap.set(k, i); });
  if (rDup) throw new Error("The second file has " + rDup + " repeated key combinations (for example " + dupExamples.join("; ") + "). Each key must appear once in the second file.");
  const used = new Set(lcols), rename = {};
  const addCols = rcols.filter(c => !rk.includes(c));
  for (const c of addCols) { rename[c] = used.has(c) ? uniqueName(c + "_" + (o.suffix || "2"), used) : (used.add(c), c); }
  const indicator = o.indicator ? uniqueName("_merge", used) : null;
  const out = [], hit = new Set(); let matched = 0, lNoKey = 0; const leftOnly = [], lseen = new Map();
  for (const r of left) {
    const k = keyOf(r, lk);
    if (k === null) lNoKey++;
    else lseen.set(k, (lseen.get(k) || 0) + 1);
    const j = k === null ? undefined : rmap.get(k);
    if (j !== undefined) { matched++; hit.add(j); }
    else { if (leftOnly.length < 10) leftOnly.push(lk.map(c => r[c] ?? "").join(" / ")); if (how === "inner") continue; }
    const o2 = {...r}; for (const c of addCols) o2[rename[c]] = j === undefined ? null : right[j][c];
    if (indicator) o2[indicator] = j === undefined ? "left_only" : "both";
    out.push(o2);
  }
  const rightOnlyIx = []; rmap.forEach(i => { if (!hit.has(i)) rightOnlyIx.push(i); });
  const rightOnly = rightOnlyIx.slice(0, 10).map(i => rk.map(c => right[i][c] ?? "").join(" / "));
  if (how === "outer") for (const i of rightOnlyIx) {
    const r = right[i], o2 = {}; for (const c of lcols) o2[c] = null; lk.forEach((c, n) => { o2[c] = r[rk[n]]; });
    for (const c of addCols) o2[rename[c]] = r[c]; if (indicator) o2[indicator] = "right_only"; out.push(o2);
  }
  const lDupKeys = [...lseen.values()].filter(n => n > 1).length;
  const renamed = Object.entries(rename).filter(([a, b]) => a !== b);
  return {rows: out, added: addCols.map(c => rename[c]), renamed, indicator, report: {
    how, leftRows: left.length, rightRows: right.length, resultRows: out.length, matchedLeftRows: matched,
    leftUnmatched: left.length - matched - lNoKey, rightUnmatched: rightOnlyIx.length, leftMissingKey: lNoKey, rightMissingKey: rNoKey,
    leftRepeatedKeys: lDupKeys, leftOnlyExamples: leftOnly, rightOnlyExamples: rightOnly}};
}

// ------------------------------------------------------------------ 3. reshape
const TIME_IN_NAME = /^(.*?)[\s_.-]*((?:1[6-9]|2[01])\d{2})(?:[\s_.-]?([QqMm])(\d{1,2}))?(?:\s*\[[^\]]*\])?$/;
function parseWideName(name) {
  const yr = String(name).trim().match(/^((?:1[6-9]|2[01])\d{2})[\s_]*\[?\s*yr\s*((?:1[6-9]|2[01])\d{2})\s*\]?$/i);   // World Bank "2015 [YR2015]", also after renaming ("2015_yr2015")
  if (yr && yr[1] === yr[2]) return {stub: "", label: +yr[1], year: +yr[1]};
  const m = String(name).trim().match(TIME_IN_NAME);
  if (!m) return {stub: "", label: String(name).trim(), year: null};
  let stub = m[1].replace(/[\s_.-]+$/, "");
  if (/^(x|y|yr|year|v|f)$/i.test(stub)) stub = "";                // X2015 (R), v_2015 (OES), yr2015, year_2015
  let label;
  if (m[3] && /q/i.test(m[3]) && +m[4] >= 1 && +m[4] <= 4) label = m[2] + "Q" + (+m[4]);
  else if (m[3] && /m/i.test(m[3]) && +m[4] >= 1 && +m[4] <= 12) label = m[2] + "-" + String(+m[4]).padStart(2, "0");
  else if (m[3]) return {stub: "", label: String(name).trim(), year: null};
  else label = +m[2];
  return {stub, label, year: +m[2]};
}
function cleanValue(v, counts) {
  if (typeof v === "string") { const s = v.trim(); if (MISSING_CODES.has(s.toLowerCase())) { if (s) counts.codes++; return null; } const n = num(s); if (n !== null) return n; }
  return v === undefined ? null : v;
}
function reshapeLong(rows, o) {
  const cols = columnsOf(rows), valueVars = (o.valueVars || []).filter(c => cols.includes(c));
  if (!valueVars.length) throw new Error("Choose the columns that hold the values (for example the year columns).");
  const idVars = (o.idVars && o.idVars.length ? o.idVars : cols.filter(c => !valueVars.includes(c))).filter(c => !valueVars.includes(c));
  const timeName = plainName(o.timeName || "year"), valueName = plainName(o.valueName || "value");
  const parsed = valueVars.map(c => ({col: c, ...parseWideName(c)}));
  const stubs = [...new Set(parsed.map(p => p.stub))], labels = [];
  for (const p of parsed) if (!labels.some(l => l === p.label)) labels.push(p.label);
  const used = new Set(idVars), stubName = {};
  if (used.has(timeName)) throw new Error("A column called " + timeName + " already exists; choose another name for the time column.");
  used.add(timeName);
  for (const s of stubs) stubName[s] = uniqueName(s ? plainName(s) : valueName, used);
  const lookup = new Map(parsed.map(p => [p.stub + "\u0000" + p.label, p.col]));
  const out = [], counts = {codes: 0}; let dropped = 0;
  for (const r of rows) for (const l of labels) {
    const o2 = {}; idVars.forEach(c => o2[c] = r[c]); o2[timeName] = l;
    let any = false;
    for (const s of stubs) { const c = lookup.get(s + "\u0000" + l); const v = c === undefined ? null : cleanValue(r[c], counts); o2[stubName[s]] = v; if (!isMissing(v)) any = true; }
    if (!any && o.dropEmpty) { dropped++; continue; }
    out.push(o2);
  }
  const labelsOut = {}; for (const s of stubs) labelsOut[stubName[s]] = s ? "Values of " + s + " from the wide columns" : "Values from columns " + valueVars[0] + " … " + valueVars[valueVars.length - 1];
  labelsOut[timeName] = "Time taken from the wide column names";
  return {rows: out, created: [timeName, ...stubs.map(s => stubName[s])], labels: labelsOut, idVars, timeName, colmap: parsed.map(p => [p.col, stubName[p.stub], p.label]), stubCols: stubs.map(s => stubName[s]), report: {inputRows: rows.length, outputRows: out.length, periods: labels.length, valueColumns: stubs.map(s => stubName[s]), missingCodes: counts.codes, droppedEmpty: dropped}};
}
function reshapeWide(rows, o) {
  const cols = columnsOf(rows), key = o.keyCol, val = o.valueCol;
  if (!key || !val || !cols.includes(key) || !cols.includes(val)) throw new Error("Choose the column with the new column names and the column with the values.");
  if (key === val) throw new Error("The name column and the value column must differ.");
  const idVars = (o.idVars && o.idVars.length ? o.idVars : cols.filter(c => c !== key && c !== val)).filter(c => c !== key && c !== val);
  const keys = []; const keySet = new Set();
  for (const r of rows) { if (isMissing(r[key])) continue; const k = String(r[key]).trim(); if (!keySet.has(k)) { keySet.add(k); keys.push(k); } }
  if (keys.length > 500) throw new Error(keys.length + " distinct values in " + key + " would become columns; choose a column with fewer values.");
  const used = new Set(idVars), names = {}, labels = {};
  keys.forEach((k, i) => { names[k] = uniqueName(plainName((o.prefix || "") + k, i), used); labels[names[k]] = (o.prefix ? o.prefix : "") + k === names[k] ? val + " where " + key + " = " + k : val + " where " + key + " = " + k + " (original label: " + k + ")"; });
  const map = new Map(), order = []; let conflicts = 0, noKey = 0; const counts = {codes: 0};
  for (const r of rows) {
    if (isMissing(r[key])) { noKey++; continue; }
    const idk = JSON.stringify(idVars.map(c => normKey(r[c])));
    if (!map.has(idk)) { const o2 = {}; idVars.forEach(c => o2[c] = r[c]); keys.forEach(k => o2[names[k]] = null); map.set(idk, o2); order.push(idk); }
    const o2 = map.get(idk), nm = names[String(r[key]).trim()], v = cleanValue(r[val], counts);
    if (!isMissing(o2[nm])) { if (!isMissing(v)) conflicts++; continue; }
    o2[nm] = v;
  }
  return {rows: order.map(k => map.get(k)), created: keys.map(k => names[k]), labels, idVars, names, report: {inputRows: rows.length, outputRows: order.length, newColumns: keys.length, conflicts, missingKey: noKey, missingCodes: counts.codes}};
}

// ------------------------------------------------------------------ 4. frequency change and gap filling
function detectFrequency(rows, time) {
  const ps = rows.map(r => parsePeriod(r[time])).filter(Boolean);
  if (!ps.length) return null;
  const f = new Set(ps.map(p => p.freq));
  if (f.size !== 1) return "mixed";
  if (ps.some(p => p.daily)) return "D";
  return ps[0].freq;
}
function aggregate(vals, how) {
  const a = vals.filter(v => v !== null);
  if (!a.length) return null;
  if (how === "sum") return a.reduce((s, v) => s + v, 0);
  if (how === "last") return vals[vals.length - 1] === null ? a[a.length - 1] : vals[vals.length - 1];
  if (how === "first") return vals[0] === null ? a[0] : vals[0];
  if (how === "min") return Math.min(...a);
  if (how === "max") return Math.max(...a);
  return a.reduce((s, v) => s + v, 0) / a.length;
}
function convertFrequency(rows, o) {
  const id = o.id || "", time = o.time, to = o.to, vars = o.vars || [];
  if (!time) throw new Error("Choose the time variable.");
  if (!vars.length) throw new Error("Choose the variables to convert.");
  const from = detectFrequency(rows, time);
  if (!from) throw new Error("The time variable " + time + " is not in a recognised format (2019, 2019Q1 or 2019-01).");
  if (from === "mixed") throw new Error("The time variable mixes annual, quarterly and monthly values.");
  if (from === "D") throw new Error("Daily dates are not converted here. Turn them into months first (for example 2019-01).");
  if (from === to) throw new Error("The data are already " + FREQ_NAME[to] + ".");
  if (duplicateKeys(rows, id, time)) throw new Error("There are repeated " + (id ? id + "-" : "") + time + " keys. Remove duplicates first.");
  const cols = columnsOf(rows), others = cols.filter(c => c !== id && c !== time && !vars.includes(c));
  const ratio = PER_YEAR[from] / PER_YEAR[to];
  const notes = [], labels = {};
  if (ratio > 1) {                       // to a lower frequency
    const how = o.agg || {}, groups = new Map();
    for (const r of rows) {
      const p = parsePeriod(r[time]); if (!p) continue;
      const e = id ? String(r[id] ?? "") : "__all__", tIdx = Math.floor(p.index / ratio), k = e + "|" + tIdx;
      if (!groups.has(k)) groups.set(k, {e, tIdx, first: r, subs: new Array(ratio).fill(null)});
      groups.get(k).subs[p.index - tIdx * ratio] = r;
    }
    let incomplete = 0, partialUsed = 0; const droppedOthers = new Set(), out = [];
    const sorted = [...groups.values()].sort((a, b) => a.e === b.e ? a.tIdx - b.tIdx : 0);
    for (const g of sorted) {
      const o2 = {}; if (id) o2[id] = g.first[id]; o2[time] = formatPeriod(to, g.tIdx);
      for (const v of vars) {
        const vals = g.subs.map(r => r ? num(r[v]) : null), n = vals.filter(x => x !== null).length;
        if (n < ratio && !o.allowPartial) { o2[v] = null; if (n > 0) incomplete++; continue; }
        if (n < ratio && n > 0) partialUsed++;
        o2[v] = aggregate(vals, how[v] || o.method || "mean");
      }
      for (const c of others) { const vals = g.subs.filter(Boolean).map(r => r[c]); const s = new Set(vals.map(x => String(x ?? ""))); if (s.size <= 1) o2[c] = vals[0] ?? null; else droppedOthers.add(c); }
      out.push(o2);
    }
    for (let i = 0; i < out.length; i++) { const r = out[i], o3 = {}; for (const c of cols) if (c in r && !droppedOthers.has(c)) o3[c] = r[c]; out[i] = o3; }   // keep the original column order
    if (droppedOthers.size) { notes.push("Dropped " + [...droppedOthers].join(", ") + " because they change within a " + FREQ_NAME[to].replace("ly", "") + " period."); }
    if (incomplete) notes.push(incomplete + " values were left missing because some " + FREQ_NAME[from] + " observations were missing in that period.");
    if (partialUsed) notes.push(partialUsed + " values use incomplete periods.");
    vars.forEach(v => labels[v] = v + " converted to " + FREQ_NAME[to] + " (" + (how[v] || o.method || "mean") + " of " + FREQ_NAME[from] + " values)");
    return {rows: out, from, to, labels, notes, kept: others.filter(c => !droppedOthers.has(c)), order: columnsOf(out), report: {inputRows: rows.length, outputRows: out.length, incomplete, partialUsed}};
  }
  // to a higher frequency
  const up = PER_YEAR[to] / PER_YEAR[from], method = o.upMethod || "repeat", ti = {kind: "period", key: i => { const p = parsePeriod(rows[i][time]); return p ? p.index : null; }};
  const groups = groupsByEntity(rows, id, ti), out = [];
  for (const ix of groups.values()) {
    const pts = ix.map(i => ({i, t: ti.key(i)})).filter(x => x.t !== null);
    const endVal = new Map(); if (method === "linear") for (const v of vars) pts.forEach(x => endVal.set(v + "|" + ((x.t + 1) * up - 1), num(rows[x.i][v])));
    for (const x of pts) {
      const r = rows[x.i];
      for (let s = 0; s < up; s++) {
        const tt = x.t * up + s, o2 = {}; if (id) o2[id] = r[id]; o2[time] = formatPeriod(to, tt);
        for (const v of vars) {
          const val = num(r[v]);
          if (method === "repeat") o2[v] = val;
          else if (method === "divide") o2[v] = val === null ? null : val / up;
          else {                         // linear between period-end values
            if (s === up - 1) { o2[v] = val; continue; }
            const prevEnd = x.t * up - 1, a = endVal.get(v + "|" + prevEnd);
            o2[v] = a === undefined || a === null || val === null ? null : a + (val - a) * (s + 1) / up;
          }
        }
        for (const c of others) o2[c] = r[c];
        const o3 = {}; for (const c of cols) if (c in o2) o3[c] = o2[c];   // keep the original column order
        out.push(o3);
      }
    }
  }
  const mlabel = {repeat: "each " + FREQ_NAME[from].replace("ly", "") + " value repeated", divide: FREQ_NAME[from] + " total split equally", linear: "linear interpolation between period-end values"}[method];
  vars.forEach(v => labels[v] = v + " converted to " + FREQ_NAME[to] + " (" + mlabel + ")");
  if (method === "linear") notes.push("Each " + FREQ_NAME[from] + " value is placed at the last " + FREQ_NAME[to].replace("ly", "") + " of its period; values before the first period end are missing.");
  return {rows: out, from, to, labels, notes, kept: others, report: {inputRows: rows.length, outputRows: out.length}};
}
function fillGaps(rows, o) {
  const id = o.id || "", time = o.time, vars = o.vars || [], maxGap = Math.max(1, parseInt(o.maxGap || 2, 10) || 2);
  if (!time) throw new Error("Choose the time variable.");
  const freq = detectFrequency(rows, time);
  let key, fmt;
  if (freq === "A" || freq === "Q" || freq === "M") { key = r => { const p = parsePeriod(r[time]); return p ? p.index : null; }; fmt = (t, sample) => freq === "A" && typeof sample === "string" ? String(t) : formatPeriod(freq, t); }
  else if (rows.every(r => isMissing(r[time]) || (num(r[time]) !== null && Number.isInteger(num(r[time]))))) { key = r => num(r[time]); fmt = t => t; }
  else throw new Error("Gap filling needs a regular time variable (years, 2019Q1, 2019-01 or whole numbers).");
  if (duplicateKeys(rows, id, time)) throw new Error("There are repeated " + (id ? id + "-" : "") + time + " keys. Remove duplicates first.");
  const cols = columnsOf(rows), groups = new Map(), order = [];
  rows.forEach(r => { const e = id ? String(r[id] ?? "") : "__all__"; if (!groups.has(e)) { groups.set(e, []); order.push(e); } groups.get(e).push(r); });
  const out = [], copied = new Set(); let added = 0, filled = 0, tooLong = 0;
  for (const e of order) {
    const g = groups.get(e).map(r => ({r: {...r}, t: key(r)}));
    const withT = g.filter(x => x.t !== null).sort((a, b) => a.t - b.t), noT = g.filter(x => x.t === null);
    let series = withT;
    if (o.addRows && withT.length) {
      const have = new Map(withT.map(x => [x.t, x])), full = [], sample = withT[0].r[time], constant = {};
      for (const c of cols) { if (c === id || c === time || vars.includes(c)) continue; const vals = withT.map(x => x.r[c]).filter(v => !isMissing(v)); if (vals.length === withT.length && new Set(vals.map(String)).size === 1) { constant[c] = vals[0]; copied.add(c); } }   // entity-level columns such as a country code
      for (let t = withT[0].t; t <= withT[withT.length - 1].t; t++) {
        if (have.has(t)) full.push(have.get(t));
        else { const nr = {}; cols.forEach(c => nr[c] = c in constant ? constant[c] : null); if (id) nr[id] = withT[0].r[id]; nr[time] = fmt(t, sample); full.push({r: nr, t, added: true}); added++; }
      }
      series = full;
    }
    for (const v of vars) {
      let i = 0;
      while (i < series.length) {
        if (num(series[i].r[v]) !== null) { i++; continue; }
        let j = i; while (j < series.length && num(series[j].r[v]) === null) j++;
        const prev = i - 1, next = j;
        if (prev >= 0 && next < series.length) {
          const span = series[next].t - series[prev].t, run = series[next].t - series[prev].t - 1;
          if (run <= maxGap) { const a = num(series[prev].r[v]), b = num(series[next].r[v]); for (let q = i; q < j; q++) { series[q].r[v] = a + (b - a) * (series[q].t - series[prev].t) / span; filled++; } }
          else tooLong++;
        }
        i = j;
      }
    }
    // gaps between observed rows with no row in between also count when rows were not added
    out.push(...series.map(x => x.r), ...noT.map(x => x.r));
  }
  return {rows: out, copied: [...copied], freq: freq === "A" || freq === "Q" || freq === "M" ? freq : "N", report: {rowsAdded: added, valuesFilled: filled, gapsTooLong: tooLong, maxGap}};
}

// ------------------------------------------------------------------ 5. ISO3 country codes
// ISO3|names and common aliases (World Bank, IMF, OECD, Eurostat and UN spellings), separated by |
const ISO_TABLE = `AFG|Afghanistan|Islamic Republic of Afghanistan|Afghanistan, Islamic Rep. of
ALA|Aland Islands|Åland Islands
ALB|Albania
DZA|Algeria
ASM|American Samoa
AND|Andorra
AGO|Angola
AIA|Anguilla
ATA|Antarctica
ATG|Antigua and Barbuda|Antigua & Barbuda
ARG|Argentina
ARM|Armenia|Armenia, Republic of
ABW|Aruba|Aruba, Kingdom of the Netherlands
AUS|Australia
AUT|Austria
AZE|Azerbaijan|Azerbaijan, Republic of
BHS|Bahamas|Bahamas, The|The Bahamas
BHR|Bahrain|Bahrain, Kingdom of
BGD|Bangladesh
BRB|Barbados
BLR|Belarus|Belarus, Republic of
BEL|Belgium
BLZ|Belize
BEN|Benin
BMU|Bermuda
BTN|Bhutan
BOL|Bolivia|Bolivia (Plurinational State of)|Plurinational State of Bolivia
BES|Bonaire, Sint Eustatius and Saba|Caribbean Netherlands
BIH|Bosnia and Herzegovina|Bosnia & Herzegovina|Bosnia-Herzegovina
BWA|Botswana
BVT|Bouvet Island
BRA|Brazil
IOT|British Indian Ocean Territory
VGB|British Virgin Islands|Virgin Islands, British|Virgin Islands (British)
BRN|Brunei Darussalam|Brunei
BGR|Bulgaria
BFA|Burkina Faso
BDI|Burundi
CPV|Cabo Verde|Cape Verde
KHM|Cambodia
CMR|Cameroon
CAN|Canada
CYM|Cayman Islands
CAF|Central African Republic|Central African Rep.
TCD|Chad
CHL|Chile
CHN|China|People's Republic of China|China, P.R.: Mainland|China, People's Republic of|PRC|Mainland China|China (People's Republic of)
CXR|Christmas Island
CCK|Cocos (Keeling) Islands|Cocos Islands
COL|Colombia
COM|Comoros|Comoros, Union of the
COD|Democratic Republic of the Congo|Congo, Dem. Rep.|Congo, Democratic Republic of the|DR Congo|DRC|Congo (Kinshasa)|Congo, Dem. Rep. of the|Zaire
COG|Republic of the Congo|Congo, Rep.|Congo, Republic of|Congo|Congo (Brazzaville)|Congo, Rep. of
COK|Cook Islands
CRI|Costa Rica
CIV|Cote d'Ivoire|Côte d'Ivoire|Ivory Coast|Cote dIvoire
HRV|Croatia|Croatia, Republic of
CUB|Cuba
CUW|Curacao|Curaçao|Curacao, Kingdom of the Netherlands
CYP|Cyprus
CZE|Czechia|Czech Republic|Czech Rep.
DNK|Denmark
DJI|Djibouti
DMA|Dominica
DOM|Dominican Republic|Dominican Rep.
ECU|Ecuador
EGY|Egypt|Egypt, Arab Rep.|Arab Republic of Egypt|Egypt, Arab Rep. of
SLV|El Salvador
GNQ|Equatorial Guinea|Equatorial Guinea, Rep. of
ERI|Eritrea|Eritrea, The State of
EST|Estonia|Estonia, Rep. of
SWZ|Eswatini|Swaziland|Eswatini, Kingdom of
ETH|Ethiopia|Ethiopia, The Federal Democratic Republic of
FLK|Falkland Islands|Falkland Islands (Malvinas)
FRO|Faroe Islands|Faeroe Islands
FJI|Fiji|Fiji, Republic of
FIN|Finland
FRA|France
GUF|French Guiana
PYF|French Polynesia
ATF|French Southern Territories
GAB|Gabon
GMB|Gambia|Gambia, The|The Gambia
GEO|Georgia
DEU|Germany|Federal Republic of Germany|Germany (until 1990 former territory of the FRG)|West Germany
GHA|Ghana
GIB|Gibraltar
GRC|Greece|Hellas
GRL|Greenland
GRD|Grenada
GLP|Guadeloupe
GUM|Guam
GTM|Guatemala
GGY|Guernsey
GIN|Guinea
GNB|Guinea-Bissau|Guinea Bissau
GUY|Guyana
HTI|Haiti
HMD|Heard Island and McDonald Islands
VAT|Holy See|Vatican|Vatican City
HND|Honduras
HKG|Hong Kong|Hong Kong SAR, China|Hong Kong, China|China, P.R.: Hong Kong|Hong Kong SAR|Hong Kong Special Administrative Region of China
HUN|Hungary
ISL|Iceland
IND|India
IDN|Indonesia
IRN|Iran|Iran, Islamic Rep.|Islamic Republic of Iran|Iran (Islamic Republic of)|Iran, Islamic Republic of
IRQ|Iraq
IRL|Ireland|Eire
IMN|Isle of Man
ISR|Israel
ITA|Italy
JAM|Jamaica
JPN|Japan
JEY|Jersey
JOR|Jordan
KAZ|Kazakhstan|Kazakhstan, Rep. of
KEN|Kenya
KIR|Kiribati
PRK|North Korea|Korea, Dem. People's Rep.|Democratic People's Republic of Korea|Korea, Dem. Rep.|Korea, DPR|DPRK|Korea, Democratic People's Republic of
KOR|South Korea|Korea, Rep.|Republic of Korea|Korea|Korea, Republic of|Korea, Rep. of|Korea (Republic of)|ROK|Korea South
XKX|Kosovo|Kosovo, Republic of
KWT|Kuwait
KGZ|Kyrgyzstan|Kyrgyz Republic|Kyrgyz Rep.
LAO|Laos|Lao PDR|Lao People's Democratic Republic|Lao P.D.R.
LVA|Latvia
LBN|Lebanon
LSO|Lesotho|Lesotho, Kingdom of
LBR|Liberia
LBY|Libya|Libyan Arab Jamahiriya
LIE|Liechtenstein
LTU|Lithuania
LUX|Luxembourg
MAC|Macao|Macau|Macao SAR, China|China, P.R.: Macao|Macao SAR|Macao, China
MDG|Madagascar|Madagascar, Republic of
MWI|Malawi
MYS|Malaysia
MDV|Maldives
MLI|Mali
MLT|Malta
MHL|Marshall Islands|Marshall Islands, Republic of the
MTQ|Martinique
MRT|Mauritania|Mauritania, Islamic Republic of
MUS|Mauritius
MYT|Mayotte
MEX|Mexico
FSM|Micronesia|Micronesia, Fed. Sts.|Micronesia (Federated States of)|Federated States of Micronesia|Micronesia, Federated States of
MDA|Moldova|Republic of Moldova|Moldova, Republic of|Moldova, Rep. of
MCO|Monaco
MNG|Mongolia
MNE|Montenegro
MSR|Montserrat
MAR|Morocco
MOZ|Mozambique|Mozambique, Republic of
MMR|Myanmar|Burma
NAM|Namibia
NRU|Nauru|Nauru, Republic of
NPL|Nepal
NLD|Netherlands|The Netherlands|Netherlands, The|Holland|Netherlands (Kingdom of the)
NCL|New Caledonia
NZL|New Zealand
NIC|Nicaragua
NER|Niger
NGA|Nigeria
NIU|Niue
NFK|Norfolk Island
MKD|North Macedonia|Macedonia|Macedonia, FYR|The former Yugoslav Republic of Macedonia|North Macedonia, Republic of|Former Yugoslav Republic of Macedonia
MNP|Northern Mariana Islands
NOR|Norway
OMN|Oman
PAK|Pakistan
PLW|Palau
PSE|Palestine|West Bank and Gaza|State of Palestine|Palestinian Territories|West Bank and Gaza Strip|Occupied Palestinian Territory
PAN|Panama
PNG|Papua New Guinea
PRY|Paraguay
PER|Peru
PHL|Philippines|The Philippines
PCN|Pitcairn|Pitcairn Islands
POL|Poland|Poland, Republic of
PRT|Portugal
PRI|Puerto Rico
QAT|Qatar
REU|Reunion|Réunion
ROU|Romania|Rumania
RUS|Russia|Russian Federation
RWA|Rwanda
BLM|Saint Barthelemy|Saint Barthélemy|St. Barthelemy
SHN|Saint Helena|St. Helena|Saint Helena, Ascension and Tristan da Cunha
KNA|Saint Kitts and Nevis|St. Kitts and Nevis|St Kitts and Nevis
LCA|Saint Lucia|St. Lucia|St Lucia
MAF|Saint Martin (French part)|St. Martin (French part)|Saint Martin|St. Martin
SPM|Saint Pierre and Miquelon|St. Pierre and Miquelon
VCT|Saint Vincent and the Grenadines|St. Vincent and the Grenadines|St Vincent and the Grenadines
WSM|Samoa
SMR|San Marino|San Marino, Republic of
STP|Sao Tome and Principe|São Tomé and Príncipe|Sao Tome & Principe|São Tomé and Príncipe, Dem. Rep. of
SAU|Saudi Arabia
SEN|Senegal
SRB|Serbia|Serbia, Republic of
SYC|Seychelles
SLE|Sierra Leone
SGP|Singapore
SXM|Sint Maarten|Sint Maarten (Dutch part)|Sint Maarten, Kingdom of the Netherlands
SVK|Slovakia|Slovak Republic|Slovak Rep.
SVN|Slovenia|Slovenia, Republic of
SLB|Solomon Islands
SOM|Somalia
ZAF|South Africa
SGS|South Georgia and the South Sandwich Islands
SSD|South Sudan|South Sudan, Republic of
ESP|Spain
LKA|Sri Lanka
SDN|Sudan
SUR|Suriname|Surinam
SJM|Svalbard and Jan Mayen
SWE|Sweden
CHE|Switzerland
SYR|Syria|Syrian Arab Republic
TWN|Taiwan|Taiwan, China|Taiwan Province of China|Chinese Taipei|Republic of China
TJK|Tajikistan|Tajikistan, Rep. of
TZA|Tanzania|United Republic of Tanzania|Tanzania, United Republic of
THA|Thailand
TLS|Timor-Leste|East Timor|Timor-Leste, Dem. Rep. of
TGO|Togo
TKL|Tokelau
TON|Tonga
TTO|Trinidad and Tobago|Trinidad & Tobago
TUN|Tunisia
TUR|Turkiye|Türkiye|Turkey|Turkiye, Republic of|Türkiye, Rep of
TKM|Turkmenistan
TCA|Turks and Caicos Islands|Turks and Caicos
TUV|Tuvalu
UGA|Uganda
UKR|Ukraine
ARE|United Arab Emirates|UAE
GBR|United Kingdom|UK|U.K.|Great Britain|Britain|United Kingdom of Great Britain and Northern Ireland
USA|United States|USA|U.S.A.|US|U.S.|United States of America|America
UMI|United States Minor Outlying Islands
URY|Uruguay
UZB|Uzbekistan|Uzbekistan, Republic of
VUT|Vanuatu
VEN|Venezuela|Venezuela, RB|Venezuela (Bolivarian Republic of)|Bolivarian Republic of Venezuela|Venezuela, Rep. Bolivariana de
VNM|Vietnam|Viet Nam|Vietnam, Socialist Republic of
VIR|U.S. Virgin Islands|Virgin Islands (U.S.)|Virgin Islands, U.S.|United States Virgin Islands
WLF|Wallis and Futuna
ESH|Western Sahara
YEM|Yemen|Yemen, Rep.|Republic of Yemen|Yemen, Republic of
ZMB|Zambia
ZWE|Zimbabwe`;
// aggregates that appear in World Bank, IMF and OECD downloads: recognised, but not countries
const AGGREGATES = ["world", "euro area", "eurozone", "european union", "eu27", "eu 27", "eu28", "oecd", "oecd members", "oecd total", "g7", "g20", "high income", "low income", "lower middle income", "upper middle income", "middle income", "low and middle income", "east asia and pacific", "europe and central asia", "latin america and caribbean", "middle east and north africa", "south asia", "sub saharan africa", "north america", "arab world", "fragile and conflict affected situations", "heavily indebted poor countries hipc", "least developed countries", "ida total", "ibrd only", "ida only", "ida blend", "small states", "advanced economies", "emerging market and developing economies", "africa", "asia", "europe", "americas", "oceania", "channel islands", "not classified"];
function normCountry(s) {
  return String(s).normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/&/g, " and ").replace(/['’`]/g, "").replace(/\bsaint\b/g, "st").replace(/\bst\b\.?/g, "st").replace(/[^a-z0-9]+/g, " ").replace(/^the /, "").trim();
}
let ISO_INDEX = null;
function isoIndex() {
  if (ISO_INDEX) return ISO_INDEX;
  const byName = new Map(), codes = new Map();
  for (const line of ISO_TABLE.split("\n")) {
    const [code, ...names] = line.split("|");
    codes.set(code, names[0]);
    byName.set(normCountry(code), code);
    for (const n of names) { const k = normCountry(n); if (!byName.has(k) || byName.get(k) === code) byName.set(k, code); }
  }
  ISO_INDEX = {byName, codes, agg: new Set(AGGREGATES.map(normCountry))};
  return ISO_INDEX;
}
function countryToISO3(name) {
  if (isMissing(name)) return {code: null, kind: "missing"};
  const idx = isoIndex(), raw = String(name).trim();
  if (/^[A-Za-z]{3}$/.test(raw) && idx.codes.has(raw.toUpperCase())) return {code: raw.toUpperCase(), kind: "code"};
  let k = normCountry(raw);
  if (/^[a-z]{2}$/.test(k) && ISO2[k.toUpperCase()]) return {code: ISO2[k.toUpperCase()], kind: "iso2"};
  if (idx.byName.has(k)) return {code: idx.byName.get(k), kind: "name"};
  const noParen = normCountry(raw.replace(/\([^)]*\)/g, " "));
  if (noParen && idx.byName.has(noParen)) return {code: idx.byName.get(noParen), kind: "name"};
  if (idx.agg.has(k) || /\b(income|countries|area|region|total|excluding|ida|ibrd|members|economies)\b/.test(k)) return {code: null, kind: "aggregate"};
  return {code: null, kind: "unmatched"};
}
const ISO2 = (() => { const s = "AF AFG AX ALA AL ALB DZ DZA AS ASM AD AND AO AGO AI AIA AG ATG AR ARG AM ARM AW ABW AU AUS AT AUT AZ AZE BS BHS BH BHR BD BGD BB BRB BY BLR BE BEL BZ BLZ BJ BEN BM BMU BT BTN BO BOL BA BIH BW BWA BR BRA VG VGB BN BRN BG BGR BF BFA BI BDI CV CPV KH KHM CM CMR CA CAN KY CYM CF CAF TD TCD CL CHL CN CHN CO COL KM COM CD COD CG COG CR CRI CI CIV HR HRV CU CUB CW CUW CY CYP CZ CZE DK DNK DJ DJI DM DMA DO DOM EC ECU EG EGY SV SLV GQ GNQ ER ERI EE EST SZ SWZ ET ETH FJ FJI FI FIN FR FRA GA GAB GM GMB GE GEO DE DEU GH GHA GR GRC EL GRC GL GRL GD GRD GU GUM GT GTM GN GIN GW GNB GY GUY HT HTI HN HND HK HKG HU HUN IS ISL IN IND ID IDN IR IRN IQ IRQ IE IRL IL ISR IT ITA JM JAM JP JPN JO JOR KZ KAZ KE KEN KI KIR KP PRK KR KOR XK XKX KW KWT KG KGZ LA LAO LV LVA LB LBN LS LSO LR LBR LY LBY LI LIE LT LTU LU LUX MO MAC MG MDG MW MWI MY MYS MV MDV ML MLI MT MLT MH MHL MR MRT MU MUS MX MEX FM FSM MD MDA MC MCO MN MNG ME MNE MA MAR MZ MOZ MM MMR NA NAM NR NRU NP NPL NL NLD NC NCL NZ NZL NI NIC NE NER NG NGA MK MKD MP MNP NO NOR OM OMN PK PAK PW PLW PS PSE PA PAN PG PNG PY PRY PE PER PH PHL PL POL PT PRT PR PRI QA QAT RO ROU RU RUS RW RWA KN KNA LC LCA VC VCT WS WSM SM SMR ST STP SA SAU SN SEN RS SRB SC SYC SL SLE SG SGP SX SXM SK SVK SI SVN SB SLB SO SOM ZA ZAF SS SSD ES ESP LK LKA SD SDN SR SUR SE SWE CH CHE SY SYR TW TWN TJ TJK TZ TZA TH THA TL TLS TG TGO TO TON TT TTO TN TUN TR TUR TM TKM TC TCA TV TUV UG UGA UA UKR AE ARE GB GBR UK GBR US USA UY URY UZ UZB VU VUT VE VEN VN VNM VI VIR YE YEM ZM ZMB ZW ZWE".split(" "), o = {}; for (let i = 0; i < s.length; i += 2) o[s[i]] = s[i + 1]; return o; })();
function addISO3(rows, o) {
  const col = o.col; if (!col) throw new Error("Choose the column with country names.");
  const cols = columnsOf(rows); if (!cols.includes(col)) throw new Error(col + " is not in the data.");
  const used = new Set(cols), name = o.overwrite ? null : uniqueName(plainName(o.newName || "iso3"), used);
  const nameCol = o.standardName ? uniqueName(plainName(o.nameColumn || "country_name"), used) : null;
  const idx = isoIndex(), unmatched = new Map(), aggregates = new Map(); let matched = 0;
  const out = rows.map(r => {
    const res = countryToISO3(r[col]), o2 = {...r};
    if (res.code) matched++;
    else if (res.kind === "aggregate") aggregates.set(String(r[col]).trim(), (aggregates.get(String(r[col]).trim()) || 0) + 1);
    else if (res.kind === "unmatched") unmatched.set(String(r[col]).trim(), (unmatched.get(String(r[col]).trim()) || 0) + 1);
    o2[name || col] = res.code ?? (name ? null : r[col]);
    if (nameCol) o2[nameCol] = res.code ? idx.codes.get(res.code) : null;
    return o2;
  });
  if (o.dropAggregates) for (let i = out.length - 1; i >= 0; i--) if (countryToISO3(rows[i][col]).kind === "aggregate") out.splice(i, 1);
  const created = [name, nameCol].filter(Boolean), labels = {};
  if (name) labels[name] = "ISO 3166-1 alpha-3 code matched from " + col;
  if (nameCol) labels[nameCol] = "Standard country name for the ISO3 code";
  return {rows: out, created, labels, report: {matched, unmatched: [...unmatched.entries()], aggregates: [...aggregates.entries()], droppedAggregates: o.dropAggregates ? [...aggregates.values()].reduce((s, n) => s + n, 0) : 0}};
}

// ------------------------------------------------------------------ 6. codebook
function codebook(rows, meta) {
  meta = meta || {};
  return columnsOf(rows).map(c => {
    const vals = rows.map(r => r[c]), present = vals.filter(v => !isMissing(v)), nums = present.map(num);
    const numeric = present.length > 0 && nums.every(v => v !== null), uniq = new Set(present.map(String)).size;
    let min = null, max = null, mean = null, sd = null;
    if (numeric) { min = Infinity; max = -Infinity; let s = 0; for (const v of nums) { if (v < min) min = v; if (v > max) max = v; s += v; } mean = s / nums.length; sd = Math.sqrt(nums.reduce((a, v) => a + (v - mean) ** 2, 0) / Math.max(1, nums.length - 1)); }
    const type = !present.length ? "empty" : numeric ? (nums.every(v => Number.isInteger(v)) ? "integer" : "numeric") : present.every(v => typeof v === "boolean") ? "logical" : "text";
    const m = meta[c] || {};
    return {variable: c, description: m.label || "Variable from the uploaded data", origin: m.origin || "", type, non_missing: present.length, missing: vals.length - present.length, unique: uniq,
      min, mean, sd, max, example: present.length ? String(present[0]).slice(0, 40) : ""};
  });
}
function codebookCSV(cb) {
  const head = ["variable", "description", "origin", "type", "non_missing", "missing", "unique", "min", "mean", "sd", "max", "example"];
  const q = v => { if (v === null || v === undefined) return ""; const s = typeof v === "number" ? String(+v.toPrecision(8)) : String(v); return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  return [head.join(","), ...cb.map(r => head.map(h => q(r[h])).join(","))].join("\n");
}

// ------------------------------------------------------------------ 7. send to model: guess field roles
function suggestSpec(model, cols, numericCols, hints) {
  hints = hints || {};
  const spec = {}, taken = new Set(), nums = numericCols.filter(c => c !== hints.id && c !== hints.time);
  for (const f of model.fields || []) {
    if (f.type === "col") {
      let v = "";
      if (/^(unit|id|entity|country|firm|panel)/i.test(f.key) || /unit|entity|panel|individual|cross-section/i.test(f.label)) v = hints.id || "";
      else if (/^(time|date|period|year)$/i.test(f.key) || /time|date/i.test(f.label)) v = hints.time || "";
      else if (/^(y|outcome|dep|y1)$/i.test(f.key) || /dependent|outcome|response/i.test(f.label)) v = hints.y || nums.find(c => !taken.has(c)) || "";
      else if (f.required) v = nums.find(c => !taken.has(c)) || "";
      if (v && cols.includes(v) && !taken.has(v)) { spec[f.key] = v; taken.add(v); }
    }
  }
  for (const f of model.fields || []) {
    if (f.type === "cols" && f.required) {
      const rest = nums.filter(c => !taken.has(c));
      if (rest.length) { spec[f.key] = rest.slice(0, Math.min(rest.length, /vars|series|endog|variables/i.test(f.key + f.label) ? 4 : 3)); spec[f.key].forEach(c => taken.add(c)); }
    }
  }
  return spec;
}

// ------------------------------------------------------------------ 8. balance the panel
function periodKeyFn(rows, time) {
  const f = detectFrequency(rows, time);
  if (f === "A" || f === "Q" || f === "M") return {freq: f, key: v => { const p = parsePeriod(v); return p ? p.index : null; }, parse: s => { const p = parsePeriod(String(s).trim()); return p && p.freq === f ? p.index : (f === "A" && num(s) !== null ? num(s) : null); }};
  if (rows.every(r => isMissing(r[time]) || num(r[time]) !== null)) {
    const u = [...new Set(rows.map(r => num(r[time])).filter(v => v !== null))].sort((a, b) => a - b), d = u.slice(1).map((v, i) => v - u[i]).filter(x => x > 0), step = d.length ? Math.min(...d) : 1;
    return {freq: "N", step, key: v => num(v) === null ? null : Math.round(num(v) / step), parse: s => num(s) === null ? null : Math.round(num(s) / step)};
  }
  throw new Error("The time column " + time + " must hold years, quarters such as 2019Q1, months such as 2019-01 or numbers.");
}
function balancePanel(rows, o) {
  const id = o.id, time = o.time, vars = o.vars || [];
  if (!time) throw new Error("Choose the time column.");
  const pk = periodKeyFn(rows, time);
  const start = o.start === "" || o.start == null ? null : pk.parse(o.start), end = o.end === "" || o.end == null ? null : pk.parse(o.end);
  if (o.start && start === null) throw new Error("The start \"" + o.start + "\" does not match the time column.");
  if (o.end && end === null) throw new Error("The end \"" + o.end + "\" does not match the time column.");
  let kept = rows.filter(r => { const k = pk.key(r[time]); return k !== null && (start === null || k >= start) && (end === null || k <= end); });
  const windowDropped = rows.length - kept.length;
  const droppedEntities = [];
  if (o.dropIncomplete !== false && id) {
    const ok = r => vars.every(v => !isMissing(r[v]));
    const periods = new Set(kept.map(r => pk.key(r[time]))), have = new Map();
    for (const r of kept) { const e = String(r[id] ?? ""); if (!have.has(e)) have.set(e, new Set()); if (ok(r)) have.get(e).add(pk.key(r[time])); }
    const good = new Set([...have].filter(([, s]) => s.size === periods.size).map(([e]) => e));
    for (const e of have.keys()) if (!good.has(e)) droppedEntities.push(e);
    kept = kept.filter(r => good.has(String(r[id] ?? "")) && ok(r));
  } else if (vars.length) kept = kept.filter(r => vars.every(v => !isMissing(r[v])));
  if (!kept.length) throw new Error("No entity is complete over this window. Try a shorter window or fewer variables.");
  const periods = [...new Set(kept.map(r => pk.key(r[time])))].sort((a, b) => a - b);
  return {rows: kept, freq: pk.freq, startKey: start, endKey: end, report: {inputRows: rows.length, outputRows: kept.length, windowDropped, droppedEntities, entities: id ? new Set(kept.map(r => String(r[id]))).size : 1, periods: periods.length, first: kept.find(r => pk.key(r[time]) === periods[0])[time], last: kept.find(r => pk.key(r[time]) === periods[periods.length - 1])[time]}};
}

// ------------------------------------------------------------------ 9. dummy variables
function makeDummies(rows, o) {
  const cols = columnsOf(rows), used = new Set(cols), created = [], labels = {}, out = rows.map(r => ({...r})), meta = [];
  const valuesOf = c => { const seen = new Map(); for (const r of rows) { if (isMissing(r[c])) continue; const k = normKey(r[c]); if (!seen.has(k)) seen.set(k, r[c]); } return [...seen]; };
  const addDummy = (name, label, test, src) => { const nm = uniqueName(name, used); out.forEach((r, i) => { const t = test(rows[i]); r[nm] = t === null ? null : t ? 1 : 0; }); created.push(nm); labels[nm] = label; return nm; };
  if (o.kind === "categorical" || o.kind === "time" || o.kind === "entity") {
    const col = o.kind === "time" ? o.time : o.kind === "entity" ? o.id : o.col;
    if (!col || !cols.includes(col)) throw new Error(o.kind === "time" ? "Choose the time column above." : o.kind === "entity" ? "Choose the entity column above." : "Choose the column with categories.");
    let vals = valuesOf(col);
    if (o.kind === "time") { const pk = (() => { try { return periodKeyFn(rows, col); } catch (e) { return null; } })(); if (pk) vals.sort((a, b) => pk.key(a[1]) - pk.key(b[1])); }
    if (vals.length > 300) throw new Error(col + " has " + vals.length + " distinct values; that many dummies is not useful.");
    if (o.dropFirst) vals = vals.slice(1);
    const prefix = plainName(o.prefix || (o.kind === "time" ? "t" : col));
    for (const [k, v] of vals) { const nm = addDummy(plainName(prefix + "_" + String(v).trim()), "1 if " + col + " = " + String(v).trim(), r => isMissing(r[col]) ? null : normKey(r[col]) === k); meta.push({name: nm, key: k, value: v}); }
    return {rows: out, created, labels, meta, col, report: {created: created.length, reference: o.dropFirst ? String(valuesOf(col)[0][1]) : null}};
  }
  if (o.kind === "period") {
    if (!o.time) throw new Error("Choose the time column above.");
    const pk = periodKeyFn(rows, o.time), a = pk.parse(o.start), b = pk.parse(o.end === "" || o.end == null ? o.start : o.end);
    if (a === null || b === null) throw new Error("Enter the first and last period in the same format as " + o.time + " (for example 2008 or 2008Q3).");
    const nm = addDummy(plainName(o.name || "d_" + String(o.start).trim() + (o.end && o.end !== o.start ? "_" + String(o.end).trim() : "")), "1 from " + o.start + " to " + (o.end || o.start), r => { const k = pk.key(r[o.time]); return k === null ? null : k >= a && k <= b; });
    return {rows: out, created, labels, meta: [{name: nm, a, b, freq: pk.freq}], report: {created: 1, ones: out.filter(r => r[nm] === 1).length}};
  }
  if (o.kind === "interaction") {
    if (!o.a || !o.b || !cols.includes(o.a) || !cols.includes(o.b)) throw new Error("Choose the two variables to multiply.");
    const nm = uniqueName(plainName(o.name || o.a + "_x_" + o.b), used);
    out.forEach((r, i) => { const x = num(rows[i][o.a]), y = num(rows[i][o.b]); r[nm] = x === null || y === null ? null : x * y; });
    created.push(nm); labels[nm] = o.a + " × " + o.b;
    return {rows: out, created, labels, meta: [{name: nm}], report: {created: 1}};
  }
  throw new Error("Unknown dummy type.");
}

// ------------------------------------------------------------------ 10. filters and seasonal adjustment
function bandedSolveHP(y, lambda) {
  // (I + lambda D'D) tau = y with D the second-difference matrix; symmetric pentadiagonal, solved by banded Cholesky
  const n = y.length; if (n < 3) return y.slice();
  const d0 = new Array(n), d1 = new Array(n), d2 = new Array(n);
  for (let i = 0; i < n; i++) {
    const c = i === 0 || i === n - 1 ? 1 : i === 1 || i === n - 2 ? 5 : 6;
    d0[i] = 1 + lambda * (n === 3 && i === 1 ? 4 : c);
    d1[i] = i < n - 1 ? lambda * (i === 0 || i === n - 2 ? -2 : -4) : 0;
    d2[i] = i < n - 2 ? lambda : 0;
  }
  if (n === 3) { d1[0] = d1[1] = -2 * lambda; }
  // Cholesky of a band matrix with bandwidth 2
  const L0 = new Array(n), L1 = new Array(n).fill(0), L2 = new Array(n).fill(0);
  for (let i = 0; i < n; i++) {
    const a2 = i >= 2 ? d2[i - 2] / L0[i - 2] : 0; if (i >= 2) L2[i - 2] = a2;
    const a1 = i >= 1 ? (d1[i - 1] - (i >= 2 ? L2[i - 2] * L1[i - 2] * L0[i - 2] : 0)) / L0[i - 1] : 0; if (i >= 1) L1[i - 1] = a1;
    L0[i] = d0[i] - (i >= 1 ? a1 * a1 * L0[i - 1] : 0) - (i >= 2 ? a2 * a2 * L0[i - 2] : 0);
  }
  // LDL': forward, diagonal, backward
  const z = new Array(n);
  for (let i = 0; i < n; i++) z[i] = y[i] - (i >= 1 ? L1[i - 1] * z[i - 1] : 0) - (i >= 2 ? L2[i - 2] * z[i - 2] : 0);
  for (let i = 0; i < n; i++) z[i] /= L0[i];
  const x = new Array(n);
  for (let i = n - 1; i >= 0; i--) x[i] = z[i] - (i < n - 1 ? L1[i] * x[i + 1] : 0) - (i < n - 2 ? L2[i] * x[i + 2] : 0);
  return x;
}
function olsFit(X, y) {
  const k = X[0].length, XtX = Array.from({length: k}, () => new Array(k).fill(0)), Xty = new Array(k).fill(0);
  for (let i = 0; i < y.length; i++) for (let a = 0; a < k; a++) { Xty[a] += X[i][a] * y[i]; for (let b = 0; b < k; b++) XtX[a][b] += X[i][a] * X[i][b]; }
  // Gaussian elimination with partial pivoting
  const M = XtX.map((r, i) => r.concat([Xty[i]]));
  for (let c = 0; c < k; c++) { let p = c; for (let r = c + 1; r < k; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; if (Math.abs(M[p][c]) < 1e-12) return null; [M[c], M[p]] = [M[p], M[c]]; for (let r = 0; r < k; r++) if (r !== c) { const f = M[r][c] / M[c][c]; for (let j = c; j <= k; j++) M[r][j] -= f * M[c][j]; } }
  return M.map((r, i) => r[k] / r[i]);
}
const DEFAULT_LAMBDA = {A: 100, Q: 1600, M: 129600}, DEFAULT_HAM = {A: [2, 1], Q: [8, 4], M: [24, 12]};
function filterSeries(rows, o) {
  const id = o.id || "", time = o.time, vars = o.vars || [], method = o.method;
  if (!time) throw new Error("Choose the time column above.");
  if (!vars.length) throw new Error("Choose at least one variable.");
  if (duplicateKeys(rows, id, time)) throw new Error("There are repeated " + (id ? id + "-" : "") + time + " keys. Remove duplicates first.");
  const pk = periodKeyFn(rows, time), freq = pk.freq;
  const per = freq === "Q" ? 4 : freq === "M" ? 12 : null;
  if (method === "seasonal" && !per) throw new Error("Seasonal adjustment needs quarterly or monthly data.");
  const lambda = method === "hp" ? (o.lambda === "" || o.lambda == null ? DEFAULT_LAMBDA[freq] || 1600 : Number(o.lambda)) : null;
  const [h, p] = method === "hamilton" ? [parseInt(o.h, 10) || (DEFAULT_HAM[freq] || [2, 1])[0], parseInt(o.p, 10) || (DEFAULT_HAM[freq] || [2, 1])[1]] : [0, 0];
  const out = rows.map(r => ({...r})), used = new Set(columnsOf(rows)), created = [], labels = {}, notes = [], names = {};
  const groups = new Map(); rows.forEach((r, i) => { const e = id ? String(r[id] ?? "") : "__all__"; const k = pk.key(r[time]); if (k === null) return; if (!groups.has(e)) groups.set(e, []); groups.get(e).push({i, k}); });
  for (const g of groups.values()) g.sort((a, b) => a.k - b.k);
  for (const v of vars) {
    const mk = (base, label) => { const nm = uniqueName(base, used); created.push(nm); labels[nm] = label; out.forEach(r => r[nm] = null); return nm; };
    let n1, n2;
    if (method === "hp") { n1 = mk("hp_trend_" + v, "Hodrick-Prescott trend of " + v + " (lambda " + lambda + ")"); n2 = mk("hp_cycle_" + v, "Hodrick-Prescott cycle of " + v + " (lambda " + lambda + ")"); }
    else if (method === "hamilton") { n1 = mk("ham_trend_" + v, "Hamilton (2018) trend of " + v + " (h = " + h + ", p = " + p + ")"); n2 = mk("ham_cycle_" + v, "Hamilton (2018) cycle of " + v + " (h = " + h + ", p = " + p + ")"); }
    else { n1 = mk("sa_" + v, "Seasonally adjusted " + v + " (classical " + (o.mode === "multiplicative" ? "multiplicative" : "additive") + " decomposition)"); n2 = mk("seas_" + v, "Seasonal component of " + v + (o.mode === "multiplicative" ? " (factor)" : "")); }
    names[v] = [n1, n2];
    const skipped = [];
    for (const [e, g] of groups) {
      // longest stretch is not guessed: the whole entity series must be consecutive and complete
      const ys = g.map(x => num(rows[x.i][v]));
      const consecutive = g.every((x, j) => j === 0 || x.k - g[j - 1].k === 1);
      if (!consecutive || ys.some(y => y === null)) { skipped.push(e === "__all__" ? "the series" : e); continue; }
      const n = ys.length;
      if (method === "hp") {
        if (n < 4) { skipped.push(e); continue; }
        const tau = bandedSolveHP(ys, lambda); g.forEach((x, j) => { out[x.i][n1] = tau[j]; out[x.i][n2] = ys[j] - tau[j]; });
      } else if (method === "hamilton") {
        const X = [], Y = [], at = [];
        for (let t = p - 1; t + h < n; t++) { const row = [1]; for (let j = 0; j < p; j++) row.push(ys[t - j]); X.push(row); Y.push(ys[t + h]); at.push(t + h); }
        if (Y.length <= p + 1) { skipped.push(e); continue; }
        const b = olsFit(X, Y); if (!b) { skipped.push(e); continue; }
        at.forEach((t, j) => { const fit = X[j].reduce((s, x, q) => s + x * b[q], 0); out[g[t].i][n1] = fit; out[g[t].i][n2] = ys[t] - fit; });
      } else {
        if (n < 2 * per) { skipped.push(e); continue; }
        const mult = o.mode === "multiplicative";
        if (mult && ys.some(y => y <= 0)) { skipped.push(e); continue; }
        const trend = new Array(n).fill(null), half = per / 2;
        for (let t = half; t < n - half; t++) { let s = 0.5 * ys[t - half] + 0.5 * ys[t + half]; for (let j = -half + 1; j < half; j++) s += ys[t + j]; trend[t] = s / per; }
        const det = ys.map((y, t) => trend[t] === null ? null : mult ? y / trend[t] : y - trend[t]);
        const avg = new Array(per).fill(0).map((_, pos) => { const a = det.filter((x, t) => x !== null && t % per === pos); return a.reduce((s, x) => s + x, 0) / a.length; });
        const m = avg.reduce((s, x) => s + x, 0) / per, seas = avg.map(x => mult ? x / m : x - m);
        g.forEach((x, t) => { const s = seas[t % per]; out[x.i][n2] = s; out[x.i][n1] = mult ? ys[t] / s : ys[t] - s; });
      }
    }
    if (skipped.length) notes.push(v + ": left missing for " + skipped.slice(0, 8).join(", ") + (skipped.length > 8 ? " and " + (skipped.length - 8) + " more" : "") + " because the series has gaps, missing values or too few periods.");
  }
  return {rows: out, created, labels, notes, names, freq, lambda, h, p};
}

// ------------------------------------------------------------------ 11. rebase and convert units
function rebaseConvert(rows, o) {
  const id = o.id || "", vars = o.vars || [], cols = columnsOf(rows), used = new Set(cols), out = rows.map(r => ({...r})), created = [], labels = {}, notes = [], made = [];
  if (!vars.length) throw new Error("Choose at least one variable.");
  if (o.op === "rebase") {
    if (!o.time) throw new Error("Choose the time column above.");
    const base = String(o.base ?? "").trim(); if (!base) throw new Error("Enter the base period, for example 2015 or 2015Q1.");
    const pBase = parsePeriod(base), f = detectFrequency(rows, o.time);
    const inBase = r => { const p = parsePeriod(r[o.time]); if (!p || !pBase) return String(r[o.time]).trim() === base; if (pBase.freq === "A") return p.y === pBase.y; return p.freq === pBase.freq && p.index === pBase.index; };
    if (pBase && pBase.freq !== "A" && f !== pBase.freq) throw new Error("The base " + base + " does not match the frequency of " + o.time + ".");
    const target = Number(o.target ?? 100) || 100;
    for (const v of vars) {
      const nm = uniqueName(plainName(v + "_base" + base.replace(/[^0-9A-Za-z]/g, "")), used), sums = new Map();
      rows.forEach(r => { if (!inBase(r)) return; const x = num(r[v]); if (x === null) return; const e = id ? String(r[id] ?? "") : "__all__"; const s = sums.get(e) || [0, 0]; s[0] += x; s[1]++; sums.set(e, s); });
      let missingBase = 0;
      out.forEach((r, i) => { const e = id ? String(rows[i][id] ?? "") : "__all__", s = sums.get(e), x = num(rows[i][v]); const b = s ? s[0] / s[1] : null; if (!b) missingBase++; r[nm] = x === null || !b ? null : x / b * target; });
      created.push(nm); made.push({name: nm, v}); labels[nm] = v + " rebased to " + base + " = " + target + (pBase && pBase.freq === "A" && f !== "A" ? " (average of " + base + ")" : "");
      if (missingBase) notes.push(nm + ": " + missingBase + " rows have no value in " + base + " for their entity and were left missing.");
    }
    const span = {A: 1, Q: 4, M: 12}[f], range = !pBase || !span ? null : pBase.freq === "A" ? [pBase.y * span, pBase.y * span + span - 1] : [pBase.index, pBase.index];
    return {rows: out, created, labels, notes, made, target, range};
  }
  if (o.op === "convert") {
    if (!o.rate || !cols.includes(o.rate)) throw new Error("Choose the column with the exchange rate or conversion factor.");
    const suffix = plainName(o.suffix || "conv");
    for (const v of vars) {
      const nm = uniqueName(v + "_" + suffix, used), rate = rows.map(r => num(r[o.rate]));
      out.forEach((r, i) => { const x = num(rows[i][v]), k = rate[i]; r[nm] = x === null || k === null || (o.how === "divide" && k === 0) ? null : o.how === "divide" ? x / k : x * k; });
      created.push(nm); made.push({name: nm, v}); labels[nm] = v + (o.how === "divide" ? " divided by " : " multiplied by ") + o.rate;
    }
    return {rows: out, created, labels, notes, made};
  }
  if (o.op === "scale") {
    const factor = Number(o.factor); if (!Number.isFinite(factor) || factor === 0) throw new Error("Enter a non-zero number to multiply by, for example 0.001 for thousands to millions.");
    const suffix = plainName(o.suffix || "scaled");
    for (const v of vars) { const nm = uniqueName(v + "_" + suffix, used); out.forEach((r, i) => { const x = num(rows[i][v]); r[nm] = x === null ? null : x * factor; }); created.push(nm); made.push({name: nm, v}); labels[nm] = v + " × " + factor; }
    return {rows: out, created, labels, notes, made};
  }
  throw new Error("Unknown operation.");
}

const api = {isMissing, num, columnsOf, plainName, parsePeriod, formatPeriod, timeIndex, transform, transformName, merge, reshapeLong, reshapeWide, parseWideName,
  detectFrequency, convertFrequency, fillGaps, balancePanel, makeDummies, filterSeries, rebaseConvert, bandedSolveHP, normKey, countryToISO3, addISO3, codebook, codebookCSV, suggestSpec, normCountry, ISO_COUNT: () => isoIndex().codes.size};
if (typeof module !== "undefined" && module.exports) module.exports = api; else root.OESShape = api;
})(typeof self !== "undefined" ? self : this);
