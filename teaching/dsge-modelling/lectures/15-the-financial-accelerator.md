# Lecture 15 — The Financial Accelerator

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Describe the entrepreneur, the lender and the external finance premium that rises with leverage, and write the net-worth equation with a share \(\omega\) of debt in foreign currency.
- Count 21 equations against 21 unknowns and read the checks (independent solver, nesting tests) that stand behind a result.
- Explain how a balance-sheet effect changes the response of output, investment and net worth to a currency fall, and find the share of foreign-currency debt at which the output gain disappears.
- Say what is calibrated by assumption in this lecture and why the conclusions are illustrative.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If a currency falls and firms owe money in foreign currency, is the fall still good for output? More generally, does the way firms finance their investment make a shock larger?\
**Model:** Small open economy with capital, sticky prices and an external finance premium that depends on firms’ leverage (a model of the Bernanke–Gertler–Gilchrist type), plus a share \(\omega\) of firm debt owed in foreign currency.\
**Data:** none; calibration only, all values illustrative. **Software:** Dynare (`fa_bgg.mod`, `fa_base.mod`), checked with an independent Python solver.\
**Verified in this lecture:** every number below comes from the runs in `results/`. See the table of checks.

</div>





<div class="remark" markdown="1">

**Story: The boat on the Mainland’s money**

Rafi’s father has bought a new boat. He paid for part of it from twenty years of savings, and the rest he borrowed from a bank on the Mainland. The loan is written in Mainland money, because that is the only kind the bank will lend.

When the island’s currency fell last year, he was both pleased and frightened. Pleased, because the Mainland buyers paid more of their money for the same fish, and the fish sold well. Frightened, because on the day the currency fell his debt, counted in island money, was suddenly larger. “The loan did not change,” he says, and his voice cracks a little. “But I did. I am poorer than I was on Monday.”

Ayesha writes his sentence on a page of her notebook and underlines it. It is the sentence that her supervisor asked for, and it is also the question she was given at the end of Lecture 14: *if firms owe foreign currency, is a fall of the currency still expansionary?*

</div>



## Meet the entrepreneur and the lender

Lecture 14’s island had households, bakers and a central bank, but no one who builds a boat. Three new characters arrive.

**The capital producer** turns the island’s goods into new boats and sells them at a price \(q_t\). Building quickly is costly: the faster the island invests, the dearer a boat becomes. This is the investment adjustment cost of Lecture 6.

**The entrepreneur** (Rafi’s father) owns boats and rents them to the bakers’ fishing fleet. To buy a boat he puts in his own net worth \(n_t\) and borrows the rest. His problem is that he can always claim, truthfully or not, that the season was bad.

**The lender** cannot see how good the season was without paying to check. So the lender asks for a higher rate whenever the entrepreneur has put in little of his own money: if he has little to lose, he has little reason to be honest, and checking is expensive. This gives the course’s key idea in one sentence: *the more an entrepreneur borrows relative to what he owns, the more he pays for each extra unit borrowed.* The extra cost over the safe rate is called the **external finance premium**.

Bernanke, Gertler and Gilchrist (1999) derive this relationship from a contract between a lender and entrepreneurs whose outcomes only the entrepreneur observes without cost. In this course we use the linearised result, which is all the model needs: the premium rises with leverage, with an elasticity \(\chi\).

## The problem written out, and read back

Everything is in percentage deviations from the steady state, as in Lectures 12 to 14. Let \(k_t\) be capital installed at the end of period \(t\), \(q_t\) its price, \(n_t\) the entrepreneurs’ net worth and \(r^k_t\) the realised return on capital.

**The entrepreneur’s return and the lender’s price of credit.** Capital pays its marginal product (adjusted for the bakers’ markup) and keeps its resale value: 

\[r^k_t=\zeta\,(mc_t+y_t-k_{t-1})+(1-\zeta)\,q_t-q_{t-1},\]

 read as: *“the return on a boat this period is what the fleet earns with it, plus what the boat is now worth, minus what it cost last period.”* The lender breaks even in expectation, so the expected return on capital equals the safe real rate plus the premium, 

