# Lecture 13 — Two Countries

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Set up the symmetric two-country New Keynesian model under complete markets, incomplete markets with one bond, and a currency union.
- Explain the Cole–Obstfeld knife-edge (\(\sigma=\eta=1\)) in which the bond is never used, and how \(\sigma=2,\ \eta=1.5\) breaks it.
- Read cross-country correlations of output and consumption and the Backus–Smith correlation between relative consumption and the real exchange rate.
- Compare spillovers of a Home technology shock across complete markets, incomplete markets and a currency union.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** When two economies of equal size trade with each other, how do shocks spread, can they share risk, and does a common currency help?\
**Model:** Symmetric two-country New Keynesian model with complete or incomplete asset markets, independent floating or a currency union.\
**Software:** Dynare (`tc_complete_gen.mod`, `tc_incomplete_gen.mod`, `tc_union_gen.mod`, and the `_co` versions).

</div>





<div class="remark" markdown="1">

**Story: Two sisters**

Ayesha has a sister, Nadia, who married onto the neighbouring island years ago. They write every month, and Ayesha misses her sharply when the letters are late. When the harvest on one island is poor, the sister on the other, if she can, sends grain.

Ayesha has thought, vaguely, that this is what an economy does: that it shares the burden of bad luck. For years she has simply assumed it. But today the supervisor asks the question she has been avoiding: *when you say the two islands share risk, what exactly is the sharing mechanism, and does it really work?*

She imagines two possibilities. In the first, the sisters have a joint account: whichever harvest is good, both eat well. In the second, they can only lend to one another at interest, and a sister in debt must repay. The same two women; two very different lives.

</div>



## The model in one page

Two economies, Home and Foreign, of equal size, each with a household, bakers and a central bank. Each has the structure of Lecture 12, and each is a “Mainland” to the other. The new ingredients are:

-   **Home bias.** In each country, a share \(\alpha=0.25\) of spending goes to the other country’s goods.

-   **Two elasticities.** \(\sigma\) is risk aversion; \(\eta\) is how easily households substitute between Home and Foreign goods. In Lecture 12, \(\sigma=\eta=1\).

-   **Asset markets.** In **complete markets**, households insure each other perfectly: \(\sigma(c_t-c^*_t)=q_t\), with \(q_t=(1-2\alpha)s_t\). In **incomplete markets**, the only asset is one international bond. Home’s net foreign assets \(b_t\) evolve with its trade balance \(y_t-c_t-\alpha s_t\), and a small premium on debt, \(i_t-i^*_t=\mathbb{E}_t\Delta e_{t+1}-\psi b_t\), keeps debt stationary.

The key equations that differ from Lecture 12 are goods-market clearing, which I derived with a constant-elasticity basket, 

\[y_t-y^*_t=(1-2\alpha)\,(c_t-c^*_t)+4\eta\,\alpha(1-\alpha)\,s_t,\qquad y_t+y^*_t=c_t+c^*_t,\]

 and the marginal cost \(mc_t=\sigma c_t+\varphi(y_t-a_t)+\alpha s_t-a_t\). Read the first as: *“Home’s output exceeds Foreign’s when Home consumes more and when Home goods are cheaper, and the second term is stronger the easier it is to substitute.”*

**Count.** In the incomplete-markets model there are 17 unknowns and 17 equations: two marginal costs, two Phillips curves, two Euler equations, the terms-of-trade law \(s=s_{-1}+\Delta e+\pi^*_F-\pi_H\), relative and world goods-market clearing, definitions of relative consumption and of \(q\), two shock processes, net foreign assets, the premium equation, and two Taylor rules (\(i=\phi_\pi\pi_H+\phi_y y\) and its Foreign twin). In complete markets, risk sharing replaces the last two asset equations and \(b\) drops out.

