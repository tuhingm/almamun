# Lecture 20 — Two Kinds of Households

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Build a two-agent New Keynesian model (TANK) with savers and a share \(\lambda\) of hand-to-mouth households, with Rotemberg pricing equivalent to Calvo \(\theta=0.75\).
- State the determinacy result: for \(\lambda\) below about 0.666 the Taylor principle still works, and above it a much larger \(\phi_\pi\) is needed.
- Describe how hand-to-mouth households amplify the effect of a monetary policy shock on output.
- Explain why anticipated rate cuts do not produce a large effect today in this model, and why that does not resolve the forward-guidance puzzle.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If a share of households cannot save and simply spend their wage, does the interest-rate rule that guaranteed a unique equilibrium in Lectures 8–11 still do so?\
**Model:** New Keynesian economy with sticky prices (Rotemberg form, same first-order slope as the Calvo model with \(\theta=0.75\)), savers and a share \(\lambda\) of hand-to-mouth households, and a Taylor rule.\
**Data:** none; calibration only, illustrative. **Software:** Dynare (`tank.mod`, `tank_lin.mod`).\
**Verified in this lecture:** the table of checks below. There is no capital, and hours are the same for both types of household.

</div>





<div class="remark" markdown="1">

**Story: The Governor’s worry**

The Governor asks Ayesha to dinner, which she has never done, and Ayesha accepts with a nervous flutter. They eat plain food on the verandah of the residence.

“I raised the rate when prices were rising,” the Governor says, “by more than prices were rising. That is the rule. It is in your book, I am told, the principle with a man’s name on it.” She puts down her cup; she looks worried, almost hurt. “And yet I met a woman from the market who said it made no difference to her. She does not borrow and she does not save. She spends what she earned that week.”

“Then the rule works through someone else,” Ayesha says.

“Through whom?”

“Through the ones who can move their spending,” Ayesha says. “If there are not enough of them, I am not sure the rule works at all.” She means it as a question. It sounds, to her own ears, like the beginning of a chapter.

</div>



## Meet the two households

**The saver** (a share \(1-\lambda\)) holds the only bond and the firms, so he receives the profits. He chooses consumption by an Euler equation. **The hand-to-mouth household** (a share \(\lambda\)) consumes her wage bill every period, \(c^h_t=w_tL_t\). **The firms** have market power and change prices at a cost; **the central bank** follows \(R_t=R\,\pi_t^{\phi_\pi}(Y_t/\bar Y)^{\phi_x}e^{\varepsilon_t}\) with \(\phi_\pi=1.5\), \(\phi_x=0.125\) and a monetary shock of persistence 0.5. All households work the same hours.

## The problem written out, and read back

Savers: \(1/c^s_t=\beta R_t\mathbb{E}_t\bigl[1/(c^s_{t+1}\pi_{t+1})\bigr]\) and \(\chi L^{\varphi}_t=w_t/c^s_t\), read as: *“a saver is indifferent between eating today and lending at the real rate; and he works until the wage buys what the last hour of leisure is worth.”* Aggregate consumption is \(c_t=(1-\lambda)c^s_t+\lambda c^h_t\) and \(c_t=Y_t[1-\tfrac\psi2(\pi_t-1)^2]\), read as: *“people eat what is produced, less what it costs firms to change prices.”* Firms’ pricing gives the Phillips curve 

\[(\pi_t-1)\pi_t=\beta\,\mathbb{E}_t\Bigl[\tfrac{c^s_t}{c^s_{t+1}}(\pi_{t+1}-1)\pi_{t+1}\tfrac{Y_{t+1}}{Y_t}\Bigr]+\tfrac{\varepsilon}{\psi}\Bigl(w_t-\tfrac{\varepsilon-1}{\varepsilon}\Bigr),\]

 read as: *“prices rise when costs (the wage, here) are above their desired level, and they rise more if firms expect more inflation next quarter.”* Output is \(Y_t=L_t\).



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** All profits go to savers: the share that goes to hand-to-mouth households is a parameter in the literature, and I do not vary it. Hours are equal across types, which makes the hand-to-mouth household’s income move one for one with the wage bill. There is no capital, no government, no taxes, and no steady-state subsidy to offset the monopoly markup. The results below are for *this* model and these parameters. A different profit share or labour-supply assumption would change the threshold and I have not computed by how much.

