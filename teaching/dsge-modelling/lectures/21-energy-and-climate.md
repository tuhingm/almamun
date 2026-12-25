# Lecture 21 — Energy and Climate

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Add fossil energy as an input, a carbon tax with revenue rebated, a slowly decaying carbon stock and damages to output.
- Report what a doubling of the carbon tax does to emissions, output, hours, investment and consumption, on impact and over 40 quarters.
- Compare the long-run (steady-state) effect of a permanent doubling for different damage parameters \(d\), and say how much of the cost avoided damages repay.
- State what the model says and what it does not: all parameters are illustrative.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If the carbon tax doubles, how much do emissions fall, how much does output fall, and how much of the loss do avoided damages pay back?\
**Model:** Real business cycle economy with fossil energy as a production input, a tax on energy with revenue rebated lump-sum, a slowly decaying stock of carbon, and damages to output that depend on the stock.\
**Data:** none; calibration only, illustrative. **Software:** Dynare (`climate.mod`) and Python for the steady-state comparisons.\
**Verified in this lecture:** the table of checks below. The damage parameter is *not* estimated, and the model gives no welfare conclusion.

</div>





<div class="remark" markdown="1">

**Story: The diesel drums**

Rafi’s father keeps four drums of diesel behind the net shed. This year the price has gone up, and there is talk of a levy on top of it, the kind that the Mainland has begun to call a carbon tax.

“It changes nothing,” he says, a little defensive, a little afraid. “The boat needs diesel. I will pay more and catch the same.” Then, after a moment: “Unless I go out less. Or take the old sail.”

Ayesha writes: *Ask by how much he would adjust, not whether.* It is the elasticity that matters, and it is a number she can only get from a model that lets him choose.

</div>



## Meet the energy user

**The firm** produces with capital, labour and fossil energy \(E_t\), \(Y_t=e^{-d(S_{t-1}-\bar S)}K_{t-1}^{\alpha}L_t^{1-\alpha-\gamma}E_t^{\gamma}\), with \(\gamma=0.04\) as the energy share. It buys energy at a price \(p_e(1+\tau_t)\) with \(p_e=1\) and a baseline tax \(\bar\tau=0.20\). **The government** rebates the tax revenue in a lump sum. **The household** is as in Lecture 18’s saver. **Nature** turns emissions \(e_t=E_t\) into a stock \(S_t=\rho_SS_{t-1}+e_t\) with \(\rho_S=0.99\), and the stock lowers productivity by \(d(S-\bar S)\) in logs, where \(\bar S\) is the baseline level, so that damages are zero at the baseline. The experiment is a doubling of the tax rate (\(\tau\) from 0.20 to 0.40), fading with persistence \(0.98\), and, separately, a permanent doubling.

## The problem written out, and read back

The energy demand condition is 

\[p_e(1+\tau_t)=\gamma\,\frac{Y_t}{E_t},\]

 read as: *“the firm buys energy until the extra output from one more unit equals what it costs, tax included.”* The rest is the standard growth model: an Euler equation \(1/C_t=\beta\mathbb{E}_t[(r^k_{t+1}+1-\delta)/C_{t+1}]\), labour supply \(\chi L^\varphi=w/C\), wages and the return to capital equal to marginal products, \(K_t=(1-\delta)K_{t-1}+I_t\), and the resource constraint \(Y_t=C_t+I_t+p_eE_t\), in which the tax does not appear because the revenue is returned.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** Energy has no substitutes except in output; there is no clean-energy sector, no investment in abatement, no international trade in carbon, and no uncertainty about the climate. Damages are a simple function of the stock and the parameter \(d\) is an illustrative number, not an estimate. The tax is ad valorem on energy and the rebate is lump-sum, so there is no distortion from how the revenue is used. The model is *not* an integrated assessment model, and the numbers below are not a social cost of carbon.

</div>



## The count and the calibration

The model has 12 equations in 12 unknowns (\(C,L,K,I,Y,E,w,r^k,S,e,\tau,\log\tau\)): Euler, labour supply, production, wage, return, energy demand, capital, resources, emissions, carbon stock, and two equations for the tax.

| Parameter                       | Value                | Meaning (all values illustrative)                                            |
|:--------------------------------|:---------------------|:-----------------------------------------------------------------------------|
| \(\beta,\alpha,\delta,\varphi\) | 0.99, 0.33, 0.025, 1 | standard values of this course                                                 |
| \(\gamma\)                      | 0.04                 | energy’s share of output (a free choice)                                     |
| \(\bar\tau\)                    | 0.20                 | baseline carbon tax                                                          |
| \(\rho_S,\ d\)                  | 0.99, 0.01           | persistence of the carbon stock; damage per unit of the stock above baseline |
| \(\rho_\tau\)                   | 0.98                 | persistence of the tax shock                                                 |