```matlab
// tc_incomplete_gen.mod -- two-country model, incomplete markets (one bond), independent floating (sigma=2, eta=1.5)
var c cf y yf pih pif i ifr s e mc mcf a af cd q b;
varexo e_a e_af;
parameters beta sigma eta phi alpha theta lambda phi_pi phi_y rho_a psi;

beta   = 0.99;
sigma  = 2;      // risk aversion (curvature of utility)
eta    = 1.5;      // elasticity of substitution between Home and Foreign goods
phi    = 1;
alpha  = 0.25;     // share of imports in each country's consumption (0.5 = no home bias)
theta  = 0.75;
lambda = (1-theta)*(1-beta*theta)/theta;
phi_pi = 1.5;
phi_y  = 0.125;
rho_a  = 0.9;
psi    = 0.01;    // premium on net foreign debt

model(linear);
  mc   = sigma*c  + phi*(y  - a)  + alpha*s - a;     // Home marginal cost
  mcf  = sigma*cf + phi*(yf - af) - alpha*s - af;    // Foreign marginal cost
  pih  = beta*pih(+1) + lambda*mc;                   // Home Phillips curve (domestic inflation)
  pif  = beta*pif(+1) + lambda*mcf;                  // Foreign Phillips curve
  c    = c(+1)  - (1/sigma)*(i   - pih(+1) - alpha*(s(+1)-s));   // Home Euler equation
  cf   = cf(+1) - (1/sigma)*(ifr - pif(+1) + alpha*(s(+1)-s));   // Foreign Euler equation
  s    = s(-1) + (e - e(-1)) + pif - pih;            // terms of trade (Home import price / Home export price)
  y - yf = (1-2*alpha)*cd + 4*eta*alpha*(1-alpha)*s; // goods-market clearing: relative output
  y + yf = c + cf;                                   // world output = world consumption
  cd   = c - cf;                                     // relative consumption
  q    = (1-2*alpha)*s;                              // real exchange rate
  a    = rho_a*a(-1)  + e_a;
  af   = rho_a*af(-1) + e_af;
  b = b(-1)/beta + y - c - alpha*s;                   // INCOMPLETE MARKETS: net foreign assets (home trade balance = y - c - alpha*s)
  i - ifr = e(+1) - e - psi*b;                        // UIP with a premium that falls with net foreign assets
  i   = phi_pi*pih + phi_y*y;                        // Home Taylor rule
  ifr = phi_pi*pif + phi_y*yf;                       // Foreign Taylor rule
end;

shocks;
  var e_a;  stderr 0.01;
  var e_af; stderr 0.01;
end;

check;
stoch_simul(order=1, irf=40, nograph) y yf c cf s cd q pih pif i ifr;
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
        3.62e-16        -3.62e-16                0
             0.9              0.9                0
             0.9              0.9                0
           0.955            0.955                0
               1                1                0
           1.059            1.059                0
           1.126            1.101           0.2354
           1.126            1.101          -0.2354
           1.208             1.18           0.2545
           1.208             1.18          -0.2545
             Inf             -Inf                0

There are 6 eigenvalue(s) larger than 1 in modulus for 6 forward-looking variable(s)
The rank condition is verified.
```

Again an eigenvalue of exactly 1 appears: the unit root of the price level, with the same consequence for the nominal exchange rate. Six eigenvalues lie outside the unit circle for six forward-looking variables.

## A surprise: with \(\sigma=\eta=1\), the bond is never used

I first ran the model with \(\sigma=\eta=1\) (the `_co` files). The result surprised me: **complete and incomplete markets gave identical results**, to every digit, for premium coefficients \(\psi=0.001\), \(0.01\) and \(0.1\). The correlation of relative consumption with the real exchange rate was exactly 1 in both.

This is not a bug. It is the result of Cole and Obstfeld (1991). When \(\sigma=\eta=1\), a country whose output is high sees its goods become cheaper by just enough that its *income* (price times quantity) stays in line with the other’s. The terms of trade do the risk sharing automatically; trade is balanced in every period; and the bond is never used. Dynare confirms it: Home’s net foreign assets are zero to \(1.4\times10^{-15}\).

Ayesha’s sisters, in other words, need no joint account if the price of grain moves exactly right.

## Breaking the knife-edge: \(\sigma=2\), \(\eta=1.5\)

With \(\sigma=2\) and \(\eta=1.5\), the price changes no longer offset the income changes exactly, and the bond matters. Home’s net foreign assets rise after a technology boom, peaking at 0.6% of consumption in quarter 14. The results are in the table, all computed from the models’ theoretical moments with independent technology shocks of 1% in each country.

|                                     | corr(\(y,y^*\)) | corr(\(c,c^*\)) | corr(\(c-c^*,q\)) | sd(\(y\)) (%) | sd(\(q\)) (%) |
|:------------------------------------|----------------:|----------------:|------------------:|--------------:|--------------:|
| *\(\sigma=\eta=1\) (Cole–Obstfeld)* |                 |                 |                   |               |               |
| Complete = incomplete markets       |            0.00 |            0.60 |              1.00 |          1.85 |          1.31 |
| Currency union                      |            0.07 |            0.65 |              1.00 |          1.79 |          1.22 |
| *\(\sigma=2,\ \eta=1.5\)*           |                 |                 |                   |               |               |
| Complete markets                    |       \(-0.46\) |            0.80 |              1.00 |          1.70 |          1.16 |
| Incomplete, \(\psi=0.001\)          |       \(-0.38\) |            0.57 |              0.77 |          1.58 |          1.00 |
| Incomplete, \(\psi=0.01\)           |       \(-0.29\) |            0.43 |              0.86 |          1.48 |          0.84 |
| Incomplete, \(\psi=0.1\)            |       \(-0.19\) |            0.29 |              0.95 |          1.38 |          0.66 |
| Currency union                      |       \(-0.42\) |            0.82 |              1.00 |          1.63 |          1.10 |



