// Smets and Wouters (2007), separable utility
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: closed economy; consumption habits: of others; capital; investment frictions: change in investment; variable capital use: costs resources; fixed costs; trend growth; goods prices: sticky, Calvo; Dotsey-King demand; price indexation; wages: sticky, Calvo; Dotsey-King demand for labor; wage indexation; monetary policy: interest-rate rule; output in the rule: natural output; government purchases.

var z_gz y c x mu n w k i q rk ret u g R pi mc t z_rp z_a z_b z_w piw vtw psw s1w s2w s3w l1w l2w hrs dp f z_i
    z_p vt ps s1 s2 s3 l1 l2 z_g y_f c_f x_f mu_f n_f w_f k_f i_f q_f rk_f ret_f u_f g_f R_f t_f f_f;
varexo e_gz e_rp e_a e_b e_w e_i e_p e_g e_m;
parameters beta sigma varphi nss h alpha delta kappai psiu Phi gtrend ep thp iotap kim ew thw iotaw infl rhor
    phipi phiy phidy kimw gy rho_gz rho_rp rho_a rho_b rho_w rho_i rho_p rho_g gz bs by1 pibar R_ss mc_ss muw
    rk_ss kf f_ss y_ss w_ss k_ss i_ss g_ss d_ss c_ss t_ss x_ss mu_ss chi ak akw;

// ---- parameters ----
beta = 0.998396036831;  // Discount factor
sigma = 1;              // Curvature of consumption utility
varphi = 1.919884;      // Inverse Frisch elasticity
nss = 0.3;              // Hours in the steady state
h = 0.712401;           // Habit
alpha = 0.1928;         // Capital share
delta = 0.025;          // Depreciation
kappai = 5.5357203112;  // Investment adjustment cost
psiu = 1.20854397321;   // Curvature of the cost of capital use
Phi = 0.157725751087;   // Fixed cost
gtrend = 1.728104;      // Trend growth, % a year
ep = 2.62606914046;     // Elasticity between goods
thp = 0.656266;         // Share of prices that stay the same
iotap = 0.228354;       // Price indexation
kim = -3.80797285415;   // Curvature of Dotsey-King demand
ew = 3;                 // Elasticity between types of labor
thw = 0.737541;         // Share of wages that stay the same
iotaw = 0.591998;       // Wage indexation
infl = 0;               // Inflation target, % a year
rhor = 0.815325;        // Smoothing of the interest rate
phipi = 2.029467;       // Reaction to inflation
phiy = 0.084687;        // Reaction to output
phidy = 0;              // Reaction to output growth
kimw = -3.33333333333;  // Curvature of Dotsey-King demand for labor
gy = 0.18;              // Government purchases to output
rho_gz = 0.5;           // Persistence, trend growth
rho_rp = 0.182439;      // Persistence, risk premium
rho_a = 0.958774;       // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_w = 0.971854;       // Persistence, wage markup
rho_i = 0.709569;       // Persistence, efficiency of investment
rho_p = 0.903807;       // Persistence, price markup
rho_g = 0.976161;       // Persistence, government purchases

