// est_hab.mod -- baseline of Chapter 26 plus consumption habit (h) and price indexation (gam); linear, percent units
var pi x i rn u;
varexo e_r e_u e_m;
parameters beta kappa phipi phix rhoi rhor rhou h gam;
beta=0.99; kappa=0.17; phipi=1.5; phix=0.125; rhoi=0.7; rhor=0.8; rhou=0.5; h=0.5; gam=0.5;
model(linear);
  pi = gam/(1+beta*gam)*pi(-1) + beta/(1+beta*gam)*pi(+1) + kappa/(1+beta*gam)*x + u;
  x = h/(1+h)*x(-1) + 1/(1+h)*x(+1) - (1-h)/(1+h)*(i - pi(+1) - rn);
  i = rhoi*i(-1) + (1-rhoi)*(phipi*pi + phix*x) + e_m;
  rn = rhor*rn(-1) + e_r;
  u = rhou*u(-1) + e_u;
end;
shocks;
  var e_r; stderr 0.40;
  var e_u; stderr 0.20;
  var e_m; stderr 0.25;
end;
varobs pi x i;
stoch_simul(order=1, irf=20, nograph, noprint);
