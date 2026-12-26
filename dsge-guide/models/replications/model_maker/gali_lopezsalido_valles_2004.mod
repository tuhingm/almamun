// Galí, López-Salido and Vallés (2004), rule-of-thumb consumers
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; hand-to-mouth households; own wages and hours of hand-to-mouth households; capital; investment frictions: investment rate; goods prices: sticky, Calvo; wages: perfect competition; monetary policy: interest-rate rule.

var y c cs ch mu n w k i q rk ret R pi mc ns nh wsv whm muh z_rp z_a z_b dp f z_i z_p ps s1 s2;
varexo e_rp e_a e_b e_i e_p e_m;
parameters beta sigma varphi nss lam alpha delta kappak ep thp infl rhor phipi phiy phidy ell rho_rp rho_a
    rho_b rho_i rho_p pibar R_ss mc_ss rk_ss kf f_ss y_ss w_ss k_ss i_ss d_ss c_ss ch_ss cs_ss x_ss mu_ss
    muh_ss chi chih;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 1;             // Inverse Frisch elasticity
nss = 0.5;              // Hours in the steady state
lam = 0.5;              // Share of hand-to-mouth households
alpha = 0.333333333333; // Capital share
delta = 0.025;          // Depreciation
kappak = 40;            // Capital adjustment cost
ep = 6;                 // Elasticity between goods
thp = 0.75;             // Share of prices that stay the same
infl = 0;               // Inflation target, % a year
rhor = 0;               // Smoothing of the interest rate
phipi = 1.5;            // Reaction to inflation
phiy = 0;               // Reaction to output
phidy = 0;              // Reaction to output growth
ell = 1000;             // Elasticity between the work of the two household groups
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_i = 0.9;            // Persistence, efficiency of investment
rho_p = 0.5;            // Persistence, price markup

model;
  // Households
  mu = z_b*cs^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R/pi(+1);
  ch = whm*nh;
  muh = z_b*ch^(-sigma);
  c = (1-lam)*cs + lam*ch;
  // Labor market
  wsv*mu = chi*ns^varphi;
  // Labor market, hand-to-mouth households
  whm*muh = chih*nh^varphi;
  // Work of the two groups
  n = ((1-lam)*ns^((ell-1)/ell) + lam*nh^((ell-1)/ell))^(ell/(ell-1));
  nh/ns = (whm/wsv)^(-ell);
  w = ((1-lam)*wsv^(1-ell) + lam*whm^(1-ell))^(1/(1-ell));
  // Firms
  f = z_a*(k(-1))^alpha*n^(1-alpha);
  f = y*dp;
  w = (1-alpha)*mc*f/n;
  rk = alpha*mc*f/(k(-1));
  // Capital and investment
  k = (1 - delta)*k(-1) + z_i*i - kappak/2*(i/(k(-1)) - delta)^2*k(-1);
  1 = q*(z_i - kappak*(i/(k(-1)) - delta));
  ret = (rk + q*(1 - delta + kappak*(i/(k(-1)) - delta)*i/(k(-1)) - kappak/2*(i/(k(-1)) - delta)^2))/q(-1);
  1 = beta*mu(+1)/mu*ret(+1);
  // Prices
  s1 = z_p*mu*mc*y + beta*thp*(pi(+1)/pibar)^ep*s1(+1);
  s2 = mu*y + beta*thp*(pi(+1)/pibar)^(ep-1)*s2(+1);
  ps = ep/(ep-1)*s1/s2;
  1 = thp*(pi/pibar)^(ep-1) + (1-thp)*ps^(1-ep);
  dp = (1-thp)*ps^(-ep) + thp*(pi/pibar)^ep*dp(-1);
  // Market clearing
  y = c + i;
  // Monetary policy
  R/R_ss = (R(-1)/R_ss)^rhor*((pi/pibar)^phipi*(y/y_ss)^phiy*(y/y(-1))^phidy)^(1-rhor)*exp(e_m);
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_i) = rho_i*log(z_i(-1)) + e_i;
  log(z_p) = rho_p*log(z_p(-1)) + e_p;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  pibar = 1+infl/400;                     // Gross inflation target in a quarter
  R_ss = pibar/beta;                      // Interest rate
  mc_ss = (ep-1)/ep;                      // Marginal cost
  rk_ss = (1/beta-1+delta-0*delta)/(1-0); // Rental rate
  kf = alpha*mc_ss/rk_ss;                 // Capital to output
  f_ss = (kf^alpha)^(1/(1-alpha))*nss;    // Gross production
  y_ss = f_ss;                            // Output
  w_ss = (1-alpha)*mc_ss*f_ss/nss;        // Real wage
  k_ss = kf*f_ss;                         // Capital
  i_ss = delta*k_ss;                      // Investment
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss-i_ss;                       // Consumption
  ch_ss = (w_ss*nss);                     // Consumption of hand-to-mouth households
  cs_ss = (c_ss-lam*ch_ss)/(1-lam);       // Consumption of savers
  x_ss = cs_ss;                           // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  muh_ss = (ch_ss)^(-sigma);              // Value of income, hand-to-mouth
  chi = w_ss*mu_ss/nss^varphi;            // Weight of work in utility
  chih = w_ss*muh_ss/nss^varphi;          // Weight of work in utility, hand-to-mouth households
  // variables
  y = y_ss;
  c = c_ss;
  cs = cs_ss;
  ch = ch_ss;
  mu = mu_ss;
  n = nss;
  w = w_ss;
  k = k_ss;
  i = i_ss;
  q = 1;
  rk = rk_ss;
  ret = 1/beta;
  R = R_ss;
  pi = pibar;
  mc = mc_ss;
  ns = nss;
  nh = nss;
  wsv = w_ss;
  whm = w_ss;
  muh = muh_ss;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  dp = 1;
  f = f_ss;
  z_i = 1;
  z_p = 1;
  ps = 1;
  s1 = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2 = mu_ss*y_ss/(1-beta*thp);
end;

shocks;
  var e_m; stderr 0.0025;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c i n w pi R cs ch nh whm;
