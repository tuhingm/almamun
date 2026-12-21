# Lecture 20 — Ordered Choice

## Learning objectives
By the end of this lecture you should be able to:

1. model ordered categories with cut-points;
2. interpret signs and marginal effects;
3. assess the proportional-odds restriction;
4. avoid treating category codes as cardinal.

## 1. Model
\(y^*=x'\beta+e\) and \(y=j\) if \(\mu_{j-1}<y^*\le\mu_j\). Then
\[
P(y=j\mid x)=G(\mu_j-x'\beta)-G(\mu_{j-1}-x'\beta).
\]

## 2. Signs
A positive coefficient lowers the probability of the lowest category and raises that of the highest. The sign for middle categories is ambiguous.

## 3. Proportional odds
One slope vector serves all thresholds. Check it by running a separate binary logit at each cut.

```data
n = 3000
health = rng.normal(0, 1, n)
income = rng.normal(0, 1, n)
ys = 0.9 * income + 0.6 * health + rng.logistic(0, 1, n)
rating = np.digitize(ys, [-1.5, 0.0, 1.8])
df = pd.DataFrame({"rating": rating, "income": income, "health": health})
```

```lab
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

<!--LAB-->

**Reading the output.** The slopes are similar at every cut, as they should be. Marginal effects are negative for low ratings and positive for high ones.

## Problem set
1. Why is no intercept estimated?
2. Show that the marginal effects sum to zero.
3. Generate data with a slope that differs by threshold and repeat the check.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. An intercept is not separately identified from the cut-points.
2. Differentiate the identity \(\sum_jP_j=1\).
3. The binary-logit slopes now vary systematically; consider a generalised ordered model.

</details>

## Reading
- Greene and Hensher, *Modeling Ordered Choices*.
