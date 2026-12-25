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

**The book, the guide and online tools**

- The whole course is also a book: [*From Decision to Dynamics*](../../dsge-book/index.html) ([PDF](../../dsge-book/From_Decision_to_Dynamics.pdf)), with one chapter for each lecture.
- The [DSGE Research Guide](../../dsge-guide/index.html) walks through the main models step by step, from raw data to a finished empirical paper.
- The [DSGE Lab](../../oes/dsge/index.html) in Open Econometric Systems runs a Dynare model in your browser.
- The [DSGE Model Maker](../../oes/model-maker.html) writes a new model from features or from the problems of the agents, with its first-order conditions.

## Dynare models {#dynare-models}

The Dynare files for every lecture are in the `code/dynare` folder. The table lists each model and the lectures that use it.

| Model file | Used in |
|---|---|
| [`bm.mod`](code/dynare/bm.mod) | [Lecture 22](lectures/22-perturbation-beyond-first-order.html) |
| [`bm35.mod`](code/dynare/bm35.mod) | supporting file |
| [`climate.mod`](code/dynare/climate.mod) | [Lecture 21](lectures/21-energy-and-climate.html) |
| [`cp_commit.mod`](code/dynare/cp_commit.mod) | [Lecture 10](lectures/10-optimal-monetary-policy.html) |
| [`cp_disc.mod`](code/dynare/cp_disc.mod) | [Lecture 10](lectures/10-optimal-monetary-policy.html) |
| [`cp_strict.mod`](code/dynare/cp_strict.mod) | [Lecture 10](lectures/10-optimal-monetary-policy.html) |
| [`cp_taylor.mod`](code/dynare/cp_taylor.mod) | [Lecture 10](lectures/10-optimal-monetary-policy.html), [Lecture 11](lectures/11-the-policy-frontier-and-forward-guidance.html) |
| [`cx_float.mod`](code/dynare/cx_float.mod) | [Lecture 14](lectures/14-commodity-exporters.html) |
| [`cx_managed.mod`](code/dynare/cx_managed.mod) | [Lecture 14](lectures/14-commodity-exporters.html) |
| [`cx_peg.mod`](code/dynare/cx_peg.mod) | [Lecture 14](lectures/14-commodity-exporters.html) |
| [`dmp.mod`](code/dynare/dmp.mod) | [Lecture 19](lectures/19-search-and-matching.html) |
| [`dmp_ur.mod`](code/dynare/dmp_ur.mod) | [Lecture 19](lectures/19-search-and-matching.html) |
| [`est30_0A.mod`](code/dynare/est30_0A.mod) | supporting file |
| [`est30_0B.mod`](code/dynare/est30_0B.mod) | supporting file |
| [`est30_1A.mod`](code/dynare/est30_1A.mod) | supporting file |
| [`est30_1B.mod`](code/dynare/est30_1B.mod) | supporting file |
| [`est_bayes0.mod`](code/dynare/est_bayes0.mod) | supporting file |
| [`est_bayes4.mod`](code/dynare/est_bayes4.mod) | supporting file |
| [`est_eval.mod`](code/dynare/est_eval.mod) | supporting file |
| [`est_hab.mod`](code/dynare/est_hab.mod) | supporting file |
| [`est_hab_irf.mod`](code/dynare/est_hab_irf.mod) | supporting file |
| [`est_nk.mod`](code/dynare/est_nk.mod) | supporting file |
| [`est_sm.mod`](code/dynare/est_sm.mod) | supporting file |
| [`fa_base.mod`](code/dynare/fa_base.mod) | [Lecture 15](lectures/15-the-financial-accelerator.html) |
| [`fa_bgg.mod`](code/dynare/fa_bgg.mod) | [Lecture 15](lectures/15-the-financial-accelerator.html) |
| [`fg_base.mod`](code/dynare/fg_base.mod) | [Lecture 11](lectures/11-the-policy-frontier-and-forward-guidance.html) |
| [`fiscal.mod`](code/dynare/fiscal.mod) | [Lecture 18](lectures/18-fiscal-policy.html) |
| [`fiscal_static.mod`](code/dynare/fiscal_static.mod) | [Lecture 18](lectures/18-fiscal-policy.html) |
| [`gk_alt.mod`](code/dynare/gk_alt.mod) | [Lecture 16](lectures/16-banks.html) |
| [`gk_bank.mod`](code/dynare/gk_bank.mod) | [Lecture 16](lectures/16-banks.html), [Lecture 22](lectures/22-perturbation-beyond-first-order.html) |
| [`gk_free.mod`](code/dynare/gk_free.mod) | [Lecture 16](lectures/16-banks.html) |
| [`housing.mod`](code/dynare/housing.mod) | [Lecture 17](lectures/17-houses.html) |
| [`housing_lin.mod`](code/dynare/housing_lin.mod) | [Lecture 17](lectures/17-houses.html) |
| [`housing_nd.mod`](code/dynare/housing_nd.mod) | [Lecture 17](lectures/17-houses.html) |
| [`nk3.mod`](code/dynare/nk3.mod) | [Lecture 8](lectures/08-the-three-equation-new-keynesian-model.html), [Lecture 9](lectures/09-taylor-rules-and-determinacy.html) |
| [`nk_final.mod`](code/dynare/nk_final.mod) | supporting file |
| [`nkw.mod`](code/dynare/nkw.mod) | [Lecture 23](lectures/23-welfare-and-rules.html) |
| [`nkw_zlb.mod`](code/dynare/nkw_zlb.mod) | [Lecture 24](lectures/24-the-zero-lower-bound.html) |
| [`peg_template.mod`](code/dynare/peg_template.mod) | [Lecture 11](lectures/11-the-policy-frontier-and-forward-guidance.html) |
| [`ramsey.mod`](code/dynare/ramsey.mod) | [Lecture 3](lectures/03-dynare-from-zero.html), [Lecture 4](lectures/04-the-ramsey-model.html) |
| [`ramsey_commit.mod`](code/dynare/ramsey_commit.mod) | [Lecture 10](lectures/10-optimal-monetary-policy.html) |
| [`rank_fg.mod`](code/dynare/rank_fg.mod) | supporting file |
| [`rank_pf.mod`](code/dynare/rank_pf.mod) | supporting file |
| [`rbc.mod`](code/dynare/rbc.mod) | [Lecture 5](lectures/05-the-real-business-cycle-model.html), [Lecture 6](lectures/06-frictions-in-the-real-model.html), [Lecture 7](lectures/07-calibration-filtering-and-matching-moments.html) |
| [`rbc_adj.mod`](code/dynare/rbc_adj.mod) | [Lecture 6](lectures/06-frictions-in-the-real-model.html) |
| [`rbc_indiv.mod`](code/dynare/rbc_indiv.mod) | [Lecture 6](lectures/06-frictions-in-the-real-model.html) |
| [`rbc_util.mod`](code/dynare/rbc_util.mod) | [Lecture 6](lectures/06-frictions-in-the-real-model.html) |
| [`soe_cpi.mod`](code/dynare/soe_cpi.mod) | [Lecture 12](lectures/12-the-small-open-economy.html) |
| [`soe_ditr.mod`](code/dynare/soe_ditr.mod) | [Lecture 12](lectures/12-the-small-open-economy.html) |
| [`soe_ditr_sweep_example.mod`](code/dynare/soe_ditr_sweep_example.mod) | supporting file |
| [`soe_peg.mod`](code/dynare/soe_peg.mod) | [Lecture 12](lectures/12-the-small-open-economy.html) |
| [`soe_prim.mod`](code/dynare/soe_prim.mod) | [Lecture 12](lectures/12-the-small-open-economy.html) |
| [`ss_demo.mod`](code/dynare/ss_demo.mod) | supporting file |
| [`tank.mod`](code/dynare/tank.mod) | [Lecture 20](lectures/20-two-kinds-of-households.html) |
| [`tank_lin.mod`](code/dynare/tank_lin.mod) | [Lecture 20](lectures/20-two-kinds-of-households.html) |
| [`tc_complete_co.mod`](code/dynare/tc_complete_co.mod) | supporting file |
| [`tc_complete_gen.mod`](code/dynare/tc_complete_gen.mod) | [Lecture 13](lectures/13-two-countries.html) |
| [`tc_incomplete_co.mod`](code/dynare/tc_incomplete_co.mod) | supporting file |
| [`tc_incomplete_gen.mod`](code/dynare/tc_incomplete_gen.mod) | [Lecture 13](lectures/13-two-countries.html) |
| [`tc_union_gen.mod`](code/dynare/tc_union_gen.mod) | [Lecture 13](lectures/13-two-countries.html) |
| [`zlb.mod`](code/dynare/zlb.mod) | [Lecture 24](lectures/24-the-zero-lower-bound.html) |

## Assessment

Problem sets 20%; computational labs 20%; midterm 20%; estimation project 20%; final examination 20%.

## Core references

- Galí, *Monetary Policy, Inflation, and the Business Cycle*, 2nd ed.
- Herbst and Schorfheide, *Bayesian Estimation of DSGE Models*.
- Fernández-Villaverde, Rubio-Ramírez and Schorfheide, "Solution and Estimation Methods for DSGE Models," *Handbook of Macroeconomics*, vol. 2.
- Auclert, Bardóczy, Rognlie and Straub, "Using the Sequence-Space Jacobian to Solve and Estimate Heterogeneous-Agent Models," *Econometrica* (2021).
- Judd, *Numerical Methods in Economics*.
