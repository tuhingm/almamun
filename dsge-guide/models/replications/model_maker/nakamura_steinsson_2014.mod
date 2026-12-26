// Nakamura and Steinsson (2014), two regions
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: exchange rate: currency union; goods prices: sticky, Calvo; wages: perfect competition; monetary policy: interest-rate rule; government purchases; purchases of home goods only; countries: H, F.

var y_H gdp_H c_H mu_H n_H w_H g_H R_H pi_H mc_H t_H ph_H d_H nfa_H z_rp_H z_a_H z_b_H pih_H dp_H f_H z_p_H
    ps_H s1_H s2_H z_g_H y_F gdp_F c_F mu_F n_F w_F g_F R_F pi_F mc_F t_F ph_F d_F nfa_F z_rp_F z_a_F z_b_F
    pih_F dp_F f_F z_p_F ps_F s1_F s2_F z_g_F rer_F z_fx_F piu yu;
varexo e_rp_H e_a_H e_b_H e_p_H e_g_H e_rp_F e_a_F e_b_F e_p_F e_g_F e_fx_F e_m;
parameters beta sigma varphi nss ep thp infl rhor phipi phiy phidy gy om eta psib sz_H sz_F rho_rp rho_a rho_b
    rho_p rho_g rho_fx pibar R_ss mc_ss f_ss y_ss w_ss g_ss d_ss c_ss t_ss x_ss mu_ss chi;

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
om = 0.344444444;       // Openness
eta = 2;                // Elasticity between home and foreign goods
psib = 0.001;           // Cost or premium of foreign debt
sz_H = 0.1;             // Size of H
sz_F = 0.9;             // Size of F
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_p = 0.5;            // Persistence, price markup
rho_g = 0.933;          // Persistence, government purchases
rho_fx = 0.8;           // Persistence, exchange rate

