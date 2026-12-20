addpath('/usr/lib/dynare/matlab');
names={'cp_taylor','cp_strict','cp_disc','cp_commit','opt_commit'};
vl={'pi','x','i','u'};
for j=1:numel(names)
  nm=names{j};
  try
    dynare([nm '.mod'],'noclearall','nograph');
    irf=zeros(100,4);
    for v=1:4, irf(:,v)=oo_.irfs.([vl{v} '_e_u'])'; end
    csvwrite(['irf_' nm '.csv'],irf);
    nmn=cellstr(M_.endo_names);
    sd=zeros(1,4);
    for v=1:4, k=strmatch(vl{v},nmn,'exact'); sd(v)=sqrt(oo_.var(find(oo_.dr.order_var==k),find(oo_.dr.order_var==k))); end
    csvwrite(['sd_' nm '.csv'],sd);
    printf('DONE %s\n',nm);
  catch err
    printf('FAIL %s: %s\n',nm,err.message);
  end
end
