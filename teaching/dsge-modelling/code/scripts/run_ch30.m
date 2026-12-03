global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv'); copyfile('../results/hab_data.csv','hab_data.csv');
names={'est30_0A','est30_0B','est30_1A','est30_1B'};
for i=1:4
  dynare(names{i}, 'noclearall', 'nograph');
  printf('LAPLACE %s %.6f\n', names{i}, oo_.MarginalDensity.LaplaceApproximation);
  printf('DYNMODE %s ', names{i}); printf('%.6f ', oo_.posterior_mode.parameters.kappa); printf('\n');
end
disp('DONE30');
