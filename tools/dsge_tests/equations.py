"""Designed and implemented by Dr Tuhin Al Mamun.
The equations of all .mod files of the DSGE Guide (and of files or folders named on the command line) as JSON, for tools/test_dsge_equations.js."""
import json
import pathlib
import sys

sys.dont_write_bytecode = True
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "oes/dsge"))
import solver  # noqa: E402

files = [f for p in (sys.argv[1:] or [R / "dsge-guide/models"]) for f in ([pathlib.Path(p)] if str(p).endswith(".mod") else sorted(pathlib.Path(p).rglob("*.mod")))]; out = {}
for f in files:
    t = f.read_text(encoding="utf8", errors="replace"); j = {} if "estimation" in t else json.loads(solver.run_json(t)); v = {x["name"]: x["value"] for k in ("steady_state", "parameters") for x in j.get(k, [])}
    out[f.name if f.name not in out else str(f)] = json.loads(solver.equations_json(t, json.dumps(v)))
print(json.dumps(out))