<div class="remark" markdown="1">

**Read this first**

**The answer to the Level-up question.** With incomplete markets, consumption is *less* correlated across countries (0.43 against 0.80 with \(\psi=0.01\)). The sisters can no longer insure each other, so each island’s consumption follows its own harvest more closely.

**The Backus–Smith link weakens but does not break.** In complete markets, relative consumption and the real exchange rate are perfectly correlated, because risk sharing ties them. In many data sets, this correlation is low or even negative (Backus and Smith, 1993), a gap known as the Backus–Smith puzzle. Incomplete markets lower the model’s correlation to 0.77–0.95, depending on the premium coefficient, but it remains high. A single bond is not enough to resolve the puzzle, a conclusion consistent with the later literature. Do not claim otherwise in a paper.

**The quantity anomaly.** The model has output *negatively* correlated across countries (\(-0.46\) to \(-0.19\)) and consumption *positively* correlated (0.29 to 0.80). In many data sets, output correlations between advanced economies are higher than consumption correlations (Backus, Kehoe and Kydland, 1992), the reverse of the model. These independent-shock numbers are not a fair test of the data, which have common shocks; but they show which way the model leans.

**A larger premium coefficient raises the Backus–Smith correlation** (0.77 to 0.95). My interpretation, which I have not tested separately, is that a larger premium makes trade imbalances costly and brings the economy closer to the balanced-trade case.

</div>



## Spillovers and a currency union

![Responses to a 1% technology shock at Home under complete markets, incomplete markets (\(\psi=0.01\)) and a currency union, with \(\sigma=2\) and \(\eta=1.5\) (Dynare 6.0).](../figs/ch13_tc_irf.png)

| Impact response to Home technology (1%) |  Complete | Incomplete |     Union |
|:----------------------------------------|----------:|-----------:|----------:|
| Home output (%)                         | \(+0.72\) |  \(+0.67\) | \(+0.44\) |
| Foreign output (%)                      | \(-0.18\) |  \(-0.12\) | \(+0.11\) |
| Home consumption (%)                    | \(+0.36\) |  \(+0.41\) | \(+0.30\) |
| Foreign consumption (%)                 | \(+0.18\) |  \(+0.14\) | \(+0.24\) |
| Real exchange rate (%)                  | \(+0.36\) |  \(+0.29\) | \(+0.13\) |
| Home policy rate (pp)                   | \(-1.44\) |  \(-1.40\) | \(-0.75\) |
| Foreign policy rate (pp)                | \(-0.05\) |  \(-0.10\) | \(-0.75\) |



<div class="remark" markdown="1">

**Read this first**

**A technology boom at Home is not an unmixed blessing for Foreign.** Under floating exchange rates, Home’s goods become cheaper, the world buys more of them, and Foreign’s output *falls* (\(-0.18\%\)). Foreign consumption still rises (the risk-sharing benefit), so Foreign may still gain from Home’s boom despite the fall in its output; but I have not computed welfare, so treat this as a hint, not a conclusion.

**In the union, the boom spills over positively.** With a common currency, one central bank sets one rate, which falls by 0.75 points in both countries. Home’s boom therefore stimulates Foreign (+0.11% output). But Home’s own stabilisation is weaker: the union rule responds to the *average* of the two economies, not to Home’s deflation, so Home’s output rises by only 0.44% and Home’s real exchange rate adjusts by 0.13% instead of 0.36%. This is the classical trade-off of a monetary union: you give up the exchange rate as a shock absorber and your central bank answers to a different economy.

</div>





<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “We study a symmetric two-country model with complete and incomplete asset markets. When \(\sigma=\eta=1\), terms-of-trade movements deliver perfect risk sharing and the two market structures coincide (Cole and Obstfeld, 1991). When \(\sigma=2\) and \(\eta=1.5\), a single non-contingent bond lowers the cross-country consumption correlation from 0.80 to 0.43 and the correlation between relative consumption and the real exchange rate from 1.00 to 0.86, but does not eliminate the Backus–Smith link. A currency union transmits a positive technology shock at Home into higher Foreign output (\(+0.11\%\) against \(-0.18\%\) under floating rates) at the cost of weaker stabilisation at Home.”

