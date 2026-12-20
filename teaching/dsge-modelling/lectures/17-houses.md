# Lecture 17 — Houses

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Set up two household types (patient savers and impatient borrowers), a fixed housing stock and a collateral constraint with loan-to-value limit \(m\).
- Count 17 equations against 17 unknowns, and verify that the constraint binds if and only if \(\beta^b<\beta\).
- Compare responses to a fall in housing demand for \(m=0,0.3,0.55,0.8\) and explain who is hurt and why aggregate output barely moves.
- Use checks (own solver, nesting at \(m=0\), resource constraint, nonlinear path) to make a result credible.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If households borrow against the value of their house, does a shock to income or to house prices hit borrowers harder than savers, and how much of that depends on the loan-to-value limit?\
**Model:** Two household types (patient savers, impatient borrowers), a fixed stock of housing, a binding collateral constraint (a model of the Iacoviello type, real version without prices or money), shocks to productivity and to the taste for housing.\
**Data:** none; calibration only, illustrative. **Software:** Dynare with an external steady-state file (`housing.mod`, `housing_steadystate.m`).\
**Verified in this lecture:** the table of checks below. The model has no nominal side and no housing construction, so it says nothing about interest-rate policy or about the supply response of house prices.

</div>





<div class="remark" markdown="1">

**Story: The house with the blue door**

Rafi’s cousin has just finished his house, a plain two-room one with a blue door, and Ayesha is invited to the feast. Between the rice and the fish she hears the whole story: the bank lent him a part of its value, not more; the rest came from his brother, who has a good job in the city and has never borrowed a taka in his life.

“If the house is worth less next year,” she asks, “what happens to the loan?”

“The bank will want less lent,” he says cheerfully, a little drunk on rice and pride. “But I will not be worth less. It is the same house.”

She laughs, because it is a fair answer, and then she does not, because it is not. The roof has not changed. What the bank is willing to lend against it has.

</div>



## Meet the borrower and the saver

**The saver** has the usual patience, \(\beta=0.99\). She works, owns part of the housing stock, and lends the rest of her savings. **The borrower** is less patient, \(\beta^b=0.97\) (illustrative), so left to himself he would borrow as much as he could. **The bank** is a pipe: it passes the saver’s loans to the borrower at the safe real rate \(R_t\), but will lend at most a fraction \(m\) of what the borrower’s house will be worth next period. **The housing stock** is fixed at one unit; savers and borrowers divide it. **Luck** brings two shocks: a change in productivity, and a change in the taste for housing, which enters both households’ utility.

## The problem written out, and read back

Let \(c^s,c^b\) be consumption, \(h^s,h^b\) housing, \(q\) the price of a house, \(b\) the loans, \(R\) the gross real rate and \(\mu\) the borrower’s multiplier on the collateral constraint (measured in utility, so \(\mu>0\) means the constraint matters). Let \(j_t\) be the weight on housing in utility and \(\varphi\) the inverse Frisch elasticity.

**The saver’s first-order conditions.** 

\[\frac1{c^s_t}=\beta R_t\mathbb{E}_t\frac1{c^s_{t+1}},\qquad
\frac{q_t}{c^s_t}=\frac{j_t}{h^s_t}+\beta\mathbb{E}_t\frac{q_{t+1}}{c^s_{t+1}},\]

 read as: *“giving up a taka today to lend it at \(R\) must be worth the same as eating it today; and a house costs \(q\) of today’s consumption and pays back the pleasure of living in it plus its resale price, valued at tomorrow’s marginal utility.”*

**The borrower’s first-order conditions and the constraint.** 

\[\frac1{c^b_t}=R_t\Bigl(\mu_t+\frac{\beta^b}{c^b_{t+1}}\Bigr),\qquad
\frac{q_t}{c^b_t}=\frac{j_t}{h^b_t}+\beta^b\mathbb{E}_t\frac{q_{t+1}}{c^b_{t+1}}+\mu_t\,m\,\mathbb{E}_tq_{t+1},\qquad
b_t=\frac{m\,\mathbb{E}_tq_{t+1}\,h^b_t}{R_t},\]

 read as: *“the borrower would like to eat today and repay later, but he cannot borrow more than \(m\) times what his house will fetch, discounted. When the constraint binds, a house is worth more to him than to a saver: it is a place to live, a resale value, and a licence to borrow (\(\mu m q_{t+1}\)).”*

