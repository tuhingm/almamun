import numpy as np, json, sys, time
from multiprocessing import Pool
import bayes2
m = int(sys.argv[1]); tag = sys.argv[2]; n = int(sys.argv[3]); ncpu = int(sys.argv[4]) if len(sys.argv) > 4 else 2
d = np.loadtxt('../results/est_data.csv' if tag == 'A' else '../results/hab_data.csv', delimiter=',', skiprows=1)
M = json.load(open('../results/mode30.json'))[f"{m}{tag}"]; mode = np.array(M["mode"]); k = len(mode)
f = lambda z: bayes2.logpost(np.exp(z), d, m)
def hess(f, x, h=1e-3):
    H = np.zeros((k, k))
    for i in range(k):
        for j in range(i, k):
            a = x.copy(); b = x.copy(); c = x.copy(); e = x.copy(); a[i] += h; a[j] += h; b[i] += h; b[j] -= h; c[i] -= h; c[j] += h; e[i] -= h; e[j] -= h
            H[i, j] = H[j, i] = (f(a) - f(b) - f(c) + f(e)) / (4 * h * h)
    return H
H = -hess(f, np.log(mode)); L = np.linalg.cholesky(np.linalg.inv(H) * 2.38 ** 2 / k)
def chain(seed):
    rng = np.random.default_rng(seed)
    while True:
        z = np.log(mode) + 0.25 * rng.standard_normal(k)
        if np.isfinite(f(z)): break
    lp = f(z); out = np.zeros((n, k)); lps = np.zeros(n); acc = 0
    for t in range(n):
        zn = z + L @ rng.standard_normal(k); lpn = f(zn)
        if np.log(rng.random()) < lpn - lp: z, lp = zn, lpn; acc += 1
        out[t] = np.exp(z); lps[t] = lp
    return out, lps, acc / n
if __name__ == "__main__":
    t0 = time.time()
    with Pool(ncpu) as p: res = p.map(chain, (21, 22, 23, 24))
    np.save(f'../results/c30_{m}{tag}.npy', np.array([r[0] for r in res])); np.save(f'../results/c30lp_{m}{tag}.npy', np.array([r[1] for r in res]))
    json.dump(dict(acc=[r[2] for r in res], secs=time.time() - t0), open(f'../results/c30_{m}{tag}.json', 'w')); print('done', m, tag, time.time() - t0)
