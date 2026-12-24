#!/usr/bin/env node
/* Designed and implemented by Dr Tuhin Al Mamun.
   node tools/test_worker.js   Checks that oes/engine/engine.json holds exactly the engine files, and that the loader of oes/worker.js
   recovers from a busy server, a failed start and a missing bundle. */
const fs = require("fs"), path = require("path"), vm = require("vm"), R = path.join(__dirname, "../oes"), src = fs.readFileSync(R + "/worker.js", "utf8"), dir = R + "/engine/oes_engine/";
const B = JSON.parse(fs.readFileSync(R + "/engine/engine.json", "utf8")), disk = fs.readdirSync(dir).filter(f => f.endsWith(".py")).sort(); let bad = 0; const ok = (t, c) => { console.log(c ? "ok  " : "FAIL", t); bad += !c; };
ok("the bundle has every engine file, unchanged", JSON.stringify(Object.keys(B.files).sort()) === JSON.stringify(disk) && disk.every(f => B.files[f] === fs.readFileSync(dir + f, "utf8")));
ok("the bundle has the version of the catalog", B.version === JSON.parse(fs.readFileSync(R + "/engine/catalog.json")).version);
const run = async (answer, tries = 1) => { const FS = {}, out = [], calls = [], ctx = {console, performance, JSON, Set, Error, importScripts() {}, postMessage: m => out.push(m), setTimeout: f => setTimeout(f, 0), fetch: async u => { calls.push(u); const s = answer(u, calls); return {ok: s === 200, status: s, json: async () => B, text: async () => fs.readFileSync(R + "/" + u.split("?")[0], "utf8")}; }}; ctx.self = ctx;
  ctx.loadPyodide = async () => ({loadPackage: async () => {}, runPython: c => /__version__/.test(c) ? B.version : "{}", globals: {set() {}}, FS: {mkdirTree() {}, writeFile: (p, t) => FS[p.split("/").pop()] = t}}); vm.createContext(ctx); vm.runInContext(src, ctx); for (let i = 0; i < tries; i++) await ctx.onmessage({data: {cmd: "init", version: B.version}}); return {FS, last: out[out.length - 1], calls}; };
(async () => {
  const full = r => r.last.type === "ready" && disk.every(f => r.FS[f] === B.files[f]); let r = await run(() => 200); ok("normal start: one engine request", full(r) && r.calls.length === 1);
  r = await run((u, c) => c.length < 4 ? 503 : 200); ok("three refusals, then the engine loads", full(r)); r = await run(u => /engine\.json/.test(u) ? 404 : 200); ok("no bundle: the single files are used", full(r)); let k = {}; r = await run(u => /engine\.json/.test(u) ? 404 : (k[u] = (k[u] || 0) + 1) < 3 ? 503 : 200); ok("single files refused twice each", full(r));
  r = await run(() => 503); ok("a server that stays down gives a clear message", r.last.type === "error" && /could not be downloaded/.test(r.last.error)); let down = true; const p = run(() => down ? 503 : 200, 2); const g = setInterval(() => {}, 5); r = await run((u, c) => c.length <= 10 ? 503 : 200, 2); ok("after a failure the next run works", full(r)); down = false; await p; clearInterval(g); process.exit(bad ? 1 : 0);
})();