**Budgets and clearing.** 

\[c^s_t+q_t(h^s_t-h^s_{t-1})+b_t=w^s_tL^s_t+R_{t-1}b_{t-1},\\
c^b_t+q_t(h^b_t-h^b_{t-1})+R_{t-1}b_{t-1}=b_t+w^b_tL^b_t,\qquad h^s_t+h^b_t=1,\]

 read as: *“each household spends its wage and its loans, repayments, and house purchases; savers’ loans are borrowers’ debts.”* Production is \(Y_t=A_t(L^s_t)^{\mu_w}(L^b_t)^{1-\mu_w}\) with wages equal to marginal products (\(\mu_w=0.64\) is the savers’ share), and labour supply is \(\chi^iL_i^{\varphi}=w^i/c^i\). The two budgets and the market for housing imply the resource constraint \(Y=c^s+c^b\), which is *not* imposed in the model; the checks below show that it holds.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** Housing supply is fixed, so the whole fall in demand shows up in the price (a model with construction would show both). There are no prices, no money and no interest-rate policy. The collateral constraint always binds, so the model cannot say what happens when it stops binding. Borrowers cannot default: debt is always repaid. The loan-to-value limit \(m\) is constant, so it cannot be changed by a shock (a shock to \(m\) is the natural next experiment). And the two groups differ in only one way, patience, so every difference in their responses comes from that and from the constraint.

</div>



## The count

| Owner                                                                       | Equations                                                   | Number |
|:----------------------------------------------------------------------------|:------------------------------------------------------------|-------:|
| Savers                                                                      | Euler; housing demand; labour supply; budget                |      4 |
| Borrowers                                                                   | Euler (with \(\mu\)); housing demand; labour supply; budget |      4 |
| Bank                                                                        | collateral constraint                                       |      1 |
| Firms                                                                       | production; two wage equations                              |      3 |
| Market clearing                                                             | housing stock                                               |      1 |
| Shocks                                                                      | \(\log A\) and \(A\); \(\log j\) and \(j\)                  |      4 |
| Total equations                                                             |                                                             |     17 |
| Unknowns: \(c^s,c^b,L^s,L^b,Y,w^s,w^b,q,h^s,h^b,b,R,\mu,\log A,A,\log j,j\) |                                                             |     17 |

The resource constraint is the redundant equation (Walras’ law): with it the system would have 18 equations for 17 unknowns.

## Calibration

| Parameter           | Value      | Meaning (all values illustrative, not estimates)          |
|:--------------------|:-----------|:----------------------------------------------------------|
| \(\beta,\ \beta^b\) | 0.99, 0.97 | savers’ and borrowers’ discount factors                   |
| \(\mu_w,\ \varphi\) | 0.64, 1    | savers’ share of the wage bill; inverse Frisch elasticity |
| \(m\)               | 0.55       | loan-to-value limit; compared with 0, 0.3 and 0.8 below   |
| \(j\)               | 0.15       | weight of housing in utility (a free choice)              |
| \(\chi^s,\chi^b\)   | *implied*  | labour weights, so that hours are \(1/3\) for both types  |
| \(\rho_A,\ \rho_j\) | 0.9, 0.9   | persistence of the two shocks                             |

Given these, the steady state implies a house price of 4.18, a borrower housing share of 0.217, loans of 0.494, debt of 0.37 annual outputs and housing worth 3.14 annual outputs. Borrowers consume 0.53 of what savers do. These are consequences of the illustrative choices, not targets.

## The Dynare file

