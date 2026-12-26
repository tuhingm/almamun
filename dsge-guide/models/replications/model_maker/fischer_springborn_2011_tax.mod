// Fischer and Springborn (2011), emissions tax
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; capital; energy; carbon tax; goods prices: perfect competition; wages: perfect competition; monetary policy: none: real model.

var y c mu n w k i q rk ret en R t z_rp z_a z_b z_e tce z_i;
varexo e_rp e_a e_b e_e e_te e_i;
parameters beta sigma varphi nss alpha delta eshare pe taue rho_rp rho_a rho_b rho_e rho_te rho_i rk_ss kf ef
    f_ss y_ss w_ss k_ss i_ss en_ss d_ss c_ss t_ss x_ss mu_ss chi;

// ---- parameters ----
beta = 0.95;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 4.070818577;   // Inverse Frisch elasticity
nss = 0.802793181;      // Hours in the steady state
alpha = 0.33;           // Capital share
delta = 0.096;          // Depreciation
eshare = 0.09;          // Energy share
pe = 1;                 // Energy price in the steady state
taue = 0.208571346;     // Carbon tax for each unit of energy
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.81;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_e = 0.9;            // Persistence, energy price
rho_te = 0.98;          // Persistence, carbon tax
rho_i = 0.9;            // Persistence, efficiency of investment

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R;
  // Labor market
  w*mu = chi*n^varphi;
  // Firms
  y = z_a*(k(-1))^alpha*en^eshare*n^(1-alpha-eshare);
  w = (1-alpha-eshare)*y/n;
  rk = alpha*y/(k(-1));
  (pe*z_e + tce) = eshare*y/en;
  // Capital and investment
  k = (1 - delta)*k(-1) + z_i*i;
  1 = q*z_i;
  ret = (rk + q*(1 - delta))/q(-1);
  1 = beta*mu(+1)/mu*ret(+1);
  // Government
  t = 0 - (tce*en);
  // Market clearing
  y = c + i + pe*z_e*en;
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_e) = rho_e*log(z_e(-1)) + e_e;
  tce = (1-rho_te)*taue + rho_te*tce(-1) + e_te;
  log(z_i) = rho_i*log(z_i(-1)) + e_i;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  rk_ss = (1/beta-1+delta-0*delta)/(1-0); // Rental rate
  kf = alpha*1/rk_ss;                     // Capital to output
  ef = eshare*1/(pe+taue);                // Energy to output
  f_ss = (kf^alpha*ef^eshare)^(1/(1-alpha-eshare))*nss;// Gross production
  y_ss = f_ss;                            // Output
  w_ss = (1-alpha-eshare)*f_ss/nss;       // Real wage
  k_ss = kf*f_ss;                         // Capital
  i_ss = delta*k_ss;                      // Investment
  en_ss = ef*f_ss;                        // Energy
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss-i_ss-pe*en_ss;              // Consumption
  t_ss = 0-taue*en_ss;                    // Lump-sum taxes
  x_ss = c_ss;                            // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  chi = w_ss*mu_ss/nss^varphi;            // Weight of work in utility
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
  ret = 1/beta;
  en = en_ss;
  R = 1/beta;
  t = t_ss;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  z_e = 1;
  tce = taue;
  z_i = 1;
end;

shocks;
  var e_a; stderr 0.014;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c i n w R;
