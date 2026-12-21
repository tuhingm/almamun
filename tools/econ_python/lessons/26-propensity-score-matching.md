# Lecture 26 — Propensity Score Methods

## Learning objectives
By the end of this lecture you should be able to:

1. state unconfoundedness and overlap;
2. estimate a propensity score and match on it;
3. check covariate balance;
4. compare matching with weighting and doubly robust estimation.

## 1. Assumptions
\((Y_0,Y_1)\perp D\mid X\) and \(0<p(X)<1\). Neither matching nor weighting addresses unobserved confounders.

## 2. Estimators
ATT by nearest neighbour on \(p(X)\); IPW with weights \(p/(1-p)\) for controls; AIPW, which adds an outcome model and is consistent if either model is right.

## 3. Balance
Use standardised mean differences before and after. Values below 0.1 are a common benchmark.

```data
n = 4000
x1, x2 = rng.normal(0, 1, n), rng.normal(0, 1, n)
p = 1 / (1 + np.exp(-(-0.6 + 0.8 * x1 + 0.5 * x2)))
d = rng.binomial(1, p)
y = 2 + 1.5 * d + 2.0 * x1 + 1.0 * x2 + rng.normal(0, 1, n)
df = pd.DataFrame({"y": y, "train": d, "x1": x1, "x2": x2})
```

```lab
ps = smf.logit("train ~ x1 + x2", df).fit(disp=0).predict(df).to_numpy()
d, y = df["train"].to_numpy(), df["y"].to_numpy()
t, c = np.where(d == 1)[0], np.where(d == 0)[0]
order = c[np.argsort(ps[c])]
pos = np.clip(np.searchsorted(ps[order], ps[t]), 1, len(order) - 1)
left, right = order[pos - 1], order[pos]
match = np.where(ps[t] - ps[left] <= ps[right] - ps[t], left, right)   # with replacement

for v in ("x1", "x2"):
    x = df[v].to_numpy()
    s = np.sqrt((x[t].var() + x[c].var()) / 2)
    print(f"std. diff {v}: before {(x[t].mean() - x[c].mean()) / s:.3f}, after {(x[t].mean() - x[match].mean()) / s:.3f}")

w = ps[c] / (1 - ps[c])
mu0 = smf.ols("y ~ x1 + x2", df[df["train"] == 0]).fit().predict(df).to_numpy()
aipw = (y[t] - mu0[t]).mean() - np.average(y[c] - mu0[c], weights=w)
print(f"\nraw difference {y[t].mean() - y[c].mean():.3f}")
print(f"matching ATT   {(y[t] - y[match]).mean():.3f}")
print(f"IPW ATT        {y[t].mean() - np.average(y[c], weights=w):.3f}")
print(f"AIPW ATT       {aipw:.3f}      truth 1.5")
```

<!--LAB-->

**Reading the output.** The raw gap is mostly selection. All three adjusted estimators come close to the true effect and balance improves sharply. Standard bootstrap is not valid for nearest-neighbour matching; use the Abadie–Imbens variance.

## Problem set
1. Why match on \(p(X)\) rather than on all of \(X\)?
2. Omit `x2` from every model and measure the bias.
3. Trim observations with extreme scores and discuss the change of estimand.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The score is a balancing score of one dimension.
2. The estimate is biased upward, since `x2` raises both treatment and outcome.
3. The estimate then refers to the overlap population.

</details>

## Reading
- Rosenbaum and Rubin (1983), *Biometrika* 70, 41–55.
- Abadie and Imbens (2006), *Econometrica* 74, 235–267.
