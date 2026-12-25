# Lecture 16 — Banks

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Describe the banker's problem with a leverage constraint (the Gertler–Karadi mechanism) and explain why the spread rises when banks lose net worth.
- Count 20 equations against 20 unknowns and describe the calibration strategy: targets (spread, leverage) imply parameters (\(\lambda,\omega_b\)).
- Compare a 5% capital-quality shock with no financial friction, with banks and no policy, and with central-bank credit at two strengths.
- Read nonlinear checks: how far a first-order solution is from the perfect-foresight path for a large shock.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If a shock destroys part of the value of the island’s capital, how much of the damage comes from banks that cannot lend because they have lost their own capital, and can a central bank that lends directly reduce it?\
**Model:** Real business cycle economy with capital, adjustment costs and a banking sector with a leverage constraint (a model of the Gertler–Karadi type), a capital-quality shock, and a rule for central-bank credit.\
**Data:** none; calibration only, illustrative. **Software:** Dynare (`gk_bank.mod`, `gk_free.mod`, `gk_alt.mod`).\
**Verified in this lecture:** the table of checks below. Prices are flexible in this lecture, so the model says nothing about interest-rate policy.

</div>





<div class="remark" markdown="1">

**Story: The bank on the harbour road**

The island has one bank, a low white building between the harbour and the school. Its manager, a patient man named Mr. Karim, agrees to see Ayesha on a Thursday afternoon.

“We can lend four takas for every taka that belongs to us,” he says. “The rest we borrow from depositors. If we lend more, the depositors worry that we will run off with the money, and they take it out.” He pours her tea. “In the storm year, the boats lost half their worth in a week. Our own money shrank, and so did what we were allowed to lend. Good boat owners came and we had to send them away.”

“But the boat owners were good,” Ayesha says.

“Yes,” he says, and for a moment the patient man looks ashamed. “That was the worst of it.”

She writes his sentence in the notebook, next to the one about Rafi’s father. They are the same sentence, seen from the other side of the counter.

</div>



## Meet the banker

Lecture 15 had a lender who was passive. Here the lender is a character with a problem.

**The banker** runs a bank for as long as she survives; each quarter she survives with probability \(\sigma_b=0.972\) (about nine years on average), and then she must pay out her wealth to the household. While she runs the bank she takes deposits from the household, buys claims on capital, and wants to maximize the value of what she will pay out. Her problem: she can *run away* with a fraction \(\lambda\) of the assets, and depositors know it. So they lend to her only up to the point where what she would lose by running (the value of her bank) is at least what she could take. That gives a **leverage constraint**: assets cannot exceed a multiple \(\phi_t\) of her net worth \(N_t\).

**The household** saves in deposits at the safe rate and supplies labour. **The capital producer** builds new capital and finds fast building costly, as in Lecture 15. **Luck** brings a **capital-quality shock** \(\xi_t\): a fraction of the boats becomes less useful. It is like a storm, and it matters because it hits the *banks’* assets, not only the boat owners’. **The central bank** may lend directly to firms when the spread rises, funding itself with deposits.

## The problem written out, and read back

All values below are levels, and the model is solved by Dynare’s first-order approximation around the steady state. Let \(Q_t\) be the price of capital, \(R^k_t\) the return on holding capital from \(t-1\) to \(t\), \(R_t\) the deposit rate, \(M_t=\beta C_t/C_{t+1}\) the household’s discount factor between \(t\) and \(t+1\), and \(N_t\) banks’ net worth.

**The return on capital after the storm.** 

\[R^k_t=\xi_t\,\frac{Z_t+(1-\delta)Q_t}{Q_{t-1}},\]

 read as: *“a unit of capital bought last period yields what it earns now plus what it can be sold for, both scaled by how much of it survived in usable form.”* The capital-quality shock appears in *both* the output term and the resale term. A fall in \(\xi\) lowers \(R^k\) directly.

**What the banker wants.** Let \(\nu_t\) be the value to her of one extra unit of assets (above the cost of the deposits that fund it) and \(\eta_t\) the value of one extra unit of net worth. Then 

