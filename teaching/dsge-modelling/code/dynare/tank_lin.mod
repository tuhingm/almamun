// tank_lin.mod -- the TANK model log-linearised by hand (second derivation); log-deviations.
var cs ch c L Y w pi R em;
varexo e_m;
parameters beta phi phipi phix rho_m kp wcs wch;
beta = 0.99; phi = 1.0; phipi = 1.5; phix = 0.125; rho_m = 0.5;
kp = 0.0858333333333333;     // (eps-1)/psi
wcs = 1;  wch = 0;
model(linear);
  cs = cs(+1) - (R - pi(+1));
  phi*L = w - cs;
  Y = L;
  ch = w + L;
  c = wcs*cs + wch*ch;
  c = Y;
  pi = beta*pi(+1) + kp*w;
  R = phipi*pi + phix*Y + em;
  em = rho_m*em(-1) + e_m;
end;
shocks;
  var e_m; stderr 0.0025;
end;
stoch_simul(order=1, irf=40, nograph);
