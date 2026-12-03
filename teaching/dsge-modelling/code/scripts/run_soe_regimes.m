addpath('/usr/lib/dynare/matlab');
names={'soe_ditr','soe_cpi','soe_peg'};
vl={'pi_h','x','y','s','e','i','pi','c'}; sh={'e_a','e_ys','e_v'};
for j=1:3
  try
    dynare([names{j} '.mod'],'noclearall','nograph');
    for k=1:3
      M=zeros(40,numel(vl));
      for v=1:numel(vl), M(:,v)=oo_.irfs.([vl{v} '_' sh{k}])'; end
      csvwrite(['irf12_' names{j} '_' sh{k} '.csv'],M);
    end
    S=sqrt(diag(oo_.var))'; csvwrite(['sd12_' names{j} '.csv'],S);
    % variance decomposition
    csvwrite(['vd12_' names{j} '.csv'],oo_.variance_decomposition);
    printf('DONE %s\n',names{j});
  catch err
    printf('FAIL %s: %s\n',names{j},err.message);
  end
end
