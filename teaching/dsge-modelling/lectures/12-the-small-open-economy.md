# Lecture 12 — The Small Open Economy

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Add the terms of trade, the exchange rate and the real exchange rate to the three-equation model and count the fifteen equations.
- Compare three regimes: a Taylor rule on domestic inflation, a Taylor rule on CPI inflation and a peg.
- Explain why under a domestic-inflation rule the exchange rate absorbs Mainland shocks and the domestic block is insulated, and what a peg does to that insulation.
- Rank regimes by welfare loss, and explain why the ranking depends on whether rules are compared at equal strength.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How should a small open economy’s central bank respond to domestic and foreign shocks, and does the choice between inflation targeting and an exchange-rate peg matter?\
**Model:** Small open New Keynesian economy (Galí–Monacelli) with complete risk sharing, in log-linear form.\
**Software:** Dynare (`soe_ditr.mod`, `soe_cpi.mod`, `soe_peg.mod`, `soe_prim.mod`).

</div>





<div class="remark" markdown="1">

**Story: The blue drums**

Rafi’s father has a rule for the diesel. When the currency weakens, the drums cost more, so he takes the boat out fewer times and sells less. When it strengthens, he goes out more. He has never heard of an exchange rate pass-through, but he lives inside one.

The Governor, meanwhile, is under pressure from the harbour. *Fix the exchange rate,* say the importers. *Calm the market.* The Governor is tempted, and visibly anxious, and Ayesha is asked to say what would happen.

She does not know, and feels the old fear come back. That is the honest answer, and she writes it down at the top of a blank page. Underneath she writes the three things she will need: a Mainland, a price of foreign goods in terms of ours, and a rule for the Governor.

</div>



## Step 1: Meet the new characters

Besides Ayesha, the Bakers, the Governor and Luck, there are now:

-   **The Mainland.** A large economy whose output \(y^*_t\), prices and interest rate the island takes as given. We normalise Mainland inflation to zero.

-   **Importers and exporters.** Ayesha consumes a basket of island goods and Mainland goods. A share \(\alpha\) of her spending (here \(\alpha=0.4\)) goes to imports.

Three new variables describe the island’s place in the world:

|  \(\)   | Name                  | Meaning                                                                                             |
|:-------:|:----------------------|:----------------------------------------------------------------------------------------------------|
| \(s_t\) | terms of trade        | price of imports relative to the price of exports; *up* means the island’s goods are cheaper abroad |
| \(e_t\) | nominal exchange rate | price of Mainland currency in island currency; *up* is a depreciation                               |
| \(q_t\) | real exchange rate    | relative price of consumption baskets; here \(q_t=(1-\alpha)s_t\)                                   |

Because the island buys part of its basket abroad, **consumer-price (CPI) inflation** differs from **domestic inflation**: \(\pi_t=\pi_{H,t}+\alpha(s_t-s_{t-1})\). When the terms of trade worsen, imported goods get dearer and CPI inflation rises even if island bakers have not changed a price.

## Step 2: What the world adds to the model

With log utility, a Cobb–Douglas basket and unit substitutability between island and Mainland goods (\(\sigma=\eta=\gamma=1\)), and with complete markets in which Ayesha can insure against island-specific risk, two relationships follow (Galí and Monacelli, 2005): 

\[y_t=y^*_t+s_t,\qquad c_t=y^*_t+(1-\alpha)s_t .\]

 Read them as sentences: *“When the island’s goods get cheaper relative to the Mainland’s, the world buys more of them and island output rises relative to Mainland output; and Ayesha’s consumption follows the Mainland’s, adjusted for the price of her basket.”*

Substituting into the domestic Euler equation and the bakers’ pricing, the island’s domestic block has **exactly the same form as the closed economy** of Lecture 8: 

\[\begin{aligned}
\pi_{H,t}&=\beta\mathbb{E}_t\pi_{H,t+1}+\kappa\,x_t,\\
x_t&=\mathbb{E}_t x_{t+1}-\big(i_t-\mathbb{E}_t\pi_{H,t+1}-r^n_t\big),\qquad r^n_t=-(1-\rho_a)a_t,
\end{aligned}\]

 with the same \(\kappa=0.1717\). In this special case, **the Mainland does not directly affect domestic inflation or the output gap.** It affects the terms of trade and the exchange rate, which in turn affect consumption and CPI inflation. The domestic economy is insulated.



