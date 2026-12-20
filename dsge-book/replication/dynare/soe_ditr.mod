// soe_ditr.mod -- small open economy, domestic inflation Taylor rule (DITR)
var pi_h p_h x y s e i pi q c a ys rs v rn;
varexo e_a e_ys e_v;
parameters beta sigma phi alpha theta lambda kappa phi_pi phi_x rho_a rho_ys rho_v;

beta   = 0.99;
sigma  = 1;       // log utility
phi    = 1;       // inverse Frisch elasticity
alpha  = 0.4;     // openness: share of imports in consumption
theta  = 0.75;    // Calvo stickiness
lambda = (1-theta)*(1-beta*theta)/theta;
kappa  = lambda*(1+phi);          // slope of the domestic Phillips curve (sigma=eta=gamma=1)
phi_pi = 1.5;
phi_x  = 0.125;
rho_a  = 0.9;     // domestic technology
rho_ys = 0.8;     // world output
rho_v  = 0.5;     // monetary policy shock

model(linear);
  pi_h = beta*pi_h(+1) + kappa*x;                 // domestic Phillips curve
  x    = x(+1) - (i - pi_h(+1) - rn);        // dynamic IS curve (natural rate below)
  y    = x + a;                                   // output = gap + natural output (y^n = a)
  s    = y - ys;                                  // terms of trade from risk sharing: y = y* + s
  pi_h = p_h - p_h(-1);                           // domestic inflation from the price level
  e    = s + p_h;                                 // nominal exchange rate (foreign price level = 0)
  pi   = pi_h + alpha*(s - s(-1));                // CPI inflation
  q    = (1-alpha)*s;                             // real exchange rate
  c    = ys + q;                                  // consumption from risk sharing
  rn   = -(1-rho_a)*a;                            // natural rate: technology boom lowers it
  rs   = (rho_ys-1)*ys;                           // world natural interest rate
  a    = rho_a*a(-1) + e_a;                       // domestic technology
  ys   = rho_ys*ys(-1) + e_ys;                    // world output
  v    = rho_v*v(-1) + e_v;                       // policy shock
  i = phi_pi*pi_h + phi_x*x + v;       // Taylor rule on DOMESTIC inflation
end;

shocks;
  var e_a;  stderr 0.01;
  var e_ys; stderr 0.01;
  var e_v;  stderr 0.0025;
end;

check;
stoch_simul(order=1, irf=40, nograph) pi_h x y s e i pi c;
