// McCandless (2008), chapter 9: money in the utility function
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; money demand; capital; goods prices: perfect competition; wages: perfect competition; monetary policy: money-growth rule.

var y c mu n w k i q rk ret R pi m z_rp z_a z_b z_md z_i zgm;
varexo e_rp e_a e_b e_md e_i e_m;
parameters beta sigma varphi nss alpha delta infl sigmam my rho_rp rho_a rho_b rho_md rho_i rho_m pibar R_ss
    rk_ss kf f_ss y_ss w_ss k_ss i_ss m_ss d_ss c_ss x_ss mu_ss chi num;

// ---- parameters ----
beta = 0.99;            // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 0;             // Inverse Frisch elasticity
nss = 0.333532853;      // Hours in the steady state
alpha = 0.36;           // Capital share
delta = 0.025;          // Depreciation
infl = 0;               // Inflation target, % a year
sigmam = 1;             // Curvature of money utility
my = 1;                 // Real balances to quarterly output
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_md = 0.9;           // Persistence, money demand
rho_i = 0.9;            // Persistence, efficiency of investment
rho_m = 0.48;           // Persistence, money growth

model;
  // Households
  mu = z_b*c^(-sigma);
  1 = beta*mu(+1)/mu*z_rp*R/pi(+1);
  z_md*num*m^(-sigmam) = mu*(1 - 1/R);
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
  // Monetary policy
  m/m(-1)*pi = pibar*zgm;
  // Shocks
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_md) = rho_md*log(z_md(-1)) + e_md;
  log(z_i) = rho_i*log(z_i(-1)) + e_i;
  log(zgm) = rho_m*log(zgm(-1)) + e_m;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  pibar = 1+infl/400;                     // Gross inflation target in a quarter
  R_ss = pibar/beta;                      // Interest rate
  rk_ss = (1/beta-1+delta-0*delta)/(1-0); // Rental rate
  kf = alpha*1/rk_ss;                     // Capital to output
  f_ss = (kf^alpha)^(1/(1-alpha))*nss;    // Gross production
  y_ss = f_ss;                            // Output
  w_ss = (1-alpha)*f_ss/nss;              // Real wage
  k_ss = kf*f_ss;                         // Capital
  i_ss = delta*k_ss;                      // Investment
  m_ss = my*y_ss;                         // Real balances
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss-i_ss;                       // Consumption
  x_ss = c_ss;                            // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  chi = w_ss*mu_ss/nss^varphi;            // Weight of work in utility
  num = mu_ss*(1-1/R_ss)*m_ss^sigmam;     // Weight of money in utility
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
  R = R_ss;
  pi = pibar;
  m = m_ss;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  z_md = 1;
  z_i = 1;
  zgm = 1;
end;

shocks;
  var e_a; stderr 0.01;
  var e_m; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c i n w pi R;
