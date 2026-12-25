# Lecture 15 — Binary Choice: Logit, Probit and Bivariate Probit

## Learning objectives
By the end of this lecture you should be able to:

1. explain why binary outcomes call for a nonlinear model;
2. write the probit and logit likelihoods;
3. convert coefficients to average marginal effects;
4. assess classification and fit;
5. program a likelihood and its score;
6. compute information-matrix and sandwich standard errors;
7. run likelihood-ratio tests;
8. compute marginal effects with interactions correctly;
9. write a two-equation binary model with correlated errors;
10. estimate it by maximum likelihood;
11. test \(\rho=0\);
12. compute joint and conditional probabilities.

## 1. Latent index
\(y=1[x'\beta+e>0]\). Then \(P(y=1\mid x)=G(x'\beta)\), with \(G=\Phi\) (probit) or the logistic function (logit).

## 2. Likelihood
\[
\ell(\beta)=\sum_i\{y_i\ln G(x_i'\beta)+(1-y_i)\ln[1-G(x_i'\beta)]\}.
\]

## 3. Interpretation
Coefficients are identified only up to the error scale. Report \(\partial P/\partial x_j=g(x'\beta)\beta_j\), averaged over the sample.

## 4. Score and Hessian (logit)
\[
s(\beta)=\sum_i(y_i-\Lambda_i)x_i,\qquad H(\beta)=-\sum_i\Lambda_i(1-\Lambda_i)x_ix_i'.
\]

## 5. Asymptotics
\(\sqrt n(\hat\beta-\beta)\to N(0,A^{-1}BA^{-1})\). Under correct specification \(A=B\).

## 6. Interactions
In a nonlinear model the interaction effect is the cross-difference of probabilities, not the coefficient on the product term.

## 7. Model
\(y_j=1[x'\beta_j+e_j>0]\), \((e_1,e_2)\) bivariate standard normal with correlation \(\rho\). With \(q_j=2y_j-1\),
\[
P(y_1,y_2\mid x)=\Phi_2(q_1x'\beta_1,\;q_2x'\beta_2,\;q_1q_2\rho).
\]

## 8. What is gained
Each margin is an ordinary probit, so separate probits are consistent. Joint estimation is needed for joint or conditional probabilities and for models with an endogenous binary regressor.

A logit analogue (bivariate logistic) is rarely used; the normal gives a simple correlation parameter.

## Problem set

### Introduction to Probit and Logit
1. Why are logit coefficients roughly 1.6 to 1.8 times the probit ones?
2. Interpret \(e^{\beta}\) for `kids` in the logit.
3. Compute the marginal effect of one more child at `educ` = 12 as a discrete change.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The standard logistic error has standard deviation \(\pi/\sqrt3\approx1.81\).
2. It is the factor by which the odds of working change per child.
3. Difference the predicted probabilities at consecutive values of `kids`.

</details>

### Binary Choice by Maximum Likelihood
1. Prove the logit log-likelihood is concave.
2. Why is heteroskedasticity more serious in probit than in OLS?
3. Implement the probit score and check it numerically.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The Hessian is minus a positive semidefinite matrix.
2. It changes the conditional probability itself, so the coefficient estimates become inconsistent.
3. Compare with `scipy.optimize.approx_fprime`.

</details>

### Bivariate Probit
1. Show that each marginal is a probit.
2. Why is \(\rho\) reparameterised with `tanh`?
3. Put `internet` into the second equation and discuss what identifies its coefficient.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Integrating a bivariate normal over one argument leaves a standard normal.
2. It keeps \(\rho\) inside \((-1,1)\) during unconstrained optimization.
3. Nonlinearity alone identifies it weakly; an excluded instrument in the first equation is preferable.

</details>

## Computational lab

### Introduction to Probit and Logit
**Files:** [dataset (CSV)](../data/lec15-probit-and-logit-models.csv){: download } · [Python script](../code/lec15-probit-and-logit-models.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
lpm = smf.ols("work ~ educ + kids", df).fit(cov_type="HC1")
logit = smf.logit("work ~ educ + kids", df).fit(disp=0)
probit = smf.probit("work ~ educ + kids", df).fit(disp=0)
print(pd.DataFrame({"LPM": lpm.params, "logit": logit.params, "probit": probit.params}).round(4))
print("\nAverage marginal effects")
print(pd.DataFrame({"LPM": lpm.params.drop("Intercept"),
                    "logit": logit.get_margeff().margeff,
                    "probit": probit.get_margeff().margeff}).round(4))
acc = ((logit.predict(df) > 0.5) == df["work"]).mean()
print(f"\naccuracy {acc:.3f} vs majority class {max(df['work'].mean(), 1 - df['work'].mean()):.3f}"
      f"   McFadden R2 {logit.prsquared:.3f}")
```

**Output**

```text
              LPM   logit  probit
Intercept -0.1297 -2.9377 -1.7785
educ       0.0561  0.2650  0.1602
kids      -0.1120 -0.5762 -0.3437

Average marginal effects
         LPM   logit  probit
educ  0.0561  0.0532  0.0535
kids -0.1120 -0.1156 -0.1148

accuracy 0.690 vs majority class 0.533   McFadden R2 0.151
```

**Reading the output.** The three models give very different coefficients and very similar average marginal effects. Compare accuracy with the majority-class benchmark, not with zero.

### Binary Choice by Maximum Likelihood
**Files:** [dataset (CSV)](../data/lec15-advanced-probit-and-logit-models.csv){: download } · [Python script](../code/lec15-advanced-probit-and-logit-models.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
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

**Output**

```text
         coef      se  se sandwich
const -0.3324  0.0570       0.0571
x      0.8811  0.0643       0.0658
d      0.6177  0.0795       0.0797
x:d   -0.1114  0.0893       0.0912

LR test for z: 0.000, p = 0.993
average interaction effect on probability: -0.0298
```

**Reading the output.** The index has no interaction, yet probability effects can still differ between groups because the logistic curve is nonlinear.

### Bivariate Probit
**Files:** [dataset (CSV)](../data/lec15-bivariate-probit-and-logit-models.csv){: download } · [Python script](../code/lec15-bivariate-probit-and-logit-models.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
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

**Output**

```text
eq1 [const, income]: [0.351 0.805]  truth [0.3, 0.8]
eq2 [const, income]: [-0.423  0.484]  truth [-0.4, 0.5]
rho = 0.611  truth 0.6
LR test rho=0: 362.4, p = 8.4e-81
P(both) 0.297   P(ebank | internet) 0.466   P(ebank) 0.336
```

**Reading the output.** Unobserved tastes for the two services are positively correlated, so knowing that someone uses the internet raises the probability of e-banking.

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Method guides and online tools:</strong> <a href="../../../microeconometrics-guide/logit-probit.html">Logit and probit (binary outcome)</a> (<a href="../../../oes/index.html#logit_probit">run online</a>) · <a href="../../../microeconometrics-guide/iv-probit.html">IV probit and control function (endogenous regressors in a binary model)</a> (<a href="../../../oes/index.html#ivprobit">run online</a>) · <a href="../../../microeconometrics-guide/panel-logit-probit.html">Panel logit and probit (pooled, random effects, fixed effects)</a> (<a href="../../../oes/index.html#paneldiscrete">run online</a>)</p><p><strong>Related lectures:</strong> <a href="../../statistics/lectures/09-regression-glm.html">Statistics, Lecture 9: Linear Regression and Generalized Linear Models</a></p></div>

<!--/course-links-->

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 17.
- Ai and Norton (2003), *Economics Letters* 80, 123–129.
- Cameron and Trivedi, *Microeconometrics*, chapter 14.
- Greene, *Econometric Analysis*, chapter 17.