\[\mathbb{E}_t\,r^k_{t+1}=r^H_t+fp_t,\qquad fp_t=\chi\,(q_t+k_t-n_t),\]

 read as: *“the entrepreneur expects to earn the safe rate plus a premium, and the premium is larger when the value of the boats he owns is large relative to his own money.”*

**Net worth, and the foreign-currency twist.** An entrepreneur’s money next period is what his boats earned this period, minus what he owes. With a leverage ratio \(\ell=K/N\), 

\[n_t=\ell\,r^k_t-(\ell-1)\,(fp_{t-1}+r^H_{t-1})+n_{t-1}-(\ell-1)\,\omega\,\bigl(s_t-\mathbb{E}_{t-1}s_t\bigr),\]

 read as: *“his net worth rises when his boats earn more than lenders expected, falls when the safe rate or premium he agreed was high, and falls when a share \(\omega\) of his debt is in foreign currency and the currency fell by more than expected.”* Here \(s_t\) is the terms of trade of Lecture 14: when the currency falls, \(s_t\) rises, and a debt owed in foreign money is worth more island goods. The last term is Rafi’s father’s sentence, written in algebra.

**What stays from Lecture 14.** The household’s Euler equation and labour supply, the bakers’ Phillips curve, uncovered interest parity with a premium on the country’s net foreign debt (\(\psi_b=0.01\)), the terms of trade, the net foreign assets and the Taylor rule are as before. Production now uses capital (\(y_t=a_t+\alpha_k k_{t-1}+(1-\alpha_k)l_t\)). Demand for the island’s goods is consumption of home goods plus investment plus exports: 

\[y_t=(1-\alpha)\,c_y\,(c_t+\alpha s_t)+\iota\, inv_t+\alpha\,c_y\,\eta\, s_t,\]

 read as: *“the island’s output is bought by its households, by the boat builders, and by the Mainland.”* Here \(c_y\) and \(\iota\) are the consumption and investment shares of output, computed from the steady state in the `.mod` file.



<div class="remark" markdown="1">

**Read this first**

**Simplifications to keep in mind.** Exiting entrepreneurs hand their wealth back to the household (a “family” assumption), so entrepreneurs’ consumption does not appear in demand. Monitoring costs are not subtracted from output. The revaluation of foreign-currency loans moves entrepreneurs’ net worth but is *not* added to the country’s net foreign assets, so the model does not keep track of who holds the loans. None of these changes the mechanism, but each is a blind spot.

</div>



## The count

| Owner                                                                            | Equations                                                                                            | Number |
|:---------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------|-------:|
| Household                                                                        | Euler equation; labour supply                                                                        |      2 |
| Bakers (firms)                                                                   | production; labour demand; Phillips curve                                                            |      3 |
| Capital producer                                                                 | capital accumulation; price of capital                                                               |      2 |
| Entrepreneur and lender                                                          | return on capital; premium; break-even condition; net worth; real rate; helper \(\mathbb{E}s_{t+1}\) |      6 |
| Open economy                                                                     | interest parity; terms of trade; net foreign assets                                                  |      3 |
| Market clearing                                                                  | demand for the island’s goods                                                                        |      1 |
| Central bank                                                                     | Taylor rule                                                                                          |      1 |
| Shocks (AR(1))                                                                   | technology, premium, monetary                                                                        |      3 |
| Total equations                                                                  |                                                                                                      |     21 |
| Unknowns: \(c,l,w,y,mc,\pi_H,i,e,s,b,k,inv,q,r^k,fp,n,r^H,\mathbb{E}s,a,\xi,mp\) |                                                                                                      |     21 |

## Calibration