</div>



## The count and the calibration

The model has 9 equations in 9 unknowns (\(c^s,c^h,c,L,Y,w,\pi,R,\varepsilon\)): the Euler equation, labour supply, production, the hand-to-mouth budget, aggregate consumption, resources, the Phillips curve, the Taylor rule and the monetary shock.

| Parameter                      | Value                 | Meaning (all values illustrative)                                                          |
|:-------------------------------|:----------------------|:-------------------------------------------------------------------------------------------|
| \(\beta,\ \varepsilon\)        | 0.99, 6               | discount factor; elasticity of substitution between goods                                  |
| \(\theta\) (Calvo equivalent)  | 0.75                  | fixes the price adjustment cost \(\psi=(\varepsilon-1)\theta/[(1-\theta)(1-\beta\theta)]\) |
| \(\lambda\)                    | 0, 0.1, …, 0.7 (grid) | share of hand-to-mouth households                                                          |
| \(\phi_\pi,\ \phi_x,\ \rho_m\) | 1.5, 0.125, 0.5       | rule: inflation, output; persistence of the shock                                          |
| \(\varphi\)                    | 1                     | inverse Frisch elasticity                                                                  |
| \(\chi\)                       | *implied*             | labour weight, so that hours are \(1/3\)                                                   |

## The Dynare file

```matlab
// tank.mod -- two-agent New Keynesian model (savers and hand-to-mouth households), Rotemberg pricing, no capital.
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
var cs ch c L Y w pi R em;
varexo e_m;
parameters beta eps thc phi lam phipi phix rho_m psi chi Rss wss Lss Css chss csss;
beta = 0.99;  eps = 6;  thc = 0.75;  phi = 1;
lam   = 0.0;               // share of hand-to-mouth households
phipi = 1.5;  phix = 0.125; rho_m = 0.5;
psi   = (eps-1)*thc/((1-thc)*(1-beta*thc));   // price adjustment cost chosen to match the Calvo slope (first order)
Rss = 1/beta;  wss = (eps-1)/eps;  Lss = 1/3;
Css = Lss;  chss = wss*Lss;  csss = (Css - lam*chss)/(1-lam);
chi = wss/(csss*Lss^phi);
model;
  1/cs = beta*R/(cs(+1)*pi(+1));                                         // savers' Euler equation
  chi*L^phi = w/cs;                                                      // labour supply (savers)
  Y = L;                                                                 // production
  ch = w*L;                                                              // hand-to-mouth: consume labour income (profits go to savers)
  c = (1-lam)*cs + lam*ch;                                               // aggregate consumption
  c = Y*(1 - (psi/2)*(pi-1)^2);                                          // resources net of price adjustment costs
  (pi-1)*pi = beta*(cs/cs(+1))*(pi(+1)-1)*pi(+1)*Y(+1)/Y + (eps/psi)*(w - (eps-1)/eps);   // Phillips curve
  R = Rss*pi^phipi*(Y/Lss)^phix*exp(em);                                 // Taylor rule
  em = rho_m*em(-1) + e_m;
end;
steady_state_model;
  pi = 1; R = Rss; w = wss; L = Lss; Y = Lss; ch = chss; c = Css; cs = csss; em = 0;
end;
shocks;
  var e_m; stderr 0.0025;      // a 1 percentage point (annualised) rise in the policy rate on impact
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
```

