# Lecture 18 — Fiscal Policy

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Add government spending, lump-sum taxes, public debt and a tax rule to the RBC model, and read the multiplier as a ratio of responses.
- Explain why the multiplier in the real model is below one: households feel poorer and cut consumption (crowding out).
- Show Ricardian equivalence when all households are savers, and show how a share \(\lambda\) of hand-to-mouth households breaks it.
- Compare balanced-budget and deficit financing on impact and over 20 quarters.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If the government buys more goods, how much does output rise, and does it matter whether the bill is paid now (taxes) or later (debt)?\
**Model:** Real business cycle economy with capital, government spending, lump-sum taxes, public debt, a tax rule that repays debt, and a share \(\lambda\) of hand-to-mouth households.\
**Data:** none; calibration only, illustrative. **Software:** Dynare (`fiscal.mod`, `fiscal_static.mod`).\
**Verified in this lecture:** the table of checks below. Prices are flexible and there is no monetary policy, so the multipliers here are those of a real economy only, and are not the multipliers of a sticky-price model.

</div>





<div class="remark" markdown="1">

**Story: The embankment**

After the storm the Governor’s office pays for an embankment along the south shore. Rafi’s father is hired for six weeks, to carry sand, and is paid from a fund. “Who pays for it?” he asks the foreman. The foreman shrugs, irritated at being asked: “The Governor. Perhaps the Mainland.”

Ayesha hears this in the harbour and writes it down, because it is the oldest question in her field. Someone pays. The only choices are who, and when. A tax this year takes from the man who is carrying sand. A loan takes from his children, or from nobody, depending on a theorem that she has to check before she believes.

</div>



## Meet the government

**The government** buys goods \(G_t\) (20% of output in the steady state), collects a lump-sum tax \(T_t\) from every household, and may borrow. Its rule is 

\[T_t=\bar T+\phi_G\,(G_t-\bar G)+\tau_T\,d_{t-1},\qquad d_t=R_{t-1}d_{t-1}+G_t-T_t,\]

 read as: *“pay a fraction \(\phi_G\) of any extra spending out of taxes right away, borrow the rest, and tax a little each quarter to repay the debt \(d\).”* With \(\phi_G=1\) the budget is balanced every quarter; with \(\phi_G=0\) the extra spending is entirely borrowed and repaid slowly (\(\tau_T=0.05\)). **The saver** is the representative household of Lecture 3, with capital and a bond. **The hand-to-mouth household** owns nothing and consumes its wage after tax, \(c^h=wL-T\). A share \(\lambda\) of the population is of this type, and they work the same hours as savers. **Luck** is a 1% rise in \(G\), with persistence 0.9.

## The problem written out, and read back

The saver’s conditions are the standard ones: \(1/c^r_t=\beta R_t\mathbb{E}_t(1/c^r_{t+1})\) with \(R_t=r^k_{t+1}+1-\delta\), and labour supply \(\chi L_t^{\varphi}=w_t/c^r_t\), read as: *“save at the return on capital until a taka today is worth a taka tomorrow, and work until the wage buys what the last hour of leisure is worth.”* Aggregate consumption is \(c_t=(1-\lambda)c^r_t+\lambda c^h_t\), and the economy’s resources satisfy 

\[Y_t=c_t+I_t+G_t,\qquad Y_t=K_{t-1}^{\alpha}L_t^{1-\alpha},\qquad K_t=(1-\delta)K_{t-1}+I_t,\]

 read as: *“what is produced is eaten, invested or spent by the government.”*



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** Taxes are lump-sum, so they cause no distortion; with distortionary taxes the whole answer would change. Prices are flexible, so there is no demand channel: government spending raises output here only through labour supply, which is why the multipliers below are small. Hand-to-mouth households are an assumption, not an outcome: they are never made to borrow. There is no default risk on government debt, and the debt is zero in the steady state. And the question promised at the end of Lecture 14, what a commodity exporter should do with a windfall (a sovereign wealth fund), is *not* answered here: it needs the open-economy model of Lecture 14 combined with this one, which I have not built.

