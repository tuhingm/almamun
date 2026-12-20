global M_ oo_ options_
copyfile('../results/hab_data.csv','hab_data.csv');
dynare est_hab.mod noclearall nograph;
dynare est_hab_irf.mod noclearall nograph;
export_irf('hab');
brk('ch29_a','est_hab',{'kappa/(1+beta*gam)*x','kappa/(1+beta*gama)*x'});
brk('ch29_b','est_hab',{'h=0.5;','h=1;','h,      0.5,  uniform_pdf, , , 0.0, 0.95;','h,      0.5,  uniform_pdf, , , 0.0, 1.0;'});
brk('ch29_c','est_hab',{'pi(+1) - rn)','pi(+2) - rn)'});
disp('DONE29');
