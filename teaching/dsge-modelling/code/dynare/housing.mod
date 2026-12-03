// housing.mod -- savers, borrowers and a fixed stock of housing (collateral-constraint model, Iacoviello type, real version).
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
var cs cb Ls Lb Y ws wb q hs hb b R mu lA A ljv jt;
varexo e_a e_j;
parameters beta betab muw phi m jbar chis chib rho_a rho_j;
beta = 0.99;  betab = 0.97;   // savers are patient, borrowers are less so (illustrative)
muw  = 0.64;                  // share of the wage bill paid to savers
phi  = 1;                     // inverse Frisch elasticity
m    = 0.55;                  // loan-to-value ratio on next period's house value
jbar = 0.15;                  // weight of housing in utility, both types
chis = 1; chib = 1;           // set by the steady-state file so that hours are 1/3
rho_a = 0.9; rho_j = 0.9;
model;
  1/cs = beta*R/cs(+1);                                                  // savers' Euler equation
  q/cs = jt/hs + beta*q(+1)/cs(+1);                                      // savers' demand for housing
  chis*Ls^phi = ws/cs;                                                   // savers' labour supply
  chib*Lb^phi = wb/cb;                                                   // borrowers' labour supply
  Y = A*Ls^muw*Lb^(1-muw);                                               // production
  ws = muw*Y/Ls;                                                         // wages
  wb = (1-muw)*Y/Lb;
  cs + q*(hs-hs(-1)) + b = ws*Ls + R(-1)*b(-1);                          // savers' budget
  cb + q*(hb-hb(-1)) + R(-1)*b(-1) = b + wb*Lb;                          // borrowers' budget
  1/cb = R*(mu + betab/cb(+1));                                          // borrowers' Euler equation with multiplier mu
  q/cb = jt/hb + betab*q(+1)/cb(+1) + mu*m*q(+1);                        // borrowers' demand for housing
  b = m*q(+1)*hb/R;                                                      // collateral constraint (binding)
  hs + hb = 1;                                                           // fixed housing stock
  lA = rho_a*lA(-1) + e_a;  A = exp(lA);
  ljv = rho_j*ljv(-1) + e_j;  jt = jbar*exp(ljv);
end;
shocks;
  var e_a; stderr 0.01;
  var e_j; stderr 0.10;       // a 10% change in the weight of housing in utility (read the responses with the sign you need)
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
