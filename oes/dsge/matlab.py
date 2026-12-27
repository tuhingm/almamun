# Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
"""Runs in the reader's own MATLAB (oes/matlab/oes_connect.m): the file that Dynare gets, and its results in the form of the page.
Designed and implemented by Dr Tuhin Al Mamun."""
from __future__ import annotations

import json
import math
import re


MAX_LOG_CHARS = 200_000


SAVE_RE = re.compile(r"^([ \t]*)(?:save\b[^;\n]*|occbin_graph\b[^;\n]*);?", re.M)


def without_comments(text: str) -> str:
    """The file with blanks in place of its comments (same lines). Dynare gets this text, so exactly what was checked is what runs."""
    out, i, n = [], 0, len(text)
    while i < n:
        c, two = text[i], text[i:i + 2]
        if two == "/*":
            j = text.find("*/", i + 2); j = n if j < 0 else j + 2
            out.append(re.sub(r"[^\n]", " ", text[i:j])); i = j
        elif two == "//" or c == "%":
            j = text.find("\n", i); i = n if j < 0 else j
        elif c == '"' or c == "$" or (c == "'" and not re.match(r"[\w)\]'.}]", text[i - 1:i] or " ")):
            j = text.find(c, i + 1); end = text.find("\n", i)
            j = i if j < 0 or 0 <= end < j else j
            out.append(text[i:j + 1]); i = j + 1
        else:
            out.append(c); i += 1
    return SAVE_RE.sub(r"\1", "".join(out))              # nothing is saved or drawn on the server


def for_osr(text: str) -> str:
    """Dynare 7 solves osr with a quadratic loss only at first order, and its first guess is order 2: say order=1 when the file does not say an order."""
    if not re.search(r"\boptim_weights\b", text):
        return text
    return re.sub(r"((?:^|[;\s]))osr\b(?!_)\s*(?:\(([^;]*?)\))?(?=[^;()]*;)", lambda m: m.group(0) if re.search(r"\border\s*=", m.group(2) or "") else f"{m.group(1)}osr({(m.group(2) or '').strip() + ', ' if (m.group(2) or '').strip() else ''}order=1)" + ("" if m.group(2) is not None else " "), text)


def with_data(text: str) -> str:
    """The file as it is, with the data sent along in place of its data file. An estimation without a list of variables looks at the observed ones (Dynare would ask)."""
    text = re.sub(r"\b(datafile\s*=\s*)('[^']*'|\"[^\"]*\"|[^,;)\s]+)", r"\1'oesdata.m'", text)
    text = re.sub(r"((?:^|;|\s)data\s*\(\s*(?:[^;]*?,\s*)?file\s*=\s*)('[^']*'|\"[^\"]*\"|[^,;)\s]+)", r"\1'oesdata.m'", text)

    def fix(m):
        o = re.sub(r"(?:^|,)\s*(xls_sheet|xls_range)\s*=\s*('[^']*'|\"[^\"]*\"|[^,]+)(?=,|$)", "", m.group(2) or "", flags=re.S).strip(" ,\n")
        have = lambda k: re.search(r"(?:^|[,\s])" + k, o)
        if not have("datafile") and not re.search(r"(?:^|;|\s)data\s*\(", text):
            o = "datafile='oesdata.m'" + (", " + o if o else "")
        if not m.group(3).strip() and not have("consider_"):
            o += ", consider_only_observed"
        return f"{m.group(1)}estimation({o}){m.group(3)}"
    return re.sub(r"((?:^|;|\s))estimation\s*(?:\((.*?)\))?(?=[^;()]*;)([^;()]*)", fix, text, flags=re.S)


def clean_log(text: str) -> str:
    drop = ("gnuplot", "shadows a core library function", "graphics toolkit", "iconv failed", "Communication with gnuplot",
            "uses a one-directional pipe", "Interpreter so most", "will not be reflected",
            "example, if the plot window", "be notified and will not", "The qt toolkit",
            "ignoring const execution_exception", "X13 binary", "x13as", "dseries toolbox")
    lines = [ln for ln in text.splitlines() if not any(d in ln for d in drop)]
    out = "\n".join(lines).strip()
    return out[:MAX_LOG_CHARS]


def _num(x):
    if x is None:
        return None
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return None
    return x


def _as_list(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]


def _as_matrix(x):
    if x is None:
        return None
    if not isinstance(x, list):
        return [[x]]
    if x and not isinstance(x[0], list):
        return [x] if len(x) > 1 else [[x[0]]]
    return x