## The Dynare file

```matlab
// climate.mod -- RBC economy with fossil energy as an input, a carbon tax (revenue rebated lump-sum), an emissions stock and damages.
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
var C L K I Y E w rk S em tau ltau;
varexo e_t;
parameters beta alpha gam delta phi pe taubar zeta rhoS dam rho_t chi Lss rkss Yss Kss Ess Css Sbar;
beta = 0.99;  alpha = 0.33;  gam = 0.04;  delta = 0.025;  phi = 1;
pe = 1;                    // price of fossil energy before tax (units of output)
taubar = 0.20;             // ad valorem carbon tax in the baseline
zeta = 1;                  // emissions per unit of energy
rhoS = 0.99;               // persistence of the carbon stock (quarterly)
dam  = 0.01;               // damage to output per unit of the carbon stock above its baseline level (illustrative)
rho_t = 0.98;              // persistence of the tax shock
Lss  = 1/3;  rkss = 1/beta - 1 + delta;
Yss  = ((alpha/rkss)^alpha*(gam/(pe*(1+taubar)))^gam*Lss^(1-alpha-gam))^(1/(1-alpha-gam));
Kss  = alpha*Yss/rkss;  Ess = gam*Yss/(pe*(1+taubar));  Css = Yss - delta*Kss - pe*Ess;
Sbar = zeta*Ess/(1-rhoS);
chi  = (1-alpha-gam)*Yss/Lss/(Css*Lss^phi);
model;
  1/C = beta*(1/C(+1))*(rk(+1) + 1 - delta);                         // Euler equation
  chi*L^phi = w/C;                                                   // labour supply
  Y = exp(-dam*(S(-1)-Sbar))*K(-1)^alpha*L^(1-alpha-gam)*E^gam;      // production with climate damage
  w = (1-alpha-gam)*Y/L;  rk = alpha*Y/K(-1);                        // factor prices
  pe*(1+tau) = gam*Y/E;                                              // energy demand, tax-inclusive price
  K = (1-delta)*K(-1) + I;                                           // capital
  Y = C + I + pe*E;                                                  // resources (tax revenue is rebated)
  em = zeta*E;                                                       // emissions
  S = rhoS*S(-1) + em;                                               // carbon stock
  tau = taubar*exp(ltau);  ltau = rho_t*ltau(-1) + e_t;              // carbon tax
end;
steady_state_model;
  L = Lss; rk = rkss; Y = Yss; K = Kss; E = Ess; C = Css; I = delta*Kss; w = (1-alpha-gam)*Yss/Lss;
  em = zeta*Ess; S = Sbar; tau = taubar; ltau = 0;
end;
shocks;
  var e_t; stderr 0.693147;   // log 2: the tax rate doubles on impact (the shock is ln 2; the tax then fades with persistence 0.98)
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
```

```text
Residuals of the static equations:
Equation number  1: 1    :       0.000000
Equation number  2: 2    :       0.000000
Equation number  3: Y    :       0.000000
Equation number  4: w    :       0.000000
Equation number  5: rk   :       0.000000
Equation number  6: 6    :       0.000000
Equation number  7: K    :       0.000000
Equation number  8: 8    :       0.000000
Equation number  9: em   :       0.000000
Equation number 10: S    :       0.000000
Equation number 11: tau  :       0.000000
Equation number 12: ltau :       0.000000
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
          0.9554           0.9554                0
            0.98             0.98                0
          0.9895           0.9895                0
           1.058            1.058                0
       7.772e+22        7.772e+22                0

There are 2 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition is verified.
```

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                       | What it tests                                                                                                                                          | Result                     |
|:----------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------|:---------------------------|
| Steady state                | closed form (Dynare) versus numerical solve (Python), five variables, max relative gap                                                                 | 5e-13                      |
| Long-run elasticities       | Python finite-difference derivative of the steady state versus Dynare’s near-permanent response (\(\rho=0.99995\), quarter 1150): \(E,Y,C,S\), max gap | 8e-04                      |
| Nonlinear path, 7% tax rise | perfect foresight versus first order: \(E,Y,C,K\), max gap (pp)                                                                                        | 0.028, 0.002, 0.001, 0.001 |
| Nonlinear path, doubled tax | same                                                                                                                                                   | 2.824, 0.233, 0.061, 0.116 |

