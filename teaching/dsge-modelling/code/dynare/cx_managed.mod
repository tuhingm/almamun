// cx_managed.mod -- commodity exporter, managed float (rate also responds to depreciation)
var c y s e i pih b mc q pi rc xi;
varexo e_c e_xi;
parameters beta sigma eta phi alpha nu theta lambda psi phi_pi phi_y phi_e rho_c rho_xi;

beta   = 0.99;
sigma  = 2;        // risk aversion
eta    = 1.5;      // elasticity of substitution between home and foreign goods
phi    = 1;
alpha  = 0.4;      // import share of consumption
nu     = 0.1;      // commodity revenue as a share of consumption (steady state)
theta  = 0.75;
lambda = (1-theta)*(1-beta*theta)/theta;
psi    = 0.01;     // premium on net foreign debt
phi_pi = 1.5;
phi_y  = 0.125;
phi_e  = 0.5;      // response of the policy rate to exchange-rate depreciation ("fear of floating")
rho_c  = 0.8;      // persistence of the commodity windfall
rho_xi = 0.8;      // persistence of the risk-premium shock

model(linear);
  mc   = sigma*c + phi*y + alpha*s;                           // marginal cost
  pih  = beta*pih(+1) + lambda*mc;                            // domestic Phillips curve
  c    = c(+1) - (1/sigma)*(i - pih(+1) - alpha*(s(+1)-s));   // Euler equation
  i    = e(+1) - e - psi*b + xi;                              // UIP with a debt premium and a risk-premium shock (world rate = 0)
  s    = s(-1) + (e - e(-1)) - pih;                           // terms of trade
  y    = ((1-alpha)/(1-nu))*(c + eta*alpha*s) + ((alpha-nu)/(1-nu))*eta*s;   // demand for non-commodity output
  b    = b(-1)/beta + (1-nu)*(y - alpha*s) + nu*rc - c;       // net foreign assets: non-commodity income + windfall - consumption
  q    = (1-alpha)*s;                                         // real exchange rate
  pi   = pih + alpha*(s - s(-1));                             // CPI inflation
  rc   = rho_c*rc(-1) + e_c;                                  // commodity windfall
  xi   = rho_xi*xi(-1) + e_xi;                                // capital-flow (risk-premium) shock
  i = phi_pi*pih + phi_y*y + phi_e*(e - e(-1));
end;

shocks;
  var e_c;  stderr 0.10;      // a 10% rise in commodity revenue = 1% of consumption
  var e_xi; stderr 0.0025;    // a 1 percentage point (annualised) rise in the premium
end;

check;
stoch_simul(order=1, irf=40, nograph) c y s e i pih b q pi;
