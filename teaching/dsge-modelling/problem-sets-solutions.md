# DSGE Modelling — Problem Sets and Solutions

Each problem set collects problems from the lectures of one part, with the solution that follows each problem, and ends with a short computational task. Show intermediate steps, state units (quarterly or annualised, percent or percentage points), and submit code that runs from a clean folder. The full problem set of every lecture, with all its problems and labs, is on the lecture page.

## Problem set 1 — Foundations (Lectures 1–4)

1. *(Lecture 1, Problem 1)* A central bank asks: "What happens to inflation if we raise the policy rate by one point *and* announce that we will respond twice as strongly to inflation from now on?" Explain why a VAR estimated on past data cannot answer the second half, and name the principle involved.
2. *(Lecture 1, Problem 3)* In the structure \(\pi_t=\beta\mathbb{E}_t\pi_{t+1}+\kappa x_t\) with \(x_t=\rho x_{t-1}+\varepsilon_t\), solve for \(\pi_t\) as a function of \(x_t\) by guessing \(\pi_t=\gamma x_t\). Show that a regression of \(\pi_t\) on \(x_t\) estimates \(\gamma=\kappa/(1-\beta\rho)\), not \(\kappa\).
3. *(Lecture 2, Problem 3)* A model has two forward-looking variables. In three versions the number of eigenvalues outside the unit circle is 1, 2 and 3. For each, say whether the solution is unique, indeterminate or non-existent, and name a likely cause.
4. *(Lecture 2, Problem 5)* Use Lab 2.1 to count the roots of the three-equation model for \(\phi_\pi=0.9\) and \(1.5\), and say what each verdict implies.
5. *(Lecture 3, Problem 3)* Dynare reports "the Blanchard–Kahn conditions are not satisfied: there are 3 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)". Give two likely causes and the first thing you check.
6. *(Lecture 4, Problem 2)* Show that at the steady state the marginal product of capital equals \(1/\beta-1+\delta\), and compute \(k/y\) and \(i/y\) for \(\beta=0.99,\alpha=0.33,\delta=0.025\).
7. *(Lecture 4, Problem 4)* After a 1% technology shock with \(\rho=0.95\), consumption jumps by 0.32% and peaks at 0.53% in quarter 17, while capital peaks at 0.69% in quarter 22. Explain the order of the peaks.
8. *Computational task:* Write the stochastic Ramsey model of Lecture 4 in a Dynare file. Compute the steady state by hand (Problem 4.2), confirm that Dynare reproduces it, count the eigenvalues (Problem 2.3) and report the determinacy verdict and the first-order impulse responses of consumption and capital to a 1% technology shock.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** A VAR's coefficients summarise how the *old* rule and the old shocks generated the data. Changing the response to inflation changes how expectations are formed and therefore changes the coefficients themselves. This is the Lucas critique: reduced-form parameters are not invariant to the policy regime. A DSGE model keeps preferences, technology and constraints fixed and lets the decision rules change with the policy rule.

**2.** Substitute the guess: \(\gamma x_t=\beta\gamma\rho x_t+\kappa x_t\), because \(\mathbb{E}_t x_{t+1}=\rho x_t\). Hence \(\gamma(1-\beta\rho)=\kappa\). The OLS slope converges to \(\gamma\), which depends on the persistence \(\rho\) of the driving process. If a new policy changes \(\rho\), the slope changes while \(\kappa\) does not. Lab 1.1 shows this in a simulation.

**3.** One explosive root against two forward-looking variables: too few, so there are many stable solutions (indeterminacy), typically a policy rule that is too weak. Two: unique. Three: too many, so no stable solution, typically a timing or sign error in the model.

**4.** The lab prints moduli 0.931 and 1.252 for \(\phi_\pi=0.9\), one outside the circle, so the equilibrium is indeterminate: with two jump variables we need two. For \(\phi_\pi=1.5\) both roots have modulus 1.127, so it is unique.

**5.** Too many explosive roots usually means a model or timing mistake: a sign error in a first-order condition, a timing slip such as `k` where `k(-1)` is needed, or a missing equation. The first check is the equation count: one equation per `var`, no more and no fewer.

**6.** Set \(c_{t+1}=c_t\) and \(A=1\): \(1=\beta(\alpha k^{\alpha-1}+1-\delta)\), hence \(\alpha k^{\alpha-1}=1/\beta-1+\delta\). Then \(k=28.35\), \(y=3.015\), so \(k/y=9.40\). Investment is \(\delta k=0.709\), so \(i/y=0.235\) and \(c/y=0.765\).

**7.** Consumption is a forward-looking choice and jumps with the present value of the extra income; capital is a stock that keeps accumulating for as long as investment exceeds depreciation. Capital therefore peaks later than any flow variable: it is the integral of past saving. The numbers are the ones Dynare reports; the order of the peaks (consumption in quarter 17, capital in quarter 22) is the point of the question, and a good answer says why a stock peaks after the flow that feeds it.

**8.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>

## Problem set 2 — The real business cycle model (Lectures 5–7)

