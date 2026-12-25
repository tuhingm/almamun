# Lecture 19 — Search and Matching

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Write the Diamond–Mortensen–Pissarides model with free entry of vacancies and Nash bargaining or a rigid wage, and count its 11 equations.
- Derive the elasticity of labour-market tightness with respect to productivity and show how the flow value of unemployment \(b\) governs it.
- Explain the Shimer puzzle with numbers: the model's volatility of tightness relative to productivity against what a calibration with \(b=0.955\) or a rigid wage delivers.
- Read a Beveridge-curve correlation and say what it does and does not show.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If productivity rises by one per cent, how much do vacancies and unemployment move, and what does the answer depend on?\
**Model:** Diamond–Mortensen–Pissarides search and matching with free entry of vacancies and either Nash bargaining or a rigid wage.\
**Data:** none; calibration only, illustrative. **Software:** Dynare (`dmp.mod`).\
**Verified in this lecture:** the table of checks below. The model has no capital, no prices and no policy; it isolates one channel.

</div>





<div class="remark" markdown="1">

**Story: The notice board**

At the harbour there is a wooden board where boats post for crew. Ayesha has watched it for two weeks. Some notices stay up until the paper curls; some men stand beside the board all morning without asking anyone.

“They are not lazy,” Rafi’s father says, following her eyes, a flash of anger on his face at the thought. “The ones who are hiring want a man who knows the south channel, and the ones who are looking have never fished it.” He shrugs. “It takes time. It always takes time.”

She had been thinking of the labour market as a price, a wage that clears it. The board is not a price. It is a place where two kinds of people fail to find each other, and the failing is costly to both.

</div>



## Meet the market

**The searchers** are unemployed workers; at the start of each quarter their number is \(u^s_t=1-(1-s)n_{t-1}\), the jobless plus those who have just lost a job (separation rate \(s=0.1\)). **The firms** post vacancies \(v_t\) at a cost \(\kappa\) each. **The matching function** turns searchers and vacancies into matches, \(m_t=\mu(u^s_t)^{\xi}v_t^{1-\xi}\) with \(\xi=0.5\). Tightness is \(\theta_t=v_t/u^s_t\); a vacancy is filled with probability \(q_t=m_t/v_t\) and a searcher finds a job with probability \(f_t=m_t/u^s_t\). **The bargain** splits the surplus of a match: the worker gets a share \(\eta=0.5\) (Nash), or the wage is fixed. **Luck** is productivity \(a_t\) with persistence 0.95.

## The problem written out, and read back

**Free entry.** A vacancy is posted until its expected profit is zero: 

\[\frac{\kappa}{q_t}=\beta\,\mathbb{E}_t\Bigl[(a_{t+1}-w_{t+1})+(1-s)\frac{\kappa}{q_{t+1}}\Bigr],\]

 read as: *“the cost of finding a worker, \(\kappa/q\), equals the discounted profit of a filled job: what the worker produces minus what she is paid, plus the saved cost of not having to find another worker next quarter if she stays.”*

**The wage.** Nash bargaining gives 

\[w_t=\eta\,(a_t+\kappa\theta_t)+(1-\eta)\,b,\]

 read as: *“the worker gets her share \(\eta\) of what she produces and of the vacancy costs the firm saves by not searching, and the rest is her outside option, \(b\), the flow value of being unemployed.”* The second form of the model replaces this with \(w_t=\bar w\), the steady-state wage.

**Law of motion.** \(n_t=(1-s)n_{t-1}+m_t\) and \(u_t=1-n_t\).



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** Hours are fixed, there is no capital, and the worker’s outside option \(b\) is a constant. There is no on-the-job search and no wage rigidity other than the one extreme case. The model abstracts from the government: unemployment insurance would enter through \(b\), and I do not model it. The calibration targets one steady state (a job-finding rate of 0.5 a quarter, tightness 1, separation 0.1), so the model says nothing about whether those numbers fit any real labour market.

