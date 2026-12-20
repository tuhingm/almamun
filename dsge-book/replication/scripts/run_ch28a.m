global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv');
dynare est_bayes0.mod noclearall nograph;
dynare est_bayes4.mod noclearall nograph;
printf('MODE4 '); printf('%.6f ', oo_.posterior_mode.parameters.kappa, oo_.posterior_mode.parameters.phipi, oo_.posterior_mode.parameters.phix, oo_.posterior_mode.parameters.rhoi, oo_.posterior_mode.parameters.rhor, oo_.posterior_mode.parameters.rhou, oo_.posterior_mode.shocks_std.e_r, oo_.posterior_mode.shocks_std.e_u, oo_.posterior_mode.shocks_std.e_m); printf('\n');
