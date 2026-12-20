global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv');
brk('ch28_a','est_bayes0',{'beta_pdf, 0.6, 0.2;','beta_pdf, 0.6, 0.9;'});
brk('ch28_b','est_bayes0',{'gamma_pdf, 0.2, 0.1;','gamma_pdf, -0.2, 0.1;'});
disp('DONE28B');