</div>



## The count and the calibration

The model has 11 equations in 11 unknowns (\(u^s,v,m,n,u,\theta,q,f,w,a,\log a\)): searchers; matches; employment; unemployment; tightness; the two probabilities; free entry; the wage; and the two equations of the productivity process.

| Parameter                  | Value                | Meaning (all values illustrative)                                                                                                   |
|:---------------------------|:---------------------|:------------------------------------------------------------------------------------------------------------------------------------|
| \(\beta,\ s,\ \xi,\ \eta\) | 0.99, 0.10, 0.5, 0.5 | discount factor; separation rate; matching elasticity; workers’ bargaining share                                                    |
| \(f,\ \theta\)             | 0.5, 1               | targets: job-finding rate and tightness in the steady state                                                                         |
| \(b\)                      | 0.40 or 0.955        | flow value of unemployment; the second value is the one that Hagedorn and Manovskii (2008) use to raise the volatility of tightness |
| \(\mu,\ \kappa\)           | *implied*            | matching efficiency and vacancy cost, from the targets                                                                              |
| \(\rho_a\)                 | 0.95                 | persistence of productivity                                                                                                         |

The vacancy cost solves \(\kappa=q\beta(1-\eta)(1-b)/(1-\beta(1-s)+q\beta\eta\theta)\) at the targets. It is 0.417 for \(b=0.40\) and 0.031 for \(b=0.955\). Both calibrations hit the same targets, with unemployment of 9.1% after matching. That is the point: they are the same economy in steady state and differ only in how close the worker’s outside option is to what she produces.

## The Dynare file

```matlab
// dmp.mod -- search and matching (Diamond-Mortensen-Pissarides) with Nash bargaining or a rigid wage. Quarterly, illustrative.
// Nonlinear model; Dynare takes the first-order approximation.
var us v m n u th q f w a la;
varexo e_a;
parameters beta s xi eta b ft tht mu kappa wbar rig rho_a;
beta = 0.99;  s = 0.10;       // separation rate per quarter
xi   = 0.5;                   // matching elasticity with respect to unemployed searchers
eta  = 0.5;                   // workers' bargaining weight
b    = 0.40;                  // flow value of unemployment (relative to productivity 1); 0.955 in the Hagedorn-Manovskii calibration
ft   = 0.5;  tht = 1;         // targets: job-finding rate and labour-market tightness in the steady state
rig  = 0;                     // 0 = Nash bargaining, 1 = rigid wage at its steady-state value
rho_a = 0.95;
// closed forms for the efficiency of matching, the vacancy cost and the rigid wage
mu    = ft/tht^(1-xi);
kappa = mu*tht^(-xi)*beta*(1-eta)*(1-b)/(1-beta*(1-s)+mu*tht^(-xi)*beta*eta*tht);
wbar  = eta*(1+kappa*tht) + (1-eta)*b;
model;
  us = 1 - (1-s)*n(-1);                                       // searchers at the start of the period
  m  = mu*us^xi*v^(1-xi);                                     // matches
  n  = (1-s)*n(-1) + m;                                       // employment
  u  = 1 - n;                                                 // unemployment after matching
  th = v/us;                                                  // tightness
  q  = m/v;                                                   // probability a vacancy is filled
  f  = m/us;                                                  // probability a searcher finds a job
  kappa/q = beta*((a(+1) - w(+1)) + (1-s)*kappa/q(+1));       // free entry of vacancies
  w  = rig*wbar + (1-rig)*(eta*(a + kappa*th) + (1-eta)*b);   // Nash bargaining or rigid wage
  la = rho_a*la(-1) + e_a;  a = exp(la);
end;
steady_state_model;
  a = 1; la = 0; th = tht; f = ft; n = ft/(s + ft*(1-s)); u = 1 - n; us = 1 - (1-s)*n;
  v = th*us; m = f*us; q = m/v; w = eta*(1 + kappa*th) + (1-eta)*b;
end;
shocks;
  var e_a; stderr 0.01;       // a 1% rise in productivity
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
```

