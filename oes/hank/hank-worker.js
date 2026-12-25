/* HANK Lab: runs hank.py in Python (Pyodide) in a background thread, so the page stays responsive.
   In: {cmd:"init"} | {cmd:"run", job, request}   Out: {type:"status", text} | {type:"result", job, result} | {type:"error", job, error} */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/", HOME = "/home/pyodide/";
let py = null, booting = null;
const say = text => postMessage({type: "status", text});
async function boot() {
  importScripts(PYODIDE + "pyodide.js"); say("Starting Python in your browser…");
  py = await loadPyodide({indexURL: PYODIDE}); say("Loading NumPy and SciPy…");
  const code = fetch("hank.py" + self.location.search).then(r => { if (!r.ok) throw new Error("The solver could not be downloaded (" + r.status + ")."); return r.text(); });
  await py.loadPackage(["numpy", "scipy"]);
  py.FS.writeFile(HOME + "oes_hank.py", await code);
  py.runPython("import sys; sys.path.insert(0, '" + HOME + "'); import oes_hank");
}
onmessage = async e => {
  const m = e.data;
  try {
    if (!booting) booting = boot().catch(err => { booting = null; throw err; });
    await booting;
    if (m.cmd === "init") return postMessage({type: "ready"});
    say(m.text || "Solving the households and the economy…");
    py.globals.set("hank_request", JSON.stringify(m.request));
    postMessage({type: "result", job: m.job, result: JSON.parse(py.runPython("oes_hank.run_json(hank_request)"))});
  } catch (err) { postMessage({type: "error", job: m.job, error: String(err && err.message || err).split("\n").slice(-3).join(" ")}); }
};
