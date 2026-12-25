# Lecture 14 — Commodity Exporters

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Add a commodity export sector, a debt premium and a capital-flow shock to the small open economy and describe each new ingredient.
- Compare floating, managed and pegged regimes after a commodity windfall and after a sudden rise in the premium that foreign lenders charge.
- Read the sign of the output response to a currency fall (expansionary or contractionary) from a table of impact responses, and say which channel drives it.
- Compare regimes by the volatility of consumption, non-commodity output, inflation and the policy rate.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How does a small economy that exports a commodity and borrows abroad respond to a commodity windfall and to a sudden change in foreign lenders’ appetite, and does the exchange-rate regime matter?\
**Model:** Small open economy with incomplete markets, a commodity windfall, a debt premium and a capital-flow shock, under three regimes.\
**Software:** Dynare (`cx_float.mod`, `cx_managed.mod`, `cx_peg.mod`).

</div>





<div class="remark" markdown="1">

**Story: The salt flats**

Three summers ago, a surveyor found salt under the northern flats. Now the island sells it to the Mainland, and the price has more than doubled. There is a new school. There are two new boats. There is a feeling, at the harbour, that things are finally going well.

Rafi’s father is not so sure, and he is worried, though he hides it behind a joke. “The currency is strong now,” he says. “Good for the drums. Bad for the fish. A Mainland buyer who used to pay us ten pays us eight, in their money, because ours has gone up.” He has caught the same fish for thirty years, and this year he cannot sell them. He sits on the quay, ashamed, as if it were his own fault.

Then the second thing happens. A foreign bank that has lent the island money decides, one Thursday, that it would rather lend elsewhere. The currency falls fifteen percent in a week. Rafi’s father’s fish, strangely, sell better.

Ayesha has her next two shocks in the same afternoon, from the same harbour.

</div>



## Three new ingredients

-   **A commodity windfall.** The island earns an extra flow of income from exporting salt, equal in steady state to a fraction \(\nu=0.1\) of consumption. Its revenue \(r^c_t\) follows an AR(1) with persistence 0.8. The windfall is *not* insured: this is the incomplete-markets model of Lecture 13.

-   **A debt premium and a capital-flow shock.** The interest rate the island pays obeys \(i_t=\mathbb{E}_t\Delta e_{t+1}-\psi b_t+\xi_t\). The premium falls when net foreign assets \(b_t\) are high (debt costs more when the island owes more), and \(\xi_t\) is a *shock to foreign lenders’ appetite*: it raises the island’s cost of borrowing.

-   **A third rule: the managed float.** The central bank follows the Taylor rule of Lecture 12 but also raises the rate when the currency depreciates, \(i_t=\phi_\pi\pi_{H,t}+\phi_y y_t+\phi_e\Delta e_t\) with \(\phi_e=0.5\). This is the “fear of floating” that many emerging-market central banks display.

**The key equations.** The island’s non-commodity output is demanded domestically and abroad, 

\[y_t=\frac{1-\alpha}{1-\nu}\,(c_t+\eta\alpha s_t)+\frac{\alpha-\nu}{1-\nu}\,\eta\,s_t,\]

 read as: *“Domestic demand is the island’s consumption plus the substitution toward home goods when imports are dear; export demand rises when the island’s goods are cheap; and the commodity is sold separately, so the non-commodity sector’s shares are scaled by \(1/(1-\nu)\).”* Net foreign assets accumulate with non-commodity income, the windfall and consumption: 

\[b_t=\beta^{-1}b_{t-1}+(1-\nu)(y_t-\alpha s_t)+\nu r^c_t-c_t .\]

 The remaining equations are the Phillips curve, the Euler equation and the terms of trade, as in Lecture 13 with the world rate set to zero.

**Count.** Twelve unknowns (\(c,y,s,e,i,\pi_H,b,mc,q,\pi,r^c,\xi\)) and twelve equations. Calibration: \(\alpha=0.4\), \(\nu=0.1\), \(\sigma=2\), \(\eta=1.5\), \(\psi=0.01\), \(\phi_\pi=1.5\), \(\phi_y=0.125\). The windfall shock is a 10% rise in commodity revenue (1% of consumption); the capital-flow shock raises the premium by one percentage point (annualised). These values are illustrative.

