// Auclert, Rognlie and Straub (2025), four countries with hand-to-mouth households
// Written by the OES model designer (Dr Tuhin Al Mamun), https://tuhingm.github.io/almamun/oes/dsge/
// Features: exchange rate: currency union; import tariffs; hand-to-mouth households; goods prices: perfect competition; wages: sticky, Calvo; monetary policy: interest-rate rule; public debt; countries: H, A, B, C; values that differ between countries: elasticity between home and foreign goods.

var y_H gdp_H c_H cs_H ch_H mu_H n_H w_H R_H pi_H t_H b_H muh_H ph_H d_H nfa_H z_rp_H z_a_H z_b_H z_w_H ws_H
    h1_H h2_H dw_H hrs_H y_A gdp_A c_A cs_A ch_A mu_A n_A w_A R_A pi_A t_A b_A muh_A ph_A d_A nfa_A z_rp_A
    z_a_A z_b_A z_w_A ws_A h1_A h2_A dw_A hrs_A y_B gdp_B c_B cs_B ch_B mu_B n_B w_B R_B pi_B t_B b_B muh_B
    ph_B d_B nfa_B z_rp_B z_a_B z_b_B z_w_B ws_B h1_B h2_B dw_B hrs_B y_C gdp_C c_C cs_C ch_C mu_C n_C w_C R_C
    pi_C t_C b_C muh_C ph_C d_C nfa_C z_rp_C z_a_C z_b_C z_w_C ws_C h1_C h2_C dw_C hrs_C rer_A rer_B rer_C tar
    pd_A_H pd_B_H pd_C_H pd_H_A pd_B_A pd_C_A pd_H_B pd_A_B pd_C_B pd_H_C pd_A_C pd_B_C z_fx_A z_fx_B z_fx_C
    piu yu;
varexo e_rp_H e_a_H e_b_H e_w_H e_rp_A e_a_A e_b_A e_w_A e_rp_B e_a_B e_b_B e_w_B e_rp_C e_a_C e_b_C e_w_C
    e_tar e_fx_A e_fx_B e_fx_C e_m;
parameters beta sigma varphi nss lam ew thw infl rhor phipi phiy phidy tbar by phib om eta_H eta_A eta_B eta_C
    psib retal sz_H sz_A sz_B sz_C rho_rp rho_a rho_b rho_w rho_tar rho_fx pibar R_ss muw f_ss y_ss w_ss d_ss
    c_ss b_ss t_ss ch_ss cs_ss x_ss mu_ss muh_ss chi;

// ---- parameters ----
beta = 0.9999;          // Discount factor
sigma = 0.558659218;    // Curvature of consumption utility
varphi = 1;             // Inverse Frisch elasticity
nss = 0.3;              // Hours in the steady state
lam = 0.3;              // Share of hand-to-mouth households
ew = 6;                 // Elasticity between types of labor
thw = 0.98;             // Share of wages that stay the same
infl = 0;               // Inflation target, % a year
rhor = 0;               // Smoothing of the interest rate
phipi = 1.5;            // Reaction to inflation
phiy = 0;               // Reaction to output
phidy = 0;              // Reaction to output growth
tbar = 0;               // Tariff in the steady state
by = 0.1;               // Public debt to annual output
phib = 0.001;           // Reaction of taxes to debt
om = 0.11011011;        // Openness
eta_H = 1.15;           // Elasticity between home and foreign goods, H
eta_A = 1.5;            // Elasticity between home and foreign goods, A
eta_B = 1.5;            // Elasticity between home and foreign goods, B
eta_C = 1.5;            // Elasticity between home and foreign goods, C
psib = 0.001;           // Cost or premium of foreign debt
retal = 0;              // Retaliation: tariff of the others for each point
sz_H = 0.001;           // Size of H
sz_A = 0.3;             // Size of A
sz_B = 0.3;             // Size of B
sz_C = 0.399;           // Size of C
rho_rp = 0.7;           // Persistence, risk premium
rho_a = 0.95;           // Persistence, productivity
rho_b = 0.9;            // Persistence, preferences
rho_w = 0.5;            // Persistence, wage markup
rho_tar = 0;            // Persistence, tariff
rho_fx = 0.8;           // Persistence, exchange rate