```text
Residuals of the static equations:
Equation number  1: us :       0.000000
Equation number  2: m  :       0.000000
Equation number  3: n  :       0.000000
Equation number  4: u  :       0.000000
Equation number  5: th :       0.000000
Equation number  6: q  :       0.000000
Equation number  7: f  :       0.000000
Equation number  8: 8  :       0.000000
Equation number  9: w  :       0.000000
Equation number 10: la :       0.000000
Equation number 11: a  :       0.000000
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
            0.45             0.45                0
            0.95             0.95                0
           2.525            2.525                0
       4.905e+16       -4.905e+16                0
             Inf              Inf                0

There are 3 eigenvalue(s) larger than 1 in modulus for 3 forward-looking variable(s)
The rank condition is verified.
```

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                                  | What it tests                                                                                                                                                                                                             | Result                                |
|:---------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------------------------------|
| Steady-state residuals                 | closed-form steady state in all 11 equations                                                                                                                                                                              | 0.000000 in all 11                    |
| Elasticity, three ways                 | \(\mathrm d\log\theta/\mathrm d\log a\) for a permanent change at \(b=0.40\) and \(b=0.955\): formula, numerical steady-state solve, Dynare impact response (temporary shock, so only the first two should agree exactly) | 1.97, 1.97, 1.81; 26.23, 26.23, 24.13 |
| Near-permanent shock (\(\rho=0.9999\)) | Dynare long-horizon ratio of the responses of \(\log\theta\) and \(\log a\) (quarter 1200), same two calibrations                                                                                                         | 1.97, 26.23                           |
| Nonlinear path, 1% shock               | perfect foresight versus first order: \(\theta,u,v\) (max gap, pp)                                                                                                                                                        | 0.011, 0.006, 0.011                   |
| Nonlinear path, 10% shock              | same                                                                                                                                                                                                                      | 1.119, 0.616, 1.119                   |

The elasticity of tightness with respect to productivity has an exact formula for a permanent shock, found by differentiating the steady-state free-entry condition: 

\[\varepsilon_{\theta,a}=\frac{(1-\eta)\,a}{\xi\bigl[(1-\eta)(a-b)-\eta\kappa\theta\bigr]+\eta\kappa\theta},\]

 which is 1.97 at \(b=0.40\) and 26.23 at \(b=0.955\). A numerical steady-state solve finds the same numbers (1.97 and 26.23), and so does the Dynare solution of a near-permanent shock far into the future (1.97 and 26.23), which tests the dynamics, not only the steady state. I wanted to test a permanent shock with Dynare’s perfect-foresight solver as well, and the attempt failed: Dynare forces the terminal state back to the original steady state, so it cannot represent a permanent change in a unit-root process. That check is therefore not reported.

## Reading the output

![Responses to a 1% rise in productivity (\(\rho=0.95\)), in per cent of steady state, for three versions of the model. Dynare 6.0.](../figs/ch19_dm_irf.png)

| Calibration            | sd \(a\) | sd \(u\) | sd \(v\) | sd \(\theta\) | sd \(w\) | corr\((u,v)\) |
|:-----------------------|---------:|---------:|---------:|--------------:|---------:|--------------:|
| Nash, \(b=0.40\)       |     3.20 |     5.12 |     3.72 |          5.80 |     3.09 |         -0.93 |
| Nash, \(b=0.955\)      |     3.20 |    68.32 |    49.58 |         77.28 |     2.83 |         -0.93 |
| Rigid wage, \(b=0.40\) |     3.20 |    41.63 |    30.21 |         47.09 |     0.00 |         -0.93 |



<div class="remark" markdown="1">

**Read this first**

