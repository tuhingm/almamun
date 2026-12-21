# Lecture 13 — Simultaneous Equations

## Learning objectives
By the end of this lecture you should be able to:

1. write structural and reduced forms;
2. show simultaneity bias;
3. apply the order and rank conditions;
4. estimate each identified equation by 2SLS.

## 1. Supply and demand
\[
q=\alpha_1p+\alpha_2\,inc+u_d,\qquad q=\gamma_1p+\gamma_2\,cost+u_s .
\]
In equilibrium \(p\) depends on both shocks, so it is correlated with each error.

## 2. Identification
An equation is identified by variables it excludes that appear elsewhere in the system. Cost shifts supply and therefore traces out demand; income shifts demand and traces out supply.

```data
n = 1500
inc, cost = rng.normal(10, 2, n), rng.normal(5, 1, n)
ud, us = rng.normal(0, 1, n), rng.normal(0, 1, n)
# demand: q = 20 - 1.5 p + 0.8 inc + ud      supply: q = 2 + 1.0 p - 1.2 cost + us
p = (20 - 2 + 0.8 * inc + 1.2 * cost + ud - us) / (1.0 + 1.5)
q = 2 + 1.0 * p - 1.2 * cost + us
df = pd.DataFrame({"q": q, "p": p, "inc": inc, "cost": cost})
```

```lab
def tsls(y, X, Z):
    Xh = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
    return np.linalg.solve(Xh.T @ X, Xh.T @ df[y].to_numpy())

c = np.ones(len(df))
Z = np.column_stack([c, df["inc"], df["cost"]])
demand = tsls("q", np.column_stack([c, df["p"], df["inc"]]), Z)
supply = tsls("q", np.column_stack([c, df["p"], df["cost"]]), Z)
print("OLS demand:", smf.ols("q ~ p + inc", df).fit().params.round(3).to_dict())
print("OLS supply:", smf.ols("q ~ p + cost", df).fit().params.round(3).to_dict())
print(f"2SLS demand [const, p, inc]:  {demand.round(3)}   truth [20, -1.5, 0.8]")
print(f"2SLS supply [const, p, cost]: {supply.round(3)}   truth [2, 1.0, -1.2]")
```

<!--LAB-->

**Reading the output.** OLS mixes the two curves. Each 2SLS regression recovers its own curve using the other curve's shifter.

## Problem set
1. Solve for both reduced forms.
2. What happens to identification of demand if \(\gamma_2=0\)?
3. Recover the price slopes by indirect least squares.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Equate supply and demand and solve for \(p\), then substitute.
2. Cost no longer shifts supply, the rank condition fails and demand is not identified.
3. The demand slope is the ratio of the cost coefficients in the \(q\) and \(p\) reduced forms; the supply slope uses income.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 16.
