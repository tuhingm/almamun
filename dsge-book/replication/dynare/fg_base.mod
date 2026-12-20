// fg_base.mod -- forward guidance: anticipated policy cuts ("news shocks")
var pi x i v;
varexo e_0 e_2 e_4 e_8 e_12 e_16;
parameters beta kappa phi_pi phi_x m;
beta   = 0.99;
kappa  = 0.25*(1-0.99*0.75)/0.75*2;   // 0.1717
phi_pi = 1.5;
phi_x  = 0.125;
m      = 1;                          // m = 1: standard Euler equation; m < 1: discounted

model(linear);
  pi = beta*pi(+1) + kappa*x;               // Phillips curve
  x  = m*x(+1) - (i - pi(+1));              // IS curve (discounted if m < 1)
  i  = phi_pi*pi + phi_x*x + v;             // Taylor rule plus policy shock
  // a policy shock that is announced h quarters in advance and hits at t+h:
  v  = e_0 + e_2(-2) + e_4(-4) + e_8(-8) + e_12(-12) + e_16(-16);
end;

shocks;
  var e_0;  stderr 0.0025;
  var e_2;  stderr 0.0025;
  var e_4;  stderr 0.0025;
  var e_8;  stderr 0.0025;
  var e_12; stderr 0.0025;
  var e_16; stderr 0.0025;
end;

check;
stoch_simul(order=1, irf=40, nograph) pi x i v;