model;
  // Households (H)
  mu_H = z_b_H*cs_H^(-sigma);
  1 = beta*mu_H(+1)/mu_H*z_rp_H*R_H/pi_H(+1);
  ch_H = w_H*n_H - t_H;
  muh_H = z_b_H*ch_H^(-sigma);
  c_H = (1-lam)*cs_H + lam*ch_H;
  // Labor market (H)
  h1_H = z_w_H*chi*((w_H/w_ss)^ew*n_H)^(1+varphi) + beta*thw*(pi_H(+1)/pibar)^(ew*(1+varphi))*h1_H(+1);
  h2_H = ((1-lam)*mu_H + lam*muh_H)*(w_H/w_ss)^ew*n_H + beta*thw*(pi_H(+1)/pibar)^(ew-1)*h2_H(+1);
  (ws_H/w_ss)^(1+ew*varphi) = muw*h1_H/(w_ss*h2_H);
  (w_H/w_ss)^(1-ew) = (1-thw)*(ws_H/w_ss)^(1-ew) + thw*(w_H(-1)/w_ss*pibar/pi_H)^(1-ew);
  dw_H = (1-thw)*(ws_H/w_H)^(-ew) + thw*(w_H/w_H(-1)*pi_H/pibar)^ew*dw_H(-1);
  hrs_H = n_H*dw_H;
  // Firms (H)
  y_H = z_a_H*n_H;
  w_H = ph_H*y_H/n_H;
  // Households (A)
  mu_A = z_b_A*cs_A^(-sigma);
  1 = beta*mu_A(+1)/mu_A*z_rp_A*R_A/pi_A(+1);
  ch_A = w_A*n_A - t_A;
  muh_A = z_b_A*ch_A^(-sigma);
  c_A = (1-lam)*cs_A + lam*ch_A;
  // Labor market (A)
  h1_A = z_w_A*chi*((w_A/w_ss)^ew*n_A)^(1+varphi) + beta*thw*(pi_A(+1)/pibar)^(ew*(1+varphi))*h1_A(+1);
  h2_A = ((1-lam)*mu_A + lam*muh_A)*(w_A/w_ss)^ew*n_A + beta*thw*(pi_A(+1)/pibar)^(ew-1)*h2_A(+1);
  (ws_A/w_ss)^(1+ew*varphi) = muw*h1_A/(w_ss*h2_A);
  (w_A/w_ss)^(1-ew) = (1-thw)*(ws_A/w_ss)^(1-ew) + thw*(w_A(-1)/w_ss*pibar/pi_A)^(1-ew);
  dw_A = (1-thw)*(ws_A/w_A)^(-ew) + thw*(w_A/w_A(-1)*pi_A/pibar)^ew*dw_A(-1);
  hrs_A = n_A*dw_A;
  // Firms (A)
  y_A = z_a_A*n_A;
  w_A = ph_A*y_A/n_A;
  // Households (B)
  mu_B = z_b_B*cs_B^(-sigma);
  1 = beta*mu_B(+1)/mu_B*z_rp_B*R_B/pi_B(+1);
  ch_B = w_B*n_B - t_B;
  muh_B = z_b_B*ch_B^(-sigma);
  c_B = (1-lam)*cs_B + lam*ch_B;
  // Labor market (B)
  h1_B = z_w_B*chi*((w_B/w_ss)^ew*n_B)^(1+varphi) + beta*thw*(pi_B(+1)/pibar)^(ew*(1+varphi))*h1_B(+1);
  h2_B = ((1-lam)*mu_B + lam*muh_B)*(w_B/w_ss)^ew*n_B + beta*thw*(pi_B(+1)/pibar)^(ew-1)*h2_B(+1);
  (ws_B/w_ss)^(1+ew*varphi) = muw*h1_B/(w_ss*h2_B);
  (w_B/w_ss)^(1-ew) = (1-thw)*(ws_B/w_ss)^(1-ew) + thw*(w_B(-1)/w_ss*pibar/pi_B)^(1-ew);
  dw_B = (1-thw)*(ws_B/w_B)^(-ew) + thw*(w_B/w_B(-1)*pi_B/pibar)^ew*dw_B(-1);
  hrs_B = n_B*dw_B;
  // Firms (B)
  y_B = z_a_B*n_B;
  w_B = ph_B*y_B/n_B;
  // Households (C)
  mu_C = z_b_C*cs_C^(-sigma);
  1 = beta*mu_C(+1)/mu_C*z_rp_C*R_C/pi_C(+1);
  ch_C = w_C*n_C - t_C;
  muh_C = z_b_C*ch_C^(-sigma);
  c_C = (1-lam)*cs_C + lam*ch_C;
  // Labor market (C)
  h1_C = z_w_C*chi*((w_C/w_ss)^ew*n_C)^(1+varphi) + beta*thw*(pi_C(+1)/pibar)^(ew*(1+varphi))*h1_C(+1);
  h2_C = ((1-lam)*mu_C + lam*muh_C)*(w_C/w_ss)^ew*n_C + beta*thw*(pi_C(+1)/pibar)^(ew-1)*h2_C(+1);
  (ws_C/w_ss)^(1+ew*varphi) = muw*h1_C/(w_ss*h2_C);
  (w_C/w_ss)^(1-ew) = (1-thw)*(ws_C/w_ss)^(1-ew) + thw*(w_C(-1)/w_ss*pibar/pi_C)^(1-ew);
  dw_C = (1-thw)*(ws_C/w_C)^(-ew) + thw*(w_C/w_C(-1)*pi_C/pibar)^ew*dw_C(-1);
  hrs_C = n_C*dw_C;
  // Firms (C)
  y_C = z_a_C*n_C;
  w_C = ph_C*y_C/n_C;
  // Trade (H)
  pd_A_H = ph_A*rer_A*(1 + (tbar + tar));
  pd_B_H = ph_B*rer_B*(1 + (tbar + tar));
  pd_C_H = ph_C*rer_C*(1 + (tbar + tar));
  1 = (1-om*(1-sz_H))*ph_H^(1-eta_H) + om*sz_A*pd_A_H^(1-eta_H) + om*sz_B*pd_B_H^(1-eta_H) + om*sz_C*pd_C_H^(1-eta_H);
  y_H = (1-om*(1-sz_H))*ph_H^(-eta_H)*d_H + sz_A/sz_H*om*sz_H*pd_H_A^(-eta_A)*d_A + sz_B/sz_H*om*sz_H*pd_H_B^(-eta_B)*d_B + sz_C/sz_H*om*sz_H*pd_H_C^(-eta_C)*d_C;
  sz_H*nfa_H + sz_A*nfa_A*rer_A + sz_B*nfa_B*rer_B + sz_C*nfa_C*rer_C = 0;
  // Trade (A)
  pd_H_A = ph_H/rer_A*(1 + (tbar + retal*tar));
  pd_B_A = ph_B*rer_B/rer_A*(1 + tbar);
  pd_C_A = ph_C*rer_C/rer_A*(1 + tbar);
  1 = (1-om*(1-sz_A))*ph_A^(1-eta_A) + om*sz_H*pd_H_A^(1-eta_A) + om*sz_B*pd_B_A^(1-eta_A) + om*sz_C*pd_C_A^(1-eta_A);
  y_A = (1-om*(1-sz_A))*ph_A^(-eta_A)*d_A + sz_H/sz_A*om*sz_A*pd_A_H^(-eta_H)*d_H + sz_B/sz_A*om*sz_A*pd_A_B^(-eta_B)*d_B + sz_C/sz_A*om*sz_A*pd_A_C^(-eta_C)*d_C;
  nfa_A = R_H(-1)/pi_H*rer_A(-1)/rer_A*nfa_A(-1) + sz_H/sz_A*ph_A*rer_A/rer_A*om*sz_A*pd_A_H^(-eta_H)*d_H + sz_B/sz_A*ph_A*rer_A/rer_B*rer_B/rer_A*om*sz_A*pd_A_B^(-eta_B)*d_B + sz_C/sz_A*ph_A*rer_A/rer_C*rer_C/rer_A*om*sz_A*pd_A_C^(-eta_C)*d_C - (ph_H/rer_A*om*sz_H*pd_H_A^(-eta_A)*d_A + ph_B*rer_B/rer_A*om*sz_B*pd_B_A^(-eta_A)*d_A + ph_C*rer_C/rer_A*om*sz_C*pd_C_A^(-eta_A)*d_A);
  // Trade (B)
  pd_H_B = ph_H/rer_B*(1 + (tbar + retal*tar));
  pd_A_B = ph_A*rer_A/rer_B*(1 + tbar);
  pd_C_B = ph_C*rer_C/rer_B*(1 + tbar);
  1 = (1-om*(1-sz_B))*ph_B^(1-eta_B) + om*sz_H*pd_H_B^(1-eta_B) + om*sz_A*pd_A_B^(1-eta_B) + om*sz_C*pd_C_B^(1-eta_B);
  y_B = (1-om*(1-sz_B))*ph_B^(-eta_B)*d_B + sz_H/sz_B*om*sz_B*pd_B_H^(-eta_H)*d_H + sz_A/sz_B*om*sz_B*pd_B_A^(-eta_A)*d_A + sz_C/sz_B*om*sz_B*pd_B_C^(-eta_C)*d_C;
  nfa_B = R_H(-1)/pi_H*rer_B(-1)/rer_B*nfa_B(-1) + sz_H/sz_B*ph_B*rer_B/rer_B*om*sz_B*pd_B_H^(-eta_H)*d_H + sz_A/sz_B*ph_B*rer_B/rer_A*rer_A/rer_B*om*sz_B*pd_B_A^(-eta_A)*d_A + sz_C/sz_B*ph_B*rer_B/rer_C*rer_C/rer_B*om*sz_B*pd_B_C^(-eta_C)*d_C - (ph_H/rer_B*om*sz_H*pd_H_B^(-eta_B)*d_B + ph_A*rer_A/rer_B*om*sz_A*pd_A_B^(-eta_B)*d_B + ph_C*rer_C/rer_B*om*sz_C*pd_C_B^(-eta_B)*d_B);
  // Trade (C)
  pd_H_C = ph_H/rer_C*(1 + (tbar + retal*tar));
  pd_A_C = ph_A*rer_A/rer_C*(1 + tbar);
  pd_B_C = ph_B*rer_B/rer_C*(1 + tbar);
  1 = (1-om*(1-sz_C))*ph_C^(1-eta_C) + om*sz_H*pd_H_C^(1-eta_C) + om*sz_A*pd_A_C^(1-eta_C) + om*sz_B*pd_B_C^(1-eta_C);
  y_C = (1-om*(1-sz_C))*ph_C^(-eta_C)*d_C + sz_H/sz_C*om*sz_C*pd_C_H^(-eta_H)*d_H + sz_A/sz_C*om*sz_C*pd_C_A^(-eta_A)*d_A + sz_B/sz_C*om*sz_C*pd_C_B^(-eta_B)*d_B;
  nfa_C = R_H(-1)/pi_H*rer_C(-1)/rer_C*nfa_C(-1) + sz_H/sz_C*ph_C*rer_C/rer_C*om*sz_C*pd_C_H^(-eta_H)*d_H + sz_A/sz_C*ph_C*rer_C/rer_A*rer_A/rer_C*om*sz_C*pd_C_A^(-eta_A)*d_A + sz_B/sz_C*ph_C*rer_C/rer_B*rer_B/rer_C*om*sz_C*pd_C_B^(-eta_B)*d_B - (ph_H/rer_C*om*sz_H*pd_H_C^(-eta_C)*d_C + ph_A*rer_A/rer_C*om*sz_A*pd_A_C^(-eta_C)*d_C + ph_B*rer_B/rer_C*om*sz_B*pd_B_C^(-eta_C)*d_C);
  // International asset market
  1 = beta*mu_A(+1)/mu_A*R_H/pi_H(+1)*rer_A/rer_A(+1)*z_fx_A*exp(-psib*nfa_A);
  1 = beta*mu_B(+1)/mu_B*R_H/pi_H(+1)*rer_B/rer_B(+1)*z_fx_B*exp(-psib*nfa_B);
  1 = beta*mu_C(+1)/mu_C*R_H/pi_H(+1)*rer_C/rer_C(+1)*z_fx_C*exp(-psib*nfa_C);
  // Government (H)
  b_H = R_H(-1)/pi_H*b_H(-1) + 0 - t_H - ((tbar + tar)*ph_A*rer_A*om*sz_A*pd_A_H^(-eta_H)*d_H + (tbar + tar)*ph_B*rer_B*om*sz_B*pd_B_H^(-eta_H)*d_H + (tbar + tar)*ph_C*rer_C*om*sz_C*pd_C_H^(-eta_H)*d_H);
  t_H = t_ss + phib*(b_H(-1) - b_ss);
  // GDP (H)
  gdp_H = c_H + sz_A/sz_H*ph_H/rer_A*rer_A*om*sz_H*pd_H_A^(-eta_A)*d_A + sz_B/sz_H*ph_H/rer_B*rer_B*om*sz_H*pd_H_B^(-eta_B)*d_B + sz_C/sz_H*ph_H/rer_C*rer_C*om*sz_H*pd_H_C^(-eta_C)*d_C - (ph_A*rer_A*om*sz_A*pd_A_H^(-eta_H)*d_H + ph_B*rer_B*om*sz_B*pd_B_H^(-eta_H)*d_H + ph_C*rer_C*om*sz_C*pd_C_H^(-eta_H)*d_H) - (tbar + tar)*ph_A*rer_A*om*sz_A*pd_A_H^(-eta_H)*d_H - (tbar + tar)*ph_B*rer_B*om*sz_B*pd_B_H^(-eta_H)*d_H - (tbar + tar)*ph_C*rer_C*om*sz_C*pd_C_H^(-eta_H)*d_H;
  // Market clearing (H)
  d_H = c_H;
  // Government (A)
  b_A = R_A(-1)/pi_A*b_A(-1) + 0 - t_A - ((tbar + retal*tar)*ph_H/rer_A*om*sz_H*pd_H_A^(-eta_A)*d_A + tbar*ph_B*rer_B/rer_A*om*sz_B*pd_B_A^(-eta_A)*d_A + tbar*ph_C*rer_C/rer_A*om*sz_C*pd_C_A^(-eta_A)*d_A);
  t_A = t_ss + phib*(b_A(-1) - b_ss);
  // GDP (A)
  gdp_A = c_A + sz_H/sz_A*ph_A*rer_A/rer_A*om*sz_A*pd_A_H^(-eta_H)*d_H + sz_B/sz_A*ph_A*rer_A/rer_B*rer_B/rer_A*om*sz_A*pd_A_B^(-eta_B)*d_B + sz_C/sz_A*ph_A*rer_A/rer_C*rer_C/rer_A*om*sz_A*pd_A_C^(-eta_C)*d_C - (ph_H/rer_A*om*sz_H*pd_H_A^(-eta_A)*d_A + ph_B*rer_B/rer_A*om*sz_B*pd_B_A^(-eta_A)*d_A + ph_C*rer_C/rer_A*om*sz_C*pd_C_A^(-eta_A)*d_A) - (tbar + retal*tar)*ph_H/rer_A*om*sz_H*pd_H_A^(-eta_A)*d_A - tbar*ph_B*rer_B/rer_A*om*sz_B*pd_B_A^(-eta_A)*d_A - tbar*ph_C*rer_C/rer_A*om*sz_C*pd_C_A^(-eta_A)*d_A;
  // Market clearing (A)
  d_A = c_A;
  // Government (B)
  b_B = R_B(-1)/pi_B*b_B(-1) + 0 - t_B - ((tbar + retal*tar)*ph_H/rer_B*om*sz_H*pd_H_B^(-eta_B)*d_B + tbar*ph_A*rer_A/rer_B*om*sz_A*pd_A_B^(-eta_B)*d_B + tbar*ph_C*rer_C/rer_B*om*sz_C*pd_C_B^(-eta_B)*d_B);
  t_B = t_ss + phib*(b_B(-1) - b_ss);
  // GDP (B)
  gdp_B = c_B + sz_H/sz_B*ph_B*rer_B/rer_B*om*sz_B*pd_B_H^(-eta_H)*d_H + sz_A/sz_B*ph_B*rer_B/rer_A*rer_A/rer_B*om*sz_B*pd_B_A^(-eta_A)*d_A + sz_C/sz_B*ph_B*rer_B/rer_C*rer_C/rer_B*om*sz_B*pd_B_C^(-eta_C)*d_C - (ph_H/rer_B*om*sz_H*pd_H_B^(-eta_B)*d_B + ph_A*rer_A/rer_B*om*sz_A*pd_A_B^(-eta_B)*d_B + ph_C*rer_C/rer_B*om*sz_C*pd_C_B^(-eta_B)*d_B) - (tbar + retal*tar)*ph_H/rer_B*om*sz_H*pd_H_B^(-eta_B)*d_B - tbar*ph_A*rer_A/rer_B*om*sz_A*pd_A_B^(-eta_B)*d_B - tbar*ph_C*rer_C/rer_B*om*sz_C*pd_C_B^(-eta_B)*d_B;
  // Market clearing (B)
  d_B = c_B;
  // Government (C)
  b_C = R_C(-1)/pi_C*b_C(-1) + 0 - t_C - ((tbar + retal*tar)*ph_H/rer_C*om*sz_H*pd_H_C^(-eta_C)*d_C + tbar*ph_A*rer_A/rer_C*om*sz_A*pd_A_C^(-eta_C)*d_C + tbar*ph_B*rer_B/rer_C*om*sz_B*pd_B_C^(-eta_C)*d_C);
  t_C = t_ss + phib*(b_C(-1) - b_ss);
  // GDP (C)
  gdp_C = c_C + sz_H/sz_C*ph_C*rer_C/rer_C*om*sz_C*pd_C_H^(-eta_H)*d_H + sz_A/sz_C*ph_C*rer_C/rer_A*rer_A/rer_C*om*sz_C*pd_C_A^(-eta_A)*d_A + sz_B/sz_C*ph_C*rer_C/rer_B*rer_B/rer_C*om*sz_C*pd_C_B^(-eta_B)*d_B - (ph_H/rer_C*om*sz_H*pd_H_C^(-eta_C)*d_C + ph_A*rer_A/rer_C*om*sz_A*pd_A_C^(-eta_C)*d_C + ph_B*rer_B/rer_C*om*sz_B*pd_B_C^(-eta_C)*d_C) - (tbar + retal*tar)*ph_H/rer_C*om*sz_H*pd_H_C^(-eta_C)*d_C - tbar*ph_A*rer_A/rer_C*om*sz_A*pd_A_C^(-eta_C)*d_C - tbar*ph_B*rer_B/rer_C*om*sz_B*pd_B_C^(-eta_C)*d_C;
  // Market clearing (C)
  d_C = c_C;
  // Monetary policy
  piu = pi_H^sz_H*pi_A^sz_A*pi_B^sz_B*pi_C^sz_C;
  yu = gdp_H^sz_H*gdp_A^sz_A*gdp_B^sz_B*gdp_C^sz_C;
  R_H/R_ss = (R_H(-1)/R_ss)^rhor*((piu/pibar)^phipi*(yu/y_ss)^phiy*(yu/yu(-1))^phidy)^(1-rhor)*exp(e_m);
  rer_A/rer_A(-1)*pi_H = pi_A;
  rer_B/rer_B(-1)*pi_H = pi_B;
  rer_C/rer_C(-1)*pi_H = pi_C;
  // Shocks
  log(z_rp_H) = rho_rp*log(z_rp_H(-1)) + e_rp_H;
  log(z_a_H) = rho_a*log(z_a_H(-1)) + e_a_H;
  log(z_b_H) = rho_b*log(z_b_H(-1)) + e_b_H;
  log(z_w_H) = rho_w*log(z_w_H(-1)) + e_w_H;
  log(z_rp_A) = rho_rp*log(z_rp_A(-1)) + e_rp_A;
  log(z_a_A) = rho_a*log(z_a_A(-1)) + e_a_A;
  log(z_b_A) = rho_b*log(z_b_A(-1)) + e_b_A;
  log(z_w_A) = rho_w*log(z_w_A(-1)) + e_w_A;
  log(z_rp_B) = rho_rp*log(z_rp_B(-1)) + e_rp_B;
  log(z_a_B) = rho_a*log(z_a_B(-1)) + e_a_B;
  log(z_b_B) = rho_b*log(z_b_B(-1)) + e_b_B;
  log(z_w_B) = rho_w*log(z_w_B(-1)) + e_w_B;
  log(z_rp_C) = rho_rp*log(z_rp_C(-1)) + e_rp_C;
  log(z_a_C) = rho_a*log(z_a_C(-1)) + e_a_C;
  log(z_b_C) = rho_b*log(z_b_C(-1)) + e_b_C;
  log(z_w_C) = rho_w*log(z_w_C(-1)) + e_w_C;
  tar = rho_tar*tar(-1) + e_tar;
  log(z_fx_A) = rho_fx*log(z_fx_A(-1)) + e_fx_A;
  log(z_fx_B) = rho_fx*log(z_fx_B(-1)) + e_fx_B;
  log(z_fx_C) = rho_fx*log(z_fx_C(-1)) + e_fx_C;
