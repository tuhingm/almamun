// nkw.mod -- nonlinear New Keynesian model with Calvo pricing and a cost-push (markup) shock,
// written in levels so that welfare can be computed at second order.
var C N Y Delta pi pstar R F1 F2 W u mcr lpi xg;
varexo e_u;
parameters beta phi theta epsl rho_u tau phipi phix lam Mbar Yss;

beta  = 0.99;
phi   = 1;
theta = 0.75;
epsl  = 6;
rho_u = 0.5;
tau   = 1 - (epsl-1)/epsl;      // employment subsidy that removes the markup distortion (efficient steady state)
phipi = 1.5;
phix  = 0.125;
lam   = (1-theta)*(1-beta*theta)/theta;
Mbar  = epsl/(epsl-1);
Yss   = (1/((1-tau)*Mbar))^(1/(1+phi));

model;
  1/C = beta*R/(C(+1)*pi(+1));                                   // Euler equation
  Y = N/Delta;                                                   // production (technology = 1) with price dispersion
  C = Y;                                                         // resource constraint
  mcr = (1-tau)*C*N^phi;                                         // real marginal cost (after subsidy)
  F1 = mcr*exp(u/lam)*Y/C + beta*theta*pi(+1)^epsl*F1(+1);                  // pricing: numerator (cost-push wedge exp(u/lam) on marginal cost)
  F2 = Y/C + beta*theta*pi(+1)^(epsl-1)*F2(+1);                  // pricing: denominator
  pstar = Mbar*F1/F2;                                            // optimal reset price
  1 = theta*pi^(epsl-1) + (1-theta)*pstar^(1-epsl);              // price index
  Delta = (1-theta)*pstar^(-epsl) + theta*pi^epsl*Delta(-1);     // price dispersion
  R = (1/beta)*pi^phipi*(Y/Yss)^phix;                            // Taylor rule
  W = log(C) - N^(1+phi)/(1+phi) + beta*W(+1);                   // lifetime utility
  u = rho_u*u(-1) + e_u;
  lpi = log(pi);
  xg  = log(Y);
end;

steady_state_model;
  N = (1/((1-tau)*Mbar))^(1/(1+phi));
  Y = N; C = N; Delta = 1; pi = 1; pstar = 1; R = 1/beta; u = 0;
  mcr = (1-tau)*C*N^phi;
  F1 = mcr*Y/C/(1-beta*theta);
  F2 = Y/C/(1-beta*theta);
  W = (log(C) - N^(1+phi)/(1+phi))/(1-beta);
  lpi = 0; xg = log(Y);
end;

shocks;
  var e_u; stderr 0.01;
end;

check;
stoch_simul(order=2, pruning, irf=0, nograph) lpi xg W C N;