model;
  // Households (H)
  mu_H = z_b_H*c_H^(-sigma);
  1 = beta*mu_H(+1)/mu_H*z_rp_H*R_H/pi_H(+1);
  // Labor market (H)
  w_H*mu_H = chi*n_H^varphi;
  // Firms (H)
  f_H = z_a_H*n_H;
  f_H = y_H*dp_H;
  w_H = mc_H*ph_H*f_H/n_H;
  // Prices (H)
  s1_H = z_p_H*mu_H*mc_H*ph_H*y_H + beta*thp*(pih_H(+1)/pibar)^ep*s1_H(+1);
  s2_H = mu_H*ph_H*y_H + beta*thp*(pih_H(+1)/pibar)^(ep-1)*s2_H(+1);
  ps_H = ep/(ep-1)*s1_H/s2_H;
  1 = thp*(pih_H/pibar)^(ep-1) + (1-thp)*ps_H^(1-ep);
  dp_H = (1-thp)*ps_H^(-ep) + thp*(pih_H/pibar)^ep*dp_H(-1);
  // Prices of home goods (H)
  pih_H = ph_H/ph_H(-1)*pi_H;
  // Households (F)
  mu_F = z_b_F*c_F^(-sigma);
  1 = beta*mu_F(+1)/mu_F*z_rp_F*R_F/pi_F(+1);
  // Labor market (F)
  w_F*mu_F = chi*n_F^varphi;
  // Firms (F)
  f_F = z_a_F*n_F;
  f_F = y_F*dp_F;
  w_F = mc_F*ph_F*f_F/n_F;
  // Prices (F)
  s1_F = z_p_F*mu_F*mc_F*ph_F*y_F + beta*thp*(pih_F(+1)/pibar)^ep*s1_F(+1);
  s2_F = mu_F*ph_F*y_F + beta*thp*(pih_F(+1)/pibar)^(ep-1)*s2_F(+1);
  ps_F = ep/(ep-1)*s1_F/s2_F;
  1 = thp*(pih_F/pibar)^(ep-1) + (1-thp)*ps_F^(1-ep);
  dp_F = (1-thp)*ps_F^(-ep) + thp*(pih_F/pibar)^ep*dp_F(-1);
  // Prices of home goods (F)
  pih_F = ph_F/ph_F(-1)*pi_F;
  // Trade (H)
  1 = (1-om*(1-sz_H))*ph_H^(1-eta) + om*sz_F*(ph_F*rer_F)^(1-eta);
  y_H = (1-om*(1-sz_H))*ph_H^(-eta)*d_H + sz_F/sz_H*om*sz_H*(ph_H/rer_F)^(-eta)*d_F + g_H;
  sz_H*nfa_H + sz_F*nfa_F*rer_F = 0;
  // Trade (F)
  1 = (1-om*(1-sz_F))*ph_F^(1-eta) + om*sz_H*(ph_H/rer_F)^(1-eta);
  y_F = (1-om*(1-sz_F))*ph_F^(-eta)*d_F + sz_H/sz_F*om*sz_F*(ph_F*rer_F)^(-eta)*d_H + g_F;
  nfa_F = R_H(-1)/pi_H*rer_F(-1)/rer_F*nfa_F(-1) + sz_H/sz_F*ph_F*rer_F/rer_F*om*sz_F*(ph_F*rer_F)^(-eta)*d_H - (ph_H/rer_F*om*sz_H*(ph_H/rer_F)^(-eta)*d_F);
  // International asset market
  1 = beta*mu_F(+1)/mu_F*R_H/pi_H(+1)*rer_F/rer_F(+1)*z_fx_F*exp(-psib*nfa_F);
  // Government (H)
  g_H = g_ss*z_g_H;
  t_H = ph_H*g_H;
  // GDP (H)
  gdp_H = c_H + ph_H*g_H + sz_F/sz_H*ph_H/rer_F*rer_F*om*sz_H*(ph_H/rer_F)^(-eta)*d_F - (ph_F*rer_F*om*sz_F*(ph_F*rer_F)^(-eta)*d_H);
  // Market clearing (H)
  d_H = c_H;
  // Government (F)
  g_F = g_ss*z_g_F;
  t_F = ph_F*g_F;
  // GDP (F)
  gdp_F = c_F + ph_F*g_F + sz_H/sz_F*ph_F*rer_F/rer_F*om*sz_F*(ph_F*rer_F)^(-eta)*d_H - (ph_H/rer_F*om*sz_H*(ph_H/rer_F)^(-eta)*d_F);
  // Market clearing (F)
  d_F = c_F;
  // Monetary policy
  piu = pi_H^sz_H*pi_F^sz_F;
  yu = gdp_H^sz_H*gdp_F^sz_F;
  R_H/R_ss = (R_H(-1)/R_ss)^rhor*((piu/pibar)^phipi*(yu/y_ss)^phiy*(yu/yu(-1))^phidy)^(1-rhor)*exp(e_m);
  rer_F/rer_F(-1)*pi_H = pi_F;
  // Shocks
  log(z_rp_H) = rho_rp*log(z_rp_H(-1)) + e_rp_H;
  log(z_a_H) = rho_a*log(z_a_H(-1)) + e_a_H;
  log(z_b_H) = rho_b*log(z_b_H(-1)) + e_b_H;
  log(z_p_H) = rho_p*log(z_p_H(-1)) + e_p_H;
  log(z_g_H) = rho_g*log(z_g_H(-1)) + e_g_H;
  log(z_rp_F) = rho_rp*log(z_rp_F(-1)) + e_rp_F;
  log(z_a_F) = rho_a*log(z_a_F(-1)) + e_a_F;
  log(z_b_F) = rho_b*log(z_b_F(-1)) + e_b_F;
  log(z_p_F) = rho_p*log(z_p_F(-1)) + e_p_F;
  log(z_g_F) = rho_g*log(z_g_F(-1)) + e_g_F;
  log(z_fx_F) = rho_fx*log(z_fx_F(-1)) + e_fx_F;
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
  d_ss = y_ss-g_ss;                       // Home spending
  c_ss = d_ss;                            // Consumption
  t_ss = g_ss;                            // Lump-sum taxes
  x_ss = c_ss;                            // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  chi = w_ss*mu_ss/nss^varphi;            // Weight of work in utility
  // variables
  y_H = y_ss;
  gdp_H = y_ss;
  c_H = c_ss;
  mu_H = mu_ss;
  n_H = nss;
  w_H = w_ss;
  g_H = g_ss;
  R_H = R_ss;
  pi_H = pibar;
  mc_H = mc_ss;
  t_H = t_ss;
  ph_H = 1;
  d_H = d_ss;
  nfa_H = 0;
  z_rp_H = 1;
  z_a_H = 1;
  z_b_H = 1;
  pih_H = pibar;
  dp_H = 1;
  f_H = f_ss;
  z_p_H = 1;
  ps_H = 1;
  s1_H = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2_H = mu_ss*y_ss/(1-beta*thp);
  z_g_H = 1;
  y_F = y_ss;
  gdp_F = y_ss;
  c_F = c_ss;
  mu_F = mu_ss;
  n_F = nss;
  w_F = w_ss;
  g_F = g_ss;
  R_F = R_ss;
  pi_F = pibar;
  mc_F = mc_ss;
  t_F = t_ss;
  ph_F = 1;
  d_F = d_ss;
  nfa_F = 0;
  z_rp_F = 1;
  z_a_F = 1;
  z_b_F = 1;
  pih_F = pibar;
  dp_F = 1;
  f_F = f_ss;
  z_p_F = 1;
  ps_F = 1;
  s1_F = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2_F = mu_ss*y_ss/(1-beta*thp);
  z_g_F = 1;
  rer_F = 1;
  z_fx_F = 1;
  piu = pibar;
  yu = y_ss;
end;

shocks;
  var e_g_H; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y_H c_H n_H w_H pi_H R_H ph_H nfa_H y_F c_F n_F w_F pi_F R_F ph_F nfa_F rer_F;
