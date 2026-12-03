addpath('/usr/lib/dynare/matlab');
names={'cx_float','cx_managed','cx_peg'}; vl={'c','y','s','e','i','pih','b','q','pi'}; sh={'e_c','e_xi'};
for j=1:3
  try
    dynare([names{j} '.mod'],'noclearall','nograph');
    for k=1:2
      M=zeros(40,numel(vl)); for v=1:numel(vl), M(:,v)=oo_.irfs.([vl{v} '_' sh{k}])'; end
      csvwrite(['irf14_' names{j} '_' sh{k} '.csv'],M);
    end
    csvwrite(['var14_' names{j} '.csv'],oo_.var);
    csvwrite(['vd14_' names{j} '.csv'],oo_.variance_decomposition);
    printf('DONE %s\n',names{j});
  catch err
    printf('FAIL %s: %s\n',names{j},err.message);
  end
end
