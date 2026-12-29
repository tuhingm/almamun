"""Compares the instant solver of the Model Canvas (oes/dsge/canvas-solver.js) with oes/dsge/solver.py on the starting models
of the Model Maker, and on any other .mod files.   python3 tools/test_canvas_solver.py [files or folders]"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oes" / "dsge"))
import solver  # noqa: E402

JS = "require(process.argv[1]);let t='';process.stdin.on('data',d=>t+=d).on('end',()=>process.stdout.write(JSON.stringify(OESCanvasSolver.run(t))))"
models = {p.stem: json.loads(p.read_text())["model"]["mod"] for p in sorted((ROOT / "oes/dsge/presets").glob("*.json"))}
for a in map(pathlib.Path, sys.argv[1:]):
    models.update({p.stem: p.read_text() for p in (sorted(a.glob("*.mod")) if a.is_dir() else [a])})
bad = 0
for name, mod in models.items():
    js = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "oes/dsge/canvas-solver.js")], input=mod, capture_output=True, text=True, check=True).stdout)
    py = solver.solve(mod)
    unique = bool(py["ok"] and py["blanchard_kahn"].get("satisfied"))
    gap = max((abs(x - y) for f in py["irfs"] for x, y in zip(f["values"], js["irf"][f["shock"]][f["variable"]])), default=0) if unique and js["ok"] else None
    fine = unique == js["ok"] and (gap is None or gap < 1e-7)
    bad += not fine
    print(f"{'ok ' if fine else 'BAD'} {name:12} {'gap %.1e' % gap if gap is not None else js.get('error', '')}")
sys.exit(bool(bad))
