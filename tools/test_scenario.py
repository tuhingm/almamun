#!/usr/bin/env python3
"""Designed and implemented by Dr Tuhin Al Mamun.
Checks oes/scenario/system.py: estimates against statsmodels and SciPy, the solution of the system against scipy.optimize.fsolve,
the baseline against the data, and the messages for wrong input.

    python3 tools/test_scenario.py"""
import csv
import io
import json
import pathlib
import sys

import numpy as np
import statsmodels.api as sm
from scipy import optimize
from statsmodels.sandbox.regression.gmm import IV2SLS

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[1] / "oes/scenario"
sys.path.insert(0, str(ROOT))
import system as S  # noqa: E402

TEXT, EQ = (ROOT / "us_quarterly.csv").read_text(), (ROOT / "example.txt").read_text(); bad = 0
dates, D = S.read_data(TEXT); n = len(dates)


def ok(name, c, note=""):
    global bad
    bad += not c; print("ok  " if c else "FAIL", name, note)


def run(**q):
    r = json.loads(S.run_json(json.dumps({"data": TEXT, "equations": EQ, **q})))
    assert r["ok"], r.get("error")
    return r


lag = lambda x, k=1: np.concatenate([np.full(k, np.nan), x[:-k]]); L = np.log; dl = lambda x: L(x) - lag(L(x))
r = run(); E = {e["name"]: e for e in r["equations"]}
y = dl(D["realcons"]); X = np.column_stack([np.ones(n), dl(D["realdpi"]), lag(y), lag(L(D["realcons"] / D["realdpi"])), lag(D["tbilrate"]) - lag(D["tbilrate"], 2)])
g = np.isfinite(y) & np.isfinite(X).all(1); m = sm.OLS(y[g], X[g]).fit(); c = E["Consumption"]["coefficients"]
ok("least squares: coefficients", np.allclose([q["value"] for q in c], m.params, rtol=1e-8)); ok("least squares: standard errors", np.allclose([q["se"] for q in c], m.bse, rtol=1e-8)); ok("least squares: p-values, R2, Durbin-Watson", np.allclose([q["p"] for q in c], m.pvalues, atol=1e-10) and abs(E["Consumption"]["r2"] - m.rsquared) < 1e-10 and abs(E["Consumption"]["dw"] - sm.stats.durbin_watson(m.resid)) < 1e-9)
# two-stage least squares
r2 = run(equations="realcons = c(1) + c(2)*realdpi + c(3)*realcons(-1) @ realdpi(-1) realgovt realcons(-1)")["equations"][0]
y = D["realcons"]; X = np.column_stack([np.ones(n), D["realdpi"], lag(y)]); Z = np.column_stack([np.ones(n), lag(D["realdpi"]), D["realgovt"], lag(y)]); g = np.isfinite(X).all(1) & np.isfinite(Z).all(1); m = IV2SLS(y[g], X[g], Z[g]).fit()
ok("two-stage least squares", np.allclose([q["value"] for q in r2["coefficients"]], m.params, rtol=1e-7) and np.allclose([q["se"] for q in r2["coefficients"]], m.bse, rtol=1e-6), r2["method"])
# nonlinear least squares
r3 = run(equations="realinv = c(1)*realgdp^c(2)")["equations"][0]; b, V = optimize.curve_fit(lambda x, a, b: a * x ** b, D["realgdp"], D["realinv"], p0=[0.1, 1.0], xtol=1e-13, ftol=1e-13, maxfev=20000)
ok("nonlinear least squares", np.allclose([q["value"] for q in r3["coefficients"]], b, rtol=1e-5) and np.allclose([q["se"] for q in r3["coefficients"]], np.sqrt(np.diag(V)), rtol=1e-3), str([round(q["value"], 5) for q in r3["coefficients"]]))
# the baseline equals the data; the solution without residuals solves the equations
ok("baseline equals the data", max(np.nanmax(np.abs(np.array(r["series"][v]["baseline"], float)[r["first"]:] - D[v][r["first"]:]) / np.maximum(1, np.abs(D[v][r["first"]:]))) for v in r["endogenous"]) < 1e-9)
z = run(residuals="zero", solve=["2000Q1", "2000Q4"], scenario=[{"variable": "realgovt", "kind": "percent", "value": 5, "from": "2000Q2", "to": ""}]); C = {k: [q["value"] for q in e["coefficients"]] for k, e in E.items() if e["kind"] == "estimated"}; V = {k: D[k].copy() for k in D}; at = dates.index("2000Q1"); worst = 0
for t in range(at, at + 4):
    G = D["realgovt"][t] * (1.05 if t > at else 1); P = {k: V[k][:t] for k in V}

    def F(x):
        co, iv, di, un, pi, rt, cp, gd = x; a = C["Consumption"]; o = [L(co / P["realcons"][-1]) - (a[0] + a[1] * L(di / P["realdpi"][-1]) + a[2] * L(P["realcons"][-1] / P["realcons"][-2]) + a[3] * L(P["realcons"][-1] / P["realdpi"][-1]) + a[4] * (P["tbilrate"][-1] - P["tbilrate"][-2]))]
        a = C["Investment"]; o.append(L(iv / P["realinv"][-1]) - (a[0] + a[1] * L(co / P["realcons"][-1]) + a[2] * L(P["realgdp"][-1] / P["realgdp"][-2]) + a[3] * L(P["realinv"][-1] / P["realgdp"][-1]) + a[4] * P["tbilrate"][-1]))
        a = C["Income"]; o.append(L(di / P["realdpi"][-1]) - (a[0] + a[1] * L(gd / P["realgdp"][-1]) + a[2] * L(P["realdpi"][-1] / P["realgdp"][-1])))
        a = C["Unemployment"]; o.append(un - P["unemp"][-1] - (a[0] + a[1] * L(gd / P["realgdp"][-1]) + a[2] * (P["unemp"][-1] - P["unemp"][-2]) + a[3] * P["unemp"][-1]))
        a = C["Inflation"]; o.append(pi - (a[0] + a[1] * P["infl"][-1] + a[2] * P["infl"][-2] + a[3] * P["infl"][-3] + a[4] * P["unemp"][-1])); a = C["Interest rate"]; o.append(rt - (a[0] + a[1] * P["tbilrate"][-1] + a[2] * pi + a[3] * un))
        return o + [cp - P["cpi"][-1] * np.exp(pi / 400), gd - (co + iv + G + D["other"][t])]
    names = ["realcons", "realinv", "realdpi", "unemp", "infl", "tbilrate", "cpi", "realgdp"]; x = optimize.fsolve(F, [V[k][t - 1] for k in names], xtol=1e-13)
    for k, v in zip(names, x):
        V[k][t] = v; worst = max(worst, abs(v - z["series"][k]["scenario"][t]) / max(1, abs(v)))