```matlab
// housing.mod -- savers, borrowers and a fixed stock of housing (collateral-constraint model, Iacoviello type, real version).
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
var cs cb Ls Lb Y ws wb q hs hb b R mu lA A ljv jt;
varexo e_a e_j;
parameters beta betab muw phi m jbar chis chib rho_a rho_j;
beta = 0.99;  betab = 0.97;   // savers are patient, borrowers are less so (illustrative)
muw  = 0.64;                  // share of the wage bill paid to savers
phi  = 1;                     // inverse Frisch elasticity
m    = 0.55;                  // loan-to-value ratio on next period's house value
jbar = 0.15;                  // weight of housing in utility, both types
chis = 1; chib = 1;           // set by the steady-state file so that hours are 1/3
rho_a = 0.9; rho_j = 0.9;
model;
  1/cs = beta*R/cs(+1);                                                  // savers' Euler equation
  q/cs = jt/hs + beta*q(+1)/cs(+1);                                      // savers' demand for housing
  chis*Ls^phi = ws/cs;                                                   // savers' labour supply
  chib*Lb^phi = wb/cb;                                                   // borrowers' labour supply
  Y = A*Ls^muw*Lb^(1-muw);                                               // production
  ws = muw*Y/Ls;                                                         // wages
  wb = (1-muw)*Y/Lb;
  cs + q*(hs-hs(-1)) + b = ws*Ls + R(-1)*b(-1);                          // savers' budget
  cb + q*(hb-hb(-1)) + R(-1)*b(-1) = b + wb*Lb;                          // borrowers' budget
  1/cb = R*(mu + betab/cb(+1));                                          // borrowers' Euler equation with multiplier mu
  q/cb = jt/hb + betab*q(+1)/cb(+1) + mu*m*q(+1);                        // borrowers' demand for housing
  b = m*q(+1)*hb/R;                                                      // collateral constraint (binding)
  hs + hb = 1;                                                           // fixed housing stock
  lA = rho_a*lA(-1) + e_a;  A = exp(lA);
  ljv = rho_j*ljv(-1) + e_j;  jt = jbar*exp(ljv);
end;
shocks;
  var e_a; stderr 0.01;
  var e_j; stderr 0.10;       // a 10% change in the weight of housing in utility (read the responses with the sign you need)
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
```

The steady state is not written in the `.mod` file. Two of its unknowns (\(q\) and \(h^b\)) solve two equations that are nonlinear in each other, so the file `housing_steadystate.m` solves them numerically; Dynare calls it before everything else. (A first attempt failed because Dynare 6.0 passes four arguments to such a file, not two: the real message is in Appendix D.)

```text
Residuals of the static equations:
Equation number  1: 1   :       0.000000
Equation number  2: 2   :       0.000000
Equation number  3: 3   :       0.000000
Equation number  4: 4   :       0.000000
Equation number  5: Y   :       0.000000
Equation number  6: ws  :       0.000000
Equation number  7: wb  :       0.000000
Equation number  8: 8   :       0.000000
Equation number  9: 9   :       0.000000
Equation number 10: 10  :       0.000000
Equation number 11: 11  :       0.000000
Equation number 12: b   :       0.000000
Equation number 13: 13  :       0.000000
Equation number 14: lA  :       0.000000
Equation number 15: A   :       0.000000
Equation number 16: ljv :       0.000000
Equation number 17: jt  :       0.000000
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
       1.299e-15       -1.299e-15                0
       9.702e-08        1.201e-14        9.702e-08
       9.702e-08        1.201e-14       -9.702e-08
             0.9              0.9                0
             0.9              0.9                0
          0.9187           0.9187                0
           1.011            1.011                0
           1.117            1.117                0
       1.358e+18        1.358e+18                0

There are 3 eigenvalue(s) larger than 1 in modulus for 3 forward-looking variable(s)
The rank condition is verified.
```

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                     | What it tests                                                                                                                            | Result                 |
|:--------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------|:-----------------------|
| Own solver                | independent generalised-eigenvalue solver on the hand-linearised file versus Dynare on that file; all variables, 40 quarters, two shocks | max diff 5.0e-12       |
| Second derivation         | hand-linearised model in Dynare versus the nonlinear model at first order (log-deviations)                                               | max diff 6.6e-12       |
| Nesting                   | \(m=0\) versus a separate model with no loans and no multiplier; ten variables                                                           | max diff 1.0e-14       |
| Resource constraint       | \(Y-c^s-c^b\) along the IRFs; the constraint is *not* imposed in the model                                                               | max 1.0e-12            |
| Nonlinear path, 1% shock  | perfect foresight versus first order: \(q\), \(c^b\), \(c^s\), \(Y\) (max gap, pp)                                                       | 0.00, 0.00, 0.00, 0.00 |
| Nonlinear path, 10% shock | same                                                                                                                                     | 0.03, 0.00, 0.00, 0.00 |
| Grid                      | “constraint binds iff \(\beta^b<\beta\)”: sign of \(\mu\) at 9 values of \(\beta^b\) from 0.90 to 1.00                                   | consistent: yes        |

