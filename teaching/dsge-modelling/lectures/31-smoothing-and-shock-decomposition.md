# Lecture 31 — Smoothing and Shock Decomposition

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Distinguish filtered from smoothed shocks and write the filtered shock in terms of the Kalman innovation.
- Compute a historical decomposition by feeding recovered shocks through the model one at a time.
- Explain why, with as many shocks as series and no measurement error, the shocks are recovered exactly, and what changes when either condition fails.
- Recognise four mistakes that return plausible-looking shocks: too few series, a wrong slope, a mean left in the data and wrong units.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** Given the estimated model and the data, what were the shocks, and how much of each quarter’s inflation does each shock explain?\
**Model and data:** baseline model and the Lecture 26–28 dataset (simulated, so the true shocks are known).\
**Software:** Python (own filter and smoother); Dynare 6.0 (`calib_smoother`, `shock_decomposition`).\
**Verified in this lecture:** agreement with Dynare’s smoother and decomposition; reconstruction of the data; comparison with the true shocks; four mistakes that return plausible-looking shocks.

</div>





<div class="remark" markdown="1">

**Story: Reading the past**

“The Governor does not ask what the parameters are,” says the supervisor. “She asks: was last year’s inflation the central bank’s doing, or bad luck?”

Ayesha nods, stirred by the idea. “The data are three series. The model says they were produced by three shocks. If I know the model, I can work backwards from the series to the shocks.”

“And if you cannot?”

“Then I am telling a story and calling it a number.” She grimaces at the thought.

</div>



## The idea and the equations

The solved model is \(y_t=Py_{t-1}+Q\varepsilon_t\). The *filtered* shock is the expectation of \(\varepsilon_t\) given the data up to \(t\); the *smoothed* shock uses the whole sample. For the filtered shock the Kalman filter gives \(\hat\varepsilon_{t|t}=Q'Z'F_t^{-1}v_t\), with \(v_t\) the prediction error and \(F_t\) its variance (Lecture 27). The smoothed states come from the Rauch–Tung–Striebel backward recursion, and the smoothed shocks from solving the state equation for \(\varepsilon_t\) given the smoothed \(y_t\) and \(y_{t-1}\).

The *historical decomposition* then feeds the shocks through the model one at a time: the contribution of shock \(j\) to the state is \(c^{(j)}_t=Pc^{(j)}_{t-1}+Q_{\cdot j}\hat\varepsilon_{j,t}\), and the contributions plus a term from the initial state add to the smoothed state.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** Two things make this lecture’s recovery unusually easy, and both are my choices: there is no measurement error, and there are as many shocks (three) as observed series (three). Real data have measurement error, and models with more shocks than series cannot be inverted. The chapter shows how much that matters.

</div>



## How we know the answers are right

1.  **Against Dynare’s smoother.** `calib_smoother` at the true parameters gives smoothed states that differ from mine by at most 5e-10, and smoothed shocks (divided by their standard deviations) by at most 1e-09 from the third quarter on. In the first two quarters the shocks differ by up to 0.25 standard deviations. I think this is because I treat the state before the sample as exactly zero when backing out the first shocks while Dynare also smooths that state, but I did not test this.

2.  **Reconstruction.** Feeding my smoothed shocks through the model reproduces the three observed series to within 3e-15.

3.  **Against the truth.** Because the data are simulated I can compare with the true shocks (Table below; the first two quarters are left out).

4.  **Against Dynare’s decomposition.** `shock_decomposition` gives contributions of the three shocks to inflation that differ from mine by at most 3e-03 from the tenth quarter on, and by up to 0.09 in the first ten, from the early-shock difference above working through persistence.

| Shock             | Filtered: corr. | Filtered: RMSE | Smoothed: corr. | Smoothed: RMSE | Smoothed, posterior-mean parameters: RMSE |
|:------------------|----------------:|---------------:|----------------:|---------------:|------------------------------------------:|
| \(\varepsilon^r\) |           1.000 |          0.000 |           1.000 |          0.000 |                                     0.080 |
| \(\varepsilon^u\) |           1.000 |          0.000 |           1.000 |          0.000 |                                     0.085 |
| \(\varepsilon^m\) |           1.000 |          0.000 |           1.000 |          0.000 |                                     0.110 |

![Left: true and estimated natural-rate shocks, filtered and smoothed (the points lie on the line). Right: contributions of the three shocks to inflation (stacked), and inflation (line).](../figs/ch31_sm_hd.png)

## Reading the output

With the true parameters the shocks are recovered exactly from the second quarter on: the errors are of the order of \(10^{-15}\) standard deviations (rounding error), for filtered and smoothed shocks alike; the filtered first-quarter shock is off by about 1.6 standard deviations, which is why the first two quarters are excluded from the table. This is not a triumph of smoothing. With three shocks and three series, and no measurement error, the three series pin down the three shocks of the period once the state is known, and in my computation the state was known after the first observation. The filtered and smoothed shocks coincide for this reason.