| Parameter                           | Value             | Meaning (all values are illustrative, not estimates)                        |
|:------------------------------------|:------------------|:----------------------------------------------------------------------------|
| \(\beta,\ \alpha,\ \eta,\ \varphi\) | 0.99, 0.4, 1.5, 1 | discount factor; import share; export elasticity; inverse Frisch elasticity |
| \(\alpha_k,\ \delta,\ \psi_I\)      | 0.33, 0.025, 0.25 | capital share; depreciation; investment adjustment cost                     |
| \(\theta,\ \phi_\pi,\ \phi_y\)      | 0.75, 1.5, 0.125  | Calvo parameter; Taylor rule coefficients                                   |
| \(\chi\)                            | 0.05              | elasticity of the premium to leverage                                       |
| \(\bar s\)                          | 1.005             | steady-state gross premium (about 2% a year)                                |
| \(\ell\)                            | 2                 | steady-state leverage \(K/N\)                                               |
| \(\omega\)                          | 0, 0.5, 1         | share of firm debt owed in foreign currency (the experiment)                |
| \(\psi_b\)                          | 0.01              | premium on the country’s net foreign debt                                   |
| \(\rho_a,\ \rho_\xi,\ \rho_m\)      | 0.9, 0.8, 0.5     | persistence of the three shocks                                             |

The steady-state constants (\(R\), the return on capital, the capital–output ratio, the investment share) are computed from these values inside the `.mod` file, so there is a single source of numbers. The shocks are a 1% technology shock, a premium shock that raises the cost of capital flows by one percentage point a year, and a monetary shock of one percentage point a year.

## The Dynare file

```matlab
// fa_bgg.mod -- small open economy with a financial accelerator (BGG type) and foreign-currency debt
// Linear model, quarterly, deviations from steady state. All parameters illustrative.
var c l w y mc pih i e tot b k inv q rk fp n rH etot a xi mp;
varexo e_a e_xi e_m;
parameters beta alpha etax phi ak delta psiI psib chi sbar eps theta kappa phi_pi phi_y
           rho_a rho_xi rho_m omega ell R Rk rkss mcss KY iota cy zeta;

beta  = 0.99;   alpha = 0.4;    etax = 1.5;   phi = 1;     // discount, import share, export elasticity, inverse Frisch
ak    = 0.33;   delta = 0.025;  psiI = 0.25;               // capital share, depreciation, investment adjustment
psib  = 0.01;                                              // premium on the country's net foreign debt (Ch. 14)
chi   = 0.05;                                              // elasticity of the external finance premium to leverage
sbar  = 1.005;                                             // steady-state gross premium (quarterly, = 2% a year)
eps   = 6;      theta = 0.75;                              // elasticity of substitution, Calvo
kappa = (1-theta)*(1-beta*theta)/theta;
phi_pi = 1.5;   phi_y = 0.125;
rho_a = 0.9;    rho_xi = 0.8;   rho_m = 0.5;
omega = 0;                                                 // share of firm debt owed in foreign currency
ell   = 2;                                                 // leverage K/N (steady state)
// steady-state constants
R     = 1/beta;
Rk    = sbar*R;                                            // gross return on capital
rkss  = Rk - (1-delta);                                    // marginal product of capital times markup term
mcss  = (eps-1)/eps;
KY    = ak*mcss/rkss;                                      // capital-output ratio (quarterly output)
iota  = delta*KY;                                          // investment share of output
cy    = 1 - iota;                                          // consumption share of output
zeta  = rkss/Rk;

model(linear);
  c   = c(+1) - (i - pih(+1) - alpha*(tot(+1)-tot));                  // Euler equation (CPI real rate)
  w   = c + phi*l + alpha*tot;                                        // labour supply
  y   = a + ak*k(-1) + (1-ak)*l;                                      // production
  w   = mc + y - l;                                                   // labour demand
  pih = beta*pih(+1) + kappa*mc;                                      // Phillips curve
  i   = e(+1) - e - psib*b + xi;                                      // UIP with debt premium
  tot = tot(-1) + e - e(-1) - pih;                                    // terms of trade
  y   = (1-alpha)*cy*(c + alpha*tot) + iota*inv + alpha*cy*etax*tot; // demand for home goods
  b   = b(-1)/beta + alpha*cy*(etax*tot - c - alpha*tot);            // net foreign assets
  k   = (1-delta)*k(-1) + delta*inv;                                  // capital accumulation
  q   = psiI*(inv - k(-1));                                           // price of capital
  rk  = zeta*(mc + y - k(-1)) + (1-zeta)*q - q(-1);                   // ex-post return on capital
  fp  = chi*(q + k - n);                                              // external finance premium
  rk(+1) = rH + fp;                                                   // lenders break even in expectation
  rH  = i - pih(+1);                                                  // real rate in home goods
  n   = ell*rk - (ell-1)*(fp(-1)+rH(-1)) + n(-1) - (ell-1)*omega*(tot - etot(-1)); // entrepreneurs' net worth
  etot = tot(+1);                                                     // helper: expected terms of trade
  a   = rho_a*a(-1) + e_a;
  xi  = rho_xi*xi(-1) + e_xi;
  i   = phi_pi*pih + phi_y*y + mp;                                    // Taylor rule
  mp  = rho_m*mp(-1) + e_m;
end;

shocks;
  var e_a;  stderr 0.01;      // 1% technology shock
  var e_xi; stderr 0.0025;    // premium shock: 1 pp a year
  var e_m;  stderr 0.0025;    // monetary shock: 1 pp a year
end;

check;
stoch_simul(order=1, irf=40, nograph);
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
               0                0                0
       9.402e-17        9.402e-17                0
       1.092e-16        1.092e-16                0
       2.787e-16        2.787e-16                0
       3.226e-16        3.226e-16                0
             0.5              0.5                0
             0.8              0.8                0
             0.9              0.9                0
          0.9358           0.9358                0
          0.9537           0.9537                0
           0.983            0.983                0
               1                1                0
           1.074            1.074                0
           1.104            1.104                0
           1.293            1.245           0.3474
           1.293            1.245          -0.3474
       2.134e+50       -2.134e+50                0

There are 5 eigenvalue(s) larger than 1 in modulus for 5 forward-looking variable(s)
The rank condition is verified.
```

