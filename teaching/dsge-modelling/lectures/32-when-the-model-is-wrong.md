# Lecture 32 — When the Model Is Wrong

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Define pseudo-true parameters and explain why maximum likelihood on a misspecified model converges to them and not to the truth.
- Read the pseudo-true table and say which parameters absorb the omitted inertia.
- Compare impulse responses from the true and fitted models and explain why the distortion has no single direction.
- Evaluate a policy rule across two models, and compute the loss from trusting the wrong one and the regret of a robust rule.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If the model I estimate is a simplification of the truth, what do the estimates mean, and what happens when a central bank sets policy using them? (This answers the question left open in Lecture 10: “Optimal policy assumes the central bank knows the model exactly. What if the model is misspecified?”)\
**Models and data:** data simulated from the extended model of Lecture 29 (habit and indexation); the fitted model is the baseline of Lecture 26, which lacks both.\
**Software:** Python (own solver, likelihood, optimiser); Dynare 6.0 for the variances and error messages.\
**Verified in this lecture:** model variances against Dynare; the size of the bias in a long sample; two silent errors.

</div>





<div class="remark" markdown="1">

**Story: The map that fits the roads it has seen**

“Your baseline model fits the data nicely,” says the supervisor. “Variances match. What does it get wrong?”

Ayesha has been dreading this, and her stomach tightens. “Everything I did not put in. Its parameters are not wrong in the way a typo is wrong. They are the best the wrong map can do.”

“And if the Governor uses that map to choose her rule?” he asks, more softly.

“Then she will choose the rule that is best for the map.”

</div>



## The idea

When the fitted model is not the data-generating process, the maximum-likelihood estimate does not converge to the true parameters (there are none in the fitted model that correspond to the truth). It converges to the *pseudo-true* parameters, those that make the fitted model closest to the truth in the sense of the likelihood. I approximate the pseudo-true values by fitting the baseline to a long sample (3000 quarters) from the extended model. That is not the population limit, and I do not know how close it is.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** One true model, one wrong model, one seed per sample size. The policy exercise uses one family of rules (inertia \(\rho_i=0.7\), output response \(\phi_x=0.125\) held fixed, only \(\phi_\pi\) varying), the quadratic loss of Lecture 10, \(\pi^2+\alpha_x x^2\) with \(\alpha_x=\kappa/\varepsilon\), plus a term \(\alpha_i i^2\) with \(\alpha_i=\)0.10 that I added so that the best rule is not infinite. The weight \(\alpha_i\) is my choice, not derived. The Lecture 10 loss was derived for the baseline model; I did not re-derive it for the extended model and use the same loss in both.

</div>



## What the wrong model estimates

| Parameter  | True (extended) | Baseline fitted, \(T=200\) | Baseline fitted, \(T=3000\) |
|:-----------|----------------:|---------------------------:|----------------------------:|
| kappa      |            0.17 |                      0.259 |                       0.226 |
| phipi      |             1.5 |                      1.692 |                       1.453 |
| phix       |           0.125 |                      0.171 |                       0.227 |
| rhoi       |             0.7 |                      0.661 |                       0.665 |
| rhor       |             0.8 |                      0.863 |                       0.890 |
| rhou       |             0.5 |                      0.701 |                       0.742 |
| sigr       |             0.4 |                      0.251 |                       0.214 |
| sigu       |             0.2 |                      0.203 |                       0.190 |
| sigm       |            0.25 |                      0.279 |                       0.274 |
| \(h\)      |             0.5 |                      \(0\) |                       \(0\) |
| \(\gamma\) |             0.5 |                      \(0\) |                       \(0\) |

The long-sample fit differs from the truth in several parameters, and for \(\rho_u\), \(\rho_r\) and \(\phi_x\) the gap did not shrink with sample size (for \(\phi_\pi\) it did): the table shows the \(T=200\) and \(T=3000\) fits side by side (the \(T=200\) fit is on the Lecture 29 dataset). The wrong model absorbs the missing inertia in the persistence of the shocks: \(\rho_u\) and \(\rho_r\) are pushed up (0.742 and 0.890 against 0.5 and 0.8), and the slope \(\kappa\) to 0.226 (true 0.17, but the true curve also has the factor \(1/(1+\beta\gamma)\), so the comparison of the slope is not like with like).

