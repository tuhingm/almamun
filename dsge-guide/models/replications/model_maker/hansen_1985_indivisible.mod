// Hansen (1985), indivisible labor
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; capital; goods prices: perfect competition; wages: perfect competition; monetary policy: none: real model.

var y c mu n w k i q rk ret R z_rp z_a z_b z_i;
varexo e_rp e_a e_b e_i;
parameters beta sigma varphi nss alpha delta rho_rp rho_a rho_b rho_i rk_ss kf f_ss y_ss w_ss k_ss i_ss d_ss
    c_ss x_ss mu_ss chi;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 0;             // Inverse Frisch elasticity
nss = 0.300865800866;   // Hours in the steady state
alpha = 0.36;           // Capital share
delta = 0.025;          // Depreciation
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_i = 0.9;            // Persistence, efficiency of investment

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R;
  // Labor market
  w*mu = chi*n^varphi;
  // Firms
  y = z_a*(k(-1))^alpha*n^(1-alpha);
  w = (1-alpha)*y/n;
  rk = alpha*y/(k(-1));
  // Capital and investment
  k = (1 - delta)*k(-1) + z_i*i;
  1 = q*z_i;
  ret = (rk + q*(1 - delta))/q(-1);
  1 = beta*mu(+1)/mu*ret(+1);
  // Market clearing
  y = c + i;
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_i) = rho_i*log(z_i(-1)) + e_i;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  rk_ss = (1/beta-1+delta-0*delta)/(1-0); // Rental rate
  kf = alpha*1/rk_ss;                     // Capital to output
  f_ss = (kf^alpha)^(1/(1-alpha))*nss;    // Gross production
  y_ss = f_ss;                            // Output
  w_ss = (1-alpha)*f_ss/nss;              // Real wage
  k_ss = kf*f_ss;                         // Capital
  i_ss = delta*k_ss;                      // Investment
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss-i_ss;                       // Consumption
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
  R = 1/beta;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  z_i = 1;
end;

shocks;
  var e_a; stderr 0.00712;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c i n w R;