```matlab
// cx_float.mod -- commodity exporter, floating (Taylor rule on domestic inflation)
var c y s e i pih b mc q pi rc xi;
varexo e_c e_xi;
parameters beta sigma eta phi alpha nu theta lambda psi phi_pi phi_y phi_e rho_c rho_xi;

beta   = 0.99;
sigma  = 2;        // risk aversion
eta    = 1.5;      // elasticity of substitution between home and foreign goods
phi    = 1;
alpha  = 0.4;      // import share of consumption
nu     = 0.1;      // commodity revenue as a share of consumption (steady state)
theta  = 0.75;
lambda = (1-theta)*(1-beta*theta)/theta;
psi    = 0.01;     // premium on net foreign debt
phi_pi = 1.5;
phi_y  = 0.125;
phi_e  = 0;      // response of the policy rate to exchange-rate depreciation ("fear of floating")
rho_c  = 0.8;      // persistence of the commodity windfall
rho_xi = 0.8;      // persistence of the risk-premium shock

model(linear);
  mc   = sigma*c + phi*y + alpha*s;                           // marginal cost
  pih  = beta*pih(+1) + lambda*mc;                            // domestic Phillips curve
  c    = c(+1) - (1/sigma)*(i - pih(+1) - alpha*(s(+1)-s));   // Euler equation
  i    = e(+1) - e - psi*b + xi;                              // UIP with a debt premium and a risk-premium shock (world rate = 0)
  s    = s(-1) + (e - e(-1)) - pih;                           // terms of trade
  y    = ((1-alpha)/(1-nu))*(c + eta*alpha*s) + ((alpha-nu)/(1-nu))*eta*s;   // demand for non-commodity output
  b    = b(-1)/beta + (1-nu)*(y - alpha*s) + nu*rc - c;       // net foreign assets: non-commodity income + windfall - consumption
  q    = (1-alpha)*s;                                         // real exchange rate
  pi   = pih + alpha*(s - s(-1));                             // CPI inflation
  rc   = rho_c*rc(-1) + e_c;                                  // commodity windfall
  xi   = rho_xi*xi(-1) + e_xi;                                // capital-flow (risk-premium) shock
  i = phi_pi*pih + phi_y*y;
end;

shocks;
  var e_c;  stderr 0.10;      // a 10% rise in commodity revenue = 1% of consumption
  var e_xi; stderr 0.0025;    // a 1 percentage point (annualised) rise in the premium
end;

check;
stoch_simul(order=1, irf=40, nograph) c y s e i pih b q pi;
```

## Reading the output

![Responses to a commodity windfall (top) and to a rise in the risk premium (bottom) under a float, a managed float and a peg (Dynare 6.0).](../figs/ch14_cx_irf.png)

|                            | Commodity windfall (+10%) |           |           | Premium shock (+1 pp) |           |           |
|:---------------------------|--------------------------:|----------:|----------:|----------------------:|----------:|----------:|
| 2-4(lr)5-7 Impact response |                     Float |   Managed |       Peg |                 Float |   Managed |       Peg |
| Consumption (%)            |                 \(+0.21\) | \(+0.24\) | \(+0.30\) |             \(-0.27\) | \(-0.33\) | \(-0.44\) |
| Non-commodity output (%)   |                 \(-0.22\) | \(-0.10\) | \(+0.07\) |             \(+0.38\) | \(+0.18\) | \(-0.17\) |
| Real exchange rate (%)     |                 \(-0.24\) | \(-0.17\) | \(-0.09\) |             \(+0.37\) | \(+0.26\) | \(+0.08\) |
| Nominal exch. rate (%)     |                 \(-0.36\) | \(-0.24\) |      0.00 |             \(+0.68\) | \(+0.48\) |      0.00 |
| CPI inflation (pp)         |                 \(-0.47\) | \(-0.27\) | \(+0.34\) |             \(+1.21\) | \(+0.86\) | \(-0.33\) |
| Policy rate (pp)           |                 \(+0.13\) | \(-0.25\) | \(-0.03\) |             \(+0.50\) | \(+1.27\) | \(+0.99\) |