The checks do different work. The *second derivation* logs-linearises the model by hand (`housing_lin.mod`), with its steady-state ratios computed in Python rather than by the Octave file, and compares it with Dynare’s first-order solution of the nonlinear model. The *own solver* then solves the hand-linearised file without any Dynare code. The *nesting* test sets \(m=0\), which should reduce the model to one with no borrowing at all, written separately (`housing_nd.mod`). The *resource constraint* is an equation the model never uses, so a mistake in either budget would show up there. And the *grid* tests the claim that the constraint matters only when the borrower is less patient than the saver: at \(\beta^b=\beta\) the multiplier is 0.000, and for each of the nine values tried its sign is the one the claim predicts. Nine values are a check, not a proof; the algebra in the steady-state conditions (\(\mu=\frac1{c^b}(\beta-\beta^b)\) when \(R=1/\beta\)) is what proves it.

## Reading the output

![Responses to a 10% fall in the taste for housing, in per cent, for three loan-to-value limits. The shock in Dynare is a 10% rise, and responses are shown with the sign reversed (exact at first order). Dynare 6.0.](../figs/ch17_hs_irf.png)

| Impact response to a 10% fall in housing demand (per cent) |    \(m=0\) |  \(m=0.3\) | \(m=0.55\) |  \(m=0.8\) |
|:-----------------------------------------------------------|-----------:|-----------:|-----------:|-----------:|
| House price \(q\)                                          |  \(-1.20\) |  \(-1.20\) |  \(-1.18\) |  \(-1.02\) |
| Borrowers’ consumption \(c^b\)                             |  \(+0.68\) |  \(+0.55\) |  \(+0.36\) |  \(-0.07\) |
| Savers’ consumption \(c^s\)                                |  \(-0.36\) |  \(-0.30\) |  \(-0.20\) |  \(+0.04\) |
| Borrowers’ housing \(h^b\)                                 |  \(-0.09\) |  \(-0.53\) |  \(-1.40\) |  \(-3.82\) |
| Output \(Y\)                                               | \(-0.000\) | \(-0.003\) | \(-0.004\) | \(+0.002\) |
| Borrowing \(b\)                                            |          – |  \(-0.79\) |  \(-2.48\) |  \(-7.60\) |



<div class="remark" markdown="1">

**Read this first**

**A fall in the taste for housing does not hurt borrowers’ consumption.** With \(m=0.55\) the house price falls by \(-1.18\)% on impact, borrowers’ housing by \(-1.40\)% and borrowing by \(-2.48\)%, but borrowers’ consumption *rises* by \(+0.36\)%: they have been given a reason to want less housing, and housing is paid for with consumption. Savers’ consumption falls by \(-0.20\)%. The price effect is small, probably because a house is a claim on a long stream of future housing services, and a shock that fades with persistence \(0.9\) changes that stream by little; I did not isolate this. Only at \(m=0.8\) does the sign of borrowers’ consumption flip (\(-0.07\)%). So **this shock does not answer the question that the story box asks**; it is a taste shock, not a loss of wealth.