def path_result(d: dict, names: list, shocks: list) -> dict | None:
    """A perfect-foresight simulation: one list of levels for each variable, starting in period 0."""
    Y, X = _as_matrix(d["y"]) or [], _as_matrix(d.get("x")) or []
    if not d.get("solved") or not Y:
        return None
    first, last = _as_list(d["first"]), _as_list(d["last"])
    if not d.get("lag"):                                    # a model without lags has no period 0
        Y, X = [[a] + y for a, y in zip(first, Y)], [x[:1] + x for x in X]
    return {"kind": "perfect_foresight", "periods": len(Y[0]) - 1 - int(bool(d.get("lead"))),
            "variables": [{"name": n, "values": [_num(v) for v in y], "start": _num(a), "end": _num(b)} for n, y, a, b in zip(names, Y, first, last)],
            "shocks": [{"name": n, "values": [_num(v) for v in x]} for n, x in zip(shocks, X)]}


PRIORS = {1: "beta", 2: "gamma", 3: "normal", 4: "inv_gamma", 5: "uniform", 6: "inv_gamma2", 8: "weibull"}


def estimation_result(e: dict, params: dict) -> dict:
    """Priors, mode, posterior draws and fit in the same form as the browser solver of the DSGE Lab."""
    names, kinds, shape = _as_list(e["names"]), _as_list(e["kinds"]), _as_list(e["shape"]); bayes, rows = any(shape), []
    cx = _as_matrix(e.get("corr")) or []; exo = _as_list(e["exo"]); k3 = 0
    flat = lambda k: _as_list(e.get(k)); pair = lambda k, i: [[_num(v) for v in _as_list(x)] for x in e[k][i]] if e.get(k) and len(e[k]) > i and e[k][i] else None
    drawn = "mean" in e
    for i, (n, k, sh, m, s, p1, p2) in enumerate(zip(names, kinds, shape, flat("mode"), flat("std"), flat("p1"), flat("p2"))):
        label = n
        if k in (1, 2):
            label = f"stderr {n}"
        elif k == 3 and cx:
            label = f"corr {exo[int(cx[k3][0]) - 1]}, {exo[int(cx[k3][1]) - 1]}"; k3 += 1
        r = {"name": label, "kind": {1: "stderr", 2: "stderr", 3: "corr", 4: "corr"}.get(k, "param"), "prior": PRIORS.get(int(sh)) if sh else None,
             "prior_mean": _num(p1) if sh else None, "prior_std": _num(p2) if sh else None, "start": None, "mode": _num(m), "mode_std": _num(s)}
        if pair("prior", i):
            r["prior_density"] = pair("prior", i)
        if drawn:
            r.update({a: _num(flat(b)[i]) for a, b in (("mean", "mean"), ("std", "sd"), ("median", "median"), ("low", "low"), ("high", "high"), ("rhat", "rhat"), ("ess", "ess")) if e.get(b) is not None}); r.setdefault("rhat", None); r.setdefault("ess", None)
            r["density"] = pair("density", i)
            if e.get("trace"):
                r["trace"] = [[_num(v) for v in c] for c in _as_matrix(e["trace"][i])]
        rows.append(r)
    labels = [r["name"] for r in rows]; rows.sort(key=lambda r: r["kind"] != "param")
    f, observed = _num(e.get("fval")), _as_list(e["observed"]); at = "posterior mean" if drawn else "posterior mode" if bayes else "maximum of the likelihood"
    out = {"method": "Bayesian" if bayes else "Maximum likelihood", "observed": observed, "rows": rows, "conf": _num(e.get("conf")) or 0.9, "at": at,
           "log_posterior_mode": -f if bayes and f is not None else None, "log_likelihood": _num(e.get("loglik")) if e.get("loglik") is not None else -f if not bayes and f is not None else None, "laplace": _num(e.get("laplace")),
           "presample": int(e.get("presample") or 0), "wide": e.get("lik_init") == 2, "diffuse": e.get("lik_init") == 3}
    if drawn:
        out.update(draws=int(e["draws"]), chains=int(e["chains"]), burn=int(e["burn"]), acceptance=[_num(v) for v in flat("acceptance")], harmonic_mean=_num(e.get("harmonic")), smc=_num(e.get("smc")))
    if e.get("shocks"):
        out["smoothed_shocks"] = {k: [_num(v) for v in _as_list(x)] for k, x in e["shocks"].items()}
        out["periods"] = len(next(iter(out["smoothed_shocks"].values())))
    if e.get("fitted") and e.get("data"):
        Y, F, trend = (_as_matrix(e[k]) for k in ("data", "fitted", "trend")); num = lambda y: [_num(v) for v in y]
        out["data"], out["fitted"] = {v: num(y) for v, y in zip(observed, Y)}, {v: num(y) for v, y in zip(observed, F)}
        gap = lambda y, z: [a - b for a, b in zip(y, z) if _num(a) is not None and _num(b) is not None]
        out["rmse"] = {v: (math.sqrt(sum(d * d for d in gap(y, z)) / len(gap(y, z))) if gap(y, z) else None) for v, y, z in zip(observed, Y, F)}
        out["constant"] = dict(zip(observed, num(_as_list(e["constant"])))); out["missing"] = sum(v is None for y in out["data"].values() for v in y)
        out["history"] = {v: {n: num(y) for n, y in zip([*exo, "Starting point"], h)} for v, h in zip(observed, e["history"])}
        if any(abs(v or 0) > 1e-12 for y in trend for v in y):
            out["trend"] = {v: num(y) for v, y in zip(observed, trend)}
    if e.get("irf"):
        q, found = e["irf"], []
        for key, mean in q["mean"].items():
            shock = next((x for x in sorted(exo, key=len, reverse=True) if key.endswith("_" + x)), None)
            if shock and any(abs(v or 0) > 1e-12 for v in _as_list(mean)):
                found.append({"variable": key[: -len(shock) - 1], "shock": shock, "values": _as_list(mean), "low": _as_list(q["low"][key]), "high": _as_list(q["high"][key])})
        out["irfs"] = found or None
    if e.get("mode_check"):
        out["mode_check"] = [{"name": r, "at": _num(m), "x": [_num(v) for v in x[0]], "posterior": [_num(v) for v in x[1]], "likelihood": [_num(v) for v in x[2]] if len(x) > 2 else None} for r, m, x in zip(labels, _as_list(e["mode"]), e["mode_check"]) if x]
    if e.get("forecast"):
        q = e["forecast"]; V = [{"name": v, "mean": _as_list(q["mean"][v]), "low": _as_list(q["low"][v]), "high": _as_list(q["high"][v])} for v in q["mean"]]
        V.sort(key=lambda v: observed.index(v["name"]) if v["name"] in observed else len(observed)); out["forecast"] = {"periods": len(V[0]["mean"]), "variables": V}
    return out