**The Shimer puzzle in numbers.** With Nash bargaining and \(b=0.40\), a 1% rise in productivity raises tightness by \(+1.81\)% on impact, vacancies by \(+1.81\)%, the job-finding rate by \(+0.90\)% and lowers unemployment by \(-0.90\)% on impact (by \(-1.40\)% at its lowest, in quarter 4). The wage rises by \(+0.97\)%, almost as much as productivity: the bargain passes most of the gain to the worker, so the firm’s profit rises little and few vacancies are created. This is a small response. With \(b=0.955\), the same shock raises tightness by \(+24.13\)%, and unemployment falls by \(-18.66\)% at its lowest. With a rigid wage the response is \(+14.70\)% on impact and \(-11.37\)% for unemployment. The two cures work through the same channel: they make the firm’s profit move more than one for one with productivity.

**Second moments.** In the stationary simulation (see the table), the standard deviation of tightness is 1.8 times that of productivity in the first calibration, 24.1 times in the second and 14.7 times with a rigid wage. In all three the correlation between unemployment and vacancies is \(-0.93\): the model produces a downward-sloping Beveridge curve, because productivity moves them in opposite directions. I do not compare these numbers with data; that would require real data, a choice of filter, and a calibration I have not justified.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We study a Diamond–Mortensen–Pissarides model with free entry. Under illustrative parameters and Nash bargaining with a flow value of unemployment of 0.40, tightness rises by \(+1.81\)% on impact in response to a 1% productivity shock; with \(b=0.955\) it rises by \(+24.13\)%, and with a rigid wage by \(+14.70\)%. In all cases the model implies a negative correlation between unemployment and vacancies (\(-0.93\)). We do not claim that either calibration fits the data; the elasticity of tightness with respect to productivity is 1.97 and 26.23 in the two calibrations, from the analytic formula, which the numerical solution reproduces.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A mistyped variable** (`kapa`):

```text
ERROR: v_brk_8.mod: line 25, cols 3-6: Unknown symbol: kapa
ERRMSG: Dynare: preprocessing failed
```

**2. A missing semicolon:**