\[\nu_t=\mathbb{E}_t\bigl[M_t\,\Omega_{t+1}(R^k_{t+1}-R_t)\bigr],\qquad
\eta_t=\mathbb{E}_t\bigl[M_t\,\Omega_{t+1}R_t\bigr],\qquad
\Omega_{t+1}=1-\sigma_b+\sigma_b(\eta_{t+1}+\phi_{t+1}\nu_{t+1}),\]

 read as: *“a unit of assets is worth to the banker the spread it earns, valued at the household’s discount factor and at what a unit of net worth will be worth next period if she survives (and what it is worth to the household if she does not).”* The leverage constraint binds and gives 

\[\phi_t=\frac{\eta_t}{\lambda-\nu_t},\]

 read as: *“the more valuable an extra unit of assets is to the banker, the more she can be trusted with, and the more she is allowed to lever.”* This is a point many readers find surprising: leverage *rises* when spreads are high, because the bank is then worth more. What falls is the net worth that the leverage multiplies.

**Net worth and the balance sheet.** 

\[N_t=\sigma_b\bigl[(R^k_t-R_{t-1})\,\phi_{t-1}N_{t-1}+R_{t-1}N_{t-1}\bigr]+\omega_b\,\phi_{t-1}N_{t-1},
\qquad
Q_t K_{t+1}=\frac{\phi_t N_t}{1-\psi_t},\]

 read as: *“surviving bankers keep what their assets earned over the deposit rate, new bankers arrive with a little start-up money \(\omega_b\), and the economy’s capital is held by private banks (up to \(\phi_t N_t\)) plus the central bank’s share \(\psi_t\).”*

**Credit policy.** The central bank lends a share 

\[\psi_t=\bar\psi+\kappa\,\bigl(\mathbb{E}_tR^k_{t+1}-R_t-\text{spread}_{ss}\bigr),\]

 read as: *“when the spread rises above normal, the central bank lends directly, in proportion.”* With \(\kappa=0\) there is no policy. Intermediating a unit costs the central bank \(\tau=0.001\) of resources. The rest of the model is standard: log-utility household with labour supply, production with capital quality, capital accumulation \(K_t=I_{t-1}+(1-\delta)\xi_{t-1}K_{t-1}\), the capital producer’s first-order condition for \(Q_t\), and resource clearing.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** Prices are flexible, so there are no nominal rigidities and no interest-rate policy. The leverage constraint always binds, and the banker’s problem is solved at first order, so the model cannot say what happens when the constraint stops binding or when \(\psi_t\) would need to be negative. There are no defaults and no runs: a banker who runs away is a threat, never an event. The central bank makes no losses on its loans and has no budget constraint of its own (profits and costs are rebated to the household). And the model has one kind of bank, so the interbank market and its freezing are absent.

</div>



## The count

| Owner                                                                           | Equations                                                                                    | Number |
|:--------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------|-------:|
| Household                                                                       | discount factor \(M\); deposit rate \(R\) (Euler); labour supply                             |      3 |
| Firms                                                                           | production; labour demand; rental rate \(Z\)                                                 |      3 |
| Capital producers                                                               | capital accumulation; price of capital \(Q\); investment growth \(x\)                        |      3 |
| Return on capital                                                               | \(R^k\)                                                                                      |      1 |
| Banks                                                                           | leverage \(\phi\); \(\nu\); \(\eta\); \(\Omega\); net worth; balance sheet (pins down \(I\)) |      6 |
| Central bank                                                                    | credit rule for \(\psi\)                                                                     |      1 |
| Market clearing                                                                 | resource constraint (pins down \(C\))                                                        |      1 |
| Shock                                                                           | \(\log\xi\) and \(\xi=\exp(\log\xi)\)                                                        |      2 |
| Total equations                                                                 |                                                                                              |     20 |
| Unknowns: \(C,L,Y,K,I,Q,Z,w,R^k,R,M,x,N,\phi,\nu,\eta,\Omega,\psi,\log\xi,\xi\) |                                                                                              |     20 |

## Calibration