```text
Residuals of the static equations:
Equation number 1: 1  :       0.000000
Equation number 2: 2  :       0.000000
Equation number 3: Y  :       0.000000
Equation number 4: ch :       0.000000
Equation number 5: c  :       0.000000
Equation number 6: 6  :       0.000000
Equation number 7: 7  :       0.000000
Equation number 8: R  :       0.000000
Equation number 9: em :       0.000000
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
             0.5              0.5                0
           1.182            1.154           0.2533
           1.182            1.154          -0.2533
       1.949e+48       -1.949e+48                0

There are 3 eigenvalue(s) larger than 1 in modulus for 3 forward-looking variable(s)
The rank condition is verified.
```

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                | What it tests                                                                                                       | Result                  |
|:---------------------|:--------------------------------------------------------------------------------------------------------------------|:------------------------|
| Second derivation    | hand-linearised model in Dynare versus the nonlinear model at first order (\(\lambda=0\)), 9 variables, 40 quarters | max diff 8.0e-13        |
| Own solver           | independent generalised-eigenvalue solver versus Dynare on the hand-linearised file                                 | max diff 4.7e-13        |
| Determinacy grid     | Dynare (nonlinear model) versus own solver (hand-linearised model): classification in 112 cells                     | 112 of 112 agree        |
| Closed-form boundary | \(\lambda=0\): \(\phi_\pi>1-(1-\beta)\phi_x/\tilde\kappa\) versus numerical bisection                               | 0.99272 against 0.99272 |
| Anticipated shock    | perfect foresight (Dynare, nonlinear) versus stacked linear system (own code), output path, 39 quarters, in pp      | max gap 0.0029          |

The determinacy grid is the main claim of the chapter, so I checked it two ways. Dynare solved the nonlinear model (to first order) in each of the 112 cells of the grid and reported whether the Blanchard–Kahn conditions held. Separately, my own solver, which uses no Dynare code and a hand-linearised version of the model, classified the same cells. The two agree in 112 of 112. For \(\lambda=0\), the condition for a unique equilibrium in the standard three-equation model with a Taylor rule is \(\phi_\pi>1-(1-\beta)\phi_x/\tilde\kappa\), where \(\tilde\kappa=\frac{\varepsilon-1}{\psi}(1+\varphi)\) is the slope of the Phillips curve with respect to output. This gives 0.99272, and the numerical boundary is 0.99272: just below 1, because the output term in the rule helps.

## Reading the output

![Left: the determinacy grid from Dynare (dark: not unique). Middle: output after an anticipated 25 basis point cut in quarter 8, perfect foresight. Right: output after a 1 pp (annualised) shock to the rule today. Dynare 6.0.](../figs/ch20_tk_irf.png)

| Share \(\lambda\) of hand-to-mouth | Smallest \(\phi_\pi\) giving a unique equilibrium (other parameters as in the text) |
|-----------------------------------:|------------------------------------------------------------------------------------:|
|                               0.00 |                                                                              0.9927 |
|                               0.20 |                                                                              0.9913 |
|                               0.40 |                                                                              0.9891 |
|                               0.50 |                                                                              0.9875 |
|                               0.60 |                                                                              0.9854 |
|                               0.65 |                                                                              0.9841 |
|                               0.70 |                                                                              4.7961 |
|                               0.75 |                                                                             10.5922 |
|                               0.80 |                                                                             17.8374 |
|                               0.90 |                                                                             39.5728 |



<div class="remark" markdown="1">

**Read this first**

**The Taylor principle is not enough once \(\lambda\) is large.** For \(\lambda\) up to 0.66 (with \(\phi_\pi=1.5\), Dynare finds the equilibrium unique at \(\lambda=0.66\), not unique at 0.67 and not unique at 0.68), the minimum \(\phi_\pi\) that delivers a unique equilibrium is just below one and slightly *falls* as \(\lambda\) rises. Above \(\lambda\approx\) 0.666, the equilibrium is not unique at \(\phi_\pi=1.5\), and the required \(\phi_\pi\) jumps: 4.796 at \(\lambda=0.70\), 10.592 at \(0.75\), 17.837 at \(0.80\) and 39.573 at \(0.90\). So here is a case, promised in Lecture 9, where the Taylor principle (\(\phi_\pi>1\)) is not sufficient. I computed the threshold for this model and these parameters. I did not derive a general condition, and I do not claim that the number \(\lambda\approx0.67\) is robust to the profit share, the labour-supply assumption or the slope of the Phillips curve.