<div class="remark" markdown="1">

**Read this first**

**How strong is this result?** It is exact only for \(\sigma=\eta=\gamma=1\) (the Cole–Obstfeld case). With other elasticities, world output enters the island’s natural rate and the output gap, and the insulation fails. Lecture 13 shows what changes.

</div>



## Step 3: Three rules for the Governor

| Regime                             | Rule                                     | Story                                              |
|:-----------------------------------|:-----------------------------------------|:---------------------------------------------------|
| **Domestic-inflation rule** (DITR) | \(i_t=\phi_\pi\pi_{H,t}+\phi_x x_t+v_t\) | “Fight inflation in the island’s own goods.”       |
| **CPI rule**                       | \(i_t=\phi_\pi\pi_t+\phi_x x_t+v_t\)     | “Fight the inflation the public sees at the shop.” |
| **Peg**                            | \(e_t=0\)                                | “Tie the island’s currency to the Mainland’s.”     |

With \(\phi_\pi=1.5\) and \(\phi_x=0.125\) as before.

## Step 4: Count

|  \#   | Equation                                      | Owner                            |
|:-----:|:----------------------------------------------|:---------------------------------|
|   1   | \(\pi_{H}=\beta\mathbb{E}\pi_{H}'+\kappa x\)  | Bakers                           |
|   2   | \(x=\mathbb{E}x'-(i-\mathbb{E}\pi_{H}'-r^n)\) | Ayesha (saving)                  |
|   3   | rule (or \(e=0\))                             | the Governor                     |
|   4   | \(r^n=-(1-\rho_a)a\)                          | flexible-price economy           |
|   5   | \(y=x+a\)                                     | definition                       |
|   6   | \(s=y-y^*\)                                   | risk sharing and market clearing |
|   7   | \(\pi_H=p_H-p_{H,-1}\)                        | definition of the price level    |
|   8   | \(e=s+p_H\)                                   | definition of the exchange rate  |
|   9   | \(\pi=\pi_H+\alpha(s-s_{-1})\)                | CPI inflation                    |
|  10   | \(q=(1-\alpha)s\)                             | real exchange rate               |
|  11   | \(c=y^*+q\)                                   | consumption                      |
|  12   | \(r^*=(\rho_{y^*}-1)y^*\)                     | Mainland natural rate            |
| 13–15 | AR(1) for \(a\), \(y^*\), \(v\)               | Luck                             |

Fifteen unknowns, fifteen equations. **One equation is conspicuously missing: uncovered interest parity (UIP),** \(i_t-r^*_t=\mathbb{E}_t\Delta e_{t+1}\). It is not needed, because it follows from the others. This is a useful thing to check in your own work: Dynare’s solution satisfies UIP to \(10^{-17}\) (the residual is zero to machine precision). Adding it as a sixteenth equation over-determines the model; Dynare stops with `ERROR: There are 16 equations but 15 endogenous variables!`

## Step 5: Calibrate and run

The calibration is that of Lecture 8, with \(\alpha=0.4\) (import share), \(\rho_{y^*}=0.8\) (Mainland output persistence) and a standard deviation of 1% for both the domestic technology and Mainland output shocks.