The *steady-state comparison* solves the whole steady state again in Python, with damages included, by numerical root-finding (largest residual 3e-16). The *long-run elasticities* compare the derivative of that Python steady state with respect to the tax rate to the Dynare response, in the far future, to a near-permanent tax shock; this tests the dynamics, not only the steady state. The elasticities of emissions, output and consumption with respect to the tax rate are \(-0.173\), \(-0.006\) and \(+0.001\) (Python) against \(-0.173\), \(-0.006\) and \(+0.001\) (Dynare). I did not hand-linearise the model.

## Reading the output

![Responses to a doubling of the carbon tax that fades with persistence 0.98, per cent of steady state, first order. Dynare 6.0.](../figs/ch21_cl_irf.png)

| Permanent doubling of the tax: steady-state change (per cent) | Emissions \(E\) | Carbon stock \(S\) | Output \(Y\) | Consumption \(C\) | Hours \(L\) |
|:--------------------------------------------------------------|----------------:|-------------------:|-------------:|------------------:|------------:|
| \(d=0.01\) (baseline)                                         |      \(-14.82\) |         \(-14.82\) |    \(-0.62\) |         \(+0.03\) |   \(-0.32\) |
| \(d=0\) (no damages)                                          |      \(-15.40\) |         \(-15.40\) |    \(-1.29\) |         \(-0.65\) |   \(-0.32\) |
| \(d=0.5\)                                                     |       \(-5.03\) |          \(-5.03\) |   \(+10.80\) |        \(+11.52\) |   \(-0.32\) |



<div class="remark" markdown="1">

**Read this first**

**Emissions fall far more than output.** On impact the doubled tax lowers emissions by \(-12.31\)% and output by \(-0.76\)%, hours by \(-0.42\)% and investment by \(-1.76\)%; consumption *rises* by \(+0.09\)% (possibly because less is spent on energy and less is invested; I did not isolate the reason). After 40 quarters, emissions are \(-5.60\)% below baseline, output \(-0.34\)% and consumption \(-0.15\)%, and the carbon stock is only \(-2.76\)% lower, because it decays slowly. After 200 quarters the stock is \(-1.37\)% lower and output \(+0.05\)%.

**The permanent doubling** (table above, nonlinear steady-state comparison): emissions fall by \(-14.82\)% and output by \(-0.62\)%, with consumption \(+0.03\)% in the baseline. With no damages (\(d=0\)) the long-run cost is \(-1.29\)% of output and \(-0.65\)% of consumption; so the damages at \(d=0.01\) pay back a part of the cost (the carbon stock falls by \(-14.82\)%, the same as emissions). With \(d=0.5\), fifty times larger, avoided damages *raise* output in the long run by \(+10.80\)%. The sign of the long-run output change depends entirely on a parameter that I have chosen and not estimated. I make no claim about which is right, and the figures say nothing about welfare.

**The answer to the prediction in Lecture 20’s Level-up**: in this model emissions fall by roughly sixteen times as much as output on impact (\(-12.31\)% against \(-0.76\)%); a statement about the model and about \(\gamma=0.04\), which is the energy share I chose.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We introduce fossil energy as an input to production in a real business cycle model and study a doubling of an ad valorem carbon tax, with revenue rebated lump-sum. Under illustrative parameters (energy share 4%, baseline tax 20%), emissions fall by \(-12.31\)% and output by \(-0.76\)% on impact. In the steady state of a permanent doubling, emissions fall by \(-14.82\)% and output by \(-0.62\)% with a damage coefficient of 0.01 and by \(-1.29\)% without damages. The damage coefficient is not estimated, and its value determines whether long-run output rises or falls; we report no welfare calculation.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A mistyped parameter** (`gam_`):

```text
Equation number  1: 1    :            NaN
Equation number  2: 2    :            NaN
Equation number  3: Y    :            NaN
Equation number  4: w    :            NaN
Equation number  5: rk   :            NaN
Equation number  6: 6    :            NaN
Equation number  7: K    :            NaN
Equation number  8: 8    :            NaN
Equation number  9: em   :            NaN
Equation number 10: S    :            NaN
ERRMSG: The steady state has NaNs or Inf.
```

**2. A carbon stock with no decay** (\(\rho_S=1\)), whose steady state is infinite:

```text
Equation number  3: Y    :            NaN
Equation number 10: S    :            NaN
ERRMSG: The steady state has NaNs or Inf.
```

