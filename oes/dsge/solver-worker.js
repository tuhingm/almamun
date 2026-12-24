/* DSGE Lab: runs solver.py in Python (Pyodide) in a background thread, so the page stays responsive.
   In: {cmd:"init"} | {cmd:"run", job, mod} | {cmd:"quick", job, mods}   Out: {type:"status", text} | {type:"ready"} | {type:"result", job, result} | {type:"error", job, error} */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/";
let py = null, booting = null;
const say = text => postMessage({type: "status", text});
async function boot() {
  importScripts(PYODIDE + "pyodide.js");
  say("Starting Python in your browser…");
  py = await loadPyodide({indexURL: PYODIDE});
  say("Loading NumPy and SciPy…");
  await py.loadPackage(["numpy", "scipy"]);
  const r = await fetch("solver.py" + self.location.search);
  if (!r.ok) throw new Error("The solver could not be downloaded (" + r.status + ").");
  py.FS.writeFile("/home/pyodide/oes_dsge_solver.py", await r.text());
  py.runPython("import sys; sys.path.insert(0, '/home/pyodide'); import oes_dsge_solver");
}
onmessage = async e => {
  const m = e.data;
  try {
    if (!booting) booting = boot().catch(err => { booting = null; throw err; });
    await booting;
    if (m.cmd === "init") { postMessage({type: "ready"}); return; }
    say("Solving the model…");
    if (m.cmd === "quick") { py.globals.set("mod_texts", JSON.stringify(m.mods)); postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_dsge_solver.quick_json(mod_texts)"))}); return; }
    py.globals.set("mod_text", m.mod);
    postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_dsge_solver.run_json(mod_text)"))});
  } catch (err) { postMessage({type: "error", job: m.job, error: String(err && err.message || err).split("\n").slice(-3).join(" ")}); }
};