</div>





<div class="remark" markdown="1">

**What breaks silently: Two mistakes in a two-country model**

**1. Too many policy equations.** In the currency union, the nominal exchange rate is fixed and one central bank sets one rate. If you leave the Foreign central bank’s own Taylor rule in the model as well, Dynare stops immediately:

``` {style="output"}
ERROR: There are 17 equations but 16 endogenous variables!
```

In a union, the Foreign interest rate is not a policy variable; it is pinned down by the other equations once \(e=0\) (UIP is implied).

**2. A silent factor of two.** Dropping the factor \((1-2\alpha)\) in the definition of the real exchange rate (\(q=s\)) still solves. Correlations are unchanged (the correlation of relative consumption with \(q\) stays at 0.857), so a check on correlations alone cannot see it. But the volatility of \(q\) doubles, from 0.84% to 1.68%. **Always check a level, not only a correlation.** Scale-free statistics hide scale errors.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  The conclusion about risk sharing depends on \(\sigma\) and \(\eta\). What do your estimates imply, and is your result robust to them?

2.  A debt-elastic premium makes the net foreign asset position stationary but is a modelling device. What would a micro-founded alternative do?

3.  The shocks are independent across countries. How do your conclusions change if technology shocks are correlated?

4.  The union rule responds to union averages. What if the central bank put more weight on one member?

5.  The Backus–Smith puzzle remains. What additional friction would you add, and how would you test it?

</div>





<div class="remark" markdown="1">

**Story: The letter**

That evening Ayesha writes to Nadia, which she does not do often. She tells her about the model: that the two islands might need no joint account at all, if the price of grain falls just right. Then she tells her that this is only true by luck; that with slightly different numbers, each island would be on its own.

Nadia writes back within the week, warm and a little teasing. *I do not understand your equations,* she says, *but I know what you mean. When your harvest is good I will always send you something. It is not in the contract. It is what a sister does.*

Ayesha reads this at the kitchen table for a long time. There is a part of every economy, she decides, that no model contains. She does not feel this as a failure of the model. She feels it as the reason the model is worth building at all.

</div>





<div class="remark" markdown="1">

**Level up**

A single bond left Ayesha’s island with a weaker link to its sister’s consumption, but the world was still calm. In the next lecture the island has two sources of trouble that real economies know well: a commodity whose price is not in its control, and foreign lenders whose moods change.

</div>

## Problem set
1. Under complete markets, \(\sigma(c_t-c^*_t)=q_t\) and \(q_t=(1-2\alpha)s_t\). Show that the correlation between relative consumption and the real exchange rate is exactly one, and say what the data say about this correlation.
2. With \(\sigma=\eta=1\), explain why the incomplete-markets and complete-markets allocations coincide. What does the table's row "Complete = incomplete markets" show about trade and net foreign assets?
3. In the table for \(\sigma=2,\eta=1.5\), the correlation of consumption across countries is 0.80 under complete markets and 0.29 with \(\psi=0.1\). Explain why a larger premium on net foreign debt lowers it.
4. After a Home technology shock Foreign output falls by 0.18% under complete markets but rises by 0.11% in a currency union. Explain the difference.
5. Run Lab 13.1 and report the correlations of the lecture's table.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Substituting, \(c_t-c^*_t=(1-2\alpha)s_t/\sigma\), so the two series are proportional and the correlation is \(+1\) (the table's value in every complete-market row). In the data this correlation is low or negative (the Backus–Smith puzzle); a model that generates exactly one is clearly missing something.

**2.** With log utility and unit trade elasticity, income and expenditure shares are constant, so terms-of-trade movements offset the output shock exactly: the trade balance is zero in every period and the bond is never traded. The lecture reports the same correlations in both cases (corr\((y,y^*)=0.00\), corr\((c,c^*)=0.60\)).

**3.** A higher \(\psi\) makes borrowing more costly, so households rely less on the bond to smooth consumption across countries, and consumption comoves less. The table's progression for \(\psi=0.001,0.01,0.1\) is 0.57, 0.43, 0.29, towards autarky.

**4.** In a currency union the exchange rate cannot move: Home's gain in competitiveness comes through price changes only, and Home's boom spills over to Foreign demand (+0.11%). With flexible exchange rates, Home's currency depreciation shifts world demand toward Home goods, and Foreign output falls (\(-0.18\%\)).

