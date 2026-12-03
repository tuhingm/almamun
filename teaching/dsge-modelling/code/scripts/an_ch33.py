import numpy as np, pandas as pd, time, os
from booklib import *
import hank
N = Nums("33"); T = 250; B = 2.5; R = 0.005; KAP = 0.1; PH = 1.5; PY = 0.125; BNK = 0.995; RHONU = 0.5; NU0 = 0.0025
F = np.diag(np.ones(T - 1), 1); L = np.diag(np.ones(T - 1), -1); I = np.eye(T); Mx = np.linalg.inv(I - BNK * F)
brk_extract("run_ch33_log.txt", "ch33_a", "break33_a.txt")
def build(hh, beta, ss, Z, T_=T):
    key = os.path.join(RES, f"hank_jac_{hh.ne}_{hh.na}_{int(hh.a[-1])}_{T_}.npz")
    if os.path.exists(key):
        z = np.load(key); return {k: z[k] for k in z.files}
    JC, JA = hank.jacobians(hh, beta, ss, Z, T_); out = dict(Cr=JC["r"], CZ=JC["Z"], Ar=JA["r"], AZ=JA["Z"]); np.savez(key, **out); return out
def ge(J, dnu, sh=(0, 0, 0)):
    """linearised GE; sh=(wrong timing, no tax, truncation T); returns dY, dpi, di, dr, dZ"""
    n = len(dnu); Fn = np.diag(np.ones(n - 1), 1); Ln = np.diag(np.ones(n - 1), -1); In = np.eye(n); Mn = np.linalg.inv(In - BNK * Fn)
    Ar, AZ = J["Ar"][:n, :n], J["AZ"][:n, :n]
    Pi_ = KAP * Mn                                      # dpi = Pi_ dY
    Ii = PH * Pi_ + PY * In                              # di = Ii dY + dnu
    Rr = (Ln @ Ii - Pi_) if not sh[0] else (Ii - Fn @ Pi_)
    Rn = Ln if not sh[0] else In
    BB = 0.0 if sh[1] else B
    G = Ar @ Rr + AZ @ (In - BB * Rr); rhs = -(Ar - BB * AZ) @ (Rn @ dnu)
    dY = np.linalg.solve(G, rhs); dpi = Pi_ @ dY; di = Ii @ dY + dnu; dr = Rr @ dY + Rn @ dnu; dZ = dY - BB * dr
    return dY, dpi, di, dr, dZ, G
def rank_seq(dnu, sig=2.0):
    n = len(dnu); Fn = np.diag(np.ones(n - 1), 1); In = np.eye(n); Mn = np.linalg.inv(In - BNK * Fn); Pi_ = KAP * Mn
    G = (In - Fn) + (1 / sig) * (PH * Pi_ + PY * In - Fn @ Pi_); x = np.linalg.solve(G, -(1 / sig) * dnu); return x, Pi_ @ x
