// fiscal.mod -- RBC economy with government spending, lump-sum taxes, public debt, and a share lam of hand-to-mouth households.
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
var c cr ch k i L Y w rk R G T d lg;
varexo e_g;
parameters beta alpha delta phi lam gy tauT phiG rho_g chi Gbar Tbar Rss rkss klss Lss Kss Yss wss Iss Css chss crss;
beta = 0.99;  alpha = 0.33;  delta = 0.025;  phi = 1;
lam  = 0.0;            // share of hand-to-mouth households (0 = representative household)
gy   = 0.20;           // government spending, share of output
tauT = 0.05;           // speed at which taxes respond to debt
phiG = 1;              // share of a change in spending paid for by taxes in the same quarter (1 = balanced budget)
rho_g = 0.9;
// steady state in closed form (hours are 1/3; debt is zero)
Rss  = 1/beta;  rkss = 1/beta - 1 + delta;
klss = (alpha/rkss)^(1/(1-alpha));                         // capital per hour
Lss  = 1/3;  Kss = klss*Lss;  Yss = Kss^alpha*Lss^(1-alpha);
Gbar = gy*Yss;  Tbar = Gbar;
wss  = (1-alpha)*Yss/Lss;  Iss = delta*Kss;  Css = Yss - Iss - Gbar;
chss = wss*Lss - Tbar;  crss = (Css - lam*chss)/(1-lam);
chi  = wss/(crss*Lss^phi);
model;
  c = (1-lam)*cr + lam*ch;                                   // aggregate consumption
  ch = w*L - T;                                              // hand-to-mouth households consume their after-tax wage
  1/cr = beta*(1/cr(+1))*R;                                  // Euler equation of the representative saver
  R = rk(+1) + 1 - delta;                                    // return on capital = real rate
  chi*L^phi = w/cr;                                          // labour supply
  Y = k(-1)^alpha*L^(1-alpha);                               // production
  w = (1-alpha)*Y/L;  rk = alpha*Y/k(-1);                    // factor prices
  k = (1-delta)*k(-1) + i;                                   // capital accumulation
  Y = c + i + G;                                             // resources
  d = R(-1)*d(-1) + G - T;                                   // public debt
  T = Tbar + phiG*(G-Gbar) + tauT*d(-1);                     // tax rule: pay for part of spending now, the rest by repaying debt
  lg = rho_g*lg(-1) + e_g;
  G = Gbar*exp(lg);
end;

steady_state_model;
  R = Rss; rk = rkss; L = Lss; k = Kss; Y = Yss; w = wss; i = Iss; G = Gbar; T = Tbar; d = 0; lg = 0;
  c = Css; ch = chss; cr = crss;
end;
shocks;
  var e_g; stderr 0.01;       // a 1% rise in government spending (1% of the steady-state level)
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
