/* Designed and implemented by Dr Tuhin Al Mamun.
   The step bar and the first buttons of the DSGE Model Maker (oes/model-maker.html). The forms are in designer-page.js, agents-page.js and
   lab.js. */
(() => {
"use strict";
const L = window.DSGELab, $ = id => document.getElementById(id), bar = $("steps"), B = [...bar.querySelectorAll("[data-s]")], FORMS = {designer: ["dz-solve", "dz-tabs", "[data-tab=eq]"], agents: ["ag-solve", "ag-tabs", "[data-ag=eq]"], builder: ["run", "b-check"]};
const calm = matchMedia("(prefers-reduced-motion: reduce)"), to = (el, block = "start") => { if (el) el.scrollIntoView({behavior: calm.matches ? "instant" : "smooth", block}); };
const form = () => Object.keys(FORMS).find(id => $(id).style.display === "block"), solved = () => { const j = L.last(); return !!j && $("results").style.display === "block" && j.mod === L.mod(); };
function mark(n) { B.forEach(b => { const k = +b.dataset.s; b.classList.toggle("done", k < n); if (k === n) { b.setAttribute("aria-current", "step"); bar.scrollLeft = b.offsetLeft - (bar.clientWidth - b.offsetWidth) / 2; } else b.removeAttribute("aria-current"); }); }
async function go(n) {
  const f = form();
  if (n === 1) { mark(1); to(f ? $(f) : $("s-model")); return; }
  if (n === 2) { mark(2); if (!f) { to($("s-edit")); return; } const tab = FORMS[f][2] && $(f).querySelector(FORMS[f][2]); if (tab) tab.click(); to($(FORMS[f][1])); return; }
  if (!solved()) { const b = $(f ? FORMS[f][0] : "run"); if (b.disabled) { to(b, "center"); return; } await L.run(); if (!solved()) return; }
  mark(n); if (n === 3) { to($("results")); return; }
  if (n === 4) { const e = $("ef"); if (e) e.open = true; to(e || $("results")); return; }
  to($("rep-bar"));
}
B.forEach(b => { b.onclick = () => go(+b.dataset.s); });
document.querySelectorAll("[data-go]").forEach(a => { a.onclick = e => { e.preventDefault(); L.choose(a.dataset.go); mark(1); }; });
const before = L.onResult; L.onResult = j => { if (before) before(j); if (j.ok) mark(3); };
["designer", "agents", "builder"].forEach(id => $(id).addEventListener("input", () => { if (!solved()) mark(1); }));
// the step bar stays below the header of the site, when that one stays in view
const head = document.querySelector(".site-header"), under = () => document.documentElement.style.setProperty("--under", head && getComputedStyle(head).position === "sticky" ? head.offsetHeight + "px" : "0px"); under(); addEventListener("resize", under);
mark(1);
})();
