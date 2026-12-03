import numpy as np, pandas as pd, warnings, time, re, traceback
from booklib import *
import gm
from numpy.polynomial import chebyshev as C
N = Nums("25")
kss = gm.kss; kb = (0.3 * kss, 3.2 * kss); ab = (-0.7, 0.7)
# perturbation numbers from Chapter 22
n22 = open(os.path.join(TAB, "nums_22.tex")).read()
def p22(k): return float(re.search(r"v:%s\\endcsname\{([^}]*)\}" % k, n22).group(1).replace("$", ""))
pert = {s: (p22(f"bm{s}_o1"), p22(f"bm{s}_o2")) for s in (5, 20, 50)}
rows = []; res = {}
def add(label, setting, nunk, tt, it, pol):
    rel, ee = gm.test_errors(pol); ir = [gm.irf_error(pol, s / 100) for s in (5, 20, 50)]
    rows.append([label, setting, str(nunk), f"{tt:.2f}", str(it), f"{100*rel:.4f}", f"${ee:.1f}$"] + [f"{x:.3f}" for x in ir]); return rel, ee, ir
for deg in (4, 6, 8, 12):
    M, coef, it, tt, d = gm.solve_cheb(deg, kb, ab); pol = lambda k, a, M=M, coef=coef: M.ev(coef, k, a)
    rel, ee, ir = add("Chebyshev, levels", f"degree {deg}", (deg + 1) ** 2, tt, it, pol); res[("ch", deg)] = (rel, ee, ir, tt, it)
for nk, na in ((20, 15), (50, 31), (100, 61)):
    S, it, tt, d = gm.solve_grid(nk, na, kb, ab); pol = lambda k, a, S=S: gm.ev_grid(S, k, a)
    rel, ee, ir = add("Grid, bilinear", f"{nk}$\\times${na}", nk * na, tt, it, pol); res[("gr", nk)] = (rel, ee, ir, tt, it)
M, coef, it, tt, d = gm.solve_cheb(4, kb, ab, logs=True); polL = lambda k, a: M.ev(coef, k, a)
rel, ee, ir = add("Chebyshev, logs", "degree 4", 25, tt, it, polL); res["logs"] = (rel, ee, ir, tt, it)
rows.append(["1st-order perturbation", "Chapter 22", "--", "--", "--", "--", "--"] + [f"{pert[s][0]:.3f}" for s in (5, 20, 50)])
rows.append(["2nd order, pruned", "Chapter 22", "--", "--", "--", "--", "--"] + [f"{pert[s][1]:.3f}" for s in (5, 20, 50)])
table("tab25_main", ["Method", "Setting", "Unknowns", "Seconds", "Iterations", "Max policy error (\\%)", "Euler error ($\\log_{10}$)", "IRF 5\\%", "IRF 20\\%", "IRF 50\\%"], rows, "llrrrrrrrr")
for deg in (4, 8, 12):
    r = res[("ch", deg)]; N.set(f"c{deg}_rel", 100 * r[0], 4); N.set(f"c{deg}_ee", r[1], 1, True); N.set(f"c{deg}_t", r[3], 2); N.set(f"c{deg}_it", r[4], 0)
    for s, v in zip((5, 20, 50), r[2]): N.set(f"c{deg}_i{s}", v, 3)
for nk in (20, 100):
    r = res[("gr", nk)]; N.set(f"g{nk}_rel", 100 * r[0], 4); N.set(f"g{nk}_t", r[3], 1)
    for s, v in zip((5, 20, 50), r[2]): N.set(f"g{nk}_i{s}", v, 3)
