// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* HANK Lab: runs hank.py in Python (Pyodide) in a background thread, so the page stays responsive.
   In: {cmd:"init"} | {cmd:"run", job, request} | {cmd:"estimate", job, request} | {cmd:"stop"}   Out: {type:"status", text} | {type:"progress", text, share, stop} | {type:"result", job, result} | {type:"error", job, error} */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/", HOME = "/home/pyodide/";
let py = null, booting = null, parts = null, stop = false;
const say = text => postMessage({type: "status", text});
async function boot() {
  importScripts(PYODIDE + "pyodide.js"); say("Starting Python in your browser…");
  py = await loadPyodide({indexURL: PYODIDE}); say("Loading NumPy and SciPy…");
  const code = fetch("hank.py" + self.location.search).then(r => { if (!r.ok) throw new Error("The solver could not be downloaded (" + r.status + ")."); return r.text(); });
  await py.loadPackage(["numpy", "scipy"]);
  py.FS.writeFile(HOME + "oes_hank.py", await code);
  py.runPython("import sys; sys.path.insert(0, '" + HOME + "'); import oes_hank");
}
// the estimation is loaded when it is first asked for, and works in short pieces, so that the page can show how far it is and can stop it
async function load() {
  const get = async (u, n) => { const r = await fetch(u + self.location.search); if (!r.ok) throw new Error("The estimation could not be downloaded (" + r.status + ")."); py.FS.writeFile(HOME + n, await r.text()); };
  await Promise.all([get("hank_data.py", "oes_hank_data.py"), get("../dsge/estimation.py", "oes_hank_estimation.py")]); py.runPython("import oes_hank_data, oes_hank_estimation; oes_hank_data.link(oes_hank, oes_hank_estimation)");
}
async function estimate(m) {
  if (!parts) parts = load().catch(err => { parts = null; throw err; }); await parts; stop = false; py.globals.set("hank_request", JSON.stringify(m.request));
  let q = JSON.parse(py.runPython("oes_hank_data.begin(hank_request)")); if (!("running" in q)) return q;
  while (q.running) { postMessage({type: "progress", text: (q.stage || "Starting the estimation") + "…", share: q.share || 0, stop: /^Drawing/.test(q.stage || "") && !stop}); await new Promise(r => setTimeout(r)); q = JSON.parse(py.runPython("oes_hank_data.go_on(0.4, " + (stop ? "True" : "False") + ")")); }
  return q.result;
}
onmessage = async e => {
  const m = e.data; if (m.cmd === "stop") { stop = true; return; }
  try {
    if (!booting) booting = boot().catch(err => { booting = null; throw err; });
    await booting;
    if (m.cmd === "init") return postMessage({type: "ready"});
    if (m.cmd === "estimate") { say("Preparing the estimation…"); return postMessage({type: "result", job: m.job, result: await estimate(m)}); }
    say(m.text || "Solving the households and the economy…");
    py.globals.set("hank_request", JSON.stringify(m.request));
    postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_hank.run_json(hank_request)"))});
  } catch (err) { postMessage({type: "error", job: m.job, error: String(err && err.message || err).split("\n").slice(-3).join(" ")}); }
};
