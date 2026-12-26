// Galí (2015), chapter 6: the rule reacts to the efficient output gap
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; goods prices: sticky, Calvo; wages: sticky, Calvo; monetary policy: interest-rate rule; output in the rule: efficient output.

var y c mu n w R pi mc z_rp z_a z_b z_w ws h1 h2 dw hrs dp f z_p ps s1 s2 y_f c_f mu_f n_f w_f R_f mc_f ygap;
varexo e_rp e_a e_b e_w e_p e_m;
parameters beta sigma varphi nss ep thp ew thw infl rhor phipi phiy phidy rho_rp rho_a rho_b rho_w rho_p pibar
    R_ss mc_ss muw f_ss y_ss w_ss d_ss c_ss x_ss mu_ss chi;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 5;             // Inverse Frisch elasticity
nss = 0.3;              // Hours in the steady state
ep = 9;                 // Elasticity between goods
thp = 0.75;             // Share of prices that stay the same
ew = 4.5;               // Elasticity between types of labor
thw = 0.75;             // Share of wages that stay the same
infl = 0;               // Inflation target, % a year
rhor = 0;               // Smoothing of the interest rate
phipi = 1.5;            // Reaction to inflation
phiy = 0.125;           // Reaction to output
phidy = 0;              // Reaction to output growth
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.9;            // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_w = 0.5;            // Persistence, wage markup
rho_p = 0.5;            // Persistence, price markup

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R/pi(+1);
  // Labor market
  h1 = z_w*chi*((w/w_ss)^ew*n)^(1+varphi) + beta*thw*(pi(+1)/pibar)^(ew*(1+varphi))*h1(+1);
  h2 = mu*(w/w_ss)^ew*n + beta*thw*(pi(+1)/pibar)^(ew-1)*h2(+1);
  (ws/w_ss)^(1+ew*varphi) = muw*h1/(w_ss*h2);
  (w/w_ss)^(1-ew) = (1-thw)*(ws/w_ss)^(1-ew) + thw*(w(-1)/w_ss*pibar/pi)^(1-ew);
  dw = (1-thw)*(ws/w)^(-ew) + thw*(w/w(-1)*pi/pibar)^ew*dw(-1);
  hrs = n*dw;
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
  // Market clearing
  y = c;
  // Households (efficient economy)
  mu_f = z_b*c_f^(-sigma);
  1 = beta*mu_f(+1)/mu_f*z_rp*R_f;
  // Labor market (efficient economy)
  w_f*mu_f = chi*(n_f/nss)^varphi*STEADY_STATE(w_f)*(STEADY_STATE(mu_f))/chi;
  // Firms (efficient economy)
  y_f = z_a*n_f;
  w_f = mc_f*y_f/n_f;
  // Prices (efficient economy)
  mc_f = 1;
  // Market clearing (efficient economy)
  y_f = c_f;
  // Output gap
  ygap = y/y_f;
  // Monetary policy
  R/R_ss = (R(-1)/R_ss)^rhor*((pi/pibar)^phipi*(y/(STEADY_STATE(y)*y_f/STEADY_STATE(y_f)))^phiy*(y/y(-1))^phidy)^(1-rhor)*exp(e_m);
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_w) = rho_w*log(z_w(-1)) + e_w;
  log(z_p) = rho_p*log(z_p(-1)) + e_p;
end;

// ---- constants of the first country as if all countries were alike; the starting values below use them ----
pibar = 1+infl/400;                       // Gross inflation target in a quarter
R_ss = pibar/beta;                        // Interest rate
mc_ss = (ep-1)/ep;                        // Marginal cost
muw = ew/(ew-1);                          // Wage markup
f_ss = nss;                               // Gross production
y_ss = f_ss;                              // Output
w_ss = mc_ss*f_ss/nss;                    // Real wage
d_ss = y_ss;                              // Home spending
c_ss = d_ss;                              // Consumption
x_ss = c_ss;                              // Consumption in utility
mu_ss = x_ss^(-sigma);                    // Value of income
chi = w_ss*mu_ss/(muw*nss^varphi);        // Weight of work in utility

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
  z_w = 1;
  ws = w_ss;
  h1 = chi*nss^(1+varphi)/(1-beta*thw);
  h2 = mu_ss*nss/(1-beta*thw);
  dw = 1;
  hrs = nss;
  dp = 1;
  f = f_ss;
  z_p = 1;
  ps = 1;
  s1 = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2 = mu_ss*y_ss/(1-beta*thp);
  y_f = y_ss;
  c_f = c_ss;
  mu_f = mu_ss;
  n_f = nss;
  w_f = w_ss;
  R_f = 1/beta;
  mc_f = mc_ss;
  ygap = 1;
end;

shocks;
  var e_a; stderr 0.01;
  var e_m; stderr 0.0025;
end;

steady(tolf = 1e-11, tolx = 1e-13, maxit = 500);
check;
stoch_simul(order=1, irf=40, nograph) y c n w pi R ygap;