| Parameter                             | Value                          | Meaning (all values illustrative, not estimates)                                |
|:--------------------------------------|:-------------------------------|:--------------------------------------------------------------------------------|
| \(\beta,\ \alpha,\ \delta,\ \varphi\) | 0.99, 0.33, 0.025, 1           | discount factor; capital share; depreciation; inverse Frisch elasticity         |
| \(\sigma_b\)                          | 0.972                          | banker’s survival probability                                                   |
| spread, \(\phi\)                      | 0.25% a quarter (1% a year), 4 | steady-state spread \(R^k-R\) and bank leverage: *targets*                      |
| \(\lambda,\ \omega_b\)                | 0.385, 0.0021                  | fraction a banker could divert and start-up funds: *implied* by the two targets |
| \(\eta_I\), \(\rho_\xi\)              | 1.7, 0.66                      | investment adjustment cost; persistence of the capital-quality shock            |
| \(\tau\)                              | 0.001                          | resource cost of central-bank lending                                           |
| \(\kappa\)                            | 0, 30, 100                     | credit-policy response (0 means no policy)                                      |

The model is calibrated from *targets*: a bank leverage of 4 and a spread of one percentage point a year fix \(\lambda\) and \(\omega_b\) in closed form (the formulas are in the `.mod` file). This is how the original papers proceed too. It means that \(\lambda\) and \(\omega_b\) are not independent assumptions, and a reader who changes the targets changes both.

## The Dynare file

```matlab
// gk_bank.mod -- real economy with a banking sector (Gertler-Karadi type) and a capital-quality shock
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
// kpsi = 0: no credit policy.  kpsi > 0: the central bank lends directly when the spread rises.
var C L Y K I Q Z w Rk Rd M x N phi nu eta Omega psi lxi xi;
varexo e_xi;
parameters beta alpha delta phil sigb spr phiss etai rho_xi tau psibar kpsi
           Omss lam omb Zss Ylss Yss Kss Iss Css chi;

beta  = 0.99;  alpha = 0.33;  delta = 0.025;  phil = 1;        // discount, capital share, depreciation, inverse Frisch
sigb  = 0.972;                                                 // banker survival probability (a banker lives about 36 quarters)
spr   = 0.0025;                                                // steady-state spread Rk - Rd (1% a year)
phiss = 4;                                                     // steady-state leverage of banks, Q*S/N
etai  = 1.7;                                                   // investment adjustment cost
rho_xi = 0.66;                                                 // persistence of the capital-quality shock
tau   = 0.001;                                                 // resource cost of central-bank intermediation
psibar = 0;  kpsi = 0;                                         // credit policy: steady-state share and response to the spread
// constants implied by the targets (closed forms, derived in the text)
Omss = (1-sigb)/(1-sigb*(1+phiss*beta*spr));
lam  = Omss/phiss + beta*Omss*spr;                             // fraction of assets a banker can divert
omb  = (1-sigb*(spr*phiss+1/beta))/phiss;                      // start-up funds for new bankers
Zss  = 1/beta + spr - (1-delta);
Ylss = (alpha/Zss)^(alpha/(1-alpha));
Yss  = Ylss/3;                                                 // hours are 1/3 in the steady state
Kss  = alpha*Yss/Zss;  Iss = delta*Kss;
Css  = Yss - Iss - tau*psibar*Kss;
chi  = (1-alpha)*Ylss/(Css*(1/3)^phil);                        // weight on leisure, so that hours are 1/3

model;
  M     = beta*C/C(+1);                                              // household stochastic discount factor
  1     = Rd*M;                                                      // deposit rate (Euler equation)
  chi*L^phil = w/C;                                                  // labour supply
  Y     = (xi*K)^alpha*L^(1-alpha);                                  // production with capital quality xi
  w     = (1-alpha)*Y/L;                                             // labour demand
  Z     = alpha*Y/(xi*K);                                            // rental rate of capital
  K     = I(-1) + (1-delta)*xi(-1)*K(-1);                            // capital accumulation
  Rk    = xi*(Z + (1-delta)*Q)/Q(-1);                                // realised return on capital
  Q     = 1 + (etai/2)*(x-1)^2 + etai*x*(x-1) - M*etai*x(+1)^2*(x(+1)-1);  // price of capital
  x     = I/I(-1);
  phi   = eta/(lam - nu);                                            // banks' leverage (the constraint binds)
  nu    = M*Omega(+1)*(Rk(+1) - Rd);                                 // value to a banker of a unit of assets
  eta   = M*Omega(+1)*Rd;                                            // value to a banker of a unit of net worth
  Omega = 1 - sigb + sigb*(eta + phi*nu);                            // shadow value of a unit of net worth
  N     = sigb*((Rk - Rd(-1))*phi(-1)*N(-1) + Rd(-1)*N(-1)) + omb*phi(-1)*N(-1);   // banks' net worth
  psi   = psibar + kpsi*(Rk(+1) - Rd - spr);                         // central bank's share of intermediation
  Y     = C + I*(1 + (etai/2)*(x-1)^2) + tau*psi*Q*(I + (1-delta)*xi*K);   // resources
  Q*(I + (1-delta)*xi*K) = phi*N/(1-psi);                            // assets = private banks' funds + central bank's
  lxi   = rho_xi*lxi(-1) + e_xi;
  xi    = exp(lxi);
end;

steady_state_model;
  M = beta; Rd = 1/beta; Rk = Rd + spr; x = 1; Q = 1; xi = 1; lxi = 0; psi = psibar;
  phi = phiss; Omega = Omss; eta = Omss; nu = beta*Omss*spr;
  Z = Zss; L = 1/3; Y = Yss; K = Kss; I = Iss; w = (1-alpha)*Yss/L; C = Css;
  N = (1-psibar)*Kss/phiss;
end;

shocks;
  var e_xi; stderr 0.05;      // a 5% fall in the quality of capital (read the responses with the sign reversed)
end;

steady;
resid;
check;
stoch_simul(order=1, irf=40, nograph);
```