<div class="remark" markdown="1">

**Read this first**

**Dutch disease, in a model.** After the windfall, under a float, consumption rises (+0.21%) and the currency appreciates in real terms (\(-0.24\%\)): imports become cheaper, domestic goods dearer, and the *non-commodity* sector’s output *falls* by 0.22%. Rafi’s father’s fish are dearer abroad. The commodity booms; everything else suffers. This is the Corden–Neary mechanism (1982). Net foreign assets rise, peaking at 2.4% of consumption in quarter 8, so the island saves part of the windfall.

**The peg hides the appreciation but pays for it elsewhere.** With \(e=0\), the nominal exchange rate cannot rise, so the real appreciation must occur through domestic prices: domestic inflation is \(+0.57\) points on impact, output gets a small boost (+0.07%) at first, and then falls by 0.18% at its trough in quarter 8, as prices catch up. Dutch disease is only postponed.

**A capital-flow shock is expansionary under a float and contractionary under a peg.** A higher premium makes the currency depreciate by 0.68%, which raises demand for the island’s exports and non-commodity output rises by 0.38%; consumption falls by 0.27%. Under the peg, the central bank must raise the rate by about one point to defend the exchange rate, and output falls (by 0.17%), together with a 0.44% fall in consumption, the worst of the three. The managed float is in between, and its policy rate responds the most (+1.27 points), because it reacts to the depreciation.

</div>



| Unconditional volatility (both shocks) | Float | Managed |  Peg |
|:---------------------------------------|------:|--------:|-----:|
| Consumption (%)                        |  0.84 |    0.87 | 1.02 |
| Non-commodity output (%)               |  0.98 |    0.93 | 0.77 |
| Domestic inflation (ann. pp)           |  0.61 |    0.58 | 1.01 |
| CPI inflation (ann. pp)                |  1.40 |    0.97 | 0.61 |
| Real exchange rate (%)                 |  1.03 |    0.99 | 0.85 |
| Policy rate (ann. pp)                  |  0.90 |    1.60 | 1.65 |



<div class="remark" markdown="1">

**Read this first**

**No regime dominates.** The peg gives the lowest output and CPI-inflation volatility but the highest consumption and domestic-inflation volatility. The float stabilises consumption and domestic prices but lets CPI inflation swing, because of the exchange rate. The managed float lowers CPI inflation volatility relative to the float by about 30% at the cost of a more volatile interest rate (1.60 against 0.90). **Which regime is best depends on what the welfare function weights**, and this model has no derived welfare function. Do not claim a winner without one.

**A caution on the commodity share.** The windfall explains 65–87% of the variance of output in the three regimes, but this depends entirely on the relative size of the two shocks I assumed (10% revenue, 1 point on the premium), not on any estimate.

</div>





<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “A temporary 10 percent rise in commodity revenue raises consumption by 0.2 percent, appreciates the real exchange rate by 0.2 percent and *lowers* non-commodity output by 0.2 percent under a float, the standard Dutch-disease pattern. Under a peg the appreciation takes the form of higher domestic inflation, and non-commodity output falls later (0.18 percent at its trough after two years). A one-percentage-point rise in the risk premium depreciates the currency by 0.7 percent and *raises* non-commodity output by 0.4 percent under a float, but lowers it by 0.2 percent under a peg, which must raise the policy rate by one point to defend the exchange rate. The model abstracts from foreign-currency debt; if firms and banks borrow in foreign currency, depreciation also raises debt burdens, which can reverse the sign of the output response.”

</div>





<div class="remark" markdown="1">

**What breaks silently: A sign that makes debt explode**

