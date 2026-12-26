#!/usr/bin/env python3
"""Published papers rebuilt with the DSGE Model Maker: solve every file with Dynare and with the solver of the site, and write results.json for build.py.
usage: python3 tools/replications/model_maker/compare.py DSGE_mod_FOLDER      (J. Pfeifer's collection holds the authors' file of Smets and Wouters)"""
import json, pathlib, re, subprocess, sys, tempfile
import numpy as np
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parents[2]; M = ROOT / "dsge-guide/models/replications/model_maker"
sys.path.insert(0, str(ROOT / "oes/dsge")); import solver
QUIET = "stoch_simul(order=1, irf=0, nograph, noprint);"

def dynare(text):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "m.mod").write_text(text, encoding="utf-8"); subprocess.run(["octave", "--no-gui", str(H / "run_one.m"), "m"], cwd=d, capture_output=True); r = json.loads((pathlib.Path(d) / "m.json").read_text())
    if not r["ok"]: return None
    n = len(r["order"]); r["order"] = [int(i) - 1 for i in r["order"]]; r["name"] = [r["vars"][i] for i in r["order"]]; r["ss"] = dict(zip(r["vars"], r["ys"]))
    for k in ("ghx", "ghu"): r[k] = np.array(r[k], float).reshape(n, -1)
    s = slice(r["nstatic"], r["nstatic"] + r["nspred"]); r["A"], r["B"] = r["ghx"][s], r["ghu"][s]; r["S"] = np.array(r["Sigma"], float).reshape(len(r["exo"]), -1); return r
def sd(r):
    V, A = r["B"] @ r["S"] @ r["B"].T, r["A"].copy()
    for _ in range(60): V = V + A @ V @ A.T; A = A @ A
    C = r["ghx"] @ V @ r["ghx"].T + r["ghu"] @ r["S"] @ r["ghu"].T; return {v: float(np.sqrt(max(C[i, i], 0)) / abs(r["ss"][v]) * 100) for i, v in enumerate(r["name"]) if r["ss"][v]}
def irf(r, shock, size, n=40):
    u = np.zeros(len(r["exo"])); u[r["exo"].index(shock)] = size; o, s = [r["ghu"] @ u], r["B"] @ u
    for _ in range(n - 1): o.append(r["ghx"] @ s); s = r["A"] @ s
    return {v: np.array([q[i] for q in o]) for i, v in enumerate(r["name"])}
def quiet(f): return re.sub(r"stoch_simul\([^)]*\)[^;]*;", QUIET, (M / f"{f}.mod").read_text(encoding="utf-8"))
def site(f, d):
    """largest relative gap between Dynare's standard deviations and those of the solver of the site"""
    j = json.loads(solver.run_json((M / f"{f}.mod").read_text(encoding="utf-8"))); assert j["ok"], j.get("error"); m = j["moments"]; s = dict(zip(m["variables"], m["std"])); ss = {q["name"]: q["value"] for q in j["steady_state"]}
    return max(abs(s[v] / abs(ss[v]) * 100 - d[v]) / d[v] for v in d if d[v] > 1e-6 and v in s)
OUT, gap = {}, []
# --------------------------------------------------------------------------- Hansen: 115 quarters, HP filter, as in the paper; 20,000 samples instead of 100
def hansen(f, N=20000, T=115):
    r = dynare(quiet(f)); gap.append(site(f, sd(r))); g = np.random.default_rng(1985); L = np.sqrt(np.diag(r["S"])); ix = [r["name"].index(v) for v in ("y", "c", "i", "k", "n")]; s = np.zeros((N, r["A"].shape[0])); x = np.zeros((N, T + 1, 5))
    for t in range(-600, T + 1):
        e = g.standard_normal((N, len(L))) * L
        if t >= 0: x[:, t] = s @ r["ghx"][ix].T + e @ r["ghu"][ix].T
        s = s @ r["A"].T + e @ r["B"].T
    x /= np.array([r["ss"][v] for v in ("y", "c", "i", "k", "n")]); z = np.concatenate([x[:, 1:, :3], x[:, :-1, 3:4], x[:, 1:, 4:5], x[:, 1:, :1] - x[:, 1:, 4:5], x[:, 1:, 3:4]], 2)   # capital: at the start of the quarter
    D = np.zeros((T - 2, T))
    for i in range(T - 2): D[i, i:i + 3] = [1, -2, 1]
    h = z - np.einsum("ts,nsk->ntk", np.linalg.inv(np.eye(T) + 1600 * D.T @ D), z); h -= h.mean(1, keepdims=True); s = h.std(1, ddof=1) * 100; c = (h * h[:, :, :1]).sum(1) / np.sqrt((h ** 2).sum(1) * (h[:, :, :1] ** 2).sum(1))
    return [dict(v=v, sd=float(s[:, i].mean()), sd_e=float(s[:, i].std()), cy=float(c[:, i].mean()), cy_e=float(c[:, i].std())) for i, v in enumerate(["y", "c", "i", "k", "n", "p", "k_end"])]
OUT["hansen"] = {k: hansen("hansen_1985_" + k) for k in ("divisible", "indivisible")}
# --------------------------------------------------------------------------- Ascari and Sbordone
OUT["ascari"] = {}
for p in (0, 4):
    r = dynare(quiet(f"ascari_sbordone_2014_{p}")); d = sd(r); gap.append(site(f"ascari_sbordone_2014_{p}", d)); OUT["ascari"][p] = dict(y=d["y"], pi=d["pi"])
OUT["ascari"]["stable_at_6"] = dynare(quiet("ascari_sbordone_2014_6")) is not None
# --------------------------------------------------------------------------- Galí and Monacelli
OUT["gm"] = {}
for k in ("cpi", "peg"):
    d = sd(dynare(quiet("gali_monacelli_2005_" + k))); gap.append(site("gali_monacelli_2005_" + k, d)); OUT["gm"][k] = {v: d[v] for v in ("y", "pih", "pi", "R", "tot", "dep")}
