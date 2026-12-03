// opt_commit.mod -- optimal monetary policy under commitment
var pi x i u;
varexo e_u;
parameters beta kappa epsilon alpha_x rho_u;
beta    = 0.99;
kappa   = 0.25*(1-0.99*0.75)/0.75*2;   // same slope as nk3.mod (0.1717)
epsilon = 6;                           // elasticity of substitution between goods
alpha_x = kappa/epsilon;               // weight on the output gap in the loss function
rho_u   = 0.5;

model;
  pi = beta*pi(+1) + kappa*x + u;      // Phillips curve with a cost-push shock
  x  = x(+1) - (i - pi(+1));           // IS curve (natural rate set to zero)
  u  = rho_u*u(-1) + e_u;
end;

initval;
  pi = 0; x = 0; i = 0; u = 0;
end;

shocks;
  var e_u; stderr 0.01;
end;

planner_objective -0.5*(pi^2 + alpha_x*x^2);
ramsey_model(planner_discount=beta);
stoch_simul(order=1, irf=100, nograph) pi x i u;
