# Lecture 35 — A Neural-Network Solver

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Train a small neural network on the Euler-equation residual of a model whose exact policy is known, and measure its error in the training range, outside it and on a simulated path.
- Explain why a small training loss does not show that the network found the solution.
- Detect a wrong solution by simulating the economy and evaluating the residual where the simulation goes.
- Recognise silent mistakes: a narrow training box, early stopping, one quadrature node and a very small network.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** Can a small neural network, trained only on the Euler-equation residual, learn the policy function of a model whose exact answer we know, and how would we find out that it had not?\
**Model:** the Brock–Mirman growth model (log utility, full depreciation, a persistent productivity shock), whose policy function is known exactly: a constant share \(\alpha\beta=0.3456\) of output is saved.\
**Software:** Python with numpy only: a hand-written network, Gauss–Hermite quadrature for the expectation, L-BFGS with finite-difference gradients. Dynare 6.0 for the first-order check. **I tried to install PyTorch; the download was 539 MB and the installation did not finish in the time I allowed, so no PyTorch code was run.**\
**Verified in this lecture:** five checks (below); seven mistakes (three loud, four silent).

</div>





<div class="remark" markdown="1">

**Story: The machine that is never tired**

“Everyone is talking about neural networks,” says Ayesha, and there is a tremble of both hope and fear in it. “If they can solve any model, why did I spend three parts of this course on eigenvalues?”

The supervisor does not answer at once. She is thinking, and Ayesha can feel herself bracing. “Solve one whose answer you already know,” the supervisor says at last. “A tool you cannot catch lying is a tool you should not trust. Find out how it lies.”

Ayesha laughs, startled, and then, quietly, thrilled: it is the first time anyone has given her permission to distrust a method on purpose.

</div>



## The idea

A policy function maps the state (capital \(k\) and productivity \(A\)) into a decision. Perturbation (Part II) approximates it near the steady state. Global methods (Lectures 21–22) approximate it over a range. The deep-learning approach of Maliar, Maliar and Winant (2021) proposes a network \(s=\mathcal N(\log k,\log A;\theta)\) for the savings rate, with output between 0 and 1, and chooses \(\theta\) to make the Euler equation hold at many sampled states: 

