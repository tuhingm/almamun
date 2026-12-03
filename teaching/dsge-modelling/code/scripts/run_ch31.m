global M_ oo_ options_
copyfile('../results/est_data.csv','est_data.csv');
dynare est_sm.mod noclearall nograph;
sh = oo_.SmoothedShocks; fn = fieldnames(sh); M = []; for j=1:numel(fn), M = [M sh.(fn{j})(:)]; end
fid=fopen('sm_shocks.csv','w'); fprintf(fid,'%s\n',strjoin(fn',',')); fclose(fid); dlmwrite('sm_shocks.csv',M,'-append','precision','%.10g');
sv = oo_.SmoothedVariables; fn = fieldnames(sv); M = []; for j=1:numel(fn), M = [M sv.(fn{j})(:)]; end
fid=fopen('sm_vars.csv','w'); fprintf(fid,'%s\n',strjoin(fn',',')); fclose(fid); dlmwrite('sm_vars.csv',M,'-append','precision','%.10g');
printf('SHDSIZE %s\n', mat2str(size(oo_.shock_decomposition)));
en = cellstr(M_.endo_names); printf('ENDO %s\n', strjoin(en',','));
sd = oo_.shock_decomposition; dlmwrite('shd_pi.csv', squeeze(sd(1,:,:))', 'precision','%.10g');
disp('DONE31');