</div>



## The count and the calibration

The model has 14 equations in 14 unknowns (\(c,c^r,c^h,k,i,L,Y,w,r^k,R,G,T,d,\log G\)): aggregate consumption; the hand-to-mouth budget; the saver’s Euler equation; the return; labour supply; production; two factor prices; capital accumulation; resources; the debt equation; the tax rule; and the two equations of the spending process.

| Parameter                       | Value                 | Meaning (all values illustrative)                        |
|:--------------------------------|:----------------------|:---------------------------------------------------------|
| \(\beta,\alpha,\delta,\varphi\) | 0.99, 0.33, 0.025, 1  | standard values of this course                             |
| \(G/Y\)                         | 0.20                  | government spending share, a target                      |
| \(\lambda\)                     | 0, 0.1, 0.2, 0.3, 0.5 | hand-to-mouth share; 0 is the representative household   |
| \(\phi_G,\ \tau_T\)             | 1 or 0, 0.05          | share of spending taxed at once; speed of debt repayment |
| \(\rho_G\)                      | 0.9                   | persistence of the spending shock                        |
| \(\chi\)                        | *implied*             | labour weight, so that hours are \(1/3\)                 |

The steady state implies \(c/Y=\) 0.565, \(I/Y=\) 0.235 and a capital stock of 2.35 annual outputs. The hand-to-mouth household consumes 0.472 against the saver’s 0.568.

## The Dynare file

```matlab
// fiscal.mod -- RBC economy with government spending, lump-sum taxes, public debt, and a share lam of hand-to-mouth households.
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
var c cr ch k i L Y w rk R G T d lg;
varexo e_g;
parameters beta alpha delta phi lam gy tauT phiG rho_g chi Gbar Tbar Rss rkss klss Lss Kss Yss wss Iss Css chss crss;
beta = 0.99;  alpha = 0.33;  delta = 0.025;  phi = 1;
lam  = 0.0;            // share of hand-to-mouth households (0 = representative household)
gy   = 0.20;           // government spending, share of output
tauT = 0.05;           // speed at which taxes respond to debt
phiG = 1;              // share of a change in spending paid for by taxes in the same quarter (1 = balanced budget)
rho_g = 0.9;
// steady state in closed form (hours are 1/3; debt is zero)
Rss  = 1/beta;  rkss = 1/beta - 1 + delta;
klss = (alpha/rkss)^(1/(1-alpha));                         // capital per hour
Lss  = 1/3;  Kss = klss*Lss;  Yss = Kss^alpha*Lss^(1-alpha);
Gbar = gy*Yss;  Tbar = Gbar;
wss  = (1-alpha)*Yss/Lss;  Iss = delta*Kss;  Css = Yss - Iss - Gbar;
chss = wss*Lss - Tbar;  crss = (Css - lam*chss)/(1-lam);
chi  = wss/(crss*Lss^phi);
model;
  c = (1-lam)*cr + lam*ch;                                   // aggregate consumption
  ch = w*L - T;                                              // hand-to-mouth households consume their after-tax wage
  1/cr = beta*(1/cr(+1))*R;                                  // Euler equation of the representative saver
  R = rk(+1) + 1 - delta;                                    // return on capital = real rate
  chi*L^phi = w/cr;                                          // labour supply
  Y = k(-1)^alpha*L^(1-alpha);                               // production
  w = (1-alpha)*Y/L;  rk = alpha*Y/k(-1);                    // factor prices
  k = (1-delta)*k(-1) + i;                                   // capital accumulation
  Y = c + i + G;                                             // resources
  d = R(-1)*d(-1) + G - T;                                   // public debt
  T = Tbar + phiG*(G-Gbar) + tauT*d(-1);                     // tax rule: pay for part of spending now, the rest by repaying debt
  lg = rho_g*lg(-1) + e_g;
  G = Gbar*exp(lg);
end;

steady_state_model;
  R = Rss; rk = rkss; L = Lss; k = Kss; Y = Yss; w = wss; i = Iss; G = Gbar; T = Tbar; d = 0; lg = 0;
  c = Css; ch = chss; cr = crss;
end;
shocks;
  var e_g; stderr 0.01;       // a 1% rise in government spending (1% of the steady-state level)
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
```

