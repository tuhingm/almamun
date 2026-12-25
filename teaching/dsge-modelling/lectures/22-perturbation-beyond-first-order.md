# Lecture 22 — Perturbation Beyond First Order

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Explain what a first-order solution leaves out (risk, asymmetry, curvature) and what second-order perturbation with pruning adds.
- Use the Brock–Mirman model, whose exact policy is \(k'=\alpha\beta Ak^{\alpha}\), as a benchmark to measure the error of perturbation solutions.
- Read a table of errors for shocks of 5%, 20% and 50% and say where first order is acceptable and where it is not.
- Compare first-order, unpruned second-order, pruned second-order and the nonlinear path for a bank-capital shock, and describe an honest failure (order 3 crashed).

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How accurate is a first-order solution for a large shock, and what does second-order perturbation with pruning add?\
**Models:** the banking economy of Lecture 16 (a 5% fall in capital quality) and the Brock–Mirman growth model, whose exact solution is known.\
**Data:** none. **Software:** Dynare 6.0 on Octave (`gk_bank.mod`, `bm.mod`), orders 1 and 2; order 3 crashed (below).\
**Verified in this lecture:** the comparison with the exact Brock–Mirman solution; the comparison with the nonlinear perfect-foresight path; the match of the first-order simulation with Dynare’s impulse response.

</div>





<div class="remark" markdown="1">

**Story: The tangent**

Ayesha draws a curve on the whiteboard in the supervisor’s office, a gentle bend, and a straight line touching it at one point. “Near the point they are the same,” she says. “Far from it, they are not.”

“Is a fall of half near, or far?” he asks, and she sees he is enjoying himself.

She looks at her own drawing for a while, uneasy. “I do not know yet,” she says. “I would have to compute the curve.”

“Then compute it.”

</div>



## The method in one page

A perturbation solution writes the model’s policy function as a Taylor series around the steady state. Order one is the tangent: \(x_t=\bar x+g_xx_{t-1}+g_u u_t\). Order two adds squares and cross-products of the state and the shock, and a constant that depends on the variance of the shocks, so that the average of the economy is not at the deterministic steady state but at the **stochastic steady state**. Two consequences matter. First, the second-order solution can be unstable even when the model is stable: terms such as \(x_{t-1}^2\) feed back into themselves. **Pruning** removes the offending feedback by computing the second-order terms from the first-order solution, not from the second-order one, and keeps the simulated paths bounded. Second, a path computed from the second-order solution includes the constant, so to compare it with a deterministic impulse response one must subtract the path that the same solution gives *without* the shock. I call the difference a *generalised* response; it is what the figure and tables below use.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** I compare the solutions with a deterministic perfect-foresight path, which is itself a definition of “the nonlinear response”: it ignores the possibility of future shocks. The generalised response of the second-order solution ignores them too, apart from the constant. Neither is the average response in a simulation with continuing shocks; that would need simulation and averaging, which I did not do. And I did not compute order three: Dynare 6.0 on Octave crashed (see the end of the chapter).

</div>



## The Dynare files

The banking model is the one of Lecture 16 and is not reprinted. The only change is the line `stoch_simul(order=2, irf=0, nograph, nomoments);`. Paths come from Dynare’s own simulation function `simult_` with a single shock in the first period and zeros afterwards, once with the shock and once without. The second model is the textbook growth model with log utility and full depreciation, whose exact policy function is \(k_t=\alpha\beta A_tk_{t-1}^{\alpha}\):

```matlab
// bm.mod -- Brock-Mirman growth model: log utility, full depreciation. Exact policy function: k = alpha*beta*A*k(-1)^alpha.
var k c y A lA;
varexo e;
parameters alpha beta rho;
alpha = 0.33; beta = 0.99; rho = 0.9;
model;
  y = A*k(-1)^alpha;
  c = y - k;
  1/c = beta*alpha*A(+1)*k^(alpha-1)/c(+1);      // Euler equation
  A = exp(lA); lA = rho*lA(-1) + e;
end;
initval; k = (alpha*beta)^(1/(1-alpha)); y = k^alpha; c = y - k; A = 1; lA = 0; end;
shocks; var e; stderr 0.01; end;
steady;
check;
stoch_simul(order=2, irf=0, nograph, nomoments);
```

## How we know it is right

The first-order simulation, run through the same `simult_` code, reproduces Dynare’s own impulse response (reversed in sign) to 2e-11, so the simulation tool is not distorting anything. For the banking model the benchmark is the nonlinear perfect-foresight path; for the Brock–Mirman model it is the exact solution, which I wrote independently in Python.

| Shock to \(\log A\) | Exact peak response of \(k\) (%) | Error, 1st order (pp) | Error, 2nd order, pruned (pp) | Ratio |
|--------------------:|---------------------------------:|----------------------:|------------------------------:|------:|
|                  5% |                              6.3 |                 0.193 |                         0.004 |    48 |
|                 20% |                             27.9 |                 3.290 |                         0.264 |    12 |
|                 50% |                             85.0 |                23.466 |                         4.554 |     5 |



<div class="remark" markdown="1">

**Read this first**

**Brock–Mirman.** The exact solution is a log-linear policy in \(k\) and \(A\). Because the model is in levels, a first-order solution misses its curvature: after a 5% shock to \(\log A\) the largest error in \(k\) over 40 quarters is 0.193 percentage points of the steady-state capital stock (peak response 6.3%), against 0.004 for second-order pruned, a factor of 48. After a 20% shock the errors are 3.290 and 0.264; after a 50% shock, 23.466 and 4.554. Second order is much better and still far from exact for a shock of 50%. This is not a model with an unusual curvature: it is the textbook one.

</div>



## The banking model

| Solution       | \(Y\) trough | \(I\) trough | \(Q\) trough | \(N\) trough | gap \(Y\) | gap \(I\) | gap \(Q\) | gap \(N\) |
|:---------------|-------------:|-------------:|-------------:|-------------:|----------:|----------:|----------:|----------:|
| 1st            |    \(-4.46\) |    \(-9.80\) |    \(-7.57\) |   \(-47.98\) |      0.06 |      0.91 |      0.22 |      2.67 |
| 2nd, unpruned  |    \(-4.32\) |    \(-9.95\) |    \(-7.71\) |   \(-46.60\) |      0.32 |      1.47 |      0.26 |      3.85 |
| 2nd, pruned    |    \(-4.42\) |   \(-10.20\) |    \(-7.71\) |   \(-46.60\) |      0.02 |      0.20 |      0.08 |      0.32 |
| Nonlinear path |    \(-4.43\) |   \(-10.33\) |    \(-7.80\) |   \(-46.92\) |         – |         – |         – |         – |

![Responses to a 5% fall in capital quality in the banking model (investment, bank net worth) and to a 20% productivity shock in the Brock–Mirman model. Dynare 6.0.](../figs/ch22_ho_irf.png)



<div class="remark" markdown="1">

**Read this first**

**What pruned second order buys.** For the 5% fall of capital quality, the largest gap between the first-order response and the nonlinear path is 0.91 points for investment and 2.67 for bank net worth. For the pruned second-order generalised response they are 0.20 and 0.32: it closes 78% of the gap for investment and 88% for net worth. The answer to the Level-up question of Lecture 21 is therefore: most, not all. Net worth at its trough is \(-47.98\)% at first order, \(-46.60\)% at second order and \(-46.92\)% on the nonlinear path.

**The stochastic steady state.** With a 5% standard deviation of the shock, the second-order solution without any shock settles at a point different from the deterministic steady state: net worth is \(-6.820\)% lower, the price of capital \(-0.480\)% and bank leverage \(+6.408\)% higher. Output and investment move by only \(+0.023\)% and \(+0.026\)%. The risk of future shocks, not only the current one, therefore changes the economy’s average level. First order cannot show this by construction.

**Pruning is not optional.** The unpruned second-order response is *worse* than the first-order one for investment and net worth (gaps 1.47 and 3.85 against 0.91 and 2.67). I did not investigate why; pruning changes the result sharply.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“To assess the accuracy of the first-order solution we compare it with a nonlinear perfect-foresight path and with a pruned second-order solution. For a 5% fall in capital quality, the largest gap with the nonlinear path is 2.67 percentage points for bank net worth at first order and 0.32 at second order (pruned). In the Brock–Mirman model, whose solution is known exactly, the corresponding errors for a 20% shock to productivity are 3.290 and 0.264 points. Generalised responses are the difference between the path with the shock and the path without it. We do not report third-order solutions.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: A crash, a syntax error and a quiet success**

**1. Order three crashed Dynare.** Asking `stoch_simul` for order three, on the banking model and then on the much smaller Brock–Mirman model, ended both times in the real message below, right after the line “Computing dynamic model derivatives (order 3)”. I did not look for a work-around, so I report nothing for third order. (I do not know whether the fault lies in Octave or in this Dynare build.)

``` {style="output"}
fatal: caught signal Segmentation fault -- stopping myself...
```

**2. A missing comma** between the options of `stoch_simul`:

```text
ERROR: v_brk_2.mod: line 65, cols 21-23: syntax error, unexpected IRF, expecting COMMA or ')'
ERRMSG: Dynare: preprocessing failed
```

**3. Order four without pruning** did not fail in the solution, but the impulse responses did. The last lines of the log say that the simulations behind them were explosive and no IRFs were produced:

``` {style="output"}
stoch_simul:: The simulations conducted for generating IRFs to e_xi were explosive.
stoch_simul:: Either reduce the shock size, use pruning, or set the approximation order to 1.
```

The check summary printed by my own test harness said “solved without error”: the steady state and the rank condition were fine. A harness that only reads the checks would call this a success.

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and give plausible numbers**

**Silent error 1: not subtracting the stochastic steady state.** Reading the second-order path against the *deterministic* steady state, as one reads a first-order response, gives investment at \(-7.23\)% (gap to the nonlinear path 3.67) and net worth at \(-43.05\)% (gap 6.38); the correct generalised response gives \(-10.20\)% and \(-46.60\)%. The gaps are larger than at first order.

**Silent error 2: no pruning**, as above: the unpruned second-order gaps are larger than the first-order ones for investment and net worth.

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and give plausible numbers**

**Silent error 1: not subtracting the stochastic steady state.** Reading the second-order path against the *deterministic* steady state, as one reads a first-order response, gives investment at \(-7.23\)% (gap to the nonlinear path 3.67) and net worth at \(-43.05\)% (gap 6.38); the correct generalised response gives \(-10.20\)% and \(-46.60\)%. The number is worse than the first-order one, not better, although a trough that is smaller in absolute value can look like an improvement.

**Silent error 2: no pruning**, as above: gaps larger than first order for investment and net worth.

**Silent error 3: a standard deviation of 250% instead of 5%** (a typing slip of the kind that changes the units). Dynare solved the second-order model without error; I did not compute what it implies.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Why is the benchmark a perfect-foresight path?”* Because it is the only fully nonlinear path available without a global solution. It ignores future shocks; the pruned second-order solution does not, apart from the constant, so the two are not strictly comparable.

2.  *“Third order?”* It crashed; I report nothing for it.

3.  *“Is 5% a realistic shock?”* It is large by construction: the chapter asks how first order fails in a case where it should.

4.  *“Would the conclusion hold in other models?”* The Brock–Mirman result is general in direction, but I have only two cases.

5.  *“What about estimation at second order?”* It requires a nonlinear filter and is outside this lecture; Lecture 27 uses first order.

</div>





<div class="remark" markdown="1">

**Story: A line with a bend in it**

Ayesha brings the supervisor a figure with four lines: the exact path, a straight one, a bent one, and a bent one that, unpruned, wanders off. He studies the last for some time, and his face goes grave.

“That one is a warning,” he says. “Everything works until it does not. Which is why you checked.”

“I checked because you told me to.”

“No,” he says, “you checked because the number looked like a fall of half and you did not believe it.” She had not thought of it that way, and feels a rush of pride before she writes it down.

</div>





<div class="remark" markdown="1">

**Level up**

So far we measured accuracy by distance from a benchmark. A policy-maker asks a different question: which *rule* is better? Lecture 23 compares monetary rules by welfare. **Predict:** in Lecture 10 the rules were ranked by the variance of inflation and output. Will the ranking by welfare computed with a second-order solution be the same?

</div>

## Problem set
1. In the Brock–Mirman model, \(k_t=\alpha\beta A_tk_{t-1}^{\alpha}\). Take logs and show that the model is exactly linear in logs, and explain why the first-order error in the table is nonetheless not zero when the solution is expressed in levels.
2. In the table, the first-order error for a 20% shock is 3.290 pp and the second-order (pruned) error is 0.264 pp, a ratio of 12. For a 5% shock the ratio is 48 and for a 50% shock it is 5. Explain why the ratio falls as the shock grows.
3. Explain what "pruning" does and why the unpruned second-order solution can be worse than first order for some variables (see the lecture's table for the bank model, where the unpruned gap for output is 0.32 against 0.06 at first order).
4. Using the bank-model table, find which variable is best approximated by each solution and say what you would report in a paper about a 5% capital-quality shock.
5. Lecture 22 reports that order 3 crashed (a segmentation fault in the Dynare/Octave setup used). What should a paper say about it?

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** \(\ln k_t=\ln(\alpha\beta)+\ln A_t+\alpha\ln k_{t-1}\) is exactly linear in \(\ln A_t\) and \(\ln k_{t-1}\), so a first-order approximation in logs is exact. Levels are \(k=\exp(\ln k)\), which is convex; a first-order approximation in levels (or in the variable as the model is written) cannot be exact. The size of the error depends on what the approximation is taken in, which is why a table of errors must state the variables and units.

**2.** First order has an error that grows roughly with the square of the shock, while second order removes the quadratic term and leaves a cubic error. For a small shock the cubic term is tiny, so the ratio is large (48); for a very large shock higher-order terms matter and the gain shrinks (ratio 5). In the table the errors are 0.193 and 0.004 (5%), 3.290 and 0.264 (20%), and 23.466 and 4.554 (50%).

**3.** An unpruned second-order solution feeds second-order terms back into the state, which creates spurious higher-order terms and, in some cases, instability. Pruning simulates the second-order terms separately from the first-order dynamics. In the bank model the pruned solution's gaps (0.02, 0.20, 0.08, 0.32) are smaller than the unpruned ones (0.32, 1.47, 0.26, 3.85) and, except for investment, smaller than first order's (0.06, 0.91, 0.22, 2.67).

**4.** The pruned second-order troughs (\(-4.42\), \(-10.20\), \(-7.71\), \(-46.60\)) are closest to the nonlinear path (\(-4.43\), \(-10.33\), \(-7.80\), \(-46.92\)). In a paper one would report the second-order pruned results for large shocks and say that first order understates the fall in investment (\(-9.80\) against \(-10.33\)).

**5.** It should report the crash plainly, give the software versions, and say that no third-order result is reported; it should not extrapolate the second-order accuracy to third order.
</details>

## Computational lab

### Lab 22.1 — How wrong is the tangent?

*Software:* MATLAB or Octave with Dynare 6. Files `bm.mod` (Brock–Mirman) and `gk_bank.mod`.

1. Run `bm.mod` at `order=1` and `order=2` (with `pruning`) for shocks of 5%, 20% and 50% to \(\log A\).
2. Compare the peak response of \(k\) with the exact response \(\ln k_t=\ln(\alpha\beta)+\ln A_t+\alpha\ln k_{t-1}\) (compute it directly in MATLAB).
3. In `gk_bank.mod`, compare first order, unpruned second order, pruned second order and a perfect-foresight path for a 5% capital-quality shock.

*Starter*

```matlab
% bm.mod: change the shock size in  shocks; var e; stderr 0.05;  and the order in stoch_simul(order=1,...)
dynare bm noclearall
% exact path:
alpha = 0.33; beta = 0.99; rho = 0.9; a = 0.05*rho.^(0:39);
% TODO: lk(1) = a(1) (k_{-1} at steady state); lk(t) = a(t) + alpha*lk(t-1); peak = max(lk)
% TODO: compare with oo_.irfs.k_e (first order) and a second-order simulation (pruned: use simult_ with order 2)
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Reported in Lecture 22 (Dynare 6.0 on Octave):

| Shock to \(\log A\) | Exact peak response of \(k\) (%) | Error, 1st order (pp) | Error, 2nd order, pruned (pp) | Ratio |
|---|---:|---:|---:|---:|
| 5% | 6.3 | 0.193 | 0.004 | 48 |
| 20% | 27.9 | 3.290 | 0.264 | 12 |
| 50% | 85.0 | 23.466 | 4.554 | 5 |

Bank model, 5% fall in capital quality (troughs in %; gap = maximum difference from the nonlinear path in pp):

| Solution | \(Y\) | \(I\) | \(Q\) | \(N\) | gap \(Y\) | gap \(I\) | gap \(Q\) | gap \(N\) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1st | −4.46 | −9.80 | −7.57 | −47.98 | 0.06 | 0.91 | 0.22 | 2.67 |
| 2nd, unpruned | −4.32 | −9.95 | −7.71 | −46.60 | 0.32 | 1.47 | 0.26 | 3.85 |
| 2nd, pruned | −4.42 | −10.20 | −7.71 | −46.60 | 0.02 | 0.20 | 0.08 | 0.32 |
| Nonlinear path | −4.43 | −10.33 | −7.80 | −46.92 | – | – | – | – |

Order 3 crashed in the lecture's setup and no third-order number is reported.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 22, *Perturbation Beyond First Order*, in *From Decision to Dynamics* (PDF, page 147)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=147) · [Part VI, Solving the Model Well](../../../dsge-book/index.html#part-VI)

**Dynare models:** [`gk_bank.mod`](../code/dynare/gk_bank.mod) · [`bm.mod`](../code/dynare/bm.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch22.py`](../code/scripts/an_ch22.py) · [`run_ch22.m`](../code/scripts/run_ch22.m) · [`run_ch22_octave.m`](../code/scripts/run_ch22_octave.m) · [`run_ch22b.m`](../code/scripts/run_ch22b.m) · [`run_ch22c.m`](../code/scripts/run_ch22c.m) · [`run_ch22d.m`](../code/scripts/run_ch22d.m)

**DSGE Guide:** [Higher-Order Solutions and Welfare](../../../dsge-guide/higher.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=m-risk">Welfare and risk at second order</a> (DSGE Lab)</p><p><strong>Lectures:</strong> <a href="../../calculus/lectures/04-taylor-convexity-optimization.html">Calculus, Lecture 4: Taylor Approximation, Convexity, and Single-Variable Optimization</a> · <a href="../../advanced-macroeconomics/lectures/10-dsge-solution-methods.html">Advanced Macroeconomics, Lecture 10: DSGE Solution Methods: Linearization, Perturbation, and QZ</a></p></div>

<!--/course-links-->

## Further reading
- Schmitt-Grohé, S. and M. Uribe (2004), "Solving Dynamic General Equilibrium Models Using a Second-Order Approximation to the Policy Function," *Journal of Economic Dynamics and Control*.
- Kim, J., S. Kim, E. Schaumburg and C. Sims (2008), "Calculating and Using Second-Order Accurate Solutions of Discrete Time Dynamic Equilibrium Models," *Journal of Economic Dynamics and Control*.
- Andreasen, M., J. Fernández-Villaverde and J. Rubio-Ramírez (2018), "The Pruned State-Space System for Non-Linear DSGE Models," *Review of Economic Studies*.
- Aruoba, B., J. Fernández-Villaverde and J. Rubio-Ramírez (2006), "Comparing Solution Methods for Dynamic Equilibrium Economies," *Journal of Economic Dynamics and Control*.
