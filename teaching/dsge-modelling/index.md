# DSGE Modelling

<p class="lead">This course teaches how to build, solve, estimate and write up a dynamic stochastic general equilibrium model. Thirty-six lectures follow one story: a young economist, Ayesha, is asked a policy question by a ministry and has to find out what a model can and cannot say. Every lecture states what was checked, how, what failed and what the model leaves out. The practice is built in: each lecture has a problem set with solutions and a computational lab, in Dynare, MATLAB/Octave or Python. All data are simulated, so every result is about a model, not about an economy.</p>

## What you will learn

1. Write a model from a decision problem, find its steady state, log-linearise it and decide whether its solution is unique.
2. Solve and simulate models in Dynare and in your own code, and check one against the other.
3. Compare monetary policy rules by determinacy, loss and welfare, and explain forward guidance and its limits.
4. Extend the model to the open economy, financial and housing frictions, fiscal policy, search and matching, two kinds of households and energy policy.
5. Solve models beyond first order, with an occasionally binding constraint and with global and neural-network methods, and measure the error of each.
6. Check identification, compute a likelihood with the Kalman filter, estimate by Bayesian methods, compare models and recover shocks, and say what happens when the model is wrong.
7. Report a result with its units, checks, failures and limits, and package it for replication.

## How the course is organized

Each lecture has full written notes: learning objectives, the story, the model, how the numbers were checked, what breaks silently, a problem set with solutions, a computational lab with output, and further reading. Problem sets that combine the lectures of each part are under Assignments, and examination specifications under Exams. Every number in the notes comes from a run; where a lab could not reproduce the book's run, the lab says so.

<!-- units -->

## Data and code

Dynare labs need Dynare 6 on MATLAB or Octave. The other labs need Python 3 with numpy and scipy (and Octave for the `.m` labs). Save these files in one working folder.

**Simulated data (generated from the models; no real series)**

- [est_data.csv](code/data/est_data.csv) — 200 quarters of inflation, output gap and policy rate simulated from the baseline model of Part VII.
- [est_true_shocks.csv](code/data/est_true_shocks.csv) and [est_true_states.csv](code/data/est_true_states.csv) — the true shocks and states behind that sample, for checking recovery.
- [hab_data.csv](code/data/hab_data.csv) — 200 quarters simulated from the model with habit and indexation.

**Helper functions and labs**

- [solve_lre.m](code/labs/solve_lre.m) and [lre_add.m](code/labs/lre_add.m) — solve a linear rational-expectations model by QZ and report determinacy.
- [own_solver.py](code/labs/own_solver.py) and [est.py](code/labs/est.py) — the same solver in Python, with the Kalman likelihood used in Part VII.
- [est2.py](code/labs/est2.py), [ms.py](code/labs/ms.py), [hank.py](code/labs/hank.py) and [ml.py](code/labs/ml.py) — the extended model, the regime filter, the heterogeneous-household block and the neural-network solver.
- [hp_trend.m](code/labs/hp_trend.m) — Hodrick–Prescott trend.
- The labs themselves: [lab26_ident.py](code/labs/lab26_ident.py), [lab27_kalman.py](code/labs/lab27_kalman.py), [lab28_mcmc.py](code/labs/lab28_mcmc.py), [lab29_habit.py](code/labs/lab29_habit.py), [lab30_bf.py](code/labs/lab30_bf.py), [lab31_shocks.py](code/labs/lab31_shocks.py), [lab32_misspec.py](code/labs/lab32_misspec.py), [lab33_hank.py](code/labs/lab33_hank.py), [lab34_regimes.py](code/labs/lab34_regimes.py), [lab35_nn.py](code/labs/lab35_nn.py) and [lab36_final.py](code/labs/lab36_final.py).

**Dynare model files** are in the `code/dynare` folder of the course, one per model (for example `ramsey.mod`, `rbc.mod`, `nk3.mod`, `cx_float.mod`, `est_nk.mod`); the lectures name the file each lab uses.

## Assessment

Problem sets 20%; computational labs 20%; midterm 20%; estimation project 20%; final examination 20%.

## Core references

- Galí, *Monetary Policy, Inflation, and the Business Cycle*, 2nd ed.
- Herbst and Schorfheide, *Bayesian Estimation of DSGE Models*.
- Fernández-Villaverde, Rubio-Ramírez and Schorfheide, "Solution and Estimation Methods for DSGE Models," *Handbook of Macroeconomics*, vol. 2.
- Auclert, Bardóczy, Rognlie and Straub, "Using the Sequence-Space Jacobian to Solve and Estimate Heterogeneous-Agent Models," *Econometrica* (2021).
- Judd, *Numerical Methods in Economics*.
