global M_ oo_ options_
grid=[1.05 1.25 1.5 2 3 5 8];
fid=fopen('pol_var.csv','w'); fprintf(fid,'phipi,var_pi,var_x,var_i\n');
for g=grid
  vrun('est_hab_irf','pol',{'phipi=1.5;',sprintf('phipi=%g;',g),'irf=20','irf=0'},0,0);
  en=cellstr(M_.endo_names); ip=find(strcmp(en,'pi')); ix=find(strcmp(en,'x'));
  ii=find(strcmp(en,'i')); fprintf(fid,'%g,%.10g,%.10g,%.10g\n',g,oo_.var(ip,ip),oo_.var(ix,ix),oo_.var(ii,ii));
end
fclose(fid);
brk('ch32_a','est_hab_irf',{'phipi=1.5;','phipi=0.5;'});
disp('DONE32');
