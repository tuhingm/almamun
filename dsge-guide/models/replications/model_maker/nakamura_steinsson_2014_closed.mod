// Nakamura and Steinsson (2014), closed economy
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; goods prices: sticky, Calvo; wages: perfect competition; monetary policy: interest-rate rule; government purchases.

var y c mu n w g R pi mc t z_rp z_a z_b dp f z_p ps s1 s2 z_g;
varexo e_rp e_a e_b e_p e_g e_m;
parameters beta sigma varphi nss ep thp infl rhor phipi phiy phidy gy rho_rp rho_a rho_b rho_p rho_g pibar
    R_ss mc_ss f_ss y_ss w_ss g_ss d_ss c_ss t_ss x_ss mu_ss chi;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 1.985074627;   // Inverse Frisch elasticity
nss = 0.3;              // Hours in the steady state
ep = 7;                 // Elasticity between goods
thp = 0.931253957;      // Share of prices that stay the same
infl = 0;               // Inflation target, % a year
rhor = 0.8;             // Smoothing of the interest rate
phipi = 1.5;            // Reaction to inflation
phiy = 0.5;             // Reaction to output
phidy = 0;              // Reaction to output growth
gy = 0.2;               // Government purchases to output
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_p = 0.5;            // Persistence, price markup
rho_g = 0.933;          // Persistence, government purchases

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R/pi(+1);
  // Labor market
  w*mu = chi*n^varphi;
  // Firms
  f = z_a*n;
  f = y*dp;
  w = mc*f/n;
  // Prices
  s1 = z_p*mu*mc*y + beta*thp*(pi(+1)/pibar)^ep*s1(+1);
  s2 = mu*y + beta*thp*(pi(+1)/pibar)^(ep-1)*s2(+1);
  ps = ep/(ep-1)*s1/s2;
  1 = thp*(pi/pibar)^(ep-1) + (1-thp)*ps^(1-ep);
  dp = (1-thp)*ps^(-ep) + thp*(pi/pibar)^ep*dp(-1);
  // Government
  g = g_ss*z_g;
  t = g;
  // Market clearing
  y = c + g;
  // Monetary policy
  R/R_ss = (R(-1)/R_ss)^rhor*((pi/pibar)^phipi*(y/y_ss)^phiy*(y/y(-1))^phidy)^(1-rhor)*exp(e_m);
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_p) = rho_p*log(z_p(-1)) + e_p;
  log(z_g) = rho_g*log(z_g(-1)) + e_g;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  pibar = 1+infl/400;                     // Gross inflation target in a quarter
  R_ss = pibar/beta;                      // Interest rate
  mc_ss = (ep-1)/ep;                      // Marginal cost
  f_ss = nss;                             // Gross production
  y_ss = f_ss;                            // Output
  w_ss = mc_ss*f_ss/nss;                  // Real wage
  g_ss = gy*y_ss;                         // Government purchases
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss-g_ss;                       // Consumption
  t_ss = g_ss;                            // Lump-sum taxes
  x_ss = c_ss;                            // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  chi = w_ss*mu_ss/nss^varphi;            // Weight of work in utility
  // variables
  y = y_ss;
  c = c_ss;
  mu = mu_ss;
  n = nss;
  w = w_ss;
  g = g_ss;
  R = R_ss;
  pi = pibar;
  mc = mc_ss;
  t = t_ss;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  dp = 1;
  f = f_ss;
  z_p = 1;
  ps = 1;
  s1 = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2 = mu_ss*y_ss/(1-beta*thp);
  z_g = 1;
end;

shocks;
  var e_g; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c n w pi R;
