// Designed and implemented by Dr Tuhin Al Mamun.
// Checks oes/after.js on engine results: node tools/test_after.js FOLDER   (one JSON per result, {out})
const fs = require("fs"), path = require("path"); require("../oes/after.js"); const A = globalThis.OESAfter, dir = process.argv[2]; let n = 0, bad = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".json"))) for (const e of (JSON.parse(fs.readFileSync(path.join(dir, f))).out.equations || [])) {
  const t = e.names.map(x => x + " = 0"), lines = [t[0], ...(t.length > 1 ? [t.slice(0, 2).join(", "), `${e.names[0]} = ${e.names[1]}`, `${e.names[0]} + 2*${e.names[1]}`] : [])];
  for (const l of lines) { n++; try { const r = A.compute(e, l), v = r.kind === "test" ? [r.stat, r.p] : [r.est, r.se, r.p]; if (!v.every(isFinite) || r.p < 0 || r.p > 1) throw new Error(v.join(" ")); } catch (x) { bad++; console.log(f, e.title, "|", l, "|", x.message); } }
}
console.log(`${n} tests, ${bad} problems`); process.exit(bad ? 1 : 0);
