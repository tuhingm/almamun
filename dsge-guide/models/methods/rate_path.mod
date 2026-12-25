// Designed and implemented by Dr Tuhin Al Mamun.
// Conditional forecast with a New Keynesian model: the policy rate stays one percentage point below normal for a year.
// Surprises in the policy rule bring the rate on this path; demand and cost shocks stay random and give the band.
var y pi i d u y_obs pi_annual i_annual;
varexo e_d e_u e_i;
parameters beta sigma kappa rho_i phi_pi phi_y rho_d rho_u;

beta = 0.99;  sigma = 1;  kappa = 0.05;           // discount factor, risk aversion, slope of the Phillips curve
rho_i = 0.8;  phi_pi = 1.5;  phi_y = 0.125;       // policy rule
rho_d = 0.8;  rho_u = 0.5;                        // persistence of the shocks

model(linear);
  y  = y(+1) - 1/sigma*(i - pi(+1)) + d;                    // demand
  pi = beta*pi(+1) + kappa*y + u;                           // prices
  i  = rho_i*i(-1) + (1-rho_i)*(phi_pi*pi + phi_y*y) + e_i; // policy rule
  d  = rho_d*d(-1) + e_d;
  u  = rho_u*u(-1) + e_u;
  y_obs = y;  pi_annual = 4*pi;  i_annual = 4*i;            // percent; inflation and the rate per year
end;

shocks;
  var e_d; stderr 0.15;
  var e_u; stderr 0.05;
  var e_i; stderr 0.15;
end;

steady; check;
stoch_simul(order=1, irf=20) y_obs pi_annual i_annual;

conditional_forecast_paths;
  var i_annual; periods 1:4; values -1;
end;
conditional_forecast(parameter_set=calibration, controlled_varexo=(e_i), periods=16, replic=5000, conf_sig=0.9);
plot_conditional_forecast(periods=16) y_obs pi_annual i_annual;
