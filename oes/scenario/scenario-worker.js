/* Equation systems: runs system.py in Python (Pyodide) in a background thread.
   In: {cmd:"init"} | {cmd:"look", job, bytes} | {cmd:"check", job, equations} | {cmd:"run", job, request}   Out: {type, ...} as in solver-worker.js */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/", HOME = "/home/pyodide/";
let py = null, booting = null;
const say = text => postMessage({type: "status", text});
async function boot() {
  importScripts(PYODIDE + "pyodide.js"); say("Starting Python in your browser…");
  py = await loadPyodide({indexURL: PYODIDE}); say("Loading NumPy and SciPy…");
  const code = fetch("system.py" + self.location.search).then(r => { if (!r.ok) throw new Error("The solver could not be downloaded (" + r.status + ")."); return r.text(); });
  await py.loadPackage(["numpy", "scipy"]);
  py.FS.writeFile(HOME + "oes_system.py", await code);
  py.runPython("import sys, json; sys.path.insert(0, '" + HOME + "'); import oes_system as S; DATA = ''");
}
onmessage = async e => {
  const m = e.data, done = t => postMessage({type: "result", job: m.job, result: JSON.parse(t)});
  try {
    if (!booting) booting = boot().catch(err => { booting = null; throw err; });
    await booting;
    if (m.cmd === "init") return postMessage({type: "ready"});
    if (m.cmd === "look") {
      py.FS.writeFile(HOME + "data.bin", new Uint8Array(m.bytes));
      return done(py.runPython("\ntry:\n    DATA = S.to_text(open('" + HOME + "data.bin', 'rb').read())\n    out = S.look(DATA)\nexcept S.SpecError as e:\n    out = json.dumps({'ok': False, 'error': str(e)})\nout"));
    }
    if (m.cmd === "check") { py.globals.set("eq_text", m.equations); return done(py.runPython("S.check(DATA, eq_text)")); }
    say(m.request.scenario.length && m.request.draws ? "Solving the baseline, the scenario and the random draws…" : "Estimating and solving…");
    py.globals.set("req_text", JSON.stringify(m.request));
    done(py.runPython("S.run_json(json.dumps({**json.loads(req_text), 'data': DATA}))"));
  } catch (err) { postMessage({type: "error", job: m.job, error: String(err && err.message || err).split("\n").slice(-3).join(" ")}); }
};
