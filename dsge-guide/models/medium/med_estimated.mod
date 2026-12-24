// Medium-scale New Keynesian model (Smets-Wouters type, flexible wages) at its estimated values.
// The 13 estimated parameters and 6 shock sizes are the posterior means of med.mod, estimated on US data for 1966-2007
// (DSGE Guide, "Medium-Scale New Keynesian Model"). beta, delta, alpha and gy are calibrated.
// All variables are in percent; pi and R are quarterly.
var y c i k q rk l w mc pi R a b ei g ep YGR CGR IGR INFL INT;
varexo e_a e_b e_i e_g e_p e_R;
parameters beta delta alpha cy iy gy h phi_i sigma_l iota_p xi_p psi_pi psi_y rho_R rho_a rho_b rho_i rho_g rho_p;

beta = 0.995;  delta = 0.025;  alpha = 0.3;  gy = 0.18;
iy = delta * alpha / (1/beta - 1 + delta);  cy = 1 - iy - gy;      // steady-state expenditure shares
h = 0.9142;  phi_i = 5.5200;  sigma_l = 1.2920;  iota_p = 0.5866;  xi_p = 0.9581;
psi_pi = 1.2709;  psi_y = 0.2359;  rho_R = 0.8464;
rho_a = 0.9556;  rho_b = 0.2831;  rho_i = 0.2822;  rho_g = 0.9648;  rho_p = 0.1426;

model(linear);
  # kappa = (1 - xi_p) * (1 - beta*xi_p) / xi_p / (1 + beta*iota_p);
  c  = h/(1+h)*c(-1) + 1/(1+h)*c(+1) - (1-h)/(1+h)*(R - pi(+1)) + b;      // consumption Euler with habits
  i  = 1/(1+beta)*i(-1) + beta/(1+beta)*i(+1) + 1/((1+beta)*phi_i)*q + ei; // investment
  q  = beta*(1-delta)*q(+1) + (1 - beta*(1-delta))*rk(+1) - (R - pi(+1)); // Tobin's q
  k  = (1-delta)*k(-1) + delta*i;                                        // capital
  y  = a + alpha*k(-1) + (1-alpha)*l;                                    // production
  rk = w + l - k(-1);                                                    // cost minimization
  mc = alpha*rk + (1-alpha)*w - a;                                       // real marginal cost
  w  = sigma_l*l + (c - h*c(-1))/(1-h);                                  // labour supply
  pi = iota_p/(1+beta*iota_p)*pi(-1) + beta/(1+beta*iota_p)*pi(+1) + kappa*mc + ep;  // Phillips curve
  y  = cy*c + iy*i + gy*g;                                               // resource constraint
  R  = rho_R*R(-1) + (1-rho_R)*(psi_pi*pi + psi_y*y) + e_R;               // Taylor rule
  a  = rho_a*a(-1) + e_a;   b = rho_b*b(-1) + e_b;   ei = rho_i*ei(-1) + e_i;
  g  = rho_g*g(-1) + e_g;   ep = rho_p*ep(-1) + e_p;
  YGR = y - y(-1);  CGR = c - c(-1);  IGR = i - i(-1);  INFL = 4*pi;  INT = 4*R;   // measurement
end;

shocks;
  var e_a; stderr 0.8062;  var e_b; stderr 0.2453;  var e_i; stderr 1.7419;
  var e_g; stderr 2.7673;    var e_p; stderr 0.1290;  var e_R; stderr 0.2348;
end;

steady;
check;

stoch_simul(order=1, irf=20, hp_filter=1600, nograph) y c i pi R;
