// Ascari and Sbordone (2014), trend inflation 6%
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; goods prices: sticky, Calvo; prices and wages between resets: stay fixed; wages: perfect competition; monetary policy: interest-rate rule.

var y c mu n w R pi mc z_rp z_a z_b dp f z_p ps s1 s2 chiv;
varexo e_rp e_a e_b e_p e_m;
parameters beta sigma varphi nss ep thp infl rhor phipi phiy phidy rho_rp rho_a rho_b rho_p pibar R_ss mc_ss
    f_ss y_ss w_ss d_ss c_ss x_ss mu_ss chi;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 1;             // Inverse Frisch elasticity
nss = 0.3;              // Hours in the steady state
ep = 10;                // Elasticity between goods
thp = 0.75;             // Share of prices that stay the same
infl = 5.86953846746;   // Inflation target, % a year
rhor = 0;               // Smoothing of the interest rate
phipi = 1.5;            // Reaction to inflation
phiy = 0.125;           // Reaction to output
phidy = 0;              // Reaction to output growth
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_p = 0.5;            // Persistence, price markup

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R/pi(+1);
  // Labor market
  w*mu = chiv*n^varphi;
  chiv = STEADY_STATE(chiv) + nss - STEADY_STATE(n);
  // Firms
  f = z_a*n;
  f = y*dp;
  w = mc*f/n;
  // Prices
  s1 = z_p*mu*mc*y + beta*thp*(pi(+1)/1)^ep*s1(+1);
  s2 = mu*y + beta*thp*(pi(+1)/1)^(ep-1)*s2(+1);
  ps = ep/(ep-1)*s1/s2;
  1 = thp*(pi/1)^(ep-1) + (1-thp)*ps^(1-ep);
  dp = (1-thp)*ps^(-ep) + thp*(pi/1)^ep*dp(-1);
  // Market clearing
  y = c;
  // Monetary policy
  R/R_ss = (R(-1)/R_ss)^rhor*((pi/pibar)^phipi*(y/STEADY_STATE(y))^phiy*(y/y(-1))^phidy)^(1-rhor)*exp(e_m);
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_p) = rho_p*log(z_p(-1)) + e_p;
end;

// ---- constants of the first country as if all countries were alike; the starting values below use them ----
pibar = 1+infl/400;                       // Gross inflation target in a quarter
R_ss = pibar/beta;                        // Interest rate
mc_ss = (ep-1)/ep;                        // Marginal cost
f_ss = nss;                               // Gross production
y_ss = f_ss;                              // Output
w_ss = mc_ss*f_ss/nss;                    // Real wage
d_ss = y_ss;                              // Home spending
c_ss = d_ss;                              // Consumption
x_ss = c_ss;                              // Consumption in utility
mu_ss = x_ss^(-sigma);                    // Value of income
chi = w_ss*mu_ss/nss^varphi;              // Weight of work in utility

// the steady state is solved from these starting values
initval;
  y = y_ss;
  c = c_ss;
  mu = mu_ss;
  n = nss;
  w = w_ss;
  R = R_ss;
  pi = pibar;
  mc = mc_ss;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  dp = 1;
  f = f_ss;
  z_p = 1;
  ps = 1;
  s1 = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2 = mu_ss*y_ss/(1-beta*thp);
  chiv = chi;
end;

shocks;
  var e_a; stderr 0.0045;
end;

steady(tolf = 1e-11, tolx = 1e-13, maxit = 500);
check;
stoch_simul(order=1, irf=40, nograph) y c n w pi R;
