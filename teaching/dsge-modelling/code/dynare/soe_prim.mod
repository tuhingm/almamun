// soe_prim.mod -- the same small open economy written from primitive equations
// (marginal cost, Euler equation, risk sharing, goods-market clearing), no natural-rate algebra
var pi_h mc y c s e i x ys a v;
varexo e_a e_ys e_v;
parameters beta phi alpha theta lambda phi_pi phi_x rho_a rho_ys rho_v;
beta   = 0.99;
phi    = 1;
alpha  = 0.4;
theta  = 0.75;
lambda = (1-theta)*(1-beta*theta)/theta;
phi_pi = 1.5;
phi_x  = 0.125;
rho_a  = 0.9;
rho_ys = 0.8;
rho_v  = 0.5;

model(linear);
  mc   = c + phi*(y - a) + alpha*s - a;                 // marginal cost: real wage in domestic goods, minus productivity
  pi_h = beta*pi_h(+1) + lambda*mc;                     // Phillips curve
  c    = c(+1) - (i - pi_h(+1) - alpha*(s(+1) - s));    // Euler equation (CPI inflation = pi_h + alpha*d(s))
  c    = ys + (1-alpha)*s;                              // complete-markets risk sharing
  y    = (1-alpha)*(c + alpha*s) + alpha*(s + ys);      // goods market: home demand + export demand
  s    = s(-1) + (e - e(-1)) - pi_h;                    // terms of trade
  x    = y - a;                                         // output gap (natural output = a)
  i    = phi_pi*pi_h + phi_x*x + v;                     // policy rule
  ys   = rho_ys*ys(-1) + e_ys;
  a    = rho_a*a(-1) + e_a;
  v    = rho_v*v(-1) + e_v;
end;
shocks;
  var e_a;  stderr 0.01;
  var e_ys; stderr 0.01;
  var e_v;  stderr 0.0025;
end;
check;
stoch_simul(order=1, irf=40, nograph) pi_h x y s e i c;