r = res["logs"]; N.set("log_rel", r[0], 0); N.d["log_rel"] = f"{r[0]:.0e}"; N.d["m:log_rel"] = N.d["log_rel"]
for s in (5, 20, 50): N.set(f"p1_{s}", pert[s][0], 3); N.set(f"p2_{s}", pert[s][1], 3)
N.set("kss", kss, 4)
# ---- cross-check of the two methods against each other (no exact solution used)
M8, c8, *_ = gm.solve_cheb(10, kb, ab); S100, *_ = gm.solve_grid(100, 61, kb, ab)
k = np.linspace(.5, 2.2, 41) * kss; a = np.linspace(-.5, .5, 41); K, A = np.meshgrid(k, a, indexing="ij")
N.set("x_diff", 100 * np.abs(M8.ev(c8, K, A) / gm.ev_grid(S100, K, A) - 1).max(), 4)
# ---- the sweep for the figure
sizes = [5, 10, 20, 30, 50]; fig = {}
for deg in (4, 8, 12):
    M, coef, *_ = gm.solve_cheb(deg, kb, ab); fig[deg] = [gm.irf_error(lambda k, a: M.ev(coef, k, a), s / 100) for s in sizes]
# ---- breaks
def run(f):
    with warnings.catch_warnings(record=True) as W:
        warnings.simplefilter("always")
        try: out = f(); err = None
        except Exception as e: out = None; err = f"{type(e).__name__}: {e}"
    return out, err, [f"{w.category.__name__}: {w.message}" for w in W]
# loud 1: bisection result shape (scipy-style) - wrong shapes into chebval2d
_, e1, _ = run(lambda: C.chebval2d(np.ones(3), np.ones(4), np.ones((5, 5))))
open(os.path.join(OUT, "break25_a.txt"), "w").write((e1 or "no error") + "\n")
# loud 2: a coefficient matrix of the wrong size passed to the evaluator
_, e2, w2 = run(lambda: gm.Cheb(6, kb, ab).fit(np.ones(50), gm.Cheb(6, kb, ab).nodes()))
open(os.path.join(OUT, "break25_b.txt"), "w").write((e2 or "no error") + "\n")
# loud-ish 3: a bracket that allows negative consumption (no cap at y), warnings printed
def nocap():
    M = gm.Cheb(8, kb, ab); K, A, z = M.grid(); y = np.exp(A) * K ** gm.al
    coef = M.fit(0.3 * y, z)
    for it in range(30):
        res = gm.euler_resid_factory(lambda kq, aq: M.ev(coef, kq, aq), K, A, 7)
        new = gm.scalar_solve(lambda kp_: -res(kp_), np.full_like(K, kb[0]), np.full_like(K, kb[1]))
        coef = M.fit(new, z)
    return M, coef
out3, e3, w3 = run(nocap)
open(os.path.join(OUT, "break25_c.txt"), "w").write("\n".join(sorted(set((w3 or []) + ([e3] if e3 else []))))[:600] + "\n")
if out3 is not None:
    M3, c3 = out3; rel3, ee3 = gm.test_errors(lambda k, a: M3.ev(c3, k, a)); N.set("nc_rel", 100 * rel3, 1); N.set("nc_ee", ee3, 1, True)
else: N.set("nc_rel", float("nan")); N.set("nc_ee", float("nan"))
N.set("nc_nw", len(set(w3)), 0)
# silent 1: narrow capital domain (k in 0.7-1.3 kss); and, for contrast, a narrow shock domain
Mn, cn, itn, ttn, dn = gm.solve_cheb(8, (0.7 * kss, 1.3 * kss), ab); poln = lambda k, a: Mn.ev(cn, k, a)
rel_in, ee_in = gm.test_errors(poln, kr=(0.72, 1.28)); N.set("nar_rel_in", 100 * rel_in, 2); N.set("nar_ee_in", ee_in, 1, True)
for s_ in (5, 20, 50): N.set(f"nar_i{s_}", gm.irf_error(poln, s_ / 100), 1 if s_ < 50 else 0)
N.set("nar_conv", dn, 0); N.d["nar_conv"] = f"{dn:.0e}"; N.d["m:nar_conv"] = N.d["nar_conv"]
Ma, ca, *_ = gm.solve_cheb(8, kb, (-0.1, 0.1)); pola = lambda k, a: Ma.ev(ca, k, a)
for s_ in (20, 50): N.set(f"nara_i{s_}", gm.irf_error(pola, s_ / 100), 3)
# silent 2: loose tolerance
Ml, cl, itl, ttl, dl = gm.solve_cheb(8, kb, ab, loose=1e-2); poll = lambda k, a: Ml.ev(cl, k, a)
rl, el = gm.test_errors(poll); N.set("loose_it", itl, 0); N.set("loose_rel", 100 * rl, 2); N.set("loose_ee", el, 1, True)
# silent 3: wrong beta in the solver; the Euler check with the same wrong beta versus with the right one
Mb, cb, itb, ttb, db = gm.solve_cheb(8, kb, ab, beta=0.95); polb = lambda k, a: Mb.ev(cb, k, a)
rb, eb = gm.test_errors(polb); N.set("wb_rel", 100 * rb, 1); N.set("wb_ee_right", eb, 1, True)
def test_with_beta(pol, b):
    old = gm.be; gm.be = b
    try: return gm.test_errors(pol)[1]
    finally: gm.be = old
