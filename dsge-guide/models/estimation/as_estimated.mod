// An-Schorfheide (2007) New Keynesian model at its estimated values.
// The seven estimated parameters and three shock sizes are the posterior means of as.mod, estimated on US data for 1966-2007
// (DSGE Guide, "Bayesian estimation"). r_A is calibrated. All variables are in percent; pi and R are quarterly.
var y pi R g z ly YGR INFL INT;
varexo e_R e_g e_z;
parameters tau kappa psi1 psi2 rho_R rho_g rho_z r_A;

tau = 4.4320;  kappa = 0.1549;  psi1 = 1.1645;  psi2 = 0.3580;  rho_R = 0.7687;  rho_g = 0.9780;  rho_z = 0.9713;
r_A = 2;                                                   // annual real rate, fixes beta (not estimated)

model(linear);
  # beta = 1 / (1 + r_A/400);
  y  = y(+1) - (1/tau) * (R - pi(+1) - z(+1)) + g - g(+1);
  pi = beta * pi(+1) + kappa * (y - g);
  R  = rho_R * R(-1) + (1 - rho_R) * (psi1*pi + psi2*(y - g)) + e_R;
  g  = rho_g * g(-1) + e_g;
  z  = rho_z * z(-1) + e_z;
  YGR  = y - y(-1) + z;                                    // measurement equations
  ly   = ly(-1) + YGR;                                     // log output, with its trend shocks
  INFL = 4 * pi;
  INT  = 4 * R;
end;

shocks;
  var e_R; stderr 0.2803;  var e_g; stderr 0.9685;  var e_z; stderr 0.0919;
end;

steady;
check;

stoch_simul(order=1, irf=20, hp_filter=1600, nograph) ly pi R;