**What changes below the threshold.** A 1 pp (annualised) shock to the rule lowers output on impact by \(-0.259\)% with \(\lambda=0\), \(-0.397\)% with \(\lambda=0.3\) and \(-0.615\)% with \(\lambda=0.5\). Hand-to-mouth households cut consumption by \(-0.777\)%, \(-0.992\)% and \(-1.332\)%; savers by \(-0.259\)%, \(-0.213\)% and \(-0.120\)%. The reason is visible in the model: when the wage bill falls, hand-to-mouth consumption falls with it. Inflation falls by \(-0.352\), \(-0.405\) and \(-0.488\) annualised points. (The shock is to the rule’s residual; the interest rate itself moves by \(+0.345\), \(+0.196\) and \(-0.039\) annualised points, because inflation and output fall and the rule responds to them.)

**Forward guidance (the Lecture 11 puzzle).** An anticipated 25 basis point cut in quarter 8 changes output at quarter 8 by \(+0.261\)% when \(\lambda=0\), \(+0.402\)% when \(\lambda=0.3\) and \(+0.631\)% when \(\lambda=0.5\), and *today* by \(-0.094\)%, \(-0.122\)% and \(-0.106\)%. The effect today is small and has the wrong sign because inflation rises by \(+0.288\) annualised points today (with \(\lambda=0\)) and the rule responds to it. With this rule and a shock of persistence 0.5, anticipating a cut does not produce a large effect on today’s output. I make no claim that this is how the puzzle is resolved in general, and the larger effect at the date of the cut for larger \(\lambda\) is a result of this model only.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We extend the three-equation model with a share \(\lambda\) of hand-to-mouth households, who consume their wage, and with profits distributed to savers. With \(\phi_\pi=1.5\) and \(\phi_x=0.125\), the equilibrium is unique for \(\lambda\) up to about 0.666 and is indeterminate above that value. For \(\lambda=0.70\) a unique equilibrium requires \(\phi_\pi>\) 4.796. We verified these thresholds with Dynare and with an independent solver (agreement in 112 of 112 cells). The thresholds depend on the profit share and the labour supply assumption, which we do not vary.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A mistyped parameter name** (`beeta`, in the assignment): the name is not caught as unknown, but \(\beta\) is never set, and Dynare reports NaNs:

```text
Equation number 1: 1  :            NaN
Equation number 2: 2  :            NaN
Equation number 4: ch :            NaN
Equation number 5: c  :            NaN
Equation number 6: 6  :            NaN
Equation number 7: 7  :            NaN
Equation number 8: R  :            NaN
ERRMSG: The steady state has NaNs or Inf.
```

**2. A weak rule with hand-to-mouth households** (\(\lambda=0.3\), \(\phi_\pi=0.5\)):

```text
STEADY-STATE RESULTS:
There are 2 eigenvalue(s) larger than 1 in modulus for 3 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: indeterminacy.
```

**3. Everyone hand to mouth** (\(\lambda=1\)): the saver’s consumption is undefined.

```text
Equation number 5: c  :            NaN
ERRMSG: The steady state has NaNs or Inf.
```

**4. A missing semicolon:**