```text
Residuals of the static equations:
Equation number  1: M     :       0.000000
Equation number  2: 2     :       0.000000
Equation number  3: 3     :       0.000000
Equation number  4: Y     :       0.000000
Equation number  5: w     :       0.000000
Equation number  6: Z     :       0.000000
Equation number  7: K     :       0.000000
Equation number  8: Rk    :       0.000000
Equation number  9: Q     :       0.000000
Equation number 10: x     :       0.000000
Equation number 11: phi   :       0.000000
Equation number 12: nu    :       0.000000
Equation number 13: eta   :       0.000000
Equation number 14: Omega :       0.000000
Equation number 15: N     :       0.000000
Equation number 16: psi   :       0.000000
Equation number 17: 17    :       0.000000
Equation number 18: 18    :       0.000000
Equation number 19: lxi   :       0.000000
Equation number 20: xi    :       0.000000
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
       1.304e-17       -1.304e-17                0
        9.69e-16        -9.69e-16                0
       1.348e-15       -1.348e-15                0
       2.054e-15        2.054e-15                0
            0.66             0.66                0
          0.7913           0.7899           0.0475
          0.7913           0.7899          -0.0475
          0.9618           0.9618                0
           1.043            1.043                0
           1.433            1.433                0
       5.291e+17        5.291e+17                0
       9.886e+17        9.886e+17                0

There are 4 eigenvalue(s) larger than 1 in modulus for 4 forward-looking variable(s)
The rank condition is verified.
```

The residuals of all 20 equations at the analytic steady state are zero to the six digits that Dynare prints. Dynare reports four eigenvalues outside the unit circle for four forward-looking variables, so the rank condition holds.

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                    | What it tests                                                                                              | Result                    |
|:-------------------------|:-----------------------------------------------------------------------------------------------------------|:--------------------------|
| Second derivation        | bank block written with the bankers’ recursive values; all 18 other variables, 40 quarters                 | max diff 1e-13            |
| Static residuals         | analytic steady state in all 20 equations (Dynare `resid`)                                                 | 0.000000 in all 20        |
| Nonlinear path, 1% shock | Dynare perfect foresight versus first order, output, investment, price of capital, bank net worth, max gap | 0.00, 0.03, 0.01, 0.10 pp |
| Nonlinear path, 5% shock | same, for the shock used below                                                                             | 0.06, 0.91, 0.22, 2.67 pp |

The second derivation deserves a comment. In the original Gertler–Karadi presentation the values \(\nu\) and \(\eta\) are defined by two recursions that involve the growth rates of the banker’s assets and net worth, with no \(\Omega\). The model in `gk_alt.mod` uses those recursions. All other variables agree to 1e-13. The variables \(\nu\) and \(\eta\) themselves do *not* agree, and that is not a bug: when the constraint binds, only the combination \(\nu\phi+\eta=\lambda\phi\) matters for the real economy, so the two systems can attach different values to \(\nu\) and \(\eta\) separately while producing the same \(\phi\), the same net worth, and the same everything else.