nu = NU0 * RHONU ** np.arange(T)
# ---------------- collapse case: one income state, beta = 1/(1+r), all assets equal to B
hh1 = hank.Household(ne=1, sd=0.0, na=100, amax=60.0)
hh1.a = np.sort(np.unique(np.append(hh1.a, B))); hh1.na = len(hh1.a); ib = int(np.where(hh1.a == B)[0][0])
Z1 = 1 - R * B; beta1 = 1 / (1 + R); c1 = (R * hh1.a + Z1)[None, :]; ap1 = hh1.a[None, :].copy(); D1 = np.zeros((1, hh1.na)); D1[0, ib] = 1.0
J1 = build(hh1, beta1, (c1, ap1, D1), Z1)
dY1, dpi1, di1, dr1, dZ1, _ = ge(J1, nu)
x_r, pi_r = rank_seq(nu)
D = pd.read_csv(os.path.join(RES, "irf_rankfg_e_nu.csv")); nq = len(D)
N.set("dyn_rank_hank1", np.abs(100 * dY1[:nq] - D["x"].values).max(), 0); N.d["dyn_rank_hank1"] = f"{np.abs(100*dY1[:nq]-D['x'].values).max():.0e}"; N.d["m:dyn_rank_hank1"] = N.d["dyn_rank_hank1"]
N.d["dyn_rank_seq"] = f"{np.abs(100*x_r[:nq]-D['x'].values).max():.0e}"; N.d["m:dyn_rank_seq"] = N.d["dyn_rank_seq"]
N.d["dyn_pi_hank1"] = f"{np.abs(100*dpi1[:nq]-D['pi'].values).max():.0e}"; N.d["m:dyn_pi_hank1"] = N.d["dyn_pi_hank1"]
N.set("rank_impact", 100 * x_r[0], 3); N.set("hank1_impact", 100 * dY1[0], 3)
# ---------------- the heterogeneous economy
t0 = time.time(); hh = hank.Household(sigma=2.0, ne=5, rho=0.95, sd=0.5, na=100, amax=60.0, r=R)
beta, c_ss, ap_ss, D_ss, Zs = hank.calibrate(hh, B); ss = (c_ss, ap_ss, D_ss)
J = build(hh, beta, ss, Zs); N.set("t_jac", time.time() - t0, 0)
N.set("beta_h", beta, 4); N.set("share_con", 100 * D_ss[:, 0].sum(), 0); N.set("top_mass", D_ss[:, -1].sum(), 0); N.d["top_mass"] = f"{D_ss[:, -1].sum():.0e}"; N.d["m:top_mass"] = N.d["top_mass"]
N.set("mpc0", J["CZ"][0, 0], 3); N.set("mpc4", J["CZ"][:4, 0].sum(), 3); N.set("mpc4_rank", R * 0 + (1 - (1 / (1 + R)) ** 1) * 0 + 1 - (1 - R / (1 + R)) ** 4 if False else 1 - (1 / (1 + R)) ** 0 * 0 + 0, 3) if False else None
N.set("A_ss", (D_ss * ap_ss).sum(), 4); Css = (D_ss * ((1 + R) * hh.a[None, :] + hh.e[:, None] * Zs - ap_ss)).sum(); N.set("C_ss", Css, 6)
# check 2: Jacobian columns sum (permanent change in Z) against the steady-state comparative static
def ss_C(Zn):
    c, ap, Dn = hh.steady(beta, Zn); return (Dn * ((1 + R) * hh.a[None, :] + hh.e[:, None] * Zn - ap)).sum(), (Dn * ap).sum()