# --------------------------------------------------------------------------- Smets and Wouters: the authors' file with the same settings
t = (pathlib.Path(sys.argv[1]) / "Smets_Wouters_2007/Smets_Wouters_2007_45.mod").read_text(encoding="latin1"); a = re.search(r"^model ?\(linear\)", t, re.M).start(); b = t.index("\nend;", a) + 5
mode = dict(l.split() for l in (H.parent / "smets_wouters_authors_mode.txt").read_text().splitlines() if l and l[0] != "#"); mode = {k: v for k, v in mode.items() if k[:3] != "sd_" and k != "laplace"}
mode.update(csigma="1", crdy="0", cgy="0", cmap="0", cmaw="0", crhoms="0"); T = [("ea", "e_a"), ("eb", "e_rp"), ("eg", "e_g"), ("eqs", "e_i"), ("em", "e_m"), ("epinf", "e_p"), ("ew", "e_w")]
tail = "\nsteady;\nshocks;\n" + "".join(f"var {s}; stderr 1;\n" for s, _ in T) + "end;\n" + QUIET + "\n"; pre = t[:a] + "\n" + "".join(f"{k} = {v};\n" for k, v in mode.items()); mod = t[a:b]
fixed = mod.replace("cikbar*cgamma^2*csadjcost*qs", "cikbar*cgamma^2*csadjcost*(1+cbetabar*cgamma)*qs").replace("(cikbar)*(cgamma^2*csadjcost)*qs", "(cikbar)*(cgamma^2*csadjcost)*(1+cbetabar*cgamma)*qs"); assert fixed.count("(1+cbetabar*cgamma)*qs") == 2
mm = dynare(quiet("smets_wouters_2007_separable")); gap.append(site("smets_wouters_2007_separable", sd(mm)))
V = dict(y="y", c="c", inve="i", lab="n", w="w", pinf="pi", r="R", zcap="u", kp="k", yf="y_f"); ref = dict(ea="y", eb="c", eg="y", eqs="inve", em="y", epinf="pinf", ew="w"); OUT["sw"] = {}
for tag, m in (("as distributed", mod), ("corrected", fixed)):
    A = dynare(pre + "\n" + m + tail); OUT["sw"][tag] = {}
    for s, q in T:
        x, z = irf(A, s, 1), irf(mm, q, 0.01); z = {v: z[w] / mm["ss"][w] for v, w in V.items()}; k = x[ref[s]][0] / z[ref[s]][0]      # the two files measure a shock in other units
        OUT["sw"][tag][s] = max(float(np.abs(x[v] - k * z[v]).max() / np.abs(x[v]).max()) for v in V if np.abs(x[v]).max() > 1e-9)
# --------------------------------------------------------------------------- hand-to-mouth households: Bilbiie and Straub; Galí, López-Salido and Vallés
def put(f, **p):
    s = (M / f"{f}.mod").read_text(encoding="utf-8")
    for k, v in p.items(): s, n = re.subn(rf"^{k} = [^;]*;", f"{k} = {v:.12f};", s, flags=re.M); assert n == 1, k
    return re.sub(r"stoch_simul\([^)]*\)[^;]*;", QUIET, s)
unique = lambda f, **p: dynare(put(f, **p)) is not None
def edge(g, a, b, n=11):
    assert g(a) and not g(b)
    for _ in range(n):
        m = (a + b) / 2; a, b = (m, b) if g(m) else (a, m)
    return (a + b) / 2
F = "bilbiie_straub_2012"; OUT["bilbiie"] = []
def slope(lam, phi, rule):
    r = dynare(put(F, lam=lam, varphi=phi, phipi=rule));
    if r is None: return None
    x = irf(r, "e_m", 0.0025, 2); return float((x["y"][0] - x["y"][1]) / r["ss"]["y"] / (x["R"][0] / r["ss"]["R"] - x["pi"][1] / r["ss"]["pi"]))
for phi in (1, 3):
    for lam in (0.1, 0.25, 0.4, 0.5, 0.7):
        d = (1 - lam * (1 + phi / 1.2)) / (1 - lam); OUT["bilbiie"].append(dict(phi=phi, lam=lam, formula=-1 / d, here=next((s for s in (slope(lam, phi, q) for q in ((1.5,) if d > 0 else (0.5, 0, 5, 20, 100))) if s is not None), None)))
F2 = "gali_lopezsalido_valles_2004"; OUT["glv"] = dict(share=edge(lambda l: unique(F2, lam=l, phipi=1.001), 0.4, 0.75), rule=edge(lambda f: not unique(F2, lam=2 / 3, phipi=f), 1.5, 15, 12))
for f in (F, F2, "bernanke_gertler_gilchrist_1999", "bernanke_gertler_gilchrist_1999_fixed"): gap.append(site(f, sd(dynare(quiet(f)))))
# --------------------------------------------------------------------------- Bernanke, Gertler and Gilchrist
import accelerator
z = []
for s in ("", "_fixed"): r = dynare(quiet("bernanke_gertler_gilchrist_1999" + s)); x = irf(r, "e_m", 0.000625, 1); z.append([float(x[v][0] / r["ss"][v]) for v in ("y", "i")])
OUT["bgg"] = dict(here=[a / b for a, b in zip(*z)], steps={k: accelerator.ratios(solver, **o) for k, o in accelerator.STEPS})
OUT["site_gap"] = max(gap); OUT["files"] = len(gap)
(H / "results.json").write_text(json.dumps(OUT, indent=1)); print(json.dumps(OUT, indent=1))