The two nonlinear checks are not a verdict on the model but on the first-order solution. At a 1% shock the first-order and nonlinear paths agree within 0.10 points even for bank net worth, the most nonlinear variable. At 5% the gaps are larger: 0.91 points for investment and 2.67 for net worth. The first-order responses below are therefore good guides to signs and orders of magnitude, but not to the second decimal; Lecture 22 takes up higher-order solutions.

## Reading the output

![Responses to a 5% fall in the quality of capital, in per cent (spread in annualised percentage points). The shock in Dynare is a 5% *rise*, and the responses are shown with the sign reversed, which is exact at first order. Dynare 6.0.](../figs/ch16_gk_irf.png)

| Response to a 5% fall in capital quality  | No friction | Banks, no policy | Policy \(\kappa=30\) | Policy \(\kappa=100\) |
|:------------------------------------------|------------:|-----------------:|---------------------:|----------------------:|
| Output, impact (%)                        |   \(-1.56\) |        \(-2.12\) |            \(-1.78\) |             \(-1.66\) |
| Output, trough (%)                        |   \(-3.11\) |        \(-4.46\) |            \(-3.87\) |             \(-3.54\) |
| Investment, trough (%)                    |   \(-0.66\) |        \(-9.80\) |            \(-4.28\) |             \(-2.25\) |
| Price of capital, impact (%)              |   \(-2.64\) |        \(-7.57\) |            \(-4.32\) |             \(-3.53\) |
| Spread, impact (annualised pp)            |   \(+0.00\) |        \(+4.87\) |            \(+0.93\) |             \(+0.41\) |
| Banks’ net worth, impact (%)              |           – |       \(-47.98\) |           \(-35.59\) |            \(-32.58\) |
| Central bank’s share of assets, peak (pp) |           – |                – |              \(7.0\) |              \(10.2\) |
| Cumulative output, 20 quarters (sum of %) |  \(-46.96\) |       \(-69.70\) |           \(-63.37\) |            \(-57.24\) |



<div class="remark" markdown="1">

**Read this first**

**Where does the damage come from?** Start with the return on capital. The 5% fall in quality lowers \(R^k\) through three pieces on impact: the direct loss of quality (\(-5.1\) points), the fall in the price of capital (\(-7.4\) points, which is the fall of \(-7.57\)% times \(1-\delta=0.975\)) and a small rise in the rental rate (\(+0.1\)), a total of \(-12.3\) points on the gross quarterly return, or \(-12.3\) in the run, which agrees up to rounding. Banks’ net worth moves by \(\sigma_b\phi\) times this, because their assets are 4 times their net worth: \(3.89\times(-12.3)\approx-48\%\), and the run gives \(-48\)%. A fall of capital quality of 5% costs the banks almost half of their capital.

**The constraint turns a loss of capital into a fall of lending.** With net worth down by half, banks can hold much less capital, so its price must fall to attract other buyers: \(-7.57\)% against \(-2.64\)% in the frictionless economy. The spread over deposits rises by \(+4.87\) annualised points on impact. Bank leverage *rises* (from 4 to 5.41) because a high spread makes a bank worth more, but net worth fell by more, so lending falls.

**Investment, not output, carries the amplification.** Investment falls by up to \(-9.80\)% (quarter 3), against \(-0.66\)% in the frictionless economy: a factor of 15.0. Output falls by up to \(-4.46\)% against \(-3.11\)%: a factor of only 1.44, because most of the output loss comes from the loss of capital itself, which the frictionless economy suffers too. The banking friction adds to a loss; it does not create it.

**Credit policy.** With \(\kappa=30\) the central bank lends up to 7.0% of the economy’s capital on impact, the spread rises by \(+0.93\) points instead of \(+4.87\), investment falls by \(-4.28\)% instead of \(-9.80\)%, and output reaches \(-3.87\)% instead of \(-4.46\)%. With \(\kappa=100\) the central bank lends up to 10.2%, the spread rises by \(+0.41\) points and investment falls by \(-2.25\)%. Counting the sum of the quarterly output deviations over 20 quarters, \(\kappa=30\) closes 28% of the extra loss caused by the banking friction and \(\kappa=100\) closes 55%.

