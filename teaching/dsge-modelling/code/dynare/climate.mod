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
