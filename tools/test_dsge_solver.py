#!/usr/bin/env python3
"""Compare the browser DSGE solver (oes/dsge/solver.py) with Dynare 6, model by model.

    python3 tools/test_dsge_solver.py /path/to/open-econometric-systems [--all]

Runs every model of the DSGE Lab (with --all, every .mod file of the course and the guide) through the Dynare service
code and through the browser solver, and reports the largest difference in the steady state, the eigenvalues, the impulse
responses and the moments. Needs Octave and Dynare 6. Exits with an error if a Lab model differs by more than 1e-6."""
import json, math, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(pathlib.Path(sys.argv[1]) / "oes-dynare"), str(ROOT / "oes/dsge")]
import app, solver  # noqa: E401,E402
lib = ["dsge-guide/models/rbc/rbc.mod"] + [m["file"] for m in json.loads((ROOT / "oes/dsge/library.json").read_text())["models"]]
files = lib if "--all" not in sys.argv else sorted({str(p.relative_to(ROOT)) for d in ("teaching/dsge-modelling/code/dynare", "dsge-guide/models") for p in (ROOT / d).rglob("*.mod")})


def gap(a, b):            # relative where values are large, absolute where they are small
    if a is None or b is None:
        return 0 if a is None and b is None else math.inf
    return abs(a - b) / max(1, abs(a), abs(b))


SET = {m["file"]: m["set"] for m in json.loads((ROOT / "oes/dsge/library.json").read_text())["models"] if m.get("set")}
fails = 0
for f in files:
    text = (ROOT / f).read_text(encoding="utf-8")
    for k, v in SET.get(f, {}).items():           # the values the Lab opens this file with
        text = re.sub(rf"(^|[;\n])(\s*{k}\s*=\s*)[^;=]+;", rf"\g<1>\g<2>{v};", text, count=1)
    try:
        app.check_mod(text); d = app.run_dynare(text)
    except app.HTTPException as e:
        d = {"ok": False, "error": e.detail}
    b = json.loads(solver.run_json(text))
    name = f.split("/")[-1]
    if not b["ok"] or not d["ok"]:
        both = not b["ok"] and not d["ok"]
        print(f"{'--' if both or f not in lib else 'NO'} {name:28} dynare: {'solved' if d['ok'] else d.get('error', '')[:60]!r} | browser: {'solved' if b['ok'] else b['error'][:110]!r}")
        fails += f in lib
        continue
    # Dynare keeps logs of the steady state under loglinear; the browser solver shows levels
    log = (lambda v: math.log(v)) if "loglinear" in text else (lambda v: v)
    out, ss = {}, {x["name"]: log(x["value"]) for x in b["steady_state"]}
    out["steady"] = max((gap(x["value"], ss[x["name"]]) for x in d["steady_state"] if x["name"] in ss), default=0)
    if d.get("blanchard_kahn"):
        # zero and infinite roots are left out: Dynare 6 drops variables that are constant (pi = 0;), which removes such pairs
        u, v = d["blanchard_kahn"], b["blanchard_kahn"]
        e1, e2 = (sorted(x for x in k["eigenvalue_moduli"] if x is not None and 1e-6 < x < 1e6) for k in (u, v))
        out["eig"] = max((min(gap(x, y), abs(x - y)) for x, y in zip(e1, e2)), default=0) if len(e1) == len(e2) else math.inf
        out["bk"] = 0 if u["satisfied"] == v["satisfied"] else math.inf
    mine = {(x["variable"], x["shock"]): x["values"] for x in b["irfs"]}
    scale = max((abs(v) for x in d["irfs"] for v in x["values"]), default=1) or 1
    out["irf"] = max((abs(p - q) / scale for x in d["irfs"] for p, q in zip(x["values"], mine.get((x["variable"], x["shock"]), [math.inf] * 999))), default=0)
    out["n"] = 0 if len(mine) == len(d["irfs"]) else math.inf
    if b.get("second_order"):
        out.pop("irf")                      # Dynare averages random simulations here; tools/test_dsge_methods.py compares the rules
    if d.get("moments") and b.get("moments") and "pruning" not in text:
        s, t = d["moments"], b.get("moments", {})
        at = {v: i for i, v in enumerate(t.get("variables", []))}
        big = max((x for x in s["std"] if x is not None), default=1) or 1
        out["std"] = max((abs(x - t["std"][at[v]]) / big if x is not None and t["std"][at[v]] is not None else (0 if x is t["std"][at[v]] else math.inf)) for v, x in zip(s["variables"], s["std"]))
        flat = lambda x: x is None or x < 1e-9
        out["corr"] = max((gap(s["correlation"][i][j], t["correlation"][at[v]][at[w]]) for i, v in enumerate(s["variables"]) for j, w in enumerate(s["variables"]) if not flat(s["std"][i]) and not flat(s["std"][j])), default=0)
        if s.get("autocorrelation"):
            out["auto"] = max((gap(p, q) for i, v in enumerate(s["variables"]) if not flat(s["std"][i]) for p, q in zip(s["autocorrelation"][i], t["autocorrelation"][at[v]])), default=0)
    worst = max(out.values())
    fails += f in lib and worst > 1e-6
    print(f"{'ok' if worst <= 1e-6 else 'XX'} {name:28}" + " ".join(f"{k}={v:.1e}" for k, v in out.items() if v > 1e-9))
print(f"{len(files)} files, {fails} Lab models differ")
sys.exit(bool(fails))
