// Galí and Monacelli (2005), CPI-inflation rule
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: small open economy; exchange rate: floating; goods prices: sticky, Calvo; wages: perfect competition; monetary policy: interest-rate rule.

var y gdp c mu n w R pi mc ph d nfa z_rp z_a z_b pih dp f z_p ps s1 s2 rer z_x z_rs tot dep;
varexo e_rp e_a e_b e_p e_x e_rs e_m;
parameters beta sigma varphi nss ep thp infl rhor phipi phiy phidy om eta psib etax rho_rp rho_a rho_b rho_p
    rho_x rho_rs pibar R_ss mc_ss f_ss y_ss w_ss d_ss c_ss x_ss mu_ss chi Rstar;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 3;             // Inverse Frisch elasticity
nss = 0.3;              // Hours in the steady state
ep = 6;                 // Elasticity between goods
thp = 0.75;             // Share of prices that stay the same
infl = 0;               // Inflation target, % a year
rhor = 0;               // Smoothing of the interest rate
phipi = 1.5;            // Reaction to inflation
phiy = 0;               // Reaction to output
phidy = 0;              // Reaction to output growth
om = 0.4;               // Openness
eta = 1.00001;          // Elasticity between home and foreign goods
psib = 0.001;           // Cost or premium of foreign debt
etax = 1;               // Price elasticity of world demand
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.66;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_p = 0.5;            // Persistence, price markup
rho_x = 0.86;           // Persistence, world demand
rho_rs = 0.86;          // Persistence, world interest rate

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R/pi(+1);
  // Labor market
  w*mu = chi*n^varphi;
  // Firms
  f = z_a*n;
  f = y*dp;
  w = mc*ph*f/n;
  // Prices
  s1 = z_p*mu*mc*ph*y + beta*thp*(pih(+1)/pibar)^ep*s1(+1);
  s2 = mu*ph*y + beta*thp*(pih(+1)/pibar)^(ep-1)*s2(+1);
  ps = ep/(ep-1)*s1/s2;
  1 = thp*(pih/pibar)^(ep-1) + (1-thp)*ps^(1-ep);
  dp = (1-thp)*ps^(-ep) + thp*(pih/pibar)^ep*dp(-1);
  // Prices of home goods
  pih = ph/ph(-1)*pi;
  // Trade and foreign assets
  1 = (1-om)*ph^(1-eta) + om*rer^(1-eta);
  y = (1-om)*ph^(-eta)*d + om*(ph/rer)^(-etax)*d_ss*z_x;
  1 = beta*mu(+1)/mu*rer(+1)/rer*Rstar*z_rs*exp(-psib*nfa);
  nfa = Rstar*z_rs(-1)*rer/rer(-1)*nfa(-1) + ph*om*(ph/rer)^(-etax)*d_ss*z_x - rer*om*rer^(-eta)*d;
  // GDP
  gdp = c + ph*om*(ph/rer)^(-etax)*d_ss*z_x - rer*om*rer^(-eta)*d;
  // Market clearing
  d = c;
  // Monetary policy
  R/R_ss = (R(-1)/R_ss)^rhor*((pi/pibar)^phipi*(gdp/y_ss)^phiy*(gdp/gdp(-1))^phidy)^(1-rhor)*exp(e_m);
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_p) = rho_p*log(z_p(-1)) + e_p;
  log(z_x) = rho_x*log(z_x(-1)) + e_x;
  log(z_rs) = rho_rs*log(z_rs(-1)) + e_rs;
  // Added for the comparison: terms of trade and depreciation
  tot = rer/ph;
  dep = rer/rer(-1)*pi;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  pibar = 1+infl/400;                     // Gross inflation target in a quarter
  R_ss = pibar/beta;                      // Interest rate
  mc_ss = (ep-1)/ep;                      // Marginal cost
  f_ss = nss;                             // Gross production
  y_ss = f_ss;                            // Output
  w_ss = mc_ss*f_ss/nss;                  // Real wage
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss;                            // Consumption
  x_ss = c_ss;                            // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  chi = w_ss*mu_ss/nss^varphi;            // Weight of work in utility
  Rstar = 1/beta;                         // World interest rate
  // variables
  y = y_ss;
  gdp = y_ss;
  c = c_ss;
  mu = mu_ss;
  n = nss;
  w = w_ss;
  R = R_ss;
  pi = pibar;
  mc = mc_ss;
  ph = 1;
  d = d_ss;
  nfa = 0;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  pih = pibar;
  dp = 1;
  f = f_ss;
  z_p = 1;
  ps = 1;
  s1 = mu_ss*mc_ss*y_ss/(1-beta*thp);
  s2 = mu_ss*y_ss/(1-beta*thp);
  rer = 1;
  z_x = 1;
  z_rs = 1;
  tot = 1;
  dep = 1;
end;

shocks;
  var e_a; stderr 0.0071;
  var e_x; stderr 0.0078;
  var e_rs; stderr 0.001092;
  corr e_a, e_x = 0.3;
  corr e_a, e_rs = -0.3;
  corr e_x, e_rs = -1;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c n w pi R ph nfa rer;