```text
Residuals of the static equations:
Equation number  1: c  :       0.000000
Equation number  2: ch :       0.000000
Equation number  3: 3  :       0.000000
Equation number  4: R  :       0.000000
Equation number  5: 5  :       0.000000
Equation number  6: Y  :       0.000000
Equation number  7: w  :       0.000000
Equation number  8: rk :       0.000000
Equation number  9: k  :       0.000000
Equation number 10: 10 :       0.000000
Equation number 11: d  :       0.000000
Equation number 12: T  :       0.000000
Equation number 13: lg :       0.000000
Equation number 14: G  :       0.000000
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
       3.038e-17       -3.038e-17                0
             0.9              0.9                0
          0.9565           0.9565                0
          0.9601           0.9601                0
           1.056            1.056                0
        2.08e+50        -2.08e+50                0

There are 2 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition is verified.
```

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                     | What it tests                                                                                                                                         | Result                     |
|:--------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------|:---------------------------|
| Analytic benchmark        | model with no capital and one period (`fiscal_static.mod`): \(\mathrm d Y/\mathrm dG=L/(2L-G)\) at \(\varphi=1\) versus Dynare: 0.5556 against 0.5556 | diff 2e-11                 |
| Nonlinear path, 1% shock  | perfect foresight versus first order; \(Y\), \(c\), \(i\), \(L\), max gap in pp                                                                       | 0.000, 0.000, 0.003, 0.000 |
| Nonlinear path, 10% shock | same                                                                                                                                                  | 0.017, 0.027, 0.303, 0.026 |
| Ricardian equivalence     | \(\lambda=0\): balanced versus debt-financed, six variables, 40 quarters                                                                              | diff 0e+00                 |
| Dependence on \(\lambda\) | the same comparison for \(\lambda=0.1,0.2,0.3,0.5\) (pp)                                                                                              | 0.068, 0.138, 0.212, 0.372 |

I did not hand-linearise this model, so there is no second derivation of the type used in Lectures 16 and 17; the analytic benchmark and the nonlinear paths take its place. The Ricardian check needs a warning. With \(\lambda=0\) taxes enter only the debt equation, so the real allocation is separated from the tax rule *by construction*, and the zero difference tests that no mistake has let \(T\) leak into another equation, not the economics. The informative result is the other row: the same comparison is not zero for any \(\lambda>0\) among the four values tried (the claim “equivalence holds if and only if \(\lambda=0\)” is consistent with the grid, yes; the reason is in the hand-to-mouth budget, where \(T\) appears).

## Reading the output

![Responses to a 1% rise in government spending (per cent of steady state). Dashed: representative household. Dynare 6.0.](../figs/ch18_fs_irf.png)

| Hand-to-mouth share | Impact, balanced budget | 20q cumulative, balanced | Impact, deficit | 20q cumulative, deficit |
|:--------------------|------------------------:|-------------------------:|----------------:|------------------------:|
| \(\lambda=0\)       |               \(0.221\) |                \(0.123\) |       \(0.221\) |               \(0.123\) |
| \(\lambda=0.1\)     |               \(0.209\) |                \(0.121\) |       \(0.219\) |               \(0.100\) |
| \(\lambda=0.2\)     |               \(0.195\) |                \(0.118\) |       \(0.216\) |               \(0.074\) |
| \(\lambda=0.3\)     |               \(0.180\) |                \(0.114\) |       \(0.211\) |               \(0.043\) |
| \(\lambda=0.5\)     |               \(0.146\) |                \(0.102\) |       \(0.193\) |              \(-0.035\) |



<div class="remark" markdown="1">

**Read this first**

