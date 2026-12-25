# Lecture 16 — Multinomial and Ordered Choice

## Learning objectives
By the end of this lecture you should be able to:

1. derive multinomial logit from random utility;
2. interpret relative-risk ratios and marginal effects;
3. explain independence of irrelevant alternatives (IIA);
4. say when multinomial probit is worth its cost;
5. model ordered categories with cut-points;
6. interpret signs and marginal effects;
7. assess the proportional-odds restriction;
8. avoid treating category codes as cardinal.

## 1. Random utility
\(U_{ij}=x_i'\beta_j+e_{ij}\), and person \(i\) picks the largest. With i.i.d. type I extreme-value errors,
\[
P_{ij}=\frac{\exp(x_i'\beta_j)}{\sum_k\exp(x_i'\beta_k)},\qquad\beta_{base}=0 .
\]

## 2. IIA
The odds between two alternatives do not depend on the others. It is restrictive when some alternatives are close substitutes.

## 3. Alternatives
Multinomial probit allows correlated errors but needs simulation and careful normalisation. Nested and mixed logit are common middle grounds.

## 4. Model
\(y^*=x'\beta+e\) and \(y=j\) if \(\mu_{j-1}<y^*\le\mu_j\). Then
\[
P(y=j\mid x)=G(\mu_j-x'\beta)-G(\mu_{j-1}-x'\beta).
\]

## 5. Signs
A positive coefficient lowers the probability of the lowest category and raises that of the highest. The sign for middle categories is ambiguous.

## 6. Proportional odds
One slope vector serves all thresholds. Check it by running a separate binary logit at each cut.

## Problem set

### Multinomial Choice
1. Why do the marginal effects sum to zero across alternatives?
2. Explain the red-bus, blue-bus problem.
3. Add correlated errors to two alternatives and repeat the subset exercise.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The probabilities always sum to one.
2. Adding a duplicate alternative should split one share, but logit draws from all alternatives in proportion.
3. The restricted estimates move away from the full ones.

</details>

### Ordered Choice
1. Why is no intercept estimated?
2. Show that the marginal effects sum to zero.
3. Generate data with a slope that differs by threshold and repeat the check.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. An intercept is not separately identified from the cut-points.
2. Differentiate the identity \(\sum_jP_j=1\).
3. The binary-logit slopes now vary systematically; consider a generalised ordered model.

</details>

## Computational lab

### Multinomial Choice
**Files:** [dataset (CSV)](../data/lec16-multinomial-probit-and-logit-models.csv){: download } · [Python script](../code/lec16-multinomial-probit-and-logit-models.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
m = smf.mnlogit("mode ~ income", df).fit(disp=0)
print("0 = bus, 1 = car, 2 = walk  (base: bus)")
print(m.params.round(3).rename(columns={0: "car", 1: "walk"}))
print("truth: car [0.5, 1.0], walk [-0.2, -0.8]")
print("\nrelative-risk ratios:\n", np.exp(m.params).round(2).rename(columns={0: "car", 1: "walk"}))
me = m.get_margeff()
print("\naverage marginal effects of income (bus, car, walk):", me.margeff.round(4).ravel(),
      " sum =", round(float(me.margeff.sum()), 6))

# IIA in action: drop 'walk' and re-estimate the car-vs-bus odds
sub = df[df["mode"] != 2]
b = smf.logit("mode ~ income", sub).fit(disp=0)
print("\ncar vs bus without walk:", b.params.round(3).to_dict())
```

**Output**

```text
0 = bus, 1 = car, 2 = walk  (base: bus)
             car   walk
Intercept  0.481 -0.158
income     0.977 -0.727
truth: car [0.5, 1.0], walk [-0.2, -0.8]

relative-risk ratios:
             car  walk
Intercept  1.62  0.85
income     2.66  0.48

average marginal effects of income (bus, car, walk): [-0.045  0.244 -0.199]  sum = 0.0

car vs bus without walk: {'Intercept': 0.482, 'income': 0.971}
```

**Reading the output.** The data satisfy IIA, so dropping an alternative leaves the car-versus-bus coefficients nearly unchanged. A large change would be evidence against it.

### Ordered Choice
**Files:** [dataset (CSV)](../data/lec16-ordered-probit-and-logit-models.csv){: download } · [Python script](../code/lec16-ordered-probit-and-logit-models.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
from statsmodels.miscmodels.ordinal_model import OrderedModel

y = pd.Categorical(df["rating"], ordered=True)
X = df[["income", "health"]]
m = OrderedModel(y, X, distr="logit").fit(method="bfgs", disp=False)
cuts = m.model.transform_threshold_params(m.params.iloc[2:].to_numpy())[1:-1]
print("slopes:", m.params.iloc[:2].round(3).to_dict(), " truth {income: 0.9, health: 0.6}")
print("cut-points:", cuts.round(3), " truth [-1.5, 0, 1.8]")

step = 1e-4
me = (m.model.predict(m.params, X.assign(income=X["income"] + step))
      - m.model.predict(m.params, X.assign(income=X["income"] - step))) / (2 * step)
print("marginal effect of income on P(rating=j):", me.mean(axis=0).round(4))

print("\nbinary logit at each cut (proportional-odds check)")
for j in (1, 2, 3):
    b = sm.Logit((df["rating"] >= j).astype(int), sm.add_constant(X)).fit(disp=0)
    print(f"  rating >= {j}: income {b.params['income']:.3f}  health {b.params['health']:.3f}")
```

**Output**

```text
slopes: {'income': 0.838, 'health': 0.586}  truth {income: 0.9, health: 0.6}
cut-points: [-1.49   0.019  1.784]  truth [-1.5, 0, 1.8]
marginal effect of income on P(rating=j): [-0.123 -0.049  0.063  0.11 ]

binary logit at each cut (proportional-odds check)
  rating >= 1: income 0.874  health 0.611
  rating >= 2: income 0.820  health 0.563
  rating >= 3: income 0.799  health 0.552
```

**Reading the output.** The slopes are similar at every cut, as they should be. Marginal effects are negative for low ratings and positive for high ones.

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Method guides and online tools:</strong> <a href="../../../microeconometrics-guide/multinomial-logit.html">Multinomial logit (unordered outcome)</a> (<a href="../../../oes/index.html#multinomial">run online</a>) · <a href="../../../microeconometrics-guide/ordered-logit-probit.html">Ordered logit and probit (ordinal outcome)</a> (<a href="../../../oes/index.html#ordered">run online</a>) · <a href="../../../microeconometrics-guide/conditional-mixed-logit.html">Conditional and mixed logit (discrete choice among alternatives)</a> (<a href="../../../oes/index.html#choice">run online</a>)</p><p><strong>Related lectures:</strong> <a href="../../statistics/lectures/09-regression-glm.html">Statistics, Lecture 9: Linear Regression and Generalized Linear Models</a></p></div>

<!--/course-links-->

## Reading
- Train, *Discrete Choice Methods with Simulation*, chapters 3 and 5.
- Greene and Hensher, *Modeling Ordered Choices*.
