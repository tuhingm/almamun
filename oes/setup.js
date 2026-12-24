/* Designed and implemented by Dr Tuhin Al Mamun.
   OES model set-up: makes choosing variables and settings easier. It dresses the fields that index.html draws (search, facts about
   each variable, order, roles, quick transformations, what is still missing) and leaves the fields themselves, so the specification
   sent to the engine is read exactly as before. */
(() => {
"use strict";
const $ = id => document.getElementById(id), O = window.OES, esc = O.esc, q = (s, el = document) => [...el.querySelectorAll(s)];
const list = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1];
const ROLE = {y: "dependent", outcome: "outcome", unit: "unit column", time: "time column"};
const ORDER = /\border\b|policy variable last|the first is tested/i;      // lists where the order of the variables matters
const TECH = /replication|draws|\bseed\b|burn-in|iterations|chains|grid|trimming|\bfolds\b|repetitions|bandwidth|trees|leaf|learning rate|maximum depth|penalty|lambda|prior|simulation|particles|quadrature|decay|half-cauchy|minimum window|welch|permutations|resamples|block length|minimum share|minimum regime|smoothness|random splits|\bg-prior|enumerate|collapse instruments|weights get|signal-to-noise ratio lambda|volatility of volatility|starting values|kQ/i;

// ---------------------------------------------------------------- facts about the columns
let cache = {text: null, facts: {}, body: null};
function facts() {
  const d = O.data; if (!d) return {};
  if (cache.text === d.text) return cache.facts;
  cache = {text: d.text, facts: {}, body: null}; if (d.text.length > 12e6) return cache.facts;
  try {
    const p = O.parse(d.text); cache.body = p.body; cache.cols = p.cols;
    p.cols.forEach((c, j) => {
      const seen = new Set(); let n = 0, sum = 0, lo = Infinity, hi = -Infinity, num = true;
      for (const r of p.body) { const v = (r[j] || "").trim(); if (v === "") continue; n++; seen.add(v); const x = +v; if (!isFinite(x)) num = false; else { sum += x; if (x < lo) lo = x; if (x > hi) hi = x; } }
      cache.facts[c] = {n, miss: p.body.length - n, num: num && n > 0, distinct: seen.size, mean: sum / n, lo, hi, binary: num && seen.size === 2 && lo === 0 && hi === 1, first: (p.body[0] || [])[j], last: (p.body[p.body.length - 1] || [])[j]};
    });
  } catch (e) { /* the page already reports files it cannot read */ }
  return cache.facts;
}
const n3 = v => Number.isInteger(v) && Math.abs(v) < 1e7 ? String(v) : O.num(+v.toPrecision(3)), many = v => v.toLocaleString("en-US");
function fact(name, short, role) {
  const f = facts()[name]; if (!f) return O.data && !O.data.cols.includes(name) ? "created" : "";
  if (!f.n) return "empty column";
  const miss = f.miss ? `, ${f.miss} missing` : "";
  if (role === "unit") return `${many(f.distinct)} different units${miss}`;
  if (role === "time") return `${f.num ? `${n3(f.lo)} to ${n3(f.hi)}` : `${f.first} to ${f.last}`}, ${many(f.distinct)} different dates${miss}`;
  if (!f.num) return (f.distinct < 60 ? `text, ${f.distinct} different` : "text or date") + miss;
  if (f.distinct === 1) return "constant" + miss;
  if (f.binary) return `0/1, ${Math.round(f.mean * 100)}% ones` + miss;
  return (short ? `${n3(f.lo)} to ${n3(f.hi)}` : `${n3(f.lo)} to ${n3(f.hi)}, mean ${n3(f.mean)}`) + miss;
}

// ---------------------------------------------------------------- the fields
const field = k => O.model.fields.find(f => f.key === k), short = s => s.replace(/\s*\([^)]*\)/g, "").trim();
const roles = () => Object.fromEntries(q("#fields select[data-t=col]").filter(s => ROLE[s.dataset.k] && s.value).map(s => [s.value, s.dataset.k]));
const picked = box => q("input:checked", box).map(i => i.value);
function overlapOK(box) {         // a few models list the same column twice on purpose
  const sp = O.model.example.spec || {}, v = [].concat(sp[box.dataset.k] || []); return Object.keys(ROLE).some(k => sp[k] && v.includes(sp[k]));
}
function blockRoles() {           // a column cannot be both the dependent variable (or the unit or time column) and a regressor
  const r = roles();
  q("#fields .checks").forEach(box => {
    if (overlapOK(box)) return;
    q("label", box).forEach(l => { const i = l.querySelector("input"), k = r[i.value]; if (k && i.checked) i.checked = false; i.disabled = !!k; l.classList.toggle("off", !!k); l.querySelector("small").textContent = k ? ROLE[k] : fact(i.value, true); });
  });
}
function toEnd(input) {           // variables are listed in the order they are chosen
  const box = input.closest(".checks"), on = q("input:checked", box).filter(i => i !== input), l = input.closest("label");
  if (!input.checked) { box.append(l); return; }
  if (on.length) on[on.length - 1].closest("label").after(l); else box.prepend(l);
}
function count(box) {
  const wrap = box.closest(".field"), v = picked(box); wrap.querySelector(".cnt").textContent = v.length ? `${v.length} chosen` : "none chosen";
  const row = wrap.querySelector(".ordered"); if (!row) return;
  row.hidden = v.length < 2;
  row.innerHTML = `<span class="hint">Order used by the model:</span><ol>${v.map((c, i) => `<li>${esc(c)}<button type="button" data-mv="-1" data-c="${esc(c)}" aria-label="Move ${esc(c)} earlier" ${i ? "" : "disabled"}>←</button><button type="button" data-mv="1" data-c="${esc(c)}" aria-label="Move ${esc(c)} later" ${i < v.length - 1 ? "" : "disabled"}>→</button></li>`).join("")}</ol>`;
  q("[data-mv]", row).forEach(b => b.onclick = () => {
    const on = q("input:checked", box).map(i => i.closest("label")), at = on.findIndex(l => l.querySelector("input").value === b.dataset.c), to = at + +b.dataset.mv; if (!on[to]) return;
    b.dataset.mv > 0 ? on[to].after(on[at]) : on[to].before(on[at]); count(box); ready();
    const same = q("[data-mv]", row).find(x => x.dataset.c === b.dataset.c && x.dataset.mv === b.dataset.mv); (same && !same.disabled ? same : q("[data-mv]", row).find(x => x.dataset.c === b.dataset.c && !x.disabled)).focus();
  });
}
function dressList(box) {
  const wrap = box.closest(".field"), head = wrap.querySelector(".l"), f = field(box.dataset.k), names = q("input", box).map(i => i.value), data = O.data ? O.data.cols : [];
  box.setAttribute("role", "group"); box.setAttribute("aria-label", f.label);
  q("label", box).forEach(l => { const i = l.querySelector("input"), at = data.indexOf(i.value); l.style.order = at < 0 ? data.length + names.indexOf(i.value) : at; l.title = i.value; const t = document.createElement("span"); t.className = "vn"; t.innerHTML = `<b>${esc(i.value)}</b><small></small>`; l.replaceChildren(i, t); });
  head.insertAdjacentHTML("beforeend", `<span class="cnt" aria-live="polite"></span>`);
  if (names.length > 10) {
    head.insertAdjacentHTML("afterend", `<input type="search" class="vfind" placeholder="Find among ${names.length} variables" aria-label="Find a variable for ${esc(f.label)}">`);
    wrap.querySelector(".vfind").oninput = e => { const s = e.target.value.trim().toLowerCase(); q("label", box).forEach(l => l.hidden = !!s && !l.querySelector("input").value.toLowerCase().includes(s)); };
  }
  if (ORDER.test(f.label)) { box.insertAdjacentHTML("afterend", `<div class="ordered" hidden></div>`); }
  if (O.model.division !== "statistics") {
    wrap.insertAdjacentHTML("beforeend", `<details class="mk"><summary>Add a lag, log or difference</summary><div><select aria-label="Transformation"><option value="log">Log of</option><option value="diff">First difference of</option><option value="growth">Growth rate (%) of</option><option value="lag">Lag 1 of</option></select><select aria-label="Variable">${data.filter((c, j) => O.data.numeric[j]).map(c => `<option>${esc(c)}</option>`).join("")}</select><button type="button" class="btn2">Add</button></div></details>`);
    wrap.querySelector(".mk button").onclick = () => {
      const [k, v] = q(".mk select", wrap).map(s => s.value), sp = O.state().spec, op = {op: k, vars: [v]}; if (k === "lag") op.lags = [1];
      const f0 = facts()[v]; if ((k === "log" || k === "growth") && f0 && f0.lo <= 0) return say(wrap, `${v} has values of zero or below, so ${k === "log" ? "its log" : "a growth rate"} is not defined for every row. Choose a difference instead.`);
      if (k !== "log") { const u = sp.unit || $("op-unit").value, t = sp.time || $("op-time").value; if (!t) return say(wrap, "Choose the time column first, so that the rows can be put in order."); op.time = t; if (u) op.unit = u; }
      O.addOp(op, box.dataset.k); const again = q(".mk", $("f-" + box.dataset.k).closest(".field"))[0]; again.open = true; again.querySelector("summary").focus({preventScroll: true});
    };
  }
  box.onchange = e => { toEnd(e.target); e.target.focus({preventScroll: true}); count(box); ready(); };
  q("[data-all],[data-none]", wrap).forEach(b => b.addEventListener("click", () => { if (b.dataset.all) q("label", box).forEach(l => { const i = l.querySelector("input"); if (i.disabled || l.hidden) i.checked = false; }); count(box); ready(); }));
}
const say = (wrap, text) => { let p = wrap.querySelector(".mkmsg"); if (!p) { wrap.insertAdjacentHTML("beforeend", `<p class="mkmsg" role="alert"></p>`); p = wrap.querySelector(".mkmsg"); } p.textContent = text; };
function dressSelect(s) {
  s.insertAdjacentHTML("afterend", `<small class="fact"></small>`);
  const show = () => { s.nextElementSibling.textContent = s.value ? fact(s.value, false, s.dataset.k) : ""; }; show();
  s.addEventListener("change", () => { show(); blockRoles(); q("#fields .checks").forEach(count); ready(); });
}
function fold() {                 // computational settings go into one panel; every setting that defines the model stays in view
  const box = $("fields"), tech = O.model.fields.filter(f => ["num", "select", "str"].includes(f.type) && !f.required && TECH.test(f.label)); if (tech.length < 2) return;
  const d = document.createElement("details"); d.className = "rx more"; d.innerHTML = `<summary>More settings (${tech.length}) <small></small></summary><div class="grid2"></div>`;
  tech.forEach(f => d.lastElementChild.append($("f-" + f.key).closest(".field"))); box.append(d);
  const tell = () => { const ch = tech.filter(f => String($("f-" + f.key).value) !== String(f.default ?? (f.options ? f.options[0][0] : ""))).length; d.querySelector("small").textContent = ch ? `${ch} changed from the default` : "defaults are filled in"; };
  tell(); d.addEventListener("change", tell);
}

