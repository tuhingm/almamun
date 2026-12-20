global M_ oo_ options_
dynare rank_fg.mod noclearall nograph; export_irf('rankfg');
for s = [1 5 9 13 17]
  vrun('rank_pf','pf',{'periods 9;',sprintf('periods %d;',s)},0,0);
  en = cellstr(M_.endo_names); ix = find(strcmp(en,'x')); ip = find(strcmp(en,'pi')); ii = find(strcmp(en,'i'));
  X = oo_.endo_simul; fn = sprintf('pf_s%d.csv', s-1);
  fid=fopen(fn,'w'); fprintf(fid,'pi,x,i\n'); fclose(fid); dlmwrite(fn, [X(ip,2:end-1)' X(ix,2:end-1)' X(ii,2:end-1)'], '-append','precision','%.10g');
end
brk('ch33_a','rank_fg',{'(1/sig)*(i - pi(+1))','(1/sigma)*(i - pi(+1))'});
disp('DONE33');
