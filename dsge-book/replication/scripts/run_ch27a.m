global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv');
dynare est_eval.mod noclearall nograph;
printf('DYNARE_LIK %.10f\n', oo_.likelihood_at_initial_parameters);
disp(fieldnames(oo_));