The fitted model still looks acceptable if one only compares variances. Its variances of inflation, output gap and the interest rate, relative to the true model’s, are 1.01, 0.84 and 1.17. The log-likelihood is lower than the truth’s by 0.182 per observation. This is the sense in which a misspecified model can match the unconditional moments and still be wrong.

## How we know the numbers are right

1.  **Variances against Dynare.** For seven values of the inflation coefficient the variances of inflation, the gap and the interest rate in the true model from Dynare 6.0 agree with my Lyapunov computation to 5e-10.

2.  **The likelihood and the solution** are those verified in Lectures 27 and 29 (agreement with Dynare to four decimals).

3.  I did not verify the pseudo-true values by a second optimiser; they come from Nelder–Mead followed by BFGS. I did not check that the optimum is global.

## Impulse responses

| Response to a one-s.d. shock (pp)            | True (extended) | Fitted baseline |
|:---------------------------------------------|----------------:|----------------:|
| Policy shock: impact on \(\pi\)              |      \(-0.402\) |      \(-0.553\) |
| Policy shock: impact on \(x\)                |      \(-0.979\) |      \(-1.448\) |
| Policy shock: peak of \(\pi\)                |      \(-0.439\) |      \(-0.553\) |
| Policy shock: sum of \(\pi\), 20 quarters    |      \(-1.350\) |      \(-0.942\) |
| Cost-push shock: impact on \(\pi\)           |           1.632 |           1.610 |
| Cost-push shock: peak of \(\pi\)             |           1.632 |           1.610 |
| Cost-push shock: sum of \(\pi\), 20 quarters |           2.755 |           4.595 |

![Responses of inflation in the true model and in the fitted baseline (left, middle), and loss as a function of the policy response to inflation, each relative to its own minimum (right).](../figs/ch32_ms_irf.png)

The two models disagree about the economy’s response. After a policy shock the fitted model has a larger impact on inflation and a response that peaks in quarter 1 instead of quarter 2, and a smaller cumulative response over 20 quarters (\(-0.942\) against \(-1.350\)). After a cost-push shock the impact is close, but the cumulative response is 4.595 against 2.755. The distortion is not in one direction: the wrong model overstates the impact and understates the sum for the policy shock, and overstates the sum for the cost-push shock. So a prediction made in Lecture 31 (“the wrong model’s responses will be wrong in the same direction”) does not hold.

## Policy under the wrong model

The rule that minimises the loss in the true model has \(\phi_\pi=\)8.00; the one that minimises it in the fitted model has \(\phi_\pi=\)21.50. If the central bank trusts the fitted model, the true loss at its chosen rule is 0.2130, against 0.1677 at the true optimum: 27.0% higher. The fitted model *predicts* a loss of 0.0863 for its chosen rule, which is \(-59\)% relative to what the true model delivers. The central bank would expect much better outcomes than it gets.

A *robust* rule that minimises the larger of the two relative regrets across the two models has \(\phi_\pi=\)11.00, and costs at most 3.2% in the true model and 3.2% in the fitted one. These very large responses reflect the small weights on output and interest-rate variability in the loss, and the absence of any constraint on implementation; I do not offer them as policy advice. The conclusion that matters is the comparison across models: a rule chosen against two plausible models loses little in either, a rule tuned to one loses much in the other.

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“The baseline model is misspecified relative to the data-generating process. Its estimates converge to pseudo-true values that differ from the truth; fitting to 3000 quarters of simulated data gives \(\hat\rho_u=\,\)0.742 against a true 0.5. Using the fitted model to set the policy rule increases the true loss by 27.0% relative to the true optimum in our experiment, and the fitted model understates the loss at its own optimum by \(-59\)%. A rule that minimises the worst-case relative regret across both models loses at most 3.2% in either.”*

</div>



## Why did it break?

### Loud errors {#loud-errors .unnumbered}

Without `noprint`, Dynare refuses a rule that violates the Taylor principle:

```text
ERRMSG: Blanchard & Kahn conditions are not satisfied: indeterminacy.
```

My own solver stops on the same rule with its own message:

```text
ERRMSG: Blanchard-Kahn fails in own solver: 6 non-explosive roots for 5 variables
```

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Two that run without a word**

**1. `noprint` hides the failure.** The same \(\phi_\pi=0.5\) run with `stoch_simul(..., noprint)` returns without any message at all:

```text
(solved without error)
```

The model has no determinate solution and Dynare did not say so in this run. Any variance or response read from that run is not a solution of the model. Appendix D lists the other effects of `noprint` that I found.

**2. Judging a policy by the model that chose it.** The fitted model reports a loss of 0.0863 at its optimal rule, \(-59\)% relative to the true loss of 0.2130. Nothing in the fitted model’s output signals this; the check requires a second model.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Would a specification test have caught the missing habit?”* I computed a likelihood-ratio statistic in Lecture 29 and a Bayes factor in Lecture 30; both prefer the extended model on these data. I did not run other specification tests.

2.  *“Is this robust rule the right notion of robustness?”* It is one (minimax relative regret across two models). Robust-control approaches use others; I did not implement them.

3.  *“Does this generalise?”* One pair of models and one seed per sample size. I cannot say.

</div>





<div class="remark" markdown="1">

**Story: The rule that was never tested on the other map**

Ayesha brings two plots to the Governor: one rule, best on the first map; another, almost as good on both.

“The first is better,” says the Governor, impatient, wanting a clear answer.

“On the map it was drawn from,” says Ayesha, and her voice shakes only a little. “I do not know that it is the territory.”

</div>





<div class="remark" markdown="1">

**Level up**

**Answer to the Lecture 31 prediction.** Yes, the fitted model’s parameters are biased, as table above shows; no, the distortion of the impulse responses is not in a single direction. **Predict:** Part VIII leaves the representative agent. In a model with heterogeneous households, will a given cut in the policy rate change aggregate consumption by more, or by less, than in the representative-agent model?

</div>

## Problem set
1. The fitted baseline has \(\hat\rho_u=0.742\) at \(T=3000\) against a true 0.5. Explain why this does not shrink as \(T\) grows, and in which direction.
2. The fitted model's variances of inflation, the gap and the rate are 1.01, 0.84 and 1.17 times the true model's. Why does matching variances not show the model is right?
3. Under the rule that is optimal in the fitted model the true loss is 0.2130, against 0.1677 at the true optimum. Compute the percentage increase, and compute how far the fitted model's predicted loss (0.0863) is below the true loss at that rule.
4. The robust rule minimises the larger of the two relative regrets. Explain why it can cost little in both models while the tuned rule costs much in one.
5. Run Lab 32.1 and compare the \(T=200\) estimates with the lecture's table. Then compute the impulse-response comparison and say which quantities the lab reports differently from the lecture and why.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The fitted model has no \(h\) or \(\gamma\), so the likelihood is maximised over a set that does not contain the truth. The estimates converge to the point of that set closest to the truth in the Kullback–Leibler sense (the pseudo-true value), and more data only pins down that point more precisely. The shocks' persistence is pushed up (0.742 against 0.5) because it is the only persistence the model has.

**2.** The unconditional variances are three numbers; a model with nine free parameters can match them while implying wrong dynamics (impulse responses, serial correlation). The log-likelihood, which uses the whole autocovariance structure, is lower by 0.182 per observation, and the impulse responses differ (policy shock, impact on output \(-0.979\) true against \(-1.448\) fitted).

**3.** \((0.2130-0.1677)/0.1677=27.0\%\) higher. The fitted model predicts 0.0863, which is \((0.0863-0.2130)/0.2130=-59.5\%\), reported in the lecture as \(-59\%\): the central bank would expect much better outcomes than it gets.

**4.** Regret measures loss relative to each model's own minimum. A rule that sits between the two optima is not best in either model but its regret is small in both when the loss is flat near the minimum; a rule tuned to one model is on the steep side of the other model's loss. The lecture reports a maximum regret of 3.2% for the robust rule against 27.0% for the tuned one. The very large \(\phi_\pi\) values come from the small loss weights on output and the rate and are not policy advice.

