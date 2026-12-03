// bm.mod -- Brock-Mirman growth model: log utility, full depreciation. Exact policy function: k = alpha*beta*A*k(-1)^alpha.
var k c y A lA;
varexo e;
parameters alpha beta rho;
alpha = 0.33; beta = 0.99; rho = 0.9;
model;
  y = A*k(-1)^alpha;
  c = y - k;
  1/c = beta*alpha*A(+1)*k^(alpha-1)/c(+1);      // Euler equation
  A = exp(lA); lA = rho*lA(-1) + e;
end;
initval; k = (alpha*beta)^(1/(1-alpha)); y = k^alpha; c = y - k; A = 1; lA = 0; end;
shocks; var e; stderr 0.01; end;
steady;
check;
stoch_simul(order=2, irf=0, nograph, nomoments);
