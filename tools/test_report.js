// Checks oes/report.js: node tools/test_report.js FOLDER [OUT]
// FOLDER holds one JSON file per result: {model, spec, ops, data, out}. Writes .docx and .tex files to OUT for opening.
const fs = require("fs"), path = require("path"); require("../oes/report.js"); const R = globalThis.OESReport;
const [dir, outDir] = process.argv.slice(2); let n = 0, bad = 0;
const png = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==", "base64");
for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".json"))) {
  const run = JSON.parse(fs.readFileSync(path.join(dir, f))); run.example = true; n++; const say = m => { bad++; console.log(f, m); };
  try {
    if (run.out.error) { say("engine: " + run.out.error); continue; }
    const d = R.build(run, {labels: Object.fromEntries((run.cols || []).slice(0, 3).map(c => [c, "Label of " + c]))}), t = d.blocks.filter(b => b.k === "table");
    if (t.filter(x => !["Main quantities", "Settings of the estimation", "Variables", "Further specification and residual tests"].includes(x.title)).length !== run.out.tables.filter(x => x.rows.length && !/, all observations$/.test(x.title)).length) say("a table is missing: " + t.length);
    t.forEach(x => x.rows.forEach(r => { if (r.length !== x.columns.length) say("row length in " + x.title); }));
    const all = JSON.stringify(d); const m = all.match(/undefined|NaN|\[object|Step \d+,/); if (m) say("text: " + all.slice(all.indexOf(m[0]) - 60, all.indexOf(m[0]) + 40));
    const figs = run.out.charts.map(() => ({png, w: 1040, h: 500})), h = R.html(d, () => ""), x = R.tex(d, figs), w = R.docx(d, figs);
    const odd = x.replace(/[\x00-\x7f]|[À-ÿ]/g, ""); if (odd) say("LaTeX characters: " + [...new Set(odd)].join(" "));
    if (outDir) { fs.writeFileSync(path.join(outDir, f.replace("json", "docx")), w); fs.writeFileSync(path.join(outDir, f.replace("json", "tex")), x); fs.writeFileSync(path.join(outDir, f.replace("json", "html")), h); }
  } catch (e) { say(e.stack.split("\n").slice(0, 3).join(" ")); }
}
console.log(`${n} reports, ${bad} problems`); process.exit(bad ? 1 : 0);