Five eigenvalues lie outside the unit circle for five forward-looking variables: the rank condition holds, so the model has a unique stable solution. (Dynare counts \(s_{t+1}\), \(\pi_{t+1}\), \(c_{t+1}\), \(e_{t+1}\) and \(r^k_{t+1}\) as the five.) The last eigenvalue, of the order of \(10^{50}\), stands for infinity: it belongs to a static variable. One eigenvalue is 0.983: a slow root that I have not traced to a single variable.

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                      | What it tests                                                                                                                             | Largest difference |
|:---------------------------|:------------------------------------------------------------------------------------------------------------------------------------------|-------------------:|
| Independent solver         | impulse responses from my own Python solver (generalised eigenvalues, no Dynare code) against Dynare, 21 variables, 3 shocks, 40 quarters |            4.7e-12 |
| Same, no-accelerator model | the same test for `fa_base.mod`                                                                                                           |            4.9e-12 |
| Nesting test               | \(\chi=0\) against the model without an accelerator, all common variables                                                                 |            1.0e-12 |
| Nesting test with FX debt  | \(\chi=0\) and \(\omega=1\): foreign-currency debt cannot matter if the premium does not depend on net worth                              |            1.0e-12 |

The two solvers use different algorithms and agree to about twelve digits, so a coding slip in one of them is very unlikely to be shared by the other. The nesting tests say that the accelerator is the *only* difference between the two models, which is what a nesting test should say.

## Reading the output

![Responses to a premium shock (top) and a technology shock (bottom), in per cent. The dashed line is the economy without an accelerator; the coloured lines have an accelerator and a share \(\omega\) of firm debt in foreign currency. Dynare 6.0.](../figs/ch15_fa_irf.png)

| Impact response              | No accelerator | \(\omega=0\) | \(\omega=0.5\) | \(\omega=1\) |
|:-----------------------------|---------------:|-------------:|---------------:|-------------:|
| Nominal depreciation (%)     |      \(+0.76\) |    \(+0.77\) |      \(+0.85\) |    \(+0.95\) |
| Terms of trade (%)           |      \(+0.71\) |    \(+0.72\) |      \(+0.80\) |    \(+0.90\) |
| Output (%)                   |      \(+0.15\) |    \(+0.14\) |      \(+0.09\) |    \(+0.02\) |
| Investment (%)               |      \(-0.62\) |    \(-0.72\) |      \(-1.52\) |    \(-2.52\) |
| Entrepreneurs’ net worth (%) |              – |    \(-0.33\) |      \(-1.12\) |    \(-2.11\) |
| Consumption (%)              |      \(-0.48\) |    \(-0.47\) |      \(-0.42\) |    \(-0.35\) |