**5.** The lab's \(T=200\) estimates match the table: \(\kappa=0.259\), \(\phi_\pi=1.692\), \(\phi_x=0.171\), \(\rho_i=0.661\), \(\rho_r=0.863\), \(\rho_u=0.701\), \(\sigma_r=0.251\), \(\sigma_u=0.203\), \(\sigma_m=0.279\). The impulse responses in the lecture's table are for the \(T=3000\) fit and, in the true model, equal the lab's values divided by the shock's standard deviation (for example \(-0.100/0.25=-0.40\), against the lecture's \(-0.402\)), so they are responses to a unit-size shock. The lab reports responses to a one-standard-deviation shock at the \(T=200\) fit, and its fitted-model numbers differ from the lecture's for that reason.
</details>

## Computational lab

### Lab 32.1 — What a wrong model estimates

*Data:* simulated from the extended model, `code/data/hab_data.csv`. *Software:* Python with numpy and scipy; about 20 seconds. Files `est.py`, `est2.py`, `own_solver.py`, `lab32_misspec.py`.

1. Fit the baseline (\(h=\gamma=0\)) and list the estimates against the truth.
2. Compute impulse responses of inflation to the policy and cost-push shocks in the true and fitted models.
3. Repeat with a longer simulated sample (change the seed and the length) and report which estimates move toward the truth and which do not.

*Starter*

```python
import numpy as np, est, est2
d = np.loadtxt('../data/hab_data.csv', delimiter=',', skiprows=1)
# TODO: maximise est2.loglik2 with h = gamma = 0; build P, Q for the fitted and true models; compare responses
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
baseline fitted to data from the extended model (T=200):
  kappa  true 0.170 fitted 0.259
  phipi  true 1.500 fitted 1.692
  phix   true 0.125 fitted 0.171
  rhoi   true 0.700 fitted 0.661
  rhor   true 0.800 fitted 0.863
  rhou   true 0.500 fitted 0.701
  sigr   true 0.400 fitted 0.251
  sigu   true 0.200 fitted 0.203
  sigm   true 0.250 fitted 0.279
response of inflation to a one-s.d. shock         true    fitted
policy shock: impact                            -0.100    -0.159
policy shock: sum over 20 quarters              -0.338    -0.262
cost-push shock: impact                          0.326     0.238
cost-push shock: sum over 20 quarters            0.551     0.553
```

The estimates match the lecture's \(T=200\) column. The \(T=3000\) fit, the policy-loss comparison and the robust rule are in the book's scripts (`an_ch32.py`, `sens30.py`) and were not rerun here; the lab covers the estimation and impulse-response part only.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 32, *When the Model Is Wrong*, in *From Decision to Dynamics* (PDF, page 194)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=194) · [Part VII, Estimating the Model](../../../dsge-book/index.html#part-VII)

**Lab files:** [`lab32_misspec.py`](../code/labs/lab32_misspec.py) · [`est.py`](../code/labs/est.py) · [`est2.py`](../code/labs/est2.py) · [`own_solver.py`](../code/labs/own_solver.py)

**Run scripts:** [`an_ch32.py`](../code/scripts/an_ch32.py) · [`run_ch32.m`](../code/scripts/run_ch32.m) · [`run_ch32b.m`](../code/scripts/run_ch32b.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Related lectures in other courses</strong></p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/14-empirical-policy.html">Advanced Macroeconomics, Lecture 14: Quantitative Macro Policy Analysis, Validation, and Replication</a></p></div>

<!--/course-links-->

## Further reading
- White, H. (1982), "Maximum Likelihood Estimation of Misspecified Models," *Econometrica*.
- Hansen, L. and T. Sargent (2008), *Robustness*, Princeton University Press.
- Levin, A. and J. Williams (2003), "Robust Monetary Policy with Competing Reference Models," *Journal of Monetary Economics*.
- Canova, F. and L. Sala (2009), "Back to Square One: Identification Issues in DSGE Models," *Journal of Monetary Economics*.
