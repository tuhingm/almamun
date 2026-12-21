# Lecture 19 — Multinomial Choice

## Learning objectives
By the end of this lecture you should be able to:

1. derive multinomial logit from random utility;
2. interpret relative-risk ratios and marginal effects;
3. explain independence of irrelevant alternatives (IIA);
4. say when multinomial probit is worth its cost.

## 1. Random utility
\(U_{ij}=x_i'\beta_j+e_{ij}\), and person \(i\) picks the largest. With i.i.d. type I extreme-value errors,
\[
P_{ij}=\frac{\exp(x_i'\beta_j)}{\sum_k\exp(x_i'\beta_k)},\qquad\beta_{base}=0 .
\]

## 2. IIA
The odds between two alternatives do not depend on the others. It is restrictive when some alternatives are close substitutes.

## 3. Alternatives
Multinomial probit allows correlated errors but needs simulation and careful normalisation. Nested and mixed logit are common middle grounds.

```data
n = 3000
x = rng.normal(0, 1, n)
U = np.column_stack([np.zeros(n), 0.5 + 1.0 * x, -0.2 - 0.8 * x]) + rng.gumbel(0, 1, (n, 3))
choice = U.argmax(axis=1)
df = pd.DataFrame({"mode": choice, "income": x})
```

```lab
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

<!--LAB-->

**Reading the output.** The data satisfy IIA, so dropping an alternative leaves the car-versus-bus coefficients nearly unchanged. A large change would be evidence against it.

## Problem set
1. Why do the marginal effects sum to zero across alternatives?
2. Explain the red-bus, blue-bus problem.
3. Add correlated errors to two alternatives and repeat the subset exercise.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The probabilities always sum to one.
2. Adding a duplicate alternative should split one share, but logit draws from all alternatives in proportion.
3. The restricted estimates move away from the full ones.

</details>

## Reading
- Train, *Discrete Choice Methods with Simulation*, chapters 3 and 5.
