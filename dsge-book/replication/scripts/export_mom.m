function export_mom(tag, vl)
% moments of the variables in vl (cell), using oo_.var in stoch_simul list order
global M_ oo_
S=sqrt(diag(oo_.var)); ac=diag(oo_.autocorr{1});
fid=fopen(['mom_' tag '.csv'],'w'); fprintf(fid,'name,sd,ac1\n');
for v=1:numel(vl), fprintf(fid,'%s,%.10g,%.10g\n',vl{v},S(v),ac(v)); end
fclose(fid);
C=oo_.var./(S*S'); dlmwrite(['corr_' tag '.csv'],C,'precision','%.10g');
end
