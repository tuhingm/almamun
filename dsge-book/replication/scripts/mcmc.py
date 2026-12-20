import numpy as np, json, sys, time
from multiprocessing import Pool
import est, bayes
d = np.loadtxt('../results/est_data.csv', delimiter=',', skiprows=1)
M = json.load(open('../results/bayes_mode.json')); mode = np.array(M['mode'])
def hess(f, x, h=1e-3):
    n = len(x); H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            a = x.copy(); b = x.copy(); c = x.copy(); e = x.copy(); a[i] += h; a[j] += h; b[i] += h; b[j] -= h; c[i] -= h; c[j] += h; e[i] -= h; e[j] -= h
            H[i, j] = H[j, i] = (f(a) - f(b) - f(c) + f(e)) / (4 * h * h)
    return H
f = lambda z: bayes.logpost(np.exp(z), d)
H = -hess(f, np.log(mode)); Sig = np.linalg.inv(H); L = np.linalg.cholesky(Sig * 2.38 ** 2 / 9)
def chain(args):
    seed, n, scale = args; rng = np.random.default_rng(seed)
    while True:
        z = np.log(mode) + 0.25 * rng.standard_normal(9)
        if np.isfinite(f(z)): break
    lp = f(z); out = np.zeros((n, 9)); acc = 0
    for t in range(n):
        zn = z + scale * (L @ rng.standard_normal(9)); lpn = f(zn)
        if np.log(rng.random()) < lpn - lp: z, lp = zn, lpn; acc += 1
        out[t] = np.exp(z)
    return out, acc / n
if __name__ == "__main__":
    t0 = time.time(); n = int(sys.argv[1]); scale = float(sys.argv[2]); tag = sys.argv[3]
    with Pool(2) as p: res = p.map(chain, [(s, n, scale) for s in (11, 12, 13, 14)])
    np.save(f'../results/chains_{tag}.npy', np.array([r[0] for r in res])); json.dump(dict(acc=[r[1] for r in res], secs=time.time() - t0), open(f'../results/chains_{tag}.json', 'w'))
    print('done', time.time() - t0, [r[1] for r in res])