1. *(Lecture 5, Problem 2)* Show that the steady-state interest rate satisfies \(\bar r=1/\beta-1+\delta\), that \(\bar k/\bar y=\alpha/\bar r\), and compute \(\bar i/\bar y\) and \(\bar c/\bar y\) for the calibration in the lecture.
2. *(Lecture 5, Problem 4)* Why does the real wage rise by less than output after a technology shock while hours rise by about a third as much? Answer using the two labour-market conditions.
3. *(Lecture 6, Problem 3)* Explain, using the table of the four economies, why the adjustment-cost economy has the lowest investment volatility but the highest consumption volatility relative to output.
4. *(Lecture 6, Problem 4)* In which of the three frictions does the volatility of hours relative to output come closest to the data pattern (hours about as volatile as output)? State what you would need to check before claiming this fixes the model.
5. *(Lecture 7, Problem 1)* Given a real interest rate of 4% per year and depreciation of 10% per year, compute the quarterly \(\beta\) and \(\delta\) of the calibration strategy in the lecture.
6. *(Lecture 7, Problem 4)* A model's sd(output) is 1.71% in theory. In 500 samples of 200 quarters the 5th–95th percentile range is about 1.43–1.97%. Explain why a data value of 1.9% does not reject the model.
7. *Computational task:* Reproduce the moment table of the baseline and the indivisible-labour economies with Labs 5.1 and 6.1. Report each moment with its 5th–95th percentile range from simulated samples of 200 quarters (Lab 7.1), and say which discrepancy with the data is outside that range.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** In the steady state the Euler equation gives \(1=\beta(\bar r+1-\delta)\), so \(\bar r=1/\beta-1+\delta=0.0351\). Capital demand \(\bar r=\alpha\bar y/\bar k\) gives \(\bar k/\bar y=\alpha/\bar r=9.40\). Then \(\bar i/\bar y=\delta\bar k/\bar y=0.235\) and \(\bar c/\bar y=0.765\).

**2.** Labour demand gives \(\hat w_t=\hat y_t-\hat n_t\), and labour supply gives \(\hat w_t=\hat c_t+\varphi\hat n_t\). Equating, \(\hat y_t-\hat c_t=(1+\varphi)\hat n_t\). Consumption moves little on impact (permanent income), so hours must absorb the gap; with \(\varphi=1\), \(\hat n=(\hat y-\hat c)/2\). The lab's numbers are consistent: \((1.31-0.39)/2=0.46\) and the wage is \(\hat w=\hat y-\hat n=0.85\).

**3.** Adjustment costs make it expensive to change investment quickly, so investment responds less (impact 2.25% against 4.31%), which leaves more of the extra output to be eaten at once (consumption 0.77% against 0.39%). Investment volatility relative to output falls from 3.29 to 2.02, and consumption volatility relative to output rises from 0.34 to 0.69.

**4.** In the table, indivisible labour raises the volatility of hours relative to output from 0.35 to 0.75, which is the closest of the three. Before claiming a fix you would also check hours' correlation with output, the effect on the wage's cyclicality (it falls from 0.66 to 0.30 relative volatility) and whether the curvature values are estimated or illustrative: the lecture says the adjustment and utilisation parameters are illustrative.

**5.** Depreciation: \(\delta=0.10/4=0.025\) per quarter. The quarterly real interest rate (net of depreciation) is about \(0.04/4=0.01\), and the household's Euler equation at the steady state gives \(1/\beta=1+r_q\), so \(\beta=1/1.01\approx0.990\). The rental rate of capital, which Dynare's steady state reports, is then \(\bar r=1/\beta-1+\delta=0.0351\). The values in the lecture, \(\beta=0.99,\ \delta=0.025\), come from this arithmetic.

**6.** The sampling distribution of sd(output) in 200 quarters is wide: 5th–95th percentile 1.43–1.97%. A data value of 1.9% lies inside it, so the model does not reject on this moment. Comparing one sample statistic to a theoretical moment without the range overstates the evidence.

**7.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>

## Problem set 3 — The New Keynesian core (Lectures 8–11)

1. *(Lecture 8, Problem 2)* With \(\sigma=1,\varphi=1,\theta=0.75,\beta=0.99\) compute \(\lambda=(1-\theta)(1-\beta\theta)/\theta\) and \(\kappa=\lambda(\sigma+\varphi)\).
2. *(Lecture 8, Problem 3)* Derive the natural rate \(r^n_t=\sigma\psi(\rho_a-1)a_t\) and explain its sign after a positive technology shock.
3. *(Lecture 9, Problem 1)* Show that for \(\phi_x=0\) the system \([\mathbb{E}_t\pi_{t+1};\mathbb{E}_tx_{t+1}]=M[\pi_t;x_t]\) has determinant \((1+\kappa\phi_\pi)/\beta\) and trace \(1/\beta+1+\kappa/\beta\), and deduce that both roots are outside the unit circle when \(\phi_\pi>1\).
4. *(Lecture 9, Problem 3)* For \(\kappa=0.1717\) and \(\beta=0.99\), how large does \(\phi_x\) need to be for \(\phi_\pi=0.9\) to deliver determinacy? Check the answer against the table in the lecture.
5. *(Lecture 9, Problem 4)* The condition above was derived for \(\phi_x\ge0\). Using Lab 9.1, show a rule with a negative \(\phi_x\) that satisfies the inequality but is nevertheless indeterminate.
6. *(Lecture 10, Problem 2)* Guess \(\pi_t=\delta u_t\), \(x_t=-(\kappa/\alpha_x)\delta u_t\) with \(u_t=\rho_uu_{t-1}+\varepsilon_t\) and find \(\delta\). Evaluate it for \(\rho_u=0.5\), \(\beta=0.99\), \(\kappa=0.1717\), \(\varepsilon=6\).
7. *(Lecture 10, Problem 4)* Why is strict inflation targeting worse than discretion here, even though it eliminates inflation?
8. *(Lecture 11, Problem 1)* In the cost-push model of Lecture 10, \(\phi_\pi=5\) gives a loss of 0.526 and \(\phi_\pi=30\) gives 0.593. Explain why the loss is not monotone in \(\phi_\pi\), and why no Taylor rule reaches the commitment loss of 0.383.
9. *(Lecture 11, Problem 4)* A one-off announced cut \(h\) quarters ahead has a large effect on inflation today but a small effect on output (see the table). Give the economic reason.
10. *Computational task:* Using Labs 8.1 to 11.2, build the table of determinacy verdicts (Lab 9.1) and the loss table for the policy rules (Lab 10.1). State, for the rule you would recommend, the loss under discretion, commitment and the best simple rule, and say what each assumes the central bank knows.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** \(\lambda=0.25\times(1-0.7425)/0.75=0.0858\) and \(\kappa=2\lambda=0.1717\).

