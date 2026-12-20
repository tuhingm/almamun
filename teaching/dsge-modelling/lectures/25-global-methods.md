# Lecture 25 — Global Methods

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Solve the Brock–Mirman model without a tangent: by Chebyshev polynomials with time iteration and by a grid with linear interpolation.
- Measure accuracy two ways, with the maximum policy error against the exact policy and with the Euler-equation error, and say why the second is the one available in real applications.
- Compare computation time and error across methods and settings, and against first- and second-order perturbation.
- Explain why the exact solution is known here, and why a global code must be validated against a case whose answer is known.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How much accuracy does a global solution buy over first- and second-order perturbation, and how do we know the global code is right?\
**Model:** the Brock–Mirman growth model of Lecture 22 (log utility, full depreciation, AR(1) productivity with \(\rho=0.9\), shock sd 1%), whose exact policy is \(k'=\alpha\beta Ak^\alpha\).\
**Data:** none. **Software:** Python (numpy only), file `gm.py`; no Dynare.\
**Verified in this lecture:** both methods against the exact policy and against each other; Euler-equation errors; deliberate breaks.

</div>





<div class="remark" markdown="1">

**Story: The map and the compass**

“The tangent is a compass,” says the supervisor. “It tells you the direction at one place. A global solution is a map.”

Ayesha has a map to check: she knows the island’s true coastline, because she drew it herself. “Then I can see exactly where my map is wrong,” she says, delighted at the idea.

“That is why you start on an island you have already surveyed,” he says, amused. “Most people start on the unknown one.”

</div>



## The problem written out

The household chooses \(k'\) to satisfy the Euler equation 

\[\frac1{Ak^\alpha-k'}=\beta\,\mathbb{E}\!\left[\frac{\alpha A'k'^{\alpha-1}}{A'k'^{\alpha}-k''(k',A')}\right],\qquad \log A'=\rho\log A+\sigma\varepsilon' .\]

 Read it as: *“give up a unit of consumption today if the extra capital will earn, in expected discounted marginal utility, as much.”* The unknown is a *function* \(k'(k,A)\), not a number. **Time iteration** guesses a policy for tomorrow, solves today’s Euler equation for today’s choice at each point of a set of states, and repeats until the policy stops changing. The expectation is computed with a 7-node Gauss–Hermite rule.

I use two ways to represent the policy. **Chebyshev:** a tensor polynomial in \((k,\log A)\) in *levels* of \(k\) fitted at Chebyshev nodes. **Grid:** values on an evenly spaced grid with bilinear interpolation. The state box is \(k\in[0.3,3.2]k_{ss}\) and \(\log A\in[-0.7,0.7]\). I deliberately approximate \(k'\) in levels: in logs the exact policy is linear, which the polynomial represents perfectly (see the table), and nothing would be learned.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** The exact solution of this model is the same for every shock variance, so a global code that mishandles risk will not be caught here (silent error 4). The model has one endogenous state; the cost of these methods grows quickly with the number of states, and nothing here tests that.

</div>



## The code, in outline

The file `scripts/gm.py` has four parts: a function that builds the Euler residual, a vectorised bisection that solves it at every state at once, the two representations, and error measures. The bisection bracket is \([k_{\min},\ \min\{k_{\max},\,y-10^{-9}\}]\): consumption must stay positive.

### How we know it is right {#how-we-know-it-is-right .unnumbered}

| Method                 | Setting                          | Unknowns | Seconds | Iterations | Max policy error (%) | Euler error (\(\log_{10}\)) | IRF 5% | IRF 20% | IRF 50% |
|:-----------------------|:---------------------------------|---------:|--------:|-----------:|---------------------:|----------------------------:|-------:|--------:|--------:|
| Chebyshev, levels      | degree 4                         |       25 |    0.09 |         25 |               0.7763 |                    \(-2.1\) |  0.371 |   0.545 |   0.543 |
| Chebyshev, levels      | degree 6                         |       49 |    0.15 |         25 |               0.1341 |                    \(-2.9\) |  0.067 |   0.066 |   0.093 |
| Chebyshev, levels      | degree 8                         |       81 |    0.25 |         25 |               0.0247 |                    \(-3.6\) |  0.021 |   0.021 |   0.021 |
| Chebyshev, levels      | degree 12                        |      169 |    0.65 |         25 |               0.0013 |                    \(-4.9\) |  0.001 |   0.001 |   0.001 |
| Grid, bilinear         | 20\(\times\)15  |      300 |    0.22 |         20 |               0.2636 |                    \(-2.4\) |  0.169 |   0.180 |   0.340 |
| Grid, bilinear         | 50\(\times\)31  |     1550 |    0.79 |         20 |               0.0434 |                    \(-3.3\) |  0.036 |   0.047 |   0.075 |
| Grid, bilinear         | 100\(\times\)61 |     6100 |    3.33 |         20 |               0.0087 |                    \(-4.0\) |  0.011 |   0.011 |   0.021 |
| Chebyshev, logs        | degree 4                         |       25 |    0.08 |         24 |               0.0000 |                   \(-12.8\) |  0.000 |   0.000 |   0.000 |
| 1st-order perturbation | Lecture 22                       |        – |       – |          – |                    – |                           – |  0.193 |   3.290 |  23.466 |
| 2nd order, pruned      | Lecture 22                       |        – |       – |          – |                    – |                           – |  0.004 |   0.264 |   4.554 |

*Errors: policy error is the largest \(|k'/k'_{\text{exact}}-1|\) on \(k\in[0.5,2.2]k_{ss}\), \(\log A\in[-0.5,0.5]\). Euler error is \(\log_{10}\) of the largest \(|1-1/(c\cdot\text{rhs})|\) on that box. “IRF” is the largest error in the \(k\) path over 40 quarters after a one-time shock of the stated size, in percentage points of \(k_{ss}\); the perturbation rows are those of Lecture 22.*

1.  **The exact policy.** Chebyshev of degree 8 has a policy error of 0.0247% and a worst Euler error of \(10^{-3.6}\); degree 12, 0.0013% and \(10^{-4.9}\); the grid of \(100\times61\) points, 0.0087%.

2.  **The two methods against each other,** without using the exact solution: Chebyshev of degree 10 and the \(100\times61\) grid differ by at most 0.0126% on the test box.

3.  **Euler errors** computed with a 9-node rule, different from the 7 used to solve.

![Left: error in the path of capital after a one-time shock, by shock size. Right: the policy \(k'(k)\) at \(A=1\), exact and approximate. Python.](../figs/ch25_gm_err.png)

## Reading the output



<div class="remark" markdown="1">

**Read this first**

**Global is not better at every size.** A Chebyshev polynomial of degree 4 has errors of 0.371, 0.545 and 0.543 points after shocks of 5%, 20% and 50%; second-order pruned perturbation has 0.004, 0.264 and 4.554. At 5% the cheap perturbation wins; at 50% the global method wins by a factor of about 4.554\(/\)0.543. With degree 8 the errors are 0.021, 0.021 and 0.021 points, below second-order perturbation at every size; with degree 12, 0.001. First-order perturbation errs by 0.193, 3.290 and 23.466.

**Cost.** Degree 8 (81 coefficients) took 0.25 seconds in 25 iterations on this machine; the \(100\times61\) grid took 3.3. A second-order perturbation of the same model in Dynare takes of the order of a second including the preprocessor; I did not time it separately.

**A zero that is an accident.** Approximating in logs, a polynomial of degree 4 gives a policy error of 2e-13. This says nothing about the method: the exact policy is in the space the polynomial spans. Compare approximation errors in the parametrisation you would use for a model whose answer you do not know.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We solve the model by time iteration with a tensor-Chebyshev policy in levels (degree 8) over \(k\in[0.3,3.2]k_{ss}\), \(\log A\in[-0.7,0.7]\) and 7-node Gauss–Hermite quadrature. In the Brock–Mirman case, where the exact solution is known, the policy error is 0.0247% and the worst Euler error \(10^{-3.6}\); the path error after a 50% shock is 0.021 points against 4.554 for second-order pruned perturbation. A second, grid-based method differs from the first by at most 0.0126%. We report no results for models with more than one endogenous state.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. Mismatched inputs to the polynomial evaluator:**

```text
ValueError: x, y are incompatible
```

**2. A vector of the wrong length handed to the fitting step:**

```text
ValueError: cannot reshape array of size 50 into shape (7,7)
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors: Python finishes, with no warning**

**Silent error 1: a bracket that allows negative consumption.** Removing the cap at \(y-10^{-9}\) produced no warning and no exception (0 warnings), the iteration ran to the end, and the policy error was 638.8% with a worst Euler error of \(10^{+3.2}\). Only the error measures reveal it.

**Silent error 2: a state box that is too small.** With \(k\in[0.7,1.3]k_{ss}\) the iteration converged to 4e-13, with no message. Inside the box the policy error is 29.94% (Euler error \(10^{-0.5}\)), and the path error after shocks of 5%, 20% and 50% is 1.1, 2.6 and 55 points. By contrast, a narrow box in \(\log A\) (\([-0.1,0.1]\)) did *no* harm here: the errors after shocks of 20% and 50% are 0.022 and 0.022. I expected harm and did not find it; in this smooth model a polynomial extrapolates well in that direction. A model with kinks would not be so forgiving.

**Silent error 3: a loose tolerance.** With a stopping tolerance of \(10^{-2}\) the iteration ended after 4 iterations with a policy error of 0.10% against 0.0247% at full convergence.

**Silent error 4: the wrong constant, checked with the same wrong constant.** Solving with \(\beta=0.95\) gives a policy error of 4.1% against the exact \(\beta=0.99\) policy. The Euler check with the wrong \(\beta\) reports \(10^{-3.6}\) and passes; with the right one, \(10^{-1.4}\). A residual computed with the code’s own constants cannot catch a wrong constant.

**Silent error 5: a single quadrature node** (certainty equivalence). The policy error is 0.0248%, as good as with 7 nodes. This is not evidence that the quadrature is unimportant: in this model the exact policy does not depend on the variance, so the test cannot detect the error.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Does this scale?”* Not tested. The number of coefficients of a tensor polynomial grows as \((d+1)^n\) in \(n\) states.

2.  *“Why levels, not logs?”* See the zero that is an accident.

3.  *“How would you check it in a model without an exact solution?”* Euler errors with independently coded constants, and a second method, as above; neither proves correctness.

4.  *“Is time iteration stable?”* It converged in every run reported; I do not claim it always does.

</div>





<div class="remark" markdown="1">

**Story: The island she had drawn**

Ayesha lays the two maps on the table: her polynomial, and the coastline she drew years ago. They lie on top of each other to the width of a pencil line.

Ayesha grins, proud. “Now,” says the supervisor, smiling too, “go and draw one where you have not walked.”

“And how will I know it is right?” she asks, suddenly anxious.

“You will not,” he says, “so you will do what you did here: two maps, made differently, laid on each other.”

</div>





<div class="remark" markdown="1">

**Level up**

Part VI ends here. In Part VII the model stops being the object and becomes the generator of data. **Predict:** if you simulate data from a known model and estimate it, will the posterior mode sit on the true parameter?

</div>

## Problem set
1. The exact policy is \(k'=\alpha\beta Ak^{\alpha}\) for any shock distribution. Verify it by substitution in the Euler equation \(1/c=\beta\mathbb{E}[\alpha A'k'^{\alpha-1}/c']\) with \(c=Ak^{\alpha}-k'\).
2. In the table, the Chebyshev solution in logs with degree 4 has a policy error of 0.0000 and Euler error \(10^{-12.8}\). Explain why.
3. The maximum policy error falls from 0.7763% (degree 4, levels) to 0.0013% (degree 12). Estimate the order of convergence per degree and compare with the grid method.
4. In real applications the exact policy is unknown. Explain how the Euler-equation error measures accuracy without it, and what it can fail to detect.
5. Run Lab 25.1 and compare with first-order perturbation (IRF error 0.193 pp for a 5% shock) and second-order (0.004 pp).

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** With \(k'=\alpha\beta Ak^{\alpha}\), \(c=(1-\alpha\beta)Ak^{\alpha}\) and \(c'=(1-\alpha\beta)A'k'^{\alpha}\). Then \(\alpha A'k'^{\alpha-1}/c'=\alpha A'k'^{\alpha-1}/[(1-\alpha\beta)A'k'^{\alpha}]=\alpha/[(1-\alpha\beta)k']\), which does not depend on the shock \(A'\). So the right-hand side is \(\beta\alpha/[(1-\alpha\beta)k']=1/[(1-\alpha\beta)Ak^{\alpha}]=1/c\) after substituting \(k'\), and the Euler equation holds.

**2.** In logs, \(\ln k'=\ln\alpha\beta+\ln A+\alpha\ln k\) is a polynomial of degree 1, so a degree-4 Chebyshev polynomial in logs represents it exactly; the error is the numerical tolerance (\(10^{-13}\)).

**3.** Going from degree 4 to 12 reduces the error from 0.7763 to 0.0013, a factor of about 600 in 8 degrees, roughly a factor of 2.2 per degree (geometric convergence). The grid method needs 6,100 unknowns for an error of 0.0087, while Chebyshev with 169 unknowns gives 0.0013: for a smooth problem, global polynomials are far more efficient than a grid.

**4.** The Euler error is the relative residual of the Euler equation evaluated at the computed policy on a fine set of points; if it is \(10^{-4}\), the policy implies decisions that are wrong by about 0.01% of consumption. It cannot detect errors that are consistent with the Euler equation (for example, a wrong constraint or a wrong boundary of the state space), which is why validation against a known answer is also needed.

**5.** The lab reports the same table as the lecture. Chebyshev degree 6 has an IRF error of 0.067 pp for a 5% shock, smaller than first order's 0.193 and larger than second order's 0.004; degree 8 gives 0.021 and degree 12 gives 0.001.
</details>

## Computational lab

### Lab 25.1 — Global solutions of the Brock–Mirman model

*Data:* simulated. *Software:* Python with numpy only. File `gm.py`.

1. Read `gm.py`: the Chebyshev and grid solvers, the exact policy, and the accuracy measures.
2. Run it and extract, for each setting, the number of unknowns, the time, the maximum policy error and the Euler error.
3. Add a degree-10 setting and check it lies between degrees 8 and 12.

*Starter*

```python
import numpy as np, time
from gm import *          # exact(k, lA), Cheb class, euler_resid_factory, gh(n)
# TODO: for deg in (4, 6, 8, 12): solve by time iteration and print policy error and Euler error
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `gm.py`* is in `code/scripts/`. Output of `python3 gm.py` (policy error as a fraction, Euler error as \(\log_{10}\), then three impulse-response errors in pp for shocks of 5%, 20% and a third size):

```text
cheb levels deg 4 it 25 time 0.08 conv 3.372537630248872e-13 (np.float64(0.007763257489495801), np.float64(-2.0927644875200775)) [np.float64(0.3712), np.float64(0.5453), np.float64(0.5432)]
cheb levels deg 6 it 25 time 0.13 conv 3.337161361400107e-13 (np.float64(0.001340942114257726), np.float64(-2.873476179655255)) [np.float64(0.0669), np.float64(0.0661), np.float64(0.093)]
cheb levels deg 8 it 25 time 0.25 conv 3.3843297198651267e-13 (np.float64(0.0002474488285280074), np.float64(-3.6031301527869446)) [np.float64(0.0215), np.float64(0.0215), np.float64(0.0215)]
cheb levels deg 10 it 25 time 0.46 conv 3.3843297198651267e-13 (np.float64(6.450091710186179e-05), np.float64(-4.184143764441544)) [np.float64(0.0033), np.float64(0.0043), np.float64(0.0043)]
cheb levels deg 12 it 25 time 0.63 conv 3.3961218094813815e-13 (np.float64(1.2994146382228067e-05), np.float64(-4.893047728640663)) [np.float64(0.0007), np.float64(0.0009), np.float64(0.0009)]
cheb logs deg 4 24 (np.float64(1.7363888105137448e-13), np.float64(-12.759241217094052))
grid 20 15 it 20 time 0.2 conv 9.57081369524088e-11 (np.float64(0.002635539665289066), np.float64(-2.4166622838594543)) [np.float64(0.1688), np.float64(0.1796), np.float64(0.3404)]
grid 50 31 it 20 time 0.6 conv 9.261507184606518e-11 (np.float64(0.00043432216827365977), np.float64(-3.25384674450811)) [np.float64(0.0356), np.float64(0.0473), np.float64(0.0748)]
grid 100 61 it 20 time 3.4 conv 9.205140996240819e-11 (np.float64(8.710207901474476e-05), np.float64(-3.978757873526165)) [np.float64(0.0111), np.float64(0.0112), np.float64(0.021)]
```

The Chebyshev solution in logs is exact to machine precision (the exact policy is linear in logs); in levels, the maximum policy error falls from 0.78% at degree 4 to 0.0013% at degree 12, with 25 iterations and under one second. A bilinear grid needs 6,100 unknowns and 3.3 seconds to reach 0.0087%. The numbers agree with the lecture's table (the lecture states the policy error in per cent). Time-iteration seconds are from the machine used for this run and will differ on yours.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 25, *Global Methods*, in *From Decision to Dynamics* (PDF, page 165)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=165) · [Part VI, Solving the Model Well](../../../dsge-book/index.html#part-VI)

**Run scripts:** [`an_ch25.py`](../code/scripts/an_ch25.py)

</div>

<!--course-links-->

<div class="remark"><p><strong>Related lectures in other courses</strong></p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/10-dsge-solution-methods.html">Advanced Macroeconomics, Lecture 10: DSGE Solution Methods: Linearization, Perturbation, and QZ</a></p></div>

<!--/course-links-->

## Further reading
- Judd, K. (1998), *Numerical Methods in Economics*, MIT Press, ch. 11–12.
- Coeurdacier, N., H. Rey and P. Winant (2020), "Financial Integration and Growth in a Risky World," *Journal of Monetary Economics* (time iteration).
- Maliar, L. and S. Maliar (2014), "Numerical Methods for Large-Scale Dynamic Economic Models," *Handbook of Computational Economics*.
- Aruoba, B., J. Fernández-Villaverde and J. Rubio-Ramírez (2006), "Comparing Solution Methods for Dynamic Equilibrium Economies," *Journal of Economic Dynamics and Control*.
- Judd, K., L. Maliar and S. Maliar (2011), "Numerically Stable and Accurate Stochastic Simulation Approaches for Solving Dynamic Economic Models," *Quantitative Economics*.