```text
ERROR: v_brk_14.mod: line 22, cols 3-4: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

**3. A wage equation that disagrees with the steady state** (worker’s share of the surplus written as \(1-\eta\) with \(\eta=0.4\)):

```text
ERRMSG: The steadystate file did not compute the steady state
```

The steady-state block caught it.

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and pass the Blanchard–Kahn test**

**Silent error 1: an error that \(\eta=0.5\) cannot see.** Writing the wage as \((1-\eta)(a+\kappa\theta)+\eta b\) instead of \(\eta(a+\kappa\theta)+(1-\eta)b\) with \(\eta=0.5\) solves and is, exactly, the same model:

```text
STEADY-STATE RESULTS:
There are 3 eigenvalue(s) larger than 1 in modulus for 3 forward-looking variable(s)
The rank condition is verified.
(solved without error)
```

The mistake is real, and it would be exposed the moment \(\eta\) changed (the previous break shows that at \(\eta=0.4\)). A symmetric calibration hides it.

**Silent error 2: a bargaining share above one** (\(\eta=1.5\)). The model solves, unemployment is \(+9.09\)% as before, but the steady-state wage is 1.038, above productivity (which is 1): firms would lose money on every worker and still post vacancies. The solver does not know that this is absurd.

**Silent error 3: a job-finding probability above one** (\(f=1.2\)). The model solves, and unemployment in steady state is \(-1.69\)%, negative.

**Silent error 4: a discount factor above one** (\(\beta=1.01\)). The steady state is unchanged and the model passes; tightness responds by \(+1.77\)% on impact instead of \(+1.81\)%, and the largest difference in the responses of \(\theta\), \(u\), \(v\) over 40 quarters is 0.04 points.

**Silent error 5: the wrong matching exponents** (\(\mu u^{1-\xi}v^{\xi}\)). Because tightness is 1 in the steady state, the steady state is unchanged. The impact response of tightness is \(+1.81\)% against \(+1.81\)%: the same to two decimals, the largest difference is 0.00 points. This is invisible because \(\xi=0.5\) again. With another elasticity it would not be.

**Silent error 6: current instead of next-period values in free entry.** The responses are \(+1.83\)% against \(+1.81\)% on impact and differ by at most 0.02 points.

**Silent error 7: \(\beta=0.5\).** Tightness responds by \(+2.64\)% instead of \(+1.81\)%, and the largest gap is 0.83 points. This one is visible, but only if you know what to compare with.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Setting \(b=0.955\) is a normalisation that does all the work.”* Yes: the elasticity of tightness rises from 1.97 to 26.23 through that one parameter. A paper should say what \(b\) stands for and defend the value.

2.  *“Rigid wages are ad hoc.”* In this model the rigid wage is an extreme assumption chosen to show what wage flexibility does. A paper should use a bargaining or wage-setting protocol with a reason.

3.  *“Does the calibration of \(\mu\) and \(\kappa\) matter?”* They are implied by the targets; changing the targets changes them. I have not tested the sensitivity.

4.  *“What about the cost of hiring other than vacancies?”* Not modelled; the elasticity depends on that choice.

5.  *“Hours do not adjust.”* Correct; the extensive margin is the only one.

</div>





<div class="remark" markdown="1">

**Story: What the board does not show**

Ayesha spends an afternoon counting notices. The ones that stay up longest are not the ones with the lowest pay. They are the ones that ask for the most particular men.

She writes in the margin of her notes: *unemployment is not only a price that fails to clear. It is a place where people who are not alike cannot yet find each other.* She does not know whether this is a model result or a sentimental one, feels a little embarrassed by it, and decides to leave it where it is.

</div>





<div class="remark" markdown="1">

**Level up**

So far every household has been either like everyone else (the representative one) or not able to save at all (hand to mouth). Lecture 20 puts both in the same economy with sticky prices. **Predict:** if a fraction of households cannot save, will the Taylor principle (\(\phi_\pi>1\)) still be enough to give a unique equilibrium?

</div>

## Problem set
1. The job-finding rate is \(f=\mu\theta^{1-\xi}\) with tightness \(\theta=v/u\). Explain why a rise in vacancies lowers the vacancy-filling rate and raises the job-finding rate.
2. The elasticity of tightness to productivity is \(\varepsilon_{\theta,a}=\frac{(1-\eta)a}{\xi[(1-\eta)(a-b)-\eta\kappa\theta]+\eta\kappa\theta}\), which is 1.97 at \(b=0.40\) and 26.23 at \(b=0.955\). Explain why a high \(b\) raises it so much.
3. A 1% rise in productivity raises the wage by 0.97% with Nash bargaining and \(b=0.40\). Use this to explain why tightness responds by only 1.81%.
4. Under a rigid wage, tightness rises by 14.70%. What is the cost of the rigid-wage fix, and what does the model not tell you about whether wages are rigid?
5. In all three calibrations corr\((u,v)=-0.93\). Why is it the same, and what would a different correlation require?

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** More vacancies per unemployed worker (higher \(\theta\)) make it easier for a worker to find a job and harder for a firm to fill a vacancy: \(f\) is increasing in \(\theta\) and the vacancy-filling rate \(q=\mu\theta^{-\xi}\) is decreasing in \(\theta\).

**2.** When \(b\) is close to productivity \(a\), the surplus of a match, which is related to \(a-b\), is small; a 1% rise in \(a\) then raises the surplus by a large percentage, and the firm's share of the surplus (and so vacancy creation) responds strongly. This is the Hagedorn–Manovskii calibration.

**3.** With Nash bargaining the worker captures a share of the gain: the wage nearly follows productivity, so the firm's profit rises by little and few vacancies are created.

**4.** A rigid wage lets profit absorb the whole productivity shock, which is why tightness rises by 14.70%. The cost is that the model has no theory of the rigidity: it is assumed, and the wage's volatility is exactly zero in the table (sd \(w=0.00\)).

**5.** In all three versions productivity is the only shock, and it moves unemployment and vacancies in opposite directions, so the correlation is negative and about the same. A different correlation would require a second shock, such as separation shocks or matching-efficiency shocks. The lecture does not compare these values to data.
</details>

## Computational lab

### Lab 19.1 — The Shimer puzzle in three calibrations

*Software:* MATLAB or Octave with Dynare 6. File `dmp.mod` (and `dmp_ur.mod`).

1. Run `dmp.mod` for Nash bargaining with \(b=0.40\) and \(b=0.955\), and for a rigid wage with \(b=0.40\).
2. Report the standard deviations of \(a,u,v,\theta,w\) and corr\((u,v)\) from a stationary simulation or from `stoch_simul` moments.
3. Verify the elasticity formula: compute \(\mathrm d\log\theta/\mathrm d\log a\) from a near-permanent shock.

*Starter*

```matlab
dynare dmp noclearall
% TODO: sd = sqrt(diag(oo_.var))' for the listed variables; corr(u,v) from oo_.var
% TODO: set b = 0.955 (parameter b) and rerun; then switch to the rigid wage version
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Reported in Lecture 19 (Dynare 6, productivity shock \(\rho=0.95\)):