**2.** The natural rate is the real rate of the flexible-price economy. With technology \(a_t\), natural output is \(y^n_t=\psi a_t\), \(\psi=(1+\varphi)/(\sigma+\varphi)\); the Euler equation then gives \(r^n_t=\sigma(\mathbb{E}_ty^n_{t+1}-y^n_t)=\sigma\psi(\rho_a-1)a_t\). It is negative after a positive shock because natural output is above trend and expected to decline: households need a low real rate to be willing to consume the extra output now.

**3.** With \(M=\begin{pmatrix}1/\beta&-\kappa/\beta\\ \phi_\pi-1/\beta&1+\kappa/\beta\end{pmatrix}\), the determinant is \((1/\beta)(1+\kappa/\beta)+(\kappa/\beta)(\phi_\pi-1/\beta)=(1+\kappa\phi_\pi)/\beta\), and the trace is \(1/\beta+1+\kappa/\beta\). The characteristic polynomial is \(p(\lambda)=\lambda^2-T\lambda+\Delta\), with \(T\) the trace and \(\Delta\) the determinant. Then \(p(1)=\kappa(\phi_\pi-1)/\beta\), \(p(-1)=1+T+\Delta>0\) and \(\Delta>1\). For a quadratic, these three conditions (\(\Delta>1\), \(p(1)>0\), \(p(-1)>0\)) are exactly the Schur–Cohn conditions for both roots to lie outside the unit circle, and \(p(1)>0\) holds if and only if \(\phi_\pi>1\). The lab's moduli (1.127 and 1.127 for \(\phi_\pi=1.5\)) are an example with complex roots.

**4.** Solve \(\kappa(0.9-1)+(1-\beta)\phi_x>0\): \(\phi_x>0.1717\times0.1/0.01=1.717\). The lecture's table has \(\phi_x=2.5\) with \(\phi_\pi=0.9\) as unique and \(\phi_x=0\) as indeterminate, consistent with this threshold.

**5.** For \(\phi_\pi=1.2,\ \phi_x=-0.5\) the inequality holds (\(0.034-0.005>0\)) but the solver reports indeterminacy and both roots are inside the unit circle (modulus 0.845). The condition is necessary and sufficient only for \(\phi_x\ge0\); a strongly negative response to the gap creates a second problem.

**6.** Because the shock is the only state, \(\mathbb{E}_t\pi_{t+1}=\rho_u\delta u_t\). The Phillips curve gives \(\delta u_t=\beta\rho_u\delta u_t-(\kappa^2/\alpha_x)\delta u_t+u_t\), so \(\delta=\alpha_x/[\alpha_x(1-\beta\rho_u)+\kappa^2]\). With \(\alpha_x=0.1717/6=0.0286\) this is \(0.6515\), so a 1% shock raises inflation by 0.65 and lowers the gap by \((\kappa/\alpha_x)\delta=3.91\) percentage points, the numbers in the lecture.

**7.** Keeping inflation at zero after a 1% shock requires a gap of \(-1/\kappa\cdot1=-5.8\%\), a deep recession, and the loss puts weight on the gap: 0.645 against 0.572 for discretion. Strict targeting puts all the weight on inflation, so it is not optimal when \(\alpha_x>0\).

**8.** A very aggressive rule keeps inflation almost at zero but at the price of a large gap: sd(\(x\)) rises from 5.07 at \(\phi_\pi=5\) to 6.41 at \(\phi_\pi=30\), and the gap term in the loss outweighs the fall in inflation variance. A Taylor rule reacts only to current inflation and the gap; the commitment solution makes the rate depend on the *history* of the gap (it responds to \(x_t-x_{t-1}\)), which a rule on current variables cannot copy.

**9.** The table shows inflation today rising (0.25 and 0.26 pp at \(h=2\) and 4) while the output gap is small and turns slightly negative for \(h\ge8\). Higher expected inflation raises today's inflation through the Phillips curve, and the Taylor rule responds by raising the policy rate today (\(+0.41\) and \(+0.39\) pp), which offsets the demand effect of the promised cut.

**10.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>

## Problem set 4 — The open economy (Lectures 12–14)

1. *(Lecture 12, Problem 1)* In the model, \(y_t=y^*_t+s_t\) and \(y_t=x_t+a_t\). For a 1% rise in Mainland output with the domestic-inflation rule and no policy shock, show that the domestic block (\(x_t,\pi_{H,t}\)) is unchanged and find the impact response of the terms of trade and of the nominal exchange rate.
2. *(Lecture 12, Problem 4)* Under a peg the nominal rate is no longer chosen. Show from the two Phillips-curve and IS equations why a technology shock generates a larger fall in domestic inflation and the gap than under the domestic-inflation rule.
3. *(Lecture 13, Problem 1)* Under complete markets, \(\sigma(c_t-c^*_t)=q_t\) and \(q_t=(1-2\alpha)s_t\). Show that the correlation between relative consumption and the real exchange rate is exactly one, and say what the data say about this correlation.
4. *(Lecture 13, Problem 3)* In the table for \(\sigma=2,\eta=1.5\), the correlation of consumption across countries is 0.80 under complete markets and 0.29 with \(\psi=0.1\). Explain why a larger premium on net foreign debt lowers it.
5. *(Lecture 14, Problem 1)* After a +10% commodity price windfall, a floating exchange rate appreciates (\(-0.36\%\)) and non-commodity output falls (\(-0.22\%\)). Name the mechanism and say why the peg reverses the sign of the output response (\(+0.07\%\)).
6. *(Lecture 14, Problem 3)* From the unconditional-volatility table, describe the trade-off between the three regimes. Which regime minimises the volatility of CPI inflation, and what does it cost?
7. *Computational task:* Run the three exchange-rate regimes of Lab 12.1 and the three commodity-exporter files of Lab 14.1. Write one table with the impact responses to a terms-of-trade shock under each regime and say, for each, which variable the central bank is stabilising at the cost of which other.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Neither the natural rate \(r^n_t=-(1-\rho_a)a_t\) nor the rule depends on \(y^*_t\); so \(x_t=\pi_{H,t}=0\) solves the domestic block. Then \(y_t=0\) (no domestic shock), so \(s_t=y_t-y^*_t=-1\%\): the island's goods are relatively more expensive. With \(p_{H,t}=0\), the nominal exchange rate is \(e_t=s_t+p_{H,t}=-1\%\): the currency appreciates one for one with the terms of trade. The lab confirms \(-1.00\).