The premium equation says that the island pays *more* when it owes more: \(i=\mathbb{E}\Delta e'-\psi b+\xi\) with \(\psi>0\) (so a negative \(b\), a debt, raises the rate). A sign slip, \(+\psi b\), gives the opposite: debt *lowers* the cost of borrowing. Dynare reports:

``` {style="output"}
There are 5 eigenvalue(s) larger than 1 in modulus
for 4 forward-looking variable(s)
The rank condition ISN'T verified!
Blanchard & Kahn conditions are not satisfied:
no stable equilibrium.
```

*Too many* explosive roots: the net foreign asset position has a root outside the unit circle, because nothing brings it back. In the story, the island could borrow without limit, and nothing stops it. This is why the premium is there in the first place: without it, net foreign assets have a unit root (Schmitt-Grohé and Uribe, 2003). Compare this with Lecture 9, where *too few* explosive roots meant indeterminacy.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  The model has no foreign-currency debt. How would balance-sheet effects change the sign of the output response to depreciation? (Lecture 15.)

2.  The windfall is temporary and exogenous. How does the result depend on its persistence, and what if the price is in fact a random walk?

3.  Does the economy save enough of the windfall? Would a fiscal rule, such as a sovereign-wealth fund, change the results? (Lecture 18.)

4.  The premium coefficient \(\psi\) is a modelling device. What is the evidence on how the cost of foreign borrowing varies with debt?

5.  What would a policy-maker in a commodity exporter want from you that this model cannot provide?

</div>





<div class="remark" markdown="1">

**Story: A fish sells**

In the model, the day the foreign bank leaves, the currency falls and non-commodity output *rises*. Ayesha thinks of Rafi’s father selling fish again, and feels the small cheerful relief she had not intended. Then she stops herself.

The model leaves something out, and she knows what it is. Rafi’s father also owes the bank. His boat loan is in the Mainland’s currency. A fall in the island’s currency makes the boat loan larger. On the day his fish sold better, he was also, in a way he did not know, poorer. Ayesha adds a line at the bottom of the page: *“Who owes what, in whose money?”*

It is a question without an answer in this lecture. It is the one the next part begins with.

</div>





<div class="remark" markdown="1">

**Level up**

A fall in the currency raised output in this lecture because the model has *no balance sheets*: nobody’s debt gets heavier when the currency falls. In Part V, banks and firms borrow, and what they own is only worth what it can be sold for. Predict: if firms owe foreign currency, will a currency fall of this size still be expansionary?

</div>

## Problem set
1. After a +10% commodity price windfall, a floating exchange rate appreciates (\(-0.36\%\)) and non-commodity output falls (\(-0.22\%\)). Name the mechanism and say why the peg reverses the sign of the output response (\(+0.07\%\)).
2. After a +1 pp rise in the premium, the currency depreciates by 0.68% under floating and non-commodity output rises by 0.38%. Why is the policy rate response smallest under floating and largest under the managed regime?
3. From the unconditional-volatility table, describe the trade-off between the three regimes. Which regime minimizes the volatility of CPI inflation, and what does it cost?
4. The lecture's model has no balance-sheet effect from foreign-currency debt. Which feature of Lecture 15 is missing, and how would it change the sign of the output response to a currency fall?
5. Run `cx_float.mod`, `cx_managed.mod` and `cx_peg.mod` (Lab 14.1) and reproduce the impact table.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** A windfall raises national income and demand for non-traded goods, appreciating the real exchange rate and shifting resources out of the non-commodity sector (a Dutch-disease effect). Under the peg, the nominal exchange rate cannot appreciate, so the real appreciation comes through higher domestic inflation (CPI \(+0.34\) pp against \(-0.47\) under floating), which stimulates domestic output rather than reducing it.

**2.** Under floating, the depreciation itself provides the adjustment: expenditure switches toward the island's goods and the policy rate needs to move little (\(+0.50\) pp). The managed regime leans against the depreciation with a large rate rise (\(+1.27\) pp), and the peg needs a rise of \(0.99\) pp to hold the currency.

**3.** The peg minimizes the volatility of CPI inflation (0.61 against 1.40 pp under floating) but raises the volatility of consumption (1.02 against 0.84%) and of domestic inflation (1.01 against 0.61 pp) and of the policy rate (1.65 against 0.90 pp). The managed regime sits between them on most rows.

**4.** The balance-sheet effect: if firms owe debt in foreign currency, a depreciation raises the value of debt and reduces net worth, and investment falls. Lecture 15 shows that with all debt in foreign currency, the output gain from a depreciation shrinks to almost nothing and turns into a contraction within two quarters.

**5.** The three files reproduce the lecture's table (below).
</details>

## Computational lab

### Lab 14.1 — Floating, managed and pegged

*Software:* MATLAB or Octave with Dynare 6. Files `cx_float.mod`, `cx_managed.mod`, `cx_peg.mod`.

1. Run each file and record the impact responses to a +10% commodity price shock and a +1 pp premium shock.
2. Report the unconditional volatilities of both shocks together.
3. Which regime would you pick for a country whose main worry is consumption volatility? For one whose main worry is inflation?

*Starter*

```matlab
dynare cx_float noclearall
% TODO: store oo_.irfs.<variable>_<shock>(1) for consumption, non-commodity output,
%       the real and nominal exchange rates, CPI inflation and the policy rate
% TODO: repeat for cx_managed and cx_peg and print one table
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Impact responses reported in Lecture 14 (Dynare 6):

| | Windfall: Float | Managed | Peg | Premium: Float | Managed | Peg |
|---|---:|---:|---:|---:|---:|---:|
| Consumption (%) | +0.21 | +0.24 | +0.30 | −0.27 | −0.33 | −0.44 |
| Non-commodity output (%) | −0.22 | −0.10 | +0.07 | +0.38 | +0.18 | −0.17 |
| Real exchange rate (%) | −0.24 | −0.17 | −0.09 | +0.37 | +0.26 | +0.08 |
| Nominal exchange rate (%) | −0.36 | −0.24 | 0.00 | +0.68 | +0.48 | 0.00 |
| CPI inflation (pp) | −0.47 | −0.27 | +0.34 | +1.21 | +0.86 | −0.33 |
| Policy rate (pp) | +0.13 | −0.25 | −0.03 | +0.50 | +1.27 | +0.99 |

Unconditional volatility (both shocks): consumption 0.84 / 0.87 / 1.02; non-commodity output 0.98 / 0.93 / 0.77; domestic inflation (ann. pp) 0.61 / 0.58 / 1.01; CPI inflation (ann. pp) 1.40 / 0.97 / 0.61; real exchange rate 1.03 / 0.99 / 0.85; policy rate (ann. pp) 0.90 / 1.60 / 1.65 for float / managed / peg. A country worried about consumption volatility would pick floating; one worried about CPI inflation would pick the peg, at a cost in the other rows. These are results of an illustrative calibration, not of an estimated model.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 14, *Commodity Exporters*, in *From Decision to Dynamics* (PDF, page 86)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=86) · [Part IV, The Open Economy](../../../dsge-book/index.html#part-IV)

**Dynare models:** [`cx_float.mod`](../code/dynare/cx_float.mod) · [`cx_managed.mod`](../code/dynare/cx_managed.mod) · [`cx_peg.mod`](../code/dynare/cx_peg.mod) · [all models by lecture](../index.html#dynare-models)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-cx_float">Commodity exporter: floating rate</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-cx_managed">Commodity exporter: managed float</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-cx_peg">Commodity exporter: peg</a> (DSGE Lab)</p></div>

<!--/course-links-->

## Further reading
- Céspedes, L., R. Chang and A. Velasco (2004), "Balance Sheets and Exchange Rate Policy," *American Economic Review*.
- Schmitt-Grohé, S. and M. Uribe (2016), "Downward Nominal Wage Rigidity, Currency Pegs, and Involuntary Unemployment," *Journal of Political Economy*.
- Aguiar, M. and G. Gopinath (2007), "Emerging Market Business Cycles: The Cycle Is the Trend," *Journal of Political Economy*.
- Corden, W. and J. Neary (1982), "Booming Sector and De-industrialisation in a Small Open Economy," *Economic Journal*.
