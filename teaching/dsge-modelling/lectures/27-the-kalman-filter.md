# Lecture 27 — The Kalman Filter

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Write the Kalman filter for a solved linear model and explain each line: prediction, surprise, update and the log-likelihood contribution.
- Initialise the filter at the stationary distribution and say when that is exact.
- Explain why the number of shocks must be at least the number of observed series, and recognise the Dynare error when it is not.
- Name five realistic mistakes that leave the likelihood computable, and say which ones are visible only by comparing against a known value.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How does a solved DSGE model become a number that says how well it fits the data, and what must be true for that number to exist?\
**Model and data:** those of Lecture 26 (simulated, 200 quarters).\
**Software:** Python (`est.py`); Dynare 6.0 for the comparison and the error message.\
**Verified in this lecture:** agreement with Dynare; the effect of five realistic mistakes on the likelihood.

</div>





<div class="remark" markdown="1">

**Story: The ledger of surprises**

“Imagine the Governor reads the three numbers each quarter,” says the supervisor, “and writes in a ledger what she expected and what she saw. A good model is one whose surprises are small, and unpredictable from the last.”

Ayesha thinks, then brightens. “The likelihood is the ledger’s total.”

“The log of it. And to write each line of the ledger she needs to know what she believes about the things she cannot see: the natural rate, the cost-push term. That belief is the filter.”

</div>



## The idea and the equations

The solved model is \(y_t=Py_{t-1}+Q\varepsilon_t\) with \(\varepsilon_t\sim N(0,I)\) and \(d_t=Zy_t\) the observed series (here \(\pi,x,i\)). Given what has been seen up to \(t-1\), the filter holds a belief \(\hat y_{t-1}\) with variance \(\Sigma_{t-1}\), predicts \(\hat y_{t|t-1}=P\hat y_{t-1}\), with variance \(P\Sigma_{t-1}P'+QQ'\), computes the surprise \(v_t=d_t-Z\hat y_{t|t-1}\) with variance \(F_t=Z(\cdot)Z'\), updates the belief, and adds \(-\tfrac12\big(m\log2\pi+\log|F_t|+v_t'F_t^{-1}v_t\big)\) to the log-likelihood. The first belief is the stationary one: the solution of \(\Sigma=P\Sigma P'+QQ'\).



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** I use a linear model and Gaussian shocks, so the filter is exact. There is no measurement error, which is rarely true of real data. A nonlinear model would need a particle filter; I did not build one.

</div>



## How we know the likelihood is right

1.  **Against Dynare 6.0.** At the true parameters my log-likelihood is \(-354.0935\). Dynare’s initial log posterior with uniform priors is \(-358.3932\); adding the prior constant \(-4.2996\) to my likelihood gives \(-358.3931\). Agreement to four decimal places.

2.  **Fewer shocks than observables.** The filter needs one source of surprise for each series seen. With two shocks and three series the prediction errors of the three series are driven by only two sources of surprise, so their variance matrix is singular once the filter has learned the states, and there is no likelihood. Lecture 7 warned that Part VII would need shocks at least as numerous as observables. Dynare stops before computing:

    ```text
ESTIMATION_CHECKS: There was an error in computing the likelihood for initial parameter values.
ESTIMATION_CHECKS: If this is not a problem with the setting of options (check the error message below),
ERRMSG: initial_estimation_checks:: Estimation can't take place because there are less declared shocks than observed variables!
```

    (In my own filter the matrix \(F_t\) is not exactly singular in the first quarters, because the initial uncertainty about the states adds variance; its smallest eigenvalue at the first prediction was 6e-02. I did not examine the filter’s behaviour further than that: the error above is the real signal.)

## Five mistakes the likelihood does not announce



<div class="remark" markdown="1">

**What breaks silently: Silent errors: each runs and returns a number**

All changes are relative to the log-likelihood at the true parameters, \(-354.0935\).

**1. Data in decimals when the model is in percent:** the likelihood goes *up*, by \(+322\). A likelihood that improves after a rescaling of the data is not a better fit: the density of smaller numbers is larger, and the model’s shocks no longer match the data’s scale.