The depreciation is the whole point of the question, so read the first row first. A rise in the cost of foreign capital makes the currency fall by \(+0.77\)% in the model with the accelerator and no foreign-currency debt. In the Lecture 14 economy this was expansionary, and it still is here: output rises by \(+0.14\)% on impact. But it is not the same expansion. Investment falls by \(-0.72\)%, and the more firm debt is in foreign currency, the larger the fall: \(-1.52\)% at \(\omega=0.5\) and \(-2.52\)% at \(\omega=1\). Output on impact falls from \(+0.14\)% to \(+0.02\)%, nearly zero.



<div class="remark" markdown="1">

**Read this first**

**The mechanism, with the arithmetic.** Net worth is the key. In the case \(\omega=0\) the model says \(n_t=\ell\,r^k_t=2\times(-0.16)=-0.33\), and the run gives \(n_t=-0.33\%\). Net worth falls because the return on capital falls (\(-0.16\)%): boats are worth a little less when investment is weaker. With \(\omega=1\), there is a second term, \(-(\ell-1)\,\omega\, s_t=-0.90\), the extra debt in island goods. The two pieces sum to \(-1.20+(-0.90)=-2.11\), which is the run’s \(-2.11\%\) up to rounding.

**The question of Lecture 14.** With \(\omega=0\), output rises for six quarters and is slightly below its starting point from quarter 7. With \(\omega=0.5\), the rise lasts three quarters (output is below its starting point from quarter 4). With \(\omega=1\), the depreciation raises output by \(+0.02\)% on impact and then it falls: below its starting point from quarter 2, with a trough of \(-0.24\)% in quarter 19. So the answer in this calibration is: *a fall of the currency is still expansionary on impact for every \(\omega\) between 0 and 1, but the expansion shrinks to almost nothing, and turns into a contraction within two quarters when all firm debt is in foreign currency.* The sweep below puts a number on the threshold.

**Good news can weaken balance sheets.** After a technology boom the economy’s goods get cheaper (\(s_t\) rises). With \(\omega=1\), net worth responds by \(-0.12\)% instead of \(+1.21\)% at \(\omega=0\), and investment by \(+1.06\)% instead of \(+2.40\)%, even below the \(+1.85\)% of the model with no accelerator at all.

**The accelerator itself.** With no foreign-currency debt, the accelerator multiplies the investment response to a technology shock by 1.30 and the response to a monetary shock by 1.67. These are not large numbers, and they come from a calibration chosen for illustration.

</div>



![Impact response of output (left) and investment (right) to the premium shock, as the share of foreign-currency debt \(\omega\) runs from 0 to 2. The dotted line marks where the output response changes sign. Values of \(\omega\) above 1 have no economic meaning; they show the shape.](../figs/ch15_fa_sweep.png)

On the grid \(\omega\in\{0,0.1,\dots,2\}\) the impact response of output changes sign between \(\omega=1.1\) and \(\omega=1.2\); by linear interpolation the crossing is at \(\omega^*=1.13\). This is an observation on a grid, not a theorem. In this calibration \(\omega^*\) lies just above 1, which is why \(\omega=1\) gives \(+0.02\)% and not a negative number. Change \(\chi\), \(\ell\) or \(\psi_I\) and the crossing moves.

| Impact response                        | No accelerator | \(\omega=0\) | \(\omega=0.5\) | \(\omega=1\) |
|:---------------------------------------|---------------:|-------------:|---------------:|-------------:|
| Output (%)                             |      \(+0.97\) |    \(+1.01\) |      \(+0.97\) |    \(+0.92\) |
| Investment (%)                         |      \(+1.85\) |    \(+2.40\) |      \(+1.81\) |    \(+1.06\) |
| Net worth (%)                          |              – |    \(+1.21\) |      \(+0.62\) |    \(-0.12\) |
| Real exchange rate: terms of trade (%) |      \(+0.59\) |    \(+0.54\) |      \(+0.60\) |    \(+0.67\) |

