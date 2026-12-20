// fiscal_static.mod -- the same logic with no capital and one period: the analytic benchmark for the multiplier (phi = 1)
var c L Y G lg;
varexo e_g;
parameters phi chi gy rho_g Gbar;
phi = 1;  gy = 0.2;  rho_g = 0.9;
// Y = L, c = Y - G, chi*L^phi*c = 1.  Choose L = 1/3 in the steady state:
Gbar = gy/3;  chi = 1/((1/3)^phi*((1/3)-Gbar));
model;
  c = Y - G;
  Y = L;
  chi*L^phi*c = 1;
  lg = rho_g*lg(-1) + e_g;
  G = Gbar*exp(lg);
end;
initval; c = 1/3-Gbar; L = 1/3; Y = 1/3; G = Gbar; lg = 0; end;
shocks; var e_g; stderr 0.01; end;
steady;
check;
stoch_simul(order=1, irf=40, nograph);
