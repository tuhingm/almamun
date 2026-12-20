global M_ oo_ options_
dynare bm35.mod noclearall nograph; export_irf('bm35');
k_ss = oo_.steady_state(2); fid=fopen('bm_ss.csv','w'); fprintf(fid,'kss\n'); fclose(fid); dlmwrite('bm_ss.csv', k_ss, '-append','precision','%.12g');
brk('ch35_a','bm35',{'alpha*exp(a(+1))','alfa*exp(a(+1))'});
disp('DONE35');
