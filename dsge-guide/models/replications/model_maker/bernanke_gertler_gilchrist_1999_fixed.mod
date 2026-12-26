// Bernanke, Gertler and Gilchrist (1999), lending premium held fixed
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; capital; investment frictions: investment rate; financial accelerator; goods prices: sticky, Calvo; wages: perfect competition; monetary policy: interest-rate rule; government purchases.

var y c mu n w k i q rk ret nw prem g R pi mc t z_rp z_a z_b dp f z_i z_f z_p ps s1 s2 z_g;
varexo e_rp e_a e_b e_i e_f e_p e_g e_m;
parameters beta sigma varphi nss alpha delta kappak lev spread chif gammae ep thp infl rhor phipi phiy phidy
    gy rho_rp rho_a rho_b rho_i rho_f rho_p rho_g pibar R_ss mc_ss sbar rk_ss kf f_ss y_ss w_ss k_ss i_ss g_ss
    d_ss c_ss t_ss x_ss mu_ss chi nw_ss te;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 0.333333333333;// Inverse Frisch elasticity
nss = 0.25;             // Hours in the steady state
alpha = 0.35;           // Capital share
delta = 0.025;          // Depreciation
kappak = 10;            // Capital adjustment cost
lev = 2;                // Capital to net worth
spread = 2;             // Lending premium in the steady state, % a year
chif = 0;               // Reaction of the premium to leverage
gammae = 0.9728;        // Survival of entrepreneurs
ep = 6;                 // Elasticity between goods
thp = 0.75;             // Share of prices that stay the same
infl = 0;               // Inflation target, % a year
rhor = 0.9;             // Smoothing of the interest rate
phipi = 1.1;            // Reaction to inflation
phiy = 0;               // Reaction to output
phidy = 0;              // Reaction to output growth
gy = 0.2;               // Government purchases to output
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_i = 0.9;            // Persistence, efficiency of investment
rho_f = 0.7;            // Persistence, lending premium
rho_p = 0.5;            // Persistence, price markup
rho_g = 0.9;            // Persistence, government purchases

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R/pi(+1);
  // Labor market
  w*mu = chi*n^varphi;
  // Firms
  f = z_a*(k(-1))^alpha*n^(1-alpha);
  f = y*dp;
  w = (1-alpha)*mc*f/n;
  rk = alpha*mc*f/(k(-1));
  // Capital and investment
  k = (1 - delta)*k(-1) + z_i*i - kappak/2*(i/(k(-1)) - delta)^2*k(-1);
  1 = q*(z_i - kappak*(i/(k(-1)) - delta));
  ret = (rk + q*(1 - delta + kappak*(i/(k(-1)) - delta)*i/(k(-1)) - kappak/2*(i/(k(-1)) - delta)^2))/q(-1);
  // Credit
  ret(+1) = prem*z_rp*R/pi(+1);
  prem = sbar*z_f*(q*k/(nw*lev))^chif;
  nw = gammae*(ret*q(-1)*k(-1) - prem(-1)*z_rp(-1)*R(-1)/pi*(q(-1)*k(-1) - nw(-1))) + te;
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
  y = c + i + g;
  // Monetary policy
  R/R_ss = (R(-1)/R_ss)^rhor*((pi/pibar)^phipi*(y/y_ss)^phiy*(y/y(-1))^phidy)^(1-rhor)*exp(e_m);
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_i) = rho_i*log(z_i(-1)) + e_i;
  log(z_f) = rho_f*log(z_f(-1)) + e_f;
  log(z_p) = rho_p*log(z_p(-1)) + e_p;
  log(z_g) = rho_g*log(z_g(-1)) + e_g;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  pibar = 1+infl/400;                     // Gross inflation target in a quarter
  R_ss = pibar/beta;                      // Interest rate
  mc_ss = (ep-1)/ep;                      // Marginal cost
  sbar = 1+spread/400;                    // Gross lending premium
  rk_ss = (sbar/beta-1+delta-0*delta)/(1-0);// Rental rate
  kf = alpha*mc_ss/rk_ss;                 // Capital to output
  f_ss = (kf^alpha)^(1/(1-alpha))*nss;    // Gross production
  y_ss = f_ss;                            // Output
  w_ss = (1-alpha)*mc_ss*f_ss/nss;        // Real wage
  k_ss = kf*f_ss;                         // Capital
  i_ss = delta*k_ss;                      // Investment
  g_ss = gy*y_ss;                         // Government purchases
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss-i_ss-g_ss;                  // Consumption
  t_ss = g_ss;                            // Lump-sum taxes
  x_ss = c_ss;                            // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  chi = w_ss*mu_ss/nss^varphi;            // Weight of work in utility
  nw_ss = k_ss/lev;                       // Net worth
  te = nw_ss*(1-gammae*sbar/beta);        // Start-up funds of entrepreneurs
  // variables
  y = y_ss;
  c = c_ss;
  mu = mu_ss;
  n = nss;
  w = w_ss;
  k = k_ss;
  i = i_ss;
  q = 1;
  rk = rk_ss;
  ret = sbar/beta;
  nw = nw_ss;
  prem = sbar;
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
  z_i = 1;
  z_f = 1;
  z_p = 1;
  ps = 1;
  s1 = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2 = mu_ss*y_ss/(1-beta*thp);
  z_g = 1;
end;

shocks;
  var e_m; stderr 0.0025;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c i n w pi R prem;
