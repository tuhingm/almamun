#!/usr/bin/env python3
"""Designed and implemented by Dr Tuhin Al Mamun.
Compares the DSGE Lab solver (oes/dsge/solver.py, methods.py, estimation.py) with Dynare 6 on GNU Octave for everything beyond the
model library: files written by hand, perfect foresight, occasionally binding constraints, policy, second order and estimation.

    python3 tools/test_dsge_methods.py /path/to/open-econometric-systems [part of a test name]

Needs Octave and Dynare 6 on this computer."""
import json
import math
import pathlib
import re
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(pathlib.Path(sys.argv[1]) / "oes-dynare"), str(ROOT / "oes/dsge")]
import app  # noqa: E402
import solver  # noqa: E402

app.TIMEOUT_S = 300
PICK, bad = sys.argv[2] if len(sys.argv) > 2 else "", 0
TMP = pathlib.Path(__import__("tempfile").mkdtemp())
arr = lambda v: np.array(v, float)


def say(name, out, limit=1e-6, note=""):
    global bad
    worst = max(out.values(), default=math.inf); ok = worst <= limit; bad += not ok
    print(f"{'ok' if ok else 'XX'} {name:36}" + " ".join(f"{k}={v:.1e}" for k, v in out.items()) + ("  " + note if note else ""), flush=True)


def octave(text, script, files=None):
    p = TMP / "compare.m"
    p.write_text("warning('off','all');pkg load statistics;addpath('/usr/lib/dynare/matlab');\ndynare model noclearall nograph nolog nointeractive;\n" + script + "\nf=fopen('result.json','w');fprintf(f,'%s',jsonencode(o));fclose(f);")
    raw, log, err = app.run_octave(text, p, files)
    if raw is None:
        print(log[-600:], err)
    return raw


# files with a simulation, a policy or ordinary impulse responses
for p in sorted((ROOT / "tools/dsge_tests").glob("*.mod")):
    if PICK not in p.stem:
        continue
    text = p.read_text(); out, note = {}, ""
    try:
        b = solver.solve(text)
    except (solver.ModError, solver.NeedsDynare) as e:
        print("XX", p.stem, e); bad += 1
        continue
    a = app.run_dynare(text)
    if not a["ok"]:
        print("XX", p.stem, "Dynare:", a.get("error")); bad += 1
        continue
    if "simulation" in a:
        A, B = a["simulation"], b["simulation"]; mine = {v["name"]: v for v in B["variables"]}; n = min(A["periods"], B["periods"]) + 1
        # Dynare 6.0 leaves a zero in the piecewise path of a pure shock process in period 2; those entries are not compared
        skip = lambda v, k: k == "values" and A["kind"] == "occbin"
        gap = lambda v, k: float(np.max(np.where(skip(v, k) & (arr(v[k][:n]) == 0) & (arr(v["linear"][:n]) != 0) if "linear" in v else False, 0, np.abs(arr(v[k][:n]) - arr(mine[v["name"]][k][:n])) / np.maximum(1, np.abs(arr(v[k][:n]))))))
        out["path"] = max(gap(v, "values") for v in A["variables"])
        if A["kind"] == "occbin":
            out["linear"] = max(gap(v, "linear") for v in A["variables"]); out["binding"] = float(any(A["binding"][k][:n] != B["binding"][k][:n] for k in A["binding"]))
    I = lambda j: {(x["variable"], x["shock"]): arr(x["values"]) for x in j.get("irfs", [])}
    A, B = I(a), I(b)
    if "policy" in a:
        out["loss above Dynare"] = max(0.0, b["policy"]["loss"] - a["policy"]["loss"]); note = f"loss {b['policy']['loss']:.8g}, Dynare {a['policy']['loss']:.8g}"
    elif A and not b.get("second_order"):
        big = max(np.max(np.abs(v)) for v in A.values()) or 1; out["irf"] = max(np.max(np.abs(v - B[k][:len(v)])) / big if k in B else math.inf for k, v in A.items())
    if a.get("steady_state") and "simulation" not in a:
        S = {x["name"]: x["value"] for x in b["steady_state"]}; out["steady"] = max(abs((x["value"] or 0) - S[x["name"]]) for x in a["steady_state"] if x["name"] in S)
    say(p.stem, {k: float(v) for k, v in out.items()}, 2e-4 if p.stem.startswith("path") or p.stem == "policy_ramsey_steady_block" else 1e-6, note)       # Dynare stops the Newton steps at 1e-5

