// rbc_util.mod -- variable capital utilisation
var c n k y w r i A u dep;
varexo e;
parameters beta alpha delta rho phi chi N_bar kn yn delta1 delta2;

beta  = 0.99;
alpha = 0.33;
delta = 0.025;
rho   = 0.95;
phi   = 1;      // 1/phi = Frisch elasticity of labour supply
N_bar = 1/3;     // target: one third of time spent working
kn    = (alpha/(1/beta-1+delta))^(1/(1-alpha));   // steady-state k/n
yn    = kn^alpha;                                  // steady-state y/n
chi   = (1-alpha)*yn/((yn-delta*kn)*N_bar^(1+phi)); // pins down n = 1/3
delta1 = 1/beta - 1 + delta;   // makes u = 1 optimal in steady state
delta2 = delta1;               // curvature of the utilisation cost
model;
  1/c = beta*(1/c(+1))*(r(+1)*u(+1) - dep(+1) + 1);        // Euler equation
  r = delta1 + delta2*(u-1);                               // optimal utilisation
  chi*n^phi*c = w;                                         // labour supply
  w = (1-alpha)*y/n;                                       // labour demand
  r = alpha*y/(u*k(-1));                                   // rental rate of effective capital
  y = A*(u*k(-1))^alpha*n^(1-alpha);                       // production with utilisation
  k = (1-dep)*k(-1) + i;                                   // capital accumulation
  y = c + i;                                               // resource constraint
  A = A(-1)^rho*exp(e);                                    // luck
  dep = delta + delta1*(u-1) + (delta2/2)*(u-1)^2;         // depreciation rises with use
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
  u = 1;
  dep = delta;
end;

shocks;
  var e; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, loglinear, irf=40, hp_filter=1600) y c i n w k;