**2.** With \(e_t=0\), the nominal rate must do whatever keeps the currency fixed, \(i_t=i^*_t+\text{premium terms}\); after a positive domestic technology shock, the natural rate falls but the peg does not allow the rate to fall by enough, so the real rate is too high, demand is too weak and the gap and inflation are more negative (the table: gap \(-0.72\) against \(-0.09\), domestic inflation \(-1.12\) against \(-0.54\) pp).

**3.** Substituting, \(c_t-c^*_t=(1-2\alpha)s_t/\sigma\), so the two series are proportional and the correlation is \(+1\) (the table's value in every complete-market row). In the data this correlation is low or negative (the Backus–Smith puzzle); a model that generates exactly one is clearly missing something.

**4.** A higher \(\psi\) makes borrowing more costly, so households rely less on the bond to smooth consumption across countries, and consumption comoves less. The table's progression for \(\psi=0.001,0.01,0.1\) is 0.57, 0.43, 0.29, towards autarky.

**5.** A windfall raises national income and demand for non-traded goods, appreciating the real exchange rate and shifting resources out of the non-commodity sector (a Dutch-disease effect). Under the peg, the nominal exchange rate cannot appreciate, so the real appreciation comes through higher domestic inflation (CPI \(+0.34\) pp against \(-0.47\) under floating), which stimulates domestic output rather than reducing it.

**6.** The peg minimises the volatility of CPI inflation (0.61 against 1.40 pp under floating) but raises the volatility of consumption (1.02 against 0.84%) and of domestic inflation (1.01 against 0.61 pp) and of the policy rate (1.65 against 0.90 pp). The managed regime sits between them on most rows.

**7.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>

## Problem set 5 — Frictions and sectors (Lectures 15–21)

1. *(Lecture 15, Problem 3)* With \(\omega=1\) the revaluation term of net worth is \(-(\ell-1)\,\omega\,(s_t-\mathbb{E}_{t-1}s_t)\). With \(\ell=2\), find the effect on net worth of an unexpected 1% rise in the terms of trade.
2. *(Lecture 15, Problem 4)* In the lecture's table a premium shock gives investment \(-0.62\%\) (no accelerator), \(-0.72\%\) (\(\omega=0\)), \(-1.52\%\) (\(\omega=0.5\)) and \(-2.52\%\) (\(\omega=1\)). Explain the pattern and say why the output response nevertheless remains positive on impact.
3. *(Lecture 16, Problem 3)* Central-bank credit with strength \(\kappa=30\) lowers the impact fall of bank net worth from 47.98% to 35.59%. Explain how lending directly can reduce the spread even though it uses resources (\(\tau=0.001\)).
4. *(Lecture 16, Problem 4)* The lecture reports that the first-order solution and the nonlinear path differ by up to 2.67 pp for bank net worth after a 5% shock but by 0.10 pp after a 1% shock. What does this say about using first order here?
5. *(Lecture 17, Problem 1)* Explain why the borrower's collateral constraint binds in the steady state if and only if \(\beta^b<\beta\), and what the multiplier \(\mu\) measures.
6. *(Lecture 17, Problem 3)* The table reports output changes of \(-0.000\) to \(-0.004\%\) after the housing-demand shock. Why does a shock that moves house prices and the distribution of consumption leave output almost unchanged in this model?
7. *(Lecture 18, Problem 2)* A 1% rise in government spending raises output by 0.044%, hours by 0.07%, and lowers consumption by 0.09% and investment by 0.45%. Convert the output response into an impact multiplier \(\mathrm dY/\mathrm dG\) with \(G/Y=0.20\).
8. *(Lecture 18, Problem 3)* Explain, using the budget constraint of the hand-to-mouth household, why \(\lambda>0\) *lowers* the impact multiplier under a balanced budget and *raises* it under deficit financing (0.180 and 0.211 at \(\lambda=0.3\), against 0.221 at \(\lambda=0\)).
9. *(Lecture 19, Problem 2)* The elasticity of tightness to productivity is \(\varepsilon_{\theta,a}=\frac{(1-\eta)a}{\xi[(1-\eta)(a-b)-\eta\kappa\theta]+\eta\kappa\theta}\), which is 1.97 at \(b=0.40\) and 26.23 at \(b=0.955\). Explain why a high \(b\) raises it so much.
10. *(Lecture 19, Problem 4)* Under a rigid wage, tightness rises by 14.70%. What is the cost of the rigid-wage fix, and what does the model not tell you about whether wages are rigid?
11. *(Lecture 20, Problem 1)* With \(\lambda=0\) the determinacy condition is \(\phi_\pi>1-(1-\beta)\phi_x/\tilde\kappa\). With \(\phi_x=0.125\), \(\beta=0.99\) and \(\tilde\kappa=0.1717\), compute the threshold and compare with the table (0.9927 at \(\lambda=0\)).
12. *(Lecture 20, Problem 3)* After a 1 pp (annualised) shock to the rule, output falls by 0.259% with \(\lambda=0\) and 0.615% with \(\lambda=0.5\). Explain, using the consumption of the two groups.
13. *(Lecture 21, Problem 1)* The lecture reports that the elasticity of emissions with respect to the tax rate is \(-0.173\). Use it to compute the fall in emissions for a permanent 100% rise in the tax by the linear approximation, and compare with the nonlinear steady-state result in the table (\(-14.82\%\) for \(d=0.01\)). Why do they differ?
14. *(Lecture 21, Problem 2)* After a doubling of the tax with persistence 0.98, emissions fall by 12.31% on impact and output by 0.76%, a ratio of about 16. Explain why emissions fall by so much more than output.
15. *Computational task:* Choose one friction from Lectures 15–21. Reproduce the lecture's main table with its Dynare file, then change one parameter and one timing convention in turn and report which change moves the headline response and which does not.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Net worth falls by \((\ell-1)\omega\times1\%=1\times1\%=1\) percentage point through the revaluation term: debt owed in foreign money is worth more island goods when the currency falls.

**2.** Investment falls more as \(\omega\) rises because the depreciation caused by the premium shock lowers net worth through the revaluation term, which raises leverage and the premium (net worth falls by 0.33%, 1.12% and 2.11% for \(\omega=0,0.5,1\)). Output still rises on impact (+0.14%, +0.09%, +0.02%) because the depreciation raises the demand for the island's goods; the balance-sheet effect offsets, but on impact does not reverse, that gain.

**3.** The central bank lends against the same assets without the leverage constraint, so the supply of credit does not fall one-for-one with bank net worth; the spread rises by 0.93 pp instead of 4.87 pp annualised. The resource cost is small (\(\tau=0.001\)), and the table shows the peak central-bank share of assets of 7.0 pp at \(\kappa=30\).

**4.** For a 1% shock the first-order solution is accurate (largest gaps of 0.00–0.10 pp), but for a 5% shock the gap for bank net worth is 2.67 pp: the first-order response is a good guide to the direction and mechanism, and a poor guide to the size of a large shock. A paper that reports large-shock numbers from first order should say so.

**5.** If borrowers are more impatient than savers (\(\beta^b<\beta\)), at the interest rate that makes savers indifferent borrowers would like to borrow more than they are allowed to, so the constraint binds. The multiplier \(\mu\) measures the value to the borrower of one more unit of borrowing capacity; it is positive when the constraint binds. The lecture's grid over \(\beta^b\in[0.90,1.00]\) confirms the sign pattern.

**6.** Housing is in fixed supply and the shock reallocates it between agents, but production does not use housing in this model, so aggregate output moves only through the composition of hours; the redistribution shows up in the consumption and borrowing rows of the table, not in output.

**7.** \(\mathrm dY/\mathrm dG=(\mathrm dY/Y)/(\mathrm dG/G)\times Y/G=0.044\times5=0.22\); the lecture reports 0.221.

**8.** Hand-to-mouth households consume their after-tax wage. Under a balanced budget they pay the tax at once, so their consumption falls (\(-0.37\%\) at \(\lambda=0.3\)) and the multiplier is lower. With deficit financing taxes rise later, so on impact their consumption does not fall and demand is higher (aggregate consumption \(-0.05\%\) instead of \(-0.15\%\)).

**9.** When \(b\) is close to productivity \(a\), the surplus of a match, which is related to \(a-b\), is small; a 1% rise in \(a\) then raises the surplus by a large percentage, and the firm's share of the surplus (and so vacancy creation) responds strongly. This is the Hagedorn–Manovskii calibration.

**10.** A rigid wage lets profit absorb the whole productivity shock, which is why tightness rises by 14.70%. The cost is that the model has no theory of the rigidity: it is assumed, and the wage's volatility is exactly zero in the table (sd \(w=0.00\)).

**11.** \(1-(0.01\times0.125)/0.1717=1-0.00728=0.9927\), the first row of the table. A rule with \(\phi_\pi\) just below one is determinate because a small positive response to the gap compensates.

**12.** When the wage bill falls, hand-to-mouth consumption falls with it: \(-0.992\%\) at \(\lambda=0.3\) and \(-1.332\%\) at \(\lambda=0.5\) in the lecture's report, while savers cut by less (\(-0.213\%\) and \(-0.120\%\)). The wage-bill channel adds to the interest-rate channel, and the weight of the hand-to-mouth group is larger when \(\lambda\) is larger, so output falls by more (\(-0.397\%\) and \(-0.615\%\), against \(-0.259\%\) at \(\lambda=0\)).

**13.** The linear approximation gives \(-0.173\times100=-17.3\%\). The nonlinear comparison gives \(-14.82\%\). They differ because the elasticity is a local derivative at the baseline tax, and a 100% rise is far from local: the response is convex in the tax. This is also why the first-order and nonlinear paths in the lecture differ by 2.82 pp for a doubling.

**14.** Energy is a small input with a cost share \(\gamma=0.04\) (the lecture's choice); firms can substitute capital and labour for it, so a 12% fall in energy use reduces output by much less. The ratio of about 16 is a property of the model and of \(\gamma\).

**15.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>

## Problem set 6 — Solving the model well (Lectures 22–25)

1. *(Lecture 22, Problem 1)* In the Brock–Mirman model, \(k_t=\alpha\beta A_tk_{t-1}^{\alpha}\). Take logs and show that the model is exactly linear in logs, and explain why the first-order error in the table is nonetheless not zero when the solution is expressed in levels.
2. *(Lecture 22, Problem 3)* Explain what "pruning" does and why the unpruned second-order solution can be worse than first order for some variables (see the lecture's table for the bank model, where the unpruned gap for output is 0.32 against 0.06 at first order).
3. *(Lecture 23, Problem 1)* Explain why second-order accuracy is needed for welfare: why does a first-order solution give the same expected utility for every rule?
4. *(Lecture 23, Problem 3)* At a shock standard deviation of 1%, the ratio of the second-order welfare cost to the quadratic loss is 1.032 for \(\phi_\pi=1.5\) and 1.005 for \(\phi_\pi=10\). At 3% it is 1.068 and 1.020. What does this say about the quadratic approximation?
5. *(Lecture 24, Problem 2)* Explain why the gap under Occbin is \(-3.02\%\) for a \(-1\) pp shock, three times the linear gap of \(-1.02\%\), although the shock is only twice the \(-0.5\) pp shock that does not bind.
6. *(Lecture 24, Problem 4)* For a \(-2\) pp shock, the loss under Occbin is 99.96 at \(\phi_\pi=1.5\) and 2.02 at \(\phi_\pi=10\) (\(\times10^{-4}\)). Explain how a more aggressive rule reduces the damage from the bound.
7. *(Lecture 25, Problem 1)* The exact policy is \(k'=\alpha\beta Ak^{\alpha}\) for any shock distribution. Verify it by substitution in the Euler equation \(1/c=\beta\mathbb{E}[\alpha A'k'^{\alpha-1}/c']\) with \(c=Ak^{\alpha}-k'\).
8. *(Lecture 25, Problem 4)* In real applications the exact policy is unknown. Explain how the Euler-equation error measures accuracy without it, and what it can fail to detect.
9. *Computational task:* For the Brock–Mirman model, compare first-order, second-order (pruned) and Chebyshev solutions by the impulse-response error for a 5% and a 20% shock (Labs 22.1 and 25.1), and write two sentences saying which method you would use for a paper on a 5% shock and why.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** \(\ln k_t=\ln(\alpha\beta)+\ln A_t+\alpha\ln k_{t-1}\) is exactly linear in \(\ln A_t\) and \(\ln k_{t-1}\), so a first-order approximation in logs is exact. Levels are \(k=\exp(\ln k)\), which is convex; a first-order approximation in levels (or in the variable as the model is written) cannot be exact. The size of the error depends on what the approximation is taken in, which is why a table of errors must state the variables and units.

**2.** An unpruned second-order solution feeds second-order terms back into the state, which creates spurious higher-order terms and, in some cases, instability. Pruning simulates the second-order terms separately from the first-order dynamics. In the bank model the pruned solution's gaps (0.02, 0.20, 0.08, 0.32) are smaller than the unpruned ones (0.32, 1.47, 0.26, 3.85) and, except for investment, smaller than first order's (0.06, 0.91, 0.22, 2.67).

**3.** Expected utility depends on the mean of the variables, and risk shifts the mean at second order. A first-order solution has the same mean (the steady state) for every rule, so it cannot distinguish rules by welfare; the effect of variances on welfare appears only at second order.

**4.** The quadratic loss is a good approximation for small shocks (ratio 1.005 to 1.032 at 1%) and gets worse as shocks grow (up to 1.068 at 3%), and is worse for the weaker rule. The ranking was unchanged in the lecture, but the level of the welfare cost is understated by up to about 7% at 3%.

**5.** When the bound binds, the central bank cannot cut the rate, so the real rate is higher than it should be; the gap falls, expected inflation falls, and the real rate rises further. This feedback is nonlinear: the number of quarters at the bound rises from 4 to 7 to 8 to 11 as the shock grows, and the gap grows far more than the shock (\(-9.59\%\) at \(-1.5\) pp, \(-21.22\%\) at \(-2\) pp).

**6.** With a stronger response to inflation, the central bank leaves the bound sooner (5 quarters at \(\phi_\pi=10\) against 8 at 1.5) and the fall in expected inflation is smaller, which limits the real-rate increase; the loss is then much smaller.

**7.** With \(k'=\alpha\beta Ak^{\alpha}\), \(c=(1-\alpha\beta)Ak^{\alpha}\) and \(c'=(1-\alpha\beta)A'k'^{\alpha}\). Then \(\alpha A'k'^{\alpha-1}/c'=\alpha A'k'^{\alpha-1}/[(1-\alpha\beta)A'k'^{\alpha}]=\alpha/[(1-\alpha\beta)k']\), which does not depend on the shock \(A'\). So the right-hand side is \(\beta\alpha/[(1-\alpha\beta)k']=1/[(1-\alpha\beta)Ak^{\alpha}]=1/c\) after substituting \(k'\), and the Euler equation holds.

**8.** The Euler error is the relative residual of the Euler equation evaluated at the computed policy on a fine set of points; if it is \(10^{-4}\), the policy implies decisions that are wrong by about 0.01% of consumption. It cannot detect errors that are consistent with the Euler equation (for example, a wrong constraint or a wrong boundary of the state space), which is why validation against a known answer is also needed.

**9.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>

## Problem set 7 — Estimating the model (Lectures 26–32)

1. *(Lecture 26, Problem 1)* In the table of this lecture, the Jacobian has rank 9 of 9 for \(\pi,x,i\) and for \(\pi,i\). Explain why the second case is still much worse, using the condition numbers 62 and 236.
2. *(Lecture 26, Problem 4)* Why can a parameter be identified in principle and still be useless for a policy question? Give the example of this lecture.
3. *(Lecture 27, Problem 3)* Rescaling the data to decimals raises the log-likelihood by 322. Explain why this does not mean a better fit, and give the correction a careful researcher would use to check units.
4. *(Lecture 27, Problem 4)* Rank the five silent mistakes of the lecture by the size of the change in the log-likelihood. Which is larger, an error in units or an error in a parameter?
5. *(Lecture 28, Problem 2)* For \(\phi_x\) the prior mean is 0.2 and the standard deviation 0.15; the posterior standard deviation is 0.080. By what factor did the data narrow the belief, and what does the lecture conclude about \(\phi_x\)?
6. *(Lecture 28, Problem 4)* A prior on \(\kappa\) of \(\Gamma(0.6,0.05)\) moves the mode to \(\kappa=0.385\), \(\phi_x=0.060\), \(\phi_\pi=1.859\). Explain why parameters not mentioned in the prior move.
7. *(Lecture 29, Problem 3)* The baseline fitted to the same data has log-likelihood \(-280.68\) against \(-254.1945\). Compute the likelihood-ratio statistic and say why the \(p\)-value of 0.000 should not be taken literally in 200 observations.
8. *(Lecture 29, Problem 4)* The simpler model reports \(\kappa=0.259\) and \(\rho_u=0.701\), against truths of 0.17 and 0.5. In words, where does the missing inertia go?
9. *(Lecture 30, Problem 3)* The kernel at the mode differs by \(-4.41\) on A and \(+27.78\) on B; the log Bayes factors are \(-8.83\) and \(+24.65\). Decompose each into the kernel difference and a volume term, and interpret the signs.
10. *(Lecture 30, Problem 4)* If only the extended model is run with the first 20 observations dropped, the log Bayes factor appears as \(+46.35\) instead of \(+24.65\). Why is the comparison invalid and by how much is it off?
11. *(Lecture 31, Problem 3)* Using only inflation and the policy rate, the cost-push shock has RMSE 0.86 and correlation 0.56, while the policy shock has RMSE 0.13 and correlation 0.99. Explain why the policy shock still looks right.
12. *(Lecture 31, Problem 4)* Adding 0.5 to inflation leaves the correlation of the recovered cost-push shock with the truth at 1.00 but shifts it by +0.79 standard deviations. Why is a correlation table not a sufficient check?
13. *(Lecture 32, Problem 3)* Under the rule that is optimal in the fitted model the true loss is 0.2130, against 0.1677 at the true optimum. Compute the percentage increase, and compute how far the fitted model's predicted loss (0.0863) is below the true loss at that rule.
14. *(Lecture 32, Problem 4)* The robust rule minimises the larger of the two relative regrets. Explain why it can cost little in both models while the tuned rule costs much in one.
15. *Computational task:* With Labs 26.1 to 32.1, estimate the extended model on the simulated data, report which parameters are identified weakly, and compare the baseline and the extended model by likelihood ratio and by Bayes factor from the lecture's table. Say what each answer would be if the data came from the other model.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The rank counts directions in which the moments change; the condition number (largest over smallest singular value) says how unequal the strengths of those directions are. Dropping the gap leaves the rank unchanged but moves the smallest singular value from 0.0386 to 0.0109, so the weakest direction is about 3.5 times weaker (condition number 236 against 62). Nominal identification can hide a direction that needs far more data.

**2.** Rank is a property of the map from parameters to moments; usefulness depends on whether the question needs the weak direction. If the question depends on \(\phi_x\), as a rule comparison would, a parameter that is identified in principle but has a standard error of 58% of its value gives an answer the data barely support. The lecture's advice is to check which parameters the question depends on.

**3.** The density of a smaller number is larger: the \(-\tfrac12\log|F_t|\) and the quadratic term change when the scale of the data changes. A likelihood that rises after a change of units has not improved the fit. Check units by comparing the sample standard deviations of each series with the model's implied standard deviations before estimating, and by comparing against a known value.

**4.** From the lecture: units \(+322\) (in absolute value 322), constant not removed \(-160.6\), doubling \(\kappa\) \(-83.9\), persistence 0.9 in the natural rate \(-32.5\), timing \(-63.6\), diffuse start \(-11.5\), \(\phi_\pi=1.2\) \(-6.1\). Errors in units and timing are larger than all but the biggest parameter errors.

**5.** The belief narrowed from 0.150 to 0.080, a factor of about 1.9, less than half of the original uncertainty. For \(\phi_x\) the data narrowed the belief by roughly a half and no more, so the posterior is partly the prior; this matches the weak direction of Lecture 26.

**6.** The likelihood trades parameters off: a higher \(\kappa\) can be partly offset by a lower \(\phi_x\) and a higher \(\phi_\pi\) (the weak direction of Lecture 26), so a tight prior on \(\kappa\) pulls those parameters even though the prior says nothing about them. The lecture reports modes, not full posteriors, for this experiment.

**7.** \(2\times(-254.1945+280.68)=52.97\approx53.0\), for two extra parameters. The \(\chi^2(2)\) \(p\)-value is below printed precision, but the \(\chi^2\) approximation is asymptotic, and the lecture did nothing to check its size at \(T=200\); the conclusion that the extended model fits far better is not in doubt, the exact \(p\)-value is.

**8.** The baseline has to explain persistence in inflation and output with the only persistent objects it has: the shocks. It raises \(\rho_u\) (0.701 against 0.5) and the slope \(\kappa\) (0.259 against 0.17, though the true slope is also divided by \(1+\beta\gamma\), so the comparison is not like for like). It also lowers the standard deviation of the natural-rate shock (0.251 against 0.4).

**9.** On A: \(-8.83-(-4.41)=-4.42\); on B: \(24.65-27.78=-3.13\). Both are negative: the extra volume of parameter space costs about 4 log points when the extra parameters are not needed and about 3 when they are. On B the fit gain of 27.78 easily exceeds the penalty.

**10.** A marginal likelihood is the probability of the data set used; models fitted to different samples have probabilities of different things. The error is \(46.35-24.65=+21.70\) log points with no warning. Compare models on the same observations (here, drop the first 20 from both).

**11.** The policy shock is the residual of the interest-rate rule, which depends on observed inflation and rate directly; with these two series the rule's residual is nearly pinned down. The natural-rate and cost-push shocks enter the unobserved gap and the Phillips curve, so with the gap missing they cannot be separated. The smoother returns all three series without warning.

**12.** Correlation is unchanged by adding a constant to a series. The constant shows up as a mean error, which one finds by looking at the mean (or the RMSE) of the difference with the truth, and by comparing the mean of the recovered shock with zero, which is its unconditional mean.

**13.** \((0.2130-0.1677)/0.1677=27.0\%\) higher. The fitted model predicts 0.0863, which is \((0.0863-0.2130)/0.2130=-59.5\%\), reported in the lecture as \(-59\%\): the central bank would expect much better outcomes than it gets.

**14.** Regret measures loss relative to each model's own minimum. A rule that sits between the two optima is not best in either model but its regret is small in both when the loss is flat near the minimum; a rule tuned to one model is on the steep side of the other model's loss. The lecture reports a maximum regret of 3.2% for the robust rule against 27.0% for the tuned one. The very large \(\phi_\pi\) values come from the small loss weights on output and the rate and are not policy advice.

**15.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>

## Problem set 8 — Beyond the basic model (Lectures 33–36)

1. *(Lecture 33, Problem 2)* For a 25bp shock with persistence 0.5 the output impact is \(-0.189\)% (RANK) and \(-0.193\)% (HANK), but the 20-quarter sum is \(-0.38\) against \(-0.50\). Explain why the two models look similar on impact and differ cumulatively.
2. *(Lecture 33, Problem 3)* For a peg of 8 quarters the output gap today is 1.60% (RANK) and 2.75% (HANK). The lecture's partial-equilibrium decomposition gives \(+1.78\%\) = \(+0.77\%\) (real-rate path) \(+1.01\%\) (income path). Explain the income channel and why it makes HANK larger.
3. *(Lecture 34, Problem 3)* In the Monte Carlo the mean estimate of \(\phi_\pi\) is 1.518 (constant variance) and 1.506 (regime switching), with a Monte Carlo standard error of about 0.020. Is either biased? What does change?
4. *(Lecture 34, Problem 4)* A likelihood computed with the regime chosen after seeing the data is higher by 26.9. Why is this not a better fit?
5. *(Lecture 35, Problem 3)* In the ten-seed table, six runs have small final losses (3e-7 to 6e-6) and small residuals in the training box (5e-3 to 2e-2) but policy errors near 0.45. What catches them, and why does the loss not?
6. *(Lecture 35, Problem 4)* Training on a narrow box gives an error of 0.00019 inside it and 0.0052 in the original box. What should be reported with a trained network?
7. *(Lecture 36, Problem 1)* The ministry asks to "raise the rate by one percentage point and keep the new rule for ten years". List three readings and say which this course answers.
8. *(Lecture 36, Problem 4)* The impact on output ranges from \(-0.45\) to \(-1.82\) across \(\rho_m\). Why is a single number misleading, and what additional information would the ministry have to supply to choose among them?
9. *Computational task:* Run Labs 33.1, 34.1 and 35.1. For each, state in one sentence what the lab shows and one thing it does not show. Then write the one-page report to the ministry of Lecture 36 for your own choice of rule persistence and list the limits that apply.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** On impact, the response is dominated by the interest-rate path, which works much as in the representative-agent model. The heterogeneous households' high marginal propensity to consume (0.139 in the first quarter, 0.294 within a year) amplifies the later income response (lower output lowers income, which lowers spending), so the effect accumulates: \(-0.50\) against \(-0.38\).

**2.** In HANK a household's consumption responds to the path of its income as well as to the real rate. A promised low rate raises output, which raises income, which raises spending by high-MPC households, which raises output again. The representative household has a MPC of a few per cent and responds almost only to the rate. Here income is proportional to output for everyone, which makes the income channel strong; the lecture notes that other fiscal or income-risk assumptions could reverse the sign and that it did not test them.

**3.** The differences from the truth (0.018 and 0.006) are within one Monte Carlo standard error (0.020), so no bias is detected in either. What changes is the uncertainty: the standard deviation across samples is 0.108 (constant) against 0.091 (switching), and the constant-variance estimator's reported standard error (0.065) understates its actual spread; its 95% intervals cover the truth in 73% of samples, and the regime-switching intervals in 80%.

**4.** The filtered probability at date \(t\) uses date \(t\)'s data. Choosing the regime by it and then evaluating the density of the same data lets the likelihood see the answer. It would favour the regime-switching model in any comparison. The correct likelihood weights the regimes by their probabilities.

**5.** Simulating the economy with the network's policy and evaluating the residual along the simulated path: in the wrong runs log capital wanders to about 1.77, far outside the training box (\(\pm0.4\)), and the residual there is about 0.7. The loss averages the residual over the training states only, and the wrong policies satisfy the Euler equation approximately there; the loss ranges overlap between correct and wrong runs.

**6.** The accuracy where the economy actually goes: the error and the residual on a long simulated path, and on a box larger than the training box, together with the number of seeds that converged. The training loss alone is not evidence.

**7.** (a) A surprise tightening of the rule of one point that fades at speed \(\rho_m\); (b) a peg, the rate held one point above normal for 40 quarters whatever happens; (c) a permanent change in the rule's intercept, which changes long-run inflation. The course answers (a) with the model, says what Lectures 11 and 33 imply about (b), and leaves (c) unanswered.

**8.** The answer depends on how long households expect the tightening to last, and the question does not say. The ministry would have to supply what the central bank will do about inflation during the ten years (the persistence and the reaction) and, for any estimate, its own data.

**9.** Marking guidance: the table must come from a run, not from the lecture; units must be stated; every discrepancy with the lecture must be named and explained or reported as unexplained.
</details>
