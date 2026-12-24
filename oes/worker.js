/* Open Econometric Systems: estimation worker.
   Runs Python (Pyodide) in a background thread so the page stays responsive while a model is estimated.
   Messages in:  {cmd: "init"} | {cmd: "run", job, model, csv, spec, packages}
   Messages out: {type: "status", text} | {type: "ready", version} | {type: "result", job, result, seconds} | {type: "error", job, error} */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.2/full/";
const FILES = ["__init__.py", "core.py", "lp.py", "svar.py", "breaks.py", "pthreshold.py", "tar.py", "smooth.py", "_bp_cv.py", "timeseries.py", "panel.py", "causal.py", "causal_extra.py", "ml.py", "ml_extra.py", "bayes.py", "bayes_extra.py", "bayes_more.py", "finance.py", "productivity.py", "nonparam.py", "ts_extra.py", "panel_extra.py", "micro.py", "statespace_var.py",
               "pvar.py", "markov.py", "diagnostics.py", "report.py", "interpret.py", "_regout.py", "_fitstats.py", "_causal_core.py", "_panel_core.py", "_panel_tests.py", "_diff_gmm.py", "_ml_core.py",
               "panel_more.py", "ts_more.py", "_sys_gmm.py", "_panel_lr.py", "_gvar.py", "wf_core.py", "wf_nonlin.py", "wf_trend.py", "wf_upgrade.py", "wf_upgrade_ts.py", "wf_upgrade_panel.py", "wf_upgrade_causal.py", "wf_upgrade_micro.py", "wf_upgrade_bayes.py", "wf_upgrade_fin.py", "wf_upgrade_stat.py", "wf_upgrade_dec.py", "ts_connect.py", "ecb_methods.py", "wf_upgrade_ecb.py", "wf_var.py",
               "wf_kit.py", "wf_new_causal.py", "wf_new_ts.py", "wf_new_fin.py", "wf_new_dist.py", "wf_new_ml.py", "wf_new_specs.py", "opt_models.py", "opt_explain.py", "wf_select.py", "wf_x11.py", "wf_figarch.py", "wf_prophet.py",
               "stat_core.py", "stat_anova.py", "stat_nonparam.py", "stat_multivariate.py", "stat_survival.py", "stat_mixed.py", "stat_resample.py", "stat_meta.py", "stat_sem.py", "stat_registry.py"];
const BASE = ["numpy", "pandas", "scipy", "statsmodels"];
let py = null, booting = null;
const loaded = new Set();
const say = text => postMessage({type: "status", text});

// a busy server often answers a moment later, so a failed download is tried four more times
async function get(url) {
  for (let i = 0; ; i++) {
    let why;
    try { const r = await fetch(url, i ? {cache: "reload"} : {}); if (r.ok) return r; why = `The server answered ${r.status}`; if (r.status === 404) i = 9; } catch (e) { why = "The connection failed"; }
    if (i >= 4) throw new Error(`The OES engine could not be downloaded. ${why}. Wait a moment and press the button again.`);
    await new Promise(ok => setTimeout(ok, 500 * 2 ** i));
  }
}

async function boot(version) {
  say("Starting Python in your browser…");
  if (!self.loadPyodide) importScripts(PYODIDE + "pyodide.js");
  if (!py) py = await loadPyodide({indexURL: PYODIDE});
  say("Loading NumPy, pandas, SciPy and statsmodels…");
  await py.loadPackage(BASE);
  BASE.forEach(p => loaded.add(p));
  say("Loading the OES engine…");
  py.FS.mkdirTree("/home/pyodide/oes_engine");
  let files = null;
  try {                                         // the whole engine in one file, written by tools/oes_sync.py
    const b = await (await get(`engine/engine.json?v=${version}`)).json();
    if (b.version === version && FILES.every(f => typeof b.files[f] === "string")) files = b.files;
  } catch (e) { /* the single files are used instead */ }
  if (files) FILES.forEach(f => py.FS.writeFile(`/home/pyodide/oes_engine/${f}`, files[f]));
  else {
    const queue = FILES.slice();                // six at a time: a server may refuse many requests at once
    await Promise.all(Array.from({length: 6}, async () => { while (queue.length) { const f = queue.shift(); py.FS.writeFile(`/home/pyodide/oes_engine/${f}`, await (await get(`engine/oes_engine/${f}?v=${version}`)).text()); } }));
  }
  py.runPython("import sys; sys.path.insert(0, '/home/pyodide'); import oes_engine");
  return py.runPython("oes_engine.__version__");
}

async function ensure(packages) {
  const need = (packages || []).filter(p => !loaded.has(p));
  if (need.length) {
    say(`Loading ${need.join(", ")}…`);
    await py.loadPackage(need);
    need.forEach(p => loaded.add(p));
  }
}

onmessage = async e => {
  const m = e.data;
  try {
    if (!booting) booting = boot(m.version || "1").catch(err => { booting = null; throw err; });      // the next run starts again
    const version = await booting;
    if (m.cmd === "init") { postMessage({type: "ready", version}); return; }
    if (m.cmd === "run") {
      await ensure(m.packages);
      say("Estimating…");
      py.globals.set("oes_model", m.model);
      py.globals.set("oes_csv", m.csv);
      py.globals.set("oes_spec", JSON.stringify(m.spec || {}));
      const t0 = performance.now();
      const out = py.runPython("oes_engine.run_json(oes_model, oes_csv, oes_spec)");
      postMessage({type: "result", job: m.job, result: JSON.parse(out), seconds: (performance.now() - t0) / 1000});
    }
  } catch (err) {
    postMessage({type: "error", job: m.job, error: String(err && err.message || err)});
  }
};
