global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv'); copyfile('../results/hab_data.csv','hab_data.csv');
brk('ch30_a','est30_1B',{'hab_data.csv','hab_dat.csv'});
% silent: same model, same data, first observation dropped / sample shortened
vrun('est30_1B','fo',{'mode_compute=4','mode_compute=4, first_obs=21'},0,1);
printf('LAPLACE_FIRST21 %.6f\n', oo_.MarginalDensity.LaplaceApproximation);
vrun('est30_0B','fo0',{'mode_compute=4','mode_compute=4, first_obs=21'},0,1);
printf('LAPLACE_FIRST21_BASE %.6f\n', oo_.MarginalDensity.LaplaceApproximation);
disp('DONE30B');