**The multiplier is small.** With the representative household the impact multiplier \(\mathrm dY/\mathrm dG\) is 0.221 and the 20-quarter cumulative one 0.123. Output rises by only \(+0.044\)% for a 1% rise in \(G\) (the impact multiplier is the ratio, scaled by \(G/Y\)): hours rise by \(+0.07\)%, consumption falls by \(-0.09\)% and investment by \(-0.45\)%. The household feels poorer (it will pay for the spending) and therefore works more and consumes less, so government spending partly *crowds out* private demand. This is the standard result for the real model, and it does not say what a sticky-price model would give.

**Hand-to-mouth households lower the multiplier under balanced budgets.** With \(\lambda=0.3\) the impact multiplier is 0.180, down from 0.221: their consumption falls by \(-0.37\)% because they pay the tax out of their wage. **Under deficit financing they raise it**: 0.211. Aggregate consumption falls by \(-0.05\)% on impact instead of \(-0.15\)%, because taxes do not rise at once (taxes rise by \(+0.00\)% on impact and by \(+0.23\)% after eight quarters, while debt peaks at 0.28% of annual output). The cumulative effect over 20 quarters goes the other way (0.043 against 0.114), because the repayment falls on the hand-to-mouth households later. With \(\lambda=0.5\) the cumulative multiplier under deficit financing is \(-0.035\). When some households cannot smooth, *when* the bill arrives matters, and so does *who* receives it; I have not computed welfare for any of these experiments.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We study government spending in a real business cycle economy with lump-sum taxes and a share \(\lambda\) of hand-to-mouth households. Under illustrative parameters and a representative household, the impact multiplier is 0.221 (20-quarter cumulative 0.123), and the allocation does not depend on how spending is financed (Ricardian equivalence). With \(\lambda=0.3\) and a balanced budget the impact multiplier falls to 0.180; with deficit financing it is 0.211 on impact and 0.043 cumulatively. The model has flexible prices and lump-sum taxes, and we do not evaluate welfare.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A mistyped parameter.**

```text
ERROR: v_brk_14.mod: line 25, cols 3-6: Unknown symbol: chi_
ERRMSG: Dynare: preprocessing failed
```

**2. A tax rule that lets debt explode** (\(\tau_T=-0.05\), taxes *fall* when debt is high):

```text
STEADY-STATE RESULTS:
There are 3 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: no stable equilibrium.
```

**3. Debt that is never repaid** (\(\phi_G=0\) and \(\tau_T=0\)): the debt equation has a unit root and the solution is not stable.

```text
STEADY-STATE RESULTS:
There are 3 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: no stable equilibrium.
```

**4. A steady-state file that disagrees with the equations** (hand-to-mouth households that pay no tax in the equation, but pay in the steady-state block):

```text
ERRMSG: The steadystate file did not compute the steady state
```

**5. A missing semicolon.**

