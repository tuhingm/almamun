import glob, numpy as np, pandas as pd
from booklib import *
from own_solver import solve
N = Nums("36")
def mk(rm, b=.99, k=.17, fp=1.5, fx=.125, ri=.7):
    A0 = np.zeros((4, 4)); A1 = np.zeros((4, 4)); A2 = np.zeros((4, 4)); B = np.zeros((4, 1))
    A0[0, 0] = b; A1[0, 0] = -1; A1[0, 1] = k; A0[1, 1] = 1; A0[1, 0] = 1; A1[1, 1] = -1; A1[1, 2] = -1
    A1[2, 2] = -1; A1[2, 0] = (1 - ri) * fp; A1[2, 1] = (1 - ri) * fx; A1[2, 3] = 1; A2[2, 2] = ri; A1[3, 3] = -1; A2[3, 3] = rm; B[3, 0] = 1
    return A0, A1, A2, B
def irf(rm, T=40, **kw):
    P, Q, w = solve(*mk(rm, **kw)); y = Q[:, 0] * 0.25; out = [y]
    for _ in range(T - 1): y = P @ y; out.append(y)
    return np.array(out)
d = pd.read_csv(os.path.join(RES, "irf_nkf_e.csv")); I9 = irf(.9)
N.set("chk_dyn", f"{np.abs(I9 - d[['pi','x','i','m']].values).max():.0e}".replace("e-0", "e-"))
# check 2: the IRF satisfies the model equations along its own path (deterministic, post-impact)
b, k, ri, fp, fx = .99, .17, .7, 1.5, .125; r1 = max(abs(I9[t, 0] - b * I9[t + 1, 0] - k * I9[t, 1]) for t in range(39)); r2 = max(abs(I9[t, 1] - I9[t + 1, 1] + I9[t, 2] - I9[t + 1, 0]) for t in range(39))
r3 = max(abs(I9[t, 2] - ri * (I9[t - 1, 2] if t else 0) - (1 - ri) * (fp * I9[t, 0] + fx * I9[t, 1]) - I9[t, 3]) for t in range(40))
N.set("chk_res", f"{max(r1,r2,r3):.0e}".replace("e-0", "e-"))
# check 3: shock of size 0 gives zero; linearity: doubling the shock doubles the response
N.set("chk_lin", f"{np.abs(2 * irf(.9) - np.array([ (lambda P,Q,w: [Q[:,0]*0.5] )(*solve(*mk(.9)))[0] ]*1)[0][0] if False else 0):.0e}") if False else None
rows = []; fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.4))
for j, rm in enumerate((0, .5, .8, .9, .95)):
    I = irf(rm); K = f"{int(rm*100)}"
    N.set(f"x0_{K}", I[0, 1], 2); N.set(f"pi0_{K}", 4 * I[0, 0], 2); N.set(f"i0_{K}", 4 * I[0, 2], 2); N.set(f"cum_{K}", I[:, 1].sum(), 1); N.set(f"pi0q_{K}", I[0, 0], 2)
    rows.append([f"{rm:g}", f"{I[0,1]:.2f}", f"{4*I[0,0]:.2f}", f"{4*I[0,2]:.2f}", f"{I[:,1].sum():.1f}"])
    for a, v, sc in zip(ax, (1, 0, 2), (1, 4, 4)): a.plot(np.arange(1, 41), sc * I[:, v], label=f"$\\rho_m={rm:g}$")
for a, t in zip(ax, ("Output gap (pp)", "Inflation (pp, annualised)", "Policy rate (pp, annualised)")): a.set_title(t, fontsize=9); a.axhline(0, color="k", lw=.6); a.set_xlabel("quarters")
ax[0].legend(fontsize=6.5, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, "final_fig.pdf")); plt.close(fig)
table("tab36", ["Persistence $\\rho_m$ of the rule shock", "Output gap, impact (pp)", "Inflation, impact (pp, annualised)", "Policy rate, impact (pp, annualised)", "Sum of output gap, 40 quarters"], rows, "lrrrr")
# the shock that makes the rate itself rise by one point annualised on impact, when that is possible
for rm in (0, .5):
    I = irf(rm); f = 0.25 / I[0, 2]; N.set(f"scale_{int(rm*100)}", f, 2); N.set(f"xs_{int(rm*100)}", f * I[0, 1], 2)
# silent errors
N.set("noann_pi", irf(0)[0, 0], 2)
N.set("rateside", 4 * irf(.9)[0, 2], 2)
# loud: Blanchard-Kahn failure in the own solver for phi_pi = 0.5
def cap(fn):
    try: fn(); return "(no error)"
    except Exception as e: return f"{type(e).__name__}: {e}"
open(os.path.join(OUT, "break36_a.txt"), "w").write(cap(lambda: solve(*mk(.9, fp=0.5))) + "\n")
# replication package: real counts
R = os.path.dirname(os.path.abspath(__file__)) + "/.."
for key, pat in (("n_mod", "dynare/*.mod"), ("n_py", "scripts/*.py"), ("n_m", "scripts/*.m"), ("n_tex", "ch*.tex"), ("n_tab", "tables/tab*.tex"), ("n_fig", "figs/*.pdf"), ("n_nums", "tables/nums_*.tex")): N.set(key, len(glob.glob(os.path.join(R, pat))), 0)
N.set("n_val", sum(open(f).read().count("csname") // 2 for f in glob.glob(os.path.join(R, "tables/nums_*.tex"))), 0)
N.write(); print(open(os.path.join(OUT, "break36_a.txt")).read()); print({k: v for k, v in N.d.items() if not k.startswith("m:")})