**5.** The lab's reference values are the lecture's: for \(\sigma=2,\eta=1.5\), complete markets give corr\((y,y^*)=-0.46\) and corr\((c,c^*)=0.80\); the currency union gives \(-0.42\) and 0.82.
</details>

## Computational lab

### Lab 13.1 — Complete markets, incomplete markets and a union

*Software:* MATLAB or Octave with Dynare 6. Files `tc_complete_gen.mod`, `tc_incomplete_gen.mod`, `tc_union_gen.mod` (general \(\sigma,\eta\)) and the `_co` versions (Cole–Obstfeld).

1. Run the three `_gen` files, then the `_co` files, and extract from `stoch_simul` the standard deviations and the correlations of output and consumption.
2. In `tc_incomplete_gen.mod` vary `psi` over \(\{0.001,0.01,0.1\}\) and plot corr\((c,c^*)\).
3. Change `sigma` and `eta` to 1 and check that the incomplete-markets output equals the complete-markets output.

*Starter*

```matlab
% in tc_incomplete_gen.mod: set  psi = 0.01;  then
dynare tc_incomplete_gen noclearall
% TODO: from oo_.var and oo_.autocorr compute corr(y,yf), corr(c,cf) and corr(c-cf, q)
% (oo_.var is the covariance matrix of the variables listed in stoch_simul; use var_list order)
```

<details class="solution" markdown="1"><summary>Expected results</summary>

The lecture reports these results from Dynare 6 runs (shock: Home and Foreign technology, \(\rho_a=0.9\)).

| | corr(\(y,y^*\)) | corr(\(c,c^*\)) | corr(\(c-c^*,q\)) | sd(\(y\)) (%) | sd(\(q\)) (%) |
|---|---:|---:|---:|---:|---:|
| \(\sigma=\eta=1\): complete = incomplete | 0.00 | 0.60 | 1.00 | 1.85 | 1.31 |
| \(\sigma=\eta=1\): currency union | 0.07 | 0.65 | 1.00 | 1.79 | 1.22 |
| \(\sigma=2,\eta=1.5\): complete | \(-0.46\) | 0.80 | 1.00 | 1.70 | 1.16 |
| incomplete, \(\psi=0.001\) | \(-0.38\) | 0.57 | 0.77 | 1.58 | 1.00 |
| incomplete, \(\psi=0.01\) | \(-0.29\) | 0.43 | 0.86 | 1.48 | 0.84 |
| incomplete, \(\psi=0.1\) | \(-0.19\) | 0.29 | 0.95 | 1.38 | 0.66 |
| currency union | \(-0.42\) | 0.82 | 1.00 | 1.63 | 1.10 |

Impact responses to a 1% Home technology shock (complete / incomplete / union): Home output \(+0.72/+0.67/+0.44\)%; Foreign output \(-0.18/-0.12/+0.11\)%; Home consumption \(+0.36/+0.41/+0.30\)%; Foreign consumption \(+0.18/+0.14/+0.24\)%. If your run does not match, check the sign of the premium term in the incomplete-markets file first: it is the equation `i - ifr = ...` that keeps net foreign assets stationary.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 13, *Two Countries*, in *From Decision to Dynamics* (PDF, page 80)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=80) · [Part IV, The Open Economy](../../../dsge-book/index.html#part-IV)

**Dynare models:** [`tc_complete_gen.mod`](../code/dynare/tc_complete_gen.mod) · [`tc_incomplete_gen.mod`](../code/dynare/tc_incomplete_gen.mod) · [`tc_union_gen.mod`](../code/dynare/tc_union_gen.mod) · [all models by lecture](../index.html#dynare-models)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-tc_complete_gen">Two countries: complete markets</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-tc_incomplete_gen">Two countries: one traded bond</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-tc_union_gen">Two countries: currency union</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=trade">Build your own: two countries and tariffs</a> (Model Maker) · <a href="../../../oes/model-maker.html#preset=euro">Build your own: currency union</a> (Model Maker)</p></div>

<!--/course-links-->

## Further reading
- Backus, D. and G. Smith (1993), "Consumption and Real Exchange Rates in Dynamic Economies with Non-traded Goods," *Journal of International Economics*.
- Cole, H. and M. Obstfeld (1991), "Commodity Trade and International Risk Sharing," *Journal of Monetary Economics*.
- Corsetti, G., L. Dedola and S. Leduc (2008), "International Risk Sharing and the Transmission of Productivity Shocks," *Review of Economic Studies*.
- Benigno, G. and P. Benigno (2003), "Price Stability in Open Economies," *Review of Economic Studies*.
- Schmitt-Grohé, S. and M. Uribe (2003), "Closing Small Open Economy Models," *Journal of International Economics*.