**2. A constant not removed.** Data for inflation with a mean of 0.5 instead of 0: \(-160.6\).

**3. The wrong timing.** The policy rate observed one quarter late: \(-63.6\).

**4. A badly chosen initial belief.** Starting with zero uncertainty changes the likelihood by \(+0.905\); a very large initial variance, by \(-11.51\). At 200 quarters the first is small and the second is not, because the diffuse start costs a few quarters of information about stationary variables.

**5. A wrong parameter.** Doubling \(\kappa\) costs \(-83.9\), a response to inflation of 1.2 instead of 1.5 costs \(-6.1\), and a persistence of 0.9 in the natural rate instead of 0.8 costs \(-32.5\). Compare with the effect of the mistakes above: errors in units or timing can be larger than errors in parameters.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We evaluate the likelihood with the Kalman filter initialised at the stationary distribution of the model’s state, with no measurement error and as many shocks as observed series. Our own implementation agrees with Dynare 6.0 to four decimals at the true parameters.”*

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Why no measurement error?”* To keep the number of shocks equal to the number of observables; adding measurement error would allow more series than shocks. I did not explore it.

2.  *“Why the stationary start?”* It is exact when all variables are stationary, as here.

3.  *“How did you check units?”* Silent error 1 shows that the likelihood itself does not.

</div>





<div class="remark" markdown="1">

**Story: The ledger**

Ayesha hands the supervisor her ledger: three columns of expected and seen, and a total. He runs a finger down the last page, and she watches his face, anxious.

“And if I tell you the numbers were in tenths?”

“Then the total would look better,” she says, “and be meaningless.” He nods, slowly, and smiles at last. “Write that on the first page.”

</div>





<div class="remark" markdown="1">

**Level up**

A likelihood is a function of nine numbers. Lecture 28 adds beliefs about them before seeing the data and draws from the result. **Predict:** with a prior centred on the truth, where will the posterior mean lie relative to the truth and to the maximum likelihood estimate?

</div>

## Problem set
1. At the true parameters the log-likelihood is \(-354.0935\); Dynare's log posterior with uniform priors is \(-358.3932\). Explain why they differ and show that they agree.
2. With two shocks and three observed series the matrix \(F_t\) becomes singular once the filter has learned the states. Explain why, and why in this lecture \(F_t\) is not singular in the first quarters.
3. Rescaling the data to decimals raises the log-likelihood by 322. Explain why this does not mean a better fit, and give the correction a careful researcher would use to check units.
4. Rank the five silent mistakes of the lecture by the size of the change in the log-likelihood. Which is larger, an error in units or an error in a parameter?
5. Run Lab 27.1 and report the change in the log-likelihood for \(\phi_\pi=1.2\), \(\phi_\pi=1.8\), \(\kappa=0.10\), \(\kappa=0.30\) and \(\rho_i=0.5\). Which parameter does the likelihood pin down most tightly?

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Uniform priors add the log of the prior density, \(-\sum\log(\text{width})=-4.2996\), to the likelihood. So \(-354.0935-4.2996=-358.3931\), which agrees with Dynare's \(-358.3932\) to rounding. Agreement with an independent program at a known point is the real check on the filter.

**2.** The prediction errors of three series are driven by two shocks once the state is known, so their variance matrix has rank 2 and \(\log|F_t|\) is \(-\infty\). In the first quarters the initial uncertainty about the states adds variance, so \(F_t\) is not exactly singular (the lecture reports a smallest eigenvalue of 0.06); that is a warning that the likelihood is not defined, not a sign that it is. Dynare refuses before computing.

**3.** The density of a smaller number is larger: the \(-\tfrac12\log|F_t|\) and the quadratic term change when the scale of the data changes. A likelihood that rises after a change of units has not improved the fit. Check units by comparing the sample standard deviations of each series with the model's implied standard deviations before estimating, and by comparing against a known value.

