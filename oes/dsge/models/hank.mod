// One-asset HANK model with labor chosen by firms' demand (union rations hours equally), quarterly.
// Designed and implemented by Dr Tuhin Al Mamun (Open Econometric Systems). Runs in Dynare 7.
heterogeneity_dimension households;

var(heterogeneity=households)
  c (long_name = 'consumption')
  a (long_name = 'saving in bonds')
;
varexo(heterogeneity=households) z (long_name = 'labor productivity');

var
  Y  (long_name = 'output')
  C  (long_name = 'aggregate consumption')
  pi (long_name = 'inflation')
  i  (long_name = 'policy rate')
  r  (long_name = 'real return on bonds')
  T  (long_name = 'taxes')
  G  (long_name = 'government purchases')
  m  (long_name = 'monetary policy')
;
varexo e_m (long_name = 'monetary policy shock') e_g (long_name = 'government spending shock');
parameters beta sigma kappa phi_pi rho_m rho_g B G_ss r_ss;

sigma = 2;        // relative risk aversion
kappa = 0.05;     // slope of the Phillips curve
phi_pi = 1.5;     // reaction of the policy rate to inflation
rho_m = 0.6;      // persistence of the monetary policy shock
rho_g = 0.8;      // persistence of government purchases
B = 4;            // public debt, equal to one year of output
G_ss = 0.2;       // government purchases as a share of output
r_ss = 0.005;     // real interest rate, 2 percent a year

verbatim;
  first = struct;
  first.agg = struct('Y', 1, 'C', 1 - G_ss, 'pi', 0, 'i', r_ss, 'r', r_ss, 'T', G_ss + r_ss*B, 'G', G_ss, 'm', 0);
  [prod_grid, ~, prod_move] = rouwenhorst(0.966, 0.6, 3, 1e-12, 1e5);
  first.shocks.grids.z = prod_grid;
  first.shocks.Pi.z = prod_move;
  bonds = logspace(log10(0.3), log10(150.3), 40) - 0.3;
  first.pol.grids.a = bonds;
  cash = (1 + r_ss)*bonds + (1 - first.agg.T)*prod_grid;
  first.pol.values.c = 0.15*cash;
  first.pol.values.a = 0.85*cash;
  first.pol.order = {'z', 'a'};
  first.free_parameters.beta = struct('initial_guess', 0.975, 'lower_bound', 0.8, 'upper_bound', 0.9945);
end;

model(heterogeneity=households);
  [name = 'Euler equation']
  c^(-sigma) - beta*(1 + r(+1))*c(+1)^(-sigma) = 0 ⟂ a >= 0;
  [name = 'budget constraint']
  c + a = (1 + r)*a(-1) + (Y - T)*z;
end;

model;
  [name = 'Phillips curve']     pi = pi(+1)/(1 + r_ss) + kappa*(Y - 1);
  [name = 'interest rate rule'] i = r_ss + phi_pi*pi + m;
  [name = 'real return']        r = i(-1) - pi;
  [name = 'taxes']              T = G + r*B;
  [name = 'purchases']          G = G_ss + rho_g*(G(-1) - G_ss) + e_g;
  [name = 'monetary policy']    m = rho_m*m(-1) + e_m;
  [name = 'bond market']        SUM(a) = B;
  [name = 'goods market']       Y = C + G;
end;

shocks;
  var e_m; stderr 0.0025;
  var e_g; stderr 0.01;
end;

heterogeneity_compute_steady_state(variable = first, calibration_target_equations = ['bond market']);
heterogeneity_solve(truncation_horizon = 200);
heterogeneity_simulate(irf = 40);
