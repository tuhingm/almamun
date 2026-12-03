// tc_union_gen.mod -- two-country model, complete markets, currency union (sigma=2, eta=1.5)
var c cf y yf pih pif i ifr s e mc mcf a af cd q;
varexo e_a e_af;
parameters beta sigma eta phi alpha theta lambda phi_pi phi_y rho_a;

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
  sigma*cd = (1-2*alpha)*s;                          // COMPLETE MARKETS: perfect risk sharing
  e = 0;                                              // CURRENCY UNION: no exchange rate
  i = phi_pi*(pih+pif)/2 + phi_y*(y+yf)/2;            // common central bank, union-wide rule
end;

shocks;
  var e_a;  stderr 0.01;
  var e_af; stderr 0.01;
end;

check;
stoch_simul(order=1, irf=40, nograph) y yf c cf s cd q pih pif i ifr;