**The productivity shock does.** A 1% fall in productivity lowers output by \(-1.00\)% on impact in every version, but the burden is divided differently. With no borrowing (\(m=0\)) borrowers’ consumption falls by \(-1.04\)% and savers’ by \(-0.98\)%; with \(m=0.55\), \(-1.26\)% and \(-0.86\)%; with \(m=0.8\), \(-1.58\)% and \(-0.67\)%. The house price falls by \(-0.91\)%, \(-0.89\)% and \(-0.77\)%. Dividing borrowers’ consumption by the house price gives \(-1.04\)/\(-0.91\) for \(m=0\) against \(-1.58\)/\(-0.77\) for \(m=0.8\): the higher the loan-to-value limit, the more a given fall in house prices is accompanied by a fall in borrowers’ consumption, and the less is accompanied in savers’. All these are impact responses for one shock and one parameter set. I have not computed the paths over time for the productivity shock, nor the welfare of either group.

**What the loan-to-value limit changes.** At \(m=0\) borrowers hold \(-0.09\)% less housing in response to the taste shock, because they cannot finance it; at \(m=0.8\) they hold \(-3.82\)% less. Borrowing is more elastic, not less, when the limit is higher.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We follow Iacoviello (2005) in modelling two household types and a collateral constraint tied to next period’s house value, in a real economy with a fixed housing stock. Under illustrative parameters, a 1% fall in productivity lowers borrowers’ consumption by \(-1.26\)% and savers’ consumption by \(-0.86\)% on impact with a loan-to-value limit of 0.55, against \(-1.04\)% and \(-0.98\)% without borrowing. The difference is the consequence of the constraint. A fall in the taste for housing, by contrast, raises borrowers’ consumption (\(+0.36\)%) at that limit. We have not computed the dynamics of the productivity response or welfare, and the model has no housing supply.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A mistyped parameter.** Writing `chib_` in the labour-supply equation:

```text
ERROR: v_brk_16.mod: line 17, cols 3-7: Unknown symbol: chib_
ERRMSG: Dynare: preprocessing failed
```

**2. A missing equation.** Deleting the housing-market clearing condition:

```text
ERROR: There are 16 equations but 17 endogenous variables!
ERRMSG: Dynare: preprocessing failed
```

**3. A zero taste for housing (\(j=0\)).** The steady state is degenerate and the failure appears only in the eigenvalue step:

```text
STEADY-STATE RESULTS:
ERRMSG: The generalized Schur (QZ) decomposition failed. For more information, see the documentation for Lapack function dgges: info=30, n=9. You can also run model_diagnostics to get more information on what may cause this problem.
```

Dynare calls the steady-state file without complaint here; the message comes from a later stage and does not mention housing. Look at the steady state first.

**4. A loan-to-value limit of 3.** The steady-state file cannot find an equilibrium:

```text
ERRMSG: The steadystate file did not compute the steady state
```

**5. A missing semicolon.**

```text
ERROR: v_brk_20.mod: line 27, col 28: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

**6. A timing slip in the borrower’s debt service.** Writing \(R_t\) instead of \(R_{t-1}\) in the borrower’s budget only. The savers’ budget still uses \(R_{t-1}\), so the two budgets no longer add up to the resource constraint. The model has no stable solution (I did not trace which step of the algebra fails):

```text
STEADY-STATE RESULTS:
There are 4 eigenvalue(s) larger than 1 in modulus for 3 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: no stable equilibrium.
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and pass the Blanchard–Kahn test**

**Silent error 1: an impatient saver.** Setting \(\beta^b=1\), more patient than the saver (\(\beta=0.99\)). The model solves and passes. But the multiplier is negative (\(-0.096\) in steady state): the borrower would *want* to be a lender, and the constraint is being imposed the wrong way round. The effect is large: borrowers’ consumption responds to the taste shock by \(-0.37\)% instead of \(+0.36\)%, and savers’ by \(+0.22\)% instead of \(-0.20\)%; both signs flip. A multiplier with the wrong sign is the kind of thing you only see if you print the steady state.

**Silent error 2: collateral valued at today’s price.** Writing \(b_t=mq_th^b_t/R_t\) instead of \(m\mathbb{E}_tq_{t+1}h^b_t/R_t\) in the constraint, but leaving the first-order conditions as they are. The first-order conditions now belong to a different constraint. The model solves and the responses are close: house price \(-1.17\)% against \(-1.18\)% for the taste shock, borrowers’ consumption \(+0.35\)% against \(+0.36\)%, and for the productivity shock \(-1.27\)% against \(-1.26\)%. The largest gap between this variant and the correct model, over six variables and both shocks, is 0.26 percentage points. Here the damage is small, and it is only the comparison with the hand-linearised version of the correct model, where the match is 6.6e-12, that exposes the mistake.