def shape_result(raw: dict, log: str) -> dict:
    names = _as_list(raw.get("endo_names"))
    res: dict = {"ok": bool(raw.get("ok")), "log": log}
    if not raw.get("ok"):
        res["error"] = raw.get("error", "Dynare stopped with an error; see the log.")
        return res
    ss = _as_list(raw.get("steady_state"))
    res["steady_state"] = [{"name": n, "value": _num(v)} for n, v in zip(names, ss) if not n.startswith("SUM_")]
    res["parameters"] = [{"name": n, "value": _num(v)}
                         for n, v in zip(_as_list(raw.get("param_names")), _as_list(raw.get("params")))]
    res["shocks"] = _as_list(raw.get("exo_names"))
    if "eig_mod" in raw:
        mods = [float("inf") if float(v) < 0 else float(v) for v in _as_list(raw["eig_mod"])]        # runner.m writes an infinite root as -1
        n_unstable = sum(1 for v in mods if v > 1 + 1e-6)
        n_fwd = int(raw.get("n_forward", 0))
        res["blanchard_kahn"] = {
            "eigenvalue_moduli": [None if v == float("inf") else v for v in mods],
            "n_unstable": n_unstable,
            "n_forward": n_fwd,
            "satisfied": n_unstable == n_fwd,
        }
        if n_unstable != n_fwd:
            why = "no stable solution" if n_unstable > n_fwd else "many stable solutions (indeterminacy)"
            res["notes"] = [f"Blanchard-Kahn conditions are not satisfied: {why}. Impulse responses exist only for a unique stable solution."]
    if raw.get("stopped"):
        res.setdefault("notes", []).append(f"MATLAB code after the solution stopped with this message: {' '.join(str(raw['stopped']).split())[:200]}. The results up to there are shown.")
    if raw.get("households"):
        res["households"] = households_result(raw["households"])
    irfs = {k: v for k, v in (raw.get("irfs") or {}).items() if not k.startswith("SUM_")}
    ss_map = dict(zip(names, ss))
    out_irfs = []
    for key, path in irfs.items():
        for shock in res["shocks"]:
            if key.endswith("_" + shock):
                var = key[: -(len(shock) + 1)]
                out_irfs.append({"variable": var, "shock": shock, "values": _as_list(path),
                                 "steady_state": _num(ss_map.get(var))})
                break
    res["irfs"] = out_irfs
    var_names = _as_list(raw.get("var_names")) or names
    V = _as_matrix(raw.get("var"))
    if V and len(V) == len(var_names):
        # A variable with a unit root has no finite variance: Octave writes NaN, which arrives here as None.
        V = [[_num(v) for v in row] for row in V]
        sd = [None if V[i][i] is None else math.sqrt(max(V[i][i], 0.0)) for i in range(len(V))]
        corr = [[(V[i][j] / (sd[i] * sd[j]) if sd[i] and sd[j] and V[i][j] is not None else None)
                 for j in range(len(V))] for i in range(len(V))]
        res["moments"] = {"variables": var_names, "std": sd, "variance": [V[i][i] for i in range(len(V))],
                          "correlation": corr}
        AC = _as_matrix(raw.get("autocorr"))
        if AC and len(AC) == len(var_names):
            res["moments"]["autocorrelation"] = [[_num(v) for v in row] for row in AC]
    H, hn = _as_matrix(raw.get("hp_var")), _as_list(raw.get("hp_names"))
    if H and len(H) == len(hn):
        sd = [None if H[i][i] is None else math.sqrt(H[i][i]) if H[i][i] > 1e-24 else 0.0 for i in range(len(H))]
        res["hp_moments"] = {
            "variables": hn, "std": sd, "loglinear": bool(raw.get("loglinear")), 
            "autocorrelation": [_num(v) if d else None for v, d in zip(_as_list(raw.get("hp_auto")), sd)],
            "correlation": [[(H[i][j] / (sd[i] * sd[j]) if sd[i] and sd[j] and H[i][j] is not None else None) for j in range(len(H))] for i in range(len(H))]}
    if raw.get("occbin"):
        d = raw["occbin"]
        Y, Z, X, on = (_as_matrix(d[k]) for k in ("y", "linear", "x", "on"))
        T = len(Y[0])
        res["simulation"] = {
            "kind": "occbin", "periods": T,
            "variables": [{"name": n, "values": [a] + [_num(v) for v in y], "linear": [a] + [_num(v) for v in z], "start": a, "end": a}
                          for n, y, z, a in zip(names, Y, Z, _as_list(d["first"]))],
            "shocks": [{"name": n, "values": ([0.0] + x + [0.0] * T)[:T + 1]} for n, x in zip(res["shocks"], X)],
            "binding": {n: [0] + [int(v) for v in b] for n, b in zip(_as_list(d["names"]), on)}}
    if raw.get("estimation"):
        res["estimation"] = estimation_result(raw["estimation"], {})
        for k, what in (("smoother_error", "The smoothed shocks and the one-step-ahead predictions"), ("likelihood_error", "The likelihood at the reported values")):
            if raw["estimation"].get(k):
                res.setdefault("notes", []).append(f"{what} could not be computed: {' '.join(str(raw['estimation'][k]).split())[:200]}.")
    sd = _as_list(raw.get("shock_std"))
    if len(sd) == len(res["shocks"]):
        res["shock_std"] = {k: _num(v) for k, v in zip(res["shocks"], sd)}
    if raw.get("cond"):
        res["conditional_forecast"] = conditional_result(raw["cond"], res["shocks"])
    w = _as_list(raw.get("welfare"))
    if len(w) == 3:
        res["welfare"] = {"steady": None, "mean": _num(w[0]), "from_steady": _num(w[1]), "from_zero": _num(w[2]), "order": 2 if raw.get("order") == 2 else 1}
    if raw.get("osr_params"):
        res["policy"] = {"kind": "osr", "parameters": [{"name": k, "value": _num(v)} for k, v in raw["osr_params"].items()], "loss": _num(raw.get("osr_loss"))}
    mean, g2 = _as_list(raw.get("mean")), _as_list(raw.get("ghs2"))
    if g2 and len(mean) == len(var_names):
        at = {n: i for i, n in enumerate(names)}
        res["second_order"] = {"variables": var_names, "steady_state": [_num(ss[at[n]]) for n in var_names], "mean": [_num(v) for v in mean], "risk": [None if g2[at[n]] is None else g2[at[n]] / 2 for n in var_names]}
        if out_irfs:
            res.setdefault("notes", []).append("At second order Dynare draws random shocks and shows the average difference between two simulated paths, so the responses change a little from run to run.")
    if raw.get("deterministic"):
        res["simulation"] = path_result(raw["deterministic"], names, res["shocks"])
        if not res["simulation"]:
            return {"ok": False, "error": "The simulation did not converge; see the log.", "log": log}
    vd, vn = _as_matrix(raw.get("vd")), _as_list(raw.get("vd_names"))
    if vd and len(vd) == len(vn):
        res["variance_decomposition"] = {"variables": vn, "shocks": res["shocks"], "share": [[_num(v) or 0.0 for v in row] for row in vd]}
    return res