```text
ERROR: v_brk_18.mod: line 29, col 3: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and pass the Blanchard–Kahn test**

**Silent error 1: spending that exceeds what the economy can afford** (\(G/Y=0.9\)). The model solves and passes. Steady-state consumption is \(-0.136\), negative, and nothing else in the output looks wrong (capital and output are unchanged, since the steady-state ratios do not depend on \(G/Y\)). The output of Dynare says nothing; the number has to be read.

**Silent error 2: the wrong timing of the interest rate on debt** (\(R_t\) instead of \(R_{t-1}\) in the debt equation, tested at \(\lambda=0.3\) with deficit financing). The multiplier is 0.211 against 0.211 and the largest difference over six variables is 0.000 percentage points; the debt path differs by at most 0.000 points of annual output. An error that is wrong in logic but invisible in the numbers.

**Silent error 3: taxes that respond to debt at \(t\) instead of \(t-1\).** The multiplier is 0.210 against 0.211 (largest difference 0.011 pp).

**Silent error 4: the interest rate at the wrong date** (\(R_t=r^k_t+1-\delta\) instead of \(r^k_{t+1}\)). The multiplier is 0.221 against 0.221, and the largest difference over six variables is 0.003 pp. Silent errors three and four are an honest warning: small timing errors in a model like this one are almost invisible at first order. The protection is a second derivation, which this lecture does not have, and I flag that as a limitation.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Your multiplier is far below one. Is that what the data show?”* I make no claim about the data. It is the answer of a flexible-price model with lump-sum taxes; sticky prices, distortionary taxes, and the zero lower bound all change it, and the course does not compute how much.

2.  *“Hand-to-mouth households work the same hours as savers. Why?”* It is the assumption that keeps the model aggregable; relaxing it requires modelling their labour supply separately.

3.  *“Why lump-sum taxes?”* Because they isolate the timing question. A distortionary tax would add a second channel, and I have not computed it.

4.  *“What about the sovereign wealth fund?”* Not answered here (see the blind spots). The tax rule above can be read as a fiscal rule, but a fund holding foreign assets is a different object.

5.  *“Is Ricardian equivalence a result or an assumption?”* In this model, an assumption that holds by construction when \(\lambda=0\); its failure for \(\lambda>0\) is the result.

</div>





<div class="remark" markdown="1">

**Story: Who carries the sand**

The embankment is finished, and it holds in the autumn rains. Rafi’s father has been paid, and spent it, and does not know whether the fund is empty.

“The Governor will tax us later, perhaps,” he says to Ayesha, uneasy, turning his empty cap in his hands.

“Perhaps,” she says. “If you were someone who could borrow against that, it would not matter. If you are someone who spends what he is paid, it does.” She is surprised at how plain the sentence is, and quietly pleased. She thinks she has understood the chapter.

</div>





<div class="remark" markdown="1">

**Level up**

This lecture assumed that if people want to work, they can. Lecture 19 changes that: finding a job takes time. **Predict:** if a productivity shock raises the value of a new job by one per cent, will vacancies, and with them unemployment, move by about one per cent, or by much more?

</div>

## Problem set
1. With a representative household and lump-sum taxes, show that the timing of taxes does not affect the equilibrium (Ricardian equivalence). Which lines of the lecture's checks confirm this numerically?
2. A 1% rise in government spending raises output by 0.044%, hours by 0.07%, and lowers consumption by 0.09% and investment by 0.45%. Convert the output response into an impact multiplier \(\mathrm dY/\mathrm dG\) with \(G/Y=0.20\).
3. Explain, using the budget constraint of the hand-to-mouth household, why \(\lambda>0\) *lowers* the impact multiplier under a balanced budget and *raises* it under deficit financing (0.180 and 0.211 at \(\lambda=0.3\), against 0.221 at \(\lambda=0\)).
4. At \(\lambda=0.5\) the 20-quarter cumulative multiplier under deficit financing is \(-0.035\). Why can the cumulative multiplier be negative when the impact multiplier is positive?
5. In the one-period model without capital, \(\mathrm dY/\mathrm dG=L/(2L-G)\) at \(\varphi=1\). Explain why this is a useful benchmark for a numerical solution.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** With lump-sum taxes the household's budget constraint contains only the present value of taxes, which equals the present value of government spending whatever the timing. Consumption, hours and investment then depend only on the path of \(G\). The lecture's check "Ricardian equivalence" compares balanced-budget and debt-financed paths for \(\lambda=0\) over six variables and 40 quarters and finds a difference of zero (\(0\mathrm e+00\) at the printed precision).

**2.** \(\mathrm dY/\mathrm dG=(\mathrm dY/Y)/(\mathrm dG/G)\times Y/G=0.044\times5=0.22\); the lecture reports 0.221.

**3.** Hand-to-mouth households consume their after-tax wage. Under a balanced budget they pay the tax at once, so their consumption falls (\(-0.37\%\) at \(\lambda=0.3\)) and the multiplier is lower. With deficit financing taxes rise later, so on impact their consumption does not fall and demand is higher (aggregate consumption \(-0.05\%\) instead of \(-0.15\%\)).

**4.** The tax rise needed to repay the debt falls later, mainly on the hand-to-mouth households, who cut consumption when it arrives; the cumulative effect over 20 quarters can then turn negative. At \(\lambda=0.5\) the cumulative multiplier is \(-0.035\), against \(0.193\) on impact.

**5.** It is an exact analytic result for a special case that the general model nests; if Dynare reproduces it (0.5556 against 0.5556 in the lecture), the government block and the labour supply are coded correctly.
</details>

## Computational lab

### Lab 18.1 — Fiscal multipliers with hand-to-mouth households

*Software:* MATLAB or Octave with Dynare 6. Files `fiscal.mod`, `fiscal_static.mod`.

1. Run `fiscal_static.mod` and check \(\mathrm dY/\mathrm dG=L/(2L-G)\).
2. Run `fiscal.mod` for \(\lambda\in\{0,0.1,0.2,0.3,0.5\}\) with the tax rule responding to debt, and with a balanced budget.
3. Report the impact and 20-quarter cumulative multipliers.

*Starter*

```matlab
dynare fiscal noclearall
% impact multiplier: oo_.irfs.Y_e_g(1) / oo_.irfs.G_e_g(1) * (Y_ss/G_ss)   (check the variable names)
cum20 = sum(oo_.irfs.Y_e_g(1:20)) / sum(oo_.irfs.G_e_g(1:20)) * (Y_ss/G_ss);   % TODO: confirm the scaling
% TODO: loop over lambda and over the two financing rules
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Reported in Lecture 18 (Dynare 6, \(G/Y=0.20\)):