end;

steady_state_model;
  // constants that follow from the parameters; they are updated whenever a parameter changes
  pibar = 1+infl/400;                     // Gross inflation target in a quarter
  R_ss = pibar/beta;                      // Interest rate
  muw = ew/(ew-1);                        // Wage markup
  f_ss = nss;                             // Gross production
  y_ss = f_ss;                            // Output
  w_ss = f_ss/nss;                        // Real wage
  d_ss = y_ss;                            // Home spending
  c_ss = d_ss;                            // Consumption
  b_ss = 4*by*y_ss;                       // Public debt
  t_ss = (R_ss/pibar-1)*b_ss;             // Lump-sum taxes
  ch_ss = (w_ss*nss-t_ss);                // Consumption of hand-to-mouth households
  cs_ss = (c_ss-lam*ch_ss)/(1-lam);       // Consumption of savers
  x_ss = cs_ss;                           // Consumption in utility
  mu_ss = x_ss^(-sigma);                  // Value of income
  muh_ss = (ch_ss)^(-sigma);              // Value of income, hand-to-mouth
  chi = w_ss*((1-lam)*mu_ss+lam*muh_ss)/(muw*nss^varphi);// Weight of work in utility
  // variables
  y_H = y_ss;
  gdp_H = y_ss;
  c_H = c_ss;
  cs_H = cs_ss;
  ch_H = ch_ss;
  mu_H = mu_ss;
  n_H = nss;
  w_H = w_ss;
  R_H = R_ss;
  pi_H = pibar;
  t_H = t_ss;
  b_H = b_ss;
  muh_H = muh_ss;
  ph_H = 1;
  d_H = d_ss;
  nfa_H = 0;
  z_rp_H = 1;
  z_a_H = 1;
  z_b_H = 1;
  z_w_H = 1;
  ws_H = w_ss;
  h1_H = chi*nss^(1+varphi)/(1-beta*thw);
  h2_H = ((1-lam)*mu_ss+lam*muh_ss)*nss/(1-beta*thw);
  dw_H = 1;
  hrs_H = nss;
  y_A = y_ss;
  gdp_A = y_ss;
  c_A = c_ss;
  cs_A = cs_ss;
  ch_A = ch_ss;
  mu_A = mu_ss;
  n_A = nss;
  w_A = w_ss;
  R_A = R_ss;
  pi_A = pibar;
  t_A = t_ss;
  b_A = b_ss;
  muh_A = muh_ss;
  ph_A = 1;
  d_A = d_ss;
  nfa_A = 0;
  z_rp_A = 1;
  z_a_A = 1;
  z_b_A = 1;
  z_w_A = 1;
  ws_A = w_ss;
  h1_A = chi*nss^(1+varphi)/(1-beta*thw);
  h2_A = ((1-lam)*mu_ss+lam*muh_ss)*nss/(1-beta*thw);
  dw_A = 1;
  hrs_A = nss;
  y_B = y_ss;
  gdp_B = y_ss;
  c_B = c_ss;
  cs_B = cs_ss;
  ch_B = ch_ss;
  mu_B = mu_ss;
  n_B = nss;
  w_B = w_ss;
  R_B = R_ss;
  pi_B = pibar;
  t_B = t_ss;
  b_B = b_ss;
  muh_B = muh_ss;
  ph_B = 1;
  d_B = d_ss;
  nfa_B = 0;
  z_rp_B = 1;
  z_a_B = 1;
  z_b_B = 1;
  z_w_B = 1;
  ws_B = w_ss;
  h1_B = chi*nss^(1+varphi)/(1-beta*thw);
  h2_B = ((1-lam)*mu_ss+lam*muh_ss)*nss/(1-beta*thw);
  dw_B = 1;
  hrs_B = nss;
  y_C = y_ss;
  gdp_C = y_ss;
  c_C = c_ss;
  cs_C = cs_ss;
  ch_C = ch_ss;
  mu_C = mu_ss;
  n_C = nss;
  w_C = w_ss;
  R_C = R_ss;
  pi_C = pibar;
  t_C = t_ss;
  b_C = b_ss;
  muh_C = muh_ss;
  ph_C = 1;
  d_C = d_ss;
  nfa_C = 0;
  z_rp_C = 1;
  z_a_C = 1;
  z_b_C = 1;
  z_w_C = 1;
  ws_C = w_ss;
  h1_C = chi*nss^(1+varphi)/(1-beta*thw);
  h2_C = ((1-lam)*mu_ss+lam*muh_ss)*nss/(1-beta*thw);
  dw_C = 1;
  hrs_C = nss;
  rer_A = 1;
  rer_B = 1;
  rer_C = 1;
  tar = 0;
  pd_A_H = 1;
  pd_B_H = 1;
  pd_C_H = 1;
  pd_H_A = 1;
  pd_B_A = 1;
  pd_C_A = 1;
  pd_H_B = 1;
  pd_A_B = 1;
  pd_C_B = 1;
  pd_H_C = 1;
  pd_A_C = 1;
  pd_B_C = 1;
  z_fx_A = 1;
  z_fx_B = 1;
  z_fx_C = 1;
  piu = pibar;
  yu = y_ss;
end;

shocks;
  var e_tar; stderr 0.1;
end;

steady;
check;
stoch_simul(order=1, irf=40, nograph) y_H c_H pi_H R_H y_A c_A pi_A R_A y_B c_B pi_B R_B y_C c_C pi_C R_C rer_A rer_B rer_C tar;
