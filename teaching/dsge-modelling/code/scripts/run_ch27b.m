global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv');
brk('ch27_a','est_eval',{' + e_m;',';','varexo e_r e_u e_m;','varexo e_r e_u;','  var e_m; stderr 0.25;',' ','  stderr e_m, 0.25, uniform_pdf, , , 0.01, 3;',' '});
disp('DONE27B');