# second order: every coefficient of the decision rules
lib = ["dsge-guide/models/rbc/rbc.mod"] + [m["file"] for m in json.loads((ROOT / "oes/dsge/library.json").read_text())["models"]]
for f in lib + ["tools/dsge_tests/own_rbc_initval.mod", "tools/dsge_tests/policy_ramsey_rotemberg.mod", "tools/dsge_tests/policy_ramsey_steady_block.mod"]:
    if PICK not in "second " + f:
        continue
    text = re.sub(r"stoch_simul\s*(\([^;]*\))?[^;]*;", "stoch_simul(order=2,irf=0,pruning);", (ROOT / f).read_text())
    m = solver.Model(text)
    if m.linear or m.ramsey is not None and "ramsey" not in f:
        continue
    if m.ramsey is not None:
        solver._part("methods").planner_equations(m)
    sol, meth = m.solve(), solver._part("methods"); Sig = solver._sigma(m); two = meth.second_order(m, sol, Sig)
    if two is None or not m.leading:
        continue
    o = octave(text, "d=oo_.dr;v=d.inv_order_var;o=struct();o.names=cellstr(M_.endo_names);o.st=cellstr(M_.endo_names(d.state_var));o.xx=d.ghxx(v,:);o.xu=d.ghxu(v,:);o.uu=d.ghuu(v,:);o.s2=d.ghs2(v)';o.var=oo_.var;")
    P, N = [m.names[j] for j in sol["P"]], o["names"]; q = [P.index(v) for v in o["st"]]; iv = [m.names.index(v) for v in N]; ns, ne = len(q), len(m.exo); out = {}
    for k, mine, r, c in (("xx", two["xx"][iv][:, q][:, :, q], ns, ns), ("xu", two["xu"][iv][:, q], ns, ne), ("uu", two["uu"][iv], ne, ne)):
        D = arr(o[k]).reshape(len(N), r * c).reshape(len(N), r, c); out[k] = float(np.max(np.abs(D - mine)) / max(1, np.max(np.abs(D))))
    out["risk"] = float(np.max(np.abs(arr(o["s2"]) - two["ss"][iv])))
    if len(P) <= 20:
        W = arr([[np.nan if x is None else x for x in r] for r in o["var"]]); V = meth.pruned_moments(sol, two, Sig, iv[:len(W)], 0)[0]; out["variance"] = float(np.nanmax(np.abs(V - W)) / max(1e-12, np.nanmax(np.abs(W))))
    say("second " + f.split("/")[-1], out, 1e-5 if "rotemberg" in f else 1e-6)                  # Dynare stops the search for the policy rate at 2e-7

# conditional forecasts: Dynare draws 20,000 paths, so the gaps are of the size of the simulation error. It keeps the controlled shocks at zero
# outside the paths; here they are random again after the path, so the bands are compared with their variance set to zero
if PICK in "conditional forecast":
    text = (ROOT / "tools/dsge_tests/conditional/calibrated.mod").read_text(); c = solver.solve(text)["conditional_forecast"]
    m = solver.Model(text); m.cov = {k: v for k, v in m.cov.items() if not set(k[1:]) & set(c["shocks"])}; quiet = solver._part("methods").from_steady_state(m)["conditional_forecast"]
    o = octave(re.sub(r"plot_conditional_forecast[^;]*;", "", text), "q=oo_.conditional_forecast;o=struct();o.mean=q.cond.Mean;o.ci=q.cond.ci;o.plain=q.uncond.ci;")
    A, B = ({v["name"]: v for v in x["variables"]} for x in (c, quiet)); size = {k: max(np.max(arr(v["high"]) - arr(v["low"])), 1e-9) for k, v in B.items()}
    say("conditional forecast", {"mean": max(np.max(np.abs(arr(o["mean"][k]).ravel()[-12:] - arr(v["mean"]))) / size[k] for k, v in A.items()),
                                 "band": max(np.max(np.abs(arr(o["ci"][k])[0][-12:] - arr(v["low"]))) / size[k] for k, v in B.items()),
                                 "band without paths": max(np.max(np.abs(arr(o["plain"][k])[0][-12:] - arr(v["without_low"]))) / size[k] for k, v in B.items())}, 0.03)