hZ = 1e-4; Cp, Ap = ss_C(Zs + hZ); dCdZ = (Cp - Css) / hZ; row = J["CZ"][T // 2, :].sum()
N.set("perm_jac", row, 3); N.set("perm_ss", dCdZ, 3)
# monetary shock
dY, dpi, di, dr, dZ, G = ge(J, nu)
dC = J["Cr"] @ dr + J["CZ"] @ dZ; N.d["walras"] = f"{np.abs(dC - dY).max():.0e}"; N.d["m:walras"] = N.d["walras"]
N.set("hank_impact", 100 * dY[0], 3); N.set("hank_pi0", 100 * dpi[0], 3); N.set("rank_pi0", 100 * rank_seq(nu)[1][0], 3)
N.set("hank_peak", 100 * dY[np.abs(dY).argmax()], 3); N.set("rank_peak", 100 * x_r[np.abs(x_r).argmax()], 3); N.set("hank_cum", 100 * dY[:20].sum(), 2); N.set("rank_cum", 100 * x_r[:20].sum(), 2)
# ---- check 3: linear against nonlinear transition
def nonlinear(k):
    dnu = k * nu; dYl, *_ = ge(J, dnu); Y = np.ones(T) + dYl; Tn = T
    G_ = G
    for it in range(60):
        x = Y - 1; pi_ = KAP * Mx @ x; i_ = PH * pi_ + PY * x + dnu; r_ = R + np.concatenate(([0.0], i_[:-1])) - pi_; Zp = Y - r_ * B
        C, A = hank.path(hh, r_, Zp, beta, ss, T); res = A - B
        if np.abs(res).max() < 1e-10: break
        Y = Y - np.linalg.solve(G_, res)
    return Y - 1, dYl, it, np.abs(res).max()
for k in (1, 10, 40):
    dn, dl, it, rs = nonlinear(k); N.set(f"nl_diff_{k}", 100 * np.abs(dn - dl).max() / np.abs(dl).max(), 2); N.set(f"nl_it_{k}", it, 0); N.set(f"nl_peak_{k}", 100 * dn[np.abs(dn).argmax()], 2); N.set(f"lin_peak_{k}", 100 * dl[np.abs(dl).argmax()], 2); N.set(f"nl_res_{k}", rs, 0); N.d[f"nl_res_{k}"] = f"{rs:.0e}"; N.d[f"m:nl_res_{k}"] = N.d[f"nl_res_{k}"]
# ---------------- peg experiment (Chapter 11, Experiment 2): rate held 25bp (quarterly) below normal for H quarters, Taylor rule afterwards
def ge_peg(Jx, H, rank_sig=None, kap=KAP, bnk=BNK):
    n = T; S = np.diag((np.arange(n) < H).astype(float)); Mn = np.linalg.inv(I - bnk * F); Pi_ = kap * Mn
    Ii = (I - S) @ (PH * Pi_ + PY * I); dnu = S @ (-NU0 * np.ones(n))
    if rank_sig is not None:
        A_ = (I - F) + (1 / rank_sig) * (Ii - F @ Pi_); x = np.linalg.solve(A_, -(1 / rank_sig) * dnu); return x, Pi_ @ x
    Rr = L @ Ii - Pi_; G_ = Jx["Ar"] @ Rr + Jx["AZ"] @ (I - B * Rr); rhs = -(Jx["Ar"] - B * Jx["AZ"]) @ (L @ dnu)
    dY_ = np.linalg.solve(G_, rhs); return dY_, Pi_ @ dY_
pegrows = []; pegH = (1, 2, 4, 8, 12, 16); pegR = {}; pegHk = {}
for H in pegH:
    xr, _ = ge_peg(None, H, rank_sig=2.0); yh, _ = ge_peg(J, H); pegR[H] = 100 * xr[0]; pegHk[H] = 100 * yh[0]
    N.set(f"peg_r_{H}", pegR[H], 2); N.set(f"peg_h_{H}", pegHk[H], 2); N.set(f"peg_ratio_{H}", pegHk[H] / pegR[H], 2)
    pegrows.append([f"{H}", f"{pegR[H]:.2f}", f"{pegHk[H]:.2f}", f"{pegHk[H]/pegR[H]:.2f}"])
table("tab33_peg", ["Quarters of peg $H$", "RANK: output gap today (\\%)", "HANK: output gap today (\\%)", "HANK / RANK"], pegrows, "lrrr")
N.set("peg_grow_r", (pegR[16] / pegR[8]) ** (1 / 8), 2); N.set("peg_grow_h", (pegHk[16] / pegHk[8]) ** (1 / 8), 2)
for H in (2, 4, 8):
    xr, pr = ge_peg(None, H, rank_sig=1.0, kap=0.25 * (1 - 0.99 * 0.75) / 0.75 * 2, bnk=0.99); N.set(f"c11_{H}", 100 * xr[0], 2)

# ---------------- why: the same price path, fed to the HANK households (partial equilibrium), against the RANK household
def peg_paths(H):
    S = np.diag((np.arange(T) < H).astype(float)); Pi_ = KAP * Mx; Ii = (I - S) @ (PH * Pi_ + PY * I); dnu = S @ (-NU0 * np.ones(T))
    A_ = (I - F) + 0.5 * (Ii - F @ Pi_); x = np.linalg.solve(A_, -0.5 * dnu); pi_ = Pi_ @ x; di_ = Ii @ x + dnu; dr_ = L @ di_ - pi_; return x, dr_
for H in (4, 8, 12):
    x_, dr_ = peg_paths(H); dZ_ = x_ - B * dr_
    N.set(f"pe_direct_{H}", 100 * (J["Cr"][0] @ dr_), 2, True); N.set(f"pe_income_{H}", 100 * (J["CZ"][0] @ dZ_), 2, True); N.set(f"pe_total_{H}", 100 * (J["Cr"][0] @ dr_ + J["CZ"][0] @ dZ_), 2, True); N.set(f"pe_rank_{H}", 100 * x_[0], 2, True)
# ---- forward guidance: one-quarter rate cut s quarters ahead announced today
rows = []; fgr = {}
for s in (0, 4, 8, 12, 16):
    dnu = np.zeros(T); dnu[s] = -NU0                       # a 25bp (quarterly) cut at date s
    dYh = ge(J, dnu)[0]; xr, pr = rank_seq(dnu); fgr[s] = (dYh[0], xr[0])
    P_ = pd.read_csv(os.path.join(RES, f"pf_s{s}.csv")); sc = -1                                      # Dynare pf has +0.25 at date s: sign flip
    N.d[f"pf_chk_{s}"] = f"{np.abs(100 * xr[:len(P_)] - sc * P_['x'].values).max():.0e}"; N.d[f"m:pf_chk_{s}"] = N.d[f"pf_chk_{s}"]
    rows.append([f"{s}", f"{100*xr[0]:.3f}", f"{100*dYh[0]:.3f}", f"{dYh[0]/xr[0]:.2f}", f"{100*xr[s]:.3f}", f"{100*dYh[s]:.3f}"])
    N.set(f"fg_r_{s}", 100 * xr[0], 3); N.set(f"fg_h_{s}", 100 * dYh[0], 3); N.set(f"fg_ratio_{s}", dYh[0] / xr[0], 2)
table("tab33_fg", ["Quarters ahead of the cut", "RANK: output today (\\%)", "HANK: output today (\\%)", "HANK / RANK", "RANK: output in the cut quarter (\\%)", "HANK: output in the cut quarter (\\%)"], rows, "lrrrrr")
# ---- silent mistakes
def imp(Jx, sh=(0, 0, 0), n=T): return 100 * ge(Jx, nu[:n], sh)[0][0]
base = imp(J); N.set("base_imp", base, 3)
Jt = {k: v[:40, :40] for k, v in J.items()}; dY40 = ge(Jt, nu[:40])[0]
N.set("trunc_dev", 100 * np.abs(dY40 - dY[:40]).max(), 3); N.set("trunc_dev_rel", 100 * np.abs(dY40 - dY[:40]).max() / np.abs(dY).max(), 1)
dnu16 = np.zeros(40); dnu16[16] = -NU0; N.set("trunc_fg16", 100 * ge(Jt, dnu16)[0][0], 3); dnu16f = np.zeros(T); dnu16f[16] = -NU0; N.set("full_fg16", 100 * ge(J, dnu16f)[0][0], 3)
N.set("time_err", 100 * (imp(J, (1, 0, 0)) / base - 1), 0, True); N.set("time_imp", imp(J, (1, 0, 0)), 3)
N.set("notax_err", 100 * (imp(J, (0, 1, 0)) / base - 1), 0, True); N.set("notax_imp", imp(J, (0, 1, 0)), 3)
# grid too small
hs = hank.Household(sigma=2.0, ne=5, rho=0.95, sd=0.5, na=100, amax=6.0, r=R)
try:
    bs, cs, aps, Ds, Zss = hank.calibrate(hs, B); sss = (cs, aps, Ds); Js = hank.jacobians(hs, bs, sss, Zss, 120); Js = dict(Cr=Js[0]["r"], CZ=Js[0]["Z"], Ar=Js[1]["r"], AZ=Js[1]["Z"])
    N.set("small_top", 100 * Ds[:, -1].sum(), 1); N.set("small_beta", bs, 4); N.set("small_mpc", Js["CZ"][0, 0], 3); N.set("small_imp", 100 * ge(Js, nu[:120])[0][0], 3); N.set("small_err", 100 * (100 * ge(Js, nu[:120])[0][0] / base - 1), 0, True)
except Exception as e:
    N.d["small_top"] = "failed: " + str(e)[:60]
# loud failure of the steady state: B far too large
hb = hank.Household(sigma=2.0, ne=5, rho=0.95, sd=0.5, na=100, amax=60.0, r=R)
try: hank.calibrate(hb, 400.0)
except Exception as e: open(os.path.join(OUT, "break33_b.txt"), "w").write("ERRMSG: " + type(e).__name__ + ": " + str(e) + "\n")
# tables
rows = [["Interest rate $r$ (quarterly)", f"{R}"], ["Bonds $B$ (quarters of output)", f"{B}"], ["Calibrated discount factor $\\beta$", N.d["beta_h"]], ["Share of households at the borrowing limit (\\%)", N.d["share_con"]], ["Marginal propensity to consume out of a one-off income gain: quarter 1", N.d["mpc0"]], ["Marginal propensity to consume, first four quarters", N.d["mpc4"]]]
table("tab33_ss", ["Steady state of the heterogeneous economy", "Value"], rows, "lr")
rows = [["Impact on output (\\%)", N.d["rank_impact"], N.d["hank1_impact"], N.d["hank_impact"]], ["Impact on inflation (\\%)", N.d["rank_pi0"], f"{100*dpi1[0]:.3f}", N.d["hank_pi0"]], ["Peak output response (\\%)", N.d["rank_peak"], f"{100*dY1[np.abs(dY1).argmax()]:.3f}", N.d["hank_peak"]], ["Sum of output over 20 quarters (\\%)", N.d["rank_cum"], f"{100*dY1[:20].sum():.2f}", N.d["hank_cum"]]]
table("tab33_irf", ["25bp (quarterly) policy shock, persistence 0.5", "RANK (Dynare)", "HANK, one income state", "HANK, five income states"], rows, "lrrr")
N.write()
import matplotlib.pyplot as plt
f, ax = plt.subplots(1, 3, figsize=(10, 2.9)); q = np.arange(30)
ax[0].plot(q, 100 * x_r[:30], color=COL[0], label="RANK"); ax[0].plot(q, 100 * dY[:30], "--", color=COL[1], label="HANK (5 states)"); ax[0].plot(q, 100 * dY1[:30], ":", color="k", label="HANK (1 state)"); ax[0].set_title("output after a rate rise", fontsize=8); ax[0].legend(fontsize=7, frameon=False); ax[0].set_xlabel("quarters")
ax[1].semilogy(list(pegH), [pegR[H] for H in pegH], "o-", color=COL[0], label="RANK"); ax[1].semilogy(list(pegH), [pegHk[H] for H in pegH], "s--", color=COL[1], label="HANK"); ax[1].set_title("output gap today, rate held down H quarters (%)", fontsize=8); ax[1].set_xlabel("H, quarters of peg"); ax[1].legend(fontsize=7, frameon=False)
q40 = np.arange(40); ax[2].plot(q40, J["CZ"][:40, 0], color=COL[1], label="HANK (5 states)"); ax[2].plot(q40, J1["CZ"][:40, 0], color=COL[0], label="one state"); ax[2].set_title("spending after a one-off income gain", fontsize=8); ax[2].set_xlabel("quarters"); ax[2].legend(fontsize=7, frameon=False)
f.tight_layout(); f.savefig(os.path.join(FIG, "hank_fg.pdf")); plt.close(f)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