With the *posterior mean* parameters of Lecture 28 instead of the truth, the errors are 0.080, 0.085 and 0.110 standard deviations for the natural-rate, cost-push and policy shocks. That is the effect of parameter uncertainty on the recovered shocks.

In the decomposition, the natural-rate shock accounts for 70% of the sample variance of inflation, the cost-push shock for 24% and the policy shock for 11%. The three shares do not sum to 100 because the contributions are correlated in the sample. The shares computed from the *true* shocks are 70, 24 and 11%, the same to the printed precision. The standard deviation of inflation in the sample is 0.52 percentage points.

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“Shocks are recovered by the Kalman smoother at the posterior-mean parameters; the model has as many shocks as observables and no measurement error, so the shocks are exactly identified conditional on the parameters. The smoother agrees with Dynare 6.0 to 1e-09. In a simulation where the true shocks are known, the smoothed shocks have root mean squared errors of 0.080, 0.085 and 0.110 standard deviations at the posterior-mean parameters.”*

</div>



## Why did it break?

### Loud errors {#loud-errors .unnumbered}

```text
ERROR: v_brk_1.mod: line 20, cols 41-47: syntax error, unexpected NOGRAPH
ERRMSG: Dynare: preprocessing failed
```

```text
ERROR: shock_decomposition: Variable z was not declared.
ERRMSG: Dynare: preprocessing failed
```

The first is an option that `calib_smoother` does not accept; the second a variable that was not declared.

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Four mistakes that return plausible shocks**

Errors are root mean squared errors against the true shocks, in standard deviations.

**1. Fewer series than shocks.** Using only inflation and the policy rate: the natural-rate shock error is 0.56 (correlation 0.84), the cost-push shock 0.86 (correlation 0.56), the policy shock 0.13 (correlation 0.99). The smoother returns three shock series with no warning, and the policy shock still looks right.

**2. The wrong slope of the Phillips curve.** With \(\kappa\) doubled, the natural-rate and policy shocks are recovered exactly (errors 0.00 and 0.00) but the cost-push shock has an error of 0.88 and a correlation of 0.85. This is consistent with the cost-push shock being the residual of the Phillips curve, where \(\kappa\) sits; I did not prove it.

**3. A mean left in the data.** Adding 0.5 to inflation: the cost-push shock is on average \(+0.79\) standard deviations too high in every quarter, with a correlation with the truth of 1.00. A correlation hides a constant offset; the table of correlations would have passed it.

**4. Units.** Reading the smoothed natural-rate shock in the units of the model (multiplied by its standard deviation) instead of standard units gives an error of 0.62 against the standardised truth.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“With measurement error would the shocks still be recovered?”* No. I did not add measurement error, so I cannot say by how much it would degrade them.

2.  *“Are the shocks identified or just labelled?”* Conditional on the model, the labels come from the equations they enter. A different model could attribute the same data to different shocks.

3.  *“Does this work on real data?”* I do not know; the data here are simulated from the model.

</div>





<div class="remark" markdown="1">

**Story: A history with the true answer in the drawer**

Ayesha shows the Governor’s staff a stacked chart: for every quarter, how much of inflation came from each shock. The staff ask how she knows it is right, and she feels her cheeks go warm.

“Because I know the answer,” she says, with a small, nervous laugh, and lifts the sheet with the true shocks. “Because this is a test. With the real data I will not have this sheet, and I will say so.”

</div>





<div class="remark" markdown="1">

**Level up**

**Answer to the Lecture 30 prediction.** No: at the true parameters the smoothed shocks are no closer to the truth than the filtered ones, because both are exact here. They would differ if the model had measurement error or more shocks than series. **Predict:** Lecture 32 fits the *wrong* model to data from the extended one. Will the parameters of the wrong model be biased, and will its impulse responses be wrong in the same direction?

</div>

## Problem set
1. With three shocks and three observed series and no measurement error, show why the shocks are determined once the state is known.
2. At the true parameters the recovered shocks have RMSE 0.000 and correlation 1.000; with the posterior-mean parameters the RMSEs are 0.080, 0.085 and 0.110. What does the second set measure?
3. Using only inflation and the policy rate, the cost-push shock has RMSE 0.86 and correlation 0.56, while the policy shock has RMSE 0.13 and correlation 0.99. Explain why the policy shock still looks right.
4. Adding 0.5 to inflation leaves the correlation of the recovered cost-push shock with the truth at 1.00 but shifts it by +0.79 standard deviations. Why is a correlation table not a sufficient check?
5. Run Lab 31.1 and report RMSE and correlation for the four cases.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Given \(y_{t-1}\), the observed \(d_t=Zy_t\) with \(y_t=Py_{t-1}+Q\varepsilon_t\) gives three equations in three unknown shocks, \(d_t-ZPy_{t-1}=ZQ\varepsilon_t\); if \(ZQ\) is invertible the shocks are determined. The state itself is learned from the first observations, which is why the first two quarters are left out.

