global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv');
brk('ch31_a','est_sm',{'calib_smoother(datafile=''est_data.csv'');','calib_smoother(datafile=''est_data.csv'', nograph);'});
brk('ch31_b','est_sm',{'shock_decomposition pi x i;','shock_decomposition pi x z;'});
disp('DONE31B');