```matlab
// soe_ditr.mod -- small open economy, domestic inflation Taylor rule (DITR)
var pi_h p_h x y s e i pi q c a ys rs v rn;
varexo e_a e_ys e_v;
parameters beta sigma phi alpha theta lambda kappa phi_pi phi_x rho_a rho_ys rho_v;

beta   = 0.99;
sigma  = 1;       // log utility
phi    = 1;       // inverse Frisch elasticity
alpha  = 0.4;     // openness: share of imports in consumption
theta  = 0.75;    // Calvo stickiness
lambda = (1-theta)*(1-beta*theta)/theta;
kappa  = lambda*(1+phi);          // slope of the domestic Phillips curve (sigma=eta=gamma=1)
phi_pi = 1.5;
phi_x  = 0.125;
rho_a  = 0.9;     // domestic technology
rho_ys = 0.8;     // world output
rho_v  = 0.5;     // monetary policy shock

model(linear);
  pi_h = beta*pi_h(+1) + kappa*x;                 // domestic Phillips curve
  x    = x(+1) - (i - pi_h(+1) - rn);        // dynamic IS curve (natural rate below)
  y    = x + a;                                   // output = gap + natural output (y^n = a)
  s    = y - ys;                                  // terms of trade from risk sharing: y = y* + s
  pi_h = p_h - p_h(-1);                           // domestic inflation from the price level
  e    = s + p_h;                                 // nominal exchange rate (foreign price level = 0)
  pi   = pi_h + alpha*(s - s(-1));                // CPI inflation
  q    = (1-alpha)*s;                             // real exchange rate
  c    = ys + q;                                  // consumption from risk sharing
  rn   = -(1-rho_a)*a;                            // natural rate: technology boom lowers it
  rs   = (rho_ys-1)*ys;                           // world natural interest rate
  a    = rho_a*a(-1) + e_a;                       // domestic technology
  ys   = rho_ys*ys(-1) + e_ys;                    // world output
  v    = rho_v*v(-1) + e_v;                       // policy shock
  i = phi_pi*pi_h + phi_x*x + v;       // Taylor rule on DOMESTIC inflation
end;

shocks;
  var e_a;  stderr 0.01;
  var e_ys; stderr 0.01;
  var e_v;  stderr 0.0025;
end;

check;
stoch_simul(order=1, irf=40, nograph) pi_h x y s e i pi c;
```

```text
EIGENVALUES:
         Modulus             Real        Imaginary
       2.139e-16        2.139e-16                0
             0.5              0.5                0
             0.8              0.8                0
             0.9              0.9                0
               1                1                0
           1.182            1.154           0.2533
           1.182            1.154          -0.2533

There are 2 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition is verified.
```

Two things to notice in the eigenvalue table. First, two eigenvalues lie outside the unit circle for two forward-looking variables (\(\pi_H\) and \(x\)): the rank condition holds. Second, one eigenvalue is exactly **1**. It is the unit root of the price level: under inflation targeting nothing brings the price level back, so \(p_H\), and with it the nominal exchange rate \(e=s+p_H\), wander without limit. For the same reason Dynare reports the variance of \(e\) as `NaN`. That is not a bug; it is a fact about the model.

## Step 6: Reading the output

![Responses to a 1% domestic technology shock (top) and a 1% Mainland output shock (bottom) under three policy regimes (Dynare 6.0). Interest rate and inflation are annualised.](../figs/ch12_soe_irf.png)

|                            | Technology shock (1%) |           |           | Mainland output shock (1%) |           |           |
|:---------------------------|----------------------:|----------:|----------:|---------------------------:|----------:|----------:|
| 2-4(lr)5-7 Impact response |                  DITR |  CPI rule |       Peg |                       DITR |  CPI rule |       Peg |
| Output gap (%)             |             \(-0.09\) | \(-0.42\) | \(-0.72\) |                       0.00 | \(+0.34\) | \(+0.76\) |
| Domestic inflation (pp)    |             \(-0.54\) | \(-0.60\) | \(-1.12\) |                       0.00 | \(-0.08\) | \(+0.97\) |
| CPI inflation (pp)         |             \(+0.93\) | \(+0.33\) | \(-0.67\) |                  \(-1.60\) | \(-1.14\) | \(+0.58\) |
| Nominal rate (pp)          |             \(-0.85\) | \(+0.29\) |  \(0.00\) |                       0.00 | \(-1.54\) | \(-0.80\) |
| Nominal exch. rate (%)     |             \(+0.78\) | \(+0.43\) |      0.00 |                  \(-1.00\) | \(-0.68\) |      0.00 |



<div class="remark" markdown="1">

**Read this first**

**The domestic-inflation rule insulates the island.** After a technology shock, the domestic variables behave *exactly* as in the closed economy of Lecture 8: domestic inflation \(-0.54\), gap \(-0.09\), rate \(-0.85\). After a Mainland output shock they do not move at all (0.00). The exchange rate does the work: it appreciates by 1% when the Mainland booms, absorbing the shock before it reaches the bakers.

