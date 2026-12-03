// zlb.mod -- three-equation New Keynesian model with a zero lower bound, solved with Occbin (piecewise linear)
var pi x i rn;
varexo e_r;
parameters beta sigma phi theta lambda kappa phi_pi phi_x rho_r ibar;

beta   = 0.99;
sigma  = 1;
phi    = 1;
theta  = 0.75;
lambda = (1-theta)*(1-beta*theta)/theta;
kappa  = lambda*(sigma+phi);
phi_pi = 1.5;
phi_x  = 0.125;
rho_r  = 0.85;
ibar   = 1/beta - 1;        // steady-state net interest rate per quarter (1.01%)

model;
  [name='Phillips curve']
  pi = beta*pi(+1) + kappa*x;
  [name='IS curve']
  x = x(+1) - (1/sigma)*(i - pi(+1) - rn);
  [name='Taylor rule', relax='ZLB']
  i = phi_pi*pi + phi_x*x;
  [name='Taylor rule', bind='ZLB']
  i = -ibar;
  [name='Natural rate']
  rn = rho_r*rn(-1) + e_r;
end;

steady_state_model;
  pi = 0; x = 0; i = 0; rn = 0;
end;

shocks;
  var e_r; stderr 0.01;
end;

occbin_constraints;
name 'ZLB'; bind i < -ibar; relax i > -ibar;
end;

stoch_simul(order=1, irf=0, nograph, noprint) pi x i rn;

shocks(surprise);
var e_r;
periods 1;
values -0.02;
end;
occbin_setup(simul_periods=40);
occbin_solver;