N.set("wb_ee_same", test_with_beta(polb, 0.95), 1, True)
# silent 4: a single quadrature node (certainty equivalent)
def nq1():
    M = gm.Cheb(8, kb, ab); K, A, z = M.grid(); y = np.exp(A) * K ** gm.al; coef = M.fit(0.3 * y, z)
    for it in range(30):
        res = gm.euler_resid_factory(lambda kq, aq: M.ev(coef, kq, aq), K, A, 1)
        new = gm.scalar_solve(lambda kp_: -res(kp_), np.full_like(K, kb[0]), np.minimum(kb[1], y - 1e-9)); coef = M.fit(new, z)
    return M, coef
Mq, cq = nq1(); rq, eq = gm.test_errors(lambda k, a: Mq.ev(cq, k, a)); N.set("nq1_rel", 100 * rq, 4); N.set("nq1_ee", eq, 1, True)
N.write()
import matplotlib.pyplot as plt
f, ax = plt.subplots(1, 2, figsize=(9, 2.9))
ax[0].plot([5, 20, 50], [pert[s][0] for s in (5, 20, 50)], "o--", color=COL[0], label="1st order"); ax[0].plot([5, 20, 50], [pert[s][1] for s in (5, 20, 50)], "s-", color=COL[1], label="2nd, pruned")
for deg, st in ((4, ":"), (8, "-"), (12, "-")): ax[0].plot(sizes, fig[deg], st, marker="^", color=COL[2 if deg != 12 else 4], label=f"Chebyshev {deg}", ms=3)
ax[0].set_yscale("log"); ax[0].set_xlabel("shock to $\\log A$ (%)"); ax[0].set_ylabel("max error in $k$ path (pp)"); ax[0].legend(fontsize=6.5, frameon=False); ax[0].set_title("Accuracy against the exact solution", fontsize=8)
kk = np.linspace(.4, 3.0, 100) * kss; Mq_, cq_, *_ = gm.solve_cheb(8, kb, ab)
ax[1].plot(kk / kss, gm.exact(kk, 0 * kk), color="k", label="exact"); ax[1].plot(kk / kss, Mq_.ev(cq_, kk, 0 * kk), color=COL[1], ls="--", label="Chebyshev 8"); ax[1].plot(kk / kss, Mn.ev(cn, kk, 0 * kk), color=COL[4], ls=":", label="narrow $k$ domain")
ax[1].set_xlabel("$k/k_{ss}$"); ax[1].set_title("Policy $k'(k)$ at $A=1$", fontsize=8); ax[1].legend(fontsize=6.5, frameon=False)
f.tight_layout(); f.savefig(os.path.join(FIG, "gm_err.pdf")); plt.close(f)
print({k: v for k, v in N.d.items() if not k.startswith("m:")}); print(open(os.path.join(OUT,"break25_a.txt")).read(), open(os.path.join(OUT,"break25_b.txt")).read(), open(os.path.join(OUT,"break25_c.txt")).read())