**A warning about output.** The cumulative output loss is not a measure of welfare. In this model the lowest consumption within 20 quarters is \(-6.02\)% in the frictionless economy, but only \(-5.38\)% with the banks: a possible reading is that when investment is crushed, households consume more today; I have not tested that reading. I have *not* computed welfare for these policies, and the text makes no claim that credit policy raises it. Lecture 23 shows how.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We introduce a banking sector with an occasionally binding–turned–always-binding leverage constraint in the spirit of Gertler and Karadi (2011) and subject the economy to a 5% fall in the quality of capital. Under illustrative parameters, the shock lowers banks’ net worth by \(-48\)% and widens the spread by \(+4.87\) annualised percentage points, so that investment falls by \(-9.80\)% at its trough, against \(-0.66\)% in an otherwise identical economy without the banking friction. Output falls by \(-4.46\)%, against \(-3.11\)%. A central-bank credit rule that lends in proportion to the spread (with coefficient \(\kappa=30\)) reduces the trough of investment to \(-4.28\)% and the peak spread to \(+0.93\) points, at a peak central-bank share of intermediation of 7.0%. We do not evaluate welfare; and the first-order solution is less accurate for a shock of this size, as the comparison with a nonlinear path in this lecture shows.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A mistyped parameter.** Writing `chi_` where `chi` is used. Dynare reports a NaN in equation 3 (labour supply) and stops with a message about the steady state:

```text
Equation number  3: 3     :            NaN
ERRMSG: The steady state has NaNs or Inf.
```

**2. A variable missing from the steady-state block.**

```text
WARNING: in the 'steady_state_model' block, variable 'Z' is not assigned a value
ERRMSG: The steadystate file did not compute the steady state
```

**3. A wrong sign in the leverage equation.** Writing \(\phi=\eta/(\nu-\lambda)\). The analytic steady state no longer satisfies the equations, and Dynare refuses to proceed:

```text
ERRMSG: The steadystate file did not compute the steady state
```

This is a feature of `steady_state_model`: it checks your closed forms against the equations.

**4. A calibration that has no steady state.** With \(\sigma_b=0.999\) the model solves the steady state but fails the Blanchard–Kahn test (I did not trace which steady-state value turns implausible), so the error appears one step removed from its cause:

```text
STEADY-STATE RESULTS:
There are 5 eigenvalue(s) larger than 1 in modulus for 4 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: no stable equilibrium.
```

When the steady state is nonsense, the eigenvalue message is nonsense too. Check the steady state first.

**5. A central bank that does the wrong thing.** Setting \(\kappa=-30\), so that the central bank *withdraws* credit when the spread widens, gives indeterminacy:

```text
STEADY-STATE RESULTS:
There are 3 eigenvalue(s) larger than 1 in modulus for 4 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: indeterminacy.
```

The sign of a policy response is part of what makes the equilibrium unique.

**6. A missing semicolon.**