**3. An energy share of 0.9:**

```text
STEADY-STATE RESULTS:
There are 3 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: no stable equilibrium.
```

**4. A missing semicolon:**

```text
ERROR: v_brk_11.mod: line 25, col 3: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

**5. A carbon stock that grows without bound** (\(\rho_S=1.02\)):

```text
STEADY-STATE RESULTS:
There are 3 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition ISN'T verified!
ERRMSG: Blanchard & Kahn conditions are not satisfied: no stable equilibrium.
```

**6. A negative baseline tax** (\(\bar\tau=-2\)): the steady-state file gives up.

```text
ERRMSG: The steadystate file did not compute the steady state
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and pass the Blanchard–Kahn test**

**Silent error 1: the tax left out of the energy demand condition** (the baseline tax is used instead of the current one). The model solves, the steady state is unchanged, and the shock does nothing: emissions change by \(+0.00\)% and output by \(+0.00\)%. The largest gap to the correct model is 12.312 points. The experiment was silently switched off.

**Silent error 2: damage at \(S_t\) instead of \(S_{t-1}\).** Output after 40 quarters is \(-0.343\)% against \(-0.345\)%; largest gap 0.005 points.

**Silent error 3: emissions at \(E_{t-1}\).** Impact response of emissions \(-12.31\)% (unchanged), but after 40 quarters the carbon stock is \(-2.73\)% against \(-2.76\)%, and the largest gap is 0.123 points.

**Silent error 4: no damages** (\(d=0\)). Output after 40 quarters is \(-0.451\)% against \(-0.345\)%.

**Silent error 5: a damage coefficient of 0.5.** Output after 40 quarters is \(+3.674\)% against \(-0.345\)%; the sign has changed. The model solves and gives no hint.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“How did you choose the damage coefficient?”* I did not estimate it. The chapter shows that the sign of the long-run effect on output depends on it, and a paper needs a defensible source.

2.  *“Energy cannot be substituted by clean sources in your model.”* Correct. It lowers the elasticity of emissions with respect to the tax, and I do not know by how much.

3.  *“Revenue is rebated lump-sum.”* Yes; using the revenue to cut a distortionary tax would change the output response, in a way I have not computed.

4.  *“A 20% baseline tax is arbitrary.”* It is. The elasticities are computed at that point.

5.  *“Is this welfare-improving?”* Not computed. Lecture 23 shows how a welfare calculation is done in a model of this kind.

</div>





<div class="remark" markdown="1">

**Story: The drums**

Rafi’s father cuts his diesel use by a little more than Ayesha would have guessed, and when she shows him that in the model the number is a choice and not a law, he looks at her for a while, with something like respect.

“Your model says I fish a little less,” he says. “And you say it does not know what the sea will do.”

“Yes,” she says. “It does not.”

“Then keep writing it down,” he says, not unkindly, “the part about what it does not know. That is the part I would read.”

</div>





<div class="remark" markdown="1">

**Level up**

Part V ends here. In Part VI the question changes: from *what does the model say* to *how well do we solve it*. Lecture 22 asks what a first-order solution misses. **Predict:** in the banking model of Lecture 16, where the first-order solution missed the nonlinear path by 2.67 points of net worth for a 5% shock, will a second-order solution close most of that gap?

</div>

## Problem set
1. The lecture reports that the elasticity of emissions with respect to the tax rate is \(-0.173\). Use it to compute the fall in emissions for a permanent 100% rise in the tax by the linear approximation, and compare with the nonlinear steady-state result in the table (\(-14.82\%\) for \(d=0.01\)). Why do they differ?
2. After a doubling of the tax with persistence 0.98, emissions fall by 12.31% on impact and output by 0.76%, a ratio of about 16. Explain why emissions fall by so much more than output.
3. Consumption rises slightly (+0.09%) after the shock. The lecture says it did not isolate the reason. Propose two candidate explanations and say what experiment would separate them.
4. In the permanent comparison, output falls by 0.62% with the baseline damages (\(d=0.01\)) and 1.29% with \(d=0\), and rises by 10.80% for \(d=0.5\). Explain what \(d\) does and why the sign of the output effect flips.
5. The first-order and nonlinear paths differ by 2.82 pp for a doubled tax but by only 0.028 pp for a 7% rise. What does this imply for the numbers you report?

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The linear approximation gives \(-0.173\times100=-17.3\%\). The nonlinear comparison gives \(-14.82\%\). They differ because the elasticity is a local derivative at the baseline tax, and a 100% rise is far from local: the response is convex in the tax. This is also why the first-order and nonlinear paths in the lecture differ by 2.82 pp for a doubling.

