// Designed and implemented by Dr Tuhin Al Mamun.
// Optimal monetary policy with commitment in a nonlinear New Keynesian model with costly price changes (Rotemberg).
// There is no policy rule: ramsey_model finds the path of the interest rate that maximizes the welfare of households.
var c n w mc pi R a g;
varexo e_a e_g;
parameters beta sigma phi eps kappa rho_a rho_g g_y;

beta = 0.99;  sigma = 1.5;  phi = 1;             // discount factor, risk aversion, inverse Frisch elasticity
eps = 6;  kappa = 80;                             // elasticity between goods, cost of changing prices
rho_a = 0.9;  rho_g = 0.8;  g_y = 0.2;

model;
  # y = exp(a)*n;                                                        // output
  c^(-sigma) = beta*R/pi(+1)*c(+1)^(-sigma);                             // saving
  w = n^phi*c^sigma;                                                     // labor supply
  mc = w/exp(a);                                                         // marginal cost
  (pi-1)*pi = beta*(c(+1)/c)^(-sigma)*exp(a(+1))*n(+1)/y*(pi(+1)-1)*pi(+1)
              + eps/kappa*(mc-(eps-1)/eps);                              // price setting
  y = c + g_y*exp(g) + kappa/2*(pi-1)^2*y;                               // goods market
  a = rho_a*a(-1) + e_a;                                                 // productivity
  g = rho_g*g(-1) + e_g;                                                 // government spending
end;

initval;
  pi = 1;  R = 1/beta;  c = 0.85;  n = 1.05;  w = 0.83;  mc = 0.83;
end;

planner_objective(c^(1-sigma)/(1-sigma) - n^(1+phi)/(1+phi));
ramsey_model(planner_discount=0.99, instruments=(R));
steady;

shocks;
  var e_a; stderr 0.01;
  var e_g; stderr 0.02;
end;

stoch_simul(order=2, irf=24) c n pi R;
evaluate_planner_objective;
