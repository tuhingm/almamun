# Lab 33: steady state and spending channel of the one-asset heterogeneous-household model (own code, endogenous grid). Illustrative calibration.
import numpy as np, hank
R, B = 0.005, 2.5
hh = hank.Household(sigma=2.0, ne=5, rho=0.95, sd=0.5, na=100, amax=60.0, r=R)
beta, c, ap, D, Z = hank.calibrate(hh, B); ss = (c, ap, D)
print("calibrated discount factor %.4f  (representative household: %.4f)" % (beta, 1 / (1 + R)))
print("end-of-period assets %.4f (target %.1f); consumption %.6f (output 1)" % ((D * ap).sum(), B, (D * c).sum()))
print("share of households at the borrowing limit: %.0f%%" % (100 * D[:, 0].sum()))
JC, JA = hank.jacobians(hh, beta, ss, Z, 60)
cz = JC["Z"][:, 0]                      # consumption response to a one-off unit income gain at date 0
print("marginal propensity to consume: quarter 1 %.3f, first four quarters %.3f" % (cz[0], cz[:4].sum()))