```text
ERROR: v_brk_12.mod: line 48, cols 3-4: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and pass the Blanchard–Kahn test**

**Silent error 1: forgetting the capital-quality shock in the return.** Writing \(R^k_t=(Z_t+(1-\delta)Q_t)/Q_{t-1}\), without \(\xi_t\). The shock then reduces output but does not reduce the banks’ assets. The model solves. But banks’ net worth *rises* by \(+28.7\)% instead of falling by \(-48.0\)%, investment is \(+0.41\)% instead of \(-9.80\)%, and the trough of output is \(-0.33\)% instead of \(-4.46\)%. A model of a financial crisis in which banks gain from the crisis is a warning sign that is easy to see only if you look at the level and the sign.

**Silent error 2: a timing slip in net worth.** Using \(R_t\) instead of \(R_{t-1}\) in the net-worth equation (the deposit rate that applies to last period’s borrowing). The model solves, but net worth falls by \(-38.5\)% instead of \(-48.0\)%, investment troughs at \(-7.84\)% instead of \(-9.80\)%, and the spread on impact is \(+2.40\) points instead of \(+4.87\). The signs are right and the story is the same; net worth and investment are off by about a fifth, but the impact spread is off by about half.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Is the constraint really always binding?”* Not in the data in good times, probably. The model assumes it does; a model with an occasionally binding constraint needs a nonlinear solution (Lecture 24).

2.  *“Your policy rule lets the central bank’s share go negative in the first-order solution if spreads fall below normal.”* It does, in principle. In the experiments here the share never falls below zero (the shock only raises the spread), but a paper should say so or impose the bound.

3.  *“\(\lambda\) and \(\omega_b\) are implied by two targets. Why those targets?”* They are illustrative: a spread of one point and a leverage of 4. A paper should report the sensitivity of the results to both, and the cited sources for the targets.

4.  *“A 5% shock is large. Is the first-order solution adequate?”* The checks in this lecture give a direct answer: the paths differ from the nonlinear ones by up to 0.91 points for investment and 2.67 for net worth at 5%, and by much less at 1%. A paper using such shocks should use a higher-order solution.

5.  *“There are no nominal rigidities. What would the Governor’s interest rate do?”* Nothing here, by construction. Combining this lecture with Lectures 8–11 adds a role for the policy rate, and that is where the interaction between credit policy and monetary policy becomes interesting.

</div>





<div class="remark" markdown="1">

**Story: The last customer**

Mr. Karim reads the page Ayesha brings him, the one with the figure and the two lines for the bank’s net worth, and puts his glasses on the desk.

“So the policy is that the Governor lends to the boat owners when we cannot,” he says. “Do you know, in the storm year, someone suggested exactly that. We said it would never work. The Governor does not know the boat owners.” He smiles. “Your model says it works because the Governor does not need to know them. Only the spread.”

“The model assumes the Governor lends well,” Ayesha says. “I do not know whether she can.” She says it honestly, and notices that she is not afraid of saying it.

</div>





<div class="remark" markdown="1">

**Level up**

Banks lent to boat owners, who borrowed to buy boats. But most people borrow for something else: a house. Lecture 17 puts houses in the model. The borrowers cannot borrow more than a fraction of the value of their house. **Predict:** if house prices fall, will the consumption of borrowers fall by more, the same, or less than the fall in the value of their houses, and what happens to the savers who lent to them?

</div>

## Problem set
1. Explain why a bank that can divert a fraction \(\lambda\) of its assets faces a constraint on leverage, and how a fall in bank net worth raises the spread between the return on capital and the deposit rate.
2. A 5% fall in capital quality lowers output on impact by 1.56% without frictions and by 2.12% with banks. Give the two reasons, in terms of the price of capital and investment, why the bank friction makes the fall in investment so much larger (\(-9.80\%\) against \(-0.66\%\) at the trough).
3. Central-bank credit with strength \(\kappa=30\) lowers the impact fall of bank net worth from 47.98% to 35.59%. Explain how lending directly can reduce the spread even though it uses resources (\(\tau=0.001\)).
4. The lecture reports that the first-order solution and the nonlinear path differ by up to 2.67 pp for bank net worth after a 5% shock but by 0.10 pp after a 1% shock. What does this say about using first order here?
5. Compute the cumulative output loss over 20 quarters in each column of the table and express the saving from policy as a share of the loss without policy.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** If bankers can walk away with a share \(\lambda\) of assets, depositors lend only up to a multiple of the bank's net worth; leverage is therefore bounded. When net worth falls, banks must shrink assets or the return on lending must rise for the constraint to hold; a lower supply of credit raises the price of funds and the spread \(R^k-R\).

**2.** The capital-quality shock destroys part of the capital stock and thus bank net worth (which falls by 47.98%). With less net worth, banks cannot fund investment, so the price of capital falls much more (\(-7.57\%\) against \(-2.64\%\)) and investment collapses (the trough is \(-9.80\%\)), which in turn lowers capital and output further.

**3.** The central bank lends against the same assets without the leverage constraint, so the supply of credit does not fall one-for-one with bank net worth; the spread rises by 0.93 pp instead of 4.87 pp annualised. The resource cost is small (\(\tau=0.001\)), and the table shows the peak central-bank share of assets of 7.0 pp at \(\kappa=30\).

**4.** For a 1% shock the first-order solution is accurate (largest gaps of 0.00–0.10 pp), but for a 5% shock the gap for bank net worth is 2.67 pp: the first-order response is a good guide to the direction and mechanism, and a poor guide to the size of a large shock. A paper that reports large-shock numbers from first order should say so.

**5.** From the table: \(-46.96\) (no friction), \(-69.70\) (banks), \(-63.37\) (\(\kappa=30\)), \(-57.24\) (\(\kappa=100\)). Policy saves \(6.33\) and \(12.46\) percentage-quarters, which is \(9.1\%\) and \(17.9\%\) of the loss without policy (\(69.70\)).
</details>

## Computational lab

### Lab 16.1 — Banks, a capital-quality shock and credit policy

*Software:* MATLAB or Octave with Dynare 6. Files `gk_bank.mod`, `gk_free.mod`, `gk_alt.mod`.

1. Run `gk_free.mod` (no banking friction) and `gk_bank.mod` (banks, no policy). Report the response to a 5% fall in capital quality.
2. Add the credit rule with \(\kappa=30\) and \(\kappa=100\) and report the table below.
3. Compute the cumulative output loss over 20 quarters from the output IRF, and the share saved by policy.

*Starter*

```matlab
dynare gk_bank noclearall
% the shock is e_xi with stderr 0.05 in the file; irf = 40
cum20 = sum(oo_.irfs.Y_e_xi(1:20));      % TODO: variable names follow the var list; check them
% TODO: repeat with kappa = 30 and kappa = 100 (gk_bank.mod, parameter kappa)
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Reported in Lecture 16 (Dynare 6, 5% fall in capital quality):

