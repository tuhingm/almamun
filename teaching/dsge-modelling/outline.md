# DSGE Modelling — Topic Outline

A condensed summary of the core results of the course. All numbers are from simulated or illustrative calibrations.

## Foundations
- A DSGE model has four parts: dynamic, stochastic, general equilibrium, and decisions that depend on expectations; the solution is a policy function in the state variables.
- Linearise, count roots outside the unit circle against forward-looking variables: equal gives a unique solution, fewer gives indeterminacy, more gives none.
- A regression of inflation on the gap recovers \(\kappa/(1-\beta\rho)\), not \(\kappa\): reduced forms mix structure and expectations (the Lucas critique).

## Real business cycle model
- Steady state: \(\bar r=1/\beta-1+\delta\) and \(\bar k/\bar y=\alpha/\bar r\). Hours are smooth and wages are strongly procyclical in the baseline; frictions fix one moment at the cost of another.
- Calibrate from steady-state ratios, estimate the shock process from the Solow residual, and compare model and data moments against simulated sampling ranges.

## New Keynesian core
- Phillips curve \(\pi_t=\beta E_t\pi_{t+1}+\kappa x_t\); IS curve \(x_t=E_tx_{t+1}-\sigma^{-1}(i_t-E_t\pi_{t+1}-r^n_t)\); a rule shock is not a rate shock.
- Determinacy under a Taylor rule depends on both coefficients; a condition derived for non-negative \(\phi_x\) can fail outside it.
- Discretion sets \(\kappa\pi_t+\alpha_xx_t=0\); commitment sets \(\kappa\pi_t+\alpha_x(x_t-x_{t-1})=0\) and makes the price level stationary. No simple rule reaches the commitment loss.
- Forward guidance: promises far ahead move today's gap strongly in the standard model; a discounted Euler equation weakens the effect by \(m^j\).

## Open economy
- Under a domestic-inflation rule the domestic block is unchanged by foreign shocks; a CPI rule or a peg transmits them. Complete markets imply a correlation of one between relative consumption and the real exchange rate.
- Commodity exporters: the exchange-rate regime decides which variable absorbs a windfall or a premium shock.

## Frictions and sectors
- Financial accelerator: the premium rises with leverage, net worth is persistent, and revaluation of foreign debt amplifies a shock.
- Banks and houses: a leverage or loan-to-value limit amplifies falls in net worth or house prices and redistributes consumption.
- Fiscal policy: Ricardian equivalence with a representative household; with hand-to-mouth households the multiplier depends on how the budget is financed.
- Search and matching: the elasticity of tightness to productivity depends strongly on the flow value of unemployment and the wage rule.
- Two kinds of households can reverse the logic of the Taylor principle and change the sign of determinacy conditions.
- Energy and climate: emissions respond far more than output to a carbon tax; the sign of long-run effects depends on the damage parameter.

## Solving the model
- Second order matters for welfare: first order gives the same expected utility for every rule. Pruning controls instability; accuracy depends on shock size.
- An occasionally binding constraint is solved by guessing the binding periods and verifying; the gap falls by far more than in the linear model once the bound binds.
- Global methods (Chebyshev, grid) are far more accurate for smooth problems, and the Euler-equation error measures accuracy without the exact answer, but not every kind of error.

## Estimation
- Identification: rank says whether, conditioning says how strongly; a weakly identified parameter has a flat profile and a misleading symmetric interval.
- The Kalman filter turns a solved model into a likelihood; units, constants and timing errors change it by more than parameter errors do, and a check against a known value is essential.
- Bayesian estimation: posterior kernel, sampler tuned to about 25% acceptance, and convergence judged by \(\hat R\) and the effective sample size, not by acceptance.
- Compare models by marginal likelihood on the same sample; the answer depends on the prior.
- With as many shocks as series and no measurement error, shocks are recovered exactly given parameters; remove either condition and they are not.
- A misspecified model estimates pseudo-true parameters and absorbs missing inertia into shock persistence; a rule chosen against one model can lose much in another.

## Beyond the basic model
- Heterogeneous households with a borrowing limit have high marginal propensities to consume; in the lecture's closure a long peg has a larger effect than in the representative-agent model, and responses past a pole are not interpreted.
- Regime-switching variance does not bias the policy coefficient in the experiment, but constant-variance standard errors are too small.
- A network trained on the Euler residual can reach a small loss and still be wrong; the check is to simulate and evaluate where the economy goes.

## Writing it up
- State the question in the reader's words, list its readings, answer the one the model can, and say what it cannot. Give units, checks, failures and limits, and a replication package.