**2.** The second set measures the effect of parameter uncertainty: the recovered shocks are exact functions of the data given the parameters, so errors come only from using the posterior mean instead of the truth. Errors of 0.08 to 0.11 standard deviations are small relative to the shocks.

**3.** The policy shock is the residual of the interest-rate rule, which depends on observed inflation and rate directly; with these two series the rule's residual is nearly pinned down. The natural-rate and cost-push shocks enter the unobserved gap and the Phillips curve, so with the gap missing they cannot be separated. The smoother returns all three series without warning.

**4.** Correlation is unchanged by adding a constant to a series. The constant shows up as a mean error, which one finds by looking at the mean (or the RMSE) of the difference with the truth, and by comparing the mean of the recovered shock with zero, which is its unconditional mean.

**5.** Lab 31.1 gives, for the natural-rate, cost-push and policy shocks: with the true parameters 0.000/1.000 each; with \(\pi\) and \(i\) only 0.561/0.845, 0.871/0.569 and 0.129/0.992; with \(\kappa\) doubled 0.005/1.000, 0.886/0.847 and 0.000/1.000; with 0.5 left in inflation, a cost-push mean error of +0.79. The lecture reports 0.56, 0.86 and 0.13 for the second case, which differ in the second decimal because the lab uses filtered rather than smoothed states. With 0.5 left in inflation the lab also finds a policy-shock RMSE of 0.90, which the lecture does not report.
</details>

## Computational lab

### Lab 31.1 — Recovering shocks

*Data:* simulated, `code/data/est_data.csv`, with the true standardised shocks in `est_true_shocks.csv`. *Software:* Python with numpy. Files `est.py`, `lab31_shocks.py`.

1. Read `shocks`: it takes the filtered states and solves \(Q\varepsilon_t=y_t-Py_{t-1}\) by least squares.
2. Run it and compare with the true shocks.
3. Add a measurement error of standard deviation 0.1 to the data, recompute and report what happens.

*Starter*

```python
import numpy as np, est
d = np.loadtxt('../data/est_data.csv', delimiter=',', skiprows=1)
tru = np.loadtxt('../data/est_true_shocks.csv', delimiter=',', skiprows=1)
# TODO: filtered states from est.kalman_loglik(..., return_all=True); back out the shocks; compare with tru
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
columns: natural-rate shock | cost-push shock | policy shock
true parameters, pi x i observed             RMSE 0.000 corr 1.000  RMSE 0.000 corr 1.000  RMSE 0.000 corr 1.000
pi and i only (fewer series than shocks)     RMSE 0.561 corr 0.845  RMSE 0.871 corr 0.569  RMSE 0.129 corr 0.992
kappa doubled                                RMSE 0.005 corr 1.000  RMSE 0.886 corr 0.847  RMSE 0.000 corr 1.000
0.5 left in inflation                        RMSE 0.004 corr 1.000  RMSE 0.785 corr 1.000  RMSE 0.900 corr 1.000
mean error of the cost-push shock when 0.5 is left in inflation: +0.79 standard deviations
```

The first quarters are excluded (three quarters here). The lab does not compute the smoother or the historical decomposition; the book's `smooth.py` does.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 31, *Smoothing and Shock Decomposition*, in *From Decision to Dynamics* (PDF, page 190)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=190) · [Part VII, Estimating the Model](../../../dsge-book/index.html#part-VII)

**Lab files:** [`lab31_shocks.py`](../code/labs/lab31_shocks.py) · [`est.py`](../code/labs/est.py)

**Run scripts:** [`an_ch31.py`](../code/scripts/an_ch31.py) · [`run_ch31.m`](../code/scripts/run_ch31.m) · [`run_ch31b.m`](../code/scripts/run_ch31b.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=m-as">Bayesian estimation: small New Keynesian model</a> (DSGE Lab)</p></div>

<!--/course-links-->

## Further reading
- Durbin, J. and S. J. Koopman (2012), *Time Series Analysis by State Space Methods*, Oxford University Press, ch. 4.
- Rauch, H., F. Tung and C. Striebel (1965), "Maximum Likelihood Estimates of Linear Dynamic Systems," *AIAA Journal*.
- Smets, F. and R. Wouters (2007), "Shocks and Frictions in US Business Cycles," *American Economic Review* (historical decompositions).
