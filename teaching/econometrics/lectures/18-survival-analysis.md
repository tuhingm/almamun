# Lecture 18 — Survival Analysis

## Learning objectives
By the end of this lecture you should be able to:

1. define survivor and hazard functions;
2. compute the Kaplan–Meier estimator;
3. estimate Cox and Weibull models;
4. explain why censored spells must not be dropped.

## 1. Objects
\(S(t)=P(T>t)\) and the hazard \(h(t)=f(t)/S(t)\).

## 2. Kaplan–Meier
\[
\hat S(t)=\prod_{t_j\le t}\Big(1-\frac{d_j}{n_j}\Big),
\]
with \(d_j\) events among \(n_j\) at risk.

## 3. Proportional hazards
\(h(t\mid x)=h_0(t)\exp(x'\beta)\). Cox partial likelihood leaves \(h_0\) unspecified. Weibull sets \(h_0(t)\propto pt^{p-1}\). Censoring must be independent of the event time given \(x\).

## Problem set

1. Show \(S(t)=\exp(-\int_0^th(s)ds)\).
2. Why does the baseline hazard cancel from the partial likelihood?
3. Add unobserved gamma frailty and see what happens to the estimated shape.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(h(t)=-d\ln S(t)/dt\); integrate from zero.
2. It appears in the numerator and every term of the denominator at each event time.
3. Selection of fast exits pushes the estimated hazard shape downward.

</details>

## Computational lab

**Files:** [dataset (CSV)](../data/lec18-survival-analysis.csv){: download } · [Python script](../code/lec18-survival-analysis.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
from scipy import optimize

print(f"censored share: {1 - df['found_job'].mean():.2f}")
for g, s in df.groupby("program"):
    km = sm.SurvfuncRight(s["weeks"], s["found_job"])
    S = lambda t: km.surv_prob[km.surv_times <= t][-1]
    print(f"program={g}: S(4) = {S(4):.3f}  S(8) = {S(8):.3f}  median = {km.quantile(0.5):.2f}")

X = df[["program", "age"]].to_numpy()
cox = sm.PHReg(df["weeks"], X, status=df["found_job"], ties="efron").fit()
print("\nCox log hazard ratios [program, age]:", cox.params.round(3), " truth [0.5, -0.3]")
print("hazard ratios:", np.exp(cox.params).round(2))

t, d = df["weeks"].to_numpy(), df["found_job"].to_numpy()
Z = np.column_stack([np.ones(len(df)), X])
def nll(th):
    xb, p = Z @ th[:3], np.exp(th[3])
    return -np.sum(d * (xb + np.log(p) + (p - 1) * np.log(t)) - np.exp(xb) * t**p)
w = optimize.minimize(nll, [-2, 0, 0, 0], method="BFGS").x
print(f"Weibull: program {w[1]:.3f}, age {w[2]:.3f}, shape p = {np.exp(w[3]):.3f}  truth 1.4")
print(f"mean duration if censoring is ignored: {t[d == 1].mean():.2f}; all spells: {t.mean():.2f}")
```

**Output**

```text
censored share: 0.22
program=0: S(4) = 0.574  S(8) = 0.245  median = 4.73
program=1: S(4) = 0.398  S(8) = 0.091  median = 3.19

Cox log hazard ratios [program, age]: [ 0.582 -0.288]  truth [0.5, -0.3]
hazard ratios: [1.79 0.75]
Weibull: program 0.574, age -0.287, shape p = 1.402  truth 1.4
mean duration if censoring is ignored: 3.59; all spells: 3.99
```

**Reading the output.** The programme raises the hazard of finding a job, so durations fall. A shape above one means the chance of exit rises with time spent searching.

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Statistics Division guides:</strong> <a href="../../../stat-guide/kaplan-meier.html">Kaplan-Meier estimator and log-rank test</a> · <a href="../../../stat-guide/cox-ph.html">Cox proportional hazards model</a> · <a href="../../../stat-guide/aft.html">Accelerated failure time model</a> · <a href="../../../stat-guide/parametric-survival.html">Parametric survival (Weibull, exponential, log-normal)</a> · <a href="../../../stat-guide/fine-gray.html">Fine-Gray competing-risks regression</a></p></div>

<!--/course-links-->

## Reading
- Kiefer (1988), *Journal of Economic Literature* 26, 646–679.
- Cox (1972), *Journal of the Royal Statistical Society B* 34, 187–220.
