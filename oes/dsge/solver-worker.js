// Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
/* DSGE Lab: runs solver.py, methods.py and estimation.py in Python (Pyodide) in a background thread, so the page stays responsive.
   In: {cmd:"init"} | {cmd:"run", job, mod, estimation?, files?, settings?} | {cmd:"quick", job, mods} | {cmd:"scenario", job, spec} | {cmd:"equations", job, mod, values} | {cmd:"series", job, name, bytes, wanted} | {cmd:"stop"}
   Out: {type:"status", text} | {type:"progress", text, share, stop} | {type:"ready"} | {type:"result", job, result} | {type:"error", job, error} */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/", HOME = "/home/pyodide/", PARTS = ["solver", "methods", "estimation", "matlab"];
let py = null, booting = null, stop = false;
const say = text => postMessage({type: "status", text});
async function boot() {
  importScripts(PYODIDE + "pyodide.js");
  say("Starting Python in your browser…");
  py = await loadPyodide({indexURL: PYODIDE});
  say("Loading NumPy and SciPy…");
  const code = Promise.all(PARTS.map(async p => { const r = await fetch(p + ".py" + self.location.search); if (!r.ok) throw new Error("The solver could not be downloaded (" + r.status + ")."); return r.text(); }));
  await py.loadPackage(["numpy", "scipy"]);
  (await code).forEach((t, i) => py.FS.writeFile(HOME + "oes_dsge_" + PARTS[i] + ".py", t));
  py.runPython("import sys; sys.path.insert(0, '" + HOME + "'); import oes_dsge_solver");
}
// an estimation works in short pieces, so that the page can show how far it is and can stop it
async function estimate(m) {
  const dir = HOME + "data" + m.job + "/"; py.FS.mkdirTree(dir); stop = false;
  for (const [n, b] of Object.entries(m.files || {})) py.FS.writeFile(dir + n.replace(/[\/\\]/g, "_"), new Uint8Array(b));
  py.globals.set("mod_text", m.mod); py.globals.set("data_dir", dir); py.globals.set("job_settings", JSON.stringify(m.settings || {}));
  let q = JSON.parse(py.runPython("oes_dsge_solver.begin(mod_text, data_dir, job_settings)"));
  if (!("running" in q)) return q;
  while (q.running) {
    postMessage({type: "progress", text: (q.stage || "Starting the estimation") + "…", share: q.share || 0, stop: /^Drawing/.test(q.stage || "") && !stop});
    await new Promise(r => setTimeout(r));
    q = JSON.parse(py.runPython("oes_dsge_solver.go_on(0.4, " + (stop ? "True" : "False") + ")"));
  }
  return q.result;
}
onmessage = async e => {
  const m = e.data;
  if (m.cmd === "stop") { stop = true; return; }
  try {
    if (!booting) booting = boot().catch(err => { booting = null; throw err; });
    await booting;
    if (m.cmd === "init") { postMessage({type: "ready"}); return; }
    say("Solving the model…");
    if (m.cmd === "matlab-file") { py.globals.set("mod_text", m.mod); py.globals.set("with_series", m.data ? "true" : "false"); postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("import oes_dsge_matlab; oes_dsge_matlab.prepare_json(mod_text, with_series)"))}); return; }
    if (m.cmd === "matlab-result") { py.globals.set("mod_text", m.text); py.globals.set("matlab_reply", m.reply); postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("import oes_dsge_matlab; oes_dsge_matlab.shape_json(mod_text, matlab_reply)"))}); return; }
    if (m.cmd === "quick") { py.globals.set("mod_texts", JSON.stringify(m.mods)); postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_dsge_solver.quick_json(mod_texts)"))}); return; }
    if (m.cmd === "scenario") { py.globals.set("scenario_spec", JSON.stringify(m.spec)); postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_dsge_solver.scenario_json(scenario_spec)"))}); return; }
    if (m.cmd === "equations") { py.globals.set("mod_text", m.mod); py.globals.set("mod_values", JSON.stringify(m.values || {})); postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_dsge_solver.equations_json(mod_text, mod_values)"))}); return; }
    if (m.cmd === "series") { const at = HOME + "series" + m.job; py.FS.writeFile(at, new Uint8Array(m.bytes)); py.globals.set("series_name", m.name); py.globals.set("series_file", at); py.globals.set("series_wanted", JSON.stringify(m.wanted)); postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_dsge_solver.series_json(series_name, series_file, series_wanted)"))}); return; }
    if (m.estimation) { postMessage({type: "result", job: m.job, result: await estimate(m)}); return; }
    py.globals.set("mod_text", m.mod);
    postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_dsge_solver.run_json(mod_text)"))});
  } catch (err) { postMessage({type: "error", job: m.job, error: String(err && err.message || err).split("\n").slice(-3).join(" ")}); }
};
