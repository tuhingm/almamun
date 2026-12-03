# Lab 30: Bayes factors from the four log marginal likelihoods (Laplace values from the lecture's table; computed with the book's Dynare and Python runs).
import numpy as np
lap = {("A", "base"): -366.72, ("A", "ext"): -375.55, ("B", "base"): -298.09, ("B", "ext"): -273.44}
kern = {("A", "base"): -343.62, ("A", "ext"): -348.04, ("B", "base"): -274.19, ("B", "ext"): -246.42}
for d, nm in (("A", "baseline true"), ("B", "habit and indexation true")):
    lbf = lap[(d, "ext")] - lap[(d, "base")]; dk = kern[(d, "ext")] - kern[(d, "base")]
    post = 1 / (1 + np.exp(-lbf))                                        # equal prior odds
    print("data %s (%s): log Bayes factor ext/base %+.2f; kernel difference %+.2f; volume penalty %+.2f; P(ext | data) = %.4f%%" % (d, nm, lbf, dk, lbf - dk, 100 * post))
print("different samples (first 20 dropped for one model only) shifts the log Bayes factor from %+.2f to %+.2f" % (24.65, 24.65 + 21.70))
