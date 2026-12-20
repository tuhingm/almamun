// cp_commit.mod -- optimal policy under commitment (timeless targeting rule)
var pi x i u;
varexo e_u;
parameters beta kappa epsilon alpha_x rho_u phi_pi phi_x;
beta    = 0.99;
kappa   = 0.25*(1-0.99*0.75)/0.75*2;   // 0.1717, same as nk3.mod
epsilon = 6;
alpha_x = kappa/epsilon;               // loss-function weight on the output gap
rho_u   = 0.5;
phi_pi  = 0;
phi_x   = 0;

model;
  pi = beta*pi(+1) + kappa*x + u;      // Phillips curve with cost-push shock
  x  = x(+1) - (i - pi(+1));           // IS curve
  u  = rho_u*u(-1) + e_u;
  alpha_x*(x - x(-1)) + kappa*pi = 0;           // commitment: look at the CHANGE in the gap
end;

shocks;
  var e_u; stderr 0.01;
end;

check;
stoch_simul(order=1, irf=100, nograph) pi x i u;
