global M_ oo_ options_
pis=[1.5 5 10 1.5]; pxs=[0.125 0 0 0];
run23_core('s25','',pis,pxs,'ch23_s025.csv',0.0025);
run23_core('s30','',pis,pxs,'ch23_s030.csv',0.03);
disp('DONE_SIG');