def households_result(h: dict) -> dict:
    """The steady state of the households: how wealth is spread and what they choose."""
    num = lambda y: [_num(v) for v in _as_list(y)]; axis = lambda q: {"name": q["name"], "grid": num(q["grid"]), "share": num(q["share"])}
    names, labels = _as_list(h["names"]), _as_list(h["labels"])
    out = {"states": [axis(q) for q in _as_list(h["states"])], "shocks": [axis(q) for q in _as_list(h["shocks"])], "variables": [{"name": n, "label": t, "mean": m} for n, t, m in zip(names, labels, num(h.get("mean")) or [None] * len(names))]}
    if h.get("choice"):
        out["at"] = num(h["at"])
        for v, c in zip(out["variables"], h["choice"]):
            v["choice"] = [num(y) for y in _as_matrix(c)]
    return out


def conditional_result(c: dict, exo: list[str]) -> dict:
    """conditional_forecast from the steady state. Dynare puts the starting point in front of the forecast."""
    flat = lambda v: [_num(x[0] if isinstance(x, list) else x) for x in (v if isinstance(v, list) else [v])]
    e = {k: flat(v) for k, v in c["shocks"].items()}; n = len(next(iter(e.values()))); out = []; fixed = _as_list(c["fixed"])
    for v, m in c["mean"].items():
        ci = _as_matrix(c["ci"][v])
        if v in fixed or len(c["mean"]) <= 24:
            out.append({"name": v, "mean": flat(m)[1:], "low": [_num(x) for x in ci[0]][1:], "high": [_num(x) for x in ci[1]][1:], "without": flat(c["without"][v])[1:]})
    out.sort(key=lambda q: q["name"] not in fixed); sd = _as_list(c.get("sd"))
    return {"periods": len(out[0]["mean"]), "conf": _num(c.get("conf")) or 0.8, "paths": {q["name"]: [None if x is None else round(x, 6) for x in q["mean"][:n]] for q in out if q["name"] in fixed}, "shocks": list(e), "variables": out, "start": "the steady state", "random_after": False,
            "implied": [{"name": k, "values": v, "std": _num(sd[exo.index(k)]) if k in exo and len(sd) == len(exo) else None} for k, v in e.items()]}


