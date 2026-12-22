# Lecture 28 — Instrumental Variables: GMM and Weak Instruments

## Learning objectives
By the end of this lecture you should be able to:

1. write 2SLS and efficient GMM;
2. test over-identifying restrictions;
3. invert the Anderson–Rubin test;
4. use LIML as a check with weak instruments.

## 1. GMM
From \(E[z_i(y_i-x_i'\beta)]=0\),
\[
\hat\beta(W)=(X'ZWZ'X)^{-1}X'ZWZ'y .
\]
The efficient weight is the inverse of the moment covariance, estimated from 2SLS residuals.

## 2. J test
The minimized criterion is \(\chi^2_{\ell-k}\) under valid instruments. It cannot detect instruments that are all wrong in the same way.

## 3. Anderson–Rubin
Test \(\beta=b\) by regressing \(y-xb\) on the instruments. The set of values not rejected is valid whatever the instrument strength.

```data
n = 4000
Z = rng.normal(0, 1, (n, 3))
v = rng.normal(0, 1, n)
u = 0.8 * v + rng.normal(0, 0.6, n)
x = Z @ np.array([0.08, 0.05, 0.04]) + v
y = 1 + 0.5 * x + u * np.sqrt(0.5 + 0.5 * Z[:, 0]**2)
df = pd.DataFrame({"y": y, "x": x, "z1": Z[:, 0], "z2": Z[:, 1], "z3": Z[:, 2]})
```

```lab
from scipy import stats, linalg

n = len(df)
y = df["y"].to_numpy()
X = sm.add_constant(df["x"]).to_numpy()
Z = sm.add_constant(df[["z1", "z2", "z3"]]).to_numpy()

def gmm(W):
    A = X.T @ Z @ W
    return np.linalg.solve(A @ Z.T @ X, A @ Z.T @ y)

b1 = gmm(np.linalg.inv(Z.T @ Z / n))
u = y - X @ b1
Wopt = np.linalg.inv((Z.T * u**2) @ Z / n)
b2 = gmm(Wopt)
g = Z.T @ (y - X @ b2) / n
J = n * g @ Wopt @ g
F = smf.ols("x ~ z1 + z2 + z3", df).fit().fvalue

P = Z @ np.linalg.pinv(Z)
Y = np.column_stack([y, df["x"]])
M1 = np.eye(n) - 1 / n
k = linalg.eigh(Y.T @ M1 @ Y, Y.T @ (np.eye(n) - P) @ Y, eigvals_only=True)[0]
Mz = np.eye(n) - P
liml = np.linalg.solve(X.T @ (np.eye(n) - k * Mz) @ X, X.T @ (np.eye(n) - k * Mz) @ y)

grid = np.linspace(-1, 2, 601)
keep = [b for b in grid
        if smf.ols("e ~ z1 + z2 + z3", df.assign(e=y - b * df["x"])).fit(cov_type="HC1")
              .wald_test("z1 = 0, z2 = 0, z3 = 0", use_f=False, scalar=True).pvalue > 0.05]

print(f"first-stage F {F:.1f}")
print(f"OLS  {np.linalg.lstsq(X, y, rcond=None)[0][1]:.3f}")
print(f"2SLS {b1[1]:.3f}   efficient GMM {b2[1]:.3f}   LIML {liml[1]:.3f}   truth 0.5")
print(f"J = {J:.2f}, p = {stats.chi2.sf(J, 2):.3f}")
print(f"robust Anderson-Rubin 95% set: [{min(keep):.3f}, {max(keep):.3f}]")
```

<!--LAB-->

**Reading the output.** Compare the point estimates with OLS, then read the Anderson–Rubin set: it shows how much the data really say about \(\beta\).

## Problem set
1. Show that GMM with \(W=(Z'Z)^{-1}\) is 2SLS.
2. When can the Anderson–Rubin set be unbounded?
3. Make one instrument invalid and study the J test.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Substitute into the formula.
2. When the first stage is too weak to reject arbitrarily large values of \(b\).
3. Power rises with the size of the violation relative to the noise.

</details>

## Reading
- Andrews, Stock and Sun (2019), *Annual Review of Economics* 11, 727–753.
- Hansen (1982), *Econometrica* 50, 1029–1054.