# estimation: Dynare evaluates the log posterior and smooths the shocks at the mode found here, and searches on from there
C = "teaching/dsge-modelling/code/"
for f, d, *more in [("dsge-guide/models/estimation/as.mod", "dsge-guide/data/us_small_demeaned.csv"), ("dsge-guide/models/estimation/as.mod", "dsge-guide/data/us_small_demeaned.csv", ",lik_init=2,presample=4"), ("tools/dsge_tests/estimation/unit_roots.mod", "tools/dsge_tests/estimation/unit_roots.csv", ",diffuse_filter"), ("tools/dsge_tests/estimation/loglinear.mod", "tools/dsge_tests/estimation/loglinear.csv", ",loglinear"), (C + "dynare/est_bayes4.mod", C + "data/est_data.csv"), (C + "dynare/est30_1A.mod", C + "data/est_data.csv"),
             (C + "dynare/est30_0B.mod", C + "data/hab_data.csv"), (C + "dynare/est_hab.mod", C + "data/hab_data.csv"), ("dsge-guide/models/medium/med.mod", "dsge-guide/data/us_medium_demeaned.csv")]:
    if PICK not in "estimation " + f:
        continue
    text = re.sub(r"\bestimation\s*\(.*?\)([^;)]*);", "", re.sub(r"(shock_decomposition|stoch_simul|identification)[^;]*;", "", (ROOT / f).read_text()), flags=re.S)
    more = "".join(more); raw, t0 = (ROOT / d).read_bytes(), time.time()
    j = solver._part("estimation").Estimation(text + "\nestimation(datafile='data.csv',mode_compute=5,mh_replic=0" + more + ");", {"data.csv": raw})
    while not j.done:
        j.step(5)
    r = j.result()["estimation"]; took = time.time() - t0
    rows = [x.split(",") for x in raw.decode().strip().splitlines()]
    init = "\nestimated_params_init;\n" + "\n".join(f"{q.kind + ' ' if q.kind != 'param' else ''}{', '.join(q.names)}, {float(v)!r};" for q, v in zip(j.priors, j.mode)) + "\nend;\n"
    o = octave(text + init + "\nestimation(datafile='oesdata.m',mode_compute=4,mh_replic=0,nograph,nodisplay,forecast=8" + (",optim=('MaxIter',1)" if "med.mod" in f else "") + more + ");",      # med.mod has several peaks close to each other
               "o=struct();q=load('model/Output/model_mode.mat');o.lap=oo_.MarginalDensity.LaplaceApproximation;o.f=q.fval;o.sm=oo_.SmoothedShocks;o.fc=oo_.forecast.Mean;",
               {"oesdata.m": "".join(f"{n.strip()}=[{' '.join(x[i] for x in rows[1:])}]';\n" for i, n in enumerate(rows[0]))})
    sm = max(np.max(np.abs(arr(o["sm"][k]).ravel() - arr(r["smoothed_shocks"][k]))) for k in o["sm"])
    # the mean only: the bands of Dynare 6.0 are too narrow from the second period on (forcst.m multiplies the shock variance by A before it adds it); ours reach the variance of the model
    fc = max(np.max(np.abs(arr(o["fc"][v["name"]]).ravel()[-8:] - arr(v["mean"]))) for v in r["forecast"]["variables"])
    say("estimation " + f.split("/")[-1] + more, {"mode": max(0.0, -o["f"] - r["log_posterior_mode"]), "smoothed shocks": float(sm), "forecast": float(fc)}, 2e-4, f"log posterior {r['log_posterior_mode']:.6f}, Dynare {-o['f']:.6f}; Laplace {r['laplace']:.3f}, Dynare {arr(o['lap'] if o['lap'] is not None else np.nan):.3f}; {took:.0f} s")
print(f"{bad} differ"); sys.exit(bool(bad))