**The CPI rule imports the Mainland’s shocks.** Mainland output rises; the exchange rate appreciates; imports get cheaper and CPI inflation falls by 1.1 points. A central bank that targets the CPI sees this fall as a reason to *cut*, so it cuts the rate by 1.5 points. That stimulates the island (gap \(+0.34\)) for a reason that has nothing to do with island conditions. After the island’s own technology boom, the CPI rule does the opposite of what is wise: CPI inflation *rises* because the currency depreciates, so the Governor tightens (+0.29) in the middle of a boom in supply.

**The peg cannot adjust through the exchange rate.** With \(e=0\) the terms of trade must adjust through domestic prices, which are sticky. Domestic inflation moves by about \(1\) point after either shock and the gap by about \(0.7\). The peg also imports the Mainland’s shocks: after the Mainland boom, domestic inflation *rises* by \(0.97\).

</div>



![Welfare loss (the loss function of Lecture 10, with \(\varepsilon=6\)) from technology and Mainland shocks, by regime and strength of the response to inflation (Dynare 6.0).](../figs/ch12_soe_loss.png)

| Loss per period (%\(^2\))  | Technology | Mainland |   Both |
|:---------------------------|-----------:|---------:|-------:|
| DITR, \(\phi_\pi=1.5\)     |     0.0482 |   0.0000 | 0.0482 |
| DITR, \(\phi_\pi=3\)       |     0.0053 |   0.0000 | 0.0053 |
| DITR, \(\phi_\pi=5\)       |     0.0015 |   0.0000 | 0.0015 |
| CPI rule, \(\phi_\pi=1.5\) |     0.0224 |   0.0183 | 0.0407 |
| CPI rule, \(\phi_\pi=3\)   |     0.0163 |   0.0123 | 0.0285 |
| CPI rule, \(\phi_\pi=5\)   |     0.0193 |   0.0144 | 0.0336 |
| Peg                        |     0.0744 |   0.0539 | 0.1283 |



<div class="remark" markdown="1">

**Read this first**

**A ranking that depends on how you compare.** At the same \(\phi_\pi=1.5\), the CPI rule *beats* the domestic-inflation rule (0.041 against 0.048). This is not because it is a better rule. A CPI rule responds to \(\alpha\Delta s\) as well as to domestic inflation, so its *effective* response to domestic inflation is stronger, the same effect we saw in Lecture 11. At equal strength the ranking is unambiguous. At \(\phi_\pi=3\), DITR gives 0.0053 and the CPI rule 0.0285 (five times worse); at \(\phi_\pi=5\), 0.0015 against 0.0336 (twenty times worse). A stronger DITR keeps pushing the loss toward zero because, with no cost-push shock, stabilising domestic inflation also stabilises the gap (the “divine coincidence” of Lecture 10). A stronger CPI rule *cannot* do so, because it responds to Mainland shocks that it cannot and should not offset. The peg is the worst: its loss is between 2.7 and more than 80 times that of the alternatives here.

</div>





<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “We compare three monetary regimes in a small open economy with sticky prices. Under a Taylor rule on domestic inflation, the domestic block is insulated from Mainland shocks, which are absorbed by the exchange rate; domestic inflation and the output gap respond only to domestic technology. A CPI-based rule transmits Mainland shocks to domestic inflation through the terms of trade, and a peg removes the exchange rate as a shock absorber. At equal strength of response to inflation, the welfare loss under the CPI rule is five to twenty times that under the domestic rule, and under the peg it is largest.”

</div>





<div class="remark" markdown="1">

**What breaks silently: A check that costs nothing, and two errors it catches**

**The equivalence test.** I wrote the same model a second way (`soe_prim.mod`), from primitive equations: marginal cost, the Euler equation, risk sharing and goods-market clearing, with no natural-rate algebra at all. Its impulse responses agree with the reduced form above to \(2\times10^{-16}\) (technology shock) and \(2\times10^{-17}\) (Mainland shock). When two different derivations agree to machine precision, an algebra error in either is very unlikely. Whenever you can, derive the model twice.

**Silent error 1: a Phillips curve on CPI inflation.** Writing the pricing equation with CPI inflation instead of domestic inflation (\(\pi_t=\beta\mathbb{E}\pi_{t+1}+\kappa x_t\)) solves without complaint (“3 eigenvalue(s) larger than 1 in modulus for 3 forward-looking variable(s)”). But domestic inflation after a technology shock becomes \(-3.00\) points instead of \(-0.54\), and the gap becomes \(+0.64\) instead of \(-0.09\). The Mainland shock also leaks into the gap (\(-0.80\) instead of \(0\)). Bakers set prices on *their own* costs, not on the basket.