**4.** From the lecture: units \(+322\) (in absolute value 322), constant not removed \(-160.6\), doubling \(\kappa\) \(-83.9\), persistence 0.9 in the natural rate \(-32.5\), timing \(-63.6\), diffuse start \(-11.5\), \(\phi_\pi=1.2\) \(-6.1\). Errors in units and timing are larger than all but the biggest parameter errors.

**5.** Lab 27.1 prints the changes: \(-5.931\), \(-6.065\), \(-17.882\), \(-49.417\) and \(-66.278\). The likelihood is least sensitive to \(\phi_\pi\) and most sensitive to \(\rho_i\) in this experiment, consistent with the standard errors of Lecture 26 (15% against 4%). Note that these are changes in one parameter with the others held at their true values, not profile likelihoods.
</details>

## Computational lab

### Lab 27.1 — The Kalman filter and the likelihood

*Data:* simulated, in `code/data/est_data.csv`. *Software:* Python with numpy. Files `est.py`, `lab27_kalman.py`.

1. Read `kalman_loglik` in `est.py` and match each line to the equations of the lecture.
2. Run `lab27_kalman.py`; compare the first number with \(-354.0935\).
3. Break the code on purpose in two of the five ways of the lecture (units, constant) and record the change.

*Starter*

```python
import numpy as np, est
d = np.loadtxt('../data/est_data.csv', delimiter=',', skiprows=1)
P, Q = est.solve_model(est.TRUE); Z = est.Zmat(["pi", "x", "i"])
# TODO: log-likelihood at the true parameters; then at d/100 and at d with 0.5 added to inflation
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
log-likelihood at the true parameters: -354.0935
  phipi  = 1.20 : log-likelihood change   -5.931
  phipi  = 1.80 : log-likelihood change   -6.065
  kappa  = 0.10 : log-likelihood change  -17.882
  kappa  = 0.30 : log-likelihood change  -49.417
  rhoi   = 0.50 : log-likelihood change  -66.278
mean of the innovations (pi, x, i): [ 0.003  0.053 -0.029]
```

The first line equals \(-354.0935\), the value that agrees with Dynare. Dividing the data by 100 and adding 0.5 to inflation are two edits to `d`; run them and compare with the lecture (\(+322\) and \(-160.6\)).
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 27, *The Kalman Filter*, in *From Decision to Dynamics* (PDF, page 176)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=176) · [Part VII, Estimating the Model](../../../dsge-book/index.html#part-VII)

**Lab files:** [`lab27_kalman.py`](../code/labs/lab27_kalman.py) · [`est.py`](../code/labs/est.py)

**Run scripts:** [`an_ch27.py`](../code/scripts/an_ch27.py) · [`run_ch27a.m`](../code/scripts/run_ch27a.m) · [`run_ch27b.m`](../code/scripts/run_ch27b.m)

**Try it in OES:** [Time-varying-parameter regression (Kalman filter)](../../../oes/index.html#tvp_regression) · [Bayesian structural time series (local level / trend, seasonal, forecasts)](../../../oes/index.html#bsts)

</div>

<!--course-links-->

<div class="remark"><p><strong>Related lectures in other courses</strong></p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/11-dsge-estimation.html">Advanced Macroeconomics, Lecture 11: DSGE Estimation: Likelihood, Bayesian Inference, and Model Evaluation</a> · <a href="../../monetary-economics/lectures/13-bayesian-estimation.html">Monetary Economics, Lecture 13: Bayesian Estimation of Monetary DSGE Models</a></p></div>

<!--/course-links-->

## Further reading
- Hamilton, J. (1994), *Time Series Analysis*, Princeton University Press, ch. 13.
- Durbin, J. and S. J. Koopman (2012), *Time Series Analysis by State Space Methods*, Oxford University Press.
- Fernández-Villaverde, J., J. Rubio-Ramírez and F. Schorfheide (2016), "Solution and Estimation Methods for DSGE Models," *Handbook of Macroeconomics*, vol. 2.
- Herbst, E. and F. Schorfheide (2015), *Bayesian Estimation of DSGE Models*, Princeton University Press.
