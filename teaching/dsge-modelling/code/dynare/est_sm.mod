// est_nk.mod -- small hybrid New Keynesian model used for the simulated-data chapters of Part VII (variables in percent)
var pi x i rn u;
varexo e_r e_u e_m;
parameters beta kappa phipi phix rhoi rhor rhou;
beta=0.99; kappa=0.17; phipi=1.5; phix=0.125; rhoi=0.7; rhor=0.8; rhou=0.5;
model(linear);
  pi = beta*pi(+1) + kappa*x + u;
  x = x(+1) - (i - pi(+1) - rn);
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

calib_smoother(datafile='est_data.csv');
shock_decomposition pi x i;