**Silent error 2: a sign slip in the terms of trade.** Writing \(s=y^*-y\) instead of \(s=y-y^*\) also solves. Domestic inflation, the gap and the interest rate are untouched (\(-0.5385\), \(-0.0855\)). But the terms of trade become \(-0.91\) instead of \(+0.91\), the exchange rate \(-1.05\) instead of \(+0.78\), and CPI inflation \(-2.00\) instead of \(+0.93\). A check that looks only at the domestic block passes. Check the *open-economy* variables against the story: after a technology boom, the island’s goods should become cheaper (the terms of trade rise).

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  The insulation result needs unit elasticities. What are your estimates of the trade elasticity and of \(\sigma\), and what happens to the results if they differ?

2.  Complete markets are strong. Lecture 13 asks what changes when the island can only trade a single bond.

3.  The peg is modelled as perfectly credible. What happens if households expect it to be abandoned?

4.  Is domestic inflation observable? Policy-makers see CPI inflation. How does a central bank target a variable it cannot see?

5.  With foreign-currency debt (Lecture 14 and Part V), depreciation may be contractionary. Does your conclusion survive?

</div>





<div class="remark" markdown="1">

**Story: The answer she writes**

On the blank page, below the three things she needs, Ayesha writes her answer to the Governor.

*“If you fix the rate, the island must adjust through prices, and prices are slow. The adjustment falls on bakers and boatmen. If you let the rate float and target our own prices, the exchange rate absorbs the Mainland’s moods and the shops stay calm. It is not free. But it falls on the currency, not on the people.”*

She reads it back and winces at “the people.” It is not a technical phrase. Then she leaves it in. Rafi’s father’s drums are in the room somewhere, and it seems right that they should be.

</div>





<div class="remark" markdown="1">

**Level up**

Everything here relied on perfect risk sharing. In the next lecture, Ayesha’s island meets a Mainland of the *same size*, and the question becomes whether the two can really share risk. Predict: if they can trade only one bond, will consumption in the two economies be more or less correlated than with full insurance?

</div>

## Problem set
1. In the model, \(y_t=y^*_t+s_t\) and \(y_t=x_t+a_t\). For a 1% rise in Mainland output with the domestic-inflation rule and no policy shock, show that the domestic block (\(x_t,\pi_{H,t}\)) is unchanged and find the impact response of the terms of trade and of the nominal exchange rate.
2. CPI inflation is \(\pi_t=\pi_{H,t}+\alpha(s_t-s_{t-1})\). For the case in Problem 1 with \(\alpha=0.4\), compute CPI inflation on impact (quarterly and annualised).
3. Explain why a CPI rule transmits Mainland shocks to domestic inflation and the domestic-inflation rule does not.
4. Under a peg the nominal rate is no longer chosen. Show from the two Phillips-curve and IS equations why a technology shock generates a larger fall in domestic inflation and the gap than under the domestic-inflation rule.
5. Reproduce the regime table and the loss table with Lab 12.1.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Neither the natural rate \(r^n_t=-(1-\rho_a)a_t\) nor the rule depends on \(y^*_t\); so \(x_t=\pi_{H,t}=0\) solves the domestic block. Then \(y_t=0\) (no domestic shock), so \(s_t=y_t-y^*_t=-1\%\): the island's goods are relatively more expensive. With \(p_{H,t}=0\), the nominal exchange rate is \(e_t=s_t+p_{H,t}=-1\%\): the currency appreciates one for one with the terms of trade. The lab confirms \(-1.00\).

**2.** \(\pi_t=0+0.4\times(-1\%)=-0.4\%\) per quarter, which is \(-1.6\) pp annualised, the lecture's table entry.

**3.** CPI inflation contains \(\alpha\Delta s_t\), and \(s_t\) moves with world output. A rule that reacts to CPI therefore moves the interest rate when the world moves, which changes the domestic gap and domestic inflation (the CPI-rule column of the table: gap \(+0.34\), domestic inflation \(-0.08\)).

