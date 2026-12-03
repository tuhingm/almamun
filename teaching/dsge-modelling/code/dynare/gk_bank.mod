// gk_bank.mod -- real economy with a banking sector (Gertler-Karadi type) and a capital-quality shock
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
// kpsi = 0: no credit policy.  kpsi > 0: the central bank lends directly when the spread rises.
var C L Y K I Q Z w Rk Rd M x N phi nu eta Omega psi lxi xi;
varexo e_xi;
parameters beta alpha delta phil sigb spr phiss etai rho_xi tau psibar kpsi
           Omss lam omb Zss Ylss Yss Kss Iss Css chi;

beta  = 0.99;  alpha = 0.33;  delta = 0.025;  phil = 1;        // discount, capital share, depreciation, inverse Frisch
sigb  = 0.972;                                                 // banker survival probability (a banker lives about 36 quarters)
spr   = 0.0025;                                                // steady-state spread Rk - Rd (1% a year)
phiss = 4;                                                     // steady-state leverage of banks, Q*S/N
etai  = 1.7;                                                   // investment adjustment cost
rho_xi = 0.66;                                                 // persistence of the capital-quality shock
tau   = 0.001;                                                 // resource cost of central-bank intermediation
psibar = 0;  kpsi = 0;                                         // credit policy: steady-state share and response to the spread
// constants implied by the targets (closed forms, derived in the text)
Omss = (1-sigb)/(1-sigb*(1+phiss*beta*spr));
lam  = Omss/phiss + beta*Omss*spr;                             // fraction of assets a banker can divert
omb  = (1-sigb*(spr*phiss+1/beta))/phiss;                      // start-up funds for new bankers
Zss  = 1/beta + spr - (1-delta);
Ylss = (alpha/Zss)^(alpha/(1-alpha));
Yss  = Ylss/3;                                                 // hours are 1/3 in the steady state
Kss  = alpha*Yss/Zss;  Iss = delta*Kss;
Css  = Yss - Iss - tau*psibar*Kss;
chi  = (1-alpha)*Ylss/(Css*(1/3)^phil);                        // weight on leisure, so that hours are 1/3

model;
  M     = beta*C/C(+1);                                              // household stochastic discount factor
  1     = Rd*M;                                                      // deposit rate (Euler equation)
  chi*L^phil = w/C;                                                  // labour supply
  Y     = (xi*K)^alpha*L^(1-alpha);                                  // production with capital quality xi
  w     = (1-alpha)*Y/L;                                             // labour demand
  Z     = alpha*Y/(xi*K);                                            // rental rate of capital
  K     = I(-1) + (1-delta)*xi(-1)*K(-1);                            // capital accumulation
  Rk    = xi*(Z + (1-delta)*Q)/Q(-1);                                // realised return on capital
  Q     = 1 + (etai/2)*(x-1)^2 + etai*x*(x-1) - M*etai*x(+1)^2*(x(+1)-1);  // price of capital
  x     = I/I(-1);
  phi   = eta/(lam - nu);                                            // banks' leverage (the constraint binds)
  nu    = M*Omega(+1)*(Rk(+1) - Rd);                                 // value to a banker of a unit of assets
  eta   = M*Omega(+1)*Rd;                                            // value to a banker of a unit of net worth
  Omega = 1 - sigb + sigb*(eta + phi*nu);                            // shadow value of a unit of net worth
  N     = sigb*((Rk - Rd(-1))*phi(-1)*N(-1) + Rd(-1)*N(-1)) + omb*phi(-1)*N(-1);   // banks' net worth
  psi   = psibar + kpsi*(Rk(+1) - Rd - spr);                         // central bank's share of intermediation
  Y     = C + I*(1 + (etai/2)*(x-1)^2) + tau*psi*Q*(I + (1-delta)*xi*K);   // resources
  Q*(I + (1-delta)*xi*K) = phi*N/(1-psi);                            // assets = private banks' funds + central bank's
  lxi   = rho_xi*lxi(-1) + e_xi;
  xi    = exp(lxi);
end;

steady_state_model;
  M = beta; Rd = 1/beta; Rk = Rd + spr; x = 1; Q = 1; xi = 1; lxi = 0; psi = psibar;
  phi = phiss; Omega = Omss; eta = Omss; nu = beta*Omss*spr;
  Z = Zss; L = 1/3; Y = Yss; K = Kss; I = Iss; w = (1-alpha)*Yss/L; C = Css;
  N = (1-psibar)*Kss/phiss;
end;

shocks;
  var e_xi; stderr 0.05;      // a 5% fall in the quality of capital (read the responses with the sign reversed)
end;

steady;
resid;
check;
stoch_simul(order=1, irf=40, nograph);