| Impact response | No accelerator | \(\omega=0\) | \(\omega=0.5\) | \(\omega=1\) |
|:----------------|---------------:|-------------:|---------------:|-------------:|
| Output (%)      |      \(-0.30\) |    \(-0.34\) |      \(-0.33\) |    \(-0.32\) |
| Investment (%)  |      \(-0.75\) |    \(-1.26\) |      \(-1.13\) |    \(-0.97\) |
| Net worth (%)   |              – |    \(-0.69\) |      \(-0.57\) |    \(-0.41\) |

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We extend the small open economy with capital, entrepreneurs and an external finance premium that is increasing in leverage (Bernanke, Gertler and Gilchrist, 1999), and allow a share \(\omega\) of entrepreneurial debt to be denominated in foreign currency. Under illustrative parameter values, a one-percentage-point rise in the foreign-capital premium depreciates the currency by \(+0.77\)% and raises output by \(+0.14\)% on impact when debt is in domestic currency. When all debt is in foreign currency, the depreciation is larger (\(+0.95\)%) but the output gain falls to \(+0.02\)%, investment falls by \(-2.52\)% rather than \(-0.72\)%, and output is below its pre-shock level from the second quarter. The mechanism is a balance-sheet effect: net worth falls by \(-2.11\)% instead of \(-0.33\)%. These magnitudes depend on the premium elasticity and on leverage, which we have not estimated; Appendix D reports sensitivity.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A missing equation.** Deleting the terms-of-trade equation:

```text
ERROR: There are 20 equations but 21 endogenous variables!
ERRMSG: Dynare: preprocessing failed
```

Count before you code. The model has 21 unknowns and the file has 20 equations.

**2. A sign slip in the premium definition.** Writing \(\mathbb{E}_t r^k_{t+1}=r^H_t-fp_t\):

```text
There are 6 eigenvalue(s) larger than 1 in modulus for 5 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: no stable equilibrium.
```

With the wrong sign the premium falls when borrowing becomes riskier, so the feedback loop reinforces itself instead of damping, and Dynare finds one root too many (I did not trace the explosive roots further).

**3. A forgotten semicolon.**

```text
ERROR: v_brk_9.mod: line 47, col 3: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

The file name `v_brk_9.mod` is the name of the broken test file. The error points to the line *after* the slip.

**4. A Taylor rule that is too weak.** With \(\phi_\pi=0\) (and the same with 0.5 and 0.9; \(\phi_\pi=1\) restores a unique solution):

```text
There are 4 eigenvalue(s) larger than 1 in modulus for 5 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: indeterminacy.
```

**5. A mistyped parameter name.** Writing `ell_` where `ell` is used leaves `ell` unset:

```text
STEADY:  numerical initial values or parameters incompatible with the following equations
Check whether your model is truly linear. Put "resid(1);" before "steady;" to see the problematic equations.
ERRMSG: The steady state has NaNs or Inf.
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and pass the Blanchard–Kahn test**

**Silent error 1: the sign of the premium in the net-worth equation.** Writing \(r^H_{t-1}-fp_{t-1}\) instead of \(r^H_{t-1}+fp_{t-1}\) in the debt-service term. The model solves; the rank condition is verified. But the accelerator is weaker: the investment response to a technology shock is \(+2.11\)% instead of \(+2.40\)% (an amplification of 1.14 instead of 1.30), and to a monetary shock \(-1.00\)% instead of \(-1.26\)%. The signs are right; only the size is wrong, which is why it is hard to see.

**Silent error 2: the sign of the revaluation term.** At \(\omega=1\), writing \(+(\ell-1)\omega(s_t-\mathbb{E}_{t-1}s_t)\) in place of \(-\). The model solves, and the answer to the chapter’s question reverses: the premium shock now *raises* investment (\(+0.47\)% instead of \(-2.52\)%) and raises net worth (\(+0.86\)% instead of \(-2.11\)%). Always check that a balance-sheet effect has the sign the story says: a fall of the currency makes the foreign-currency debtor poorer.

**Silent error 3: a timing slip.** Using \(k_t\) instead of \(k_{t-1}\) in the return on capital. The model solves, and the investment response to a technology shock is \(+2.34\)% instead of \(+2.40\)%. The difference is small, and only a check of levels, not of signs or shapes, can see it.

