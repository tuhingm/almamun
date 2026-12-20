import numpy as np, os, sys
from booklib import *
import hank
T = 250; R = 0.005; KAP = 0.1; PH = 1.5; PY = 0.125; BNK = 0.995; NU0 = 0.0025
F = np.diag(np.ones(T - 1), 1); L = np.diag(np.ones(T - 1), -1); I = np.eye(T)
def run(B, ne=5, sd=0.5, rho=0.95, h=1e-4, TT=T):
    hh = hank.Household(sigma=2.0, ne=ne, rho=rho, sd=sd, na=100, amax=60.0, r=R); beta, c, ap, D, Z = hank.calibrate(hh, B)
    JC, JA = hank.jacobians(hh, beta, (c, ap, D), Z, TT, h=h); return dict(Ar=JA["r"], AZ=JA["Z"], Cr=JC["r"], CZ=JC["Z"]), D, beta
def peg(J, H, B):
    S = np.diag((np.arange(T) < H).astype(float)); Pi_ = KAP * np.linalg.inv(I - BNK * F); Ii = (I - S) @ (PH * Pi_ + PY * I); dnu = S @ (-NU0 * np.ones(T))
    Rr = L @ Ii - Pi_; G = J["Ar"] @ Rr + J["AZ"] @ (I - B * Rr); y = np.linalg.solve(G, -(J["Ar"] - B * J["AZ"]) @ (L @ dnu)); return y, np.linalg.cond(G)
Sg = lambda H: 1
for B in (1.0, 2.5, 5.0):
    J, D, beta = run(B); out = []
    for H in (4, 8, 12, 16):
        y, cn = peg(J, H, B); out.append((H, round(100 * y[0], 2), f"{cn:.1e}"))
    print("B", B, "beta", round(beta, 4), "con", round(100 * D[:, 0].sum(), 1), "mpc0", round(J["CZ"][0, 0], 3), out, flush=True)
# step size of the finite difference
J2, D, beta = run(2.5, h=1e-5)
for H in (8, 16): print("h=1e-5", H, round(100 * peg(J2, H, 2.5)[0][0], 3))
