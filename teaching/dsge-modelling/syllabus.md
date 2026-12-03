# DSGE Modelling — Graduate Syllabus

## Course description
This course teaches how to build, solve, estimate and write up a dynamic stochastic general equilibrium model. It follows one story through 36 lectures: a young economist, Ayesha, is asked a policy question by a ministry and has to find out what a model can and cannot say. Part I introduces the toolkit and Dynare. Parts II and III build the real business cycle and New Keynesian cores. Part IV opens the economy to trade; Part V adds financial, housing, fiscal, labour-market, household and energy frictions. Part VI solves models beyond first order, with perturbation, an occasionally binding constraint and global methods. Part VII estimates a model on simulated data: identification, the Kalman filter, Bayesian estimation, model comparison, shock recovery and misspecification. Part VIII goes beyond the basic model with heterogeneous households, regime switching and a neural-network solver, and ends with the report and the replication package.

Every lecture reports how its numbers were checked, what failed, and what the model leaves out. All data are simulated from the models, so every result is about a model, not about an economy.

## Prerequisites
Graduate macroeconomics (or Advanced Macroeconomics, Course 04); calculus, linear algebra and probability; introductory econometrics. Basic programming in MATLAB/Octave or Python is assumed. Dynare is introduced in Lecture 3.

## Software
Dynare 6 on MATLAB or Octave for the model files; Python 3 with numpy and scipy for the estimation, filtering, regime-switching and neural-network labs. Every lab states which of the two it needs. No real data set is used.

## Learning outcomes
1. Write down a DSGE model from a decision problem, find its steady state, log-linearise it and decide whether its solution is unique.
2. Solve and simulate models in Dynare and in your own code, and check one against the other.
3. Analyse monetary policy rules by determinacy, loss and welfare, and compare discretion, commitment and simple rules.
4. Explain how open-economy features, financial and housing frictions, fiscal policy, search and matching, household heterogeneity and energy policy change a model's response.
5. Choose a solution method (first-order, second-order, occasionally binding constraint, global, neural network) and measure its error.
6. Assess identification, compute a likelihood with the Kalman filter, estimate by Bayesian methods, compare models and recover shocks, and say what happens when the model is wrong.
7. Write a result with its units, checks, failures and limits, and package it so that a stranger can rerun it.

## 36-session schedule
| Session | Topic | Required preparation / output |
|---|---|---|
| 1 | What Is a DSGE Model | Four questions to ask of any model |
| 2 | The Toolkit | Steady state, log-linearisation, counting roots |
| 3 | Dynare from Zero | First `.mod` file; reading Dynare's error messages |
| 4 | The Ramsey Model | Ramsey model: steady state and impulse responses |
| 5 | The Real Business Cycle Model | RBC model: calibration and impulse responses |
| 6 | Frictions in the Real Model | Indivisible labour, adjustment costs, habit: what each fixes |
| 7 | Calibration, Filtering and Matching Moments | Calibration, HP filter, simulated moment ranges |
| 8 | The Three-Equation New Keynesian Model | Three-equation model by undetermined coefficients |
| 9 | Taylor Rules and Determinacy | Determinacy region and the Taylor principle |
| 10 | Optimal Monetary Policy | Discretion versus commitment; loss table |
| 11 | The Policy Frontier and Forward Guidance | Policy frontier; forward guidance and pegs |
| 12 | The Small Open Economy | Exchange-rate regimes in a small open economy |
| 13 | Two Countries | Complete and incomplete markets; cross-country correlations |
| 14 | Commodity Exporters | Floating, managed and pegged commodity exporter |
| 15 | The Financial Accelerator | Financial accelerator and net-worth revaluation |
| 16 | Banks | Bank balance sheets and central-bank credit |
| 17 | Houses | Collateral constraints and the housing shock |
| 18 | Fiscal Policy | Government spending multipliers; hand-to-mouth households |
| 19 | Search and Matching | Search and matching; the unemployment volatility puzzle |
| 20 | Two Kinds of Households | Determinacy and transmission with two kinds of households |
| 21 | Energy and Climate | Carbon tax: emissions, output and damages |
| 22 | Perturbation Beyond First Order | Second-order and pruned solutions; accuracy by shock size |
| 23 | Welfare and Rules | Welfare under second order; rule ranking |
| 24 | The Zero Lower Bound | Occasionally binding constraint by guess-and-verify |
| 25 | Global Methods | Chebyshev and grid solutions; Euler-equation errors |
| 26 | Identification | Jacobian rank, conditioning and profile likelihoods |
| 27 | The Kalman Filter | Kalman filter and five silent likelihood mistakes |
| 28 | Bayesian Estimation | Metropolis sampler; R-hat and effective sample size |
| 29 | Habit and Indexation | Habit and indexation: estimation and the cost of omission |
| 30 | Comparing Models | Marginal likelihood and Bayes factors |
| 31 | Smoothing and Shock Decomposition | Recovering shocks; historical decomposition |
| 32 | When the Model Is Wrong | Pseudo-true parameters; policy under the wrong model |
| 33 | Heterogeneous Households | One-asset heterogeneous households; forward guidance |
| 34 | Regimes and Changing Variance | Regime-switching variance; Hamilton filter |
| 35 | A Neural-Network Solver | Neural-network policy function; ten starting points |
| 36 | Writing It Up | The ministry's table; the report; the replication package |

## Teaching and learning
Each session combines the lecture notes, the problem set at the end of the lecture and one computational lab. Solutions to the lecture problems are in the notes, behind the Solutions button; try the problem first. Labs that use Dynare state the file to run; the others are self-contained. Every submission should report the software version, the parameter values and the checks that were run.

## Assessment
- Problem sets (eight, one per part): 20%
- Computational labs: 20%
- Midterm examination (Sessions 1–18): 20%
- Estimation project: 20%
- Final examination: 20%

## Assessment standards
State units in every table (quarterly or annualised; percent or percentage points). Every table must come from a run you did, and any difference from the lecture must be named. Report what failed as well as what worked. A result that rests on one simulated sample must say so.

## Core texts
- Galí, *Monetary Policy, Inflation, and the Business Cycle*, 2nd ed.
- Herbst and Schorfheide, *Bayesian Estimation of DSGE Models*.
- Fernández-Villaverde, Rubio-Ramírez and Schorfheide, "Solution and Estimation Methods for DSGE Models," *Handbook of Macroeconomics*, vol. 2.
- Auclert, Bardóczy, Rognlie and Straub, "Using the Sequence-Space Jacobian to Solve and Estimate Heterogeneous-Agent Models," *Econometrica* (2021).
- Judd, *Numerical Methods in Economics*.
