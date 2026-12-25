// Replication: Schmitt-Grohé and Uribe (2003), "Closing Small Open Economy Models", Journal of International Economics 61, Table 3.
// Written by Tuhin G. M. Al Mamun from the equations of the paper; J. Pfeifer's public DSGE_mod files served as a reference. Annual. Variables c h y i k mu are in logs.
// MODEL 1: endogenous discount factor, 11: the same without internalization, 2: debt-elastic interest rate, 3: portfolio
// adjustment costs, 4: complete markets
@#ifndef MODEL
  @#define MODEL = 2
@#endif
var c h y i k mu a tby;
@#if MODEL != 4
var d cay;
@#endif
@#if MODEL == 1
var w u;
@#endif
varexo e;
parameters gam om alpha phi r delta rho sig db psi1 psi2 psi3 beta css hss kss yss iss uss;
gam = 2;  om = 1.455;  alpha = 0.32;  phi = 0.028;  r = 0.04;  delta = 0.1;  rho = 0.42;  sig = 0.0129;  db = 0.7442;
psi2 = 0.000742;  psi3 = 0.00074;  beta = 1/(1 + r);
hss = ((1 - alpha)*(alpha/(r + delta))^(alpha/(1 - alpha)))^(1/(om - 1));
kss = hss*(alpha/(r + delta))^(1/(1 - alpha));
yss = kss^alpha*hss^(1 - alpha);  iss = delta*kss;  css = yss - iss - r*db;
psi1 = log(1 + r)/log(1 + css - hss^om/om);           // discount factor equal to 1/(1+r) in the steady state
uss  = ((css - hss^om/om)^(1 - gam) - 1)/(1 - gam);

model;
  # G   = exp(c) - exp(h)^om/om;                       // consumption net of the disutility of work
  # MPK = alpha*exp(y(+1))/exp(k) + 1 - delta + phi*(exp(k(+1)) - exp(k));
  exp(y) = exp(a)*exp(k(-1))^alpha*exp(h)^(1 - alpha);
  exp(k) = exp(i) + (1 - delta)*exp(k(-1));
  a = rho*a(-1) + sig*e;
  tby = 1 - (exp(c) + exp(i) + phi/2*(exp(k) - exp(k(-1)))^2)/exp(y);
  exp(h)^(om - 1) = (1 - alpha)*exp(y)/exp(h);         // labor supply, the same in every version
@#if MODEL == 1
  # BF = (1 + G)^(-psi1);
  u = (G^(1 - gam) - 1)/(1 - gam) - w*BF;               // period utility, plus the value of a higher discount factor
  w = -u(+1);
  exp(mu) = G^(-gam) + w*psi1*(1 + G)^(-psi1 - 1);
  exp(mu) = BF*(1 + r)*exp(mu(+1));
  exp(mu)*(1 + phi*(exp(k) - exp(k(-1)))) = BF*exp(mu(+1))*MPK;
  d = (1 + r)*d(-1) - exp(y) + exp(c) + exp(i) + phi/2*(exp(k) - exp(k(-1)))^2;
@#elseif MODEL == 11
  # BF = (1 + G)^(-psi1);
  exp(mu) = G^(-gam);
  exp(mu) = BF*(1 + r)*exp(mu(+1));
  exp(mu)*(1 + phi*(exp(k) - exp(k(-1)))) = BF*exp(mu(+1))*MPK;
  d = (1 + r)*d(-1) - exp(y) + exp(c) + exp(i) + phi/2*(exp(k) - exp(k(-1)))^2;
@#elseif MODEL == 2
  exp(mu) = G^(-gam);
  exp(mu) = beta*(1 + r + psi2*(exp(d - db) - 1))*exp(mu(+1));
  exp(mu)*(1 + phi*(exp(k) - exp(k(-1)))) = beta*exp(mu(+1))*MPK;
  d = (1 + r + psi2*(exp(d(-1) - db) - 1))*d(-1) - exp(y) + exp(c) + exp(i) + phi/2*(exp(k) - exp(k(-1)))^2;
@#elseif MODEL == 3
  exp(mu) = G^(-gam);
  exp(mu)*(1 - psi3*(d - db)) = beta*(1 + r)*exp(mu(+1));
  exp(mu)*(1 + phi*(exp(k) - exp(k(-1)))) = beta*exp(mu(+1))*MPK;
  d = (1 + r)*d(-1) - exp(y) + exp(c) + exp(i) + phi/2*(exp(k) - exp(k(-1)))^2 + psi3/2*(d - db)^2;
@#else
  exp(mu) = G^(-gam);
  exp(mu) = (css - hss^om/om)^(-gam);                  // marginal utility never moves
  exp(mu)*(1 + phi*(exp(k) - exp(k(-1)))) = beta*exp(mu(+1))*MPK;
@#endif
@#if MODEL != 4
  cay = (d(-1) - d)/exp(y);                            // current account relative to output
@#endif
end;

steady_state_model;
  a = 0;  c = log(css);  h = log(hss);  k = log(kss);  y = log(yss);  i = log(iss);  tby = 1 - (css + iss)/yss;
@#if MODEL == 1
  w = -uss/(1 - beta);  u = -w;  mu = log((css - hss^om/om)^(-gam) + w*psi1*(1 + css - hss^om/om)^(-psi1 - 1));
@#else
  mu = log((css - hss^om/om)^(-gam));
@#endif
@#if MODEL != 4
  d = db;  cay = 0;
@#endif
end;

shocks; var e; stderr 1; end;
steady;
check;
@#if MODEL != 4
stoch_simul(order=1, irf=0, nograph) y c i h tby cay;
@#else
stoch_simul(order=1, irf=0, nograph) y c i h tby;
@#endif