| Hand-to-mouth share | Impact, balanced | 20q cumulative, balanced | Impact, deficit | 20q cumulative, deficit |
|---|---:|---:|---:|---:|
| \(\lambda=0\) | 0.221 | 0.123 | 0.221 | 0.123 |
| \(\lambda=0.1\) | 0.209 | 0.121 | 0.219 | 0.100 |
| \(\lambda=0.2\) | 0.195 | 0.118 | 0.216 | 0.074 |
| \(\lambda=0.3\) | 0.180 | 0.114 | 0.211 | 0.043 |
| \(\lambda=0.5\) | 0.146 | 0.102 | 0.193 | −0.035 |

The static benchmark gives 0.5556 in both Dynare and the formula. Balanced and deficit rows are identical at \(\lambda=0\): Ricardian equivalence. The model is a real model with flexible prices and lump-sum taxes; the lecture says explicitly that this says nothing about the multiplier in a sticky-price model.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 18, *Fiscal Policy*, in *From Decision to Dynamics* (PDF, page 120)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=120) · [Part V, Frictions and Sectors](../../../dsge-book/index.html#part-V)

**Dynare models:** [`fiscal.mod`](../code/dynare/fiscal.mod) · [`fiscal_static.mod`](../code/dynare/fiscal_static.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch18.py`](../code/scripts/an_ch18.py) · [`run_ch18.m`](../code/scripts/run_ch18.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-fiscal">Fiscal policy with public debt</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-fiscal_static">One-period fiscal multiplier</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=medium">Build your own: medium-scale New Keynesian</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/08-fiscal-debt.html">Advanced Macroeconomics, Lecture 8: Fiscal Policy, Public Debt, and Monetary-Fiscal Interactions</a> · <a href="../../monetary-economics/lectures/11-monetary-fiscal-interactions.html">Monetary Economics, Lecture 11: Monetary–Fiscal Interactions</a></p></div>

<!--/course-links-->

## Further reading
- Baxter, M. and R. King (1993), "Fiscal Policy in General Equilibrium," *American Economic Review*.
- Galí, J., D. López-Salido and J. Vallés (2007), "Understanding the Effects of Government Spending on Consumption," *Journal of the European Economic Association*.
- Ramey, V. (2011), "Can Government Purchases Stimulate the Economy?," *Journal of Economic Literature*.
- Barro, R. (1974), "Are Government Bonds Net Wealth?," *Journal of Political Economy*.