```text
ERROR: v_brk_125.mod: line 17, cols 3-4: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and pass the Blanchard–Kahn test**

All four are run at \(\lambda=0.3\), where the correct model gives an output response of \(-0.397\)% and an inflation response of \(-0.405\) on impact. Each solves, and none produces a number that is obviously wrong.

**Silent error 1: the slope of the Phillips curve multiplied by \(1-\lambda\).** Output \(-0.452\)%, inflation \(-0.322\); largest difference in four variables over 40 quarters 0.137 points.

**Silent error 2: aggregate instead of saver consumption in the Euler equation.** Output \(-0.284\)%, inflation \(-0.290\); largest difference 0.282 points. At \(\lambda=0\) this error is exactly invisible, because the two consumptions are then the same.

**Silent error 3: lagged inflation in the Taylor rule.** Output \(-0.498\)%, inflation \(-0.359\); largest difference 0.320 points.

**Silent error 4: a ten times larger output coefficient** (\(\phi_x=1.25\)). Output \(-0.142\)%, inflation \(-0.145\); largest difference 0.636 points. This looks like a calibration choice, not an error. That is the problem.

The first-order responses in these runs differ by tenths of a percentage point. Only the comparison with the hand-linearised model, which matches the correct one to 8.0e-13, would have caught them.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Your threshold of \(0.67\) is higher than the share of hand-to-mouth households in the data.”* I make no claim about the data. The threshold is a property of this model; the share in the data depends on the definition and the source, and I have not looked.

2.  *“Profits go to savers in your model.”* Yes; that matters. A different split is a different model, and the threshold would change.

3.  *“Rotemberg adjustment costs are not Calvo.”* The two coincide at first order if the parameter is chosen as in the text. The chapter’s claims are first-order claims.

4.  *“Why is the monetary shock persistent at 0.5?”* Convention; the forward-guidance numbers depend on it.

5.  *“The rule responds to the output level, not the gap.”* In this model there are no shocks other than the monetary shock, so the two coincide.

</div>





<div class="remark" markdown="1">

**Story: The rule and the woman at the market**

Ayesha writes the Governor a short note. It has one sentence she is proud of and one she is not.

The first: *If many of your people cannot move their spending, the rule that worked for the others may not work at all.* The second: *I have shown this in one model, with one set of assumptions, and I do not know how much of it will survive a better one.*

The Governor answers within the hour, in a single line. *Then find out.* Ayesha reads it and feels both a flash of fear and the warmth of being trusted.

</div>





<div class="remark" markdown="1">

**Level up**

Every model so far has the economy hurting itself through prices, wages, banks or houses. Lecture 21 adds the thing that none of them has: energy, and what burning it does to the climate. **Predict:** if a tax on carbon doubles, will output fall by about as much as emissions, by much less, or by much more?

</div>

## Problem set
1. With \(\lambda=0\) the determinacy condition is \(\phi_\pi>1-(1-\beta)\phi_x/\tilde\kappa\). With \(\phi_x=0.125\), \(\beta=0.99\) and \(\tilde\kappa=0.1717\), compute the threshold and compare with the table (0.9927 at \(\lambda=0\)).
2. Explain how a high share of hand-to-mouth households can reverse the logic of the Taylor principle, in terms of the relationship between interest rates and the wage bill.
3. After a 1 pp (annualised) shock to the rule, output falls by 0.259% with \(\lambda=0\) and 0.615% with \(\lambda=0.5\). Explain, using the consumption of the two groups.
4. The lecture's table shows the minimum \(\phi_\pi\) giving determinacy of 0.9841 at \(\lambda=0.65\) and 4.7961 at \(\lambda=0.70\). What does this say about reading a determinacy condition from one calibration?
5. Why does the anticipated 25 bp cut in quarter 8 reduce output today (\(-0.094\%\) with \(\lambda=0\))?

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** \(1-(0.01\times0.125)/0.1717=1-0.00728=0.9927\), the first row of the table. A rule with \(\phi_\pi\) just below one is determinate because a small positive response to the gap compensates.

**2.** With many hand-to-mouth households, aggregate demand depends on the wage bill more than on the real interest rate. A rise in inflation that the central bank meets with a rate rise lowers the wage bill; the usual channel (higher real rate lowers demand) is weakened or reversed, and the usual rule ceases to guarantee a unique equilibrium. The numbers are those of the lecture's table: the required \(\phi_\pi\) rises to 4.80 at \(\lambda=0.70\).

**3.** When the wage bill falls, hand-to-mouth consumption falls with it: \(-0.992\%\) at \(\lambda=0.3\) and \(-1.332\%\) at \(\lambda=0.5\) in the lecture's report, while savers cut by less (\(-0.213\%\) and \(-0.120\%\)). The wage-bill channel adds to the interest-rate channel, and the weight of the hand-to-mouth group is larger when \(\lambda\) is larger, so output falls by more (\(-0.397\%\) and \(-0.615\%\), against \(-0.259\%\) at \(\lambda=0\)).

**4.** A determinacy condition is a statement about a model and a calibration. In this model the answer is nearly "\(\phi_\pi\) about one" below \(\lambda\approx0.666\) and "much larger" above it: a threshold that a single calibration could miss entirely.

**5.** The anticipated cut raises inflation today (by 0.288 annualised points at \(\lambda=0\)), and the rule responds to the higher inflation by raising the rate today; the effect on output today is therefore small and of the wrong sign. The lecture draws no conclusion beyond this model and this rule.
</details>

## Computational lab

### Lab 20.1 — Where does the Taylor principle stop working?

*Software:* MATLAB or Octave with Dynare 6. Files `tank.mod` (nonlinear) and `tank_lin.mod` (hand-linearised).

1. Run `tank.mod` for \(\lambda=0,0.2,\dots\) and find, for each \(\lambda\), the smallest \(\phi_\pi\) for which Dynare's `check` finds a unique equilibrium (bisection).
2. For \(\lambda=0,0.3,0.5\), report the impact effect of a 1 pp (annualised) shock to the rule.
3. Compare the classification of Dynare with your own generalised-eigenvalue solver on a grid of \(\phi_\pi\) and \(\lambda\).

*Starter*

```matlab
% Dynare returns info(1) = 3 or 4 (error codes) when Blanchard-Kahn fails; use  dynare tank noclearall nostrict
% with  check;  and read  info(1) == 0  as "unique".
for lambda = [0 0.2 0.4 0.5 0.6 0.65 0.7 0.75 0.8 0.9]
  % TODO: bisect on phi_pi between 0.5 and 60 for the smallest value with a unique equilibrium