**A hazard of testing.** If you rewrite a `.mod` file and run it again under the same name within the same second, Octave may run the old file. Every variant in this lecture is written under a new name for this reason; see Appendix D.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Where does \(\omega\) come from?”* It is a calibration value here. A paper should report the share of firm debt in foreign currency from the country’s own balance-of-payments or credit statistics and show the results for a range around it.

2.  *“Do exporters not hedge?”* Firms with foreign-currency revenue have a natural hedge. The model has a single class of entrepreneurs; a richer model would split them into exporters and non-exporters, and the balance-sheet effect would shrink for the former.

3.  *“The premium elasticity \(\chi\) is crucial. How was it chosen?”* Here it is illustrative. Report results at several values and say which value you would defend and why. Estimation (Part VII) can help, but \(\chi\) is hard to identify.

4.  *“Why is the revaluation of loans missing from net foreign assets?”* It is a simplification of this lecture (see the box above). It matters if foreign lenders hold most of the loans. A consistent version would track who holds which loans.

5.  *“Does the answer depend on the monetary rule?”* Yes, and the experiment has not been run. In this lecture \(\phi_\pi=1.5\) and the rule does not react to the exchange rate; Lecture 14 showed that reacting to the exchange rate changes the output response.

</div>





<div class="remark" markdown="1">

**Story: What the lender said**

Ayesha calls Rafi to tell him the answer: a fall in the currency is still good for output, but less good, and less good again if the loan is in the Mainland’s money.

“That is what my father said,” Rafi says, laughing with pride. “Without the algebra.” Then his laugh fades, and he is silent for a moment. “He said the bank was worse off too. The loan lost value for them as well, when half the island could not pay on time.”

Ayesha writes in her notebook, under the two lines she has already written: *“Ask who lent the money, and what happens to them.”* It is not yet a rule. It will become one.

</div>





<div class="remark" markdown="1">

**Level up**

In this lecture the lender was a passive character: it priced credit and nothing more. But banks are firms too. They borrow from households, they lend to entrepreneurs, and they can lose their own capital. Lecture 16 builds that bank. **Predict:** if a shock destroys a fraction of the capital that banks hold, will the premium on loans rise by more or less than in this lecture, and will a central bank that lends to firms directly help?

</div>

## Problem set
1. The lender breaks even when \(\mathbb{E}_tr^k_{t+1}=r^H_t+fp_t\) with \(fp_t=\chi(q_t+k_t-n_t)\). Explain in words why the premium rises with leverage and why this makes a shock to net worth persistent.
2. Show that if \(\chi=0\) the accelerator disappears and the model reduces to the model of Lecture 14 with capital. What would you check numerically?
3. With \(\omega=1\) the revaluation term of net worth is \(-(\ell-1)\,\omega\,(s_t-\mathbb{E}_{t-1}s_t)\). With \(\ell=2\), find the effect on net worth of an unexpected 1% rise in the terms of trade.
4. In the lecture's table a premium shock gives investment \(-0.62\%\) (no accelerator), \(-0.72\%\) (\(\omega=0\)), \(-1.52\%\) (\(\omega=0.5\)) and \(-2.52\%\) (\(\omega=1\)). Explain the pattern and say why the output response nevertheless remains positive on impact.
5. The lecture lists three silent errors (sign of the premium in net worth, sign of the revaluation term, a timing slip). For each, say what check would catch it.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The lender must be compensated for the risk of default, which is larger when the entrepreneur has little of his own money in the project. A fall in net worth raises leverage and the premium, which lowers investment and the price of capital, which lowers net worth again next period: the shock persists.

**2.** With \(\chi=0\) the premium is constant, so net worth does not affect the cost of funds. Numerically, the impulse responses of every common variable must coincide with those of the no-accelerator model (`fa_base.mod`); the lecture reports a maximum difference of \(1.0\times10^{-12}\) in this test, and also with \(\omega=1\).

**3.** Net worth falls by \((\ell-1)\omega\times1\%=1\times1\%=1\) percentage point through the revaluation term: debt owed in foreign money is worth more island goods when the currency falls.

**4.** Investment falls more as \(\omega\) rises because the depreciation caused by the premium shock lowers net worth through the revaluation term, which raises leverage and the premium (net worth falls by 0.33%, 1.12% and 2.11% for \(\omega=0,0.5,1\)). Output still rises on impact (+0.14%, +0.09%, +0.02%) because the depreciation raises the demand for the island's goods; the balance-sheet effect offsets, but on impact does not reverse, that gain.