\[\mathcal R(k,A)\;=\;\beta\,\mathbb E\!\left[\frac{\alpha A'k'^{\alpha-1}\,c}{c'}\right]-1\;\approx\;0,
\qquad c=(1-s)Ak^{\alpha},\; k'=sAk^{\alpha},\; c'=(1-s')A'k'^{\alpha},\]

 where \(s'=\mathcal N(\log k',\log A')\) and \(\log A'=\rho\log A+\sigma\varepsilon\). I take the expectation with seven Gauss–Hermite nodes. The loss is the average of \(\mathcal R^2\) over 1500 states drawn at random in a box of \(\pm0.4\) in log capital (around the steady state 0.1901) and \(\pm0.14\) in log productivity. The network has eight tanh units and 33 parameters. Parameters are \(\alpha=0.36\), \(\beta=0.96\), \(\rho=0.9\), \(\sigma=0.02\), illustrative and annual in spirit.



<div class="remark" markdown="1">

**Read this first**

**Blind spots, and one that matters.** This model is the easiest possible test: the true policy is a constant, so any network that can output a constant at all states is right. It cannot tell us whether a network can represent a policy that bends. I also use no automatic differentiation (the gradient is by finite differences, which only works because there are 33 parameters), a single seed per experiment unless stated, and I never train on the model’s own simulated states, which the cited paper recommends.

</div>



## How we know the numbers are right

1.  **The residual function itself.** Putting the exact constant policy into the code gives a largest residual of 7e-16 at 10,000 random states. A wrong constant (a savings rate of one half) gives 0.31.

2.  **Closed form against the trained network.** At 10,000 fresh states in the training box (not the states used in training), the largest gap between the network’s savings rate and 0.3456 is 0.00040 (0.12%), and the root mean square gap is 0.00007.

3.  **Dynare.** The Dynare 6.0 steady state of the same model gives capital 0.1901, which differs from the formula by 3e-13. Its first-order impulse response of capital to a one-standard-deviation productivity shock differs from the exact response by 3e-12; this is expected, because in logs the exact solution is linear.

4.  **The network’s impulse response.** Starting at the steady state and giving productivity a one-standard-deviation rise, the network’s response of log capital differs from the exact one by at most 0.00002, which is 0.10% of the peak of 0.0253.

5.  **Held-out residuals.** The largest Euler residual at the fresh states is 1e-3, with a root mean square of 3e-4; training stopped at a loss of 8e-8 after 39 iterations.

## Reading the output

| Check                                  |  Result |
|:---------------------------------------|--------:|
| Largest policy error, training range   | 0.00040 |
| Largest policy error, twice the range  |  0.0027 |
| Largest Euler residual, training range |   1e-03 |
| Largest IRF error (log capital)        | 0.00002 |
| Largest IRF error, Dynare order 1      | 0.00000 |

![Left: the network’s savings rate against log capital, with productivity at its mean (the shaded range was used in training; the axis is deliberately narrow). Middle: the policy error on a logarithmic scale, up to twice the training range. Right: the response of capital to a productivity shock.](../figs/ch35_nn_fig.png)

**When it works, it works well.** The policy is right to about a tenth of a percent in the training range and the impulse response to a tenth of a percent of its peak. Outside the training range, at twice the range in log capital, the largest policy error is 0.0027 and the largest residual 1e-2, about seven times worse (policy) and ten times worse (residual) than inside it.

**Whether it works depends on where it starts.** I trained from 10 different random starting values for the network’s parameters, with identical data.

| Seed | Final loss | Largest policy error | Largest residual in range | Largest \(|\log k|\) on a simulated path | Largest residual on that path |
|-----:|-----------:|---------------------:|--------------------------:|-----------------------------------------:|------------------------------:|
|    1 |      8e-08 |               0.0004 |                     1e-03 |                                     0.15 |                         1e-04 |
|    2 |      2e-06 |               0.4802 |                     8e-03 |                                     1.77 |                         7e-01 |
|    3 |      6e-06 |               0.4611 |                     2e-02 |                                     1.77 |                         7e-01 |
|    4 |      8e-08 |               0.0003 |                     1e-03 |                                     0.15 |                         4e-04 |
|    5 |      7e-07 |               0.0008 |                     4e-03 |                                     0.15 |                         6e-04 |
|    6 |      3e-06 |               0.4426 |                     2e-02 |                                     1.77 |                         7e-01 |
|    7 |      3e-07 |               0.4470 |                     5e-03 |                                     1.76 |                         7e-01 |
|    8 |      6e-08 |               0.0003 |                     1e-03 |                                     0.15 |                         4e-04 |
|    9 |      5e-06 |               0.4634 |                     2e-02 |                                     1.76 |                         7e-01 |
|   10 |      3e-06 |               0.5862 |                     1e-02 |                                     1.79 |                         7e-01 |

In 6 of the 10 runs the network settles on a different policy: a savings rate of 0.6 to 0.8 that rises with capital. It is not a solution. Yet its residual *inside the training box* is small (fourth column; for the wrong runs it is between 5e-3 and 2e-2), and its final loss (3e-7 to 6e-6) overlaps the losses of the correct runs (up to 7e-7); the loss alone cannot tell the two apart. What does is simulation. Letting the economy run for 300 periods with shocks, the wrong policies push log capital to about 1.77 (the training box ends at 0.4), and the Euler residual along that path is of order 7e-01. The correct runs stay within 0.15 and have residuals of order \(10^{-4}\). I do not know why the starting values matter so much here, and I did not try to find out; a second solution of the Euler equation that is not a solution of the full problem (one that violates the condition that capital must not explode) is the likely explanation, I think, but I did not prove it.

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We trained a one-hidden-layer network with eight units on the Euler-equation residual of the Brock–Mirman model. In 10 runs with different starting values, 6 converged to a policy that satisfies the Euler equation approximately in the training box but is not the solution: simulated capital leaves the box and the residual there is of order 7e-01. In the remaining runs the savings rate is within 0.00040 of the exact 0.3456 on held-out states and the impulse response is within 0.10% of the exact one. Training loss did not separate the two groups; residuals along simulated paths did.”*

</div>



## Why did it break?

### Loud errors {#loud-errors .unnumbered}

A parameter vector of the wrong length:

```text
IndexError: index 32 is out of bounds for axis 0 with size 32
```

States and productivities of different lengths:

```text
ValueError: operands could not be broadcast together with shapes (1500,) (10,)
```

A misspelt parameter in the Dynare file:

```text
ERROR: v_brk_1.mod: line 6, cols 22-25: Unknown symbol: alfa
ERRMSG: Dynare: preprocessing failed
```

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Four mistakes that return an answer**

Changes are relative to the baseline’s largest policy error of 0.00040 in the training box.

**1. Training on a narrow box.** Training on \(\pm0.08\) in log capital and \(\pm0.03\) in productivity gives an error of 0.00019 inside that narrow box and 0.0052 in the original box, 13 times the baseline. The largest Euler residual there is 0.021. The training loss looks excellent.

**2. Stopping early.** After 5 iterations the loss is 2e-5, which looks small; the policy error is 0.0032 and the residual 0.0106.

**3. One quadrature node (certainty equivalence).** Replacing the expectation by its value at zero shock gives a loss of 3e-7 and a policy error of 0.00071 (0.21%). Evaluated with the correct seven-node expectation, the largest residual is 0.0033, against 0.00331 that the code reports about itself. In this model the mistake is small; I did not test a model in which uncertainty matters more.

**4. A very small network.** Two hidden units give a loss of 1e-8 and a policy error of 0.00013, *smaller* than eight units. That is a warning about this test, not a virtue of the small network: the true policy is a constant.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Why do the wrong runs exist?”* See the text: I have a conjecture, not a proof.

2.  *“Would a harder model work?”* I do not know. Everything here is for a model with a constant policy function, a seven-node expectation and one state variable that matters.

3.  *“Is this faster than perturbation?”* Not here: training takes seconds, and the Dynare solution is instant and exact up to the second derivative.

4.  *“Why not PyTorch?”* The installation did not finish; the gradients here are finite differences, which would not scale.

</div>





<div class="remark" markdown="1">

**Story: Six out of ten**

Ayesha stares at the table. For a moment she cannot speak, because she had been rooting for the network, and it let her down six times. Then the disappointment tips into something sharper and happier. “It does not know it is wrong,” she says. “The loss said everything was fine.”

“And what caught it?” the supervisor asks.

“Letting the economy run, and looking where it went.” She is grinning now, a little fiercely. “I would never have thought to check if you had not told me to trust nothing.”

The supervisor leans back, and for the first time that day she looks proud.

</div>





<div class="remark" markdown="1">

**Level up**

**Answer to the Lecture 34 prediction.** Policy errors were about a third of the largest residual (the ratio is 0.3 in the baseline), and the impulse response was accurate to a tenth of a percent when the policy was accurate to about the same: in the correct runs a small residual meant a small error everywhere in the box. In the wrong runs a small residual in the box coexisted with a large error on the simulated path. **Predict:** Lecture 36 writes up everything in this course for the ministry. Which of the course’s results would you state with a number, and which with a warning?

</div>

## Problem set
1. In the Brock–Mirman model the exact savings rate is \(\alpha\beta\). With \(\alpha=0.36\) and \(\beta=0.96\), compute it and the steady-state capital \(k_{ss}=(\alpha\beta)^{1/(1-\alpha)}\) (with \(A=1\)).
2. Putting the exact policy into the residual function gives a largest residual of 7e-16; a savings rate of one half gives 0.31. What is this check for?
3. In the ten-seed table, six runs have small final losses (3e-7 to 6e-6) and small residuals in the training box (5e-3 to 2e-2) but policy errors near 0.45. What catches them, and why does the loss not?
4. Training on a narrow box gives an error of 0.00019 inside it and 0.0052 in the original box. What should be reported with a trained network?
5. Run Lab 35.1 and count how many of the ten seeds find the solution.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** \(\alpha\beta=0.36\times0.96=0.3456\). Steady-state capital is \(0.3456^{1/0.64}=\exp(\ln0.3456/0.64)=\exp(-1.0624/0.64)=\exp(-1.660)=0.190\), the 0.1901 of the lecture.

**2.** It tests the residual function itself, independently of any network: the exact policy must give zero (to rounding) and a wrong one must not. A bug in the residual would make training converge to a wrong policy without any error message.

**3.** Simulating the economy with the network's policy and evaluating the residual along the simulated path: in the wrong runs log capital wanders to about 1.77, far outside the training box (\(\pm0.4\)), and the residual there is about 0.7. The loss averages the residual over the training states only, and the wrong policies satisfy the Euler equation approximately there; the loss ranges overlap between correct and wrong runs.

**4.** The accuracy where the economy actually goes: the error and the residual on a long simulated path, and on a box larger than the training box, together with the number of seeds that converged. The training loss alone is not evidence.

**5.** Lab 35.1 shows seeds 1, 4, 5 and 8 with policy errors of about 0.0003 to 0.0008 (correct) and seeds 2, 3, 6, 7, 9 and 10 with errors of 0.44 to 0.59 (wrong): four of ten find the solution, as in the lecture. The final digits of the policy-error column differ from the lecture's by up to about 0.002 because the lab evaluates on its own fresh draw of test states.
</details>

## Computational lab

### Lab 35.1 — Ten starting points, one model

*Data:* none (the model is solved by simulation). *Software:* Python with numpy and scipy only; about 35 seconds. Files `ml.py`, `lab35_nn.py`. (PyTorch was not used: its installation did not finish in the book's environment.)

1. Read `ml.py`: the network, the residual with seven Gauss–Hermite nodes, and the training routine.
2. Run the lab and read the table.
3. Train with a narrow box (\(\pm0.08\) in log capital) and compare the error inside and outside it.

*Starter*

```python
import numpy as np, ml
S0 = ml.exact_s()
r = np.random.default_rng(0); lk, la = r.uniform(-.4, .4, 1500), r.uniform(-.14, .14, 1500)
# TODO: for seeds 1..10, th, f, nit = ml.train(8, seed, lk, la); policy error vs S0; simulate and evaluate the residual on the path
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
exact savings rate 0.3456, steady-state capital 0.1901
seed  final loss  max policy error  max residual in box  max |log k| on a simulated path  max residual on that path
   1      8e-08            0.0004                1e-03                            0.15                       1e-04
   2      2e-06            0.4813                8e-03                            1.77                       7e-01
   3      6e-06            0.4623                2e-02                            1.77                       7e-01
   4      8e-08            0.0003                1e-03                            0.15                       4e-04
   5      7e-07            0.0008                4e-03                            0.15                       6e-04
   6      3e-06            0.4441                2e-02                            1.77                       7e-01
   7      3e-07            0.4483                5e-03                            1.76                       7e-01
   8      6e-08            0.0003                1e-03                            0.15                       4e-04
   9      5e-06            0.4646                2e-02                            1.76                       7e-01
  10      3e-06            0.5864                1e-02                            1.79                       7e-01
```

Four seeds are right and six are not; the wrong ones are visible only on the simulated path. This model has a constant policy, the easiest possible test; the lab says nothing about whether the method works for policies that bend.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 35, *A Neural-Network Solver*, in *From Decision to Dynamics* (PDF, page 212)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=212) · [Part VIII, Beyond the Basic Model](../../../dsge-book/index.html#part-VIII)

**Lab files:** [`lab35_nn.py`](../code/labs/lab35_nn.py) · [`ml.py`](../code/labs/ml.py)

**Run scripts:** [`an_ch35.py`](../code/scripts/an_ch35.py) · [`run_ch35.m`](../code/scripts/run_ch35.m)

**Try it in OES:** [Neural network regression (multilayer perceptron, early stopping, ensemble)](../../../oes/index.html#nnet)

</div>

## Further reading
- Maliar, L., S. Maliar and P. Winant (2021), "Deep Learning for Solving Dynamic Economic Models," *Journal of Monetary Economics*.
- Azinovic, M., L. Gaegauf and S. Scheidegger (2022), "Deep Equilibrium Nets," *International Economic Review*.
- Fernández-Villaverde, J., G. Gordon, P. Guerrón-Ferrer and J. Rubio-Ramírez (2015), "Nonlinear Adventures at the Zero Lower Bound," *Journal of Economic Dynamics and Control*.
- Judd, K. (1998), *Numerical Methods in Economics*, MIT Press.
