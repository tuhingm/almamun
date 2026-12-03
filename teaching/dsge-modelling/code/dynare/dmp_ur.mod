// dmp_ur.mod -- search and matching (Diamond-Mortensen-Pissarides) with Nash bargaining or a rigid wage. Quarterly, illustrative.
// Nonlinear model; Dynare takes the first-order approximation.
var us v m n u th q f w a la;
varexo e_a;
parameters beta s xi eta b ft tht mu kappa wbar rig rho_a;
beta = 0.99;  s = 0.10;       // separation rate per quarter
xi   = 0.5;                   // matching elasticity with respect to unemployed searchers
eta  = 0.5;                   // workers' bargaining weight
b    = 0.40;                  // flow value of unemployment (relative to productivity 1); 0.955 in the Hagedorn-Manovskii calibration
ft   = 0.5;  tht = 1;         // targets: job-finding rate and labour-market tightness in the steady state
rig  = 0;                     // 0 = Nash bargaining, 1 = rigid wage at its steady-state value
rho_a = 1;
// closed forms for the efficiency of matching, the vacancy cost and the rigid wage
mu    = ft/tht^(1-xi);
kappa = mu*tht^(-xi)*beta*(1-eta)*(1-b)/(1-beta*(1-s)+mu*tht^(-xi)*beta*eta*tht);
wbar  = eta*(1+kappa*tht) + (1-eta)*b;
model;
  us = 1 - (1-s)*n(-1);                                       // searchers at the start of the period
  m  = mu*us^xi*v^(1-xi);                                     // matches
  n  = (1-s)*n(-1) + m;                                       // employment
  u  = 1 - n;                                                 // unemployment after matching
  th = v/us;                                                  // tightness
  q  = m/v;                                                   // probability a vacancy is filled
  f  = m/us;                                                  // probability a searcher finds a job
  kappa/q = beta*((a(+1) - w(+1)) + (1-s)*kappa/q(+1));       // free entry of vacancies
  w  = rig*wbar + (1-rig)*(eta*(a + kappa*th) + (1-eta)*b);   // Nash bargaining or rigid wage
  la = rho_a*la(-1) + e_a;  a = exp(la);
end;
steady_state_model;
  a = 1; la = 0; th = tht; f = ft; n = ft/(s + ft*(1-s)); u = 1 - n; us = 1 - (1-s)*n;
  v = th*us; m = f*us; q = m/v; w = eta*(1 + kappa*th) + (1-eta)*b;
end;
shocks;
  var e_a; stderr 0.01;       // a 1% rise in productivity
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
