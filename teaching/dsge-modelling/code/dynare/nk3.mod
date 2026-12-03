// nk3.mod -- the three-equation New Keynesian model (log-linear)
var pi x i y n a v rn;
varexo e_a e_v;
parameters beta sigma phi theta lambda kappa psi phi_pi phi_x rho_a rho_v;

beta   = 0.99;    // discount factor
sigma  = 1;       // curvature of utility (log utility)
phi    = 1;       // inverse Frisch elasticity
theta  = 0.75;    // Calvo: probability a price stays fixed (4 quarters on average)
lambda = (1-theta)*(1-beta*theta)/theta;   // price-adjustment speed
kappa  = lambda*(sigma+phi);               // slope of the Phillips curve
psi    = (1+phi)/(sigma+phi);              // response of natural output to technology
phi_pi = 1.5;     // Taylor rule: response to inflation
phi_x  = 0.125;   // Taylor rule: response to the output gap
rho_a  = 0.9;     // persistence of technology
rho_v  = 0.5;     // persistence of the monetary shock

model(linear);
  pi = beta*pi(+1) + kappa*x;                  // Phillips curve (Bakery's pricing)
  x  = x(+1) - (1/sigma)*(i - pi(+1) - rn);    // IS curve (Ayesha's Euler equation)
  i  = phi_pi*pi + phi_x*x + v;                // Taylor rule (the central bank)
  rn = sigma*psi*(rho_a-1)*a;                  // natural rate of interest
  y  = x + psi*a;                              // output = gap + natural output
  n  = y - a;                                  // hours: y = a + n
  a  = rho_a*a(-1) + e_a;                      // technology
  v  = rho_v*v(-1) + e_v;                      // monetary policy shock
end;

shocks;
  var e_a; stderr 0.01;
  var e_v; stderr 0.0025;
end;

check;
stoch_simul(order=1, irf=40, nograph) pi x i y n;