| | No friction | Banks, no policy | \(\kappa=30\) | \(\kappa=100\) |
|---|---:|---:|---:|---:|
| Output, impact (%) | −1.56 | −2.12 | −1.78 | −1.66 |
| Output, trough (%) | −3.11 | −4.46 | −3.87 | −3.54 |
| Investment, trough (%) | −0.66 | −9.80 | −4.28 | −2.25 |
| Price of capital, impact (%) | −2.64 | −7.57 | −4.32 | −3.53 |
| Spread, impact (ann. pp) | 0.00 | +4.87 | +0.93 | +0.41 |
| Banks' net worth, impact (%) | – | −47.98 | −35.59 | −32.58 |
| Central bank share of assets, peak (pp) | – | – | 7.0 | 10.2 |
| Cumulative output, 20 quarters (sum of %) | −46.96 | −69.70 | −63.37 | −57.24 |

These are first-order responses; the lecture compares them with Dynare's perfect-foresight paths and reports differences of up to 0.06 pp (output), 0.91 pp (investment), 0.22 pp (price of capital) and 2.67 pp (bank net worth) for this shock. The calibration (banker survival 0.972, leverage 4, spread 1% a year) is illustrative.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 16, *Banks*, in *From Decision to Dynamics* (PDF, page 103)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=103) · [Part V, Frictions and Sectors](../../../dsge-book/index.html#part-V)

**Dynare models:** [`gk_bank.mod`](../code/dynare/gk_bank.mod) · [`gk_free.mod`](../code/dynare/gk_free.mod) · [`gk_alt.mod`](../code/dynare/gk_alt.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch16.py`](../code/scripts/an_ch16.py) · [`run_ch16.m`](../code/scripts/run_ch16.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-gk_bank">Banking sector (Gertler-Karadi type)</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-gk_free">The same economy without the banking friction</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=credit">Build your own: financial accelerator</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../monetary-economics/lectures/09-financial-frictions.html">Monetary Economics, Lecture 9: Financial Frictions and the Credit Channel</a></p></div>

<!--/course-links-->

## Further reading
- Gertler, M. and P. Karadi (2011), "A Model of Unconventional Monetary Policy," *Journal of Monetary Economics*.
- Gertler, M. and N. Kiyotaki (2010), "Financial Intermediation and Credit Policy in Business Cycle Analysis," *Handbook of Monetary Economics*.
- Brunnermeier, M. and Y. Sannikov (2014), "A Macroeconomic Model with a Financial Sector," *American Economic Review*.
- Curdia, V. and M. Woodford (2011), "The Central-Bank Balance Sheet as an Instrument of Monetary Policy," *Journal of Monetary Economics*.