// ---------------------------------------------------------------- ready to estimate, or what is missing
const bar = document.createElement("div"); bar.id = "ready"; bar.setAttribute("role", "status"); $("fields").after(bar);
function warnings(sp) {
  const F = facts(), out = [], one = k => typeof sp[k] === "string" && F[sp[k]];
  if (one("y") && !F[sp.y].num && O.model.division !== "statistics") out.push(`${sp.y} holds text. The dependent variable is normally a number.`);
  O.model.fields.forEach(f => { const v = sp[f.key];
    if (f.type === "col" && typeof v === "string" && F[v] && /0\/1|dummy|binary/i.test(f.label) && !/continuous|\bor\b|trials|count/i.test(f.label) && F[v].num && F[v].distinct > 2) out.push(`${short(f.label)} is expected to be 0 or 1, but ${v} has ${F[v].distinct > 59 ? "many" : F[v].distinct} different values.`);
    if (f.type === "cols") [].concat(v || []).forEach(c => { if (F[c] && F[c].n && F[c].distinct === 1) out.push(`${c} never changes, so its effect cannot be estimated.`); }); });
  const used = O.model.fields.flatMap(f => f.type === "col" || f.type === "cols" ? [].concat(sp[f.key] || []) : []).filter(c => F[c]), rows = O.data ? O.data.n : 0;
  if (!/^(mfbvar|dfm_nowcast|midas|garch_midas|heckman|leebounds)$/.test(O.model.id)) used.filter((c, i) => used.indexOf(c) === i && F[c].miss > rows * 0.2).forEach(c => out.push(`${c} is missing in ${Math.round(F[c].miss / rows * 100)}% of the rows.`));
  if (sp.unit && sp.time && cache.body && ["Panel data", "Panel"].some(g => (O.model.group || "").startsWith(g))) {
    const a = cache.cols.indexOf(sp.unit), b = cache.cols.indexOf(sp.time), seen = new Set(); let dup = 0; if (a >= 0 && b >= 0) for (const r of cache.body) { const k = r[a] + "\u0001" + r[b]; seen.has(k) ? dup++ : seen.add(k); }
    if (dup) out.push(`${dup.toLocaleString("en-US")} rows repeat the same ${sp.unit} and ${sp.time}. Check that these are the right unit and time columns.`);
  }
  return out;
}
function ready() {
  const m = O.model; if (!m || (!O.data && !m.nodata) || !$("fields").children.length) { bar.innerHTML = ""; return; }
  const sp = O.state().spec, miss = m.fields.filter(f => f.required && (sp[f.key] === undefined || sp[f.key] === "")), cols = m.fields.filter(f => f.type === "col" || f.type === "cols");
  q("#fields .field.need").forEach(x => x.classList.remove("need"));
  if (miss.length) {
    bar.className = "todo"; bar.innerHTML = `<b>Still to choose</b><span>${miss.map(f => `<button type="button" data-go="${f.key}">${esc(short(f.label))}</button>`).join("")}</span>`;
    q("[data-go]", bar).forEach(b => b.onclick = () => go(b.dataset.go)); return;
  }
  const parts = cols.filter(f => [].concat(sp[f.key] || []).length).map(f => { const v = [].concat(sp[f.key]); return `<div><dt>${esc(short(f.label))}</dt><dd>${esc(v.length > 8 ? `${v.slice(0, 7).join(", ")} and ${v.length - 7} more` : list(v))}</dd></div>`; });
  const w = warnings(sp); let rows = "";
  if (cache.body && O.data && !(O.state().ops || []).length) { const js = cols.filter(f => f.required || f.key !== "alt_transition").flatMap(f => [].concat(sp[f.key] || [])).map(c => cache.cols.indexOf(c)).filter(j => j >= 0); rows = `${cache.body.filter(r => js.every(j => (r[j] || "").trim() !== "")).length.toLocaleString("en-US")} of ${cache.body.length.toLocaleString("en-US")} rows have all of these variables.`; }
  if (/^Please fill in/.test($("err").textContent)) $("err").hidden = true;
  bar.className = w.length ? "ok warn" : "ok"; bar.innerHTML = `<b>Ready to estimate</b>${parts.length ? `<dl>${parts.join("")}</dl>` : ""}${rows ? `<p>${rows}</p>` : ""}${w.slice(0, 4).map(x => `<p class="w">${esc(x)}</p>`).join("")}`;
}
function go(key) {
  const el = $("f-" + key), wrap = el.closest(".field"), d = wrap.closest("details"); if (d) d.open = true; wrap.classList.add("need");
  wrap.scrollIntoView({behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth", block: "center"}); (el.matches("select,input,textarea") ? el : wrap.querySelector(".vfind") || el.querySelector("input:not(:disabled)") || el).focus({preventScroll: true});
}

function dress() {
  if (!O.model || !$("fields").children.length) { ready(); return; }
  q("#fields .checks").forEach(dressList); q("#fields select[data-t=col]").forEach(dressSelect);
  q("#fields [data-t=num],#fields [data-t=str]").forEach(i => { const f = field(i.dataset.k); if (/blank = /i.test(f.label)) { i.placeholder = /blank = ([^;)]+)/i.exec(f.label)[1]; } });
  blockRoles(); q("#fields .checks").forEach(count); fold(); ready();
}
$("fields").addEventListener("input", e => { if (e.target.matches("[data-t=num],[data-t=str],[data-t=text]")) ready(); });
document.addEventListener("oes:fields", dress);
document.addEventListener("oes:missing", () => { const b = bar.querySelector("[data-go]"); if (b) go(b.dataset.go); });

// ---------------------------------------------------------------- step 3: the form opens when it is wanted
const ops = $("s-ops").querySelector(".opform"), open = document.createElement("button"); open.type = "button"; open.className = "btn2"; open.id = "op-open"; open.setAttribute("aria-expanded", "false"); open.textContent = "Create variables or restrict the sample";
ops.before(open); ops.hidden = true;
open.onclick = () => { ops.hidden = !ops.hidden; open.setAttribute("aria-expanded", String(!ops.hidden)); open.textContent = ops.hidden ? "Create variables or restrict the sample" : "Close"; };
const opFacts = () => q("#op-vars label").forEach(l => { if (l.querySelector("small")) return; const i = l.querySelector("input"), t = document.createElement("span"); t.className = "vn"; t.innerHTML = `<b>${esc(i.value)}</b><small>${esc(fact(i.value, true))}</small>`; l.replaceChildren(i, t); });
new MutationObserver(opFacts).observe($("op-vars"), {childList: true}); opFacts();
dress();
})();