**5.** A sign error in the premium or revaluation term changes the size or sign of the response while the model still solves, so the check is the comparison of signs and magnitudes with the story (a depreciation must reduce a foreign-currency debtor's net worth) and the nesting tests (\(\chi=0\); \(\omega=0\)). The timing slip changes the numbers slightly, so only a comparison with an independent derivation or solver of the same model reveals it.
</details>

## Computational lab

### Lab 15.1 — The accelerator and foreign-currency debt

*Software:* MATLAB or Octave with Dynare 6. Files `fa_bgg.mod` (with the accelerator and \(\omega\)) and `fa_base.mod` (without).

1. Run `fa_bgg.mod` for \(\omega=0,0.5,1\) and `fa_base.mod`, and report the impact responses to a 1 pp rise in the foreign premium.
2. Run `fa_bgg.mod` with `chi = 0` and compare all common variables with `fa_base.mod` (the nesting test).
3. Find on a grid of \(\omega\) the value at which the impact response of output changes sign.

*Starter*

```matlab
% in fa_bgg.mod set  omega = 0;  then
dynare fa_bgg noclearall
% TODO: record oo_.irfs.y_e_xi(1), inv_e_xi(1), n_e_xi(1), e_e_xi(1)   (names follow the var list)
% TODO: loop over omega = 0:0.1:2 (use a MATLAB script that writes omega into the .mod file or
%       use the Dynare macro processor: @#define OMEGA = ...)
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Impact responses to a 1 pp rise in the foreign premium, reported in Lecture 15 (Dynare 6):

| | No accelerator | \(\omega=0\) | \(\omega=0.5\) | \(\omega=1\) |
|---|---:|---:|---:|---:|
| Nominal depreciation (%) | +0.76 | +0.77 | +0.85 | +0.95 |
| Terms of trade (%) | +0.71 | +0.72 | +0.80 | +0.90 |
| Output (%) | +0.15 | +0.14 | +0.09 | +0.02 |
| Investment (%) | −0.62 | −0.72 | −1.52 | −2.52 |
| Entrepreneurs' net worth (%) | – | −0.33 | −1.12 | −2.11 |
| Consumption (%) | −0.48 | −0.47 | −0.42 | −0.35 |

On the grid \(\omega\in\{0,0.1,\dots,2\}\) the impact response of output changes sign between \(\omega=1.1\) and \(\omega=1.2\). This is an observation on a grid in an illustrative calibration, not a theorem. The nesting tests in the lecture give differences of order \(10^{-12}\); if yours are larger, look for a typo in the net-worth equation.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 15, *The Financial Accelerator*, in *From Decision to Dynamics* (PDF, page 94)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=94) · [Part V, Frictions and Sectors](../../../dsge-book/index.html#part-V)

**Dynare models:** [`fa_bgg.mod`](../code/dynare/fa_bgg.mod) · [`fa_base.mod`](../code/dynare/fa_base.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch15.py`](../code/scripts/an_ch15.py) · [`run_ch15.m`](../code/scripts/run_ch15.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-fa_bgg">Financial accelerator with foreign-currency debt</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-fa_base">The same economy without the accelerator</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=credit">Build your own: financial accelerator</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../monetary-economics/lectures/09-financial-frictions.html">Monetary Economics, Lecture 9: Financial Frictions and the Credit Channel</a></p></div>

<!--/course-links-->

## Further reading
- Bernanke, B., M. Gertler and S. Gilchrist (1999), "The Financial Accelerator in a Quantitative Business Cycle Framework," *Handbook of Macroeconomics*.
- Céspedes, L., R. Chang and A. Velasco (2004), "Balance Sheets and Exchange Rate Policy," *American Economic Review*.
- Gertler, M., S. Gilchrist and F. Natalucci (2007), "External Constraints on Monetary Policy and the Financial Accelerator," *Journal of Money, Credit and Banking*.
- Kiyotaki, N. and J. Moore (1997), "Credit Cycles," *Journal of Political Economy*.