end
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Reported in Lecture 20 (Dynare 6): smallest \(\phi_\pi\) giving a unique equilibrium (other parameters as in the lecture):

| \(\lambda\) | 0.00 | 0.20 | 0.40 | 0.50 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.90 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| min \(\phi_\pi\) | 0.9927 | 0.9913 | 0.9891 | 0.9875 | 0.9854 | 0.9841 | 4.7961 | 10.5922 | 17.8374 | 39.5728 |

With \(\phi_\pi=1.5\), Dynare finds the equilibrium unique at \(\lambda=0.66\) and not unique at 0.67 and 0.68. For a 1 pp annualised shock to the rule, output falls on impact by 0.259% (\(\lambda=0\)), 0.397% (\(\lambda=0.3\)) and 0.615% (\(\lambda=0.5\)). The two classifications (Dynare on the nonlinear model; an independent solver on the hand-linearised model) agree in 112 of 112 grid cells, and the closed-form boundary for \(\lambda=0\) agrees with bisection (0.99272 against 0.99272). The model is illustrative.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 20, *Two Kinds of Households*, in *From Decision to Dynamics* (PDF, page 132)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=132) · [Part V, Frictions and Sectors](../../../dsge-book/index.html#part-V)

**Dynare models:** [`tank.mod`](../code/dynare/tank.mod) · [`tank_lin.mod`](../code/dynare/tank_lin.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch20.py`](../code/scripts/an_ch20.py) · [`gen_ch20_lin.py`](../code/scripts/gen_ch20_lin.py) · [`run_ch20.m`](../code/scripts/run_ch20.m) · [`run_ch20b.m`](../code/scripts/run_ch20b.m) · [`run_ch20c.m`](../code/scripts/run_ch20c.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-tank">Two-agent New Keynesian model (TANK)</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-tank_lin">TANK, log-linearized by hand</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=tank">Build your own: two-agent economy</a> (Model Maker) · <a href="../../../oes/hank/index.html">HANK Lab</a></p><p><strong>Lectures:</strong> <a href="../../monetary-economics/lectures/12-hank-monetary-transmission.html">Monetary Economics, Lecture 12: HANK and Monetary Transmission</a></p></div>

<!--/course-links-->

## Further reading
- Galí, J., D. López-Salido and J. Vallés (2004), "Rule-of-Thumb Consumers and the Design of Interest Rate Rules," *Journal of Money, Credit and Banking*.
- Bilbiie, F. (2008), "Limited Asset Markets Participation, Monetary Policy and (Inverted) Aggregate Demand Logic," *Journal of Economic Theory*.
- Campbell, J. and N. G. Mankiw (1989), "Consumption, Income, and Interest Rates: Reinterpreting the Time Series Evidence," *NBER Macroeconomics Annual*.
- Kaplan, G., B. Moll and G. Violante (2018), "Monetary Policy According to HANK," *American Economic Review*.
