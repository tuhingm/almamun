// fa_bgg.mod -- small open economy with a financial accelerator (BGG type) and foreign-currency debt
// Linear model, quarterly, deviations from steady state. All parameters illustrative.
var c l w y mc pih i e tot b k inv q rk fp n rH etot a xi mp;
varexo e_a e_xi e_m;
parameters beta alpha etax phi ak delta psiI psib chi sbar eps theta kappa phi_pi phi_y
           rho_a rho_xi rho_m omega ell R Rk rkss mcss KY iota cy zeta;

beta  = 0.99;   alpha = 0.4;    etax = 1.5;   phi = 1;     // discount, import share, export elasticity, inverse Frisch
ak    = 0.33;   delta = 0.025;  psiI = 0.25;               // capital share, depreciation, investment adjustment
psib  = 0.01;                                              // premium on the country's net foreign debt (Ch. 14)
chi   = 0.05;                                              // elasticity of the external finance premium to leverage
sbar  = 1.005;                                             // steady-state gross premium (quarterly, = 2% a year)
eps   = 6;      theta = 0.75;                              // elasticity of substitution, Calvo
kappa = (1-theta)*(1-beta*theta)/theta;
phi_pi = 1.5;   phi_y = 0.125;
rho_a = 0.9;    rho_xi = 0.8;   rho_m = 0.5;
omega = 0;                                                 // share of firm debt owed in foreign currency
ell   = 2;                                                 // leverage K/N (steady state)
// steady-state constants
R     = 1/beta;
Rk    = sbar*R;                                            // gross return on capital
rkss  = Rk - (1-delta);                                    // marginal product of capital times markup term
mcss  = (eps-1)/eps;
KY    = ak*mcss/rkss;                                      // capital-output ratio (quarterly output)
iota  = delta*KY;                                          // investment share of output
cy    = 1 - iota;                                          // consumption share of output
zeta  = rkss/Rk;

model(linear);
  c   = c(+1) - (i - pih(+1) - alpha*(tot(+1)-tot));                  // Euler equation (CPI real rate)
  w   = c + phi*l + alpha*tot;                                        // labour supply
  y   = a + ak*k(-1) + (1-ak)*l;                                      // production
  w   = mc + y - l;                                                   // labour demand
  pih = beta*pih(+1) + kappa*mc;                                      // Phillips curve
  i   = e(+1) - e - psib*b + xi;                                      // UIP with debt premium
  tot = tot(-1) + e - e(-1) - pih;                                    // terms of trade
  y   = (1-alpha)*cy*(c + alpha*tot) + iota*inv + alpha*cy*etax*tot; // demand for home goods
  b   = b(-1)/beta + alpha*cy*(etax*tot - c - alpha*tot);            // net foreign assets
  k   = (1-delta)*k(-1) + delta*inv;                                  // capital accumulation
  q   = psiI*(inv - k(-1));                                           // price of capital
  rk  = zeta*(mc + y - k(-1)) + (1-zeta)*q - q(-1);                   // ex-post return on capital
  fp  = chi*(q + k - n);                                              // external finance premium
  rk(+1) = rH + fp;                                                   // lenders break even in expectation
  rH  = i - pih(+1);                                                  // real rate in home goods
  n   = ell*rk - (ell-1)*(fp(-1)+rH(-1)) + n(-1) - (ell-1)*omega*(tot - etot(-1)); // entrepreneurs' net worth
  etot = tot(+1);                                                     // helper: expected terms of trade
  a   = rho_a*a(-1) + e_a;
  xi  = rho_xi*xi(-1) + e_xi;
  i   = phi_pi*pih + phi_y*y + mp;                                    // Taylor rule
  mp  = rho_m*mp(-1) + e_m;
end;

shocks;
  var e_a;  stderr 0.01;      // 1% technology shock
  var e_xi; stderr 0.0025;    // premium shock: 1 pp a year
  var e_m;  stderr 0.0025;    // monetary shock: 1 pp a year
end;

check;
stoch_simul(order=1, irf=40, nograph);
