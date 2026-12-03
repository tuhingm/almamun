# Lab 35: a one-hidden-layer network trained on the Euler residual of the Brock-Mirman model (exact savings rate alpha*beta). numpy only, own code.
import numpy as np, ml
S0 = ml.exact_s(); print("exact savings rate %.4f, steady-state capital %.4f" % (S0, ml.KSS))
r = np.random.default_rng(0); lk, la = r.uniform(-.4, .4, 1500), r.uniform(-.14, .14, 1500)
def simpath(th, T=300, seed=11):
    g = np.random.default_rng(seed); k_ = 0.0; A_ = 0.0; P = []
    for t in range(T):
        y = np.exp(A_) * (ml.KSS * np.exp(k_)) ** ml.AL; s = float(ml.net(th, 8, np.array([k_]), np.array([A_]))[0])
        k_ = np.log(s * y / ml.KSS); A_ = ml.RHO * A_ + ml.SIG * g.standard_normal(); P.append((k_, A_))
    return np.array(P)
print("seed  final loss  max policy error  max residual in box  max |log k| on a simulated path  max residual on that path")
for sd in range(1, 11):
    th, f, nit = ml.train(8, sd, lk, la); a, b = np.random.default_rng(99).uniform(-.4, .4, 10000), np.random.default_rng(98).uniform(-.14, .14, 10000)
    err = np.abs(ml.net(th, 8, a, b) - S0).max(); R = np.abs(ml.resid(th, 8, a, b)).max(); P = simpath(th); Rp = np.abs(ml.resid(th, 8, P[100:, 0], P[100:, 1])).max()
    print("%4d  %9.0e  %16.4f  %19.0e  %30.2f  %26.0e" % (sd, f, err, R, np.abs(P[:, 0]).max(), Rp), flush=True)