**Silent error 3: the multiplier term at today’s price.** Writing \(\mu_t m q_t\) instead of \(\mu_t m \mathbb{E}_tq_{t+1}\) in the borrower’s housing condition. The largest gap is 0.01 percentage points, which is invisible in any figure. A model can contain a wrong equation and give the same story; only the second derivation catches it.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Does your constraint actually bind in the data?”* It binds here by assumption, and the check on the grid says it does so exactly when \(\beta^b<\beta\). In the data the question is open, and a paper should say how it is supported.

2.  *“House prices in the data move by much more than a few per cent in response to shocks of this kind.”* In this model they do not (\(-1.18\)% for a 10% taste shock, \(-0.89\)% for a 1% productivity shock). Housing supply is fixed, and the price is a present value. Papers in this tradition add other ingredients to get larger movements, and I have not tested which.

3.  *“Why is the loan-to-value limit constant?”* Because the point is to isolate the constraint. The comparison across limits shows what a change in \(m\) does to the transmission, but not what an unexpected change would do.

4.  *“What about default?”* There is none; the debt is risk-free. Lecture 16 had banks that could be in trouble; here the borrower never is.

5.  *“Your calibration of \(\beta^b\) and \(m\) is arbitrary.”* Both are illustrative. A paper should report how the answers change across a range (this lecture gives three values of \(m\)), and should estimate or cite them.

</div>





<div class="remark" markdown="1">

**Story: What the bank would do**

Ayesha brings her figure to Mr. Karim for the second time. He reads the line for borrowers’ consumption under a productivity fall, and the line for savers.

“The one who borrowed feels it more,” he says. “Yes. That is our experience.” He pauses, and the sympathy shows in his face. “But I would not say it is because of the house. It is because he has nothing else. The man with a boat and a house and a brother in the city feels less.”

She writes: *the model has one reason, and the world has more*. Then, underneath, because it is the only way she knows to be fair to what he said: *ask who is left with nothing else.*

</div>





<div class="remark" markdown="1">

**Level up**

So far the only government in the course is the Governor, who sets an interest rate. Lecture 18 adds one that taxes and spends. **Predict:** if the government spends one more taka and pays for it with a lump-sum tax on the same household, does output rise? What does it depend on, and what would change if some households live hand to mouth?

</div>

## Problem set
1. Explain why the borrower's collateral constraint binds in the steady state if and only if \(\beta^b<\beta\), and what the multiplier \(\mu\) measures.
2. A 10% fall in the taste for housing lowers the house price by about 1.2% for all \(m\le0.55\), but borrowers' consumption responds by \(+0.68\%\) at \(m=0\) and \(-0.07\%\) at \(m=0.8\). Explain.
3. The table reports output changes of \(-0.000\) to \(-0.004\%\) after the housing-demand shock. Why does a shock that moves house prices and the distribution of consumption leave output almost unchanged in this model?
4. Borrowing falls by 7.60% at \(m=0.8\) against 0.79% at \(m=0.3\). Explain how the loan-to-value limit amplifies the response of debt.
5. The lecture checks that the resource constraint \(Y-c^s-c^b\) is satisfied even though the constraint is not imposed in the model. Why is that a useful check?

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** If borrowers are more impatient than savers (\(\beta^b<\beta\)), at the interest rate that makes savers indifferent borrowers would like to borrow more than they are allowed to, so the constraint binds. The multiplier \(\mu\) measures the value to the borrower of one more unit of borrowing capacity; it is positive when the constraint binds. The lecture's grid over \(\beta^b\in[0.90,1.00]\) confirms the sign pattern.

**2.** A fall in demand for housing lowers the house price and, with it, the borrower's collateral value. At low \(m\), borrowers have little debt and gain from cheaper housing services, so consumption rises (\(+0.68\%\)); at high \(m\), the collateral effect dominates, borrowing must shrink and consumption falls (\(-0.07\%\)).

