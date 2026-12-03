// rbc_adj.mod -- investment adjustment costs
var c n k y w r i A q;
varexo e;
parameters beta alpha delta rho phi chi N_bar kn yn kappa;

beta  = 0.99;
alpha = 0.33;
delta = 0.025;
rho   = 0.95;
phi   = 1;      // 1/phi = Frisch elasticity of labour supply
N_bar = 1/3;     // target: one third of time spent working
kn    = (alpha/(1/beta-1+delta))^(1/(1-alpha));   // steady-state k/n
yn    = kn^alpha;                                  // steady-state y/n
chi   = (1-alpha)*yn/((yn-delta*kn)*N_bar^(1+phi)); // pins down n = 1/3
kappa = 10;   // curvature of the adjustment cost
model;
  q = 1/(1 - kappa*(i/k(-1) - delta));                     // price of installed capital
  q/c = beta*(1/c(+1))*( r(+1) + q(+1)*( 1 - delta
        - (kappa/2)*(i(+1)/k - delta)^2
        + kappa*(i(+1)/k - delta)*(i(+1)/k) ) );           // Euler for capital
  chi*n^phi*c = w;                                         // labour supply
  w = (1-alpha)*y/n;                                       // labour demand
  r = alpha*y/k(-1);                                       // capital demand
  y = A*k(-1)^alpha*n^(1-alpha);                           // production
  k = (1-delta)*k(-1) + i - (kappa/2)*(i/k(-1) - delta)^2*k(-1); // capital with adjustment cost
  y = c + i;                                               // resource constraint
  A = A(-1)^rho*exp(e);                                    // luck
end;

steady_state_model;
  A = 1;
  r = 1/beta - 1 + delta;
  n = N_bar;
  k = n*kn;
  y = k^alpha*n^(1-alpha);
  i = delta*k;
  c = y - i;
  w = (1-alpha)*y/n;
  q = 1;
end;

shocks;
  var e; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, loglinear, irf=40, hp_filter=1600) y c i n w k;