**4.** With \(e_t=0\), the nominal rate must do whatever keeps the currency fixed, \(i_t=i^*_t+\text{premium terms}\); after a positive domestic technology shock, the natural rate falls but the peg does not allow the rate to fall by enough, so the real rate is too high, demand is too weak and the gap and inflation are more negative (the table: gap \(-0.72\) against \(-0.09\), domestic inflation \(-1.12\) against \(-0.54\) pp).

**5.** The lab prints the same two tables as the lecture, with differences of at most 0.01 (CPI inflation after a technology shock under DITR is 0.92 against 0.93 in the lecture).
</details>

## Computational lab

### Lab 12.1 — Three regimes without Dynare

*Data:* simulated. *Software:* Octave or MATLAB. Files `soe_model.m`, `solve_lre.m`, `lre_add.m`.

1. Read `soe_model.m` and match its 15 rows to the lecture's count table.
2. For each regime compute the impact responses to a 1% technology shock and a 1% Mainland output shock.
3. Compute the welfare loss \(\tfrac12(\mathrm{var}(\pi_H)+\tfrac{\kappa}{6}\mathrm{var}(x))\) for each regime and for \(\phi_\pi\in\{1.5,3,5\}\).

*Starter*

```matlab
regs = {'ditr','cpi','peg'};
[~,~,~,nm] = soe_model('ditr'); ix = @(n) find(strcmp(nm,n));
for k = 1:3
  [P,Q,info] = soe_model(regs{k});
  % TODO: column 1 of Q is the technology shock, column 2 the Mainland shock
  % TODO: print x, pi_h, pi, i, e on impact (x100 for %, x400 for annualised pp)
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab12_soe.m`*

```matlab
% Lab 12: small open economy under three regimes (1% technology shock, 1% Mainland output shock)
regs = {'ditr','cpi','peg'}; lab = {'DITR','CPI rule','Peg'};
[~,~,~,nm] = soe_model('ditr'); ix = @(n) find(strcmp(nm,n));
printf('%-26s %9s %9s %9s | %9s %9s %9s\n','Impact response','tech DITR','CPI','Peg','Main DITR','CPI','Peg');
rows = {'Output gap (%)','x',100; 'Domestic inflation (pp, ann.)','pi_h',400; 'CPI inflation (pp, ann.)','pi',400; 'Nominal rate (pp, ann.)','i',400; 'Nominal exch. rate (%)','e',100};
R = zeros(5,6);
for k = 1:3
  [P,Q,info] = soe_model(regs{k});
  for j = 1:5
    R(j,k)   = rows{j,3}*Q(ix(rows{j,2}),1)*0.01;
    R(j,k+3) = rows{j,3}*Q(ix(rows{j,2}),2)*0.01;
  end
end
for j = 1:5, printf('%-26s %+9.2f %+9.2f %+9.2f | %+9.2f %+9.2f %+9.2f\n', rows{j,1}, R(j,:)); end
% welfare loss per period: 0.5*(var(pi_h) + (kappa/6)*var(x)), shock sd = 1%, quantities in %
kappa = 0.25*(1-0.99*0.75)/0.75*2; ax = kappa/6;
function L = loss(P,Q,col,ix,ax)
  S = zeros(15); q = Q(:,col)*1;  for it = 1:4000, S = P*S*P' + q*q'; end
  L = 0.5*(S(ix('pi_h'),ix('pi_h')) + ax*S(ix('x'),ix('x')));
end
printf('\n%-24s %10s %10s %10s\n','Loss per period (%^2)','Technology','Mainland','Both');
for pp = [1.5 3 5]
  [P,Q] = soe_model('ditr',pp,0.125); a = loss(P,Q,1,ix,ax); b = loss(P,Q,2,ix,ax);
  printf('%-24s %10.4f %10.4f %10.4f\n', sprintf('DITR, phi_pi=%g',pp), a, b, a+b);
end
for pp = [1.5 3 5]
  [P,Q] = soe_model('cpi',pp,0.125); a = loss(P,Q,1,ix,ax); b = loss(P,Q,2,ix,ax);
  printf('%-24s %10.4f %10.4f %10.4f\n', sprintf('CPI rule, phi_pi=%g',pp), a, b, a+b);
end
[P,Q] = soe_model('peg'); a = loss(P,Q,1,ix,ax); b = loss(P,Q,2,ix,ax);
printf('%-24s %10.4f %10.4f %10.4f\n','Peg', a, b, a+b);
```