**3.** Housing is in fixed supply and the shock reallocates it between agents, but production does not use housing in this model, so aggregate output moves only through the composition of hours; the redistribution shows up in the consumption and borrowing rows of the table, not in output.

**4.** The collateral constraint \(b_t\le m\,\mathbb{E}_t(q_{t+1}h_t)/R_t\) ties debt to the value of housing, so a fall in the house price reduces debt capacity in proportion to \(m\); with a higher \(m\) debt is a larger multiple of house value, and the percentage fall in debt is larger (\(-7.60\%\) at \(m=0.8\)).

**5.** If the market-clearing condition for goods is left out of the model, it must hold as a consequence of the other equations (Walras's law); an error in a budget constraint would show up as a violation. The lecture reports a maximum violation of \(1.0\times10^{-12}\).
</details>

## Computational lab

### Lab 17.1 — Collateral constraints

*Software:* MATLAB or Octave with Dynare 6. Files `housing.mod` and `housing_steadystate.m` (external steady state).

1. Run `housing.mod` for \(m=0,0.3,0.55,0.8\) and report the impact responses to a 10% fall in housing demand.
2. Check that the resource constraint holds along the IRFs.
3. At \(m=0\), compare with `housing_nd.mod` (no loans, no multiplier) and verify that the impulse responses coincide.

*Starter*

```matlab
% the external steady state file housing_steadystate.m must sit next to housing.mod
dynare housing noclearall
% TODO: record q, cb, cs, hb, Y, b on impact (oo_.irfs.<var>_e_j(1)) for m = 0, 0.3, 0.55, 0.8
% TODO: max(abs(oo_.irfs.Y_e_j - ...)) as the resource-constraint check (the file does not impose it)
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Impact response to a 10% fall in housing demand (per cent), Lecture 17:

| | \(m=0\) | \(m=0.3\) | \(m=0.55\) | \(m=0.8\) |
|---|---:|---:|---:|---:|
| House price \(q\) | −1.20 | −1.20 | −1.18 | −1.02 |
| Borrowers' consumption \(c^b\) | +0.68 | +0.55 | +0.36 | −0.07 |
| Savers' consumption \(c^s\) | −0.36 | −0.30 | −0.20 | +0.04 |
| Borrowers' housing \(h^b\) | −0.09 | −0.53 | −1.40 | −3.82 |
| Output \(Y\) | −0.000 | −0.003 | −0.004 | +0.002 |
| Borrowing \(b\) | – | −0.79 | −2.48 | −7.60 |

The lecture's checks give a maximum difference of \(5.0\times10^{-12}\) against an independent solver, \(1.0\times10^{-14}\) for the nesting at \(m=0\), and \(1.0\times10^{-12}\) for the resource constraint. All values are from an illustrative calibration (\(\beta=0.99\), \(\beta^b=0.97\)), not estimates.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 17, *Houses*, in *From Decision to Dynamics* (PDF, page 112)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=112) · [Part V, Frictions and Sectors](../../../dsge-book/index.html#part-V)

**Dynare models:** [`housing.mod`](../code/dynare/housing.mod) · [`housing_lin.mod`](../code/dynare/housing_lin.mod) · [`housing_nd.mod`](../code/dynare/housing_nd.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch17.py`](../code/scripts/an_ch17.py) · [`gen_ch17_lin.py`](../code/scripts/gen_ch17_lin.py) · [`run_ch17.m`](../code/scripts/run_ch17.m)

</div>

## Further reading
- Iacoviello, M. (2005), "House Prices, Borrowing Constraints, and Monetary Policy in the Business Cycle," *American Economic Review*.
- Kiyotaki, N. and J. Moore (1997), "Credit Cycles," *Journal of Political Economy*.
- Mian, A. and A. Sufi (2014), *House of Debt*, University of Chicago Press.
- Justiniano, A., G. Primiceri and A. Tambalotti (2015), "Household Leveraging and Deleveraging," *Review of Economic Dynamics*.