ok("scenario against scipy.optimize.fsolve", worst < 1e-8, f"largest relative gap {worst:.1e}")
# beyond the data, endogenous variables set by the user, residual shocks, bands
a = run(ahead=8, scenario=[{"variable": "tbilrate", "kind": "set", "value": 3, "from": "2009Q4", "to": ""}], draws=50); k = a["dates"].index("2009Q4")
ok("a variable of the model can be set", all(abs(v - 3) < 1e-12 for v in a["series"]["tbilrate"]["scenario"][k:]) and a["dates"][-1] == "2011Q3" and a["draws"]["done"] == 50 and a["series"]["realgdp"]["low"][-1] <= a["series"]["realgdp"]["high"][-1])
u = run(scenario=[{"variable": "unemp", "kind": "equation", "value": 1, "from": "2005Q1", "to": "2005Q1"}]); k = dates.index("2005Q1"); s = u["series"]["unemp"]; ok("a residual shock enters its own equation", abs(s["scenario"][k] - s["baseline"][k] - 1) < 1e-9 and s["scenario"][k - 1] == s["baseline"][k - 1])
for t, w in {"x = c(1)": "cannot be estimated", "realgdp = realcons(1)": "is a lead", "realgdp = realcons\nrealgdp = realinv": "already explained", "realgdp = (realcons": "is missing", "realgdp realcons": "exactly one", "realcons = c(1) + c(2)*realdpi + c(3)*realdpi": "collinear", "RealGDP = realcons": "Did you mean realgdp", "realcons = c(1)+c(2)*__import__(\"os\")": "cannot read"}.items():
    e = json.loads(S.run_json(json.dumps({"data": TEXT, "equations": t}))); ok(f"message for {t.splitlines()[-1][:40]}", not e["ok"] and w in e["error"], e.get("error", "")[:90])
sd = S.read_data("Date;y;x\n2001-01-01;1,5;2\n2001-02-01;1,7;3\n2001-03-01;1,9;4\n"); ok("semicolons and decimal commas", sd[1]["y"][0] == 1.5 and S._next_dates(sd[0], 2) == ["2001-04-01", "2001-05-01"])
new = json.loads(S.run_json(json.dumps({"data": TEXT, "equations": "absorb = realcons + realinv\nrealgdp = absorb + realgovt + other"}))); ok("an identity can define a new variable", new["ok"] and "absorb" in new["endogenous"])
try:
    from openpyxl import Workbook
    import datetime
    w = Workbook(); w.active.append(["date", "y"]); [w.active.append([datetime.date(2001, i, 1), i / 2]) for i in range(1, 7)]; f = io.BytesIO(); w.save(f); t = S.to_text(f.getvalue()); q = S.read_data(t); ok("Excel file with dates", q[0][1] == "2001-02-01" and q[1]["y"][5] == 3)
except ImportError:
    print("--   Excel: openpyxl is not installed")
print(f"{bad} problems"); sys.exit(bool(bad))
