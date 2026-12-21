# Lecture 18 — Bivariate Probit

## Learning objectives
By the end of this lecture you should be able to:

1. write a two-equation binary model with correlated errors;
2. estimate it by maximum likelihood;
3. test \(\rho=0\);
4. compute joint and conditional probabilities.

## 1. Model
\(y_j=1[x'\beta_j+e_j>0]\), \((e_1,e_2)\) bivariate standard normal with correlation \(\rho\). With \(q_j=2y_j-1\),
\[
P(y_1,y_2\mid x)=\Phi_2(q_1x'\beta_1,\;q_2x'\beta_2,\;q_1q_2\rho).
\]

## 2. What is gained
Each margin is an ordinary probit, so separate probits are consistent. Joint estimation is needed for joint or conditional probabilities and for models with an endogenous binary regressor.

A logit analogue (bivariate logistic) is rarely used; the normal gives a simple correlation parameter.

```data
n = 3000
x = rng.normal(0, 1, n)
e = rng.multivariate_normal([0, 0], [[1, 0.6], [0.6, 1]], n)
internet = (0.3 + 0.8 * x + e[:, 0] > 0).astype(int)
ebank = (-0.4 + 0.5 * x + e[:, 1] > 0).astype(int)
df = pd.DataFrame({"internet": internet, "ebank": ebank, "income": x})
```

```lab
from scipy import optimize, stats
from scipy.special import owens_t, ndtr

def bvn_cdf(h, k, r):
    """P(Z1<=h, Z2<=k) with correlation r, using Owen's T function."""
    h = np.where(np.abs(h) < 1e-10, 1e-10, h)
    k = np.where(np.abs(k) < 1e-10, 1e-10, k)
    s = np.sqrt(1 - r**2)
    delta = np.where(h * k > 0, 0.0, 0.5)
    return 0.5 * (ndtr(h) + ndtr(k)) - owens_t(h, (k / h - r) / s) - owens_t(k, (h / k - r) / s) - delta

X = np.column_stack([np.ones(len(df)), df["income"]])
q1, q2 = 2 * df["internet"].to_numpy() - 1, 2 * df["ebank"].to_numpy() - 1

def nll(t):
    b1, b2, r = t[:2], t[2:4], np.tanh(t[4])
    total = 0.0
    for s in (-1, 1):                       # the correlation sign is +r or -r
        m = q1 * q2 == s
        total += np.log(np.clip(bvn_cdf(q1[m] * (X[m] @ b1), q2[m] * (X[m] @ b2), s * r), 1e-12, 1)).sum()
    return -total

res = optimize.minimize(nll, np.zeros(5), method="BFGS")
b1, b2, rho = res.x[:2], res.x[2:4], np.tanh(res.x[4])
print("eq1 [const, income]:", b1.round(3), " truth [0.3, 0.8]")
print("eq2 [const, income]:", b2.round(3), " truth [-0.4, 0.5]")
print(f"rho = {rho:.3f}  truth 0.6")

null = sum(smf.probit(f"{v} ~ income", df).fit(disp=0).llf for v in ("internet", "ebank"))
lr = 2 * (-res.fun - null)
print(f"LR test rho=0: {lr:.1f}, p = {stats.chi2.sf(lr, 1):.2g}")

a, b = b1[0], b2[0]                        # at income = 0
both = bvn_cdf(np.array(a), np.array(b), rho)
print(f"P(both) {both:.3f}   P(ebank | internet) {both / ndtr(a):.3f}   P(ebank) {ndtr(b):.3f}")
```

<!--LAB-->

**Reading the output.** Unobserved tastes for the two services are positively correlated, so knowing that someone uses the internet raises the probability of e-banking.

## Problem set
1. Show that each marginal is a probit.
2. Why is \(\rho\) reparameterised with `tanh`?
3. Put `internet` into the second equation and discuss what identifies its coefficient.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Integrating a bivariate normal over one argument leaves a standard normal.
2. It keeps \(\rho\) inside \((-1,1)\) during unconstrained optimisation.
3. Nonlinearity alone identifies it weakly; an excluded instrument in the first equation is preferable.

</details>

## Reading
- Greene, *Econometric Analysis*, chapter 17.
