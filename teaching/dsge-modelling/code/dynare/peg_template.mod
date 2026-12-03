// peg_template.mod -- forward guidance as a rate peg: i is held 1pp (annualised) below normal for H quarters
var pi x i;
varexo peg;
parameters beta kappa phi_pi phi_x m;
beta   = 0.99;
kappa  = 0.25*(1-0.99*0.75)/0.75*2;
phi_pi = 1.5;
phi_x  = 0.125;
m      = 1;           // 1 = standard Euler equation; try 0.85, 0.7, 0.5

model;
  pi = beta*pi(+1) + kappa*x;
  x  = m*x(+1) - (i - pi(+1));
  i  = (1-peg)*(phi_pi*pi + phi_x*x) + peg*(-0.0025);   // peg = 1: rate fixed at -0.25pp per quarter
end;

initval;
  pi = 0; x = 0; i = 0; peg = 0;
end;
steady;

shocks;
  var peg; periods 1:8; values 1;   // change 8 to the number of quarters H
end;

perfect_foresight_setup(periods=120);
perfect_foresight_solver;