| Calibration | sd \(a\) | sd \(u\) | sd \(v\) | sd \(\theta\) | sd \(w\) | corr\((u,v)\) |
|---|---:|---:|---:|---:|---:|---:|
| Nash, \(b=0.40\) | 3.20 | 5.12 | 3.72 | 5.80 | 3.09 | −0.93 |
| Nash, \(b=0.955\) | 3.20 | 68.32 | 49.58 | 77.28 | 2.83 | −0.93 |
| Rigid wage, \(b=0.40\) | 3.20 | 41.63 | 30.21 | 47.09 | 0.00 | −0.93 |

Impact responses to a 1% productivity rise with Nash bargaining: at \(b=0.40\), tightness \(+1.81\%\), unemployment \(-0.90\%\) on impact (\(-1.40\%\) at its lowest, quarter 4), wage \(+0.97\%\); at \(b=0.955\), tightness \(+24.13\%\); with a rigid wage, \(+14.70\%\). The elasticity formula gives 1.97 and 26.23 at \(b=0.40\) and \(0.955\), the same numbers as the numerical steady-state solve and the near-permanent Dynare shock. The calibration is illustrative and the lecture does not compare any of this with real data.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 19, *Search and Matching*, in *From Decision to Dynamics* (PDF, page 126)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=126) · [Part V, Frictions and Sectors](../../../dsge-book/index.html#part-V)

**Dynare models:** [`dmp.mod`](../code/dynare/dmp.mod) · [`dmp_ur.mod`](../code/dynare/dmp_ur.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch19.py`](../code/scripts/an_ch19.py) · [`run_ch19.m`](../code/scripts/run_ch19.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-dmp">Search and matching in the labor market</a> (DSGE Lab)</p></div>

<!--/course-links-->

## Further reading
- Shimer, R. (2005), "The Cyclical Behavior of Equilibrium Unemployment and Vacancies," *American Economic Review*.
- Hagedorn, M. and I. Manovskii (2008), "The Cyclical Behavior of Equilibrium Unemployment and Vacancies Revisited," *American Economic Review*.
- Mortensen, D. and C. Pissarides (1994), "Job Creation and Job Destruction in the Theory of Unemployment," *Review of Economic Studies*.
- Hall, R. (2005), "Employment Fluctuations with Equilibrium Wage Stickiness," *American Economic Review*.
- Pissarides, C. (2009), "The Unemployment Volatility Puzzle: Is Wage Stickiness the Answer?," *Econometrica*.
