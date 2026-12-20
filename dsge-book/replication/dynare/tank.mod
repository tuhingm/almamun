// tank.mod -- two-agent New Keynesian model (savers and hand-to-mouth households), Rotemberg pricing, no capital.
// Nonlinear model; Dynare takes the first-order approximation. Quarterly. All parameters illustrative.
var cs ch c L Y w pi R em;
varexo e_m;
parameters beta eps thc phi lam phipi phix rho_m psi chi Rss wss Lss Css chss csss;
beta = 0.99;  eps = 6;  thc = 0.75;  phi = 1;
lam   = 0.0;               // share of hand-to-mouth households
phipi = 1.5;  phix = 0.125; rho_m = 0.5;
psi   = (eps-1)*thc/((1-thc)*(1-beta*thc));   // price adjustment cost chosen to match the Calvo slope (first order)
Rss = 1/beta;  wss = (eps-1)/eps;  Lss = 1/3;
Css = Lss;  chss = wss*Lss;  csss = (Css - lam*chss)/(1-lam);
chi = wss/(csss*Lss^phi);
model;
  1/cs = beta*R/(cs(+1)*pi(+1));                                         // savers' Euler equation
  chi*L^phi = w/cs;                                                      // labour supply (savers)
  Y = L;                                                                 // production
  ch = w*L;                                                              // hand-to-mouth: consume labour income (profits go to savers)
  c = (1-lam)*cs + lam*ch;                                               // aggregate consumption
  c = Y*(1 - (psi/2)*(pi-1)^2);                                          // resources net of price adjustment costs
  (pi-1)*pi = beta*(cs/cs(+1))*(pi(+1)-1)*pi(+1)*Y(+1)/Y + (eps/psi)*(w - (eps-1)/eps);   // Phillips curve
  R = Rss*pi^phipi*(Y/Lss)^phix*exp(em);                                 // Taylor rule
  em = rho_m*em(-1) + e_m;
end;
steady_state_model;
  pi = 1; R = Rss; w = wss; L = Lss; Y = Lss; ch = chss; c = Css; cs = csss; em = 0;
end;
shocks;
  var e_m; stderr 0.0025;      // a 1 percentage point (annualised) rise in the policy rate on impact
end;
steady;
check;
resid;
stoch_simul(order=1, irf=40, nograph);
