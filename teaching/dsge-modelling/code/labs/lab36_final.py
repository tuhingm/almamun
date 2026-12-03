# Lab 36: the ministry's question. Small NK model, interest smoothing 0.7, persistent rule shock of 1 pp annualised (0.25 per quarter). Own solver.
import numpy as np
from own_solver import solve
b, k, fp, fx, ri = 0.99, 0.17, 1.5, 0.125, 0.7
def irf(rho_m, H=40, size=0.25):
    A0 = np.zeros((4, 4)); A1 = np.zeros((4, 4)); A2 = np.zeros((4, 4)); B = np.zeros((4, 1))
    A0[0, 0] = b; A1[0, 0] = -1; A1[0, 1] = k                                  # pi = b E pi' + k x
    A0[1, 1] = 1; A0[1, 0] = 1; A1[1, 1] = -1; A1[1, 2] = -1                   # x = E x' - (i - E pi')
    A1[2, 2] = -1; A2[2, 2] = ri; A1[2, 0] = (1 - ri) * fp; A1[2, 1] = (1 - ri) * fx; A1[2, 3] = 1   # i rule with shock v
    A1[3, 3] = -1; A2[3, 3] = rho_m; B[3, 0] = size                             # v = rho_m v(-1) + eps
    P, Q, w = solve(A0, A1, A2, B); y = Q[:, 0].copy(); out = []
    for h in range(H): out.append(y.copy()); y = P @ y
    return np.array(out)                                                       # columns: pi, x, i, v
print("rho_m   output gap   inflation (annualised)   policy rate (annualised)   sum of output gap, 40 quarters")
for rm in (0, 0.5, 0.8, 0.9, 0.95):
    y = irf(rm); print("%5.2f   %10.2f   %21.2f   %24.2f   %30.1f" % (rm, y[0, 1], 4 * y[0, 0], 4 * y[0, 2], y[:, 1].sum()))