def why_refused(log: str) -> str:
    """The preprocessor's own message (line, column, reason) for a file that Dynare cannot read."""
    m = re.search(r"^error(?: in macro-processor)?: *(.+)$", log, re.M | re.I)
    if not m:
        return ""
    t = re.sub(r"^model\.mod:(\d+)\.(\d+)(?:-[\d.]+)?: *", r"line \1, col \2: ", m.group(1).strip())
    t = re.sub(r"^model\.mod: *", "", t)
    return "Dynare: " + t


def finished(text: str, raw: dict | None, log: str, error: str) -> dict:
    if raw is None:
        return {"ok": False, "solver": "dynare", "error": error, "log": log}
    res = {**shape_result(raw, log), "solver": "dynare"}
    c, plot = res.get("conditional_forecast"), re.search(r"plot_conditional_forecast\s*(?:\([^)]*\))?\s*([^;]*);", text)
    if c and plot and plot.group(1).split():
        want = re.split(r"[\s,]+", plot.group(1).strip())
        c["variables"] = [v for v in c["variables"] if v["name"] in want or v["name"] in c["paths"]]
    if not res["ok"] and "preprocessing failed" in res["error"]:
        res["error"] = why_refused(log) or res["error"]
    return res


def prepare_json(mod: str, data: str) -> str:
    """The file for Dynare: without comments, and with the data that are sent along."""
    text = for_osr(without_comments(mod))
    return json.dumps({"mod": with_data(text) if json.loads(data) else text})


def shape_json(text: str, reply: str) -> str:
    r = json.loads(reply); raw = r.get("raw") or {"ok": False}; log = clean_log(re.sub(r"<a href=[^>]*>|</a>|[\x08{}]\x08?", "", r.get("log") or ""))
    res = finished(text, raw, log, ""); res["folder"], res["machine"] = r.get("folder"), f"Dynare {raw.get('dynare', '')} in MATLAB {raw.get('matlab', '')}"
    if res.get("estimation"):
        res["estimation"]["seconds"] = r.get("seconds")
    return json.dumps(res)
