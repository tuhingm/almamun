# Lecture 29 — Seemingly Unrelated Regressions

## Learning objectives
By the end of this lecture you should be able to:

1. stack a system of equations;
2. estimate it by feasible GLS;
3. say when SUR equals OLS;
4. test restrictions across equations.

## 1. System
\(y_j=X_j\beta_j+u_j\) with \(E[u_{ij}u_{ik}]=\sigma_{jk}\). Stacked, \(\operatorname{Var}(u)=\Sigma\otimes I_n\), and
\[
\hat\beta=[X'(\hat\Sigma^{-1}\otimes I)X]^{-1}X'(\hat\Sigma^{-1}\otimes I)y .
\]

## 2. Gains
SUR equals OLS if all equations share the same regressors or \(\Sigma\) is diagonal. Gains rise with error correlation and with differences between regressors.

## 3. Risk
Misspecification in one equation can contaminate the others.

```data
n = 120
x1 = rng.normal(0, 1, n)
x2 = 0.3 * x1 + rng.normal(0, 1, n)
e = rng.multivariate_normal([0, 0], [[1, 0.85], [0.85, 1]], n)
df = pd.DataFrame({"inv_a": 1 + 0.5 * x1 + e[:, 0], "inv_b": 2 + 0.5 * x2 + e[:, 1], "q_a": x1, "q_b": x2})
```

```lab
from scipy import linalg, stats

n = len(df)
Xs = [sm.add_constant(df[v]).to_numpy() for v in ("q_a", "q_b")]
ys = [df[v].to_numpy() for v in ("inv_a", "inv_b")]
ols = [sm.OLS(y, X).fit() for y, X in zip(ys, Xs)]
E = np.column_stack([m.resid for m in ols])
S = E.T @ E / n
X, y = linalg.block_diag(*Xs), np.concatenate(ys)
Om = np.kron(np.linalg.inv(S), np.eye(n))
V = np.linalg.inv(X.T @ Om @ X)
b = V @ X.T @ Om @ y

print(f"residual correlation {S[0,1] / np.sqrt(S[0,0] * S[1,1]):.3f}")
print(pd.DataFrame({"OLS": np.r_[ols[0].params, ols[1].params], "se OLS": np.r_[ols[0].bse, ols[1].bse],
                    "SUR": b, "se SUR": np.sqrt(np.diag(V))},
                   index=["a: const", "a: q", "b: const", "b: q"]).round(3))
R = np.array([0, 1, 0, -1.0])
W = (R @ b)**2 / (R @ V @ R)
print(f"\nH0: equal q slopes  Wald = {W:.3f}, p = {stats.chi2.sf(W, 1):.3f}")
```

<!--LAB-->

**Reading the output.** With strongly correlated errors and different regressors, SUR gives visibly smaller standard errors than equation-by-equation OLS.

## Problem set
1. Prove SUR equals OLS with identical regressors.
2. Set the error correlation to zero and compare.
3. Iterate FGLS to convergence.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The Kronecker product factors out of both matrices and cancels.
2. The two sets of estimates become almost identical.
3. Under normality the limit is maximum likelihood.

</details>

## Reading
- Zellner (1962), *Journal of the American Statistical Association* 57, 348–368.
