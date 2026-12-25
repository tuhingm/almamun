// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* Designed and implemented by Dr Tuhin Al Mamun.
   The same downloads for every model of the DSGE Lab and the HANK Lab: Word, PDF, LaTeX, Excel, charts, the program file and everything in one folder.
   A report is {title, author, blocks} for report.js; equations carry their TeX in lines. */
(function () {
"use strict";
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"), DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document", XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", M = window.OESModelMath;
const give = (data, name, type = "text/plain") => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
const WRITER = new URL("../report.js?v=20261226a", document.currentScript.src).href; let writer = null; const word = () => window.OESReport ? Promise.resolve() : writer = writer || new Promise((ok, no) => { const s = document.createElement("script"); s.src = WRITER; s.onload = ok; s.onerror = () => { writer = null; no(new Error("The file writer could not be downloaded.")); }; document.head.append(s); });
const FORMATS = [["docx", "Word"], ["pdf", "PDF"], ["tex", "LaTeX"], ["xlsx", "Tables (Excel)"], ["fig", "Charts (PNG and SVG)"]];
const PRINT = `@page{margin:2.2cm}body{max-width:17cm;margin:auto;font:11.5pt/1.5 "Times New Roman",Times,serif;color:#000}h1{font-size:18pt;text-align:center;margin:0 0 6pt}.by{text-align:center;margin:0 0 4pt}h2{font-size:14pt;margin:18pt 0 6pt}h3{font-size:12pt;margin:14pt 0 4pt}h2,h3,.cap{break-after:avoid}.eq{display:flex;align-items:center;gap:12pt;break-inside:avoid;margin:7pt 0}.eq>span:first-child{flex:1;min-width:0}table{border-collapse:collapse;width:100%;font-size:10pt}td,th{border:.5pt solid #000;padding:2pt 5pt;text-align:left}tr,figure{break-inside:avoid}figure{margin:12pt 0;text-align:center}figure img{max-width:100%}figcaption,.cap{font-size:10.5pt;margin:8pt 0 4pt}pre{font-size:8.5pt;white-space:pre-wrap}.nt{font-size:9.5pt}.ref{padding-left:18pt;text-indent:-18pt}`;
function toPrint(w, doc, figs) {
  const pic = b => figs[b.index] ? `<img alt="" src="data:image/svg+xml;charset=utf-8,${encodeURIComponent(figs[b.index].svg)}">` : ""; w.document.open(); w.document.write(`<!doctype html><meta charset="utf-8"><title>${esc(doc.title)}</title><style>${PRINT}</style>${OESReport.html(doc, pic)}`); w.document.close();
  setTimeout(() => { w.document.querySelectorAll(".eq>span:first-child").forEach(d => { const m = d.firstElementChild, r = m ? d.clientWidth / Math.max(m.scrollWidth, m.getBoundingClientRect().width, 1) : 1; if (r < 1) m.style.fontSize = Math.max(0.5, r * 0.98) + "em"; }); w.focus(); w.print(); }, 500);
}
// every table of the report on its own sheet; numbers stay numbers
const cell = v => { const t = String(v ?? "").replace(/−/g, "-").replace(/\u2009|,(?=\d{3}\b)/g, ""); return t !== "" && isFinite(t) ? +t : v === "–" ? "" : typeof v === "object" ? String(v ?? "") : v; }, tables = doc => doc.blocks.filter(b => b.k === "table").map(b => [`${b.n} ${b.title}`, [b.columns, ...b.rows.map(r => r.map(cell))]]);
/* columns [[name, values], …] as one sheet with the period in front */
const series = (name, first, cols, from = 0) => cols.length ? [[name, [[first, ...cols.map(c => c[0])], ...Array.from({ length: Math.max(...cols.map(c => c[1].length)) }, (_, i) => [i + from, ...cols.map(c => c[1][i] ?? "")])]]] : [];
const ready = b => b.k === "eq" && b.lines ? { ...b, tokens: b.tokens || [], omml: b.omml || b.lines.map(l => M.omml(M.nodes(l))), mathml: b.mathml || M.math(b.lines) } : b;
/* o: {build: async () => [doc, figs], name: () => text, sheets: () => [[name, rows], …], file: {label, name: () => file name, text: async () => text}, about: what it is}, skip: [formats without a button], extra: () => [[file name, bytes], …] for the folder} */
function mount(el, o) {
  const buttons = [...FORMATS.filter(([k]) => !(o.skip || []).includes(k)), ...(o.file ? [["file", o.file.label]] : []), ["zip", "Everything (.zip)"]]; el.innerHTML = `<div class="bar">${buttons.map(([k, t]) => `<button class="btn2" data-rep="${k}" type="button">${esc(t)}</button>`).join("")}</div><p class="hint" role="status"></p>`; const msg = el.lastElementChild;
  const latex = (d, g) => [["paper.tex", OESReport.tex(d, g)], ...d.blocks.filter(b => b.k === "fig").map(b => [`figures/figure${b.n}.png`, g[b.index].png])], charts = (d, g) => d.blocks.filter(b => b.k === "fig" && g[b.index]).flatMap(b => [[`figure${b.n}.png`, g[b.index].png], [`figure${b.n}.svg`, g[b.index].svg]]);
  const readme = n => [n, "", `Written by Open Econometric Systems (Dr Tuhin Al Mamun), ${location.origin}${location.pathname}`, "", ...(o.file ? [`${o.file.name()}    ${o.file.about}`] : []), `${n}.docx    the model and its results, with equations that Word can edit`, `${n}.xlsx    all tables, and the series behind the charts`, "latex/    the same text for LaTeX; compile paper.tex", "charts/    every figure as PNG and SVG", ""].join("\r\n");
  el.querySelectorAll("[data-rep]").forEach(b => b.onclick = async () => {
    const k = b.dataset.rep, n = o.name(); let w = null; if (k === "pdf") { w = window.open("", "_blank"); if (!w) { msg.textContent = "The browser blocked the new window. Allow pop-ups for this page and try again."; return; } w.document.write("<p>Writing the report…</p>"); }
    msg.textContent = "Writing the files…"; b.disabled = true;
    try {
      if (k === "file") give(await o.file.text(), o.file.name());
      else {
        await word(); const [d0, g] = await o.build(), d = { ...d0, blocks: d0.blocks.map(ready) }, Z = OESReport.zip, excel = () => OESModEquations.xlsx([...tables(d), ...(o.sheets ? o.sheets() : [])], Z);
        if (k === "docx") give(OESReport.docx(d, g), n + ".docx", DOCX); else if (k === "pdf") toPrint(w, d, g); else if (k === "tex") give(Z(latex(d, g)), n + "_latex.zip", "application/zip"); else if (k === "xlsx") give(excel(), n + ".xlsx", XLSX);
        else if (k === "fig") { const c = charts(d, g); if (!c.length) throw new Error("This run has no charts."); give(Z(c), n + "_charts.zip", "application/zip"); }
        else give(Z([[`${n}/README.txt`, readme(n)], ...(o.file ? [[`${n}/${o.file.name()}`, await o.file.text()]] : []), ...(o.extra ? o.extra() : []).map(([f, x]) => [`${n}/${f}`, x]), [`${n}/${n}.docx`, OESReport.docx(d, g)], [`${n}/${n}.xlsx`, excel()], ...latex(d, g).map(([f, x]) => [`${n}/latex/${f}`, x]), ...charts(d, g).map(([f, x]) => [`${n}/charts/${f}`, x])]), n + ".zip", "application/zip");
      }
      msg.textContent = k === "pdf" ? "In the new window choose Save as PDF." : "";
    } catch (x) { if (w) w.close(); msg.textContent = x.message || "The files could not be written."; }
    b.disabled = false;
  });
}
/* a CSV file with names in the first row as a program file with one vector for each series: Dynare reads it in MATLAB and in Octave without a package */
function vectors(csv, about) { const L = csv.trim().split(/\r?\n/).map(r => r.split(",").map(c => c.trim().replace(/^"|"$/g, ""))), num = c => c === "" || !isFinite(+c) ? "NaN" : c; return `% ${about}\n` + L[0].map((h, i) => [h, i]).filter(([h, i]) => /^[A-Za-z]\w*$/.test(h) && L.slice(1).some(r => r[i] !== "" && isFinite(+r[i]))).map(([h, i]) => `${h} = [${L.slice(1).map(r => num(r[i] ?? "")).join("; ")}];`).join("\n") + "\n"; }
window.OESDownloads = { mount, series, word, give, vectors };
})();