**2.** Energy is a small input with a cost share \(\gamma=0.04\) (the lecture's choice); firms can substitute capital and labour for it, so a 12% fall in energy use reduces output by much less. The ratio of about 16 is a property of the model and of \(\gamma\).

**3.** Two candidates: (a) less is spent on energy, leaving more to consume; (b) investment falls (\(-1.76\%\)), so more output is consumed on impact. An experiment to separate them: rerun with the investment decision fixed (capital held constant), or rebate the revenue differently and see whether consumption still rises.

**4.** \(d\) scales the damage that the carbon stock does to output. With \(d=0\) the tax is pure cost: output \(-1.29\%\), consumption \(-0.65\%\). With \(d=0.01\) the lower stock (\(-14.82\%\)) repays part of it (output \(-0.62\%\)). With \(d=0.5\), damages are so large that cutting the stock raises output by 10.80%. It is the size of \(d\) that decides the sign, and \(d=0.5\) is a value for the exercise, not an estimate.

**5.** For a small tax change, first-order results are accurate; for a doubling they are not, so numbers for large changes should come from the nonlinear model (the steady-state comparison or perfect foresight) and be reported as such.
</details>

## Computational lab

### Lab 21.1 — A carbon tax in an RBC economy

*Software:* MATLAB or Octave with Dynare 6; Python for the steady-state comparisons. File `climate.mod`.

1. Run `climate.mod` with a tax shock that doubles \(\tau\) and fades with persistence 0.98. Report the impact responses of emissions, output, hours, investment and consumption.
2. Compute the permanent steady-state comparison for \(d=0,0.01,0.5\) with a numerical root-finder.

*Starter*

```matlab
dynare climate noclearall
% TODO: oo_.irfs.E_e_tau(1), Y_e_tau(1), L_e_tau(1), I_e_tau(1), C_e_tau(1)   (names follow the var list)
% TODO: shock size so that tau doubles on impact (tau_bar = 0.20 -> shock of 100 per cent)
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Reported in Lecture 21 (Dynare 6, first order): doubling of the tax with persistence 0.98: impact emissions \(-12.31\%\), output \(-0.76\%\), hours \(-0.42\%\), investment \(-1.76\%\), consumption \(+0.09\%\); after 40 quarters emissions \(-5.60\%\), output \(-0.34\%\), consumption \(-0.15\%\).

Permanent doubling of the tax, steady-state change (per cent):

| | Emissions | Carbon stock | Output | Consumption | Hours |
|---|---:|---:|---:|---:|---:|
| \(d=0.01\) (baseline) | −14.82 | −14.82 | −0.62 | +0.03 | −0.32 |
| \(d=0\) (no damages) | −15.40 | −15.40 | −1.29 | −0.65 | −0.32 |
| \(d=0.5\) | −5.03 | −5.03 | +10.80 | +11.52 | −0.32 |

The steady state computed in Python and in Dynare agree to \(5\times10^{-13}\) (relative gap). The nonlinear path differs from first order by 0.028 pp for a 7% tax rise and 2.82 pp for a doubling. The calibration (energy share 0.04, baseline tax 0.20) is illustrative; the lecture says the figures are properties of this model and not predictions.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 21, *Energy and Climate*, in *From Decision to Dynamics* (PDF, page 138)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=138) · [Part V, Frictions and Sectors](../../../dsge-book/index.html#part-V)

**Dynare models:** [`climate.mod`](../code/dynare/climate.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch21.py`](../code/scripts/an_ch21.py) · [`run_ch21.m`](../code/scripts/run_ch21.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-climate">Energy, carbon tax and climate damages</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=green">Build your own: energy and carbon tax</a> (Model Maker)</p></div>

<!--/course-links-->

## Further reading
- Golosov, M., J. Hassler, P. Krusell and A. Tsyvinski (2014), "Optimal Taxes on Fossil Fuel in General Equilibrium," *Econometrica*.
- Nordhaus, W. (2017), "Revisiting the Social Cost of Carbon," *Proceedings of the National Academy of Sciences*.
- Annicchiarico, B. and F. Di Dio (2015), "Environmental Policy and Macroeconomic Dynamics in a New Keynesian Model," *Journal of Environmental Economics and Management*.
- Heutel, G. (2012), "How Should Environmental Policy Respond to Business Cycles?," *Review of Economic Dynamics*.