Output (GNU Octave):

```text
Impact response            tech DITR       CPI       Peg | Main DITR       CPI       Peg
Output gap (%)                 -0.09     -0.42     -0.72 |     +0.00     +0.34     +0.76
Domestic inflation (pp, ann.)     -0.54     -0.60     -1.12 |     +0.00     -0.08     +0.97
CPI inflation (pp, ann.)       +0.92     +0.33     -0.67 |     -1.60     -1.14     +0.58
Nominal rate (pp, ann.)        -0.85     +0.28     +0.00 |     -0.00     -1.54     -0.80
Nominal exch. rate (%)         +0.78     +0.43     -0.00 |     -1.00     -0.68     -0.00

Loss per period (%^2)    Technology   Mainland       Both
DITR, phi_pi=1.5             0.0482     0.0000     0.0482
DITR, phi_pi=3               0.0053     0.0000     0.0053
DITR, phi_pi=5               0.0015     0.0000     0.0015
CPI rule, phi_pi=1.5         0.0224     0.0183     0.0407
CPI rule, phi_pi=3           0.0163     0.0123     0.0285
CPI rule, phi_pi=5           0.0193     0.0144     0.0336
Peg                          0.0744     0.0539     0.1283
```

The domestic block does not move after a Mainland shock under DITR (loss 0.0000), while the peg does worst on both shocks. At \(\phi_\pi=1.5\) the CPI rule looks better than DITR (0.0407 against 0.0482), but only because it responds more strongly to domestic inflation in effect; at equal strength (\(\phi_\pi=3\) or 5) DITR is far better (0.0053 and 0.0015 against 0.0285 and 0.0336).
</details>

### Lab 12.2 — The three regimes in Dynare

Run `soe_ditr.mod`, `soe_cpi.mod` and `soe_peg.mod`, then `soe_prim.mod` (the primitive version of the model, in which the terms of trade are derived from the equations of the two economies instead of risk sharing). Compare their impulse responses with Lab 12.1 and with the lecture's tables.

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 12, *The Small Open Economy*, in *From Decision to Dynamics* (PDF, page 73)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=73) · [Part IV, The Open Economy](../../../dsge-book/index.html#part-IV)

**Dynare models:** [`soe_ditr.mod`](../code/dynare/soe_ditr.mod) · [`soe_cpi.mod`](../code/dynare/soe_cpi.mod) · [`soe_peg.mod`](../code/dynare/soe_peg.mod) · [`soe_prim.mod`](../code/dynare/soe_prim.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab12_soe.m`](../code/labs/lab12_soe.m) · [`soe_model.m`](../code/labs/soe_model.m) · [`solve_lre.m`](../code/labs/solve_lre.m) · [`lre_add.m`](../code/labs/lre_add.m)

**Run scripts:** [`run_ch12_loss.m`](../code/scripts/run_ch12_loss.m)

**DSGE Guide:** [Small Open-Economy New Keynesian Model](../../../dsge-guide/soe.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-soe_ditr">Small open economy: domestic inflation rule</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-soe_cpi">Small open economy: CPI inflation rule</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-soe_peg">Small open economy: exchange-rate peg</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-soe_prim">Small open economy from primitive equations</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=small">Build your own: small open economy</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/09-open-economy.html">Advanced Macroeconomics, Lecture 9: Open-Economy Macroeconomics and Exchange-Rate Dynamics</a> · <a href="../../monetary-economics/lectures/08-small-open-economy.html">Monetary Economics, Lecture 8: Monetary Policy in Small Open Economies</a></p></div>

<!--/course-links-->

## Further reading
- Galí, J. and T. Monacelli (2005), "Monetary Policy and Exchange Rate Volatility in a Small Open Economy," *Review of Economic Studies*.
- Clarida, R., J. Galí and M. Gertler (2001), "Optimal Monetary Policy in Open versus Closed Economies: An Integrated Approach," *American Economic Review*.
- Obstfeld, M. and K. Rogoff (1995), "Exchange Rate Dynamics Redux," *Journal of Political Economy*.
- Galí, J. (2015), *Monetary Policy, Inflation, and the Business Cycle*, ch. 8.
