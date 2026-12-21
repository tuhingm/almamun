# Lecture 01 — Econometrics and Economic Data

## Learning objectives
By the end of this lecture you should be able to:

1. state an empirical question as a target parameter;
2. tell apart cross-section, time-series, pooled and panel data;
3. audit a raw dataset for types, missing values and impossible values;
4. explain why a correlation is not by itself a causal effect.

## 1. From question to parameter
Econometrics joins an economic question, a model and data. Start with the **estimand**: the number you would report if you observed the whole population. A descriptive estimand is \(E[\log w \mid educ]\). A causal estimand is the change in \(\log w\) when education is changed and everything else that determines wages is held fixed. The two agree only under assumptions about how education was chosen.

## 2. Data structures

| Structure | Unit of observation | Typical dependence |
|---|---|---|
| Cross-section | unit \(i\) at one date | clusters, spatial |
| Time series | date \(t\) | serial correlation, trends |
| Pooled cross-sections | new units each date | period effects |
| Panel | the same unit \(i\) over \(t\) | within-unit correlation |

The structure decides which standard errors and estimators are admissible.

## 3. Audit before you estimate
Check the unit of observation, the identifiers, the units of measurement, the range of each variable and the pattern of missingness. Missing values that depend on the outcome change the population your sample represents.

```data
n = 600
region = rng.choice(["north", "south", "east", "west"], n)
educ = rng.integers(8, 19, n).astype(float)
age = rng.integers(21, 60, n)
wage = np.exp(1.4 + 0.08 * educ + 0.012 * age + rng.normal(0, 0.4, n)).round(2)
wage[rng.choice(n, 30, replace=False)] = np.nan
educ[rng.choice(n, 5, replace=False)] = 99
df = pd.DataFrame({"id": np.arange(1, n + 1), "region": region, "age": age, "educ": educ, "wage": wage})
```

```lab
print(df.dtypes, "\n")
print("duplicate ids:", df["id"].duplicated().sum())
print("missing:", df.isna().sum()[lambda s: s > 0].to_dict())
print(df[["age", "educ", "wage"]].describe().round(2), "\n")

# 99 is a missing-value code, not 99 years of schooling
clean = df.assign(educ=df["educ"].where(df["educ"] != 99)).dropna()
print("rows kept:", len(clean), "of", len(df))
print("corr(educ, wage) raw:  ", round(df["educ"].corr(df["wage"]), 3))
print("corr(educ, wage) clean:", round(clean["educ"].corr(clean["wage"]), 3))
```

<!--LAB-->

**Reading the output.** Five coded values of 99 are enough to distort the correlation badly. A data audit is part of identification, not an afterthought.

## Problem set
1. Write a descriptive and a causal estimand for the effect of a job-training programme.
2. Give one economic example of each of the four data structures.
3. In the lab, make the chance that `wage` is missing rise with the wage. What happens to the mean wage?

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Descriptive: \(E[Y\mid D=1]-E[Y\mid D=0]\). Causal (ATT): \(E[Y(1)-Y(0)\mid D=1]\).
2. A household survey; monthly CPI; annual labour-force surveys with new samples; a firm register followed over years.
3. High wages drop out more often, so the complete-case mean falls below the population mean.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 1.
- Angrist and Pischke, *Mostly Harmless Econometrics*, chapter 1.
