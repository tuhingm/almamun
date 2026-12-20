addpath('/usr/lib/dynare/matlab');
names={'rbc','rbc_indiv','rbc_adj','rbc_util'};
for j=1:numel(names)
  nm=names{j};
  dynare([nm '.mod'],'noclearall','nograph');
  vl={'y','c','i','n','w','k'};
  irf=zeros(40,6);
  for v=1:6, irf(:,v)=oo_.irfs.([vl{v} '_e'])'; end
  csvwrite(['irf_' nm '.csv'],irf);
  sd=sqrt(diag(oo_.var))';
  R=oo_.var./(sqrt(diag(oo_.var))*sqrt(diag(oo_.var))');
  ac=cellfun(@(x) x(1),{}) ;
  csvwrite(['mom_' nm '.csv'],[sd; R(1,:); R(4,:)]);
  printf('DONE %s\n',nm);
end