model;
  // Households
  x = c - h*c(-1)/(gz*z_gz);
  mu = z_b*x^(-sigma);
  1 = bs*z_gz(+1)^(-sigma)*mu(+1)/mu*z_rp*R/pi(+1);
  // Labor market
  s1w = z_w*chi*n^(1+varphi)*vtw^akw + by1*z_gz(+1)^(1-sigma)*thw*(piw(+1)/(pi^iotaw*pibar^(1-iotaw)))^akw*s1w(+1);
  s2w = mu*w*n*vtw^akw + by1*z_gz(+1)^(1-sigma)*thw*(piw(+1)/(pi^iotaw*pibar^(1-iotaw)))^(akw-1)*s2w(+1);
  s3w = mu*w*n + by1*z_gz(+1)^(1-sigma)*thw*s3w(+1)/(piw(+1)/(pi^iotaw*pibar^(1-iotaw)));
  akw*s1w = (akw-1)*psw*s2w - kimw*psw^(1+akw)*s3w;
  vtw^(1-akw) = (1-thw)*psw^(1-akw) + thw*(vtw(-1)*(pi(-1)^iotaw*pibar^(1-iotaw))/piw)^(1-akw);
  l1w = (1-thw)*psw + thw*l1w(-1)*(pi(-1)^iotaw*pibar^(1-iotaw))/piw;
  1 = vtw/(1+kimw) + kimw/(1+kimw)*l1w;
  l2w = (1-thw)*psw^(-akw) + thw*(piw/(pi(-1)^iotaw*pibar^(1-iotaw)))^akw*l2w(-1);
  hrs = n*(vtw^akw*l2w + kimw)/(1+kimw);
  piw = w/w(-1)*pi*z_gz;
  // Firms
  f = z_a*(u*k(-1)/(gz*z_gz))^alpha*n^(1-alpha);
  f = y*dp + Phi;
  w = (1-alpha)*mc*f/n;
  rk = alpha*mc*f/(u*k(-1)/(gz*z_gz));
  // Capital and investment
  k = (1 - delta)*k(-1)/(gz*z_gz) + z_i*(1 - kappai/2*(i/i(-1) - 1)^2)*i;
  1 = q*z_i*(1 - kappai/2*(i/i(-1) - 1)^2 - kappai*(i/i(-1) - 1)*i/i(-1)) + by1*z_gz(+1)^(1-sigma)*mu(+1)/mu*q(+1)*z_i(+1)*kappai*(i(+1)/i - 1)*(i(+1)/i)^2;
  ret = (rk*u - rk_ss*(exp(psiu*(u - 1)) - 1)/psiu + q*(1 - delta))/q(-1);
  rk = rk_ss*exp(psiu*(u - 1));
  1 = bs*z_gz(+1)^(-sigma)*mu(+1)/mu*ret(+1);
  // Prices
  s1 = z_p*mu*mc*y*vt^ak + by1*z_gz(+1)^(1-sigma)*thp*(pi(+1)/(pi^iotap*pibar^(1-iotap)))^ak*s1(+1);
  s2 = mu*y*vt^ak + by1*z_gz(+1)^(1-sigma)*thp*(pi(+1)/(pi^iotap*pibar^(1-iotap)))^(ak-1)*s2(+1);
  s3 = mu*y + by1*z_gz(+1)^(1-sigma)*thp*s3(+1)/(pi(+1)/(pi^iotap*pibar^(1-iotap)));
  ak*s1 = (ak-1)*ps*s2 - kim*ps^(1+ak)*s3;
  vt^(1-ak) = (1-thp)*ps^(1-ak) + thp*(vt(-1)*(pi(-1)^iotap*pibar^(1-iotap))/pi)^(1-ak);
  l1 = (1-thp)*ps + thp*l1(-1)*(pi(-1)^iotap*pibar^(1-iotap))/pi;
  1 = vt/(1+kim) + kim/(1+kim)*l1;
  l2 = (1-thp)*ps^(-ak) + thp*(pi/(pi(-1)^iotap*pibar^(1-iotap)))^ak*l2(-1);
  dp = (vt^ak*l2 + kim)/(1+kim);
  // Households (natural economy)
  x_f = c_f - h*c_f(-1)/(gz*z_gz);
  mu_f = z_b*x_f^(-sigma);
  1 = bs*z_gz(+1)^(-sigma)*mu_f(+1)/mu_f*z_rp*R_f;
  // Labor market (natural economy)
  w_f*mu_f = muw*chi*n_f^varphi;
  // Firms (natural economy)
  f_f = z_a*(u_f*k_f(-1)/(gz*z_gz))^alpha*n_f^(1-alpha);
  f_f = y_f + Phi;
  w_f = (1-alpha)*mc_ss*f_f/n_f;
  rk_f = alpha*mc_ss*f_f/(u_f*k_f(-1)/(gz*z_gz));
  // Capital and investment (natural economy)
  k_f = (1 - delta)*k_f(-1)/(gz*z_gz) + z_i*(1 - kappai/2*(i_f/i_f(-1) - 1)^2)*i_f;
  1 = q_f*z_i*(1 - kappai/2*(i_f/i_f(-1) - 1)^2 - kappai*(i_f/i_f(-1) - 1)*i_f/i_f(-1)) + by1*z_gz(+1)^(1-sigma)*mu_f(+1)/mu_f*q_f(+1)*z_i(+1)*kappai*(i_f(+1)/i_f - 1)*(i_f(+1)/i_f)^2;
  ret_f = (rk_f*u_f - rk_ss*(exp(psiu*(u_f - 1)) - 1)/psiu + q_f*(1 - delta))/q_f(-1);
  rk_f = rk_ss*exp(psiu*(u_f - 1));
  1 = bs*z_gz(+1)^(-sigma)*mu_f(+1)/mu_f*ret_f(+1);
  // Government
  g = g_ss*z_g;
  t = g;
  // Market clearing
  y = c + i + g + rk_ss*(exp(psiu*(u - 1)) - 1)/psiu*k(-1)/(gz*z_gz);
  // Government (natural economy)
  g_f = g_ss*z_g;
  t_f = g_f;
  // Market clearing (natural economy)
  y_f = c_f + i_f + g_f + rk_ss*(exp(psiu*(u_f - 1)) - 1)/psiu*k_f(-1)/(gz*z_gz);
  // Monetary policy
  R/R_ss = (R(-1)/R_ss)^rhor*((pi/pibar)^phipi*(y/y_f)^phiy*(y/y(-1)*z_gz)^phidy)^(1-rhor)*exp(e_m);
  // Shocks
  log(z_gz) = rho_gz*log(z_gz(-1)) + e_gz;
  log(z_rp) = rho_rp*log(z_rp(-1)) + e_rp;
  log(z_a) = rho_a*log(z_a(-1)) + e_a;
  log(z_b) = rho_b*log(z_b(-1)) + e_b;
  log(z_w) = rho_w*log(z_w(-1)) + e_w;
  log(z_i) = rho_i*log(z_i(-1)) + e_i;
  log(z_p) = rho_p*log(z_p(-1)) + e_p;
  log(z_g) = rho_g*log(z_g(-1)) + e_g;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  gz = 1+gtrend/400;                      // Gross trend growth in a quarter
  bs = beta*gz^(-sigma);                  // Discounting of income
  by1 = beta*gz^(1-sigma);                // Discounting of income that grows
  pibar = 1+infl/400;                     // Gross inflation target in a quarter
  R_ss = pibar/bs;                        // Interest rate
  mc_ss = (ep-1)/ep;                      // Marginal cost
  muw = ew/(ew-1);                        // Wage markup
  rk_ss = (1/bs-1+delta-0*delta)/(1-0);   // Rental rate
  kf = alpha*mc_ss/rk_ss;                 // Capital to output
  f_ss = (kf^alpha)^(1/(1-alpha))*nss;    // Gross production
  y_ss = f_ss-Phi;                        // Output
  w_ss = (1-alpha)*mc_ss*f_ss/nss;        // Real wage
  k_ss = gz*kf*f_ss;                      // Capital
  i_ss = (1-(1-delta)/gz)*k_ss;           // Investment
  g_ss = gy*y_ss;                         // Government purchases
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss-i_ss-g_ss;                  // Consumption
  t_ss = g_ss;                            // Lump-sum taxes
  x_ss = (1-h/gz)*c_ss;                   // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  chi = w_ss*mu_ss/(muw*nss^varphi);      // Weight of work in utility
  ak = ep*(1+kim);                        // Exponent of Dotsey-King demand
  akw = ew*(1+kimw);                      // Exponent of Dotsey-King demand for labor
  // variables
  z_gz = 1;
  y = y_ss;
  c = c_ss;
  x = x_ss;
  mu = mu_ss;
  n = nss;
  w = w_ss;
  k = k_ss;
  i = i_ss;
  q = 1;
  rk = rk_ss;
  ret = 1/bs;
  u = 1;
  g = g_ss;
  R = R_ss;
  pi = pibar;
  mc = mc_ss;
  t = t_ss;
  z_rp = 1;
  z_a = 1;
  z_b = 1;
  z_w = 1;
  piw = pibar;
  vtw = 1;
  psw = 1;
  s1w = chi*nss^(1+varphi)/(1-by1*thw);
  s2w = mu_ss*w_ss*nss/(1-by1*thw);
  s3w = mu_ss*w_ss*nss/(1-by1*thw);
  l1w = 1;
  l2w = 1;
  hrs = nss;
  dp = 1;
  f = f_ss;
  z_i = 1;
  z_p = 1;
  vt = 1;
  ps = 1;
  s1 = mu_ss*mc_ss*y_ss/(1-by1*thp);
  s2 = mu_ss*y_ss/(1-by1*thp);
  s3 = mu_ss*y_ss/(1-by1*thp);
  l1 = 1;
  l2 = 1;
  z_g = 1;
  y_f = y_ss;
  c_f = c_ss;
  x_f = x_ss;
  mu_f = mu_ss;
  n_f = nss;
  w_f = w_ss;
  k_f = k_ss;
  i_f = i_ss;
  q_f = 1;
  rk_f = rk_ss;
  ret_f = 1/bs;
  u_f = 1;
  g_f = g_ss;
  R_f = 1/bs;
  t_f = t_ss;
  f_f = f_ss;
end;

shocks;
  var e_a; stderr 0.01;
  var e_rp; stderr 0.01;
  var e_i; stderr 0.01;
  var e_p; stderr 0.01;
  var e_w; stderr 0.01;
  var e_g; stderr 0.01;
  var e_m; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y c i n w pi R;
