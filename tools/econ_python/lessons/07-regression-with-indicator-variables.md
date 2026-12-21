# Lecture 07 — Regression with Indicator Variables

## Learning objectives
By the end of this lecture you should be able to:

1. code categories without falling into the dummy-variable trap;
2. interpret intercept and slope shifts;
3. run a Chow test for equal coefficients across groups;
4. read a linear probability model.

## 1. Dummies
With \(G\) categories and an intercept, include \(G-1\) indicators. Each coefficient is a difference from the omitted base category.

## 2. Slope shifts and the Chow test
In \(y=\beta_0+\delta_0d+\beta_1x+\delta_1(d\cdot x)+u\), the group gap at \(x\) is \(\delta_0+\delta_1x\). The Chow test is the F test of \(\delta_0=\delta_1=0\).

## 3. Binary outcomes by OLS
The linear probability model gives \(P(y=1\mid x)=x'\beta\). Its errors are heteroskedastic by construction, and fitted values can leave \([0,1]\). Use robust standard errors.

```data
n = 4000
sector = rng.choice(["agri", "industry", "services"], n, p=[0.2, 0.3, 0.5])
union = rng.integers(0, 2, n)
exper = rng.uniform(0, 30, n)
shift = pd.Series(sector).map({"agri": 0.0, "industry": 0.20, "services": 0.12}).to_numpy()
lwage = 2 + shift + 0.15 * union + 0.030 * exper - 0.008 * union * exper + rng.normal(0, 0.3, n)
train = (rng.uniform(size=n) < np.clip(0.2 + 0.2 * union + 0.008 * exper, 0, 1)).astype(int)
df = pd.DataFrame({"lwage": lwage, "sector": sector, "union": union, "exper": exper, "train": train})
```

```lab
m = smf.ols("lwage ~ C(sector) + union * exper", df).fit()
print(m.params.round(4).to_string())
for x in (0, 10, 25):
    print(f"union gap at exper={x:2d}: {m.params['union'] + x * m.params['union:exper']:.3f}")

pooled = smf.ols("lwage ~ C(sector) + exper", df).fit()
F, p, q = m.compare_f_test(pooled)
print(f"\nChow test (union intercept and slope): F = {F:.2f}, p = {p:.2g}")

lpm = smf.ols("train ~ union + exper", df).fit(cov_type="HC1")
print("\nLPM:", lpm.params.round(4).to_dict())
print("fitted range:", round(lpm.fittedvalues.min(), 3), "to", round(lpm.fittedvalues.max(), 3))
```

<!--LAB-->

**Reading the output.** The union premium is largest for new workers and narrows with experience, so one average "union effect" would hide the pattern.

## Problem set
1. What happens if all three sector dummies and an intercept are included?
2. Change the base category to `services`. Which numbers change?
3. Compare the LPM slopes with logit marginal effects.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The columns are linearly dependent, so \(X'X\) is singular.
2. The intercept and sector coefficients change; fitted values do not.
3. With probabilities away from 0 and 1 they are very close.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 7.
