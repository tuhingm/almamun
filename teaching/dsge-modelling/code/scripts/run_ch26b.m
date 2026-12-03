global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv');
brk('ch26_a','est_eval',{'  kappa,  0.17, uniform_pdf','  kapa,  0.17, uniform_pdf'});
brk('ch26_b','est_eval',{'  rhoi,   0.7,  uniform_pdf, , , 0.0, 0.95;','  rhoi,   0.7,  uniform_pdf, , , 0.95, 0.0;'});
brk('ch26_c','est_eval',{'varobs pi x i;','varobs pi x i z;'});
disp('DONE26B');
