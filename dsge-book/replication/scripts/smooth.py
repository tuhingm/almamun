"""Kalman filter + Rauch-Tung-Striebel smoother for the Part VII models; filtered and smoothed shocks."""
import numpy as np, est
def filt_smooth(P, Q, Z, data, s0=None):
    n = P.shape[0]; V = Q @ Q.T; S0 = est.lyap(P, V); T = len(data); m = data.shape[1]
    s = np.zeros(n) if s0 is None else s0; Sig = S0
    sp, Sp, sf, Sf, ef = [], [], [], [], []
    for t in range(T):
        sp_ = P @ s; Sp_ = P @ Sig @ P.T + V; F = Z @ Sp_ @ Z.T; v = data[t] - Z @ sp_; Fi = np.linalg.inv(F); K = Sp_ @ Z.T @ Fi
        s = sp_ + K @ v; Sig = Sp_ - K @ F @ K.T; sp.append(sp_); Sp.append(Sp_) if False else Sp.append(Sp_); sf.append(s.copy()); Sf.append(Sig.copy())
        ef.append(Q.T @ Z.T @ Fi @ v)          # E[e_t | d_1..t]  (Q includes the shock standard deviations)
    sp = np.array(sp); sf = np.array(sf); ss = sf.copy()
    for t in range(T - 2, -1, -1):
        J = Sf[t] @ P.T @ np.linalg.pinv(Sp[t + 1]); ss[t] = sf[t] + J @ (ss[t + 1] - sp[t + 1])
    # smoothed shocks by least squares on the state equation
    Qp = np.linalg.pinv(Q); prev = np.vstack([np.zeros(n), ss[:-1]]); es = (Qp @ (ss - prev @ P.T).T).T
    return np.array(ef), es, ss, sf
