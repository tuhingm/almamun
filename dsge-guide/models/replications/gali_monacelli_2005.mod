// Replication: Galí and Monacelli (2005), "Monetary Policy and Exchange Rate Volatility in a Small Open Economy",
// Review of Economic Studies 72(3), Tables 1 and 2. Written by Tuhin G. M. Al Mamun from the equations of the paper; J. Pfeifer's public DSGE_mod files served as a reference.
// Cole-Obstfeld case: sigma = eta = gamma = 1. Quarterly, in percent deviations from the steady state.
// RULE 0: strict domestic-inflation targeting (optimal), 1: domestic-inflation rule, 2: CPI rule, 3: exchange-rate peg
@#ifndef RULE
  @#define RULE = 1
@#endif
var x y yn pih pi s de i a ys rrn;
varexo eps_a eps_ys;
parameters beta alpha theta varphi phi_pi rho_a rho_ys lambda kappa;

beta = 0.99;  alpha = 0.4;  theta = 0.75;  varphi = 3;  phi_pi = 1.5;  rho_a = 0.66;  rho_ys = 0.86;
lambda = (1 - theta) * (1 - beta*theta) / theta;
kappa  = lambda * (1 + varphi);

model(linear);
  x   = x(+1) - (i - pih(+1) - rrn);            // IS curve
  pih = beta * pih(+1) + kappa * x;              // domestic Phillips curve
  x   = y - yn;                                  // output gap
  yn  = a;                                       // natural output
  rrn = -(1 - rho_a) * a;                        // natural real rate
  y   = ys + s;                                  // international risk sharing: terms of trade
  pi  = pih + alpha * (s - s(-1));               // CPI inflation
  de  = s - s(-1) + pih;                         // nominal depreciation (world inflation is zero)
  a   = rho_a * a(-1) + eps_a;                   // domestic productivity
  ys  = rho_ys * ys(-1) + eps_ys;                // world output
@#if RULE == 0
  pih = 0;
@#elseif RULE == 1
  i = phi_pi * pih;
@#elseif RULE == 2
  i = phi_pi * pi;
@#else
  de = 0;
@#endif
end;

shocks;                                          // estimates of the paper: Canada and the United States, 1963-2002
  var eps_a;  stderr 0.71;
  var eps_ys; stderr 0.78;
  corr eps_a, eps_ys = 0.3;
end;

steady;
check;
stoch_simul(order=1, irf=0, nograph) y pih pi i s de x;
