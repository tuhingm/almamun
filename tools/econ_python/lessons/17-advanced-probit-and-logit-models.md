# Lecture 17 — Binary Choice by Maximum Likelihood

## Learning objectives
By the end of this lecture you should be able to:

1. program a likelihood and its score;
2. compute information-matrix and sandwich standard errors;
3. run likelihood-ratio tests;
4. compute marginal effects with interactions correctly.

## 1. Score and Hessian (logit)
\[
s(\beta)=\sum_i(y_i-\Lambda_i)x_i,\qquad H(\beta)=-\sum_i\Lambda_i(1-\Lambda_i)x_ix_i'.
\]

## 2. Asymptotics
\(\sqrt n(\hat\beta-\beta)\to N(0,A^{-1}BA^{-1})\). Under correct specification \(A=B\).

## 3. Interactions
In a nonlinear model the interaction effect is the cross-difference of probabilities, not the coefficient on the product term.

```data
n = 3000
x = rng.normal(0, 1, n)
d = rng.integers(0, 2, n)
z = rng.normal(0, 1, n)
eta = -0.3 + 0.8 * x + 0.6 * d + 0.0 * x * d
y = (eta + rng.logistic(0, 1, n) > 0).astype(int)
df = pd.DataFrame({"y": y, "x": x, "d": d, "z": z})
```

```lab
from scipy import optimize, stats

X = np.column_stack([np.ones(len(df)), df["x"], df["d"], df["x"] * df["d"]])
y = df["y"].to_numpy()

def nll(b):
    eta = X @ b
    return np.sum(np.logaddexp(0, eta) - y * eta)

def score(b):
    return X.T @ (1 / (1 + np.exp(-X @ b)) - y)

res = optimize.minimize(nll, np.zeros(4), jac=score, method="BFGS")
p = 1 / (1 + np.exp(-X @ res.x))
Ai = np.linalg.inv((X.T * (p * (1 - p))) @ X)
B = (X.T * (y - p)**2) @ X
print(pd.DataFrame({"coef": res.x, "se": np.sqrt(np.diag(Ai)), "se sandwich": np.sqrt(np.diag(Ai @ B @ Ai))},
                   index=["const", "x", "d", "x:d"]).round(4))

full = smf.logit("y ~ x * d + z", df).fit(disp=0)
base = smf.logit("y ~ x * d", df).fit(disp=0)
lr = 2 * (full.llf - base.llf)
print(f"\nLR test for z: {lr:.3f}, p = {stats.chi2.sf(lr, 1):.3f}")

P = lambda x, d: full.predict(pd.DataFrame({"x": x, "d": d, "z": df["z"]})).to_numpy()
cross = (P(df["x"] + 1, 1) - P(df["x"], 1)) - (P(df["x"] + 1, 0) - P(df["x"], 0))
print(f"average interaction effect on probability: {cross.mean():.4f}")
```

<!--LAB-->

**Reading the output.** The index has no interaction, yet probability effects can still differ between groups because the logistic curve is nonlinear.

## Problem set
1. Prove the logit log-likelihood is concave.
2. Why is heteroskedasticity more serious in probit than in OLS?
3. Implement the probit score and check it numerically.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The Hessian is minus a positive semidefinite matrix.
2. It changes the conditional probability itself, so the coefficient estimates become inconsistent.
3. Compare with `scipy.optimize.approx_fprime`.

</details>

## Reading
- Ai and Norton (2003), *Economics Letters* 80, 123–129.
- Cameron and Trivedi, *Microeconometrics*, chapter 14.
